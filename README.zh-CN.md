# GVC Research Plot Skill

[English](README.md) | **简体中文**

![Table → GVC Research Plot Skill → 各类 Plot](examples/readme/table-to-plots-hero-v2.png)

将实验表格转换为可复现、适合论文排版的图表。默认采用 GVC 橙色风格，同时输出四套配色供选择；支持单栏图、一栏内两图并排、跨双栏三图并排，并附带官方 CVPR 模板中的实际编译示例。

这是给 Codex 等支持 `SKILL.md` 的智能体使用的工作流，加上可独立运行的 Matplotlib 脚本。它会先核对数据和比较条件，再选择图型，不把每张表机械地转换成柱状图。

> **Skill 名称与调用名：** `research-plot-skill`，调用时使用 `$research-plot-skill`。所有示例数值和示例论文正文均为合成内容，不代表研究结果。

[查看 GVC 论文示例 PDF](examples/cvpr/A_gvc.pdf) · [查看四套配色合集 PDF](examples/cvpr/cvpr-four-palettes.pdf)

## 图表示例

以下图表均使用合成数据。可直接比较配色、图型和论文中的排版效果。

### 使用与未使用 Skill：同一篇论文的全部图表对比

**左侧：普通 Matplotlib 基础方案。右侧：实际使用 `research-plot-skill`。** 两套论文的全部 8 幅组合图（19 个子图，覆盖 9 类图型）均已替换，保持合成数据、正文、caption、CVPR 样式、每幅图的宽高和所在页码一致。两份论文均实际编译两遍，以下是编译后页面的截图。

这是两个具体绘图方案的示意对比，不代表所有未使用 Skill 的输出结果。

[查看完整对比 PDF](examples/skill-comparison/all-figures-before-after.pdf) · [未使用 Skill 的论文](examples/skill-comparison/before-paper.pdf) · [使用 Skill 的论文](examples/skill-comparison/after-paper.pdf)

#### 第 2 页 · 图 1–2

[![CVPR 第 2 页：左侧全部未使用 Skill，右侧全部使用 Skill](examples/skill-comparison/page-2-before-after.png)](examples/skill-comparison/page-2-before-after.png)

#### 第 3 页 · 图 3–5

[![CVPR 第 3 页：左侧全部未使用 Skill，右侧全部使用 Skill](examples/skill-comparison/page-3-before-after.png)](examples/skill-comparison/page-3-before-after.png)

#### 第 4 页 · 图 6–8

[![CVPR 第 4 页：左侧全部未使用 Skill，右侧全部使用 Skill](examples/skill-comparison/page-4-before-after.png)](examples/skill-comparison/page-4-before-after.png)

附带[共用论文源码](examples/skill-comparison/latex/paper.tex)、[数据](examples/skill-comparison/data.json)和[图表清单](examples/skill-comparison/figure-manifest.json)。复现编译：进入 `examples/skill-comparison/latex`，将 `pdflatex -interaction=nonstopmode -halt-on-error -output-directory .. before-paper.tex` 执行两遍，再对 `after-paper.tex` 执行同样操作。两份入口只切换图表目录，共用同一份正文。

### 四套配色：完整 CVPR 预览稿，四页从左到右

每套预览均直接渲染对应的已编译 CVPR PDF，将完整第 1–4 页按原顺序从左到右排成一行，保留实际正文、图表、caption 和页面布局。点击预览可放大，也可打开对应 PDF 查看清晰的完整页面。

#### A · GVC（默认）

品牌橙 + 深蓝 + 深灰。 [查看 PDF](examples/cvpr/A_gvc.pdf)

[![A · GVC（默认）：CVPR PDF 完整第 1–4 页，从左到右](examples/readme/cvpr-pages-A_gvc.png)](examples/readme/cvpr-pages-A_gvc.png)

#### B · 深蓝紫

深蓝 + 紫色 + 灰色。 [查看 PDF](examples/cvpr/B_navy_purple.pdf)

