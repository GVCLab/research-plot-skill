"""Behavioral tests against artists and saved files, not source-text matching.
Run from skill root: python -m unittest discover -s tests -v
"""
import json
from pathlib import Path
import sys
import tempfile
import fitz
import unittest
import xml.etree.ElementTree as ET
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import paper_style as style
import figure_charts as charts
from render_gallery import draw,KINDS
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from PIL import Image


class FigureCase(unittest.TestCase):
    def setUp(self):
        self.context=plt.rc_context();self.context.__enter__()
        style.apply_style();self.fig,self.ax=plt.subplots(figsize=(3.35,3.35),layout='constrained')
    def tearDown(self):
        plt.close('all');self.context.__exit__(None,None,None)


class ValidationTests(FigureCase):
    def test_vector_copies_input(self):
        source=np.array([1.,2.]);result=charts.vector(source);result[0]=9
        np.testing.assert_array_equal(source,[1,2])
    def test_none_is_missing_not_zero(self):
        self.assertTrue(np.isnan(charts.vector([1,None,0])[1]))
        self.assertEqual(charts.vector([1,None,0])[2],0)
    def test_invalid_vectors(self):
        for value in ([],[[1,2]], [np.inf],[-np.inf]):
            with self.subTest(value=value), self.assertRaises(ValueError): charts.vector(value)
    def test_invalid_labels(self):
        for labels in (['A'],['A','A'],['A',''],['A',None]):
            with self.subTest(labels=labels), self.assertRaises(ValueError): charts.categories(labels,2)
    def test_pair_mismatch(self):
        with self.assertRaises(ValueError):charts.line(self.ax,[1,2],[4])
    def test_x_must_be_finite(self):
        for x in ([1,np.nan],[1,np.inf]):
            with self.subTest(x=x),self.assertRaises(ValueError):charts.line(self.ax,x,[2,3])
    def test_all_missing_line_rejected(self):
        with self.assertRaises(ValueError):charts.line(self.ax,[1,2],[None,None])


class LineTests(FigureCase):
    def test_numeric_spacing_and_values(self):
        a=charts.line(self.ax,[2,4,16],[29.1,29.5,29.8])
        np.testing.assert_array_equal(a.get_xdata(),[2,4,16]);np.testing.assert_array_equal(a.get_ydata(),[29.1,29.5,29.8])
    def test_missing_point_breaks_path(self):
        a=charts.line(self.ax,[1,2,3,4],[1,None,0,2])
        segments=list(a.get_path().iter_segments(remove_nans=True))
        moves=[p for p,c in segments if c==MplPath.MOVETO]
        self.assertEqual(len(moves),2);np.testing.assert_array_equal(moves[1],[3,0])
    def test_unsorted_and_duplicate_x_rejected(self):
        for x in ([2,1],[1,1]):
            with self.subTest(x=x), self.assertRaises(ValueError):charts.line(self.ax,x,[2,3])
    def test_does_not_modify_source(self):
        x=np.array([1.,2.,4.]);y=np.array([2.,np.nan,3.]);before=y.copy()
        charts.line(self.ax,x,y);np.testing.assert_array_equal(y,before);np.testing.assert_array_equal(x,[1,2,4])
    def test_style_mapping_persists_across_panels(self):
        a=charts.line(self.ax,[1,2],[2,3],profile='context',role='main')
        _,ax2=plt.subplots();b=charts.line(ax2,[1,2],[5,6],profile='context',role='main')
        self.assertEqual((a.get_color(),a.get_marker(),a.get_linestyle()),(b.get_color(),b.get_marker(),b.get_linestyle()))


