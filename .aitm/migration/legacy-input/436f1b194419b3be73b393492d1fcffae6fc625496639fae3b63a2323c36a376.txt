**ACCEPT** head `bafdbc6ba8ed47f92ef1a46f72b8104d84091716` tree `63ffc30ad6da7a2a755ce7c7ac3978b68683c93e`.

CI control changes are accepted. Open findings: none.

The script lives outside the installed packages and stays on the standard library until both wheels match. Pins match the design: interpreter `b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a`, launcher body `f430f746ca3a57eb562d7f2f73e23a18311894235505e17174d7d221b84bc7b4`, Core wheel `8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14`, GitHub wheel `a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa`, tip `1ceffa1bd4215a40455e4c72bb43c75fa1520b32`, result `b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb`, build `d948ddf54473c4339650adbe1e22c1791306191a`.

`qualify` requires absolute canonical paths, `-I -S -B`, `sys.pycache_prefix == /dev/null`, and CPython 3.13.9 before any package walk. It hashes the explicit `bin/python`, requires a regular `bin/aitm` whose shebang is that path and whose body matches the pin, and compares every non-cache file under both packages to the pinned wheel members. Links, missing files, extras, and byte changes fail before `dispatch`. `__pycache__` is ignored only after that cache bypass is confirmed. The child is re-executed with those flags and `--selected`, repeats the checks, appends only the selected site, and rejects a shadowing spec before import. `main` must expose `draft_issuer`, `plan_entry_issuer`, and `projection_reader` as keyword-capable `None` defaults and bind with no arguments. One call uses the fixed migrate argv, captures UTF-8 stdout, and requires status 0 plus the pinned digest. Failure prints `expected_build` and the boundary on stderr and exits 1. The sorted receipt carries digests, pins, imports, interfaces, input, and result.

The five runner sites are `os.execv` in `dispatch` and the four `read_bytes` calls in `verify_launcher` and `verify_packages`. Their reasons stay on that re-exec and those reads. The eight catalog rows match the eight tests. Filesystem cases are `local-integration`, and the others are `fast-unit`.

This verdict is the independent XPR for #1446 at this tree. Native approval remains unclaimed. The trusted verifier still runs on tree `63ffc30ad6da7a2a755ce7c7ac3978b68683c93e`.

END-1446-508