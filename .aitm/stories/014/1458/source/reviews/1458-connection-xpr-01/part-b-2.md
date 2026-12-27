diff --git a/packages/aitm-github/tests/test_connection.py b/packages/aitm-github/tests/test_connection.py
new file mode 100644
index 000000000..90a427ef0
--- /dev/null
+++ b/packages/aitm-github/tests/test_connection.py
@@ -0,0 +1,682 @@
+"""Connection contract with external effects replaced at the transport boundary."""
+
+import json
+import subprocess
+from dataclasses import asdict, replace
+from hashlib import sha256
+from pathlib import Path
+from time import time
+from types import SimpleNamespace as NS
+
+import pytest
+from aitm_core.providers.housekeeping import Hold
+from test_configured import Fake, destination
+from test_issuance import CLAIM, TARGET, reservation
+
+from aitm_github.backlog import Backlog
+from aitm_github.configured import Effect, Permit, Route
+from aitm_github.configured_issues import IssueHost
+from aitm_github.connection import Connection, Local, Schedule
+from aitm_github.connection_issuer import approved_request, scoped
+from aitm_github.connection_trust import Credential, Journal, Keys, sign_read, verify
+from aitm_github.source import digest
+
+
+def keys(folder):
+    for role in ("owner", "reader", "verifier"):
+        subprocess.run(
+            [
+                "/usr/bin/ssh-keygen",
+                "-q",
+                "-t",
+                "ed25519",
+                "-N",
+                "",
+                "-f",
+                str(folder / role),
+            ],
+            check=True,
+        )
+    return Keys(
+        *(
+            (folder / (r + ".pub")).read_text().split()[1]
+            for r in ("owner", "reader", "verifier")
+        )
+    )
+
+
+def test_domain_and_key_separation(tmp_path):
+    k = keys(tmp_path)
+    pin = digest(["read", "challenge", True])
+    sig = sign_read(tmp_path / "reader", pin)
+    assert verify(k.reader, "read", pin, sig)
+    assert not verify(k.owner, "read", pin, sig)
+    assert not verify(k.reader, "permit", pin, sig)
+    assert not verify(k.reader, "read", digest(False), sig)
+    with pytest.raises(Hold):
+        replace(k, reader=k.owner)
+
+
+def test_journal_exclusive(tmp_path):
+    path = tmp_path / "journal"
+    journal = Journal.create(path)
+    d = destination()
+    e = Effect(d, d.primary, "issue", "stable", "prior", "body", True)
+    p = Permit(e.fingerprint, 123, "signed")
+    assert journal.insert(e, p, "schedule")
+    other = Journal(path, journal.identity)
+    assert other.row("stable")["permit"]["signature"] == "signed"
+    assert not other.insert(replace(e, operation="retry"), p, "later")
+    assert journal.row("stable")["fingerprint"] == e.fingerprint
+    with pytest.raises(Hold):
+        Journal(path, "wrong").row("stable")
+    path.unlink()
+    with pytest.raises(Exception):
+        other.row("stable")
+    assert not path.exists()
+
+
+def test_no_profile():
+    with pytest.raises(Hold):
+        Credential(Path("gh"), "untrusted", Path("profile"))
+
+
+def test_reader_refuses_foreign_or_mutating_input(tmp_path):
+    from types import SimpleNamespace
+
+    from aitm_github.connection_reader import Witness
+
+    d = replace(destination(), reader=12)
+    calls = []
+    w = Witness(
+        d,
+        "op",
+        SimpleNamespace(request=lambda *a, **kw: calls.append(a)),
+        keys(tmp_path),
+        tmp_path,
+        tmp_path / "reader",
+    )
+    for r in [
+        ["GET", "repos/foreign/team/issues/5"],
+        ["graphql", {"query": "mutation", "variables": {}}],
+        ["GET", "repos/other/team/issues/../tokens"],
+        ["invent", True],
+    ]:
+        with pytest.raises(Hold):
+            w.answer([digest(__import__("dataclasses").asdict(d)), "op", r, "0" * 32])
+    assert not calls
+
+
+def test_missing_connection_is_closed():
+    from aitm_github.adoption import runtime
+    from aitm_github.connection import LocalRoute
+
+    assert runtime(None, None) is None
+    with pytest.raises(Hold):
+        LocalRoute(destination(), None, "op", "bot")
+
+
+def sign(path, role, pin):
+    return (
+        subprocess.check_output(
+            [
+                "/usr/bin/ssh-keygen",
+                "-Y",
+                "sign",
+                "-q",
+                "-n",
+                "aitm-" + role,
+                "-f",
+                str(path),
+                "-",
+            ],
+            input=pin.encode(),
+        )
+        .decode()
+        .strip()
+    )
+
+
+@pytest.fixture
+def rig(tmp_path, monkeypatch):
+    d = replace(destination(), reader=12)
+    host = Fake(d)
+    exe = tmp_path / "unused"
+    exe.write_text("stub")
+    checksum = sha256(exe.read_bytes()).hexdigest()
+    local = Local(
+        d,
+        keys(tmp_path),
+        Credential(exe, checksum, tmp_path),
+        exe,
+        checksum,
+        Journal.create(tmp_path / "ledger"),
+        tmp_path / "active",
+        "url",
+        "revision",
+    )
+    anchor = host.installation()
+    anchor.repository = NS(tip=lambda: NS(revision="basis"))
+    monkeypatch.setattr(Local, "resolve", lambda _: (anchor, None))
+    opt = NS(allow=True, after=lambda: None, receipt=True)
+
+    def request(self, actor, m, p, b=None, gate=None, **kw):
+        if gate:
+            if m == "POST" and p != "graphql":
+                opt.after()
+            gate()
+        return host.exchange(actor, m, p, b)
+
+    monkeypatch.setattr(Credential, "request", request)
+
+    def observe(args, data):
+        target, op, r, nonce = json.loads(data)
+        if r[0] in ("issuance", "prior"):
+            value = True
+        elif r[0] == "exclusive":
+            value = opt.allow
+        elif r[0] == "receipt":
+            value = opt.receipt and any(
+                digest([m, p, b]) == r[4] for _, m, p, b in host.writes
+            )
+        else:
+            value = host.get(r)
+        pin = digest([asdict(d), op, d.reader, r, nonce])
+        return json.dumps(
+            [value, sign_read(tmp_path / "reader", digest(["read", pin, value]))]
+        ).encode()
+
+    monkeypatch.setattr("aitm_github.connection.command", observe)
+    approval = __import__("uuid").uuid4().hex
+    route = Route(d, host, approval, "primary")
+    res = reservation(
+        Backlog(IssueHost(route)),
+        operation_id=approval,
+        delivery_target=TARGET.model_copy(
+            update={"repository": d.repository, "ref": d.code_ref}
+        ),
+        kind="epic",
+    )
+    _, body = approved_request(d, res.intent)
+    path = "repos/" + d.repository + "/issues"
+    effect = Effect(
+        d,
+        d.primary,
+        approval,
+        route.claim_key("draft:" + res.key),
+        digest(["absent", body["body"]]),
+        digest(["POST", path, body]),
+        False,
+    )
+    end = int(time()) + 120
+    permit = Permit(
+        effect.fingerprint,
+        end,
+        sign(tmp_path / "owner", "permit", digest(["permit", effect.fingerprint, end])),
+    )
+    action = ["parent", res.intent.model_dump(mode="json")]
+    s = Schedule(
+        "test",
+        approval,
+        end - 130,
+        end,
+        "basis",
+        digest(action),
+        None,
+        None,
+        ((effect, permit),),
+    )
+    sig = sign(tmp_path / "owner", "schedule", s.pin(local))
+    local.active_file.write_text(s.pin(local))
+
+    def start():
+        return Connection(local, s, sig, action)
+
+    return NS(**locals())
+
+
+def test_real_claim_lost_reply(rig):
+    x = rig
+    x.host.drop = True
+    issuer = scoped(x.start(), x.res.intent)
+    assert issuer.dispatch(x.res, CLAIM).status == "uncertain"
+    assert len(x.host.writes) == 1
+    again = x.start()
+    assert again.lookup(x.effect.key) == x.effect.fingerprint
+    with pytest.raises(Hold):
+        again.exchange(x.d.primary, "POST", x.path, x.body)
+    recovered = scoped(again, x.res.intent)
+    assert recovered.observe(x.res, CLAIM).result.issue.number == 101
+    x.opt.receipt = False
+    assert recovered.observe(x.res, CLAIM).result.status == "uncertain"
+    assert len(x.host.writes) == 1
+
+
+def test_unclaimed_and_revoked(rig):
+    x = rig
+    op = x.start()
+    for actor in (x.d.bot, x.d.primary):
+        with pytest.raises(Hold):
+            op.exchange(actor, "POST", x.path, x.body)
+    x.opt.allow = False
+    assert scoped(op, x.res.intent).dispatch(x.res, CLAIM).status == "uncertain"
+    assert op.lookup(x.effect.key) is None
+    x.opt.allow = True
+    x.opt.after = lambda: x.local.active_file.write_text("revoked")
+    assert scoped(op, x.res.intent).dispatch(x.res, CLAIM).status == "uncertain"
+    assert x.local.journal.row(x.effect.key)
+    assert not x.host.writes and op.armed is None
+
+
+def test_claim_visible_after_process_exit(rig):
+    import sys
+
+    x = rig
+    x.host.drop = True
+    issuer = scoped(x.start(), x.res.intent)
+    assert issuer.dispatch(x.res, CLAIM).status == "uncertain"
+    j = x.local.journal
+    code = """
+import sys
+from pathlib import Path
+from aitm_github.connection_trust import Journal
+from aitm_github.source import digest
+path,identity,key,fp=sys.argv[1:]
+row=Journal(Path(path),identity).row(key)
+assert digest(row['effect'])==row['fingerprint']==row['permit']['fingerprint']==fp
+"""
+    subprocess.run(
+        [
+            sys.executable,
+            "-B",
+            "-c",
+            code,
+            str(j.path),
+            j.identity,
+            x.effect.key,
+            x.effect.fingerprint,
+        ],
+        check=True,
+    )
+    assert (
+        scoped(x.start(), x.res.intent).observe(x.res, CLAIM).result.issue.number == 101
+    )
+    assert len(x.host.writes) == 1
+
+
+def test_launcher_refuses_unbound_action(rig):
+    from aitm_github.connection_entry import run
+
+    x = rig
+    with pytest.raises(Hold):
+        run(x.local, x.s, x.sig, {"mode": "close", "story": 101})
+    assert not x.host.writes
+
+
+def test_no_mounted_close(rig):
+    from aitm_github.adoption import current
+    from aitm_github.connection_session import Session
+    from aitm_github.host import Unavailable
+
+    with pytest.raises(Unavailable):
+        current()
+    with pytest.raises(Hold):
+        Session(rig.start(), {"mode": "signoff", "story": 123})
+
+
+def test_entry_projects_signed_parent(rig, monkeypatch):
+    from aitm_github.connection_entry import run
+
+    x = rig
+    action = {"mode": "issue", "intent": x.res.intent.model_dump(mode="json")}
+    schedule = replace(x.s, action=digest(action))
+    pin = schedule.pin(x.local)
+    x.local.active_file.write_text(pin)
+    before = __import__("sys").argv
+
+    def core(**ports):
+        import sys
+
+        assert sys.argv == [
+            "aitm",
+            "--json",
+            "graduate",
+            "--draft",
+            x.res.intent.source.entity.identity,
+            "--kind",
+            "epic",
+        ]
+        return ports["draft_issuer"].dispatch(x.res, CLAIM)
+
+    monkeypatch.setattr("aitm_github.connection_entry.main", core)
+    result = run(x.local, schedule, sign(x.tmp_path / "owner", "schedule", pin), action)
+    assert result.status == "issued" and __import__("sys").argv is before
+
+
+@pytest.mark.parametrize(
+    "fault",
+    [
+        "body",
+        "actor",
+        "expiration",
+        "foreign",
+        "role",
+        "revoked",
+        "prior",
+        "key",
+        "journal",
+    ],
+)
+def test_stale_authority(rig, fault):
+    x = rig
+    effect = x.effect
+    if fault == "body":
+        effect = replace(effect, request=digest("wrong"))
+    if fault == "actor":
+        effect = replace(effect, actor=x.d.bot)
+    if fault == "foreign":
+        effect = replace(effect, destination=replace(x.d, project="foreign"))
+    if fault == "prior":
+        effect = replace(effect, prior="changed")
+    if fault == "key":
+        effect = replace(effect, key="foreign")
+    if fault == "journal":
+        x.local.journal.path.unlink()
+    deadline = x.end if fault != "expiration" else x.end - 140
+    signer = "reader" if fault == "role" else "owner"
+    permit = Permit(
+        effect.fingerprint,
+        deadline,
+        sign(
+            x.tmp_path / signer,
+            "permit",
+            digest(["permit", effect.fingerprint, deadline]),
+        ),
+    )
+    schedule = replace(x.s, effects=((effect, permit),))
+    pin = schedule.pin(x.local)
+    x.local.active_file.write_text("expired" if fault == "revoked" else pin)
+    try:
+        op = Connection(
+            x.local, schedule, sign(x.tmp_path / "owner", "schedule", pin), x.action
+        )
+        assert scoped(op, x.res.intent).dispatch(x.res, CLAIM).status == "uncertain"
+    except Hold:
+        pass
+    assert x.host.writes == []
+
+
+def test_account_and_no_redirect(tmp_path, monkeypatch):
+    from aitm_github import connection_trust as trust
+
+    exe = tmp_path / "gh"
+    exe.write_text("unused")
+    c = Credential(exe, sha256(exe.read_bytes()).hexdigest(), tmp_path)
+    calls = []
+    response = NS(status=200, read=lambda n: b'{"login":"other","id":11}')
+    http = NS(
+        request=lambda m, p, **kw: calls.append((m, p)),
+        getresponse=lambda: response,
+        close=lambda: None,
+    )
+    monkeypatch.setattr(trust, "HTTPSConnection", lambda *a, **kw: http)
+    monkeypatch.setattr(trust, "command", lambda *a, **kw: b"synthetic")
+    with pytest.raises(Hold):
+        c.request(destination().primary, "GET", "repos/other/team")
+    response.status = 302
+    with pytest.raises(Hold):
+        c.request(destination().primary, "GET", "repos/other/team")
+    assert calls == [("GET", "/user")] * 2
+
+
+def test_verifier_facts_and_nonce(tmp_path):
+    from aitm_github.connection_reader import Witness
+
+    d = replace(destination(), reader=12)
+    k = keys(tmp_path)
+    refs = {d.code_ref: "a" * 40, d.planning_ref: "b" * 40}
+
+    def read(actor, m, path, *args):
+        assert actor == d.bot
+        if m == "POST":
+            return dict(
+                data=dict(
+                    viewer=dict(databaseId=d.reader),
+                    node=dict(
+                        id=d.project,
+                        number=d.number,
+                        owner=dict(login=d.owner),
+                        closed=False,
+                        viewerCanUpdate=False,
+                    ),
+                )
+            )
+        assert m == "GET"
+        if "/git/ref/" in path:
+            ref = "refs/" + path.split("/git/ref/")[1]
+            return {"ref": ref, "object": {"type": "commit", "sha": refs[ref]}}
+        return {
+            "id": d.repository_id,
+            "full_name": d.repository,
+            "permissions": {"push": False},
+        }
+
+    w = Witness(d, "op", NS(request=read), k, tmp_path, tmp_path / "reader")
+    request = ["publication", {"revision": refs[d.planning_ref]}]
+    key = digest(["aitm-fact/v1", asdict(d), "op", request])
+    start = int(time()) - 1
+    end = start + 90
+    record = dict(
+        start=start,
+        end=end,
+        refs=refs,
+        value=True,
+        signature=sign(
+            tmp_path / "verifier", "fact", digest([key, start, end, refs, True])
+        ),
+    )
+    (tmp_path / (key + ".json")).write_text(json.dumps(record))
+    packet = [digest(asdict(d)), "op", request, "1" * 32]
+    value, sig = w.answer(packet)
+    for char in ("1", "2"):
+        pin = digest([asdict(d), "op", d.reader, request, char * 32])
+        assert verify(k.reader, "read", digest(["read", pin, value]), sig) == (
+            char == "1"
+        )
+    refs[d.code_ref] = "f" * 40
+    with pytest.raises(Hold):
+        w.answer(packet)
+
+
+def test_runtime_token_bound_without_changing_preapproved_body(rig):
+    from aitm_github.connection_issuer import scoped
+
+    x = rig
+    live = x.res.model_copy(
+        update={
+            "intent": x.res.intent.model_copy(update={"operation_id": "core-generated"})
+        }
+    )
+    op = x.start()
+    issuer = scoped(op, x.res.intent)
+    assert issuer.dispatch(live, CLAIM).status == "issued"
+    assert x.host.writes[0][-1] == x.body
+    bad = CLAIM.model_copy(update={"token": "different"})
+    assert scoped(x.start(), x.res.intent).observe(live, bad).result.status != "issued"
+    assert len(x.host.writes) == 1
+
+
+def test_signed_leaf_first_dispatch_and_recovery(rig):
+    from uuid import uuid4
+
+    from test_issuance import Server, entry_request
+
+    x = rig
+    record, claim = entry_request(Server())
+    approval = uuid4().hex
+    intent = record.intent.model_copy(
+        update={
+            "operation_id": approval,
+            "issuer": x.res.intent.issuer,
+            "delivery_target": x.res.intent.delivery_target,
+        }
+    )
+    record = record.model_copy(
+        update={"intent": intent.model_copy(update={"operation_id": "core-leaf"})}
+    )
+    _, body = approved_request(x.d, intent)
+    effect = Effect(
+        x.d,
+        x.d.primary,
+        approval,
+        x.route.claim_key("plan-entry:" + record.key),
+        digest(["absent", body["body"]]),
+        digest(["POST", x.path, body]),
+        False,
+    )
+    permit = Permit(
+        effect.fingerprint,
+        x.end,
+        sign(
+            x.tmp_path / "owner",
+            "permit",
+            digest(["permit", effect.fingerprint, x.end]),
+        ),
+    )
+    action = {"mode": "issue", "intent": intent.model_dump(mode="json")}
+    schedule = replace(
+        x.s,
+        parent=intent.parent,
+        operation=approval,
+        action=digest(action),
+        effects=((effect, permit),),
+    )
+    pin = schedule.pin(x.local)
+    x.local.active_file.write_text(pin)
+    sig = sign(x.tmp_path / "owner", "schedule", pin)
+
+    def fresh():
+        return scoped(Connection(x.local, schedule, sig, action), intent)
+
+    old = x.host.get
+    x.host.get = lambda r: True if r[0] == "issue-plan-entry" else old(r)
+    x.host.drop = True
+    assert fresh().dispatch(record, claim).status == "uncertain"
+    assert fresh().observe(record, claim).result.issue.number == 101
+    assert len(x.host.writes) == 1
+
+
+def test_competing_claims_are_atomic(tmp_path):
+    from concurrent.futures import ThreadPoolExecutor
+
+    j = Journal.create(tmp_path / "storage")
+    d = destination()
+    e = Effect(d, d.primary, "op", "k", "p", "r", True)
+    p = Permit(e.fingerprint, 1, "test")
+    with ThreadPoolExecutor(max_workers=4) as pool:
+        results = list(
+            pool.map(
+                lambda _: Journal(j.path, j.identity).insert(e, p, "test"), range(8)
+            )
+        )
+    assert results.count(True) == 1
+
+
+def test_missing_exact_issue_permit_stops_before_core(rig, monkeypatch):
+    from aitm_github.connection_entry import run
+
+    x = rig
+    action = {"mode": "issue", "intent": x.res.intent.model_dump(mode="json")}
+    schedule = replace(x.s, effects=(), action=digest(action))
+    pin = schedule.pin(x.local)
+    x.local.active_file.write_text(pin)
+    monkeypatch.setattr(
+        "aitm_github.connection_entry.main", lambda **kw: pytest.fail("entered Core")
+    )
+    with pytest.raises(Hold):
+        run(x.local, schedule, sign(x.tmp_path / "owner", "schedule", pin), action)
+
+
+@pytest.mark.parametrize(
+    "fault", ["expired", "stale", "foreign", "bad-parents", "wrong-head", "success"]
+)
+def test_independent_merge_fact(tmp_path, fault):
+    from aitm_github.connection_reader import Witness
+
+    d = replace(destination(), reader=12)
+    k = keys(tmp_path)
+    refs = {d.code_ref: "a" * 40, d.planning_ref: "b" * 40}
+    head = "c" * 40
+    base = "d" * 40
+    request = ["merge", "operation", head, base, refs[d.planning_ref]]
+    value = dict(
+        number=1,
+        result=refs[d.code_ref],
+        ci="authenticated",
+        review="verified",
+        merge="commit",
+    )
+    key = digest(["aitm-fact/v1", asdict(d), "op", request])
+    now = int(time())
+    start = now - 5
+    end = now - 1 if fault == "expired" else now + 90
+    data = dict(
+        start=start,
+        end=end,
+        value=value,
+        refs=refs,
+        signature=sign(
+            tmp_path / "verifier", "fact", digest([key, start, end, refs, value])
+        ),
+    )
+    (tmp_path / (key + ".json")).write_text(json.dumps(data))
+
+    def get(path):
+        if path.startswith("git/ref/"):
+            ref = "refs/" + path.removeprefix("git/ref/")
+            return dict(
+                ref=ref,
+                object=dict(
+                    type="commit", sha="e" * 40 if fault == "stale" else refs[ref]
+                ),
+            )
+        if path == "pulls/1":
+            return dict(
+                number=1,
+                merged=True,
+                merge_commit_sha=refs[d.code_ref],
+                head=dict(
+                    sha="e" * 40 if fault == "wrong-head" else head,
+                    repo=dict(id=20 if fault == "foreign" else d.repository_id),
+                ),
+                base=dict(ref="main", repo=dict(id=d.repository_id)),
+            )
+        assert path == "commits/" + refs[d.code_ref]
+        return dict(
+            parents=[dict(sha=base), dict(sha=base if fault == "bad-parents" else head)]
+        )
+
+    w = Witness(d, "op", None, k, tmp_path, tmp_path / "reader")
+    if fault == "success":
+        assert w._fact(request, get) == value
+    else:
+        with pytest.raises(Hold):
+            w._fact(request, get)
+
+
+def test_wrong_remote_or_multiple_urls(monkeypatch, rig):
+    import aitm_github.connection as ac
+
+    x = rig
+    monkeypatch.undo()
+    x.anchor.code_remote = "origin"
+    x.anchor.repository.root = x.tmp_path
+    monkeypatch.setattr(ac, "_active_installation", lambda _: (x.anchor, None))
+    monkeypatch.setattr(ac, "Repository", lambda *a: None)
+    local = replace(x.local, remote_url="git@github.com:other/team.git")
+    for urls in ["wrong", local.remote_url + "\nsecond"]:
+        monkeypatch.setattr(
+            ac.subprocess, "run", lambda *a, **kw: NS(stdout=urls.encode())
+        )
+        with pytest.raises(Hold):
+            local.resolve()
diff --git a/packages/aitm-github/tests/test_connection_fields.py b/packages/aitm-github/tests/test_connection_fields.py
new file mode 100644
index 000000000..a10081eb4
--- /dev/null
+++ b/packages/aitm-github/tests/test_connection_fields.py
@@ -0,0 +1,147 @@
+"""Only the two approved absent projections of a published refinement."""
+
+from dataclasses import replace
+
+import pytest
+from aitm_core.providers.housekeeping import Hold
+from test_configured import Project, destination
+
+from aitm_github.configured import Route
+from aitm_github.configured_board import Board
+from aitm_github.connection_entry import refine
+
+
+class Fixture(Project):
+    fresh = True
+    receipt = True
+
+    def get(self, r):
+        if r[0] == "refinement":
+            return self.fresh and r[5] == "published"
+        if r[0] == "receipt" and not self.receipt:
+            return False
+        return super().get(r)
+
+
+def item(story):
+    op = Fixture(destination())
+    original = op.get
+
+    def read(request):
+        data = original(request)
+        if request[0] == "graphql":
+            data["data"]["repository"]["issue"]["number"] = story
+        return data
+
+    op.get = read
+    board = Board(Route(op.d, op, "create", "bot"), story, "I")
+    board.join()
+    board.transition("item", None, "d")
+    op.writes.clear()
+    return board, dict(
+        mode="initialize",
+        field="size",
+        value="S",
+        item="item",
+        status="d",
+        basis="hours",
+        publication="published",
+        W=True,
+    )
+
+
+def test_four_effects_and_fifth_refused():
+    total = 0
+    for story in (101, 102):
+        board, a = item(story)
+        op = board.route.operator
+        assert refine(board, a) == "verified"
+        b = a | dict(field="estimate", value=2.5)
+        assert refine(board, b) == "verified"
+        assert refine(board, b | dict(mode="audit-field")) == "verified"
+        assert refine(board, a) == "verified"
+        # Same subject, new grant and missing value still cannot be initialized twice.
+        op.items[0]["fieldValues"]["nodes"] = [op.values[0]]
+        op.items[0]["fieldValues"]["totalCount"] = 1
+        with pytest.raises(Hold):
+            refine(replace(board, route=replace(board.route, operation="another")), a)
+        total += len(op.writes)
+    assert total == 4
+
+
+@pytest.mark.parametrize(
+    "case",
+    [
+        "stale",
+        "race",
+        "no-W",
+        "partial",
+        "no-exclusion",
+        "foreign",
+        "bad-value",
+        "audit",
+    ],
+)
+def test_no_ambiguous_send(case):
+    board, a = item(101)
+    op = board.route.operator
+    if case == "stale":
+        op.fresh = False
+    if case == "no-W":
+        a["W"] = False
+    if case == "foreign":
+        a["item"] = "foreign"
+    if case == "no-exclusion":
+        op.exclusive = lambda e: False
+    if case == "bad-value":
+        a.update(field="estimate", value=True)
+    if case == "partial":
+        op.items[0]["fieldValues"]["pageInfo"]["hasNextPage"] = True
+    if case == "race":
+
+        def consume(key, fp):
+            op.fresh = False
+            return True
+
+        op.consume = consume
+    if case == "audit":
+        a["mode"] = "audit-field"
+    with pytest.raises(Hold):
+        refine(board, a)
+    assert not op.writes
+
+
+def test_claimed_equal_without_receipt_and_unclaimed_equal():
+    board, a = item(101)
+    op = board.route.operator
+    assert refine(board, a) == "verified"
+    op.receipt = False
+    with pytest.raises(Hold):
+        refine(board, a)
+    op.claims.clear()
+    assert refine(board, a) == "unchanged"
+    b = a | dict(field="estimate", value=1)
+    op.receipt = True
+    assert refine(board, b) == "verified"
+    with pytest.raises(Hold):
+        refine(board, b | dict(value=2))
+    assert len(op.writes) == 2
+
+
+def test_lost_reply_reconciled_once():
+    board, a = item(101)
+    op = board.route.operator
+    original = op.exchange
+
+    def lose(actor, m, path, body):
+        result = original(actor, m, path, body)
+        if op.writes:
+            raise TimeoutError
+        return result
+
+    op.exchange = lose
+    with pytest.raises(TimeoutError):
+        refine(board, a)
+    op.exchange = original
+    assert refine(board, a) == "verified"
+    assert len(op.writes) == 1
diff --git a/packages/aitm-github/tests/test_connection_session.py b/packages/aitm-github/tests/test_connection_session.py
new file mode 100644
index 000000000..047a11cb5
--- /dev/null
+++ b/packages/aitm-github/tests/test_connection_session.py
@@ -0,0 +1,138 @@
+from dataclasses import asdict
+from types import SimpleNamespace as NS
+
+import pytest
+from aitm_core.machine.housekeeping import CHECKS
+from aitm_core.managed.lifecycle_runtime import HostedPhaseRequest
+from aitm_core.providers.housekeeping import Hold
+from test_configured import terminal
+
+from aitm_github.adoption import authorized_session, runtime
+from aitm_github.configured_close import Close
+from aitm_github.connection_session import Session
+
+
+def fixture(monkeypatch, mode="signoff"):
+    scope, op, t = terminal()
+    route = t.host.route
+    anchor = op.installation()
+    anchor.repository = NS(tip=lambda: NS(revision="tip"))
+    anchor.code_remote = "origin"
+    policy = NS(
+        source=NS(digest=scope.policy),
+        workflow=NS(digest=scope.workflow),
+        revision="rev",
+    )
+    op.local = NS(resolve=lambda: (anchor, policy))
+    op.route = route
+    op.schedule = NS(parent=100, leaf=101, basis="tip")
+    op.pin = "pin"
+    get = op.get
+    op.permit_phase = True
+
+    def read(r):
+        if r[0] == "phase":
+            return op.permit_phase
+        if r[0] == "native":
+            return dict(accepted={"ledger": [1]}, observed={})
+        if r[0] == "merge":
+            return dict(merge="merge", review="xpr", ci="ci", result="4" * 40)
+        return get(r)
+
+    op.get = read
+    lease = NS(
+        identity="binding", generation=scope.generation, session="test", active=True
+    )
+    monkeypatch.setattr(
+        "aitm_github.connection_session.Workspace", lambda _: NS(lookup=lambda _: lease)
+    )
+    action = dict(
+        mode=mode,
+        story=scope.story,
+        binding="binding",
+        generation=scope.generation,
+        session="test",
+        slots=[["onEnter", key] for key in CHECKS],
+        scope=asdict(scope),
+        issue="I",
+        previous="d",
+        terminal="z",
+        review="accepted",
+        base="1" * 40,
+    )
+    return Session(op, action), scope, op
+
+
+def test_signoff_and_unmounted_refusal(monkeypatch):
+    session, s, op = fixture(monkeypatch)
+    req = HostedPhaseRequest("signoff", s.story, "binding", s.generation, "test")
+    with pytest.raises(Hold):
+        session.coordinator(req)
+    with authorized_session(session):
+        assert type(session.coordinator(req)) is Close
+        with pytest.raises(Hold):
+            session.phase(
+                HostedPhaseRequest("test", s.story, "binding", s.generation, "test")
+            )
+        host = (
+            runtime(session.anchor, session.policy)
+            .resolve_hosted_phase(req)
+            .ports.housekeeping
+        )
+        assert type(host.host) is Close
+        native = host.host.native
+        request = NS(
+            life=NS(story_id=s.story),
+            retro=NS(digest=s.evidence),
+            policy=s.policy,
+            generation=s.generation,
+            slots=(),
+            operation="signoff",
+            outcome="delivered",
+            reversal=False,
+        )
+        with pytest.raises(Hold):
+            native.resolve(request)
+        request.slots = tuple(("onEnter", key) for key in reversed(CHECKS))
+        with pytest.raises(Hold):
+            native.resolve(request)
+        request.slots = tuple(("onEnter", key) for key in CHECKS)
+        assert native.resolve(request) == s
+        assert native.authenticate(native.read(request, "ledger"))
+        op.ready = False
+        with pytest.raises(Hold):
+            host.finish(s, "signoff")
+        assert len(op.writes) == 2
+        op.ready = True
+        assert host.finish(s, "signoff")
+        assert len(op.writes) == 4
+    with pytest.raises(Hold):
+        host.finish(s, "signoff")
+
+
+def test_merge_lease_and_revision(monkeypatch):
+    from aitm_core.models.config import DeliveryTarget
+
+    session, s, op = fixture(monkeypatch, "deliver")
+    request = NS(
+        binding="binding",
+        generation=s.generation,
+        session="test",
+        planning="tip",
+        operation_id="c" * 64,
+        matches=lambda *args: True,
+        inputs=NS(
+            review=NS(story=s.story, review_id="accepted", reviewed=NS(head="2" * 40)),
+            previous_target="1" * 40,
+            target=DeliveryTarget(repository=s.repo, ref=op.d.code_ref),
+        ),
+    )
+    with authorized_session(session):
+        assert session.observe_ordinary_merge(request).observation.result == "4" * 40
+        for key in ("generation", "planning", "binding"):
+            altered = NS(**(vars(request) | {key: "wrong"}))
+            with pytest.raises(Hold):
+                session.observe_ordinary_merge(altered)
+        request.inputs.review.review_id = "wrong"
+        with pytest.raises(Hold):
+            session.observe_ordinary_merge(request)
diff --git a/tools/ci/external_call_policy.json b/tools/ci/external_call_policy.json
index 4822fd0fb..3fb1d84c4 100644
--- a/tools/ci/external_call_policy.json
+++ b/tools/ci/external_call_policy.json
@@ -5,0 +6,14 @@
+    {"site": ["packages/aitm-github/src/aitm_github/connection.py", "Connection._live", "filesystem", "2b460ba3bbbace325a71ffff3c2db3ff42d989376f2dbc766911019a959be9f5"], "reason": "Read the operator active pin for schedule revocation."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection.py", "Local.resolve", "git", "7d9addfa1879d2e8b68eed7442247c61bc1f7782fa761f9bc732da5e1fadaa77"], "reason": "Read local Git remote configuration to verify the installation destination."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection.py", "Local.resolve", "process", "7d9addfa1879d2e8b68eed7442247c61bc1f7782fa761f9bc732da5e1fadaa77"], "reason": "Read local Git remote configuration to verify the installation destination."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection_reader.py", "Witness._fact", "filesystem", "55b0e8e4404278735302c9cb3b8fc7a62a6d3e1e7bcf4b292b9e023b28fcd565"], "reason": "Read the operation-specific signed verifier fact by digest."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection_trust.py", "Credential._call", "http", "1b101e8b929d2a632fc342498b4e793db9ee125a4d06f266d60ac16a204f0b05"], "reason": "Use the GitHub HTTPS API for scoped authenticated requests and bounded replies."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection_trust.py", "Credential._call", "http", "6f6dfc5d9ca0e6af32104fe25bff5e17b4c8076d0c8eca64fd3672be8e9c74f2"], "reason": "Use the GitHub HTTPS API for scoped authenticated requests and bounded replies."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection_trust.py", "Credential._call", "http", "a0dd668d5311107e5831d7004aab3343b298bf3e5c2bf6ee6b40e52c4d9ca767"], "reason": "Use the GitHub HTTPS API for scoped authenticated requests and bounded replies."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection_trust.py", "Journal.create", "filesystem", "ab46f81d7821dde359bbe8a2804deb374aa0f7b2323e482fd3dd793525e7eb73"], "reason": "Initialize an exclusive private installation journal during explicit setup."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection_trust.py", "Journal.create", "sqlite", "12ae938fcd2357a784134579f920d887058645bfff4677cbe7c655c6eba574d0"], "reason": "Initialize an exclusive private installation journal during explicit setup."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection_trust.py", "Journal.opened", "sqlite", "2d609170ddd132a648342f808a53a7393fb0a0ea47bc2b76e591184925f9d9b2"], "reason": "Open the existing private SQLite journal in read-write mode for durable claims."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection_trust.py", "checked", "filesystem", "f35916bc21a833a57a0dd89398b2dab5479cd1f3ef04b46f456d03ce95b67eac"], "reason": "Verify the configured executable digest before dispatch."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection_trust.py", "command", "process", "09f22b6dcb30711e5748a2ddc4e8c7aaf2a9763f8ce273d6d04cff380a463208"], "reason": "Invoke operator helpers and signature verification with bounded execution and explicit environment."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection_trust.py", "verify", "filesystem", "4bdf41ea590c20cb53ee1891436084dfc7bea22ab1539eb6e966bf0848ccd3b6"], "reason": "Write ephemeral allowed signer and detached signature inputs for verification."},
+    {"site": ["packages/aitm-github/src/aitm_github/connection_trust.py", "verify", "filesystem", "b1588c76fe51ec1f033b1e1b5f3f5de441ae17bc3f70d96008ebe8dffc85ddec"], "reason": "Write ephemeral allowed signer and detached signature inputs for verification."},
End exact diff. Supporting accepted plan and local results (precede CI-only test routing adjustment).
# #1458 · Local implementation order