[![B · 深蓝紫：CVPR PDF 完整第 1–4 页，从左到右](examples/readme/cvpr-pages-B_navy_purple.png)](examples/readme/cvpr-pages-B_navy_purple.png)

#### C · 青绿橙

青绿 + 橙色 + 灰色。 [查看 PDF](examples/cvpr/C_teal_orange.pdf)

[![C · 青绿橙：CVPR PDF 完整第 1–4 页，从左到右](examples/readme/cvpr-pages-C_teal_orange.png)](examples/readme/cvpr-pages-C_teal_orange.png)

#### D · 紫青蓝

紫色 + 青蓝 + 灰色。 [查看 PDF](examples/cvpr/D_violet_cyan.pdf)

[![D · 紫青蓝：CVPR PDF 完整第 1–4 页，从左到右](examples/readme/cvpr-pages-D_violet_cyan.png)](examples/readme/cvpr-pages-D_violet_cyan.png)

### 九种图型

以下使用默认 GVC 风格；橙色横向柱图内名称为白字，缺失数据保留缺口。图片可点击查看原尺寸。

| 折线图：数值参数变化 | 纵向柱图：离散消融 | 横向柱图：柱内名称 |
| --- | --- | --- |
| ![折线图](examples/readme/line.png) | ![纵向柱图](examples/readme/bar.png) | ![横向柱图](examples/readme/barh.png) |

| 分组柱图：跨数据集比较 | 点图：离散方法比较 | 散点图：质量与成本权衡 |
| --- | --- | --- |
| ![分组柱图](examples/readme/grouped.png) | ![点图](examples/readme/dot.png) | ![Pareto 散点图](examples/readme/scatter.png) |

| 热图：双超参消融 | 箱线图：原始样本分布 | 误差棒：已提供的不确定性 |
| --- | --- | --- |
| ![方形热图](examples/readme/heatmap.png) | ![箱线图](examples/readme/box.png) | ![误差棒图](examples/readme/errorbar.png) |

### 单栏两图：放入双栏论文的一栏

组合宽度为 `\linewidth = 3.28125 in`，主体字 8 pt。图下方的编号与子标题分别居中，柱内名称使用白色。

<img src="examples/cvpr/figures/A_gvc/column_two_1.png" alt="单栏内两图并排：质量和吞吐率" width="48%">

### 双栏三图：横跨双栏版心

组合宽度为 `\textwidth = 6.875 in`，主体字 9 pt。面板更宽、更扁，实际内容边界间距一致。这里与上方示例按近似相同的物理比例展示，页面宽度由 GitHub 视窗决定。

<img src="examples/cvpr/figures/A_gvc/fullwidth_three_1.png" alt="跨双栏三图并排：质量、吞吐率和消融" width="100%">

方形热图在三图组合里仍保持等比例格子：

![跨双栏三图：方形热图、原始样本箱线图和误差棒](examples/cvpr/figures/A_gvc/fullwidth_three_3.png)

### 放入真实 CVPR 模板后的页面

以下为附带 PDF 的第 2 页实际渲染，同页展示跨双栏三图和一栏内两图；正文是明确标注的虚构排版文本。

![官方 CVPR 模板中的实际页面：跨双栏三图与单栏两图](examples/readme/cvpr-page.png)

复现四页平铺预览：运行 `python scripts/render_cvpr_pages.py`；源 PDF 哈希、页序和渲染尺寸见 [页面预览来源记录](examples/readme/cvpr-pages.json)。九类独立图来自下文图库命令生成的 `A_gvc/`，两种论文组合来自 `paper_layouts.py`。标题下的流程插画由 imagegen 生成，仅表示输入与输出关系；数据图由 Matplotlib 脚本绘制。

## 能做什么

- 读取粘贴表格、CSV/TSV、LaTeX 表格和截图；Excel/PDF 通过智能体所在环境的对应工具读取。
- 支持折线、纵向柱图、横向柱图、分组柱图、点图、质量与成本散点图、热图、箱线图和误差棒，共九类图型。
- 每次默认生成 A/B/C/D 四套方案，数据、顺序、坐标范围、几何和标注一致，只更换配色。明确只要单套时遵循当前要求。
- 输出 PNG 预览、PDF/SVG 矢量图、可运行源码、清洗后数据及来源与检查说明。
- 按最终论文物理尺寸绘制，以 tight bbox 导出后匹配 `\linewidth` 或 `\textwidth`，保留字体和线宽的点数。
- 保留缺失值，不虚构数据、误差棒、显著性或未测量的趋势。

