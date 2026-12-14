# Exhaustive scan: every leaf index reaching a stage-2 script in the tests

Source read: `gsr/test_verifiers.py` at `bitcoin-gsr/shrincs-gsr` `83ec6cc7f2028736796c44b8cb67019930792ebb`
(`PIN-R1-impl-gsr`). The repository has no licence; this is a description in my own words, with only short
identifiers quoted.

`v.stage2(...)` occurs exactly once in the whole test file: in
`Stage2Fxmss.test_every_leaf_position_of_depth_4` (lines 61 to 77), built at `depth = 4`. So valid leaf positions are
`0 .. 2**4 - 1 = 0 .. 15`. Below is every stack the test hands to that `stage2` script, and the leaf-index element in
each.

| Line | Call | Leaf-index element | Byte value(s) | Bit at/above 2^depth (>= 16)? |
|---|---|---|---|---|
| 70 | `accepts(script, sig, msg, …)` | `bytes([leaf])`, leaf in 0..15 | 0..15 | no |
| 71 | `rejects(DIGEST, script, sig, msg, …)` | `bytes([leaf ^ 1])`, leaf in 0..15 | 0..15 (xor flips only bit 0) | no |
| 72 | `rejects(FINAL, script, corrupt(sig), msg, …)` | `bytes([leaf])`, leaf in 0..15 | 0..15 | no |
| 73 | `rejects(EQUALVERIFY, script, sig, msg, …)` | `bytes([leaf, 0])` (two bytes) | n/a — fails `SIZE 1 EQUALVERIFY` (length) | no (length check, not range) |
| 74 | `rejects(NUMEQUALVERIFY, script, sig+pad, msg, …)` | `bytes([leaf])` | last leaf (15) | no |
| 77 | `rejects(NUMEQUALVERIFY, script, sig, long, …)` | `bytes([leaf])` | last leaf (15) | no |

## Conclusion

- The largest one-byte index value the test ever supplies is 15 (`0x0f`). Bits 4..7 of the index byte are never set.
- `leaf ^ 1` changes only bit 0; it exercises the pair ordering at the lowest Merkle level, not any bit above the
  tree depth.
- The only index taken out of shape is the two-byte `bytes([leaf, 0])`, caught by the one-byte length check
  (`SIZE 1 EQUALVERIFY`), which says nothing about an in-byte value `>= 2**depth`.

Therefore **no test supplies a one-byte stage-2 leaf index with a bit set at or above `2**depth` and asserts the
script rejects it.** This is the direct answer to ASK-003368.

## Contrast inside the same file

- `stage3` carries an explicit range check `leaf index < 2^min(d, 64)` (`gsr/verifiers.py` line 168), and
  `Stage3Stateful.test_unbalanced_depth_20` (line 142) does supply an over-range index to `stage3` (it ORs in a bit
  with `| 0x10` to reach `>= 2^20`) and asserts an `OP_VERIFY` failure.
- `stage2` (lines 129 to 141) has no such range check and no such test.
