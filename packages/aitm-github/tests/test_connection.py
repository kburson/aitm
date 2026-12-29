"""Connection contract with external effects replaced at the transport boundary."""

import json
import subprocess
from dataclasses import asdict, replace
from hashlib import sha256
from pathlib import Path
from time import time
from types import SimpleNamespace as NS

import pytest
from aitm_core.providers.housekeeping import Hold
from test_configured import Fake, destination
from test_issuance import CLAIM, TARGET, reservation

from aitm_github.backlog import Backlog
from aitm_github.configured import Effect, Permit, Route
from aitm_github.configured_issues import IssueHost
from aitm_github.connection import Connection, Local, Schedule
from aitm_github.connection_issuer import approved_request, scoped
from aitm_github.connection_trust import Credential, Journal, Keys, sign_read, verify
from aitm_github.source import digest


def keys(folder):
    for role in ("owner", "reader", "verifier"):
        subprocess.run(
            [
                "/usr/bin/ssh-keygen",
                "-q",
                "-t",
                "ed25519",
                "-N",
                "",
                "-f",
                str(folder / role),
            ],
            check=True,
        )
    return Keys(
        *(
            (folder / (r + ".pub")).read_text().split()[1]
            for r in ("owner", "reader", "verifier")
        )
    )


def test_domain_and_key_separation(tmp_path):
    k = keys(tmp_path)
    pin = digest(["read", "challenge", True])
    sig = sign_read(tmp_path / "reader", pin)
    assert verify(k.reader, "read", pin, sig)
    assert not verify(k.owner, "read", pin, sig)
    assert not verify(k.reader, "permit", pin, sig)
    assert not verify(k.reader, "read", digest(False), sig)
    with pytest.raises(Hold):
        replace(k, reader=k.owner)


def test_journal_exclusive(tmp_path):
    path = tmp_path / "journal"
    journal = Journal.create(path)
    d = destination()
    e = Effect(d, d.primary, "issue", "stable", "prior", "body", True)
    p = Permit(e.fingerprint, 123, "signed")
    assert journal.insert(e, p, "schedule")
    other = Journal(path, journal.identity)
    assert other.row("stable")["permit"]["signature"] == "signed"
    assert not other.insert(replace(e, operation="retry"), p, "later")
    assert journal.row("stable")["fingerprint"] == e.fingerprint
    with pytest.raises(Hold):
        Journal(path, "wrong").row("stable")
    path.unlink()
    with pytest.raises(Exception):
        other.row("stable")
    assert not path.exists()


def test_no_profile():
    with pytest.raises(Hold):
        Credential(Path("gh"), "untrusted", Path("profile"))


def test_reader_refuses_foreign_or_mutating_input(tmp_path):
    from types import SimpleNamespace

    from aitm_github.connection_reader import Witness

    d = replace(destination(), reader=12)
    calls = []
    w = Witness(
        d,
        "op",
        SimpleNamespace(request=lambda *a, **kw: calls.append(a)),
        keys(tmp_path),
        tmp_path,
        tmp_path / "reader",
    )
    for r in [
        ["GET", "repos/foreign/team/issues/5"],
        ["graphql", {"query": "mutation", "variables": {}}],
        ["GET", "repos/other/team/issues/../tokens"],
        ["invent", True],
    ]:
        with pytest.raises(Hold):
            w.answer([digest(__import__("dataclasses").asdict(d)), "op", r, "0" * 32])
    assert not calls


def test_missing_connection_is_closed():
    from aitm_github.adoption import runtime
    from aitm_github.connection import LocalRoute

    assert runtime(None, None) is None
    with pytest.raises(Hold):
        LocalRoute(destination(), None, "op", "bot")


def sign(path, role, pin):
    return (
        subprocess.check_output(
            [
                "/usr/bin/ssh-keygen",
                "-Y",
                "sign",
                "-q",
                "-n",
                "aitm-" + role,
                "-f",
                str(path),
                "-",
            ],
            input=pin.encode(),
        )
        .decode()
        .strip()
    )