class BarTests(FigureCase):
    def test_vertical_heights_and_zero_base(self):
        bars=charts.bars(self.ax,['A','B'],[3,5])
        self.assertEqual([b.get_height() for b in bars],[3,5]);self.assertTrue(all(b.get_y()==0 for b in bars));self.assertEqual(self.ax.get_ylim()[0],0)
    def test_horizontal_widths_and_order(self):
        bars=charts.bars(self.ax,['Long label A','Long label B'],[3,5],horizontal=True)
        self.assertEqual([b.get_width() for b in bars],[3,5]);self.assertTrue(self.ax.yaxis_inverted());self.assertEqual(self.ax.get_xlim()[0],0)
    def test_missing_category_stays_at_original_position(self):
        bars=charts.bars(self.ax,['A','B','C'],[2,None,4])
        self.assertEqual(len(bars),2)
        np.testing.assert_allclose([b.get_x()+b.get_width()/2 for b in bars],[0,2])
        self.assertEqual([t.get_text() for t in self.ax.get_xticklabels()],['A','B','C'])
    def test_negative_and_zero_data_keep_zero_baseline(self):
        for values in ([-3,-1],[-2,4],[0,0]):
            for horizontal in (True,False):
                with self.subTest(values=values,horizontal=horizontal):
                    _,ax=plt.subplots();charts.bars(ax,['A','B'],values,horizontal)
                    lo,hi=ax.get_xlim() if horizontal else ax.get_ylim()
                    self.assertLessEqual(lo,min(0,min(values)));self.assertGreaterEqual(hi,max(0,max(values)));self.assertLess(lo,hi)
    def test_all_missing_rejected(self):
        with self.assertRaises(ValueError):charts.bars(self.ax,['A'],[None])
    def test_group_values_and_centered_positions(self):
        bars=charts.grouped_bars(self.ax,['A','B'],{'M':[2,3],'B':[1,2]})
        self.assertEqual([b.get_height() for b in bars['M']],[2,3])
        left=np.array([b.get_x()+b.get_width()/2 for b in bars['M']])
        right=np.array([b.get_x()+b.get_width()/2 for b in bars['B']])
        np.testing.assert_allclose((left+right)/2,[0,1]);self.assertTrue(np.all(left<right))
    def test_group_missing_does_not_shift_categories(self):
        bars=charts.grouped_bars(self.ax,['A','B'],{'M':[None,3],'B':[1,2]})
        self.assertAlmostEqual(bars['M'][0].get_x()+bars['M'][0].get_width()/2,1-.1875)
    def test_group_all_zero_has_valid_range(self):
        charts.grouped_bars(self.ax,['A'],{'M':[0]});self.assertEqual(self.ax.get_ylim()[0],0);self.assertGreater(self.ax.get_ylim()[1],0)
    def test_bad_groups_rejected(self):
        for series in ({},{'M':[1],'B':[1,2]},{'M':[None]},{'':[1]},{str(i):[i] for i in range(4)}):
            with self.subTest(series=series),self.assertRaises(ValueError):charts.grouped_bars(self.ax,['A'],series)


class DotScatterTests(FigureCase):
    def test_dot_preserves_values_and_labels(self):
        a=charts.dots(self.ax,['A','B','C'],[.2,None,.1])
        np.testing.assert_allclose(a.get_offsets(),[[.2,0],[.1,2]])
        self.assertTrue(self.ax.yaxis_inverted());self.assertEqual(len(self.ax.lines),0)
    def test_empty_dot_rejected(self):
        with self.assertRaises(ValueError):charts.dots(self.ax,['A'],[None])
    def test_scatter_excludes_incomplete_pairs(self):
        a,_,mask=charts.scatter(self.ax,[1,2,None,4],[2,None,5,3])
        np.testing.assert_allclose(a.get_offsets(),[[1,2],[4,3]])
        np.testing.assert_array_equal(mask,[True,False,False,True])
    def test_scatter_does_not_connect_unmeasured_configurations(self):
        charts.scatter(self.ax,[1,2],[3,4]);self.assertEqual(len(self.ax.lines),0)
    def test_frontier_can_be_hidden(self):
        a,stars,_=charts.scatter(self.ax,[1,2],[3,4],show_frontier=False)
        self.assertIsNone(stars);self.assertEqual(len(self.ax.collections),1)
    def test_empty_paired_scatter_rejected(self):
        with self.assertRaises(ValueError):charts.scatter(self.ax,[None,2],[3,None])


