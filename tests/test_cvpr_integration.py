"""Opt-in compiled official-template checks.
Set RESEARCH_CVPR_FIXTURE to the examples/cvpr artifact directory.
Without it the seven external-artifact tests are explicitly skipped.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import unittest
import fitz

FIXTURE=os.environ.get('RESEARCH_CVPR_FIXTURE')


@unittest.skipUnless(FIXTURE,'Set RESEARCH_CVPR_FIXTURE to compiled official CVPR artifacts')
class CVPRIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=Path(FIXTURE)
        cls.meta=json.loads((cls.root/'template-source.json').read_text())
        cls.names=['A_gvc','B_navy_purple','C_teal_orange','D_violet_cyan']
    def test_official_style_unchanged_and_geometry_measured(self):
        data=(self.root/'latex/cvpr.sty').read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(),self.meta['style_sha256'])
        dims=self.meta['dimensions_inches']
        self.assertAlmostEqual(dims['columnwidth'],3.28125,places=5)
        self.assertAlmostEqual(dims['textwidth'],6.875,places=5)
        self.assertEqual(len(self.meta['commit']),40)
    def test_all_32_inputs_match_real_template_widths(self):
        for name in self.names:
            files=list((self.root/'figures'/name).glob('*.pdf'));self.assertEqual(len(files),8)
            for p in files:
                expected=3.28125 if p.stem.startswith('column') else 6.875
                with self.subTest(palette=name,chart=p.stem),fitz.open(p) as d:
                    self.assertAlmostEqual(d[0].rect.width/72,expected,places=5)
    def test_latex_builds_have_no_overfull_underfull_or_unresolved_references(self):
        for name in self.names:
            log=(self.root/(name+'.log')).read_text()
            self.assertIn('Output written on',log)
            self.assertNotRegex(log,r'Overfull|Underfull|undefined references|Fatal error|^!',)
    def test_real_float_objects_have_expected_widths(self):
        for name in self.names:
            widths=[]
            with fitz.open(self.root/(name+'.pdf')) as d:
                for page in d:
                    self.assertAlmostEqual(page.rect.width,612,places=3)
                    self.assertAlmostEqual(page.rect.height,792,places=3)
                    widths += [round((o[3][2]-o[3][0])/72,5) for o in page.get_xobjects() if o[2]==0]
            self.assertEqual(sorted(widths),sorted([3.28125]*5+[6.875]*3))
    def test_compiled_chart_font_sizes_are_not_scaled_down(self):
        for name in self.names:
            sizes=set()
            with fitz.open(self.root/(name+'.pdf')) as d:
                for page in d:
                    for block in page.get_text('dict')['blocks']:
                        for line in block.get('lines',[]):
                            for span in line['spans']:
                                if 'Arial' in span['font'] or span['font']=='DejaVuSans':
                                    sizes.add(round(span['size'],2))
                                    self.assertGreaterEqual(span['bbox'][0],58.0)
                                    self.assertLessEqual(span['bbox'][2],554.0)
            self.assertEqual(sizes,{7.,8.,9.})
    def test_figure_captions_are_centered_in_their_column_or_fullwidth(self):
        centers=[176.625,435.375,306.]
        for name in self.names:
            found=0
            with fitz.open(self.root/(name+'.pdf')) as doc:
                for page in doc:
                    for block in page.get_text('dict')['blocks']:
                        lines=block.get('lines',[])
                        if not lines:continue
                        first=''.join(s['text'] for s in lines[0]['spans'])
                        if not re.match(r'^Figure \d+\.',first):continue
                        found+=1
                        for line in lines:
                            x0,_,x1,_=line['bbox']
                            self.assertLess(min(abs((x0+x1)/2-center) for center in centers),1.2)
            self.assertEqual(found,8)
    def test_all_four_documents_render_and_include_eight_figures(self):
        for name in self.names:
            with fitz.open(self.root/(name+'.pdf')) as d:
                text='\n'.join(page.get_text() for page in d)
                self.assertEqual(len(re.findall(r'Figure [1-8]\.',text)),8)
                for page in d:
                    pix=page.get_pixmap()
                    self.assertGreater(pix.width,0);self.assertGreater(pix.height,0)


if __name__=='__main__':unittest.main(verbosity=2)
