---
name: research-plot-skill
description: Convert experiment tables, LaTeX tables, CSV files, or screenshots into reproducible paper plots. Use for ablations, scaling studies, window parameters, method comparisons, quality–speed trade-offs, compact paper layouts, palette changes, or edits to existing plots.
---

# GVC Research Plot Skill

**English** | [简体中文](SKILL.zh-CN.md)

Turn the comparisons in a table into paper figures that readers can understand at a glance. Use the GVC style by default for ML/CV research: identify observations supported by the data, choose a visual encoding, and preserve numerical evidence and reproducibility materials. Do not mechanically turn every table into a bar chart.

## Default GVC style (explicit user preference)

Use GVC brand orange `#FE4A04` for the main method, deep blue `#0D00B2` for the primary comparator, and dark gray `#5C5A5A` for reference baselines. Use a white background and dark `#2F2F41` for main text and axes. These colors were taken from the local GVC website configuration; see [references/gvc-style.md](references/gvc-style.md) for their source and scope.

`A_gvc` is the default palette and appears first. Without an explicit palette, `apply_style`, `series_style`, and `heatmap` all use GVC defaults. Still provide four palettes per generation, with GVC first and three alternatives for comparison. Preserve the established font sizes, square heatmaps, panel captions below plots, centered overall captions, equal visible gaps, and tight-bbox export.

## User preferences and default deliverables

These defaults reflect the original user's preferences. Current instructions and the paper template take precedence:

- Communicate in the current user's preferred language; the original personal default was Chinese. Use English axis labels, legends, and captions in paper figures by default, preserving method names as supplied.
- Use a square outer frame for standalone single-column plots, counting titles, axis labels, legends, and annotations as part of the canvas. Use readable text and a compact layout that fills the target column without distortion. Split the figure or use two columns if it cannot fit.
- Use sans-serif fonts. At final insertion size, aim for text the same size as the paper body or one size smaller; do not solve crowding by shrinking the entire figure.
- Default to a white background, restrained colors, and light grids. Keep each method's color and marker consistent across figures. Emphasize Ours when appropriate without changing comparison scales.
- Deliver PNG previews, PDF/SVG vector plots, runnable Python source, cleaned data, and brief notes unless the user requests otherwise.
- For changes such as “make it flatter,” “change the palette,” or “rename Layer to Block,” change only the requested attribute. For Before/After tasks, preserve the supplied Before and generate After separately.

### Square single-column plots and in-bar labels (explicit preference)

- Default standalone single-column plots to `3.35 × 3.35 in`, approximately 11 pt main text and 10–11 pt legends and annotations. Evaluate size at the final column width; do not shrink text to force a fit. Specific template or user requirements take precedence.
- For horizontal bars with long names, prefer labels inside the bars. Use white labels inside GVC orange bars; choose white or dark text by background for other palettes. Avoid reserving an entire extra column of long labels on the left. Try complete single-line labels first, then wrap at whole-word boundaries if needed; do not stack individual letters vertically.
- Measure actual text bounds: in-bar labels must fit completely inside their bars, and all content must fit within the square outer frame. Call `fit_inside_labels(fig)` after plotting. If it fails, explicitly adjust the layout, abbreviate, or switch to a dot plot rather than silently clipping or shrinking text. Zero-width or very short bars need a different presentation.
- Other long category labels may use traceable short names, with full names retained in notes or data. Avoid unnecessary isolated letters, orphaned symbols, and content outside the frame.

### Heatmap and panel-letter exceptions (latest preference)

- Square-matrix heatmaps must have square plotting areas and square cells. Use equal aspect ratios, not `aspect='auto'` that stretches cells into rectangles. Preserve the heatmap's aspect ratio even when neighboring panels are wide and short. Non-square matrices retain equal-aspect cells and form rectangles according to their row and column counts.
- Place every `(a)/(b)/(c)` panel letter and subtitle below its plot, after the x-axis label, within that panel's bounds. Apply this to three-panel layouts, two plots within one column, and galleries; do not repeat panel letters above.
- Check heatmap aspect ratios in both the original plotting area and the exported PDF. Verify that panel captions sit below x-axis labels without overlap.

### Center captions and keep gaps equal and visibly distinct (latest preference)

Arrange adjacent plots by tight bounds of their actual content, including axis labels, ticks, and bottom panel captions. Default to equal `.12 in` gaps (about 3 mm) between adjacent content bounds, keeping the layout compact while clearly separating plots. Different chart types may occupy different content widths; gaps between equal-width empty canvases are not a substitute for visible content gaps. Preserve square heatmaps and wide layouts for other charts.

Measure and pack first, then export with a tight bbox. Reflow while fitting the internal canvas so size normalization does not enlarge the actual gaps. Center each panel caption on its own plotting area. Center the overall LaTeX figure caption too, for example with the caption package options `justification=centering` and `singlelinecheck=false`. Use identical layouts across four palettes and check gaps, caption positions, fonts, and final widths before and after export.

