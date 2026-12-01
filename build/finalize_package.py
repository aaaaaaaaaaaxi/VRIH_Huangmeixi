import os, re, zipfile, hashlib

BASE = r"C:\Users\nicomakilove\.minimax\sessions\mvs_e94a67354e2946859dd6b0b95d17883a\workspace\vrih_templates"
OUT  = os.path.join(BASE, "VRIH_LaTeX_Submission")

# 清理编译中间产物（.aux/.log/.out）和目视检查图
removed = []
for fn in list(os.listdir(OUT)):
    if fn.endswith((".aux", ".log", ".out", ".synctex.gz")) or fn.startswith("check_page"):
        os.remove(os.path.join(OUT, fn))
        removed.append(fn)

tex = open(os.path.join(OUT, "VRIH-technical-paper.tex"), encoding="utf-8").read()
figs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", tex)

print("cleaned:", removed)
print("\n--- flat layout (no subfolders) ---")
entries = sorted(os.listdir(OUT))
for fn in entries:
    p = os.path.join(OUT, fn)
    print("  %-34s %12s B" % (fn, format(os.path.getsize(p), ",")))

# 硬校验
assert not any(os.path.isdir(os.path.join(OUT, e)) for e in entries), "subfolder present!"
assert "graphicspath" not in tex, "graphicspath still present!"
for f in figs:
    assert "/" not in f, "subdir in includegraphics: " + f
    assert f in entries, "figure referenced but not in package: " + f
    assert os.path.exists(os.path.join(OUT, f)), "missing " + f
print("\nincludegraphics targets:", figs)
print("all figures exist in package root, no subfolder, no graphicspath  ->  OK")

# 打包（只含投稿必需件 + 指南 + highlights）
zip_path = os.path.join(BASE, "VRIH_LaTeX_Submission.zip")
if os.path.exists(zip_path):
    os.remove(zip_path)
order = ["VRIH-technical-paper.tex", "VRIH2026.cls", "Figure_1.jpg", "Figure_2.png",
         "highlights.txt", "上传指南.txt"]
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for fn in order:
        z.write(os.path.join(OUT, fn), fn)
print("\nzip:", zip_path, format(os.path.getsize(zip_path), ","), "B")
with zipfile.ZipFile(zip_path) as z:
    for i in z.infolist():
        print("   ", i.filename, format(i.file_size, ","), "B")
    assert all("/" not in i.filename for i in z.infolist()), "zip contains subdir!"

# .cls 与官方原件逐字节比对，确认未改动
def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()
a = md5(os.path.join(OUT, "VRIH2026.cls"))
b = md5(os.path.join(BASE, "latex", "VRIH2026.cls"))
print("\nVRIH2026.cls md5  package:", a)
print("VRIH2026.cls md5  official:", b)
print("official .cls unmodified:", a == b)
assert a == b
print("\nALL CHECKS PASSED")