class ParetoTests(unittest.TestCase):
    def test_lower_cost_higher_quality(self):
        np.testing.assert_array_equal(charts.pareto_mask([1,2,2,3],[2,3,2,1]),[True,True,False,False])
    def test_all_four_direction_combinations(self):
        cases={('higher','higher'):[False,False,True],('lower','lower'):[True,False,False],
               ('lower','higher'):[True,True,True],('higher','lower'):[True,True,True]}
        for directions,expected in cases.items():
            with self.subTest(directions=directions):np.testing.assert_array_equal(charts.pareto_mask([1,2,3],[1,2,3],directions),expected)
    def test_duplicates_retained_and_strict_dominance(self):
        np.testing.assert_array_equal(charts.pareto_mask([1,1,2],[3,3,3]),[True,True,False])
    def test_same_cost_keeps_better_quality(self):
        np.testing.assert_array_equal(charts.pareto_mask([1,1],[2,3]),[False,True])
    def test_missing_points_excluded(self):
        np.testing.assert_array_equal(charts.pareto_mask([1,None,2],[2,9,None]),[True,False,False])
    def test_all_missing_has_no_frontier(self):
        np.testing.assert_array_equal(charts.pareto_mask([None,None],[1,2]),[False,False])
    def test_affine_scaling_preserves_frontier(self):
        x=np.array([2,4,1,5]);y=np.array([3,4,1,2])
        np.testing.assert_array_equal(charts.pareto_mask(x,y),charts.pareto_mask(x*10+2,y*2-1))
    def test_adding_dominated_point_preserves_old_frontier(self):
        np.testing.assert_array_equal(charts.pareto_mask([1,2,100],[2,3,-10]),[True,True,False])
    def test_invalid_direction_and_lengths(self):
        for directions in (('up','down'),('lower',),('lower','higher','lower')):
            with self.subTest(directions=directions),self.assertRaises(ValueError):charts.pareto_mask([1],[2],directions)
        with self.assertRaises(ValueError):charts.pareto_mask([1,2],[2])


class MatrixDistributionTests(FigureCase):
    def test_heatmap_preserves_raw_scale_and_mask(self):
        a=charts.heatmap(self.ax,[[1,None],[3,4]],['A','B'],['X','Y'])
        self.assertEqual(a.get_clim(),(1,4));self.assertTrue(a.get_array().mask[0,1]);self.assertEqual(a.get_array()[1,1],4)
    def test_heatmap_does_not_change_input(self):
        raw=np.array([[1.,np.nan],[2.,3.]]);original=raw.copy()
        charts.heatmap(self.ax,raw,['A','B'],['X','Y']);np.testing.assert_array_equal(raw,original)
    def test_bad_heatmap_rejected(self):
        for values in ([],[1,2],[[None]],[[np.inf]]):
            with self.subTest(values=values),self.assertRaises(ValueError):charts.heatmap(self.ax,values,['A'],['B'])
    def test_heatmap_label_mismatch(self):
        with self.assertRaises(ValueError):charts.heatmap(self.ax,[[1,2]],['A'],['B'])
    def test_boxplot_median_quartiles_and_outlier(self):
        a=charts.boxplot(self.ax,['A'],[[1,2,3,4,100]])
        np.testing.assert_array_equal(a['medians'][0].get_ydata(),[3,3])
        self.assertEqual(set(a['boxes'][0].get_path().vertices[:,1]),{2.,4.})
        np.testing.assert_array_equal(a['fliers'][0].get_ydata(),[100])
    def test_boxplot_removes_missing_not_zero(self):
        a=charts.boxplot(self.ax,['A'],[[0,None,2]])
        np.testing.assert_array_equal(a['medians'][0].get_ydata(),[1,1])
    def test_summary_only_boxplot_rejected(self):
        with self.assertRaises(ValueError):charts.boxplot(self.ax,['A'],[[2]])


class ErrorbarTests(FigureCase):
    def test_explicit_uncertainty_endpoints(self):
        a=charts.errorbars(self.ax,[1,2],[10,20],[2,3],uncertainty='SD',n=[5,5])
        segments=a.lines[2][0].get_segments()
        np.testing.assert_array_equal(segments[0],[[1,8],[1,12]])
        np.testing.assert_array_equal(segments[1],[[2,17],[2,23]])
        self.assertIn('SD',a.get_label())
    def test_zero_error_is_valid(self):
        charts.errorbars(self.ax,[1],[10],[0],uncertainty='SEM',n=[2])
    def test_missing_mean_requires_missing_error(self):
        a=charts.errorbars(self.ax,[1,2,3],[1,None,3],[.1,None,.2],uncertainty='CI95',n=[5,5,5])
        self.assertTrue(np.isnan(a.lines[0].get_ydata()[1]))
    def test_bad_error_inputs_rejected(self):
        cases=[dict(errors=[-1],uncertainty='SD',n=[5]),dict(errors=[None],uncertainty='SD',n=[5]),
               dict(errors=[1],uncertainty='unknown',n=[5]),dict(errors=[1],uncertainty='SD',n=[1]),
               dict(errors=[1],uncertainty='SD',n=[2.5]),dict(errors=[1],uncertainty='SD',n=[None]),
               dict(errors=[1,2],uncertainty='SD',n=[5])]
        for kwargs in cases:
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):charts.errorbars(self.ax,[1],[10],**kwargs)
    def test_missing_mean_with_finite_error_rejected(self):
        with self.assertRaises(ValueError):charts.errorbars(self.ax,[1,2],[1,None],[.1,.2],uncertainty='SD',n=[5,5])
    def test_unsorted_errorbar_rejected(self):
        with self.assertRaises(ValueError):charts.errorbars(self.ax,[2,1],[1,2],[.1,.2],uncertainty='SD',n=[5,5])


