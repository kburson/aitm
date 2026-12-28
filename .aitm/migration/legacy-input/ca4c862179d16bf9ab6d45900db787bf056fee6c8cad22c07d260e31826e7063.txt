"""Transfer an open request from a different process with the installed recorder."""
import sys
from pathlib import Path
from uuid import UUID
from aitm_usage.effort.delivery_capture import CaptureFault, DeliveryRecorder, DeliveryScope

database, project, story, cycle, request = sys.argv[1:]
scope = DeliveryScope(UUID(project), int(story), UUID(cycle))
recorder = DeliveryRecorder(Path(database))
assert recorder.status(scope)["request"] == request
assert recorder.append(scope, "handoff", "opening-owner", "transfer",
                       successor="resuming-owner").created
try:
    recorder.append(scope, "wrong-owner", "opening-owner", "decision",
                    request=request, disposition="reply", source="negative-control")
except CaptureFault:
    pass
else:
    raise AssertionError("prior owner remained authorized")
