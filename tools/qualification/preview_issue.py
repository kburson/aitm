"""Generate the offline preview reference with installed M2 and no transport."""

from types import SimpleNamespace

from aitm_github.backlog import Backlog, IssueRef


def main():
    # Only the URL formatter runs. No real repository or Host is configured.
    scope = SimpleNamespace(repository="synthetic-scope/map-fixture", repository_id=321)
    provider = Backlog(SimpleNamespace(scope=scope))
    ref = IssueRef(issuer=provider.issuer, number=139)
    namespace = ref.issuer.numbering_namespace
    url = provider.issue_url(ref)
    if (
        namespace != "321"
        or url != "https://github.com/synthetic-scope/map-fixture/issues/139"
    ):
        raise ValueError("Unexpected synthetic issue reference")
    print(f"{namespace}={url}")


if __name__ == "__main__":
    main()
