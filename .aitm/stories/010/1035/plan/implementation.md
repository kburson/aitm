# Coverage visuals implementation plan

Reuse the exact Coverage.py summaries and source links. Emit per-component directory pages
with relative breadcrumbs and totals accumulated from each file's integer counters. Keep
the searchable per-file index. Reuse one accessible coverage cell and one table renderer
for the overview and directory pages. Display red below 50%, amber from 50% to below 80%,
and green from 80% as presentation only. Use native buttons and aria-sort to expose
ascending and descending numeric ordering. Keep unavailable values last in either order.

1. Add renderer regression tests for nested weighted totals, missing evidence, directory
   backlinks, numeric sort metadata, and status labels. Confirm they fail against trunk.
2. Implement rendering and inline browser behavior. Run focused and full available
   suites, plus a real keyboard and sorting check on the generated report.
3. Obtain independent and cross-provider review, exact candidate CI and trusted
   verification. Merge to trunk and verify that the existing Linux CI publishes the new
   pages. Compare public JSON and HTML with the exact Actions artifact.
