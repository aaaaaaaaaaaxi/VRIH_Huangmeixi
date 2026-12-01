# VRIH_Huangmeixi — 黄梅戏数字人重建技术论文（VRIH 投稿）

**目标期刊**：Virtual Reality & Intelligent Hardware (Elsevier/KeAi) — 计算机图形学与多媒体 → **CCF C 类**（官方第七版目录，序号 14）
**投稿系统**：https://www.editorialmanager.com/vrih/default.aspx
**稿件状态**：技术论文正文已定稿（10 页），等待补齐技术硬数据与元数据后投稿。

---

## 仓库结构

```
.
├── submission/                     ← 投稿上传包（EM 里逐个上传这 4 个文件）
│   ├── VRIH-technical-paper.tex    主稿 LaTeX
│   ├── VRIH2026.cls                期刊官方类文件（UTF-8 原版，未做任何改动）
│   ├── Figure_1.jpg               图 1  照片复合图  3600×1644  有效 564 dpi
│   ├── Figure_2.png               图 2  管线示意图  6400×4106  有效 1003 dpi
│   ├── highlights.txt             3–5 条 bullet，每条 ≤85 字符（可选上传件）
│   └── 上传指南.txt                EM 逐步操作 + item type 对照 + 待补项
│
├── template/                       ← 期刊官方模板原件（只读参考，勿改）
│   ├── VRIH-1.tex                  官方样例稿（含样例作者信息，仅供参照版式）
│   ├── VRIH2026.cls                官方类文件原件
│   ├── VRIH-t1.eps                 官方示例插图（Illustrator 生成，4.36 MB）
│   ├── VRIH-1.pdf                  官方样例编译产物
│   └── Readme.txt                  模板说明（TeX Live 2025 / XeLaTeX）
│
├── build/                          ← 构建脚本（可重跑，复现投稿包）
│   ├── build_latex_submission.py   按 Elsevier/KeAi LaTeX 规则构建投稿包（去 graphicspath、改图名）
│   ├── rebuild_pkg.py              取远端官方 UTF-8 版 .cls + 从源项目重采样两图，重建 submission/
│   ├── finalize_package.py         清理编译中间产物 + 目视检查图件
│   ├── measure_dpi.py              实测版面占宽并核算图件有效 dpi
│   ├── check_overlap.py            两稿文字重叠度（difflib 不重叠块计法）
│   └── check_similarity.py         n-gram 包含率（含计数偏差，仅参考）
│
├── manuscript-pdf/                 ← 编译产物预览
│   └── VRIH-technical-paper.pdf    10 页，XeLaTeX 两遍 exit=0
│
└── .gitignore                      忽略 LaTeX 中间产物
```

---

## 投稿要点（依据 Elsevier / VRIH 官方原文）

### 为什么 submission/ 里是平铺的

Elsevier 官方 LaTeX instructions FAQ 原文：

> "LaTeX submissions containing subfolders cannot be processed by EM. All submission files – including figures, tables, and style and bibliographic files – must be stored at the same folder level."

> "Why are my figures not appearing in the PDF? You may have stored your images in subfolders. EM cannot process LaTeX submissions in folders with a directory structure, so it cannot find files referenced in a different directory from the root."

因此主稿里已**删除 `\graphicspath{{figures/}}`**（原稿有此指令，照原样上传 EM 编译出来会是两页空白图），且图名改为与上传名严格一致。

### Item type 对照

| 文件 | Item Type | 说明 |
|---|---|---|
| `VRIH-technical-paper.tex` | **Manuscript** | 正文源文件 |
| `VRIH2026.cls` | **Manuscript** | 类文件，编译必需；选错类型 EM 只给编辑一个 error log PDF |
| `Figure_1.jpg` | **Figure** | 独立图件 |
| `Figure_2.png` | **Figure** | 独立图件 |
| `highlights.txt` | Highlights / Research Highlights | 期刊"鼓励提供" |
| 利益冲突声明 .docx | 冲突声明类 | 从 declarations.elsevier.com 导出，单独上传 |

官方 FAQ 原文："Select the Manuscript item type for .tex, .bbl, .bst, .sty, .bib, .nls, .ilg, and .nlo files. Select the Figure item type for images and graphic files."

EM 文档补充："Each journal defines their own list of types; common examples include Manuscript, Figure, and Author Declaration."

**Description 栏不要填作者姓名或机构**——EM 官方说明该栏会显示在 PDF 页面左上角，审稿人可见。

### 篇幅