Use local base 472dea82899fd2ee66372bb458ecd3c8c243555a, planning 5894ae11db27a880361927d34d3ae791d3c8ca08. Reuse #1457 interfaces and test patterns only. Approval covers up to 19 active hours for the production connection. Keep this entire pass local, network denied for tests, dummy credentials and newly generated test-only SSH keys in private temporary directories. No production account inspection, service, migration, activation or PR. Any future head needs its own exact passing review. Stop at the first unsatisfied prerequisite or budget limit. Track elapsed and review usage separately.

1. **Trust and transport, 3 hours.** Start failing isolated tests in packages/aitm-github/tests. Add focused modules beside configured.py. Use immutable Python inputs from a trusted launcher outside the candidate. A signed canonical schedule binds full Destination, exact operation and action digest, deployment inputs including code revision, remote identities, private persistent journal identity, exact executable and account selectors, reader selector, UTC bounds and unique grant. Check an owner-controlled active schedule digest for revocation, no stale defaults. Use SSH signatures over domain-separated digests with pinned distinct public keys. Do not let a schedule choose its own trust root. Load Core active installation and policy, match refs, remote fetch and push URLs, release and workflow. Limit calls to known GitHub.com endpoints, explicit account-specific gh auth token extraction in a clean environment, verify viewer identity using that token, direct HTTPS with timeout, bounded JSON and no redirect/retry. No secret returned to caller, logs or Git. Prove missing trust, expired authority, wrong identity, URL, permissions, policy, HTTP errors and redirects hold.
2. **Independent observations and journal, 4 hours.** Implement the configured Operator and reader command. Writer sends destination, operation, typed request and nonce to a pinned isolated reader over stdin. Reader checks its own trusted configuration, validates request shape and read-only allowlist, obtains independent authenticated bot observations and signs the Route read digest. Require fresh independently signed verifier facts for non-API answers such as plan entry, publication, attribution, policy, native scope and lifecycle. Bind request, scope, value, expiry and live repository branch tips. Require matching current evidence and deny unapproved or stale values. The verifier is a separate existing operational role that supplies signed conclusions, never a candidate callback. No signing of arbitrary input. Use owner-issued exact Effect permits and separate fresh effect-bound writer exclusion evidence. Verify at the last send boundary. Durable SQLite single-insert claim under stable logical key in the same pre-established owner-controlled database, synchronous commit before network, one invocation-local matching dispatch, no reuse after failure. Pin the journal identity and refuse absence or replacement. Retain signed receipt proof, never infer success from a claim. Test replay, wrong role, expiry, concurrent collision, revoked window, wrong body, lost reply, fresh process and no second send. First prove synthetic issuance and recovery before extending.
3. **Mounted entry and native adapters, 6 hours.** Expose a documented installed Python entry, no dynamic imports from the candidate. Dispatch only exact approved command shapes and signed bound inputs. Use IssueHost.issuer with main(draft_issuer=...) or main(plan_entry_issuer=...), separate Reader with Grant on resume, IssueHost.link, Board.join and transition. Scope by the approved parent or plan-entry identity before issuance and exact subject thereafter. Compose authorized_session with explicit hosted phase requests and managed access, signed pickup evidence, candidate verification based on current Core capture and independent hosted observation, typed OrdinaryMergeReceipt for the exact reviewed request and fresh PR/CI evidence. Supply Native housekeeping receipts from verified signed snapshots bound to exact scope and operation. Mount configured Close through project_ports and provide post-publication audit. Preserve Core final authority and hold missing evidence. Check mismatched leases, capture, PR, scope, generation, incomplete close, prior publication, restart and session teardown. No automatic PR actions or new workflow labels.
4. **Refinement, 1.5 hours.** Add a dedicated guarded operation using the installed GraphQL SET primitive. Bind authorized pair, field, native publication, basis, value, item and expected status. Stable claim key per item and field across restarts and grants. Check numeric type, configured option, current native values and complete Project reads. Require W and current exclusion for absence, refresh immediately before dispatch, independently verify and retain attribution. Test absent, equal, partial, already claimed, conflicting, stale, raced, expired, lost reply and post-publication recheck. No generic field editor.
5. **Verification and review, 4.5 hours including earlier reviews.** Reuse existing configured provider tests. Run targeted and package suites, formatting, lint and diff checks. Build and inspect a wheel offline, run installed synthetic connections outside the source tree with no network. Include real SSH verification, independent reader boundary and durable restart tests. Use stubs for GitHub and grants with no hosted credit. Record exact commands, build and source hashes, expected/actual outcomes, tests and gaps, elapsed effort and usage. Obtain direct Grok 4.7 High XPR of the exact local results including implementation diff, after separate accepted design and plan reviews. Record each response and author disposition, validate portable bundles and retain on local planning. Renew acceptance on changes, maximum twenty rounds per target. No branch push. Return held for separate authorization of any hosted work and future qualification, including proof of actual signer isolation, exclusion and external verifier evidence.

