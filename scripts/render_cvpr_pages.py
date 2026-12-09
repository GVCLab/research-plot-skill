"""Render each compiled CVPR palette as one horizontal strip of four pages.
Run from repository root: python scripts/render_cvpr_pages.py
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
    records = {'description': 'Complete actual PDF pages, arranged left to right',
               'render_scale': 1.6, 'gap_pixels': 16, 'palettes': {}}
    for name in NAMES:
        source = args.input_dir / f'{name}.pdf'
        pages = []
        with fitz.open(source) as doc:
            if len(doc) != 4:
                raise ValueError(f'Expected four pages in bundled fixture: {name}')
            for page in doc:
                pix = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), alpha=False)
                pages.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
        if len({im.size for im in pages}) != 1:
            raise ValueError(f'Page dimensions differ: {name}')
        width, height = pages[0].size
        sheet = Image.new('RGB', (width * 4 + 16 * 3, height), '#eeeeee')
        for index, page in enumerate(pages):
            sheet.paste(page, (index * (width + 16), 0))
        output = args.output_dir / f'cvpr-pages-{name}.png'
        sheet.save(output)
        records['palettes'][name] = {
            'source': f'examples/cvpr/{name}.pdf',
            'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
            'page_order': [1, 2, 3, 4], 'output': output.name,
            'page_pixels': [width, height], 'output_pixels': list(sheet.size),
        }
    (args.output_dir / 'cvpr-pages.json').write_text(json.dumps(records, indent=2) + '\n')
    print('Rendered four palettes, each with four complete PDF pages from left to right.')


if __name__ == '__main__':
    main()