### Side-by-side paper layouts (explicit preference)

In addition to standalone square single-column plots, support and test two plots within one column and three plots across two columns. Redraw at the final combined width rather than shrinking and assembling 3.35 in standalone plots, which would also shrink their 11 pt text.

The default layout tests use 3.35 in column width and 7.0 in full text width. These are replaceable layout parameters, not conference requirements. For two plots in one column, each initial square outer frame is approximately 1.615 in with a .12 in gap and 8 pt main text. For three plots across two columns, use wide rectangular panels approximately `2.267 × 1.677 in` with a .10 in initial gap and 9 pt main text. Each frame includes titles, ticks, and axis labels; content must not enter neighboring frames. Following the latest preference, three-panel layouts are wider and shorter with reduced horizontal whitespace; do not retain a square constraint or simulate width by shrinking text.

Reduce ticks in small panels, use traceable short names, and put complete conditions and legend meanings in captions. Show raw values inside heatmap cells and state units/color scales without squeezing in a side colorbar. Cell values may be one font size smaller than main text. Retain four palettes and check in-bar labels, overlapping ticks on the same axis, panel boundaries, and final PDF font sizes and dimensions.

Run `python scripts/paper_layouts.py --output-dir <paper-output>` to cover all nine chart types in both layouts. Then run `python scripts/build_paper_proof.py --input-dir <paper-output>` for a full-page PDF with figures embedded at 1:1 physical size. See [references/paper-layouts.md](references/paper-layouts.md) for parameters and caption requirements.

When CVPR or another paper-template validation is requested, actually compile the specified or official LaTeX template. Read the template's `columnwidth/textwidth`, regenerate the plots, and insert them with `figure`/`figure*` at the corresponding widths. A manually assembled full-page proof does not establish template validation. Preserve the template source version, source files, and logs. Check final PDF figure widths, font sizes in points, overflow warnings, and actual rendered pages. See [references/cvpr-validation.md](references/cvpr-validation.md).

### Use tight bboxes for all plots (latest preference)

Crop outer whitespace on export. Match the width to the actual insertion location's `\linewidth` or `\textwidth`. Verify the cropped PDF/SVG width, not just the pre-crop figsize. A two-panel single-column composition matches that location's linewidth; a three-panel full-width composition matches textwidth.

Use `paper_style.export`. It treats figsize as the target final outer frame, fits the internal canvas until the measured tight bbox plus small padding reaches the target physical dimensions, then crops to that bbox on export. Font and stroke sizes remain in their original points rather than scaling PDF elements to fill the width. Verify this in LaTeX too. Default padding is `.035 in`. Ordinary compositions retain their target outer dimensions. For figures consisting only of equal-aspect heatmaps, width still matches the target exactly, while cropped height follows naturally from the equal-aspect plotting areas and labels; never stretch cells to force a particular outer height.

### Provide four palettes by default (explicit preference)

For every generation or redraw, directly provide A/B/C/D without asking which palette to produce first. Keep the data, chart types, dimensions, axis ranges, order, groups, markers/line styles, and annotations identical; change only colors and the corresponding continuous colormaps. An explicit request for a single palette or specified colors takes precedence.

| Palette | Main method | Comparator | Reference baseline |
| --- | --- | --- | --- |
| A GVC (default) | `#FE4A04` | `#0D00B2` | `#5C5A5A` |
| B Navy + purple | `#244F87` | `#8462AE` | `#888888` |
| C Teal + orange | `#007F78` | `#D77727` | `#888888` |
| D Violet + cyan | `#7045A0` | `#239CAF` | `#888888` |

For a single series, use only the palette's main color; do not invent comparator data to fill out the palette. Heatmaps use gvc_orange/Blues/viridis/PuBuGn respectively, preserving the value range, direction, missing mask, and colorbar ticks. Choose black or white heatmap values using linear-light contrast. Per the explicit preference, labels inside GVC brand-orange horizontal bars are white. Show a four-palette preview and provide PNG/PDF/SVG exports for each palette, with data and source code.

Select palettes with `with palette_context(name):` and draw with `series_style(...)` and `figure_charts` inside that scope. State restores on exit so a palette choice cannot affect later output. Provide actual per-palette chart exports, not just an overview image.

## Visual rules derived from collected examples

Three original images from the original user's “Shitu” collection were inspected. The suggestions below were inferred from those examples; they are not individually confirmed permanent preferences. See [references/collected-examples.md](references/collected-examples.md) for evidence and limits. Read that file when matching the collection's style or preparing method-comparison plots.

