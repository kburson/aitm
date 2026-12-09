# PR #1116 first hosted candidate disposition

Core CI run [48405726994](https://github.com/kburson/aitm/actions/runs/48405726994), job 148667529474, failed in the new installed Explain fixture at its in-process registry preflight. The candidate was `41d1535e353f69c2cc1b4e3bc9388745034fff23` with tree `ad530329e91d0469b46e9b47e92849ca8641c055`. Ordinary CI run [48405727058](https://github.com/kburson/aitm/actions/runs/48405727058) passed on that candidate.

Earlier tests had warmed the process-lifetime installed declaration cache before the fixture added disposable Python entry-point metadata. Prewarming the cache before running the same installed test reproduced the same missing-registration assertion locally. The fixture now passes the real metadata runtime explicitly for its in-process diagnostic. It still uses fresh installed processes and normal metadata discovery for the actual native workflow and Explain assertions. Product source and the accepted Plan are unchanged.

The replacement candidate is `c8fa66d8934b1e33607b24ccd4c98b7930113132` and tree `dde718fd743b8431ddb28d04f4f61661671ca51e`. The exact locked warm-cache qualification runs again on those bytes along with independent hosted and source verification.
