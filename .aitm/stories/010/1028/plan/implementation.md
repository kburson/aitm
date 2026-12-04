# Unified coverage site implementation

1. #1029 adds the read-only Coverage.py JSON renderer, its static browsing interface and exact-path and arithmetic tests. Verify missing evidence, invalid paths, zero totals and branch annotations against synthetic data. Deliver independently to trunk.
2. #1030 uses a successful same-repository CI push to trunk as the trigger. Download that exact Usage artifact, measure Core unit and developer-tooling and repository tools on Linux, render against the same checkout, and archive the complete report. Reuse the locked test environments. Bound the hosted footprint and record added run time.
3. Separate read-only build from Pages deployment. Restrict the deployment environment to trunk and serialize deployment with a live trunk identity check. Verify the stable URL, source drill-down and report metadata for two distinct successful trunk commits. Use a normal subsequent trunk commit or a meaningful documentation follow-up.