- **Organize the argument before the metrics.** Prefer panel titles that state comparison conditions, such as `Same compute, fewer parameters` or `Fixed parameters, more passes`. Use dataset names for cross-dataset panels. Avoid mechanically making one subplot per table column.
- **One main series and two levels of context.** The collected examples emphasize the main method with navy/burgundy, another comparator color, and gray references. The current default maps this hierarchy to GVC orange/deep blue/dark gray. Keep colors and markers consistent across panels; do not give each point or bar an arbitrary color.
- **Give line and marker styles explicit meanings.** Solid/dashed/dotted lines, circles/squares/triangles, and filled/hollow markers may distinguish methods or compute strategies. Define the mapping and provide a legend; hollow does not inherently mean worse.
- **Use a few precise annotations.** Label endpoints, important configurations, or bar ends with matching-color values rather than annotating every point. Stars identify measured best points when useful; they must not imply statistical significance. Do not arbitrarily choose a unique best point when several tie.
- **Share legends and keep decoration light.** Prefer shared legends above adjacent panels and light grids along the metric direction. Avoid large background blocks, cards, shadows, and decorative overall titles. Put the complete paper caption in the manuscript and retain synthetic-data notices in standalone previews.
- **Keep conditions and sources nearby.** State fixed parameter counts, compute, and training steps in titles or labels. Give external reported values separate symbols and a `reported` note rather than mixing them into the same experimental curve. Label out-of-range references `off scale` or use a separate plot.
- **Borrow presentation, not axis choices blindly.** Use log scales, broken axes, restricted y-ranges, or evenly spaced categorical axes only when appropriate and explained. Do not place unequally spaced numeric windows at equal intervals and interpret slopes without disclosure. Do not hide performance regressions.

## Workflow

### 1. Read and verify the data

Accept pasted tables, CSV/TSV, Excel, LaTeX tables, screenshots, or tables in papers. Prefer structured source text. Transcribe screenshots item by item, checking decimal points, minus signs, scientific notation, units, merged headers, and footnotes. Reuse appropriate existing tools or skills for Excel/PDF input.

First create a reviewable data file. Suggested long-format fields:

`experiment, dataset, setting, method, x, metric, value, unit, direction, n, uncertainty_type, uncertainty_value, source`

Keep only applicable fields. Use `higher/lower/unknown` for `direction`; leave missing values empty. Preserve input precision and avoid premature rounding before calculations. Record table numbers, screenshot row/column positions, source file locations, and unit conversions.

- Distinguish missing, unreported, unreadable, and not-applicable entries from true zero. Do not impute numbers, guess labels, or connect across missing observations as if they were a continuous trend.
- Separate datasets, resolutions, hardware, batch sizes, training budgets, and full-method versus ablation comparisons. Mark unspecified conditions as unresolved rather than assuming comparability.
- Ask only about ambiguities that could change the conclusion; continue with unaffected data. Leave noncritical missing details blank and document them.
- Define aggregation scope and weights. Without repeated trials or reported uncertainty, do not invent error bars, significance, or confidence intervals. Prevent plotting libraries from automatically aggregating duplicate rows or estimating CIs by default.

### 2. Define the question the plot answers

State the supported comparison in one sentence, for example, “How do quality gains and latency costs change with a larger temporal window?” Use it to choose the chart, not as a conclusion that must be proved. Honor a requested chart type; explain and offer an alternative if it would mislead.

| Table relationship | Preferred chart | Key constraint |
| --- | --- | --- |
| Numeric parameters: windows, steps, parameter counts | Line with markers | True numeric spacing; no smoothing into unmeasured points |
| Unordered methods or discrete ablations | Dots, horizontal bars, or grouped bars | No lines implying continuity; preserve meaningful configuration order |
| Multiple metrics: PSNR, SSIM, LPIPS, time | Aligned small multiples | Separate units and y-axes; share scales for the same metric across groups when practical |
| Latency/compute/parameter count versus quality | Scatter, optionally with a Pareto frontier | State axis directions and comparability; a single-metric optimum is not necessarily Pareto-optimal |
| Two hyperparameters, or methods × datasets | Heatmap | Raw values or explicitly stated normalization; different units cannot share one raw-value color scale |
| Repeated trials or sample distributions | Raw points, box plots, or justified error bars | State n and SD/SEM/CI; summary means cannot reconstruct a distribution |

Do not default to radar charts, 3D bars, dual y-axes, or different units on the same axis. Use stacking and proportions only for composition relationships. Preserve necessary exact values, retaining a supplementary table when needed.

For multiple metrics, non-continuous configurations, quality–speed trade-offs, or statistical summaries, consult [references/chart-decisions.md](references/chart-decisions.md) as needed.

### 3. Implement a compact paper figure

