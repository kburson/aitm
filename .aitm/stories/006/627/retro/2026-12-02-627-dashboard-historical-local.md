# Historical dashboard timing parity local evidence

The existing timing case still reads the exact local planning pin 17761cc1928fd916cf32a9c078d4a742bfcb32b8 and fixed original cutoff. It validates the raw commit, bound tree and blob hashes, then uses the real dashboard and timing reconciliation. The 114 legacy observations, 10 readback subtests, non-overlap, ancestry and aggregate assertions remain. The missing-history skip remains explicit.

The first approved archive approach was abandoned after a development read identified host-path patterns in the inputs. No captured historical payload was exported or published. The approved recovery reads the existing local Git object database through Dulwich 0.25.2, locked only in the Usage development group. No production package requirements or workflow definitions changed.

Coverage-off predecessor 0ecb258b676e97cef37ac3a4d27c436c164a1afd took 6.34 pytest seconds with 346 direct Git starts, all attributed and Python-audited, and no descendants. Head ffbc9c566f831540d66be23e9fa20b35ebbd74f3 took 0.58, 0.19 and 0.18 seconds with zero Git and audited process attempts. Git-exec denial caught the legacy reader and accepted the replacement. The single legacy case exceeded five seconds and no after case did. Setup/call/teardown and collection timing are attached. The observer cannot inspect stdin or processes that discard both observation contexts. The test also rejects process starts independently.

Comparable production dashboard coverage is unchanged at 986 of 2,052 lines and 261 of 754 branches. The disjoint TIA-only advance between review and measured predecessor kept dashboard inputs byte-identical. #627 remains Dev and #628 draft.
