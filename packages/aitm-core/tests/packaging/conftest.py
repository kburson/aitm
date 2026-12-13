"""Options for explicit published-wheel qualification."""


def pytest_addoption(parser):
    group = parser.getgroup("released-core")
    group.addoption(
        "--release-manifest",
        help="Independent published Core verification request (JSON)",
    )
    group.addoption(
        "--release-controller",
        help="Exact observer checkout commit if different from the approved source",
    )
    group.addoption(
        "--release-report", help="Destination for the installed qualification receipt"
    )
    group.addoption(
        "--release-reference-laptop",
        action="store_true",
        help="Run the named Darwin reference lane",
    )
