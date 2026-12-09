# GVC Research Plot Skill

**English** | [简体中文](README.zh-CN.md)

![Table → GVC Research Plot Skill → Plots](examples/readme/table-to-plots-hero-v2.png)

Turn experiment tables into reproducible, publication-ready plots. The default GVC orange style comes with four palette options, standalone single-column figures, two plots within one column, and three plots across two columns, plus examples compiled in the official CVPR template.

This repository combines a workflow for Codex and other agents that support `SKILL.md` with standalone Matplotlib scripts. It checks the data and comparison conditions before choosing a chart type, rather than turning every table into a bar chart.

> **Skill name and invocation:** `research-plot-skill`; invoke it with `$research-plot-skill`. All example values and the example manuscript text are synthetic and do not represent research findings.

[View the GVC paper example PDF](examples/cvpr/A_gvc.pdf) · [View all four palettes in one PDF](examples/cvpr/cvpr-four-palettes.pdf)

## Plot examples

All plots below use synthetic data. Compare the palettes, chart types, and layouts as they appear in a paper.

### With and without the skill: every figure in the same paper

**Left: plain Matplotlib. Right: actual `research-plot-skill` output.** All 8 figure compositions (19 panels covering 9 chart types) are replaced in both versions. They share the same synthetic data, manuscript, captions, CVPR style, figure widths and heights, and page placement. Both papers were compiled twice; these are screenshots of the actual resulting pages.

This illustrates two specific plotting workflows, not a benchmark of all outputs produced without the skill.

[View the complete comparison PDF](examples/skill-comparison/all-figures-before-after.pdf) · [Without-skill paper](examples/skill-comparison/before-paper.pdf) · [With-skill paper](examples/skill-comparison/after-paper.pdf)

#### Page 2 · Figures 1–2

[![All figures without the skill (left) and with the skill (right), CVPR page 2](examples/skill-comparison/page-2-before-after.png)](examples/skill-comparison/page-2-before-after.png)

#### Page 3 · Figures 3–5

[![All figures without the skill (left) and with the skill (right), CVPR page 3](examples/skill-comparison/page-3-before-after.png)](examples/skill-comparison/page-3-before-after.png)

#### Page 4 · Figures 6–8

[![All figures without the skill (left) and with the skill (right), CVPR page 4](examples/skill-comparison/page-4-before-after.png)](examples/skill-comparison/page-4-before-after.png)

The [shared manuscript source](examples/skill-comparison/latex/paper.tex), [data](examples/skill-comparison/data.json), and [figure manifest](examples/skill-comparison/figure-manifest.json) are included. To recompile, enter `examples/skill-comparison/latex` and run `pdflatex -interaction=nonstopmode -halt-on-error -output-directory .. before-paper.tex` twice, then do the same for `after-paper.tex`. The two drivers select different figure directories while using the same manuscript.

### Four palettes: complete CVPR proofs, four pages from left to right

Each preview is rendered directly from its compiled CVPR PDF. All four complete pages appear in one row, ordered 1–4 from left to right, preserving the actual manuscript, figures, captions, and layout. Click a preview to enlarge it, or open its PDF for readable full-size pages.

#### A · GVC (default)

Brand orange + deep blue + dark gray. [View PDF](examples/cvpr/A_gvc.pdf)

[![A · GVC (default): complete CVPR PDF pages 1–4, left to right](examples/readme/cvpr-pages-A_gvc.png)](examples/readme/cvpr-pages-A_gvc.png)

#### B · Navy and purple

Navy + purple + gray. [View PDF](examples/cvpr/B_navy_purple.pdf)

[![B · Navy and purple: complete CVPR PDF pages 1–4, left to right](examples/readme/cvpr-pages-B_navy_purple.png)](examples/readme/cvpr-pages-B_navy_purple.png)

#### C · Teal and orange

Teal + orange + gray. [View PDF](examples/cvpr/C_teal_orange.pdf)

[![C · Teal and orange: complete CVPR PDF pages 1–4, left to right](examples/readme/cvpr-pages-C_teal_orange.png)](examples/readme/cvpr-pages-C_teal_orange.png)

#### D · Violet and cyan

Violet + cyan + gray. [View PDF](examples/cvpr/D_violet_cyan.pdf)

[![D · Violet and cyan: complete CVPR PDF pages 1–4, left to right](examples/readme/cvpr-pages-D_violet_cyan.png)](examples/readme/cvpr-pages-D_violet_cyan.png)

### Nine chart types

