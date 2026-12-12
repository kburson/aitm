from typing import Any


def has_identity(event: Any) -> bool:
    return (
        isinstance(event, dict)
        and isinstance(event.get("id"), str)
        and bool(event["id"].strip())
    )


def main() -> int:
    accepted = has_identity({"id": "native:observed"})
    rejected = all(not has_identity(event) for event in ({}, {"id": " "}, {"id": 7}))
    return 0 if accepted and rejected else 1


if __name__ == "__main__":
    raise SystemExit(main())
