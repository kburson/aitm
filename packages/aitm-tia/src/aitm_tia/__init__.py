"""Private TIA selector. Registration is side-effect free."""


def extension():
    from aitm_core.ext.api import Extension, TestSelectorRegistration
    from .provider import choose

    return Extension(
        name="tia",
        namespace="tia",
        version="0.1.0",
        requires_core="==0.1.0",
        test_selector=TestSelectorRegistration(
            id="tia.select", version=1, select=choose
        ),
    )