## 安装到 Codex

需要 Git、Python 3.10+。建议在虚拟环境中安装依赖。

```bash
git clone https://github.com/GVCLab/research-plot-skill.git
cd research-plot-skill
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

将当前仓库作为 Skill 安装到 Codex 的技能目录。下面通过符号链接复用同一份源码；若目标已存在，先检查已有版本，选择在原位置更新或备份后替换，不要覆盖未保存修改。

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
ln -s "$PWD" "${CODEX_HOME:-$HOME/.codex}/skills/research-plot-skill"
```

让 Codex 重新发现 Skills 后，在聊天中调用：

```text
使用 $research-plot-skill，把下面的消融表变成论文图。
默认 GVC 风格，同时给我四套配色，输出 PDF/SVG/PNG、源码和数据。
这组图放在双栏论文的一栏中，两张并排。
[粘贴表格]
```

该 Skill 可以自动被相关任务选中，也可以显式调用。独立运行下列脚本不需要 Codex。

Skill 指令：[English](SKILL.md) · [简体中文](SKILL.zh-CN.md)。智能体默认读取英文入口 `SKILL.md`，中文翻译单独保留。

## 快速体验

以下命令从仓库根目录运行，输出到被 Git 忽略的 `generated/`。脚本内置的是合成示例数据。

### 九类图型与四套配色

```bash
python scripts/render_gallery.py --output-dir generated/gallery
```

每套目录包含九种独立图的 PNG/PDF/SVG 和图库；输入副本保存为 `data.json`。明确只生成 GVC 一套时：

```bash
python scripts/render_gallery.py --output-dir generated/gallery-gvc --palette A_gvc
```

### 一栏两图、双栏三图

```bash
python scripts/paper_layouts.py \
  --output-dir generated/paper \
  --column-width 3.28125 \
  --text-width 6.875
python scripts/build_paper_proof.py --input-dir generated/paper
```

宽度单位为英寸。这里采用附带 CVPR 示例的实测宽度；换模板时重新读取真实宽度。每套配色生成 5 组一栏两图、3 组跨双栏三图，覆盖九类图型。`build_paper_proof.py` 生成整页物理尺寸校样，**实际模板校验需使用下面的 LaTeX 示例**。

### Scaling curve 示例

```bash
python references/example_scaling.py --output-dir generated/scaling
```

该例保留一个缺失点，展示四套曲线风格与数据文件导出。

## 用自己的表格

在智能体中提供表格及指标单位、↑/↓ 方向、数据来源、实验条件和目标版式。截图会先转录并核对；关键数值不清楚时保留待确认项。

```text
把这个窗口消融表画成两张并排的图：质量与速度。
横轴使用真实窗口间距，缺失数据不要连线。
用于双栏论文的一栏，linewidth 为 3.28125 in。
图内用英文，四套配色，默认展示 GVC。
```

Python 脚本是显式数据绘图工具，**不是通用 CSV/OCR 命令行转换器**。可修改 `references/chart-fixtures.json` 的示例副本，或编写脚本调用 `scripts/figure_charts.py`；不要在真实实验中误用合成数据。

最小可运行示例（从仓库根目录运行）：

```python
from pathlib import Path
import sys
sys.path.insert(0, str(Path('scripts').resolve()))
from paper_style import apply_style, canvas, export, palette_context, PALETTES
import figure_charts as charts
import matplotlib.pyplot as plt

# Synthetic demonstration; replace with verified measurements.
for palette in PALETTES:
    with palette_context(palette):
        apply_style(11)
        fig, ax = canvas()
        charts.bars(ax, ['Base', 'Local', 'Temporal', 'Full'],
                    [21, 25, 32, 36], horizontal=True, inside_labels=True)
        ax.set_xlabel('Speed (FPS) ↑')
        charts.panel_caption(ax, '(a) Throughput', fontsize=11)
        charts.fit_inside_labels(fig)
        target = Path('generated/custom') / palette / 'throughput'
        target.parent.mkdir(parents=True, exist_ok=True)
        export(fig, target)
        plt.close(fig)
```