### Admission and recovery details

The trusted owner provides verification keys and selector paths independently of submitted inputs. Use explicit canonical versioned domains for owner schedule, existing permit, verifier facts and reader responses. Match signed schedule to the exact approved action including subject or issuance reservation identity, planning basis, lease where applicable, destination and permit fingerprints. Pre-authorize known effects only. When creation IDs, Core-generated bindings or publication tips are unknown, hold for freshly issued exact authority and reconcile under the retained logical key. Do not guess a future subject. Use exact current signed independent tips for advancing publication where separately authorized. Reject any evidence for another operation. Never store private keys or credentials in receipts.

Record full effect preimage, permit, schedule identity and key in the transaction. Validate a matching single-use pending dispatch, authenticated primary, exact method, path and body, current selection and fresh signed effect-specific writer suppression even for mutations with exclusive flag false, immediately before the network write. Gate reads independently of mutations. Receipt evidence must be signed and attributable independently of the claim, retained with its nonce and actual observed state. An uncertain result is never permission to dispatch. Audit after publication, require separately authorized forward recovery on drift, and retain the last verified result.

### Protocol implementation checkpoints

Load the finite externally signed permit bundle before Core. Implement Operator.permit as a verified exact lookup, caching matching preimages by key and fingerprint. No signer in the writer. Use installed source.digest for requests and effect identity. Operator.consume resolves that cache, inserts the complete row and arms an invocation-local row reference only after commit. Operator.lookup projects fingerprint only. A restart reads the full row without arming. At exchange remove the reference before checking a mutation, match the full stored row to current scope and request and refuse direct unclaimed, stale or replayed sends. Check post-claim revocation and retain a hold without rearming. Effect-specific exclusion uses the independent verifier's signed, short-lived assertion over the exact fingerprint, current tips and scoped operational window. It is operational evidence, never a claim of GitHub atomicity.

