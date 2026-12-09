"""Reusable defaults. Caller selects chart type, labels and honest axis scales."""
from pathlib import Path
import math
from contextlib import contextmanager
from contextvars import ContextVar
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

COLORS = ("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#222222")
MARKERS = ("o", "s", "^", "D", "v", "P")

# Approximate gallery-inspired colors; not sampled/exact source colors.
_PROFILES = {
    "training": (
        ("#244F87", "-", "o", True),
        ("#7B60A8", "--", "s", True),
        ("#8D8D8D", "--", "o", False),
    ),
    "comparison": (
        ("#244F87", "-", "o", True),
        ("#7B60A8", "--", "s", True),
        ("#8D8D8D", ":", "^", True),
    ),
    "context": (
        ("#AD203B", "-", "o", False),
        ("#EDAF32", "--", "s", True),
        ("#8D8D8D", ":", "^", True),
    ),
}


# Role order: main method, close comparator, background reference.
PALETTES = {
    'A_gvc': {'title': 'A · GVC (default)', 'colors': ('#FE4A04','#0D00B2','#5C5A5A'), 'cmap':'gvc_orange'},
    'B_navy_purple': {'title': 'B · Navy & purple', 'colors': ('#244F87','#8462AE','#888888'), 'cmap':'Blues'},
    'C_teal_orange': {'title': 'C · Teal & orange', 'colors': ('#007F78','#D77727','#888888'), 'cmap':'viridis'},
    'D_violet_cyan': {'title': 'D · Violet & cyan', 'colors': ('#7045A0','#239CAF','#888888'), 'cmap':'PuBuGn'},
}
DEFAULT_PALETTE='A_gvc'
GVC_INK='#2F2F41'
# Brand orange is exact; light/dark stops are derived for a sequential heatmap.
if 'gvc_orange' not in matplotlib.colormaps:
    matplotlib.colormaps.register(matplotlib.colors.LinearSegmentedColormap.from_list(
        'gvc_orange',['#FFF3EC','#FE4A04','#7A2500']))
_ACTIVE_PALETTE = ContextVar('research_figure_palette', default=None)


@contextmanager
def palette_context(name):
    """Scoped palette selection; restored even after an exception or nested use."""
    if name not in PALETTES:
        raise ValueError('Unknown palette')
    token = _ACTIVE_PALETTE.set(name)
    try:
        with plt.rc_context({'axes.prop_cycle': plt.cycler(color=PALETTES[name]['colors'])}):
            yield
    finally:
        _ACTIVE_PALETTE.reset(token)


def palette_cmap():
    name = _ACTIVE_PALETTE.get() or DEFAULT_PALETTE
    return PALETTES[name]['cmap']


def series_style(profile="training", role="main"):
    """Return a fresh Axes.plot kwargs dict. Caller defines experimental meaning."""
    roles = ("main", "secondary", "reference")
    if profile not in _PROFILES or role not in roles:
        raise ValueError("Unknown profile or series role")
    color, linestyle, marker, filled = _PROFILES[profile][roles.index(role)]
    active = _ACTIVE_PALETTE.get() or DEFAULT_PALETTE
    if active:
        color = PALETTES[active]['colors'][roles.index(role)]
    return dict(color=color, linestyle=linestyle, marker=marker,
                markerfacecolor=color if filled else "white",
                markeredgecolor=color, markeredgewidth=1.1,
                linewidth=1.8 if role == "main" else 1.4,
                markersize=5 if role == "main" else 4)


def contrast_text_color(background):
    """Choose black/white by linear-light contrast, including brand-orange bars."""
    rgb=matplotlib.colors.to_rgb(background)
    linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    luminance=sum(c*w for c,w in zip(linear,(.2126,.7152,.0722)))
    return '#FFFFFF' if 1.05/(luminance+.05) >= (luminance+.05)/.05 else '#000000'


def apply_style(font_size=11):
    """Point sizes at exported canvas size, before manuscript scaling."""
    if not math.isfinite(font_size) or font_size <= 0:
        raise ValueError("font_size must be finite and positive")
    plt.rcParams.update({
        "font.family": "sans-serif",
        "axes.prop_cycle": plt.cycler(color=PALETTES[_ACTIVE_PALETTE.get() or DEFAULT_PALETTE]["colors"]),
        "text.color": GVC_INK,
        "axes.labelcolor": GVC_INK,
        "axes.edgecolor": GVC_INK,
        "xtick.color": GVC_INK,
        "ytick.color": GVC_INK,
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": font_size,
        "axes.labelsize": font_size,
        "axes.titlesize": font_size,
        "xtick.labelsize": font_size,
        "ytick.labelsize": font_size,
        "legend.fontsize": font_size,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.7,
        "lines.linewidth": 1.4,
        "lines.markersize": 4,
        "grid.linewidth": 0.5,
        "grid.alpha": 0.22,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    })


