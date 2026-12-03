# #640 review response

- B1: The workspace echoes the requested binding unless the test specifically injects a superseding record. Missing fields and invalid purpose now stand alone.
- B2: The directory alias traverses a symlinked ancestor while its final directory entry remains a real directory.
- B3: The first fstat diverges in the mutation-during-read case. The replacement case still changes only the directory-entry observation.
- O1–8: Asserted the internal walk error and the public false result, isolated HEAD return-code failure, bounded blob batches independently of grouping, checked source observations around reads without encoding their relative order, verified hosted config input, scoped the Path patch, observed real stream closure, and clarified case names and booleans.
