"""Final-size paper layout tests, synthetic data. Default: both layouts × four palettes.
Run: python scripts/paper_layouts.py --output-dir <directory>
"""
import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.font_manager import findfont
from matplotlib.transforms import Bbox
from matplotlib.ticker import MaxNLocator, FormatStrFormatter
from paper_style import apply_style, export, palette_context, PALETTES, contrast_text_color
import figure_charts as charts

LAYOUTS = {
    'column_two': {'width':3.35, 'count':2, 'gap':.12, 'font':8},
    'fullwidth_three': {'width':7.0, 'count':3, 'gap':.10, 'font':9},
}
# Every chart type occurs; final pair repeats line as a layout control.
GROUPS = {
    'column_two': [('line','barh'),('bar','dot'),('grouped','scatter'),('heatmap','box'),('errorbar','line')],
    'fullwidth_three': [('line','barh','bar'),('grouped','dot','scatter'),('heatmap','box','errorbar')],
}
TITLES = {'line':'Quality','bar':'Ablation','barh':'Throughput','grouped':'Main / Ref',
          'dot':'Perception','scatter':'Quality–cost','heatmap':'Window sweep','box':'Trials','errorbar':'Mean ± SD'}


def draw_compact(ax,kind,data,*,small):
    d=data[kind]
    short={'Baseline':'Base','Local attention':'Local','Temporal attention':'Temporal','Full model':'Full'}
    if kind=='line':
        charts.line(ax,d['x'],d['y']);ax.set(xlabel='Window (frames)',ylabel='PSNR (dB) ↑',xticks=[2,8,16])
        ax.yaxis.set_major_locator(MaxNLocator(3));ax.yaxis.set_major_formatter(FormatStrFormatter('%.1f'))
    elif kind=='barh':
        charts.bars(ax,[short[s] for s in d['labels']],d['values'],horizontal=True,inside_labels=True)
        ax.set_xlabel('Speed (FPS) ↑');ax.xaxis.set_major_locator(MaxNLocator(3))
    elif kind=='bar':
        charts.bars(ax,['B','L','T','F'] if small else ['Base','Loc','Tmp','Full'],d['values'])
        ax.set_ylabel('PSNR (dB) ↑');ax.yaxis.set_major_locator(MaxNLocator(3))
    elif kind=='dot':
        charts.dots(ax,['Base','Local','Temp.','Full'],d['values']);ax.set_xlabel('LPIPS ↓')
        ax.xaxis.set_major_locator(MaxNLocator(3))
    elif kind=='grouped':
        charts.grouped_bars(ax,['A','B','C'],d['series']);ax.set_ylabel('Success (%) ↑')
        ax.yaxis.set_major_locator(MaxNLocator(3))
        # Role mapping is in the accompanying caption: main color = Main,
        # secondary color = Reference. No tiny floating legend in a half column.
    elif kind=='scatter':
        charts.scatter(ax,d['x'],d['y']);ax.set(xlabel='Latency (ms) ↓',ylabel='PSNR (dB) ↑')
        ax.xaxis.set_major_locator(MaxNLocator(3));ax.yaxis.set_major_locator(MaxNLocator(3))
        ax.yaxis.set_major_formatter(FormatStrFormatter('%.1f'))
    elif kind=='heatmap':
        image=charts.heatmap(ax,d['values'],d['rows'],d['columns'])
        ax.set(xlabel='Spatial window',ylabel='Temporal window')
        # Values directly annotate all observed cells; no squeezed side colorbar.
        # Explicit same raw-data range across all four palettes.
        image.set_clim(28.8,29.8)
        for i,row in enumerate(d['values']):
            for j,value in enumerate(row):
                rgb=image.cmap(image.norm(value))[:3] if value is not None else (1,1,1)
                color=contrast_text_color(rgb)
                ax.text(j,i,'—' if value is None else f'{value:.1f}',ha='center',va='center',color=color,
                        fontsize=7 if small else 8)
    elif kind=='box':
        charts.boxplot(ax,['Base','Main'],d['samples']);ax.set_ylabel('PSNR (dB) ↑')
        ax.yaxis.set_major_locator(MaxNLocator(3));ax.yaxis.set_major_formatter(FormatStrFormatter('%.1f'))
    elif kind=='errorbar':
        charts.errorbars(ax,d['x'],d['mean'],d['errors'],uncertainty=d['uncertainty'],n=d['n'])
        ax.set(xlabel='Window (frames)',ylabel='PSNR (dB) ↑',xticks=[2,8,16])
        ax.yaxis.set_major_locator(MaxNLocator(3));ax.yaxis.set_major_formatter(FormatStrFormatter('%.1f'))
    else:
        raise ValueError('Unknown chart type')


CONTENT_GAP_IN=.12


def panel_boxes(fig,axes):
    renderer=fig.canvas.get_renderer()
    return [Bbox.union([ax.get_tightbbox(renderer),ax._paper_caption.get_window_extent(renderer)])
            for ax in axes]


def pack_panels(fig,axes,gap_in=CONTENT_GAP_IN,redraw=True):
    """Pack actual ink bounds, including labels/captions, with equal point gaps."""
    if redraw:fig.canvas.draw()
    for ax in axes:
        active=ax.get_position()
        _,y=ax._paper_caption.get_position()
        ax._paper_caption.set_position((active.x0+active.width/2,y))
    boxes=panel_boxes(fig,axes)
    gap=gap_in*fig.dpi
    width=sum(b.width for b in boxes)+gap*(len(boxes)-1)
    cursor=(fig.bbox.width-width)/2
    for ax,box in zip(axes,boxes):
        dx=cursor-box.x0
        p=ax.get_position(original=True)
        ax.set_position([p.x0+dx/fig.bbox.width,p.y0,p.width,p.height])
        caption=ax._paper_caption
        x,y=caption.get_position();caption.set_position((x+dx/fig.bbox.width,y))
        ax._paper_cell=(cursor-gap/2,0,cursor+box.width+gap/2,fig.bbox.height)
        cursor += box.width+gap
    if redraw:fig.canvas.draw()