@pytest.fixture
def rig(tmp_path, monkeypatch, request):
    kind = getattr(request, "param", "epic")
    d = replace(destination(), reader=12)
    host = Fake(d)
    exe = tmp_path / "unused"
    exe.write_text("stub")
    checksum = sha256(exe.read_bytes()).hexdigest()
    local = Local(
        d,
        keys(tmp_path),
        Credential(exe, checksum, tmp_path),
        exe,
        checksum,
        Journal.create(tmp_path / "ledger"),
        tmp_path / "active",
        "url",
        "revision",
    )
    anchor = host.installation()
    anchor.repository = NS(tip=lambda: NS(revision="basis"))
    monkeypatch.setattr(Local, "resolve", lambda _: (anchor, None))
    opt = NS(allow=True, after=lambda: None, receipt=True)

    def request(self, actor, m, p, b=None, gate=None, **kw):
        if gate:
            if m == "POST" and p != "graphql":
                opt.after()
            gate()
        return host.exchange(actor, m, p, b)

    monkeypatch.setattr(Credential, "request", request)

    def observe(args, data):
        target, op, r, nonce = json.loads(data)
        if r[0] in ("issuance", "prior"):
            value = True
        elif r[0] == "exclusive":
            value = opt.allow
        elif r[0] == "receipt":
            value = opt.receipt and any(
                digest([m, p, b]) == r[4] for _, m, p, b in host.writes
            )
        else:
            value = host.get(r)
        pin = digest([asdict(d), op, d.reader, r, nonce])
        return json.dumps(
            [value, sign_read(tmp_path / "reader", digest(["read", pin, value]))]
        ).encode()

    monkeypatch.setattr("aitm_github.connection.command", observe)
    approval = __import__("uuid").uuid4().hex
    route = Route(d, host, approval, "primary")
    res = reservation(
        Backlog(IssueHost(route)),
        operation_id=approval,
        delivery_target=TARGET.model_copy(
            update={"repository": d.repository, "ref": d.code_ref}
        ),
        kind=kind,
    )
    _, body = approved_request(d, res.intent)
    path = "repos/" + d.repository + "/issues"
    effect = Effect(
        d,
        d.primary,
        approval,
        route.claim_key("draft:" + res.key),
        digest(["absent", body["body"]]),
        digest(["POST", path, body]),
        False,
    )
    end = int(time()) + 120
    permit = Permit(
        effect.fingerprint,
        end,
        sign(tmp_path / "owner", "permit", digest(["permit", effect.fingerprint, end])),
    )
    action = ["parent", res.intent.model_dump(mode="json")]
    s = Schedule(
        "test",
        approval,
        end - 130,
        end,
        "basis",
        digest(action),
        None,
        None,
        ((effect, permit),),
    )
    sig = sign(tmp_path / "owner", "schedule", s.pin(local))
    local.active_file.write_text(s.pin(local))

    def start():
        return Connection(local, s, sig, action)

    return NS(**locals())


def test_real_claim_lost_reply(rig):
    x = rig
    x.host.drop = True
    issuer = scoped(x.start(), x.res.intent)
    assert issuer.dispatch(x.res, CLAIM).status == "uncertain"
    assert len(x.host.writes) == 1
    again = x.start()
    assert again.lookup(x.effect.key) == x.effect.fingerprint
    with pytest.raises(Hold):
        again.exchange(x.d.primary, "POST", x.path, x.body)
    recovered = scoped(again, x.res.intent)
    assert recovered.observe(x.res, CLAIM).result.issue.number == 101
    x.opt.receipt = False
    assert recovered.observe(x.res, CLAIM).result.status == "uncertain"
    assert len(x.host.writes) == 1


def test_unclaimed_and_revoked(rig):
    x = rig
    op = x.start()
    for actor in (x.d.bot, x.d.primary):
        with pytest.raises(Hold):
            op.exchange(actor, "POST", x.path, x.body)
    x.opt.allow = False
    assert scoped(op, x.res.intent).dispatch(x.res, CLAIM).status == "uncertain"
    assert op.lookup(x.effect.key) is None
    x.opt.allow = True
    x.opt.after = lambda: x.local.active_file.write_text("revoked")
    assert scoped(op, x.res.intent).dispatch(x.res, CLAIM).status == "uncertain"
    assert x.local.journal.row(x.effect.key)
    assert not x.host.writes and op.armed is None


