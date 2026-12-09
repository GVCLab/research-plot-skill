"""Small, explicit-data Matplotlib chart helpers. No implicit aggregation or CI.

Each function draws on a caller-owned Axes and returns the relevant artists.
Missing observations are NaN, never zero. Units and comparison groups are
supplied by the caller. These helpers do not establish scientific comparability.
"""
import numpy as np
import textwrap
import matplotlib as mpl
from paper_style import series_style, palette_cmap, contrast_text_color


def vector(values, name='values', allow_missing=True):
    a = np.array(values, dtype=float, copy=True)
    if a.ndim != 1 or a.size == 0:
        raise ValueError(f'{name} must be a nonempty 1-D sequence')
    if np.isinf(a).any() or (not allow_missing and np.isnan(a).any()):
        raise ValueError(f'{name} contains invalid nonfinite values')
    return a


def paired(x, y):
    x, y = vector(x, 'x', False), vector(y, 'y')
    if len(x) != len(y) or not np.isfinite(y).any():
        raise ValueError('x/y length mismatch or no observed y')
    return x, y


def categories(labels, size):
    labels = list(labels)
    if len(labels) != size or any(not isinstance(s, str) or not s.strip() for s in labels):
        raise ValueError('Category labels must be nonempty strings matching data')
    if len(set(labels)) != len(labels):
        raise ValueError('Category labels must be unique')
    return labels


def line(ax, x, y, label=None, profile='context', role='main'):
    x, y = paired(x, y)
    if np.any(np.diff(x) <= 0):
        raise ValueError('Line x must be strictly increasing; never reorder silently')
    artist, = ax.plot(x, y, label=label, **series_style(profile, role))
    ax.grid(axis='y')
    return artist


def bars(ax, labels, values, horizontal=False, color=None, inside_labels=False):
    if inside_labels and not horizontal:
        raise ValueError('Inside category labels require horizontal bars')
    y = vector(values)
    labels = categories(labels, len(y))
    valid = np.isfinite(y)
    if not valid.any():
        raise ValueError('No observed bar values')
    pos = np.arange(len(y))
    color = color or series_style('comparison', 'main')['color']
    if horizontal:
        artists = ax.barh(pos[valid], y[valid], color=color, height=.65)
        ax.set_yticks(pos, labels)
        ax.yaxis.set_inverted(True)
        ax.grid(axis='x')
    else:
        artists = ax.bar(pos[valid], y[valid], color=color, width=.65)
        ax.set_xticks(pos, labels)
        ax.grid(axis='y')
    # Keep zero in the displayed domain, including negative or constant data.
    lo, hi = min(0., y[valid].min()), max(0., y[valid].max())
    pad = (hi-lo)*.12 or 1.
    limits = (lo-pad if lo < 0 else 0., hi+pad if hi > 0 else (0. if lo < 0 else pad))
    (ax.set_xlim if horizontal else ax.set_ylim)(*limits)
    ax.set_axisbelow(True)
    if inside_labels:
        ax.set_yticks(pos, ['']*len(labels))
        ax.tick_params(axis='y',length=0)
        # Explicit GVC preference: white names inside brand-orange bars.
        text_color = '#FFFFFF' if mpl.colors.to_hex(color).upper()=='#FE4A04' else contrast_text_color(color)
        for patch, label in zip(artists,np.array(labels)[valid]):
            width = patch.get_width()
            if width == 0:
                raise ValueError('Zero-width bars cannot contain a category label; use a point plot or external label')
            wrapped = label
            # Point-based padding stays stable after layout or export scaling.
            annotation = ax.annotate(wrapped,
                (patch.get_x(),patch.get_y()+patch.get_height()/2),
                xytext=(5 if width>0 else -5,0),textcoords='offset points',
                ha='left' if width>0 else 'right',va='center',color=text_color,
                fontsize=mpl.rcParams['font.size'],linespacing=1.05,clip_on=False)
            annotation.set_gid('bar-category-label')
            annotation._research_bar = patch
            annotation._research_label = label
            annotation.set_in_layout(False)
    return artists


