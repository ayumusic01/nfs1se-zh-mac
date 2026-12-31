#!/usr/bin/env python3
"""Rebuild all 85 bilingual QFS banks from the player's own CD data."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import build_bilingual_qfs as B
import bilingual_specs as S
import auto_bilingual as A
import bilingual_maps as M
import bilingual_control as C

B.build_all(S.SPECS)
A.main()
for stem, specs in M.MAP_SPECS.items():
    M.build_map(stem, specs)
C.build_all()
print('bilingual banks ->', B.OUTDIR)
