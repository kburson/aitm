# Exact macOS Usage product Git sweep

On draft source 9e2f7b5948c40c73ecc72db059becba4c5afb583 the serial coverage-off macOS Usage product sweep collected 1,780 cases. The separate unit run passed all 1,652 cases in 31.46 pytest seconds. The integration run passed 127 cases and skipped one Linux procfs case in 67.80 seconds. Both runs recorded zero direct and descendant Git starts across collection, setup, calls and teardown. No unit process attempts were audited. The integration process audit covers other production process boundaries and records the three cases over five seconds, all in test_install.py.

The observer records Git Trace2 and Python audit events. It does not inspect process stdin. A process that escapes both trace paths would be outside observation. The native macOS suite, repository tooling, and Linux-only coverage are separate measurement scopes. This is a Usage product readback at this source. #627 remains Dev and #628 remains draft.

- [Unit summary and UTC boundary](../attachments/2026-12-02-627-usage-product-sweep/unit/summary.json)
- [Integration summary and UTC boundary](../attachments/2026-12-02-627-usage-product-sweep/integration/summary.json)
