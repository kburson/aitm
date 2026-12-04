# Exact hosted category artifact review

- PR #1001, base `dea689bfb4666a5d2bb3437e19f2d92502db372d`, head `d68c37d695372ca4af8ff607e86599bf6ac44ebf`, tree `83ddf387228e42bd930f2d164e86ecbcd5afafaf`, binary patch SHA-256 `98490055eb3156d89ab5eb68fc9cbd563e0d52f2ca92b2adf4c102d3962360a4`.
- Independent and cross-provider reviews PASS. All 26 focused tests passed. The six exact hosted-category IDs matched the collection catalog. Exclusive 0700 directory creation, ordered receipt writes, all-entry reconciliation and outer fallback behavior remain. Three legacy filesystem rows retired with existing allowances.
- [Signed candidate Linux](https://github.com/kburson/aitm/actions/runs/47319657579) and [Core CI](https://github.com/kburson/aitm/actions/runs/47319657383) passed. Trusted subject digest `1f0fbd4f53423a0e50b47294879cd875a1811b75236fc41a7985777036a738bb`.
