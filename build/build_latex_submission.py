"""
构建符合 Elsevier/KeAi LaTeX 投稿规则的文件包。

依据（Elsevier 官方 LaTeX instructions FAQ 原文）：
  1. "LaTeX submissions containing subfolders cannot be processed by EM.
      All submission files - including figures, tables, and style and bibliographic
      files - must be stored at the same folder level."
  2. "Select the Manuscript item type for .tex, .bbl, .bst, .sty, .bib, .nls,
      .ilg, and .nlo files. Select the Figure item type for images and graphic files."
  3. "Why are my figures not appearing in the PDF? You may have stored your images
      in subfolders. EM cannot process LaTeX submissions in folders with a
      directory structure, so it cannot find files referenced in a different
      directory from the root."

VRIH GFA 图件要求：
  - Photographs (color or grayscale): TIFF/JPG/PNG, >=300 dpi（整页宽 >=2244 px）
  - Bitmapped line drawings:      TIFF/JPG/PNG, >=1000 dpi（整页宽 >=7480 px）
  - 命名 "for example, Figure_1, Figure_2 etc."
"""
import os, re, shutil, zipfile
from PIL import Image

BASE = r"C:\Users\nicomakilove\.minimax\sessions\mvs_e94a67354e2946859dd6b0b95d17883a\workspace\vrih_templates"
WORK = os.path.join(BASE, "vrih_submission")
PROJ = r"E:\HKUSTGZ\HoloSoul\VolOpera"
LATEX = os.path.join(BASE, "latex")
OUT  = os.path.join(BASE, "VRIH_LaTeX_Submission")

# 版面上图片实际占宽：459.2 pt = 6.378 in（由 measure_dpi.py 从编译产物实测）
PLACED_IN = 459.2 / 72.0

if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)

log = []

# ---------------------------------------------------------------- 1. 官方 .cls
cls_src = os.path.join(LATEX, "VRIH2026.cls")
shutil.copyfile(cls_src, os.path.join(OUT, "VRIH2026.cls"))
log.append(f"copied VRIH2026.cls (official, unmodified)  {os.path.getsize(cls_src):,} B")

# ---------------------------------------------------------------- 2. 图件
def resize(src, dst, target_w, fmt, quality=95, dpi_meta=None):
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
        h = round(h0 * target_w / w0)
        im = im.resize((target_w, h), Image.LANCZOS)
    if fmt == "JPEG":
        im.save(dst, "JPEG", quality=quality, optimize=True, progressive=True,
                dpi=(dpi_meta or (300, 300)))
    else:
        im.save(dst, "PNG", optimize=True, dpi=(dpi_meta or (1000, 1000)))
    w, h = Image.open(dst).size
    dpi = w / PLACED_IN
    log.append(f"{os.path.basename(dst)}  {w}x{h}  {os.path.getsize(dst):,} B  "
               f"effective {dpi:.0f} dpi @ {PLACED_IN:.3f} in")
    return w, h, dpi

# Figure_1: 照片复合图 -> 300 dpi 标准。原始 12613x5761 (43MB) 降到 3600px (564 dpi)
f1_src = os.path.join(PROJ, "figures", "fig1.png")
f1 = os.path.join(OUT, "Figure_1.jpg")
resize(f1_src, f1, 3600, "JPEG", quality=93, dpi_meta=(300, 300))

# Figure_2: 示意图（照片+文字框+箭头）-> 取更严的 1000 dpi 线稿标准。
# 从原始 4333x2780 重采样到 6400px（而非从我之前压过的 3000px 再放大，避免二次损失）
f2_src = os.path.join(PROJ, "figures", "fig2.png")
f2 = os.path.join(OUT, "Figure_2.png")
resize(f2_src, f2, 6400, "PNG", dpi_meta=(1000, 1000))

# ---------------------------------------------------------------- 3. 主稿 .tex
tex_src = os.path.join(WORK, "VRIH-technical-paper.tex")
with open(tex_src, "r", encoding="utf-8") as f:
    tex = f.read()

# 3a. 去掉 \graphicspath{{figures/}} —— EM 把所有文件平铺到根目录，
#     保留该指令会导致 EM 在根目录找不到图（FAQ 第 3 条原文）
tex, n_gp = re.subn(r"\\graphicspath\{\{figures/\}\}\s*\n", "", tex)

# 3b. 图文件名改为与上传名一致（Figure_1 / Figure_2），否则 EM 编译找不到
tex, n_i1 = re.subn(r"\\includegraphics\[[^\]]*\]\{fig1\.jpg\}",
                    r"\\includegraphics[width=\\textwidth]{Figure_1.jpg}", tex)
tex, n_i2 = re.subn(r"\\includegraphics\[[^\]]*\]\{fig2\.png\}",
                    r"\\includegraphics[width=\\textwidth]{Figure_2.png}", tex)

# 3c. 源文件头部注释同步（写明平铺结构与上传项）
tex = tex.replace(
    "%        图片 fig1.jpg / fig2.png 需单独上传到投稿系统 (item type = Figure)",
    "%        投稿上传文件（全部平铺，无子文件夹）：\n"
    "%          VRIH-technical-paper.tex   -> item type = Manuscript\n"
    "%          VRIH2026.cls               -> item type = Manuscript（编译必需）\n"
    "%          Figure_1.jpg               -> item type = Figure\n"
    "%          Figure_2.png               -> item type = Figure\n"
    "%        .tex 中的图名与上传名必须完全一致，EM 才能编译定位。")

with open(os.path.join(OUT, "VRIH-technical-paper.tex"), "w", encoding="utf-8") as f:
    f.write(tex)
log.append(f"tex patched: graphicspath removed={n_gp}, fig refs renamed={n_i1}+{n_i2}")

# 校验没有残留的子目录引用
leftover = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", tex)
log.append("includegraphics targets now: " + ", ".join(leftover))
assert all("/" not in p for p in leftover), "still has subdir path!"
assert n_gp == 1 and n_i1 == 1 and n_i2 == 1, "patch count mismatch"

# ---------------------------------------------------------------- 4. 打包
zip_path = os.path.join(BASE, "VRIH_LaTeX_Submission.zip")
if os.path.exists(zip_path):
    os.remove(zip_path)
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for fn in sorted(os.listdir(OUT)):
        z.write(os.path.join(OUT, fn), fn)
log.append(f"zip: {zip_path}  {os.path.getsize(zip_path):,} B  "
           f"{len(os.listdir(OUT))} entries (flat)")

out_txt = os.path.join(BASE, "build_latex_submission_log.txt")
with open(out_txt, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
print("\n".join(log))
print("\nOK ->", OUT)
