from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_usage.sources import transcript_directory


def test_posix_transcript_anchor_refuses_nonroot_before_opening(monkeypatch):
    opened = Mock()
    monkeypatch.setattr(transcript_directory, "os", SimpleNamespace(open=opened))
    with pytest.raises(OSError, match="Expected a native directory root"):
        transcript_directory.PosixTranscriptDirectory.open_anchor("/different/root")
    opened.assert_not_called()