def test_claim_visible_after_process_exit(rig):
    import sys

    x = rig
    x.host.drop = True
    issuer = scoped(x.start(), x.res.intent)
    assert issuer.dispatch(x.res, CLAIM).status == "uncertain"
    j = x.local.journal
    code = """
import sys
from pathlib import Path
from aitm_github.connection_trust import Journal
from aitm_github.source import digest
path,identity,key,fp=sys.argv[1:]
row=Journal(Path(path),identity).row(key)
assert digest(row['effect'])==row['fingerprint']==row['permit']['fingerprint']==fp
"""
    subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            code,
            str(j.path),
            j.identity,
            x.effect.key,
            x.effect.fingerprint,
        ],
        check=True,
    )
    assert (
        scoped(x.start(), x.res.intent).observe(x.res, CLAIM).result.issue.number == 101
    )
    assert len(x.host.writes) == 1


def test_launcher_refuses_unbound_action(rig):
    from aitm_github.connection_entry import run

    x = rig
    with pytest.raises(Hold):
        run(x.local, x.s, x.sig, {"mode": "close", "story": 101})
    assert not x.host.writes


def test_no_mounted_close(rig):
    from aitm_github.adoption import current
    from aitm_github.connection_session import Session
    from aitm_github.host import Unavailable

    with pytest.raises(Unavailable):
        current()
    with pytest.raises(Hold):
        Session(rig.start(), {"mode": "signoff", "story": 123})


@pytest.mark.parametrize("rig", ["epic", "story"], indirect=True)
def test_entry_projects_signed_root(rig, monkeypatch):
    from aitm_github.connection_entry import run

    x = rig
    action = {"mode": "issue", "intent": x.res.intent.model_dump(mode="json")}
    schedule = replace(x.s, action=digest(action))
    pin = schedule.pin(x.local)
    x.local.active_file.write_text(pin)
    before = __import__("sys").argv

    def core(**ports):
        import sys

        assert sys.argv == [
            "aitm",
            "--json",
            "graduate",
            "--draft",
            x.res.intent.source.entity.identity,
            "--kind",
            x.res.intent.kind,
        ]
        return ports["draft_issuer"].dispatch(x.res, CLAIM)

    monkeypatch.setattr("aitm_github.connection_entry.main", core)
    result = run(x.local, schedule, sign(x.tmp_path / "owner", "schedule", pin), action)
    assert result.status == "issued" and __import__("sys").argv is before


@pytest.mark.parametrize(
    "fault",
    [
        "body",
        "actor",
        "expiration",
        "foreign",
        "role",
        "revoked",
        "prior",
        "key",
        "journal",
    ],
)
def test_stale_authority(rig, fault):
    x = rig
    effect = x.effect
    if fault == "body":
        effect = replace(effect, request=digest("wrong"))
    if fault == "actor":
        effect = replace(effect, actor=x.d.bot)
    if fault == "foreign":
        effect = replace(effect, destination=replace(x.d, project="foreign"))
    if fault == "prior":
        effect = replace(effect, prior="changed")
    if fault == "key":
        effect = replace(effect, key="foreign")
    if fault == "journal":
        x.local.journal.path.unlink()
    deadline = x.end if fault != "expiration" else x.end - 140
    signer = "reader" if fault == "role" else "owner"
    permit = Permit(
        effect.fingerprint,
        deadline,
        sign(
            x.tmp_path / signer,
            "permit",
            digest(["permit", effect.fingerprint, deadline]),
        ),
    )
    schedule = replace(x.s, effects=((effect, permit),))
    pin = schedule.pin(x.local)
    x.local.active_file.write_text("expired" if fault == "revoked" else pin)
    try:
        op = Connection(
            x.local, schedule, sign(x.tmp_path / "owner", "schedule", pin), x.action
        )
        assert scoped(op, x.res.intent).dispatch(x.res, CLAIM).status == "uncertain"
    except Hold:
        pass
    assert x.host.writes == []