def grouped_bars(ax, labels, series, profile='context'):
    if not 1 <= len(series) <= 3:
        raise ValueError('Supply 1–3 explicitly named groups; split denser comparisons')
    arrays = {name: vector(v) for name, v in series.items()}
    size = len(next(iter(arrays.values())))
    labels = categories(labels, size)
    if any(len(a) != size for a in arrays.values()) or not any(np.isfinite(a).any() for a in arrays.values()):
        raise ValueError('Group lengths differ or all observations missing')
    if any(not isinstance(n, str) or not n.strip() for n in arrays):
        raise ValueError('Groups require nonempty names')
    pos = np.arange(size)
    width = .75/len(arrays)
    result = {}
    for index, (name, y) in enumerate(arrays.items()):
        offset = (index-(len(arrays)-1)/2)*width
        valid = np.isfinite(y)
        style = series_style(profile, ('main','secondary','reference')[index])
        result[name] = ax.bar(pos[valid]+offset, y[valid], width, color=style['color'], label=name)
    ax.set_xticks(pos, labels)
    vals = np.concatenate([a[np.isfinite(a)] for a in arrays.values()])
    lo, hi = min(0., vals.min()), max(0., vals.max())
    pad = (hi-lo)*.12 or 1.
    ax.set_ylim(lo-pad if lo < 0 else 0., hi+pad if hi > 0 else (0. if lo < 0 else pad))
    ax.grid(axis='y'); ax.set_axisbelow(True)
    return result


def dots(ax, labels, values):
    y = vector(values)
    labels = categories(labels, len(y))
    valid = np.isfinite(y)
    if not valid.any():
        raise ValueError('No observed dot values')
    style = series_style('context', 'main')
    artist = ax.scatter(y[valid], np.arange(len(y))[valid], facecolors='white',
                        edgecolors=style['color'], s=32, linewidths=1.4)
    ax.set_yticks(np.arange(len(y)), labels)
    ax.yaxis.set_inverted(True); ax.grid(axis='x')
    return artist


def pareto_mask(x, y, directions=('lower','higher')):
    """All non-dominated observed points; ties retained, incomplete pairs excluded."""
    if len(directions) != 2 or any(d not in ('lower','higher') for d in directions):
        raise ValueError('Each objective needs a lower/higher direction')
    x, y = vector(x, 'x'), vector(y, 'y')
    if len(x) != len(y):
        raise ValueError('Objective lengths differ')
    values = np.column_stack([x,y])
    valid = np.isfinite(values).all(axis=1)
    scores = values*np.array([1 if d == 'higher' else -1 for d in directions])
    result = np.zeros(len(x), dtype=bool)
    for i in np.flatnonzero(valid):
        peers = scores[valid]
        dominated = np.any(np.all(peers >= scores[i], axis=1) & np.any(peers > scores[i], axis=1))
        result[i] = not dominated
    return result


def scatter(ax, x, y, directions=('lower','higher'), show_frontier=True):
    x, y = vector(x,'x'), vector(y,'y')
    if len(x) != len(y):
        raise ValueError('x/y lengths differ')
    frontier = pareto_mask(x, y, directions)
    valid = np.isfinite(x) & np.isfinite(y)
    if not valid.any():
        raise ValueError('No paired observations')
    color = series_style('context','main')['color']
    artist = ax.scatter(x[valid],y[valid],facecolors='white',edgecolors=color,s=32,linewidths=1.3)
    stars = None
    if show_frontier:
        stars = ax.scatter(x[frontier],y[frontier],marker='*',s=85,color=color,
                           edgecolors='white',linewidths=.5,label='Pareto points')
    ax.grid(axis='y')
    return artist, stars, frontier


