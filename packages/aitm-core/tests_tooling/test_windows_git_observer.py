import pytest
from tools.ci.linux_git_observer import ObservationUnavailable, Phase, PhaseLedger
from tools.ci.windows_git_observer import Exit, Image, Spawn, WindowsRuntimes, normalize

PYTHON = Image(r"C:\Python\python.exe", "1" * 64)
GIT = Image(r"C:\Git\mingw64\bin\git.exe", "2" * 64)
HELPER = Image(r"C:\Git\mingw64\bin\git-upload-pack.exe", "3" * 64)
NODE = "4" * 64
LEDGER = PhaseLedger(
    11,
    (
        Phase(110, "collection"),
        Phase(200, "call", NODE),
        Phase(400, "teardown", NODE),
        Phase(500, "drain"),
    ),
    0,
)


def events():
    return [
        Spawn(10, 99, 100, PYTHON),
        Spawn(11, 10, 105, PYTHON),
        Spawn(12, 11, 225, GIT),
        Spawn(13, 12, 240, HELPER),
        Exit(13, 255, 0),
        Exit(12, 270, 0),
        Spawn(14, 11, 280, PYTHON),
        Exit(11, 510, 0),
        Exit(10, 515, 0),
        Spawn(15, 14, 520, GIT),
        Exit(15, 530, 0),
        Exit(14, 540, 0),
    ]


def test_selected_windows_git_helper_and_late_descendant_preserve_origin_phase():
    observed = normalize(events(), 10, LEDGER, (GIT, HELPER), (PYTHON,))
    assert [start["image"] for start in observed["starts"]] == [
        GIT.path,
        HELPER.path,
        GIT.path,
    ]
    assert [
        (start["phase"], start["node"], start["git_descendant"], start["late"])
        for start in observed["starts"]
    ] == [
        ("call", NODE, False, False),
        ("call", NODE, True, False),
        ("call", NODE, False, True),
    ]
    assert observed["processes"] == 6


@pytest.mark.parametrize(
    "edit",
    [
        lambda records: records[:-1],
        lambda records: records[:3] + records[4:],
        lambda records: records[:2] + [Spawn(12, 99, 225, GIT)] + records[3:],
        lambda records: (
            records[:2] + [Spawn(12, 11, 225, Image(GIT.path, "5" * 64))] + records[3:]
        ),
        lambda records: records[:2] + [Spawn(12, 11, 200, GIT)] + records[3:],
        lambda records: records[:7] + [Exit(11, 510, 5)] + records[8:],
    ],
    ids=[
        "undrained",
        "unobserved-child",
        "foreign-parent",
        "same-path-different-image",
        "phase-boundary",
        "pytest-exit-disagreement",
    ],
)
def test_incomplete_windows_observation_refuses(edit):
    with pytest.raises(ObservationUnavailable):
        normalize(edit(events()), 10, LEDGER, (GIT, HELPER), (PYTHON,))


def test_windows_git_wrapper_pins_installed_engine(tmp_path):
    wrapper = tmp_path / "cmd" / "git.exe"
    legacy = tmp_path / "mingw64" / "bin" / "git.exe"
    ucrt = tmp_path / "ucrt64" / "bin" / "git.exe"
    for path in (wrapper, legacy):
        path.parent.mkdir(parents=True)
        path.touch()
    assert WindowsRuntimes.engine(wrapper) == legacy.resolve()

    ucrt.parent.mkdir(parents=True)
    ucrt.touch()
    assert WindowsRuntimes.engine(wrapper) == ucrt.resolve()
    assert WindowsRuntimes.engine(legacy) == legacy.resolve()