Use a Route subclass that disarms in finally on _send exit, including a failed post-claim check. Classify the exact GET repository and POST _SCHEMA reads before touching the reference. These writer reads neither need nor consume a claim. Independent board and option reads use the reader. Permit bundle, lookup, claim and exchange all require the selected primary. Test the actual pre-consume and post-consume read sequence, forbidden bot sends and abort before exchange.

### Explicit acceptance constraints

- Pin distinct owner, reader and verifier public keys in protected configuration outside the schedule. No trust roots supplied by the schedule or request. Version the new schedule and verifier fact domains. Preserve the existing Route digests exactly, using source.digest. Permit input is digest(["permit", fingerprint, expires]). Read input is digest(["read", pin, value]) where pin is digest([asdict(destination), operation, reader, request, nonce]). Return true only after independent verification of those inputs. Installed issue_options calls snapshot then Route.read then observe, never writer exchange.
- Exercise missing-session refusal for configured Close. Leave legacy pilot guard unchanged and unreachable. Stop and record any trace into that path.
- One authorized pair, one item per issue and two absence writes per item at most, four total. Refuse a fifth attempt, claimed equal without attributable receipt, partial, conflict or ambiguity. Equal with no claim means zero sends and no invented receipt. Test each.
- Only the first parent and its one leaf. Core owns publication, all fourteen configured adoption checks per subject and separate terminal validation. Preserve dependency relationships and Blocked-By. No general-purpose write entry point.

