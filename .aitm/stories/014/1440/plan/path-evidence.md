# #1440 · Verification of the seven paths

Baseline 8a6e0056c. Candidate [0c7f2eb4e](https://github.com/kburson/aitm/pull/1443) adds only the guide. Core paths below start in packages/aitm-core/src/aitm_core and provider paths in packages/aitm-github/src/aitm_github.

| Question | Source and observation | Limit |
|---|---|---|
| Deliver locally | cli/stories.py selects providers.local.LocalBacklog. The packaged trace includes graduate_local and resume. cli/lifecycle.py shares managed.integration_resource and lifecycle_runtime with hosted work. machine.child_pickup qualifies plan entry. | Loading these types does not dispatch. Local delivery uses Git. |
| Recover | cli/bind.py calls bind_evidence, recovery_binding.py calls classify_recovery_proof. cli/evidence.py calls reopen_evidence for reopen. signoff.py imports recovery_terminal. cli/stories.py imports providers.projection_recovery. | All five loaded across the earlier 34 child processes. This does not test all recovery faults. |
| Inspect or verify | cli/catalog.py and cli/local_checks.py route inspect to inspect, check to check and verify to assess. The installed reader loads aitm_github.local_inputs. | A profile selects inputs. A hosted read can be involved. No live read was exercised here. |
| Diagnose GitHub | cli/app.py resolves the active installation, preflight and discovery. aitm_github/__init__.py registers extension and doctor. Missing or disabled policy differs from a missing entry point. host.current checks context. backlog.Backlog.project_latest requires matching issuer and projector. | A fixed message and an unbound host are observations, not a projector or authorization test. |
| Manage PRs | extension's runtime factory returns None without a mounted session. adoption.authorized_session checks authenticated and resets its token. adoption.runtime checks matches. provision, retire and local_ready sessions compare the selected installation and policy by identity. Runtime.resolve selects ordered, provision, retire or pickup depending on operation and session. githost.GitHub.perform_managed and publish return unsupported. | A coordinator supplies authentication and capability objects. Their provenance is outside the ordinary CLI. Draft pickup and child entry serve different purposes. |
| Reconcile closure | adoption.Terminal.require checks active scope, operation and host authorization. require_pilot rejects the AITM repository, Project 24 or a non-isolated target. prepare_send repeats both checks inside its returned function. | A fake pilot is separate from real writes. Scope isolation relies on the host. |
| Interpret offline evidence | Planning #1402 plan/split.md, #1433 and #1435 plan/results.md and [#1437 results](https://github.com/kburson/aitm/blob/686f6d1d9d5efab2809eae4e933c24c9efe35a44/.aitm/stories/014/1437/plan/results.md) distinguish issuer integration from installed synthetic continuity. | The successful run used a fixture policy and isolated services. Original cold preparation failed. No live adoption claim. |

## Checks on December 24, 2026 UTC

The guide check first failed on the absent section. Pandoc GFM then produced seven data rows and 21 cells. All five local targets exist, the sixth blob is contained in origin/planning and the original page is byte-identical outside the insertion. git diff --check passed. No runtime or test inputs changed from the passing 823.97-second instrumented packaged walk on the same trunk commit.

The isolated extension source diff excluding bytecode and exact resolved import path checks passed. Private paths retained locally. Two host-unbound refusals, absent managed runtime, unloaded adoption and unbound direct doctor were observed. All 245 tests in test_project24, test_ordered, test_githost, test_host, test_backlog and test_projection passed. In a separate offline environment built from clean sources with cached dependencies, doctor exited 2 before activation. Local init returned 4, then 0 after committing the exact proposal with init_provider pending. Doctor exited 5 while disabled and 0 after a separate enabling commit. Host unbound, live qualification unknown, retained-receipt reminder and governed writes disabled (#1176) matched. This probe used the cached resolver without lock enforcement.


### Disposable installation provenance

macOS, CPython 3.13.9, uv 0.10.6, Git 2.42.1, Pandoc 3.9. The isolated fixture used default workflow and test_c11 review policy. Clean trunk source at the above pin. Installed inventory follows.


Pygments==2.21.0, aitm-core==0.1.0, aitm-github==0.2.0, annotated-doc==0.0.7, annotated-types==0.8.0, markdown-it-py==4.3.0, mdurl==0.1.2, packaging==26.4, pydantic==2.14.4, pydantic_core==2.50.5, rfc8785==0.1.4, rich==15.0.0, ruamel.yaml.clib==0.2.15, ruamel.yaml==0.18.17, shellingham==1.5.4, typer==0.29.3, typing-inspection==0.4.5, typing_extensions==4.16.0

SHA-256 of sorted package-relative file manifests. Each UTF-8 line contains the file SHA-256 in lowercase hex, two spaces, POSIX path relative to site-packages and LF. Bytecode and distribution metadata excluded.

- aitm_core 291 files 387f59d6f7831f8705c851524946e71b5c82bfccc172f00b225b7e94fdb205c7
- aitm_github 21 files 9057d59f7ffa13b2f09767eec393c2f3ffbba696edd5e32e35e5970aceb316e2