def test_account_and_no_redirect(tmp_path, monkeypatch):
    from aitm_github import connection_trust as trust

    exe = tmp_path / "gh"
    exe.write_text("unused")
    c = Credential(exe, sha256(exe.read_bytes()).hexdigest(), tmp_path)
    calls = []
    response = NS(status=200, read=lambda n: b'{"login":"other","id":11}')
    http = NS(
        request=lambda m, p, **kw: calls.append((m, p)),
        getresponse=lambda: response,
        close=lambda: None,
    )
    monkeypatch.setattr(trust, "HTTPSConnection", lambda *a, **kw: http)
    monkeypatch.setattr(trust, "command", lambda *a, **kw: b"synthetic")
    with pytest.raises(Hold):
        c.request(destination().primary, "GET", "repos/other/team")
    response.status = 302
    with pytest.raises(Hold):
        c.request(destination().primary, "GET", "repos/other/team")
    assert calls == [("GET", "/user")] * 2


def test_verifier_facts_and_nonce(tmp_path):
    from aitm_github.connection_reader import Witness

    d = replace(destination(), reader=12)
    k = keys(tmp_path)
    refs = {d.code_ref: "a" * 40, d.planning_ref: "b" * 40}

    def read(actor, m, path, *args):
        assert actor == d.bot
        if m == "POST":
            return dict(
                data=dict(
                    viewer=dict(databaseId=d.reader),
                    node=dict(
                        id=d.project,
                        number=d.number,
                        owner=dict(login=d.owner),
                        closed=False,
                        viewerCanUpdate=False,
                    ),
                )
            )
        assert m == "GET"
        if "/git/ref/" in path:
            ref = "refs/" + path.split("/git/ref/")[1]
            return {"ref": ref, "object": {"type": "commit", "sha": refs[ref]}}
        return {
            "id": d.repository_id,
            "full_name": d.repository,
            "permissions": {"push": False},
        }

    w = Witness(d, "op", NS(request=read), k, tmp_path, tmp_path / "reader")
    request = ["publication", {"revision": refs[d.planning_ref]}]
    key = digest(["aitm-fact/v1", asdict(d), "op", request])
    start = int(time()) - 1
    end = start + 90
    record = dict(
        start=start,
        end=end,
        refs=refs,
        value=True,
        signature=sign(
            tmp_path / "verifier", "fact", digest([key, start, end, refs, True])
        ),
    )
    (tmp_path / (key + ".json")).write_text(json.dumps(record))
    packet = [digest(asdict(d)), "op", request, "1" * 32]
    value, sig = w.answer(packet)
    for char in ("1", "2"):
        pin = digest([asdict(d), "op", d.reader, request, char * 32])
        assert verify(k.reader, "read", digest(["read", pin, value]), sig) == (
            char == "1"
        )
    unsigned = replace(w, keys=None, signing_key=None)
    del record["signature"]
    record["request"] = request
    path = tmp_path / (key + ".json")
    path.write_text(json.dumps(record))
    assert unsigned.answer(packet) == {"nonce": packet[-1], "value": True}
    path.write_text(json.dumps(record | {"request": ["other"]}))
    with pytest.raises(Hold):
        unsigned.answer(packet)
    path.write_text(json.dumps(record))
    refs[d.code_ref] = "f" * 40
    with pytest.raises(Hold):
        unsigned.answer(packet)


def test_runtime_token_bound_without_changing_preapproved_body(rig):
    from aitm_github.connection_issuer import scoped

    x = rig
    live = x.res.model_copy(
        update={
            "intent": x.res.intent.model_copy(update={"operation_id": "core-generated"})
        }
    )
    op = x.start()
    issuer = scoped(op, x.res.intent)
    assert issuer.dispatch(live, CLAIM).status == "issued"
    assert x.host.writes[0][-1] == x.body
    bad = CLAIM.model_copy(update={"token": "different"})
    assert scoped(x.start(), x.res.intent).observe(live, bad).result.status != "issued"
    assert len(x.host.writes) == 1


