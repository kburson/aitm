Independent exact source review passed for head 0cdfb112d00ba29350e67d77f6ab791f0559e5fc, tree 291c6cab165523994f558275fb7428a236959dfd, and base 2a3164867a46f6188d136554365e2b7ebd241bb0. Binary patch SHA-256 2279e3f7419b82e2e3ba2a60e68d185c90bfff6a234fe3596754ddc0a682f606. Twenty-seven focused tests passed. Offline native Linux checks also passed for exact raw bytes, CRLF and CR, strict UTF-8, and read and validation order.

Independent cross-provider review passed. Its advisory about existing error mapping was checked on both exact base and head. Describe catches ValueError and returns INTEGRITY_ERROR, and deliver catches ValueError and returns REFUSED. Both handlers include UnicodeDecodeError and remain identical.

Authenticated candidate CI 47329777959 and Core 47329778139 passed. Trusted verifier archive digest sha256:ea6fe1936c8b62391de996781814a613da65730bb6f1875dd20a4b6a51a29db6. Previous exact trunk CI 47329759637 passed.