These examples use the default GVC style. Labels inside orange horizontal bars are white, and missing observations remain gaps. Click an image to view it at full resolution.

| Line: numeric parameter sweeps | Vertical bars: discrete ablations | Horizontal bars: labels inside bars |
| --- | --- | --- |
| ![Line chart](examples/readme/line.png) | ![Vertical bar chart](examples/readme/bar.png) | ![Horizontal bar chart](examples/readme/barh.png) |

| Grouped bars: comparisons across datasets | Dots: discrete method comparisons | Scatter: quality–cost trade-offs |
| --- | --- | --- |
| ![Grouped bar chart](examples/readme/grouped.png) | ![Dot plot](examples/readme/dot.png) | ![Pareto scatter plot](examples/readme/scatter.png) |

| Heatmap: two-parameter ablations | Box plot: raw sample distributions | Error bars: supplied uncertainty |
| --- | --- | --- |
| ![Square heatmap](examples/readme/heatmap.png) | ![Box plot](examples/readme/box.png) | ![Error bar chart](examples/readme/errorbar.png) |

### Two plots within one column

The combined width is `\linewidth = 3.28125 in`, with 8 pt main text. Panel letters and subtitles are centered below each plot; labels inside the bars are white.

<img src="examples/cvpr/figures/A_gvc/column_two_1.png" alt="Two plots within one column: quality and throughput" width="48%">

### Three plots across two columns

The combined width is `\textwidth = 6.875 in`, with 9 pt main text. Panels are wider and shorter, with equal gaps between their actual content bounds. This preview and the one above are displayed at approximately the same physical scale; their on-screen size depends on the GitHub viewport.

<img src="examples/cvpr/figures/A_gvc/fullwidth_three_1.png" alt="Three plots across two columns: quality, throughput, and ablation" width="100%">

Heatmap cells retain equal aspect ratios inside a three-panel layout:

![Three plots across two columns: square heatmap, raw-sample box plot, and error bars](examples/cvpr/figures/A_gvc/fullwidth_three_3.png)

### An actual page from the CVPR template

This is a rendering of page 2 of the bundled PDF. It shows both three plots across two columns and two plots within one column. The manuscript body is explicitly marked as fictional layout text.

![Actual page in the official CVPR template, showing both layouts](examples/readme/cvpr-page.png)

To reproduce the four-page previews, run `python scripts/render_cvpr_pages.py`. Source PDF hashes, page order, and rendering dimensions are recorded in the [page-preview provenance file](examples/readme/cvpr-pages.json). Individual chart examples come from the gallery command below (`A_gvc/`), and the two paper layouts come from `paper_layouts.py`. The header illustration was generated with imagegen to show the input–output relationship; the data plots were drawn with Matplotlib scripts.

## Features

- Read pasted tables, CSV/TSV, LaTeX tables, and screenshots. Excel/PDF input uses the corresponding tools available in the agent's environment.
- Support nine chart types: lines, vertical bars, horizontal bars, grouped bars, dots, quality–cost scatter plots, heatmaps, box plots, and error bars.
- Generate A/B/C/D variants by default, keeping data, order, axis ranges, geometry, and annotations identical while changing colors. An explicit request for a single palette takes precedence.
- Deliver PNG previews, PDF/SVG vector plots, runnable source code, cleaned data, and notes on sources and validation.
- Draw at the final physical size, matching `\linewidth` or `\textwidth` after tight-bbox export while preserving font and stroke sizes in points.
- Preserve missing values without inventing data, error bars, significance, or unmeasured trends.

## Install in Codex

Requires Git and Python 3.10+. A virtual environment is recommended.

```bash
git clone https://github.com/GVCLab/research-plot-skill.git
cd research-plot-skill
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Install the repository in Codex's skills directory. The symlink below reuses the same source tree. If the destination already exists, inspect it first, then update it in place or back it up before replacing it; preserve any unsaved changes.

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
ln -s "$PWD" "${CODEX_HOME:-$HOME/.codex}/skills/research-plot-skill"
```

After Codex rediscovers the skills, invoke it in a chat:

```text
Use $research-plot-skill to turn the ablation table below into paper figures.
Use the default GVC style and provide all four palettes, PDF/SVG/PNG files,
source code, and data. Place two plots side by side within one column
of a two-column paper.
[Paste the table]
```

The skill supports both automatic selection for relevant tasks and explicit invocation. Running the scripts below does not require Codex.

Skill instructions: [English](SKILL.md) · [简体中文](SKILL.zh-CN.md). `SKILL.md` is the English entry point loaded by agents; the Chinese translation is kept separately.