### Installed first-issuance correction within the same budget

Test real Core identity generation with an installed CLI on fresh file-only Git fixtures. Keep Core and old marker behavior unchanged. Add one payload method seam on the existing issuer and launcher-specific draft and entry subclasses. Build the approved creation request using source.digest over a distinct version, configured destination, issuer namespace, approved intent including a preselected UUID4 hex operation ID and semantic key. Expose the deterministic request to the approver. Validate actual intent equality except Core-generated operation ID as already enforced. Require independent signed evidence binding the actual retained reservation and exact first dispatch claim to this approved marker and namespace, including issuer, key and token, before dispatch or reconciliation. Check fresh publication and eligibility under the separate verifier account. Persist the binding digest uniquely per semantic key with signed proof and reject changes, absent or foreign history and duplicate attempts. Verify no fallback to old marker on observation. The launcher must not arm a send through resume. Test changed claim, lost reply, independent read and no resend. Use the same approved plan and action scope, no Core changes, no live proof or additional budget.
# #1458 · Installed production connection, disconnected implementation results

Scope covers the local Python connection only. Codex authored the implementation. Direct Grok 4.7 High is the independent reviewer. Earlier reviews of the activation proposal and #1457 fixture confer no acceptance here. No permission or credit for live operations. This is not a PR-head review.