def heatmap(ax, values, row_labels, column_labels):
    a = np.array(values, dtype=float, copy=True)
    if a.ndim != 2 or not a.size or np.isinf(a).any() or not np.isfinite(a).any():
        raise ValueError('Heatmap needs a nonempty 2-D matrix with observed finite values')
    rows = categories(row_labels, a.shape[0]); cols = categories(column_labels, a.shape[1])
    cmap = __import__('matplotlib').colormaps[palette_cmap()].copy()
    cmap.set_bad('#eeeeee')
    image = ax.imshow(np.ma.masked_invalid(a), cmap=cmap, aspect='equal', interpolation='nearest')
    ax.set_xticks(range(len(cols)), cols);ax.set_yticks(range(len(rows)), rows)
    return image


def boxplot(ax, labels, samples):
    groups = [vector(v, 'raw samples') for v in samples]
    if not groups:
        raise ValueError('At least one raw-sample group is required')
    labels = categories(labels, len(groups))
    clean = [g[np.isfinite(g)] for g in groups]
    if any(len(g) < 2 for g in clean):
        raise ValueError('Each box needs at least two raw observations, not a summary mean')
    artists = ax.boxplot(clean, patch_artist=True,
                         medianprops={'color':series_style('context','main')['color'],'linewidth':1.5})
    ax.set_xticks(range(1,len(labels)+1),labels)
    for patch in artists['boxes']:
        color = series_style('context','main')['color']
        patch.set(facecolor=__import__('matplotlib').colors.to_rgba(color,.12),edgecolor=color)
    ax.grid(axis='y')
    return artists


def errorbars(ax, x, mean, errors, *, uncertainty, n):
    """Plot supplied uncertainties only; no estimation. Missing rows require missing errors."""
    if uncertainty not in ('SD','SEM','CI95'):
        raise ValueError('Specify reported uncertainty as SD, SEM or CI95')
    x, y = paired(x,mean)
    if np.any(np.diff(x) <= 0):
        raise ValueError('Errorbar x must be strictly increasing')
    e = vector(errors,'errors'); counts = vector(n,'n',False)
    if len(e) != len(y) or len(counts) != len(y):
        raise ValueError('Mean/error/n lengths differ')
    valid = np.isfinite(y)
    if np.any(np.isfinite(e) != valid) or np.any(e[valid] < 0):
        raise ValueError('Observed means need nonnegative errors; missing rows need missing errors')
    if np.any(counts < 2) or np.any(counts != np.floor(counts)):
        raise ValueError('n must contain integer repeat counts >= 2')
    artist = ax.errorbar(x,y,yerr=e,capsize=3,label=f'Mean ± {uncertainty}',
                         **series_style('context','main'))
    ax.grid(axis='y')
    return artist


def fit_inside_labels(fig):
    """Fit whole-word labels inside bars at the requested font size, or fail.

    Call after final layout/titles, before export. Never shrink text or split a
    word into a vertical stack of letters to make it fit.
    """
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for text in fig.findobj(mpl.text.Text):
        if text.get_gid() != 'bar-category-label':
            continue
        label = text._research_label
        patch_box = text._research_bar.get_window_extent(renderer)
        longest = max(map(len,label.split()))
        candidates = [label]
        candidates += [textwrap.fill(label,width=w,break_long_words=False,break_on_hyphens=False)
                       for w in range(len(label)-1,longest-1,-1)]
        fitted = False
        for candidate in dict.fromkeys(candidates):
            text.set_text(candidate)
            box = text.get_window_extent(renderer)
            if (box.x0 >= patch_box.x0+1 and box.x1 <= patch_box.x1-1
                    and box.y0 >= patch_box.y0+1 and box.y1 <= patch_box.y1-1):
                fitted = True
                break
        if not fitted:
            raise ValueError(f'Bar label does not fit at requested font size: {label!r}; shorten label or change layout')
    fig.canvas.draw()


def panel_caption(ax,text,fontsize=None):
    """Place subfigure identifier and caption beneath the axis labels."""
    size=fontsize or mpl.rcParams['font.size']
    caption=ax.annotate(text,xy=(.5,0),xycoords='axes fraction',
                        xytext=(0,-size*4.1),textcoords='offset points',
                        ha='center',va='top',fontsize=size,clip_on=False)
    caption.set_gid('panel-caption')
    return caption
