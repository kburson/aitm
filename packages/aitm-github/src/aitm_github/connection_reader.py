"""One independent, account-bound observation. Run outside the writer's identity."""

import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from time import time
from urllib.parse import quote

import rfc8785
from aitm_core.providers.housekeeping import Hold

from .configured import Destination, require
from .configured_board import _ITEM
from .connection_trust import LIMIT, Credential, Keys, decode, sign_read, verify
from .source import digest, positive

VIEW = """query Reader($id:ID!){viewer{databaseId} node(id:$id){...on ProjectV2{
 id number closed viewerCanUpdate owner{...on User{login} ...on Organization{login}}
}}}"""

FACTS = frozenset(
    (
        "issuance",
        "exclusive",
        "receipt",
        "publication",
        "acknowledgement",
        "issuer",
        "issue-plan-entry",
        "link-plan-entry",
        "refinement",
        "native",
        "terminal-ready",
        "candidate",
        "pickup",
        "pickup-grant",
        "merge",
        "published",
        "phase",
        "audit",
        "prior",
    )
)


@dataclass(frozen=True)
class Witness:
    destination: Destination
    operation: str
    account: Credential
    keys: Keys | None
    facts: Path
    signing_key: Path | None

    def _fact(self, request, get):
        d = self.destination
        require(request[0] in FACTS and self.facts.is_absolute())
        key = digest(["aitm-fact/v1", asdict(d), self.operation, request])
        record = decode((self.facts / (key + ".json")).read_bytes())
        value = record["value"]
        start, end = record["start"], record["end"]
        refs = record["refs"]
        require(type(start) is int and type(end) is int and start <= time() < end)
        if self.keys is None:
            require(record["request"] == request)
        else:
            require(
                verify(
                    self.keys.verifier,
                    "fact",
                    digest([key, start, end, refs, value]),
                    record["signature"],
                )
            )
        for ref in (d.code_ref, d.planning_ref):
            require(ref.startswith("refs/heads/"))
            row = get("git/ref/" + quote(ref.removeprefix("refs/"), safe="/"))
            require(
                row["ref"] == ref
                and row["object"]["type"] == "commit"
                and row["object"]["sha"] == refs[ref]
            )
        if request[0] == "prior":
            require(request[2:] == [refs[d.code_ref], refs[d.planning_ref]])
        if request[0] == "refinement":
            require(request[5] == refs[d.planning_ref])
        if request[0] in ("candidate", "merge"):
            require(positive(value["number"]))
            pr = get("pulls/" + str(value["number"]))
            require(
                pr["number"] == value["number"]
                and pr["base"]["repo"]["id"] == d.repository_id
                and pr["head"]["repo"]["id"] == d.repository_id
                and "refs/heads/" + pr["base"]["ref"] == d.code_ref
            )
            if request[0] == "merge":
                require(
                    pr["merged"] is True
                    and pr["head"]["sha"] == request[2]
                    and pr["merge_commit_sha"] == value["result"] == refs[d.code_ref]
                    and request[4] == refs[d.planning_ref]
                )
                commit = get("commits/" + refs[d.code_ref])
                require(
                    [p["sha"] for p in commit["parents"]] == [request[3], request[2]]
                )
            else:
                require(
                    pr["state"] == "open"
                    and pr["head"]["sha"] == value["source"]["commit"]
                    and pr["base"]["sha"] == value["base"] == refs[d.code_ref]
                )
        require(start <= time() < end)
        return value

    def answer(self, envelope):
        target, operation, request, nonce = envelope
        d = self.destination
        require(
            target == digest(asdict(d))
            and operation == self.operation
            and d.bot is not None
            and d.reader == d.bot.actor
            and d.reader != d.primary.actor
        )
        require(
            type(request) is list
            and len(request) > 0
            and re.fullmatch("[a-f0-9]{32}", nonce) is not None
        )
        root = "repos/" + d.repository
        kind = request[0]
        if kind == "GET":
            path = request[1]
            require(len(request) == 2 and path.startswith(root + "/"))
            require(
                re.fullmatch(
                    r"issues(?:\?state=all&sort=created&direction=asc&per_page=100&page=[1-9][0-9]*|/[1-9][0-9]*(?:/parent|/sub_issues\?per_page=100)?)",
                    path[len(root) + 1 :],
                )
                is not None
            )
        elif kind == "graphql":
            owner, repo = d.repository.split("/")
            number = request[1].get("variables", {}).get("number")
            require(
                len(request) == 2
                and positive(number)
                and request[1]
                == dict(
                    query=_ITEM, variables=dict(owner=owner, repo=repo, number=number)
                )
            )
        else:
            require(kind in FACTS)

        def get(suffix):
            return self.account.request(d.bot, "GET", root + "/" + suffix)

        repo_info = self.account.request(d.bot, "GET", root)
        require(
            repo_info["id"] == d.repository_id
            and repo_info["full_name"] == d.repository
            and repo_info["permissions"]["push"] is False
        )
        view = self.account.request(
            d.bot, "POST", "graphql", {"query": VIEW, "variables": {"id": d.project}}
        )["data"]
        project = view["node"]
        require(
            view["viewer"]["databaseId"] == d.reader
            and project["id"] == d.project
            and project["number"] == d.number
            and project["owner"]["login"] == d.owner
            and project["closed"] is False
            and project["viewerCanUpdate"] is False
        )
        if kind == "GET":
            value = self.account.request(
                d.bot, "GET", path, missing=path.endswith("/parent")
            )
        elif kind == "graphql":
            value = self.account.request(d.bot, "POST", "graphql", request[1])
        else:
            value = self._fact(request, get)
        if self.keys is None:
            require(self.signing_key is None)
            return {"nonce": nonce, "value": value}
        pin = digest([asdict(d), operation, d.reader, request, nonce])
        signature = sign_read(self.signing_key, digest(["read", pin, value]))
        return [value, signature]

    def serve(self):
        """Call once from a trusted, fixed reader launcher with no candidate imports."""
        try:
            result = self.answer(decode(sys.stdin.buffer.read(LIMIT + 1)))
            sys.stdout.buffer.write(rfc8785.dumps(result))
        except Exception:
            raise Hold("independent reader unavailable") from None