class StyleExportTests(FigureCase):
    def test_all_profiles_have_distinguishable_roles(self):
        for profile in ('training','comparison','context'):
            styles=[style.series_style(profile,role) for role in ('main','secondary','reference')]
            self.assertEqual(len({s['color'] for s in styles}),3)
    def test_style_dicts_are_independent(self):
        a=style.series_style();a['color']='red';self.assertNotEqual(style.series_style()['color'],'red')
    def test_unknown_profile_or_role_rejected(self):
        for profile,role in [('bad','main'),('training','bad')]:
            with self.subTest(profile=profile,role=role),self.assertRaises(ValueError):style.series_style(profile,role)
    def test_invalid_font_dimensions_and_dpi(self):
        for v in (0,-1,np.nan,np.inf):
            with self.subTest(value=v):
                with self.assertRaises(ValueError):style.apply_style(v)
                with self.assertRaises(ValueError):style.canvas(width_in=v)
                with self.assertRaises(ValueError):style.canvas(height_in=v)
                with tempfile.TemporaryDirectory() as temp:
                    with self.assertRaises(ValueError):style.export(self.fig,Path(temp)/'bad',dpi=v)
                    self.assertEqual(list(Path(temp).iterdir()),[])
    def test_tight_export_matches_target_dimensions_and_restores_context(self):
        self.fig.set_size_inches(3.35,2.2);self.ax.plot([1,2],[3,4])
        with tempfile.TemporaryDirectory() as temp,plt.rc_context({'savefig.bbox':'tight'}):
            paths=style.export(self.fig,Path(temp)/'nested/figure',dpi=100)
            self.assertEqual(len(paths),3)
            with Image.open(paths[0]) as image:self.assertEqual(image.size,(335,220))
            self.assertTrue(paths[1].read_bytes().startswith(b'%PDF-'))
            svg=ET.parse(paths[2]).getroot();self.assertAlmostEqual(float(svg.attrib['width'][:-2]),241.2)
            self.assertAlmostEqual(float(svg.attrib['height'][:-2]),158.4)
            self.assertEqual(plt.rcParams['savefig.bbox'],'tight')


class GalleryIntegrationTests(FigureCase):
    def test_all_nine_charts_render_without_clipped_text_or_empty_exports(self):
        fixtures=json.loads((ROOT/'references/chart-fixtures.json').read_text())
        with tempfile.TemporaryDirectory() as temp:
            for kind in KINDS:
                with self.subTest(kind=kind):
                    fig,ax=plt.subplots(figsize=(3.35,3.35),layout='constrained')
                    draw(ax,kind,fixtures);charts.fit_inside_labels(fig);fig.canvas.draw()
                    renderer=fig.canvas.get_renderer();bbox=fig.bbox
                    for text in fig.findobj(plt.Text):
                        if text.get_visible() and text.get_text() and text.get_clip_on() is False:
                            box=text.get_window_extent(renderer)
                            self.assertGreaterEqual(box.x0,bbox.x0-1);self.assertGreaterEqual(box.y0,bbox.y0-1)
                            self.assertLessEqual(box.x1,bbox.x1+1);self.assertLessEqual(box.y1,bbox.y1+1)
                    paths=style.export(fig,Path(temp)/kind,dpi=100)
                    with Image.open(paths[0]) as image:
                        self.assertEqual(image.width,335)
                        if kind!='heatmap':self.assertEqual(image.height,335)
                        self.assertLess(np.asarray(image.convert('L')).min(),100)
                    ET.parse(paths[2]);self.assertTrue(paths[1].read_bytes().startswith(b'%PDF-'))
                    plt.close(fig)




