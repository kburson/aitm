"""Read-only recovery of an externally acknowledged graduation projection."""

from collections.abc import Callable
from time import time
from typing import Annotated, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from aitm_core.models.config import Oid
from aitm_core.models.events import DIGEST

Text = Annotated[str, Field(pattern=r"^\S+$")]
Number = Annotated[int, Field(gt=0)]


class _Fact(BaseModel):
    model_config = ConfigDict(
        strict=True, extra="forbid", frozen=True, revalidate_instances="always"
    )


class Binding(_Fact):
    routing: DIGEST
    repository: Text
    namespace: Text
    issue: Number
    source: DIGEST
    operation: Text
    transaction: Text
    publication: Oid
    policy: DIGEST
    workflow: DIGEST
    state: Text
    action: Literal["project-backlog"] = "project-backlog"


class Grant(_Fact):
    binding: Binding
    actor: Number
    repository: Number
    issue_node: Text
    project: Text
    item: Text
    field: Text
    option: Text
    expires: Number


class Acknowledgement(_Fact):
    grant: Grant
    revision: Text
    request_digest: DIGEST


class Observation(_Fact):
    grant: Grant
    revision: Text
    complete: bool


class ProjectionReader(Protocol):
    """Trusted installed authority independent of caller and identity provider."""

    def resolve(self, binding: Binding) -> Grant | None:
        """Look up the authorized mapping for this exact publication."""
        ...

    def active(self, grant: Grant) -> bool: ...
    def receipt(self, grant: Grant) -> Acknowledgement | None: ...
    def authenticate(self, receipt: Acknowledgement) -> bool:
        """Verify request digest and exact durable acknowledgement at the issuer."""
        ...

    def observe(self, grant: Grant) -> Observation | None:
        """Read authenticated current coordinates and revision without writing."""
        ...


def verified(
    reader: ProjectionReader, binding: Binding, current: Callable[[], bool]
) -> bool:
    grant = reader.resolve(binding)
    if (
        type(grant) is not Grant
        or Grant.model_validate(grant).binding != binding
        or str(grant.repository) != binding.namespace
        or grant.expires <= time()
        or reader.active(grant) is not True
    ):
        return False
    ack = reader.receipt(grant)
    if (
        type(ack) is not Acknowledgement
        or Acknowledgement.model_validate(ack).grant != grant
        or reader.authenticate(ack) is not True
    ):
        return False
    live = reader.observe(grant)
    return (
        type(live) is Observation
        and Observation.model_validate(live).grant == grant
        and live.complete
        and live.revision == ack.revision
        and current()
        and reader.active(grant) is True
        and grant.expires > time()
    )
