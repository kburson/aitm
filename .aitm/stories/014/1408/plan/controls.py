"""Offline #1408 decision experiment. No GitHub client or deletion capability."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Snapshot:
    owner_id: int
    repository_id: int
    full_name: str
    created: str
    state_digest: str


def eligible(row, *, register, approval, fresh, complete, admin, exclusive):
    return (
        type(row) is Snapshot
        and register.get(row) in ("practice", "temporary")
        and approval == (row,)
        and fresh == row
        and complete is True
        and admin is True
        and exclusive is True
    )


if __name__ == "__main__":
    example = Snapshot(11, 22, "example/temporary", "time-A", "state-A")
    args = dict(register={example: "temporary"}, approval=(example,), fresh=example,
                complete=True, admin=True, exclusive=True)
    assert eligible(example, **args)
    assert eligible(example, **(args | dict(register={example: "practice"})))
    cases = [
        dict(register={}), dict(register={example: "production"}),
        dict(approval=None), dict(approval=()), dict(approval=(example, example)),
        dict(approval=(replace(example, repository_id=44),)),
        dict(fresh=None), dict(complete=False), dict(admin=False), dict(exclusive=False),
    ]
    for change in (dict(owner_id=12), dict(repository_id=23),
                   dict(full_name="example/other"), dict(created="time-B"),
                   dict(state_digest="state-B")):
        cases.append(dict(fresh=replace(example, **change)))
    for change in cases:
        assert not eligible(example, **(args | change)), change
    print("2 positive synthetic controls and", len(cases), "refusals")
