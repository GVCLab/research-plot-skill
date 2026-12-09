"""Synthetic example, NOT measured results. Dependencies: matplotlib, numpy.

Run from skill root: python references/example_scaling.py --output-dir demo-output
"""
import argparse
import csv
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paper_style import apply_style, canvas, export, PALETTES, palette_context, series_style
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = [(2, 29.10, 28.80), (4, 29.45, 29.00),
            (8, None, 29.18), (16, 29.78, 29.25)]
    with (args.output_dir / "data.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["window_frames", "variant_a_psnr_db", "variant_b_psnr_db"])
        writer.writerows(rows)
    for palette in PALETTES:
        with palette_context(palette):
            apply_style()
            fig, ax = canvas()
            x = [row[0] for row in rows]
            for index, label in enumerate(("Variant A", "Variant B")):
                y = [np.nan if row[index + 1] is None else row[index + 1] for row in rows]
                ax.plot(x, y, **series_style('context', ('main','secondary')[index]), label=label)
            ax.set(xlabel="Temporal window (frames)", ylabel="PSNR (dB) ↑", xticks=x)
            ax.grid(axis="y")
            ax.legend(loc="lower right")
            ax.set_title("Synthetic example · not experimental results", fontsize=7)
            export(fig, args.output_dir / palette / "figure")
            plt.close(fig)
    (args.output_dir / "figure_notes.md").write_text(
        "# Synthetic example\n\n"
        "All values are invented solely to demonstrate layout and missing data. "
        "They are not research measurements.\n\n"
        "Caption: Synthetic PSNR values versus temporal window size. "
        "The missing Variant A value at eight frames is left unplotted; "
        "no line crosses the missing point.\n\n"
        "Canvas: 3.35 × 2.2 in; 9 pt labels. No assumed venue compliance. "
        "No error bars: no repeated trials supplied.\n\n"
        "Reproduce from skill root: python references/example_scaling.py "
        "--output-dir demo-output\n\n"
        "Rendering alone does not establish visual verification.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