class PaletteTests(FigureCase):
    def test_four_distinct_named_palettes(self):
        self.assertEqual(len(style.PALETTES),4)
        self.assertEqual(len({p['colors'][0] for p in style.PALETTES.values()}),4)
    def test_palette_context_restores_after_exception(self):
        before=style.series_style();cycle=plt.rcParams['axes.prop_cycle']
        with self.assertRaises(RuntimeError):
            with style.palette_context('B_navy_purple'):
                self.assertNotEqual(style.series_style()['color'],before['color'])
                raise RuntimeError('simulated plotting failure')
        self.assertEqual(style.series_style(),before);self.assertEqual(plt.rcParams['axes.prop_cycle'],cycle)
    def test_nested_palette_context(self):
        with style.palette_context('A_gvc'):
            outer=style.series_style()['color']
            with style.palette_context('C_teal_orange'):
                self.assertNotEqual(style.series_style()['color'],outer)
            self.assertEqual(style.series_style()['color'],outer)
    def test_invalid_palette_does_not_change_state(self):
        before=style.series_style()
        with self.assertRaises(ValueError):
            with style.palette_context('invalid'):pass
        self.assertEqual(style.series_style(),before)
    def test_palette_does_not_change_line_semantics(self):
        signatures=[];colors=[]
        for name in style.PALETTES:
            with style.palette_context(name):
                fig,ax=plt.subplots();a=charts.line(ax,[2,4,16],[1,None,3])
                signatures.append((a.get_xdata().copy(),a.get_ydata().copy(),a.get_marker(),a.get_linestyle()))
                colors.append(a.get_color())
        for x,y,marker,linestyle in signatures:
            np.testing.assert_array_equal(x,[2,4,16]);np.testing.assert_array_equal(y,[1,np.nan,3])
            self.assertEqual(marker,'o');self.assertEqual(linestyle,'-')
        self.assertEqual(len(set(colors)),4)
    def test_all_chart_geometries_and_labels_identical_in_four_palettes(self):
        fixtures=json.loads((ROOT/'references/chart-fixtures.json').read_text())
        for kind in KINDS:
            baseline=None
            for name in style.PALETTES:
                with self.subTest(kind=kind,palette=name),style.palette_context(name):
                    fig,ax=plt.subplots(figsize=(3.35,3.35),layout='constrained')
                    draw(ax,kind,fixtures);charts.fit_inside_labels(fig);fig.canvas.draw()
                    arrays=[np.array(ax.get_xlim()),np.array(ax.get_ylim())]
                    arrays.extend(np.array(line.get_xydata()) for line in ax.lines)
                    arrays.extend(np.array(patch.get_path().vertices) for patch in ax.patches)
                    arrays.extend(np.asarray(c.get_offsets()) for c in ax.collections)
                    arrays.extend(np.asarray(img.get_array().filled(np.nan)) for img in ax.images)
                    text=[t.get_text() for t in ax.texts]+[ax.get_xlabel(),ax.get_ylabel()]
                    if baseline is None:baseline=(arrays,text)
                    else:
                        self.assertEqual(len(arrays),len(baseline[0]))
                        for a,b in zip(arrays,baseline[0]):np.testing.assert_allclose(a,b,equal_nan=True)
                        self.assertEqual(text,baseline[1])
                    plt.close(fig)
    def test_all_36_exports_have_valid_formats_and_size(self):
        fixtures=json.loads((ROOT/'references/chart-fixtures.json').read_text())
        with tempfile.TemporaryDirectory() as temp:
            for name in style.PALETTES:
                for kind in KINDS:
                    with self.subTest(palette=name,kind=kind),style.palette_context(name):
                        fig,ax=plt.subplots(figsize=(3.35,3.35),layout='constrained')
                        draw(ax,kind,fixtures)
                        charts.fit_inside_labels(fig)
                        paths=style.export(fig,Path(temp)/name/kind,dpi=100)
                        with Image.open(paths[0]) as im:
                            self.assertEqual(im.width,335)
                            if kind!='heatmap':self.assertEqual(im.height,335)
                        self.assertTrue(paths[1].read_bytes().startswith(b'%PDF-'));ET.parse(paths[2])
                        with fitz.open(paths[1]) as pdf:
                            self.assertEqual(len(pdf),1)
                            self.assertAlmostEqual(pdf[0].rect.width/72,3.35,places=4)
                            if kind!='heatmap':self.assertAlmostEqual(pdf[0].rect.height/72,3.35,places=4)
                            pix=pdf[0].get_pixmap()
                            self.assertGreater(pix.width,0)
                        with fitz.open(paths[2]) as svg:
                            self.assertEqual(len(svg),1)
                            pix=svg[0].get_pixmap()
                            self.assertGreater(pix.width,0)
                        plt.close(fig)