## Reviewed inputs

Local trunk 472dea82899fd2ee66372bb458ecd3c8c243555a and planning 5894ae11db27a880361927d34d3ae791d3c8ca08. [Design](../design/connection.md) and [plan](connection.md) were renewed after tracing Core's runtime-generated claim. Both renewed targets passed in separate fresh sessions. Preceding bundles preserve the original decisions. The approval-stable launcher marker and independent runtime claim binding are specific to this entry. Existing issuers and Core retain their original behavior.

The operator loads external approval, checks the installed profile and both roles, records a complete claim before one dispatch, and retains independently signed evidence. The mounted entry supplies Core issuers, projection recovery, installed lifecycle access and configured Close. The user supplies the actual account profiles, operational suppression evidence, approved inputs, trusted launchers and separate signing authorities. No vendor credentials or selected destinations are included.

## Checks

The source-only test run without installed extension metadata failed discovery. Rebuilt offline in a clean Python 3.13.9 environment with the reviewed Core wheel. Ran the package tests against the installed candidate outside the checkout, under OS network denial. All 35 provider Python files matched source, wheel and environment. Ruff lint and format checks and source diff whitespace check passed. Earlier red checks included missing modules, SSH newline handling and missing admission checks. Removing an issue permit now refuses before Core can publish a reservation.

