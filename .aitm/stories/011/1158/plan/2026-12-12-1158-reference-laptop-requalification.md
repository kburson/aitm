# #1158 exact reference-laptop requalification

Candidate `2318705827cc0463e41672dd1e729ce489335a78` passed the unchanged C52 acceptance limits after restoring full validation when the optional candidate-tree proof returns UnknownTree. The focused regression demonstrated that the uncorrected route returned an integrity error and the corrected route rechecked the full history. All 17 tests in the affected workflow file passed.

The five measured runs each completed 4,261 guarded tests, including the new regression. The median was 7.227 seconds and the longest was 7.788 seconds. All five transition evaluation-plus-commit samples and all warm-read medians passed. [Requalification evidence](2026-12-12-1158-reference-laptop-requalification.json) · [Prior qualified sample and native admission](2026-12-12-1158-reference-laptop-qualification.md)
