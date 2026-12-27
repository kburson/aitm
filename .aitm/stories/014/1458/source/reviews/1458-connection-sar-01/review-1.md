# PR #1466 · Codex self-review

Base 472dea82899fd2ee66372bb458ecd3c8c243555a, head dcb229fd4ab4e6f53af1b4874f4c9bf08307aacf, tree 329b4e38baaeb78306107808a897b373cbdc0ef9. Hold. The new modules use 14 direct calls absent from the tracked inventory. [CI](https://github.com/kburson/aitm/actions/runs/52039498013/job/160904644669) refused them. The provider job passed. Add only the specific fingerprints with reasons and rerun on the new head.