Expected and observed in fresh file-only Git with synthetic authority and an isolated reader process:

- A real installed graduation command creates a reservation and random first claim. A simulated lost HTTP reply leaves the command pending. Recovery in a new process observes the same single issue and verifies publication. It still reports the outstanding Project action.
- Separate membership and initial status effects each send once. A separate signed acknowledgement route rechecks the publication, membership, status and receipts. The final resume leaves no pending projection and does not change the published tip.
- The current package tests exercise the child issuer, signed observations, refusal of stale or conflicting evidence, exact field initialization limits, claim races, session and closeout controls, manual merge inputs and installed provider regressions. The CLI replay covers the parent and its initial Project projection only. The leaf and later phases have isolated test coverage. No full real cycle is claimed.

The fixture substitutes GitHub replies and file remotes, verifies the file destinations before substituting routing URLs and uses a test observer in a separate process. The production Witness is checked separately with fake API data and fresh signatures. Real SSH operations use synthetic keys. No credentials, raw transport logs or signing keys are in this packet. No production hosted reads, test mutations, deployment, Git publication to a shared remote, board changes or CI. The scripts in the evidence directory are disconnected test drivers only.

## Holds

The independently supplied verifier must be able to attest the freshly published Core claim and subsequent exact effects in time. No assumption that an operator or verifier is available at the real installation. Verify actual isolation, key custody, bot scope, effective access, current refs and policy, exclusive operational ownership and fact supply under separate authority before activation. A stale or missing fact can leave an unresolved Core claim. Hold and reconcile. Do not resend, improvise signer infrastructure or weaken guards. Missing conditional Project updates still carry the acknowledged lost-edit risk. No approval to initialize fields. Require later independent exact PR-head XPR, normal CI, reviewer and verifier gates, followed by separately authorized qualification and activation. Keep the story open.

