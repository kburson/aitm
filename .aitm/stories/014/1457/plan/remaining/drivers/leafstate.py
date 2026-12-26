import subprocess,json,sys
from pathlib import Path
from aitm_core.events import fold,core_reducers
from aitm_core.models.operations import story_event_path

def state(root):
 git=lambda *args: subprocess.check_output(["git","-C",Path(root)/"fixture-planning",*args])
 tip=git("rev-parse","records").decode().strip()
 stream=git("show",tip+":"+story_event_path(900002))
 life=fold(stream.splitlines(keepends=True),core_reducers()).domains['lifecycle']
 return tip,life.workflow_state.state_id,list(life.relationships.children)
