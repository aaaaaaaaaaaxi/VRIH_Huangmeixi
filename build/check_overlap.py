import re, os, difflib

BASE = r"C:\Users\nicomakilove\.minimax\sessions\mvs_e94a67354e2946859dd6b0b95d17883a\workspace\vrih_templates\vrih_submission"
VRIH = os.path.join(BASE, "VRIH-technical-paper.tex")
CHI  = r"E:\HKUSTGZ\HoloSoul\VolOpera\main.tex"

def strip_tex(path):
    with open(path, "r", encoding="utf-8") as f:
        t = f.read()
    # drop comments
    t = re.sub(r"(?<!\\)%.*", "", t)
    # drop preamble-ish / commands but keep text
    t = re.sub(r"\\begin\{[^}]*\}|\\end\{[^}]*\}", " ", t)
    t = re.sub(r"\\(cite|ref|label|includegraphics|begin|end|usepackage|documentclass|textbf|emph|textit|bf|it|small|footnotesize|url|href|item|section|subsection|subsubsection|paragraph|title|author|address|abstract|keywords|maketitle|InterestConflict|AuthorContributions|ensubject|ArticleType|runhead|AuthorCitation|graphicspath|documentclass)[^a-zA-Z]", " ", t)
    t = re.sub(r"\\[a-zA-Z]+\*?", " ", t)
    t = re.sub(r"[{}$&_^~\\]", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()

def sents(txt):
    # split into sentences of >= 12 words
    raw = re.split(r"(?<=[.!?])\s+", txt)
    out = []
    for s in raw:
        w = s.split()
        if len(w) >= 12:
            out.append(" ".join(w))
    return out

a = strip_tex(VRIH)
b = strip_tex(CHI)
sa, sb = sents(a), sents(b)
print(f"VRIH sentences: {len(sa)}  CHI sentences: {len(sb)}")
print(f"VRIH words: {len(a.split())}  CHI words: {len(b.split())}")

# 1) exact sentence matches
setb = set(sb)
exact = [s for s in sa if s in setb]
print(f"\n[EXACT] identical sentences VRIH<->CHI: {len(exact)}")
for s in exact[:40]:
    print("   *", s[:160])

# 2) near-duplicate via difflib on normalized (lowercase, alnum only)
def norm(s):
    return re.sub(r"[^a-z0-9 ]", " ", s.lower())

nab = [norm(s) for s in sb]
near = []
for s in sa:
    ns = norm(s)
    best, bestr = "", 0.0
    for t in nab:
        r = difflib.SequenceMatcher(None, ns, t).ratio()
        if r > bestr:
            bestr, best = r, t
    if bestr >= 0.75:
        near.append((bestr, s, best))
near.sort(reverse=True, key=lambda x: x[0])
print(f"\n[NEAR >=0.75] VRIH sentences with a close CHI twin: {len(near)}")
for r, s, t in near[:40]:
    print(f"   ~{r:.2f} VRIH: {s[:150]}")
    print(f"          CHI : {t[:150]}")

# 3) word-level overlap of the technical body (ignore shared boilerplate)
wa = set(w for w in norm(a).split() if len(w) > 3)
wb = set(w for w in norm(b).split() if len(w) > 3)
inter = wa & wb
print(f"\n[WORDS] VRIH unique>3: {len(wa)}, CHI unique>3: {len(wb)}, shared: {len(inter)} "
      f"({100*len(inter)/max(1,len(wa)):.1f}% of VRIH vocab)")