## Exact result and evidence manifest

~~~
Candidate tree f76a8ad71bc0deb73bb320de45e8bb27414a8f35
62f808c9ace1891a3513eaf22823d2896469f2b946d202524114f00f37e1809a  candidate.diff
7ba17c83de1e1030f3fe972090beb5b193d5d31df54924c7e2a6487e53cb620c  docs/design.md
d28f7df17ac2f7ee0417a83a24a40047e152de1d553768ff3893b9c1f6b38817  docs/plan.md
d062a0e37e0efb9261344b64bc538d9c42b23cc8be6352cc9e0744f4a2d1b1e7  aitm_github-0.2.0-py3-none-any.whl
7ba6c97ffef3698fbf6418959c1113dba82dbf70e3c5c7678f01e98fc224d8a0  aitm_core-0.1.0-py3-none-any.whl
775 passed in 9.78s
Verified 1 issue, 1 binding, 3 unique claims matching 3 simulated sends, no resend.
Signed observation artifacts retained privately: 11
Planning publication and unchanged final tip 65d2eb8c24a6bfae9b9c7386a3cdd72a8e8a0b4c
Final acknowledgement verified pending []
Measurement window started 2026-12-27 00:37:30 UTC. Evidence cutoff 2026-12-27T01:22:42Z. Elapsed includes waiting on reviews.
b61e739b1197c548443490278c81d3ca5cd905347a6505bd46e499b8b31d52b8  ./check.txt
a4f9aacfa772040abd7d92e05462e77f50225876bbc3167c869e9307dbca8944  ./checkproof.py
772fd7c6b4360d49a9604b607e587237431035ee10cb6589b4056791f26bddac  ./current-offline
30f04996f66cdb340fb773f89882f35607ec72dc33ee9a10e3c2a2ed39215859  ./current-replay
bc66d0d41e2646735a494f893db2e15484a48794f53b893d24f659e0ca2c4bbe  ./current-suite
af55dec898f294d0075bc3bbcfa77a52b5e672769e50294dc6ada27f661fc21b  ./fixture/attempt.py
99ae65e74f650ca595aed96f79900cfbb4dc5ee278fb09a13145059165cd43f7  ./fixture/board.py
bdf02b757e8b8d78b1e5aafb40c5aeb743d54968e20af7934c05af471263e0b6  ./fixture/boardread.py
420a7623aafa64839e4d422bc54a3444a41c1188518be6197999c691e49dd525  ./fixture/ignore
df7bf6865087f702c34d406bbfa9ca9ca1573cab6903aef1b520185a38104049  ./fixture/init.py
3a50b2f9b97f3767bc0afa5e2648b9a27b3d0f9c5e972400cee4d4665bf5da5c  ./fixture/watch.py
f6026cfda11a61adc9cd9800743bf1443bc33c606103282927ae67d14625dc25  ./rebuild
1082518903e300a73ca8613fff149553f15b1d1a8cfa54377ae46eadb4c94925  ./testsuite.log
f17a3de6f2d0711a118abe15596ec015a540c66e02582b8cf1e88e75681f2477  ./trial2-ack.txt
bd6f62e7f9f13c2ab70c0c152c2d424beb6849b397628e0d30a7779272261ee2  ./trial2-init.txt
113c006ca5ee388123fc28a403a80c19b75eaca86b0c6a3b263206a337ba0563  ./trial2-issue.txt
2f3cacea8e7a878fd9dc4d2d82ac5eaddcb10acbbfd28535fc1c4019b2af6f27  ./trial2-join.txt
ef2c5d0892b253f704537d23f89fb6c043be6d5f013c2edb04bb506b932fdeff  ./trial2-resume.txt
844f275239bd6621303aaeecf7af07cd0561550ed76c03663e7ddd64356b1045  ./trial2-transition.txt
~~~
Formal exact PR #1466 XPR round 2. Review both parts for correctness, safety, regression, scope and tests including CI job split (legacy pinned Core lacks new APIs). Trusted verification follows. No live qualification or authority. State ACCEPT or REVISE naming exact base 472dea82899fd2ee66372bb458ecd3c8c243555a head 7788f9402a4cf5c6b8e71b6e8ef1efab581f02b8 tree e06cfb0d7ace0e9d117e55441d51fabd1c132c5e. Give actionable finding IDs or explicitly none and confirm END-1466. No tools or delegation. END-1466
