"""Embed layout test PDFs at 1:1 physical size on a two-column proof page.
Run after paper_layouts.py: python scripts/build_paper_proof.py --input-dir <output>
This is a measured layout proof, not a publication template.
"""
import argparse
from pathlib import Path
import fitz
from paper_style import PALETTES


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir',type=Path,required=True)
    args=parser.parse_args();out=fitz.open()
    for name,metadata in PALETTES.items():
        page=out.new_page(width=612,height=792)
        title=metadata['title'].replace('·','-')
        page.insert_text((54,42),'Two-column paper layout test',fontsize=15,fontname='hebo')
        page.insert_text((54,59),title+' | synthetic data | actual-size vector figures',fontsize=10)
        page.insert_text((54,100),'1. Two panels within ONE column',fontsize=11,fontname='hebo')
        for stem,x,y in [('column_two_1',54,118),('fullwidth_three_1',54,398)]:
            with fitz.open(args.input_dir/name/(stem+'.pdf')) as source:
                width=source[0].rect.width;height=source[0].rect.height
                target=fitz.Rect(x,y,x+width,y+height)
                page.show_pdf_page(target,source,0)
                page.draw_rect(target,color=(.72,.77,.82),width=.45)
                assert abs(target.width/width-1)<1e-6
        page.insert_textbox(fitz.Rect(54,247,295.2,314),
            'Figure 1. A 3.35-inch column holds two square panels. Each panel shell is 1.615 inches wide, including title, axes and labels. Body text is 8 pt at final insertion size.',fontsize=9,lineheight=1.25)
        page.insert_textbox(fitz.Rect(316.8,119,558,295),
            'Proof settings\n\nPage: 8.5 x 11 inches.\nText width: 7.0 inches.\nColumns: 3.35 inches each.\nColumn gap: 0.30 inches.\n\nFigures are placed at their exported physical size. No further shrinking is applied.\n\nBase / Local / Temporal / Full are compact names for the original configurations.',fontsize=10,lineheight=1.3)
        page.insert_text((54,376),'2. Three panels spanning BOTH columns',fontsize=11,fontname='hebo')
        page.insert_textbox(fitz.Rect(54,574,558,651),
            'Figure 2. A 7.0-inch full-width figure holds three wide panels. Each panel shell is approximately 2.267 inches wide. Body text is 9 pt at final insertion size. The panel gap is 0.10 inches. The vertical bars start at zero. Loc/Tmp denote local/temporal attention. All values are synthetic.',fontsize=9,lineheight=1.25)
        page.insert_textbox(fitz.Rect(54,683,558,740),
            'All nine chart types are also supplied as separate final-size compositions in both arrangements. Heatmaps label raw values directly; main/secondary colors identify Main/Reference in grouped bars; stars identify Pareto points; error bars show the supplied SD (n = 5). Replace widths with the target paper template before submission.',fontsize=9,lineheight=1.25)
    out.save(args.input_dir/'paper-proof-four-palettes.pdf')
    out[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(args.input_dir/'paper-proof-preview.png')
    print('Saved four-page proof with 1:1 vector placements')


if __name__=='__main__':main()
