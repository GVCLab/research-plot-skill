"""Final-size paper composition tests: two panels/column, three/full width."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
import fitz
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from paper_style import PALETTES,export
from paper_layouts import GROUPS,LAYOUTS,make_layout,validate_layout
import matplotlib.pyplot as plt


class PaperLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/'references/chart-fixtures.json').read_text())
    def tearDown(self):plt.close('all')
    def test_both_layout_suites_cover_all_nine_types(self):
        expected={'line','bar','barh','grouped','dot','scatter','heatmap','box','errorbar'}
        for groups in GROUPS.values():self.assertEqual({k for group in groups for k in group},expected)
    def test_column_two_uses_real_column_width(self):
        fig,axes=make_layout(self.data,('line','barh'),'column_two','A_gvc')
        self.assertAlmostEqual(fig.get_figwidth(),3.35);self.assertEqual(len(axes),2)
        self.assertAlmostEqual(fig.get_figheight(),(3.35-.12)/2)
        self.assertTrue(all(ax.xaxis.label.get_fontsize()==8 for ax in axes))
    def test_fullwidth_three_uses_real_text_width(self):
        fig,axes=make_layout(self.data,('line','barh','bar'),'fullwidth_three','A_gvc')
        self.assertAlmostEqual(fig.get_figwidth(),7);self.assertEqual(len(axes),3)
        self.assertAlmostEqual(fig.get_figheight(),(7-.20)/3*.74)
        self.assertTrue(all(ax.xaxis.label.get_fontsize()==9 for ax in axes))
    def test_triple_plot_area_is_wider_without_changing_font(self):
        fig,axes=make_layout(self.data,('line','barh','bar'),'fullwidth_three','A_gvc',text_width=6.875)
        width=axes[0].get_position().width*fig.get_figwidth()
        previous=(6.875-.32)/3-.58-.15
        self.assertGreater(width,previous*1.12)
        self.assertEqual(axes[0].xaxis.label.get_fontsize(),9)
    def test_panel_content_spacing_is_equal_and_compact(self):
        from paper_layouts import panel_boxes,CONTENT_GAP_IN
        for layout,groups in GROUPS.items():
            for kinds in groups:
                fig,axes=make_layout(self.data,kinds,layout,'B_navy_purple')
                boxes=panel_boxes(fig,axes)
                for left,right in zip(boxes,boxes[1:]):
                    self.assertAlmostEqual((right.x0-left.x1)/fig.dpi,CONTENT_GAP_IN,places=4)
                self.assertGreaterEqual(CONTENT_GAP_IN,.10)
                self.assertLessEqual(CONTENT_GAP_IN,.14)
                plt.close(fig)
    def test_all_32_compositions_keep_text_inside_own_shell(self):
        for palette in PALETTES:
            for layout,groups in GROUPS.items():
                for kinds in groups:
                    with self.subTest(palette=palette,layout=layout,kinds=kinds):
                        fig,axes=make_layout(self.data,kinds,layout,palette)
                        validate_layout(fig,axes);plt.close(fig)
    def test_invalid_count_width_and_too_narrow_panels_rejected(self):
        cases=[('column_two',('line',),{}),('fullwidth_three',('line','barh','bar'),{'text_width':1}),
               ('column_two',('line','barh'),{'column_width':np.nan})]
        for layout,kinds,kw in cases:
            with self.subTest(layout=layout,kw=kw),self.assertRaises(ValueError):
                make_layout(self.data,kinds,layout,'A_gvc',**kw)
    def test_template_widths_are_configurable_without_raster_scaling(self):
        fig,axes=make_layout(self.data,('line','barh'),'column_two','A_gvc',column_width=3.5)
        self.assertAlmostEqual(fig.get_figwidth(),3.5);self.assertEqual(axes[0].xaxis.label.get_fontsize(),8)
    def test_resolved_fonts_do_not_change_after_style_context_exits(self):
        fig,axes=make_layout(self.data,('line','barh'),'column_two','A_gvc')
        label=axes[0].yaxis.label
        self.assertIsNotNone(label.get_fontproperties().get_file())
        fig.canvas.draw();before=label.get_window_extent(fig.canvas.get_renderer()).bounds
        with plt.rc_context({'font.sans-serif':['DejaVu Sans Mono']}):
            fig.canvas.draw();after=label.get_window_extent(fig.canvas.get_renderer()).bounds
        np.testing.assert_allclose(before,after,atol=.01)
    def test_bottom_captions_center_on_their_plot_areas(self):
        fig,axes=make_layout(self.data,('heatmap','box','errorbar'),'fullwidth_three','A_gvc')
        renderer=fig.canvas.get_renderer()
        for ax in axes:
            caption=ax._paper_caption.get_window_extent(renderer);plot=ax.get_window_extent(renderer)
            self.assertAlmostEqual((caption.x0+caption.x1)/2,(plot.x0+plot.x1)/2,places=3)
    def test_equal_gap_survives_tight_export_and_restore(self):
        from paper_layouts import panel_boxes,CONTENT_GAP_IN
        fig,axes=make_layout(self.data,('heatmap','box','errorbar'),'fullwidth_three','A_gvc')
        with tempfile.TemporaryDirectory() as temp:export(fig,Path(temp)/'packed')
        boxes=panel_boxes(fig,axes)
        for left,right in zip(boxes,boxes[1:]):
            self.assertAlmostEqual((right.x0-left.x1)/fig.dpi,CONTENT_GAP_IN,places=4)
    def test_pdf_final_size_and_font_points_survive_export(self):
        with tempfile.TemporaryDirectory() as temp:
            for layout,groups in GROUPS.items():
                fig,axes=make_layout(self.data,groups[0],layout,'C_teal_orange')
                validate_layout(fig,axes)
                paths=export(fig,Path(temp)/layout)
                with fitz.open(paths[1]) as pdf:
                    page=pdf[0];self.assertAlmostEqual(page.rect.width/72,LAYOUTS[layout]['width'],places=4)
                    spans=[s for b in page.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans']]
                    self.assertTrue(spans)
                    self.assertTrue(all(abs(s['size']-LAYOUTS[layout]['font'])<.02 for s in spans))
                plt.close(fig)




class SquareHeatmapAndCaptionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/'references/chart-fixtures.json').read_text())
    def tearDown(self):plt.close('all')
    def test_square_heatmap_preserved_in_both_layouts_and_all_palettes(self):
        for palette in PALETTES:
            for layout,kinds in [('column_two',('heatmap','box')),('fullwidth_three',('heatmap','box','errorbar'))]:
                with self.subTest(palette=palette,layout=layout):
                    fig,axes=make_layout(self.data,kinds,layout,palette)
                    b=axes[0].get_window_extent()
                    self.assertAlmostEqual(b.width,b.height,places=4)
    def test_heatmap_cells_stay_square_in_exported_pdf(self):
        with tempfile.TemporaryDirectory() as temp:
            fig,_=make_layout(self.data,('heatmap','box','errorbar'),'fullwidth_three','A_gvc')
            paths=export(fig,Path(temp)/'square')
            with fitz.open(paths[1]) as doc:
                images=doc[0].get_images();self.assertTrue(images)
                rects=doc[0].get_image_rects(images[0][0]);self.assertTrue(rects)
                for b in rects:self.assertLess(abs(b.width-b.height),.8)
    def test_all_panel_captions_below_axes_and_xlabels(self):
        for palette in PALETTES:
            for layout,groups in GROUPS.items():
                for kinds in groups:
                    fig,axes=make_layout(self.data,kinds,layout,palette)
                    validate_layout(fig,axes);renderer=fig.canvas.get_renderer()
                    for i,ax in enumerate(axes):
                        caption=ax._paper_caption
                        self.assertTrue(caption.get_text().startswith('('+chr(97+i)+')'))
                        box=caption.get_window_extent(renderer)
                        self.assertLess(box.y1,ax.get_window_extent(renderer).y0)
                        if ax.get_xlabel():self.assertLess(box.y1,ax.xaxis.label.get_window_extent(renderer).y0)
                        self.assertFalse(ax.get_title())
                    plt.close(fig)
    def test_single_square_heatmap_tight_export_matches_width(self):
        from figure_charts import panel_caption
        from render_gallery import draw
        fig,ax=plt.subplots(figsize=(3.35,3.35),layout='constrained')
        draw(ax,'heatmap',self.data);panel_caption(ax,'(a) Window sweep',fontsize=9)
        with tempfile.TemporaryDirectory() as temp:
            paths=export(fig,Path(temp)/'matrix')
            with fitz.open(paths[1]) as doc:
                self.assertAlmostEqual(doc[0].rect.width/72,3.35,places=4)
                matrices=[image for image in doc[0].get_images() if abs(image[2]/image[3]-1)<.01]
                self.assertTrue(matrices)  # Exclude the intentionally narrow colorbar raster.
                for image in matrices:
                    for rect in doc[0].get_image_rects(image[0]):self.assertLess(abs(rect.width-rect.height),.8)
    def test_gallery_caption_is_below_axis_and_tagged(self):
        from figure_charts import panel_caption
        fig,ax=plt.subplots(figsize=(3.35,3.35),layout='constrained')
        ax.plot([1,2],[2,3]);ax.set_xlabel('Window (frames)')
        text=panel_caption(ax,'(a) Quality',fontsize=9)
        fig.canvas.draw();renderer=fig.canvas.get_renderer()
        self.assertEqual(text.get_gid(),'panel-caption')
        self.assertLess(text.get_window_extent(renderer).y1,ax.xaxis.label.get_window_extent(renderer).y0)


if __name__=='__main__':unittest.main(verbosity=2)