## Quick start

Run these commands from the repository root. They write to `generated/`, which Git ignores. The scripts use built-in synthetic example data.

### Nine chart types and four palettes

```bash
python scripts/render_gallery.py --output-dir generated/gallery
```

Each palette directory contains PNG/PDF/SVG files for nine individual charts and a gallery. A copy of the input is saved as `data.json`. To request only the GVC chart set:

```bash
python scripts/render_gallery.py --output-dir generated/gallery-gvc --palette A_gvc
```

### Two plots within one column, three across two columns

```bash
python scripts/paper_layouts.py \
  --output-dir generated/paper \
  --column-width 3.28125 \
  --text-width 6.875
python scripts/build_paper_proof.py --input-dir generated/paper
```

Widths are in inches. These values were measured from the bundled CVPR template; measure again when using a different template. Each palette produces five two-panel single-column figures and three three-panel full-width figures, covering all nine chart types. `build_paper_proof.py` creates full-page proofs at physical size; **actual template validation uses the LaTeX example below**.

### Scaling curve example

```bash
python references/example_scaling.py --output-dir generated/scaling
```

This example retains a missing observation and demonstrates four curve palettes and data export.

## Use your own tables

Provide the agent with your table, metric units, ↑/↓ directions, sources, experiment conditions, and target layout. Screenshots are transcribed and checked first; unclear key values remain unresolved rather than being guessed.

```text
Turn this window-size ablation table into two side-by-side plots:
quality and speed. Use the true numeric spacing of window sizes,
and do not connect across missing values.
The figures go within one column of a two-column paper;
linewidth is 3.28125 in. Use English labels and all four palettes,
with GVC shown by default.
```

The Python scripts draw explicitly supplied data; they are **not a general-purpose CSV/OCR command-line converter**. Modify a copy of `references/chart-fixtures.json` or write a script using `scripts/figure_charts.py`. Replace synthetic data with verified measurements for real experiments.

Minimal runnable example, executed from the repository root:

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

Include complete data sources, units, and transformation records with your own plots. This snippet only demonstrates the plotting interface.

## Default style and layout rules

### Four palettes

| Key | Main method | Primary comparator | Reference baseline |
| --- | --- | --- | --- |
| `A_gvc` (default) | `#FE4A04` | `#0D00B2` | `#5C5A5A` |
| `B_navy_purple` | `#244F87` | `#8462AE` | `#888888` |
| `C_teal_orange` | `#007F78` | `#D77727` | `#888888` |
| `D_violet_cyan` | `#7045A0` | `#239CAF` | `#888888` |

The background is white; GVC text and axes use `#2F2F41`. Labels inside GVC orange horizontal bars are white. Heatmap values and in-bar labels in other palettes automatically choose black or white based on the background. Keep each method's color, marker, and line-style meaning consistent across plots. Light and dark orange heatmap stops are derived colors. See the [GVC style notes](references/gvc-style.md) for color sources and scope.

### Dimensions, font sizes, and spacing

| Use | Default size / font | Rule |
| --- | --- | --- |
| Standalone single-column plot | Without a template: 3.35 × 3.35 in, approximately 11 pt main text | Square outer frame including labels and subtitles |
| Two plots within one column | Target column width, 8 pt main text | Each panel starts with a square outer frame |
| Three plots across two columns | Target full text width, 9 pt main text | Wider, shorter panels |
| Heatmap | 7/8 pt cell values in compact layouts | Equal-aspect cells; square plotting area for square matrices |

- Place `(a)/(b)/(c)` and subtitles below the x-axis labels, centered on their respective plotting areas.
- Center the overall paper caption. Measure gaps between actual content bounds, including ticks, axis labels, and subtitles; the default is approximately 3 mm, compact but clearly separated.
- Use tight-bbox export and match the cropped width to the target insertion width. Equal-aspect heatmaps can have a natural height to avoid stretching cells.
- Prefer in-bar labels for long names in horizontal bar charts, and measure their bounds. If they do not fit, revise the presentation rather than silently clipping text.
- Prefer Arial, with DejaVu Sans as a fallback when unavailable. Render and check again after changing fonts, content, or templates.

See [paper layouts](references/paper-layouts.md) for parameters and [chart decisions](references/chart-decisions.md) for chart selection. The current task and target template take precedence over defaults.

## Official CVPR template validation

