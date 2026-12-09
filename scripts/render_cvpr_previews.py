"""Crop actual compiled CVPR figures into four README overviews; no redrawing.
Run from repository root: python scripts/render_cvpr_previews.py
The fixed pages and crop geometry apply to the bundled four-page fixture only.
"""
import argparse
import hashlib
import json
from pathlib import Path
import fitz
from PIL import Image

NAMES = ('A_gvc', 'B_navy_purple', 'C_teal_orange', 'D_violet_cyan')


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir', type=Path, default=root / 'examples/cvpr')
    parser.add_argument('--output-dir', type=Path, default=root / 'examples/readme')
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    # Derive caption bottoms from the default fixture; reuse identical clips
    # for all palettes so the comparisons keep the same physical scale.
    regions = []
    with fitz.open(args.input_dir / 'A_gvc.pdf') as doc:
        for index, number in ((1, 1), (2, 3), (3, 6)):
            captions = [b for b in doc[index].get_text('blocks')
                        if b[4].startswith(f'Figure {number}. Synthetic data.')]
            if len(captions) != 1:
                raise ValueError('Expected bundled CVPR caption not found')
            regions.append((index, number, [55, 68, 557, captions[0][3] + 3]))
    metadata = {'description': 'Actual PDF crops stacked vertically; no plot redrawing',
                'render_scale': 2.5, 'row_gap_pixels': 20, 'palettes': {}}
    for name in NAMES:
        source = args.input_dir / f'{name}.pdf'
        crops = []
        with fitz.open(source) as doc:
            for index, number, rect in regions:
                if f'Figure {number}. Synthetic data.' not in doc[index].get_text():
                    raise ValueError(f'Unexpected fixture layout: {name}')
                pix = doc[index].get_pixmap(matrix=fitz.Matrix(2.5, 2.5),
                                           clip=fitz.Rect(rect), alpha=False)
                crops.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
        width = crops[0].width
        if any(im.width != width for im in crops):
            raise ValueError('Crop widths differ')
        sheet = Image.new('RGB', (width, sum(im.height for im in crops) + 40), 'white')
        y = 0
        for im in crops:
            sheet.paste(im, (0, y))
            y += im.height + 20
        output = args.output_dir / f'cvpr-overview-{name}.png'
        sheet.save(output)
        metadata['palettes'][name] = {
            'source': f'examples/cvpr/{name}.pdf',
            'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
            'output': output.name,
            'crops': [{'page': i+1, 'figure': n, 'rect_pdf_points': r} for i, n, r in regions],
        }
    (args.output_dir / 'cvpr-overviews.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print('Rendered four nine-chart overviews directly from compiled CVPR PDFs.')


if __name__ == '__main__':
    main()
