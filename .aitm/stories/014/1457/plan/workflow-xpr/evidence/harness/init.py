from dataclasses import replace
"""Private offline installed verification. Test-only imports after wheel modules."""
import sys,pathlib,os
from pathlib import Path
import aitm_core,aitm_github,pytest
from aitm_github.adoption import authorized_session
from aitm_core.delivery import record,observe
from aitm_core.delivery.remote import OrdinaryMergeReceipt
from aitm_core.relationships import read_graph
from aitm_core.cli import deliver
from unittest.mock import patch
for mod in (aitm_core,aitm_github,record,observe,deliver):
 assert Path(mod.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
sys.path.append(sys.argv[1])
from tests.unit.test_ordinary_observer import candidate,replay_commands
def guard(name,args):
 if name.startswith('socket.'):raise AssertionError(name)
sys.addaudithook(guard)
from tests.support.workspace_publication import workspace_publication
from tests.support.lifecycle_workflows import seed_planning,lifecycle_workspace
from tests.support.c07 import DEFAULT,WORKFLOW
from tests.unit.test_child_pickup import PP,CP,PL,PLAN,DESIGN,CD,SourceSnapshot,DeliveryTarget,fixture,life,histories
from tests.unit.test_child_pickup_cli import ARGS
from aitm_core.cli import lifecycle,plan,bind,sync
from aitm_core.setup import init
from aitm_core.store import objects,fetch
from aitm_core.store.workspace import Workspace
from aitm_core.services import preflight_policy
from aitm_core.models.common import RefObservation
from aitm_core.cli.managed_catalog import PickupArguments
from aitm_github.pickup import Grant,Receipt
from hashlib import sha256
import json
from tests.integration.test_c11 import policy_inputs,git
from typer.testing import CliRunner
from aitm_core.cli.app import build_cli
from aitm_core.models.binding import Binding
from aitm_core.managed.lifecycle_runtime import HostedPhaseInvocation,ManagedLifecycleAccess
from aitm_core.services import ServicePorts
import tempfile
def main(tmp):
    def identity(folder):
        git(folder,'config','user.name','Offline Fixture')
        git(folder,'config','user.email','offline@example.invalid')
    def invoke(*argv):
        out=CliRunner().invoke(build_cli(),["--json",*map(str,argv)])
        if not out.stdout:raise AssertionError(out.output) from out.exception
        r=json.loads(out.stdout)
        r=r.get("result",r)
        print(argv[0],r['local'],r.get("publication"),flush=True)
        return r
    def complete(*args):
        r=invoke(*args)
        assert r['local']=='completed',r
        return r
    class Inputs:
        def mktemp(self,name):
            folder=tmp/name
            folder.mkdir()
            return folder
    options=policy_inputs.__wrapped__(Inputs())
    Path(options[1]).write_text(Path(options[1]).read_text().replace('plan = ["sar"]','plan = ["xpr"]'))
    workflow=(Path(sys.argv[1]).parents[1]/"aitm-workflow.toml").read_bytes()
    assert sha256(workflow).hexdigest()=="f9c4d2734b7caefc5f038be95bb7fec045bb1552715d50707b98bdcde1b61ca7"
    workflow=workflow.replace(b'onExit = ["core.plan.pickup-basis-current"]',b'childReadyState = "ready-for-plan"\nonExit = ["core.epic.children-ready", "core.plan.pickup-basis-current"]')
    print("selected workflow",sha256(workflow).hexdigest())
    Path(options[-1]).write_bytes(workflow)
    root=tmp/"root";root.mkdir();os.chdir(root)
    git(root,"init","-q","-b","trunk");identity(root)
    git(root,"commit","--allow-empty","-qm","Initial")
    for remote in ["fixture-remote","fixture-planning"]:
        git(root,"init","-q","--bare",str(tmp/remote))
        git(root,"remote","add",remote,str(tmp/remote))
    def push():
        git(root,"push","-q","fixture-remote","trunk:trunk")
    push()
    bootstrap=("init","--default-branch","trunk","--planning-branch","records","--code-remote","fixture-remote","--planning-remote","fixture-planning",*options)

    import tomllib,uuid
    base=Path(__file__).resolve().parent
    ref=(Path(sys.argv[1]).parents[1]/"aitm.user.toml").read_bytes()
    assert sha256(ref).hexdigest()=="f076517528b7ac42beef7d8a71470e81b534e9b255bcafb6d0c23dde323d3121"
    text=ref.decode()
    old=tomllib.loads(text)["store"]
    seedrepo=objects.Repository(root,"refs/heads/records")
    genesis=seedrepo.create_empty_root("aitm-planning-root: v1").revision
    uid=str(uuid.uuid4())
    
    text=text.replace(old["uuid"],uid).replace(old["root_commit"],genesis).replace('branch = "planning"','branch = "records"').replace('trunk = "trunk"','trunk = "fixture-remote/trunk"').replace('remote = "origin"','remote = "fixture-planning"').replace('uv run --locked --all-packages python -m pytest packages/aitm-core/tests/unit','uv run python checker.py')
    old_doc,doc=map(tomllib.loads,(ref.decode(),text))
    diff={f"{k}.{x}" for k,v in old_doc.items() for x,y in v.items() if y!=doc[k][x]}
    assert diff==set("store.branch store.trunk store.remote store.uuid store.root_commit test.command".split()),diff
    providers=tomllib.loads(text)["providers"]
    op=uuid.uuid4().hex
    store=dict(schema="aitm.store/v1",store_uuid=uid,root_commit=genesis,provider={k:providers[k] for k in ("backlog","backlog_repository","numbering_namespace")},operation_id=op)
    tip=seedrepo.create_commit(seedrepo.read_tree(genesis),{".aitm/README.md":b"# AITM planning store\n",".aitm/store.json":(json.dumps(store,sort_keys=True)+"\n").encode()},op)
    git(root,"push","-q","fixture-planning",tip.revision+":refs/heads/records")
    (root/"aitm.user.toml").write_text(text)
    (root/".gitignore").write_bytes((base/"ignore").read_bytes())
    (root/"aitm-workflow.toml").write_bytes(workflow)
    git(root,"add","aitm.user.toml","aitm-workflow.toml",".gitignore")
    git(root,"commit","-qm","Synthetic committed GitHub profile");push()
    class Boot:
        def authenticated(self):return True
        def initialize(self,installation):return ("Offline fixture only",)
    with authorized_session(Boot()):
        complete(*bootstrap[:-4])
    anchor,_=init._active_installation(objects.Repository(root,"refs/heads/records"))
    repo=anchor.repository
    policy=preflight_policy(anchor).policy
    assert policy
    assert policy.source.path=="aitm.user.toml"
    assert policy.source.digest==sha256(b"aitm.policy-selection/v1\0aitm.user.toml\0"+text.encode()).hexdigest()
    assert anchor.code_remote=="fixture-remote"
    print("reference policy",sha256(ref).hexdigest(),"synthetic",sha256(text.encode()).hexdigest(),policy.source.digest,uid,flush=True)

    assert anchor.issuer.numbering_namespace=="github:"+anchor.code_repository
    print("namespace",anchor.issuer.numbering_namespace)
    from aitm_core.drafts import Intake,CreateEntity
    from aitm_core.models.operations import OperationOwner
    from aitm_core.models.events import EventActor
    from datetime import datetime,UTC
    intake=Intake(anchor,repo.tip(),policy.source.digest,OperationOwner(actor=EventActor(kind='tool',harness='aitm-cli')),datetime.now(UTC))
    draft=intake.create_draft(CreateEntity("Review Blocked-By changes for one issue","Show the exact blockers to add and remove in an opt-in read-only preview. Preserve default output.",()))
    assert draft.command.publication.value=="verified"
    print(anchor.issuer,draft.identity)
    (tmp/"draft").write_text(draft.identity)
tmp=Path(sys.argv[2])
tmp.mkdir()
main(tmp)
from aitm_core.graduation import GraduationService
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import Repository
from aitm_core.models.events import EventActor
from aitm_core.models.operations import OperationOwner
import os
os.chdir(tmp/'root')
installation,_=_active_installation(Repository(Path.cwd(),"refs/heads/aitm-graduation-probe"))
service=GraduationService(installation,OperationOwner(actor=EventActor(kind="tool",harness="aitm-cli")))
approved=service.prepare_draft((tmp/'draft').read_text(),"approved",DeliveryTarget(repository=installation.code_repository,ref="refs/heads/trunk"),kind="epic")
(tmp/'approved.json').write_text(approved.model_dump_json())