The repository includes a [compilable example](examples/cvpr/latex/A_gvc.tex), four PDFs, input figures, and compilation logs. The template comes from [cvpr-org/author-kit](https://github.com/cvpr-org/author-kit/tree/7f4a6a18cf2f4b283560fb92aced3137af65bc9f), pinned to commit `7f4a6a18cf2f4b283560fb92aced3137af65bc9f`; the example uses CVPR 2027 review mode. The source and original style SHA-256 are recorded in [template-source.json](examples/cvpr/template-source.json). `cvpr.sty` is unchanged.

The measured column width is 3.28125 in and the full text width is 6.875 in. The example preamble explicitly sets positive float spacing and centered captions; these are example settings, not changes to the official style file. The English manuscript is fictional text for checking page layout.

You need TeX Live/MacTeX with the required LaTeX packages and `pdflatex`. Regenerate all input figures and compile all four documents:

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

This updates the four individual PDFs and logs. The combined PDF is a publication snapshot and must be merged separately to update it. Re-measure and recompile after changing template versions, column widths, or fonts; previous validation does not automatically carry over. A generic full-page proof is not official-template validation and does not establish submission compliance.

## Tests

```bash
# Basic tests; the 7 CVPR checks are explicitly skipped without fixture artifacts
python -m unittest discover -s tests -v

# Complete checks, including the bundled compiled template artifacts
RESEARCH_CVPR_FIXTURE="$PWD/examples/cvpr" python -m unittest discover -s tests -v
```

Tests cover value–label correspondence, missing and zero values, zero baselines, all four Pareto direction combinations, supplied uncertainty definitions, square heatmaps, white in-bar labels, palette consistency, actual content spacing, PNG/PDF/SVG decoding, and physical widths. CVPR checks inspect actual PDF font sizes, figure widths, caption positions, and compilation logs, and render every page.

Integration tests inspect the supplied compiled artifacts; they do not launch LaTeX. When validating changes to plotting logic, regenerate and recompile first. Passing automated tests still requires visual review and does not prove OCR accuracy, fair experiments, valid statistical assumptions, or aesthetic quality. See [testing notes](references/testing.md) for the full scope.

Release validation on 2026-12-09: all 110 tests passed with no skips, including the 7 CVPR artifact checks. The README's Python example was run, and its PDF was checked for white in-bar labels. This result applies to that validated version and its bundled artifacts; later changes require appropriate revalidation.

## Repository structure

```text
SKILL.md                       English agent workflow entry point
SKILL.zh-CN.md                 Chinese translation of the workflow
agents/openai.yaml             Codex display metadata and default invocation
scripts/
  paper_style.py               GVC/four palettes, dimensions, tight export
  figure_charts.py             Nine chart types and annotation bounds
  render_gallery.py            Chart galleries
  render_cvpr_pages.py         Four-page horizontal PDF previews
  paper_layouts.py             Two plots in one column, three across two columns
  build_paper_proof.py         Full-page proofs at physical size
references/
  chart-fixtures.json          Explicitly synthetic example data
  example_scaling.py           Runnable curve example
  *.md                        Chart, reference, style, layout, and testing notes
examples/cvpr/
  figures/                    Four palettes × eight figure compositions
  latex/                      Official style and example manuscript source
  *.pdf / *.log               Compiled documents and validation evidence
tests/                         unittest behavior and artifact checks
requirements.txt               Minimum Python dependency versions
```

## FAQ

**Why not always use bar charts?** Numeric parameters suit lines; discrete methods suit dots or bars; quality–cost trade-offs suit scatter plots; two parameters suit heatmaps. Different units usually belong in aligned small multiples.

**Why leave gaps at missing observations?** An unreported or unreadable value is not zero and does not imply a smooth trend. Preserve the gap.

**Why can long in-bar labels raise an error?** Bounds checks require the whole label to fit inside its bar. Very short or zero-width bars and long names may require abbreviations, wrapping, or a dot plot. Clipping would hide the problem.

**What if new data makes the figure crowded?** Reduce ticks, use traceable short names, split panels, or use the full two-column width, then render again. Avoid shrinking the entire figure to force it to fit.

**Can I generate just one palette?** Yes. The current request takes precedence. The gallery command supports `--palette A_gvc`, and custom scripts can use `palette_context`. The paper-layout example script generates all four by default.

**What about dependencies and licensing?** Python dependencies are listed in `requirements.txt`; minimum versions do not imply that all future releases have been validated. The official CVPR style retains its original notices; see [third-party notices](THIRD_PARTY_NOTICES.md). No separate open-source license has yet been specified for this repository's original content.
