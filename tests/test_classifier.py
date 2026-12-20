"""Tier limits must agree with the NIOSH work-period calculation at every WBGT."""
import os
import sys

import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.occupation_classifier import (OCCUPATION_PROFILES, classify_risk, allowed_work_minutes,
                                           ral, rel, OUTDOOR_PROFILES)

assert abs(rel(450) - 26.19) < 0.01 and abs(ral(450) - 22.49) < 0.01
assert len(OUTDOOR_PROFILES) == 19
for key, p in OCCUPATION_PROFILES.items():
    for w in np.arange(18, 42, 0.05):
        tier, mins = classify_risk(w, key), allowed_work_minutes(w, key)
        assert (tier == 'EXTREME') == (mins == 0), (key, w)
        assert (tier in ('SAFE', 'MODERATE')) == (mins == 60), (key, w)
print('classifier ok')