完整数据来源、单位和转换记录应随自己的图一并交付；该代码片段只展示绘图接口。

## 默认风格与排版规则

### 四套配色

| 键 | 主方法 | 主要对照 | 参考基线 |
| --- | --- | --- | --- |
| `A_gvc`（默认） | `#FE4A04` | `#0D00B2` | `#5C5A5A` |
| `B_navy_purple` | `#244F87` | `#8462AE` | `#888888` |
| `C_teal_orange` | `#007F78` | `#D77727` | `#888888` |
| `D_violet_cyan` | `#7045A0` | `#239CAF` | `#888888` |

白底，GVC 文字和坐标轴为 `#2F2F41`。GVC 橙色横向柱图的柱内名称统一白色；热图数字和其他配色的柱内文字根据底色自动选择黑白。同一方法跨图保持颜色、marker 和线型含义。GVC 热图的浅橙/深橙是派生色。颜色来源与适用范围见 [GVC 风格说明](references/gvc-style.md)。

### 尺寸、字号、间距

| 用途 | 默认尺寸/字体 | 规则 |
| --- | --- | --- |
| 独立单栏图 | 无模板时暂用 3.35 × 3.35 in，主体约 11 pt | 方形外壳，包含标签和说明 |
| 一栏两图 | 按该处栏宽，主体 8 pt | 每个面板初始采用方形外壳 |
| 跨双栏三图 | 按版心宽度，主体 9 pt | 更宽、更扁的面板 |
| 热图 | 并排小图格内数字 7/8 pt | 格子等比例；方阵绘图区保持方形 |

- `(a)/(b)/(c)` 和子标题统一放在横轴标签下方，居中于各自绘图区。
- 整图论文 caption 居中；相邻子图按包含刻度、轴名与说明的实际内容边界计算间距，默认约 3 mm，紧凑且能区分。
- 导出统一使用 tight bbox；裁边后的宽度匹配目标插入宽度。等比例热图的高度可以自然变化，避免拉伸格子。
- 长名称优先横向柱内标注，实际测量文字边界；放不下时调整表达，不静默裁切。
- 字体优先 Arial，环境缺少时可回退到 DejaVu Sans。换字体、内容或模板后应重新渲染检查。

详细参数见 [论文布局](references/paper-layouts.md)，选图依据见 [图型决策](references/chart-decisions.md)。当前任务与目标模板要求优先于默认值。

## 官方 CVPR 模板验证