class BoundaryRegressionTests(FigureCase):
    def test_horizontal_order_remains_inverted_when_axes_reused(self):
        for _ in range(2):
            charts.bars(self.ax,['A','B'],[1,2],horizontal=True)
            self.assertTrue(self.ax.yaxis_inverted())
    def test_dot_order_remains_inverted_when_axes_reused(self):
        for _ in range(2):
            charts.dots(self.ax,['A','B'],[1,2]);self.assertTrue(self.ax.yaxis_inverted())
    def test_empty_boxplot_rejected(self):
        with self.assertRaises(ValueError):charts.boxplot(self.ax,[],[])
    def test_box_samples_are_not_modified(self):
        samples=[[1,None,3],[2,4,8]];original=[v[:] for v in samples]
        charts.boxplot(self.ax,['A','B'],samples);self.assertEqual(samples,original)
    def test_grouped_negative_values_keep_zero_in_view(self):
        charts.grouped_bars(self.ax,['A'],{'Main':[-2],'Reference':[-4]})
        self.assertLess(self.ax.get_ylim()[0],-4);self.assertEqual(self.ax.get_ylim()[1],0)
    def test_repeated_pareto_call_preserves_input(self):
        x=np.array([1.,2.,np.nan]);y=np.array([3.,4.,5.]);original=x.copy()
        charts.pareto_mask(x,y);charts.pareto_mask(x,y,('higher','lower'))
        np.testing.assert_array_equal(x,original)




class SquareLayoutTests(FigureCase):
    def test_default_canvas_is_square(self):
        fig,_=style.canvas();np.testing.assert_array_equal(fig.get_size_inches(),[3.35,3.35])
    def test_explicit_width_defaults_to_same_height(self):
        fig,_=style.canvas(width_in=4);np.testing.assert_array_equal(fig.get_size_inches(),[4,4])
    def test_default_font_is_larger(self):
        style.apply_style();self.assertGreaterEqual(plt.rcParams['font.size'],11)
    def test_inside_labels_require_horizontal_bars(self):
        with self.assertRaises(ValueError):charts.bars(self.ax,['A'],[10],inside_labels=True)
    def test_zero_width_bar_cannot_contain_label(self):
        with self.assertRaises(ValueError):charts.bars(self.ax,['A'],[0],horizontal=True,inside_labels=True)
    def test_all_four_palettes_contain_full_labels_inside_bars(self):
        labels=['Baseline','Local attention','Temporal attention','Full model']
        for palette in style.PALETTES:
            with self.subTest(palette=palette),style.palette_context(palette):
                fig,ax=style.canvas()
                charts.bars(ax,labels,[21,25,32,36],horizontal=True,inside_labels=True)
                charts.fit_inside_labels(fig);renderer=fig.canvas.get_renderer()
                texts=[t for t in ax.texts if t.get_gid()=='bar-category-label']
                self.assertEqual(len(texts),4)
                for text,label in zip(texts,labels):
                    self.assertEqual(text.get_text().replace('\n',' '),label)
                    self.assertGreaterEqual(text.get_fontsize(),11)
                    box=text.get_window_extent(renderer);bar=text._research_bar.get_window_extent(renderer)
                    self.assertGreaterEqual(box.x0,bar.x0);self.assertLessEqual(box.x1,bar.x1)
                    self.assertGreaterEqual(box.y0,bar.y0);self.assertLessEqual(box.y1,bar.y1)
                self.assertTrue(all(not t.get_text() for t in ax.get_yticklabels()))
                plt.close(fig)
    def test_unbreakable_label_does_not_silently_shrink_or_clip(self):
        charts.bars(self.ax,['UnbreakableLabelThatCannotFitInsideAnySmallBar','B'],[1,100],horizontal=True,inside_labels=True)
        with self.assertRaises(ValueError):charts.fit_inside_labels(self.fig)
    def test_negative_bar_inside_label_fits(self):
        charts.bars(self.ax,['Negative','Positive'],[-10,10],horizontal=True,inside_labels=True)
        charts.fit_inside_labels(self.fig)




