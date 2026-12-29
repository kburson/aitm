"""A feature plan uses measured output from a disposable research script."""

from hashlib import sha256
from json import dumps

PROTOTYPE = b"print(3 + 4)\n"
PROTOTYPE_DIGEST = sha256(PROTOTYPE).hexdigest()


def findings(baseline):
    return dumps(
        dict(
            question="Does the sum fit in one digit?",
            input="3 and 4",
            experiment="Run the integer addition script once",
            stop_condition="Stop on first output",
            consumer="Calculator display feature plan",
            observations="7",
            limitations="One pair only",
            implications="Display 7 without wrapping for this pair",
            baseline=baseline,
            prototype_sha256=PROTOTYPE_DIGEST,
        )
    ).encode()