Default to Matplotlib's object-oriented interface with the `Agg` backend, explicitly setting data, color mappings, and layout. Reuse style, dimensions, and export helpers in [scripts/paper_style.py](scripts/paper_style.py); they do not replace chart selection or data checks. Require Python 3 and Matplotlib; examples also need NumPy. Install dependencies in the project environment as needed.

For collected-example styles, use `series_style(profile, role)` to select markers and lines: `training` (filled main markers/hollow reference markers), `comparison` (circles/squares/triangles), or `context` (hollow circles/squares/triangles). Roles are `main/secondary/reference`. Colors follow the selected palette, defaulting to GVC. Symbols do not inherently imply statistical or experimental identity.

- With a template, use its actual `columnwidth/textwidth`. Otherwise start with a 3.35 in square single-column canvas and 11 pt main text, explicitly labeling these as layout assumptions rather than conference compliance.
- Fix the square outer frame before adjusting margins, legends, and labels for standalone single-column plots. Split multiple metrics or use two columns when necessary instead of shrinking fonts to solve crowding.
- Include units and ↑/↓ in axis labels, or state direction in the caption. Check metric definitions when direction is unknown. Prefer horizontal dots, direct labels, or wrapping for long method names.
- Start bars at zero. Lines/scatter may use restricted y-ranges to reveal small changes, but show true ticks. Use log scales only where valid and meaningful, and label them explicitly.
- Combine color with markers/line styles; avoid relying only on red–green distinctions. Prefer perceptually continuous heatmap colormaps and preserve semantics when sharing scales across panels.
- Annotate only necessary values and keep legends clear of data. Do not connect unordered methods or interpolate missing observations.
- Do not use image-generation models to draw numeric axes, curves, data labels, or table values.

### 4. Export and inspect the actual results

Open the final PNG after running the source. Regenerate and inspect after changes to text or layout. Check at the intended paper display width, not only in enlarged previews.

- Compare all plotted values, series counts, groups, metric directions, units, ordering, and missing entries against the source. Automate checkable comparisons and manually review screenshot transcriptions.
- Inspect overlaps, clipping, font substitution/missing glyphs, legends covering data, distinguishability of lines and markers, and excess whitespace. Check grayscale legibility too.
- Re-render at least one vector version and inspect text, strokes, and bounds. If rendering is unavailable, state that it was not checked rather than claiming everything passed.
- Use tight-bbox cropping and verify that cropped dimensions match target linewidth/textwidth. Do not insert an unnormalized tight export by scaling it and then claim the font sizes stayed unchanged.
- State comparison scope, required settings, samples, and error definitions in captions. Describe observed changes without inferring causality from correlated curves.

## Delivery

Save in the output directory authorized for the task:

```text
figure.png / figure.pdf / figure.svg
plot_figure.py
data.csv
figure_notes.md
```

Resolve data paths relative to the script, not the author's absolute machine paths. Document rerun commands and dependencies. If using this skill's style module, include it with the deliverables or inline the necessary style so results remain independently reproducible.

Keep notes concise: sources and ambiguities, chart choice, grouping/transformation/exclusion decisions, layout assumptions, English captions, execution commands, and completed/uncompleted checks. Show the final preview in chat and link the plots, source, and data.

## Typical requests

- “Turn this ablation table into a paper figure showing how window size affects quality and speed.”
- “Make a compact single-column figure from PSNR, SSIM, LPIPS, and runtime.”
- “Plot a scaling curve by parameter count and leave missing observations blank.”
- “Change the palette of this existing figure and preserve everything else.”

See [references/example_scaling.py](references/example_scaling.py) for a synthetic example that checks layout and export, not experimental findings: `python references/example_scaling.py --output-dir <demo-output>`.

## Chart helpers and regression checks

[scripts/figure_charts.py](scripts/figure_charts.py) supplies explicit-data lines, vertical/horizontal bars, grouped bars, dots, Pareto scatter, heatmaps, raw-sample box plots, and error bars using supplied uncertainty. It does not automatically clean experiment conditions, aggregate values, or estimate uncertainty; verify statistical meaning separately. The error-bar interface currently supports symmetric SD/SEM/95% CI half-widths only; explicitly implement other interval types when needed.

Nine chart types × four palettes: `python scripts/render_gallery.py --output-dir <gallery-output>`. Use `--palette <name>` only when a single set is explicitly requested. All examples come from [references/chart-fixtures.json](references/chart-fixtures.json) and are synthetic.

Run `python -m unittest discover -s tests -v`. Dependencies are listed in `requirements.txt`. Tests cover numeric/missing-value mapping, zero baselines, four Pareto directions, uncertainty definitions, consistent geometry and labels across palettes, and PNG/PDF/SVG export and rendering. See [references/testing.md](references/testing.md) for scope and limits. Run appropriate checks after plotting-logic or style changes and inspect the final figures; automated success does not establish aesthetic quality or correct transcription of real data.
