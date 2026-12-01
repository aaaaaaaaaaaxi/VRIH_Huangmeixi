import re, os
from collections import Counter

BASE = r"C:\Users\nicomakilove\.minimax\sessions\mvs_e94a67354e2946859dd6b0b95d17883a\workspace\vrih_templates\vrih_submission"
VRIH = os.path.join(BASE, "VRIH-technical-paper.tex")
CHI  = r"E:\HKUSTGZ\HoloSoul\VolOpera\main.tex"

def strip_tex(path):
    with open(path, "r", encoding="utf-8") as f:
        t = f.read()
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\begin\{[^}]*\}|\\end\{[^}]*\}", " ", t)
    t = re.sub(r"\\[a-zA-Z]+\*?", " ", t)
    t = re.sub(r"[{}$&_^~\\]", " ", t)
    t = re.sub(r"[^a-z0-9\s]", " ", t.lower())
    return re.sub(r"\s+", " ", t).strip()

a = strip_tex(VRIH)
b = strip_tex(CHI)
wa, wb = a.split(), b.split()
print(f"VRIH words {len(wa)} | CHI words {len(wb)}")

# iThenticate-like: n-gram (n=8) containment of VRIH shingles in CHI text
for n in (6, 8, 10):
    sa = set(tuple(wa[i:i+n]) for i in range(len(wa)-n+1))
    sb = set(tuple(wb[i:i+n]) for i in range(len(wb)-n+1))
    hit = sa & sb
    # character-weighted similarity of the VRIH doc
    matched_words = len(hit) * n
    pct = 100.0 * matched_words / len(wa)
    print(f"n={n}: VRIH shingles {len(sa)}, matched {len(hit)}, "
          f"approx similarity ~{pct:.2f}%")

# longest common contiguous word runs (>=8 words) to show real copy-paste blocks
n = 8
hit_blocks = []
sbset = set(tuple(wb[i:i+n]) for i in range(len(wb)-n+1))
i = 0
while i <= len(wa)-n:
    if tuple(wa[i:i+n]) in sbset:
        j = i
        while j <= len(wa)-n and tuple(wa[j:j+n]) in sbset:
            j += 1
        hit_blocks.append((i, j, " ".join(wa[i:j])))
        i = j
    else:
        i += 1
print(f"\nContiguous identical runs >= {n} words: {len(hit_blocks)}")
for st, en, txt in hit_blocks:
    print(f"  [w{st}-{en}] {txt[:220]}")