def test_signed_leaf_first_dispatch_and_recovery(rig):
    from uuid import uuid4

    from test_issuance import Server, entry_request

    x = rig
    record, claim = entry_request(Server())
    approval = uuid4().hex
    intent = record.intent.model_copy(
        update={
            "operation_id": approval,
            "issuer": x.res.intent.issuer,
            "delivery_target": x.res.intent.delivery_target,
        }
    )
    record = record.model_copy(
        update={"intent": intent.model_copy(update={"operation_id": "core-leaf"})}
    )
    _, body = approved_request(x.d, intent)
    effect = Effect(
        x.d,
        x.d.primary,
        approval,
        x.route.claim_key("plan-entry:" + record.key),
        digest(["absent", body["body"]]),
        digest(["POST", x.path, body]),
        False,
    )
    permit = Permit(
        effect.fingerprint,
        x.end,
        sign(
            x.tmp_path / "owner",
            "permit",
            digest(["permit", effect.fingerprint, x.end]),
        ),
    )
    action = {"mode": "issue", "intent": intent.model_dump(mode="json")}
    schedule = replace(
        x.s,
        parent=intent.parent,
        operation=approval,
        action=digest(action),
        effects=((effect, permit),),
    )
    pin = schedule.pin(x.local)
    x.local.active_file.write_text(pin)
    sig = sign(x.tmp_path / "owner", "schedule", pin)

    def fresh():
        return scoped(Connection(x.local, schedule, sig, action), intent)

    old = x.host.get
    x.host.get = lambda r: True if r[0] == "issue-plan-entry" else old(r)
    x.host.drop = True
    assert fresh().dispatch(record, claim).status == "uncertain"
    assert fresh().observe(record, claim).result.issue.number == 101
    assert len(x.host.writes) == 1


