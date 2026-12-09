"""Render nine synthetic chart examples and a contact sheet.
Run: python scripts/render_gallery.py --output-dir <directory>
Dependencies: Python 3, matplotlib, numpy.
"""
import argparse
import json
from pathlib import Path
import matplotlib.pyplot as plt
from paper_style import apply_style, export, PALETTES, palette_context, contrast_text_color
import figure_charts as charts

KINDS = ('line','bar','barh','grouped','dot','scatter','heatmap','box','errorbar')
TITLES = ('Missing observations','Discrete ablation','Configuration throughput',
          'Methods across datasets','Perceptual comparison','Quality–cost trade-off',
          'Two-parameter ablation','Raw repeated trials','Reported uncertainty')


def draw(ax, kind, data):
    d = data[kind]
    if kind == 'line':
        charts.line(ax,d['x'],d['y']);ax.set(xlabel='Window (frames)',ylabel='PSNR (dB) ↑',xticks=d['x'])
    elif kind in ('bar','barh'):
        labels = d['labels'] if kind=='barh' else [v.replace('+ Temporal','+ Temp.') for v in d['labels']]
        charts.bars(ax,labels,d['values'],horizontal=kind=='barh',inside_labels=kind=='barh')
        ax.set(**({'xlabel':'Throughput (FPS) ↑'} if kind=='barh' else {'ylabel':'PSNR (dB) ↑'}))
    elif kind == 'grouped':
        charts.grouped_bars(ax,d['labels'],d['series']);ax.set_ylabel('Success rate (%) ↑');ax.legend(fontsize=10,loc='best')
    elif kind == 'dot':
        aliases={'Baseline':'Base','Local attention':'Local','Temporal attention':'Temporal','Full model':'Full'}
        charts.dots(ax,[aliases.get(v,v) for v in d['labels']],d['values']);ax.set_xlabel('LPIPS ↓')
    elif kind == 'scatter':
        charts.scatter(ax,d['x'],d['y']);ax.set(xlabel='Latency (ms) ↓',ylabel='PSNR (dB) ↑');ax.legend(fontsize=10,loc='best')
    elif kind == 'heatmap':
        image = charts.heatmap(ax,d['values'],d['rows'],d['columns'])
        ax.set(xlabel='Spatial window',ylabel='Temporal window')
        ax.figure.colorbar(image,ax=ax,pad=.03,label='PSNR (dB) ↑')
        for i,row in enumerate(d['values']):
            for j,value in enumerate(row):
                ax.text(j,i,'—' if value is None else f'{value:.1f}',ha='center',va='center',
                        color=contrast_text_color(image.cmap(image.norm(value))) if value is not None else '#222222',fontsize=10)
    elif kind == 'box':
        charts.boxplot(ax,d['labels'],d['samples']);ax.set_ylabel('PSNR (dB) ↑')
    elif kind == 'errorbar':
        charts.errorbars(ax,d['x'],d['mean'],d['errors'],uncertainty=d['uncertainty'],n=d['n'])
        ax.set(xlabel='Window (frames)',ylabel='PSNR (dB) ↑',xticks=d['x']);ax.legend(fontsize=10,loc='best')


def render_set(data, output, palette):
    output.mkdir(parents=True,exist_ok=True)
    with palette_context(palette):
        apply_style(11)
        for i,kind in enumerate(KINDS):
            fig,ax=plt.subplots(figsize=(3.35,3.35),layout='constrained')
            draw(ax,kind,data);charts.panel_caption(ax,f'({chr(97+i)}) {TITLES[i]}',fontsize=11)
            fig.suptitle('SYNTHETIC DATA · demonstration only',fontsize=8,color='#666666')
            charts.fit_inside_labels(fig)
            export(fig,output/kind);plt.close(fig)
        apply_style(10)
        fig,axes=plt.subplots(3,3,figsize=(11.3,11.5),layout='constrained')
        for i,(ax,kind) in enumerate(zip(axes.flat,KINDS)):
            draw(ax,kind,data);charts.panel_caption(ax,f'({chr(97+i)}) {TITLES[i]}',fontsize=11)
        fig.suptitle(PALETTES[palette]['title']+' · 9 chart types\nAll data are synthetic; no experimental claims',
                     fontsize=14,fontweight='bold')
        charts.fit_inside_labels(fig)
        export(fig,output/'gallery');plt.close(fig)


def render_barh_options(data, output):
    with plt.rc_context():
        apply_style(11)
        fig,axes=plt.subplots(2,2,figsize=(7.2,7.2),layout='constrained')
        for ax,name in zip(axes.flat,PALETTES):
            with palette_context(name):
                draw(ax,'barh',data)
                charts.panel_caption(ax,PALETTES[name]['title'],fontsize=12)
        fig.suptitle('Square single-column layout · synthetic data',fontsize=12)
        charts.fit_inside_labels(fig)
        export(fig,output/'barh-four-options');plt.close(fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--palette',choices=list(PALETTES),help='Explicitly request a single set; default renders all four')
    args=parser.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
    source=Path(__file__).resolve().parents[1]/'references/chart-fixtures.json'
    data=json.loads(source.read_text())
    (args.output_dir/'data.json').write_text(json.dumps(data,indent=2)+'\n')
    palettes=[args.palette] if args.palette else list(PALETTES)
    for name in palettes:
        render_set(data,args.output_dir/name,name)
    # Side-by-side palette chooser with identical synthetic method data.
    with plt.rc_context():
        apply_style(10)
        fig,axes=plt.subplots(2,2,figsize=(7.3,7.4),layout='constrained')
        for ax,name in zip(axes.flat,PALETTES):
            with palette_context(name):
                for role,label,y in [('main','Main',[29.1,29.52,29.76,29.79,29.8]),
                                     ('secondary','Comparator',[29.0,29.3,29.5,29.58,29.6]),
                                     ('reference','Reference',[28.9,29.1,29.3,29.35,29.4])]:
                    charts.line(ax,[2,4,8,12,16],y,label=label,role=role)
                ax.set(xlabel='Window (frames)',ylabel='PSNR (dB) ↑',xticks=[2,4,8,12,16])
                charts.panel_caption(ax,PALETTES[name]['title'],fontsize=11)
                ax.legend(fontsize=10,loc='best')
        fig.suptitle('Four palette options · synthetic data',fontsize=13,fontweight='bold')
        export(fig,args.output_dir/'palette-options');plt.close(fig)
    render_barh_options(data,args.output_dir)
    print(f'Rendered {len(KINDS)} chart types × {len(palettes)} palettes to {args.output_dir}')


if __name__=='__main__':
    main()
