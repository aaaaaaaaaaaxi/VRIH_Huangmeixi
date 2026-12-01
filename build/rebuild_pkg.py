"""
用远端仓库的官方 UTF-8 原版文件重建投稿包。
远端基线（已核实）：
  VRIH2026.cls  -> LaTeX 代码 586 行与官方完全一致，仅注释编码为 UTF-8（本地副本是 GBK 转码）
  VRIH-t1.eps   -> md5 与官方完全一致
  Readme.txt    -> 归一化后与官方一致
  VRIH-1.tex    -> 官方样例稿（仅作模板参考，不进投稿上传清单）
"""
import os, re, shutil, hashlib
from PIL import Image

BASE   = r"C:\Users\nicomakilove\.minimax\sessions\mvs_e94a67354e2946859dd6b0b95d17883a\workspace\vrih_templates"
REMOTE = r"C:\Users\nicomakilove\AppData\Local\Temp\vrih_probe"
PROJ   = r"E:\HKUSTGZ\HoloSoul\VolOpera"
WORK   = os.path.join(BASE, "vrih_submission")
OUT    = os.path.join(BASE, "VRIH_LaTeX_Submission")

PLACED_IN = 459.2 / 72.0   # 版面上图片实际占宽（measure_dpi.py 实测）
log = []

if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)

def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

# ---- 1. 官方 UTF-8 类文件（取自远端，保证与期刊原版逐字节一致）----
cls_src = os.path.join(REMOTE, "VRIH2026.cls")
shutil.copyfile(cls_src, os.path.join(OUT, "VRIH2026.cls"))
log.append("VRIH2026.cls <- remote official (UTF-8)  md5=%s  %d B"
           % (md5(cls_src)[:12], os.path.getsize(cls_src)))

# ---- 2. 图件：直接从源项目原始文件重采样（源项目只读）----
def resize(src, dst, target_w, fmt, quality=93, dpi_meta=None):
    im = Image.open(src)
    if im.mode in ("RGBA", "P", "LA"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        im = im.convert("RGBA")
        bg.paste(im, mask=im.split()[-1])
        im = bg
    else:
        im = im.convert("RGB")
    w0, h0 = im.size
    if target_w and w0 != target_w:
        im = im.resize((target_w, round(h0 * target_w / w0)), Image.LANCZOS)
    if fmt == "JPEG":
        im.save(dst, "JPEG", quality=quality, optimize=True, progressive=True, dpi=(dpi_meta or (300, 300)))
    else:
        im.save(dst, "PNG", optimize=True, dpi=(dpi_meta or (1000, 1000)))
    w, h = Image.open(dst).size
    log.append("%s  %dx%d  %d B  eff %.0f dpi" % (os.path.basename(dst), w, h,
               os.path.getsize(dst), w / PLACED_IN))

resize(os.path.join(PROJ, "figures", "fig1.png"), os.path.join(OUT, "Figure_1.jpg"),
       3600, "JPEG", 93, (300, 300))
resize(os.path.join(PROJ, "figures", "fig2.png"), os.path.join(OUT, "Figure_2.png"),
       6400, "PNG", dpi_meta=(1000, 1000))

# ---- 3. 主稿 tex ----
tex = open(os.path.join(WORK, "VRIH-technical-paper.tex"), encoding="utf-8").read()
tex, n_gp = re.subn(r"\\graphicspath\{\{figures/\}\}\s*\n", "", tex)
tex, n_i1 = re.subn(r"\\includegraphics\[[^\]]*\]\{fig1\.jpg\}",
                    r"\\includegraphics[width=\\textwidth]{Figure_1.jpg}", tex)
tex, n_i2 = re.subn(r"\\includegraphics\[[^\]]*\]\{fig2\.png\}",
                    r"\\includegraphics[width=\\textwidth]{Figure_2.png}", tex)
tex = tex.replace(
    "%        图片 fig1.jpg / fig2.png 需单独上传到投稿系统 (item type = Figure)",
    "%        投稿上传文件（全部平铺，无子文件夹）：\n"
    "%          VRIH-technical-paper.tex   -> item type = Manuscript\n"
    "%          VRIH2026.cls               -> item type = Manuscript（编译必需）\n"
    "%          Figure_1.jpg               -> item type = Figure\n"
    "%          Figure_2.png               -> item type = Figure\n"
    "%        .tex 中的图名与上传名必须完全一致，EM 才能编译定位。")
with open(os.path.join(OUT, "VRIH-technical-paper.tex"), "w", encoding="utf-8", newline="\n") as f:
    f.write(tex)
log.append("tex patched: graphicspath removed=%d, fig refs renamed=%d+%d" % (n_gp, n_i1, n_i2))
assert n_gp == 1 and n_i1 == 1 and n_i2 == 1

figs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", tex)
for f in figs:
    assert "/" not in f and os.path.exists(os.path.join(OUT, f)), f
log.append("includegraphics targets OK: %s" % ", ".join(figs))

with open(os.path.join(BASE, "build_log.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(log))
print("\n".join(log))