def test_competing_claims_are_atomic(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    j = Journal.create(tmp_path / "storage")
    d = destination()
    e = Effect(d, d.primary, "op", "k", "p", "r", True)
    p = Permit(e.fingerprint, 1, "test")
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(
            pool.map(
                lambda _: Journal(j.path, j.identity).insert(e, p, "test"), range(8)
            )
        )
    assert results.count(True) == 1


def test_missing_exact_issue_permit_stops_before_core(rig, monkeypatch):
    from aitm_github.connection_entry import run

    x = rig
    action = {"mode": "issue", "intent": x.res.intent.model_dump(mode="json")}
    schedule = replace(x.s, effects=(), action=digest(action))
    pin = schedule.pin(x.local)
    x.local.active_file.write_text(pin)
    monkeypatch.setattr(
        "aitm_github.connection_entry.main", lambda **kw: pytest.fail("entered Core")
    )
    with pytest.raises(Hold):
        run(x.local, schedule, sign(x.tmp_path / "owner", "schedule", pin), action)


@pytest.mark.parametrize(
    "fault", ["expired", "stale", "foreign", "bad-parents", "wrong-head", "success"]
)
def test_independent_merge_fact(tmp_path, fault):
    from aitm_github.connection_reader import Witness

    d = replace(destination(), reader=12)
    k = keys(tmp_path)
    refs = {d.code_ref: "a" * 40, d.planning_ref: "b" * 40}
    head = "c" * 40
    base = "d" * 40
    request = ["merge", "operation", head, base, refs[d.planning_ref]]
    value = dict(
        number=1,
        result=refs[d.code_ref],
        ci="authenticated",
        review="verified",
        merge="commit",
    )
    key = digest(["aitm-fact/v1", asdict(d), "op", request])
    now = int(time())
    start = now - 5
    end = now - 1 if fault == "expired" else now + 90
    data = dict(
        start=start,
        end=end,
        value=value,
        refs=refs,
        signature=sign(
            tmp_path / "verifier", "fact", digest([key, start, end, refs, value])
        ),
    )
    (tmp_path / (key + ".json")).write_text(json.dumps(data))

    def get(path):
        if path.startswith("git/ref/"):
            ref = "refs/" + path.removeprefix("git/ref/")
            return dict(
                ref=ref,
                object=dict(
                    type="commit", sha="e" * 40 if fault == "stale" else refs[ref]
                ),
            )
        if path == "pulls/1":
            return dict(
                number=1,
                merged=True,
                merge_commit_sha=refs[d.code_ref],
                head=dict(
                    sha="e" * 40 if fault == "wrong-head" else head,
                    repo=dict(id=20 if fault == "foreign" else d.repository_id),
                ),
                base=dict(ref="main", repo=dict(id=d.repository_id)),
            )
        assert path == "commits/" + refs[d.code_ref]
        return dict(
            parents=[dict(sha=base), dict(sha=base if fault == "bad-parents" else head)]
        )

    w = Witness(d, "op", None, k, tmp_path, tmp_path / "reader")
    if fault == "success":
        assert w._fact(request, get) == value
    else:
        with pytest.raises(Hold):
            w._fact(request, get)


def test_wrong_remote_or_multiple_urls(monkeypatch, rig):
    import aitm_github.connection as ac

    x = rig
    monkeypatch.undo()
    x.anchor.code_remote = "origin"
    x.anchor.repository.root = x.tmp_path
    monkeypatch.setattr(ac, "_active_installation", lambda _: (x.anchor, None))
    monkeypatch.setattr(ac, "Repository", lambda *a: None)
    local = replace(x.local, remote_url="git@github.com:other/team.git")
    for urls in ["wrong", local.remote_url + "\nsecond"]:
        monkeypatch.setattr(
            ac.subprocess, "run", lambda *a, **kw: NS(stdout=urls.encode())
        )
        with pytest.raises(Hold):
            local.resolve()


@pytest.mark.parametrize("mode", ["signoff", "audit"])
def test_closure_without_keys_retains_observation(rig, monkeypatch, mode):
    local = replace(rig.local, keys=None)
    action = {"mode": mode, "story": 101}
    s = replace(rig.s, action=digest(action), effects=())
    local.active_file.write_text(s.pin(local))
    op = Connection(local, s, None, action)

    def read(argv, raw):
        packet = json.loads(raw)
        return json.dumps({"nonce": packet[-1], "value": "before"}).encode()

    monkeypatch.setattr("aitm_github.connection.command", read)
    assert op.route.read(("native",)) == "before"
    with local.journal.opened() as db:
        packet, value, pin = json.loads(
            db.execute("select * from evidence").fetchone()[0]
        )
        assert packet[1:3] == [s.operation, ["native"]]
        assert value == "before" and pin == s.pin(local)
    monkeypatch.setattr(
        "aitm_github.connection.command", lambda *args: b'{"nonce":"old","value":true}'
    )
    with pytest.raises(Hold):
        op.route.read(("native",))


@pytest.mark.parametrize("mode", ["issue", "transition", "signoff"])
def test_unsigned_cannot_authorize_other_operations_or_permits(rig, mode):
    action = {"mode": mode}
    schedule = replace(
        rig.s, action=digest(action), effects=rig.s.effects if mode == "signoff" else ()
    )
    rig.local.active_file.write_text(schedule.pin(rig.local))
    with pytest.raises(Hold):
        Connection(rig.local, schedule, None, action)
    assert not rig.host.writes


def standalone_schedule(x, action, leaf=101):
    schedule = replace(x.s, action=digest(action), leaf=leaf, effects=())
    pin = schedule.pin(x.local)
    x.local.active_file.write_text(pin)
    signature = sign(x.tmp_path / "owner", "schedule", pin)
    return schedule, signature


@pytest.mark.parametrize(
    "mode",
    [
        "pickup",
        "test",
        "promote",
        "review.pass",
        "deliver",
        "transition",
        "signoff",
        "audit",
    ],
)
def test_standalone_schedule(rig, mode):
    action = {"mode": mode, "story": 101}
    schedule, signature = standalone_schedule(rig, action)
    closure = mode in ("signoff", "audit")
    op = Connection(rig.local, schedule, None if closure else signature, action)
    assert op.schedule.leaf == 101 and op.schedule.parent is None
    assert op.unsigned_closure is closure
    if not closure:
        with pytest.raises(Hold):
            Connection(rig.local, schedule, None, action)
    assert not rig.host.writes


@pytest.mark.parametrize(
    "leaf,mode,story",
    [
        (0, "test", 0),
        (True, "test", 1),
        ("101", "test", 101),
        (None, "test", 101),
        (101, "link", 101),
        (101, "join", 102),
        (101, "close", 101),
    ],
)
def test_standalone_refuses_invalid_operation(rig, leaf, mode, story):
    from aitm_github.connection_entry import run

    action = {"mode": mode, "story": story}
    schedule, signature = standalone_schedule(rig, action, leaf)
    with pytest.raises(Hold):
        run(rig.local, schedule, signature, action)
    assert not rig.host.writes
