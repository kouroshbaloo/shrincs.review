#!/usr/bin/env python3
# PROPOSED test, written by me for this finding (FND-029496). It is NOT part of
# shrincs-gsr and was NOT executed against a node here (building/running the
# verifier is out of scope for this lease; see the finding's Assumptions). It is
# patterned on Stage2Fxmss.test_every_leaf_position_of_depth_4 in
# gsr/test_verifiers.py at PIN-R1-impl-gsr (83ec6cc7). Drop it next to that file
# to run it with the project's own harness.
#
# It closes the gap in ASK-003368 / FND-029496: it gives the fixed-depth stage-2
# verifier a one-byte leaf index with a bit set at or above 2**depth and asserts
# the script rejects it. On the pinned code every case must reject (the surplus
# high bit changes the committed FXMSS position, so the root cannot match). A
# verifier that reduced the index to the tree depth (e.g. masked the byte to its
# low `depth` bits) would wrongly accept these and fail this test.

import unittest

import measure
import verifiers as v
from fixtures import digest
from verifiers import ref

# Same as gsr/test_verifiers.py: a false final top, or the WOTS+C sum miss.
NUMEQUALVERIFY = "Script failed an OP_NUMEQUALVERIFY operation"
FINAL = "Script evaluated without error but finished with a false/empty top stack element"
DIGEST = f"({NUMEQUALVERIFY}|{FINAL})"


class Stage2HighLeafIndex(unittest.TestCase):
    def rejects(self, error, script, *stack):
        self.assertRegex(measure.evalscript(script, list(stack))["error"] or "accepted", f"^{error}$")

    def test_bit_above_tree_depth_rejected(self):
        depth = 4
        sk, pk_seed = digest("t2 sk")[:16], digest("t2 pk")[:16]
        root = ref.fxmss_node(sk, 0, ref.FXMSS_HEIGHT, pk_seed, True, depth, bytearray(22))
        script = v.stage2(v.Key(pk_seed, sf_root=root), depth).assemble()
        for leaf in range(2 ** depth):
            msg = digest("t2 m", leaf)
            sig = ref.fxmss_sign(msg, sk, leaf, ref.FXMSS_HEIGHT - depth, pk_seed, True, depth)
            for extra_bit in range(depth, 8):               # a single bit above the tree depth
                idx = leaf | (1 << extra_bit)               # same low `depth` bits, out of range
                self.assertGreaterEqual(idx, 2 ** depth)
                self.assertLess(idx, 256)                   # still a valid one-byte element
                self.rejects(DIGEST, script, sig, msg, bytes([idx]))


if __name__ == "__main__":
    unittest.main()