**VRIH 正刊（Article / Research papers）没有页数上限。** GFA 的 Article types 表中只有 Rapid communications 一类写明 "should not exceed four pages"。真正的硬性长度限制是：

- 摘要 ≤250 词
- 关键词 1–7 个
- Highlights 3–5 条，每条 ≤85 字符（鼓励项）
- Graphical abstract ≥1328 px 宽（鼓励项）

### 图件分辨率

版面实际占宽 459.2 pt = 6.378 in（由 `build/measure_dpi.py` 从编译产物实测，非估算）。

| 图 | 尺寸 | 有效 dpi | GFA 标准 | 判定 |
|---|---|---|---|---|
| Figure_1.jpg | 3600×1644 | 564 | 照片 ≥300 dpi | ✓ |
| Figure_2.png | 6400×4106 | 1003 | 位图线条图 ≥1000 dpi | ✓ |

### 编译

```
xelatex -interaction=nonstopmode VRIH-technical-paper.tex   # 跑两遍
```

模板基于 **TeX Live 2025**，推荐 **XeLaTeX**。类文件里 `\RequirePackage{fontspec}`，pdfLaTeX 必然失败。
主稿导言区已做两处兼容处理（不改动官方 `.cls`）：
1. 字体回退：`\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\setmainfont{TeX Gyre Termes}}`
2. 页眉覆盖：官方 `VRIH2026.cls` 第 657 行把奇数页页眉写死成样例论文的作者和标题，已用 `\fancyhead[CO]{\bahao\@runhead}` 覆盖。

---

## 投稿前待补（阻塞项）

### A. 技术硬数据（正文 7 处 `% TODO(VERIFY)`）

这是决定本稿是"技术论文"还是"系统介绍"的关键——评审没有这些数字无法判断工程可行性：

1. 压缩前后每帧模型体积、总体积
2. 每帧 Gaussian 数量、压缩后点/参数数量
3. Quest 3 端实际渲染帧率与延迟
4. 重建精度 PSNR / SSIM / LPIPS
5. 训练与推理耗时
6. 32 视图采集的相机参数
7. 重复拍摄一致性数据（若有）

### B. 元数据（正文已留占位，替换后删掉方括号提示）

作者姓名 / 单位 / 通讯作者邮箱、`\ensubject` 最终取值、致谢、基金、生成式 AI 使用声明、数据可用性声明。

### C. DynGSplat-Unity 的正式出处

源稿中仅为裸脚注名，无作者、无版本号，无法生成合规引用。需补齐仓库/作者/版本，或改写为匿名描述。

### D. 建议增补两节

`§Reconstruction quality` 与 `§Failure modes`。VRIH 正刊无页数上限，可放心加，不需压缩现有内容。

---

## 关于 CHI 2027 稿

CHI 2027 稿（54 人用户研究）已于 2026-11-30 被拒稿。

**合规状态**：VRIH GFA 投稿声明要求 "the article is not under consideration for publication elsewhere"，CHI 退出审议后该障碍已解除，可正常投稿。

**⚠️ arXiv 顺序提醒**：未被发表 / 未挂 arXiv 的稿子不在 iThenticate 数据库中，所以"会议版被拒 → 期刊版"本身不产生查重风险；但一旦把 CHI 版挂上 arXiv 预印本，CrossCheck 立刻可检索到，自重叠会可见。

实测两稿重叠 **15.31%**（difflib 不重叠匹配块计法，等价于 iThenticate 实际算法；注意 n-gram 包含率会虚高报 ~31%，不可用）。重叠集中在动作库表格（46 词连续相同）与古戏台地点描述（24 词）这类事实性清单——改写反而会写错；散文段落已全部改写。

建议：**VRIH 投出去之前先不动 arXiv**；或先把重叠处改写。

VRIH GFA 明确允许预印本："Sharing preprints, such as on a preprint server, will not count as prior publication."

**CHI 稿后续可选出路**：CHI 2027 Posters（2027-01-21 截稿，≤4 页，非存档可复用）／MobileHCI 2027（CCF B，2027-02-17）／VRST 2027／ISMAR 2027。

---

## 参考

- VRIH 作者指南：https://www.keaipublishing.com/en/journals/virtual-reality-and-intelligent-hardware/guide-for-authors/
- Elsevier LaTeX instructions（EM 上传规则权威来源）：https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions
- CHI 2027 评审流程：https://chi2027.acm.org/authors/papers/papers-review-process/
- 源项目（只读，未修改）：`E:\HKUSTGZ\HoloSoul\VolOpera`