def canvas(width_in=3.35, height_in=None, **kwargs):
    """Override defaults with measured manuscript dimensions."""
    height_in = width_in if height_in is None else height_in
    if not all(math.isfinite(v) and v > 0 for v in (width_in, height_in)):
        raise ValueError("Figure dimensions must be finite and positive")
    return plt.subplots(figsize=(width_in, height_in), layout="constrained", **kwargs)


def export(fig, stem, dpi=300, pad_in=.035, keep_height=None):
    """Tight-crop at the requested physical size without scaling fonts.

    The original figure width/height are the final exported dimensions, except
    fixed-aspect-only matrices retain natural tight height. Fit the
    internal canvas until its measured tight bbox (including small padding) has
    those dimensions, then save that bbox. Restores caller canvas on exit.
    """
    if not math.isfinite(dpi) or dpi <= 0:
        raise ValueError("dpi must be finite and positive")
    if not math.isfinite(pad_in) or pad_in < 0:
        raise ValueError("pad_in must be finite and nonnegative")
    import numpy as np
    from matplotlib.transforms import Bbox
    target = np.array(fig.get_size_inches(), dtype=float)
    if np.any(target <= 2*pad_in):
        raise ValueError("Requested dimensions are smaller than tight padding")
    original = target.copy()
    if keep_height is None:
        data_axes=[ax for ax in fig.axes if ax.has_data() and ax.get_label()!='<colorbar>']
        # A single equal-aspect matrix has a width-determined height. Forcing
        # both tight dimensions can be mathematically incompatible with labels.
        keep_height=not (bool(data_axes) and all(bool(ax.images) and ax.get_aspect()!='auto' for ax in data_axes))
    stem = Path(stem)
    paths = []

    def measure(size):
        if np.any(size <= .1) or not np.isfinite(size).all():
            raise ValueError("Tight size cannot accommodate contents at the requested font size")
        fig.set_size_inches(size, forward=False)
        fig.canvas.draw()
        if hasattr(fig,'_research_reflow'):
            fig._research_reflow()
            fig.canvas.draw()
        box = fig.get_tightbbox(fig.canvas.get_renderer()).padded(pad_in)
        return np.array([box.width,box.height]), box

    try:
        size = original.copy()
        for iteration in range(8):
            measured, box = measure(size)
            residual = target-measured
            if (np.max(np.abs(residual)) if keep_height else abs(residual[0])) < 2e-5:
                break
            if not keep_height:
                enlarged,_=measure(size*1.02)
                slope=(enlarged[0]-measured[0])/.02
                if abs(slope)<1e-8:
                    raise ValueError('Tight width cannot be adjusted with fixed-aspect content')
                size *= 1+float(np.clip(residual[0]/slope,-.35,.5))
                continue
            # Finite differences handle both manual axes and constrained layout.
            dx,_=measure(size+np.array([.05,0.]))
            dy,_=measure(size+np.array([0.,.05]))
            jac=np.column_stack([(dx-measured)/.05,(dy-measured)/.05])
            try:step=np.linalg.solve(jac,residual)
            except np.linalg.LinAlgError as exc:
                raise ValueError("Tight figure dimensions are not independently adjustable") from exc
            size += np.clip(step,-size*.4,size*.4)
        else:
            raise ValueError("Could not fit tight bbox to requested dimensions; adjust figure layout")
        # Correct only floating-point residue; no affine scaling of any artist.
        crop=Bbox.from_bounds(box.x0,box.y0,float(target[0]),
                              float(target[1]) if keep_height else box.height)
        stem.parent.mkdir(parents=True, exist_ok=True)
        for extension in ("png","pdf","svg"):
            path=stem.with_suffix('.'+extension)
            with plt.rc_context({'savefig.bbox':None,'pdf.fonttype':42,'svg.fonttype':'none'}):
                fig.savefig(path,dpi=dpi,bbox_inches=crop,pad_inches=0)
            paths.append(path)
        return paths
    finally:
        fig.set_size_inches(original, forward=False)
        fig.canvas.draw()
        if hasattr(fig,'_research_reflow'):
            fig._research_reflow()
            fig.canvas.draw()
