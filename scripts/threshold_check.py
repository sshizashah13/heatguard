import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.occupation_classifier import OCCUPATION_PROFILES, iso7243_class

print(f"{'Occupation':<44}{'M(W)':>6}{'ISO':>4}{'RAL':>7}{'REL':>7}{'EXT':>7}  heat source")
for key, p in OCCUPATION_PROFILES.items():
    t = p['thresholds']
    print(f"{p['label']:<44}{p['metabolic_rate_W']:>6}{iso7243_class(p['metabolic_rate_W']):>4}"
          f"{t['moderate']:>7.1f}{t['high']:>7.1f}{t['extreme']:>7.1f}  {'yes' if p['heat_source'] else ''}")