def make_layout(data,kinds,layout,palette,*,column_width=3.35,text_width=7.0):
    if layout not in LAYOUTS:raise ValueError('Unknown paper layout')
    spec=dict(LAYOUTS[layout]);spec['width']=column_width if layout=='column_two' else text_width
    if not np.isfinite(spec['width']) or spec['width']<=0:raise ValueError('Width must be positive and finite')
    if len(kinds)!=spec['count']:raise ValueError('Panel count does not match paper layout')
    side=(spec['width']-(spec['count']-1)*spec['gap'])/spec['count']
    if side<1.4:raise ValueError('Panels are too narrow at the requested text size; split the figure')
    height=side if layout=='column_two' else side*.74
    with plt.rc_context(),palette_context(palette):
        apply_style(spec['font'])
        fig=plt.figure(figsize=(spec['width'],height))
        axes=[]
        for i,kind in enumerate(kinds):
            start=i*(side+spec['gap'])
            # Column pairs use square cells; full-width triples use wider cells.
            left=(.54 if layout=='column_two' else .49) if kind not in ('barh',) else .09
            bottom=.54
            top=.12
            right=.15 if layout=='column_two' else .10
            ax=fig.add_axes([(start+left)/spec['width'],bottom/height,
                             (side-left-right)/spec['width'],(height-bottom-top)/height])
            draw_compact(ax,kind,data,small=layout=='column_two')
            title=TITLES[kind] if kind!='heatmap' else 'PSNR (dB) ↑'
            caption=fig.text((start+side/2)/spec['width'],.025/height,
                             f'({chr(97+i)}) {title}',ha='center',va='bottom',fontsize=spec['font'])
            caption.set_gid('panel-caption')
            ax._paper_caption=caption
            ax.tick_params(length=2.5,pad=2)
            ax.xaxis.labelpad=2;ax.yaxis.labelpad=2
            ax._paper_cell=(start*fig.dpi,0,(start+side)*fig.dpi,height*fig.dpi)
            axes.append(ax)
        # Freeze resolved font files while the style context is still active.
        # Otherwise savefig after leaving rc_context can choose different font
        # metrics and invalidate previously checked label boundaries.
        fig.canvas.draw()
        for text in fig.findobj(plt.Text):
            props=text.get_fontproperties().copy()
            props.set_file(findfont(props))
            text.set_fontproperties(props)
        charts.fit_inside_labels(fig)
        pack_panels(fig,axes)
        fig._research_reflow=lambda:pack_panels(fig,axes,redraw=False)
        return fig,axes


def validate_layout(fig,axes):
    """Check visible text in its own panel cell, including title/ticks/labels."""
    fig.canvas.draw();renderer=fig.canvas.get_renderer()
    failures=[]
    for ax in axes:
        x0,y0,x1,y1=ax._paper_cell
        texts=list(ax.texts)+[ax._paper_caption,ax.title,ax.xaxis.label,ax.yaxis.label,
                             ax.xaxis.offsetText,ax.yaxis.offsetText]
        for axis,limits in [(ax.xaxis,ax.get_xlim()),(ax.yaxis,ax.get_ylim())]:
            low,high=sorted(limits)
            tick_boxes=[]
            for tick in axis.get_major_ticks()+axis.get_minor_ticks():
                if low-1e-9<=tick.get_loc()<=high+1e-9:
                    texts.extend([tick.label1,tick.label2])
                    if tick.label1.get_visible() and tick.label1.get_text():
                        tick_boxes.append((tick.label1.get_text(),tick.label1.get_window_extent(renderer)))
            for i,(label_a,a) in enumerate(tick_boxes):
                for label_b,b in tick_boxes[i+1:]:
                    if min(a.x1,b.x1)>max(a.x0,b.x0)+.5 and min(a.y1,b.y1)>max(a.y0,b.y0)+.5:
                        failures.append(f'overlapping ticks: {label_a}, {label_b}')
        for t in texts:
            if not t.get_visible() or not t.get_text():continue
            b=t.get_window_extent(renderer)
            if b.x0<x0-.5 or b.y0<y0-.5 or b.x1>x1+.5 or b.y1>y1+.5:
                failures.append(t.get_text())
    if failures:raise ValueError(f'Text leaves its panel shell: {failures}')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--column-width',type=float,default=3.35)
    parser.add_argument('--text-width',type=float,default=7.0)
    args=parser.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
    data=json.loads((Path(__file__).resolve().parents[1]/'references/chart-fixtures.json').read_text())
    manifest=[]
    for palette in PALETTES:
        for layout,groups in GROUPS.items():
            for index,kinds in enumerate(groups):
                fig,axes=make_layout(data,kinds,layout,palette,column_width=args.column_width,text_width=args.text_width)
                validate_layout(fig,axes)
                stem=args.output_dir/palette/f'{layout}_{index+1}'
                export(fig,stem);manifest.append({'palette':palette,'layout':layout,'charts':kinds,
                    'width_in':fig.get_figwidth(),'height_in':fig.get_figheight(),'font_pt':LAYOUTS[layout]['font'],'content_gap_in':CONTENT_GAP_IN})
                plt.close(fig)
    (args.output_dir/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(f'Rendered and checked {len(manifest)} final-size compositions')


if __name__=='__main__':main()
