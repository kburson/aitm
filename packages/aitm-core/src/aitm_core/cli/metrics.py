"""Local host operations. Never load an adapter named on the command line."""

from sqlite3 import Error
from uuid import uuid4

from aitm_core.models.common import CommandResult, LocalOutcome


def handle(route, arguments, *, service=None):
    status = LocalOutcome.COMPLETED
    try:
        if service is None or service.observer is None or service.journal is None:
            status = LocalOutcome.UNAVAILABLE
            evidence = ("unsupported_timing",)
        elif arguments == ("enroll",):
            service.enroll()
            evidence = ("enrolled",)
        elif len(arguments) == 2 and arguments[0] == "dispatch":
            from .dispatch import metrics_dispatch

            metrics_dispatch(service, arguments[1])
            evidence = ("admitted",)
        elif arguments in (("reconcile",), ("recover",)):
            from .deliver import metrics_close

            result = metrics_close(service, recover=arguments[0] == "recover")
            if result.state != "sealed":
                status = (
                    LocalOutcome.UNAVAILABLE
                    if result.state == "pending"
                    else LocalOutcome.REFUSED
                )
            evidence = (result.state, result.digest or result.reason)
            if result.state != "sealed":
                evidence += tuple(
                    value
                    for value in (
                        "acknowledged" if result.delivered else None,
                        result.owner,
                        result.recovery,
                        *result.undisposed,
                    )
                    if value
                )
        elif len(arguments) == 2 and arguments[0] == "export":
            evidence = tuple(raw.decode() for raw in service.export(arguments[1]))
        else:
            raise ValueError
    except (ValueError, OSError, Error):
        status = LocalOutcome.REFUSED
        evidence = ("metrics_operation_held",)
    return CommandResult(operation_id=uuid4().hex, local=status, evidence=evidence)