仓库附带 [可编译示例](examples/cvpr/latex/A_gvc.tex)、四套 PDF、输入图表及编译日志。模板来自 [cvpr-org/author-kit](https://github.com/cvpr-org/author-kit/tree/7f4a6a18cf2f4b283560fb92aced3137af65bc9f)，固定提交 `7f4a6a18cf2f4b283560fb92aced3137af65bc9f`，示例为 CVPR 2027 review 模式。来源和原样式 SHA-256 记录在 [template-source.json](examples/cvpr/template-source.json)。`cvpr.sty` 保持原样。

实际测得单栏宽 3.28125 in、版心宽 6.875 in。示例导言区显式设置了正的浮动图间距和居中 caption；这属于示例配置，不是对官方样式文件的修改。示例正文为用于检查页面排版的英文虚构论文。

需要带相应 LaTeX 宏包的 TeX Live/MacTeX 和 `pdflatex`。重新生成全部输入并编译四套文档：

```bash
python scripts/paper_layouts.py \
  --output-dir examples/cvpr/figures \
  --column-width 3.28125 --text-width 6.875

cd examples/cvpr/latex
for name in A_gvc B_navy_purple C_teal_orange D_violet_cyan; do
  pdflatex -interaction=nonstopmode -halt-on-error -output-directory .. "$name.tex" || exit 1
  pdflatex -interaction=nonstopmode -halt-on-error -output-directory .. "$name.tex" || exit 1
done
cd ../../..
RESEARCH_CVPR_FIXTURE="$PWD/examples/cvpr" python -m unittest discover -s tests -v
```

这会更新四个单独 PDF 和日志；合集 PDF 是发布时的快照，需另行合并才会更新。换模板版本、栏宽或字体后需要重新测量与编译，不能直接沿用旧验证结论。普通整页校样不等于官方模板校验，也不证明投稿合规。

## 测试

```bash
# 基础测试；未指定模板产物时，7 项 CVPR 检查明确跳过
python -m unittest discover -s tests -v

# 完整检查，含仓库附带的实际模板编译产物
RESEARCH_CVPR_FIXTURE="$PWD/examples/cvpr" python -m unittest discover -s tests -v
```

覆盖数值和标签对应、缺失与零值、零基线、Pareto 四种方向、已提供误差的定义、方形热图、白色柱内名称、四套配色一致性、实际内容间距、PNG/PDF/SVG 解码和物理宽度。CVPR 检查读取实际 PDF 中的字体点数、插图宽度、caption 位置和编译日志，并渲染所有页面。

集成测试检查的是给定编译产物，不会自行启动 LaTeX；验证修改后的绘图逻辑时，先重新生成图表并编译。自动通过后仍需人工查看最终图，不能证明 OCR 正确、实验公平、统计假设成立或审美通过。完整范围见 [测试说明](references/testing.md)。

本次发布检查（2026-12-09）：110 项测试通过，无跳过，包含上述 7 项 CVPR 产物检查；README 的 Python 示例已实际运行，生成的 PDF 柱内名称为白色。该结果针对本次版本与附带产物，不代替后续修改后的重新验证。

## 仓库结构

```text
SKILL.md                       英文智能体工作流入口
SKILL.zh-CN.md                 工作流中文翻译
agents/openai.yaml             Codex 展示信息和默认调用
scripts/
  paper_style.py               GVC/四套配色、尺寸、tight 导出
  figure_charts.py             九类图型与标注边界检查
  render_gallery.py            图型图库
  render_cvpr_pages.py         PDF 四页横向平铺预览
  paper_layouts.py             一栏两图、跨双栏三图
  build_paper_proof.py         物理尺寸整页校样
references/
  chart-fixtures.json          明确标注的合成示例数据
  example_scaling.py           可运行曲线示例
  *.md                        图型、收藏示例、风格、布局和测试依据
examples/cvpr/
  figures/                    四套配色 × 八组组合图
  latex/                      官方样式与示例论文源码
  *.pdf / *.log               已编译文档与检查依据
tests/                         unittest 行为和产物检查
requirements.txt               Python 依赖最低版本
```

## 常见问题

**为什么不总用柱状图？** 数值参数适合折线；离散方法适合点图或柱图；质量与成本权衡适合散点；双超参适合热图。不同量纲通常用对齐小多图。

**为什么缺失点不连线？** 未报告或看不清的数值不等于零，也不代表存在平滑趋势。保留原始缺口。

**为什么柱内长名称会报错？** 边界检查要求文字完整处于柱内。极短柱、零宽柱或长名称可能需要缩写、换行或改用点图；不能靠裁切假装放得下。

**更改了数据后图很拥挤怎么办？** 减少刻度、调整可追溯短名、拆分面板或改跨双栏，然后重新渲染，不把整张图缩小来硬塞。

**可以只生成一套吗？** 可以，当前指令优先；图库命令支持 `--palette A_gvc`，自定义脚本使用 `palette_context`。论文组合示例脚本默认生成全部四套。

**依赖与许可证？** Python 依赖见 `requirements.txt`，最低版本不代表所有未来版本均已验证。官方 CVPR 样式保留其原始声明，参见 [第三方说明](THIRD_PARTY_NOTICES.md)。仓库尚未为原创内容指定独立开源许可证。
