"""Closed projections from a fake coordinator, with no host or network."""

from dataclasses import replace

import pytest
from aitm_core.models.config import BacklogIssuer
from test_host import scope

from aitm_github.backlog import public_issue_urls

NAME = "sample-owner/roadmap"
BASE = f"https://github.com/{NAME}"
ISSUER = BacklogIssuer(
    backlog="github", backlog_repository=NAME, numbering_namespace="81"
)
PIN = ((7, "I_first"), (11, "I_second"))
REPO = dict(
    databaseId=81,
    nameWithOwner=NAME,
    url=BASE,
    visibility="PUBLIC",
    isPrivate=False,
    isArchived=False,
)
ROWS = tuple(
    dict(__typename="Issue", id=node, number=n, url=f"{BASE}/issues/{n}")
    for n, node in PIN
)


def test_exact_ordered_urls_without_private_access():
    assert public_issue_urls(ISSUER, PIN, REPO, ROWS) == (
        BASE + "/issues/7",
        BASE + "/issues/11",
    )
    with pytest.raises(ValueError):
        replace(scope(), repository=NAME)


def reject(issuer=ISSUER, pin=PIN, repo=REPO, rows=ROWS):
    with pytest.raises(ValueError, match="^Invalid public issue binding$"):
        public_issue_urls(issuer, pin, repo, rows)


@pytest.mark.parametrize(
    "change",
    [
        dict(databaseId=81.0),
        dict(databaseId=True),
        dict(databaseId=82),
        dict(nameWithOwner=NAME.upper()),
        dict(url=BASE + "/"),
        dict(visibility="PRIVATE"),
        dict(isPrivate=True),
        dict(isPrivate=0),
        dict(isArchived=True),
        dict(isArchived=None),
        dict(extra="unexpected"),
    ],
)
def test_repository(change):
    reject(repo=REPO | change)


@pytest.mark.parametrize(
    "change",
    [
        dict(__typename="PullRequest"),
        dict(id="I_first"),
        dict(id=None),
        dict(number=11.0),
        dict(number=True),
        dict(number=7),
        dict(extra="unexpected"),
        dict(url=BASE + "/issues/11#note"),
        dict(url=BASE + "/issues/011"),
        dict(url="https://github.com/elsewhere/roadmap/issues/11"),
    ],
)
def test_bad_last_issue_rejects_batch(change):
    reject(rows=(ROWS[0], ROWS[1] | change))


@pytest.mark.parametrize(
    "name",
    [
        "a/..",
        "a/.",
        "a/b/c",
        "a/b%2Fc",
        "a/b?ref",
        "a/b#x",
        "a\\b/c",
        "a/b.git",
        "a/b\n",
    ],
)
def test_unsafe_even_if_matching(name):
    url = f"https://github.com/{name}"
    reject(
        ISSUER.model_copy(update={"backlog_repository": name}),
        repo=REPO | dict(nameWithOwner=name, url=url),
        rows=tuple(row | dict(url=f"{url}/issues/{row['number']}") for row in ROWS),
    )


def test_closed_shapes_and_pinned_issuer():
    reject(issuer=None)
    for update in (dict(backlog="other"), dict(numbering_namespace="081")):
        reject(issuer=ISSUER.model_copy(update=update))
    reject(repo={})
    reject(rows=({}, ROWS[1]))
    reject(rows=ROWS[::-1])
    reject(rows=ROWS[:1])
    reject(rows=list(ROWS))
    reject(pin=(), rows=())
    reject(pin=list(PIN))
    reject(pin=(None, PIN[1]))
    reject(pin=PIN[:1] * 2, rows=ROWS[:1] * 2)
    reject(pin=(PIN[0], (11, "I_first")), rows=(ROWS[0], ROWS[1] | dict(id="I_first")))
    reject(pin=(PIN[0], (7, "I_second")), rows=(ROWS[0], ROWS[0] | dict(id="I_second")))


@pytest.mark.parametrize(
    "n,node",
    [(True, "abc"), (0, "abc"), (2**53, "abc"), (7, ""), (7, "a b"), (7, None)],
)
def test_invalid_even_if_matching(n, node):
    reject(
        pin=((n, node),),
        rows=(ROWS[0] | dict(number=n, id=node, url=f"{BASE}/issues/{n}"),),
    )
