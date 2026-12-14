#!/usr/bin/env python3
# My own model (no shrincs-gsr import, no network) of the position folding the
# fixed-depth FXMSS verifier (stage2) performs, to show that a leaf index whose
# bits above the tree depth are set commits DIFFERENT Merkle-tree positions than
# the in-range index with the same low bits, so the recomputed root cannot match.
#
# Documented behaviour (gsr/verifiers.py, stage2 + FX_LEVEL at PIN-R1-impl-gsr
# 83ec6cc7): the one-byte leaf index becomes an 8-byte position `pos`; each of the
# `depth` FXMSS levels orders the node pair by `pos & 1`, then sets pos = pos >> 1
# and folds BE8(pos) (the shifted position) into the hashed tree address. So the
# address at level k (0-indexed) commits (idx >> (k+1)), and the pair order at
# level k is bit k of idx.
def levels(idx, depth):
    rows = []
    pos = idx
    for k in range(depth):
        order_bit = pos & 1
        pos = pos >> 1            # pos' committed into the address at this level
        rows.append((k, order_bit, pos))
    return rows

def show(depth, leaf):
    hi = leaf | (1 << depth)     # same low `depth` bits, one bit set above the tree
    assert leaf < (1 << depth) <= hi < 256, (leaf, hi, depth)
    a, b = levels(leaf, depth), levels(hi, depth)
    print(f"depth={depth}  in-range leaf={leaf} (0x{leaf:02x})  out-of-range={hi} (0x{hi:02x})")
    print(f"{'level':>5} {'order_bit L':>12} {'order_bit X':>12} {'pos_L':>6} {'pos_X':>6} {'addr_differs':>13}")
    any_diff = False
    same_order = True
    for (k, ob1, p1), (_, ob2, p2) in zip(a, b):
        d = p1 != p2
        any_diff = any_diff or d
        same_order = same_order and (ob1 == ob2)
        print(f"{k:>5} {ob1:>12} {ob2:>12} {p1:>6} {p2:>6} {str(d):>13}")
    print(f"  pair-ordering identical at every level : {same_order}")
    print(f"  committed position differs at >=1 level: {any_diff}")
    print(f"  => recomputed FXMSS root cannot equal sf_root for the out-of-range index"
          f" (it is rejected, not via an explicit range check)\n")

if __name__ == "__main__":
    # depth 4 is exactly how Stage2Fxmss builds the stage2 script (gsr/test_verifiers.py L61-66).
    for leaf in (0, 5, 10, 15):
        show(4, leaf)
    # also a smaller depth, to show it is general
    show(2, 1)
