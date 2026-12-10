"""Exercise actual Git lease, lost acknowledgement, and immutable readback."""
import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from aitm_usage.effort.session_publication import GitReceiptPublisher

def git(repository,*args):
    return subprocess.check_output(['git','-C',str(repository),*args]).strip().decode()
def source_match(events, checkpoint):
    return len(events.splitlines())==checkpoint['count'] and hashlib.sha256(events).hexdigest()==checkpoint['digest']
with TemporaryDirectory() as tmp:
    root=Path(tmp)
    remote=root/'remote.git'
    remote.mkdir()
    git(remote,'init','--bare')
    work=root/'work'
    work.mkdir()
    git(work,'init','-b','planning')
    git(work,'config','user.email','probe@example.invalid')
    git(work,'config','user.name','Checkpoint probe')
    git(work,'commit','--allow-empty','-m','base')
    git(work,'remote','add','origin',str(remote))
    git(work,'push','origin','planning')
    publisher=GitReceiptPublisher(work)
    ref='refs/aitm/pinned-report-publication/'+uuid4().hex
    path='.aitm/stories/000/9/attachments/delivery/selection/events.jsonl'
    events=b'{"event":"start"}\n{"event":"done"}\n'
    source={'count':2,'digest':hashlib.sha256(events).hexdigest()}
    (root/'producer-checkpoint.json').write_text(json.dumps(source))
    assert not source_match(events.splitlines(keepends=True)[0],json.loads((root/'producer-checkpoint.json').read_text()))
    assert source_match(events,source)
    first=publisher.fetch_report_tip(str(remote),ref)
    stale=publisher.stage_report(root/'stale-index',first,path,events)
    competing=publisher.stage_report(root/'other-index',first,'unrelated.txt',b'external')
    publisher.push_report(str(remote),competing)
    publisher.push_report(str(remote),stale)
    advanced=publisher.fetch_report_tip(str(remote),ref)
    assert advanced==competing.revision and publisher.tree_entry(advanced,path) is None
    replacement=publisher.stage_report(root/'new-index',advanced,path,events)
    def accept_and_forget():
        publisher.push_report(str(remote),replacement)
        raise ConnectionError('simulated acknowledgement lost')
    try:
        accept_and_forget()
    except ConnectionError:
        pass
    retry=publisher.fetch_report_tip(str(remote),ref)
    assert retry==replacement.revision
    mode,blob=publisher.tree_entry(retry,path)
    assert mode==b'100644' and source_match(publisher.blob(blob),source)
    assert publisher.tree_entry(retry,'unrelated.txt') is not None
    assert len(publisher.recent_path_commits(retry,path))==1
    publisher.remove_report_fetch_ref(ref)
print(json.dumps({'stale_lease_rejected':True,'competing_change_preserved':True,'lost_ack_verified_by_fetch':True,'one_remote_artifact_commit':True,'removed_terminal_detected_by_independent_checkpoint':True},indent=2))