class TightBBoxTests(FigureCase):
    def test_tight_export_removes_sparse_outer_margins(self):
        fig=plt.figure(figsize=(3.35,2.2));ax=fig.add_axes([.3,.3,.4,.4])
        ax.plot([0,1],[0,1]);ax.set(xlabel='X',ylabel='Y')
        with tempfile.TemporaryDirectory() as temp:
            paths=style.export(fig,Path(temp)/'tight',dpi=100)
            with Image.open(paths[0]) as im:
                a=np.asarray(im.convert('L'));ys,xs=np.where(a<220)
                margins=[xs.min(),ys.min(),a.shape[1]-1-xs.max(),a.shape[0]-1-ys.max()]
                self.assertLess(max(margins),18)
    def test_tight_export_keeps_font_and_stroke_point_sizes(self):
        self.ax.set_title('Fixed font',fontsize=8)
        line,=self.ax.plot([1,2],[3,4],linewidth=2)
        with tempfile.TemporaryDirectory() as temp:
            paths=style.export(self.fig,Path(temp)/'points')
            with fitz.open(paths[1]) as doc:
                spans=[s for b in doc[0].get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans']]
                matches=[s for s in spans if s['text']=='Fixed font']
                self.assertEqual(len(matches),1);self.assertAlmostEqual(matches[0]['size'],8,places=3)
                self.assertTrue(any(abs(d['width']-2)<.001 for d in doc[0].get_drawings() if d.get('width') is not None))
        self.assertEqual(line.get_linewidth(),2)
    def test_tight_export_restores_manual_canvas_and_axes(self):
        fig=plt.figure(figsize=(3.35,2.2));ax=fig.add_axes([.25,.25,.5,.5]);ax.plot([1,2],[2,3])
        before=ax.get_position().bounds
        with tempfile.TemporaryDirectory() as temp:style.export(fig,Path(temp)/'restored')
        np.testing.assert_allclose(fig.get_size_inches(),[3.35,2.2]);np.testing.assert_allclose(ax.get_position().bounds,before)
    def test_invalid_tight_padding_rejected(self):
        for pad in (-1,np.nan,np.inf):
            with self.subTest(pad=pad),tempfile.TemporaryDirectory() as temp:
                with self.assertRaises(ValueError):style.export(self.fig,Path(temp)/'bad',pad_in=pad)
                self.assertEqual(list(Path(temp).iterdir()),[])




class GVCDefaultTests(FigureCase):
    def test_default_roles_use_verified_gvc_brand_colors(self):
        self.assertEqual(style.DEFAULT_PALETTE,'A_gvc')
        self.assertEqual(plt.rcParams['axes.prop_cycle'].by_key()['color'][0],'#FE4A04')
        self.assertEqual(style.series_style(role='main')['color'],'#FE4A04')
        self.assertEqual(style.series_style(role='secondary')['color'],'#0D00B2')
        self.assertEqual(style.series_style(role='reference')['color'],'#5C5A5A')
    def test_default_heatmap_uses_gvc_sequential_map(self):
        image=charts.heatmap(self.ax,[[1,2],[3,4]],['A','B'],['X','Y'])
        self.assertEqual(image.get_cmap().name,'gvc_orange')
    def test_automatic_contrast_helper_remains_available_for_heatmaps(self):
        self.assertEqual(style.contrast_text_color('#FE4A04'),'#000000')
        self.assertEqual(style.contrast_text_color('#0D00B2'),'#FFFFFF')
    def test_gvc_orange_horizontal_bar_names_are_white(self):
        charts.bars(self.ax,['Base','Local'],[21,25],horizontal=True,inside_labels=True)
        labels=[t for t in self.ax.texts if t.get_gid()=='bar-category-label']
        self.assertEqual(len(labels),2)
        from matplotlib.colors import to_hex
        self.assertTrue(all(to_hex(t.get_color())=='#ffffff' for t in labels))
    def test_gvc_is_first_of_exactly_four_variants(self):
        self.assertEqual(list(style.PALETTES)[0],'A_gvc');self.assertEqual(len(style.PALETTES),4)
    def test_explicit_palette_overrides_then_restores_gvc(self):
        with style.palette_context('B_navy_purple'):
            self.assertEqual(style.series_style()['color'],'#244F87')
        self.assertEqual(style.series_style()['color'],'#FE4A04')


if __name__=='__main__':unittest.main(verbosity=2)
