"""Plotly chart styling for AgriLink."""
from __future__ import annotations

import plotly.graph_objects as go

ACCENT = "#5EBE97"
ACCENT_SOFT = "rgba(94,190,151,0.16)"
NEUTRAL_SERIES = "#2E7D5B"
GRID = "rgba(214,247,232,0.10)"
AXIS = "rgba(214,247,232,0.68)"
TEXT = "#D6F7E8"
SURFACE = "rgba(0,0,0,0)"
HOVER_BG = "#0E3B2E"
FONT = "Inter, ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif"
MONO = "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

POSITIVE = "#5EBE97"
NEGATIVE = "#2E7D5B"
WARNING = "#5EBE97"

CATEGORICAL = [ACCENT, "#2E7D5B", "#D6F7E8", "#174D38", "#5EBE97", "#2E7D5B"]


_AXIS = dict(
    gridcolor=GRID,
    zerolinecolor=GRID,
    linecolor=GRID,
    tickfont=dict(family=MONO, size=11, color=AXIS),
    title_font=dict(size=11, color=AXIS),
    ticks="outside",
    ticklen=4,
    showgrid=True,
    automargin=True,
)


def style(fig, *, height=320, showlegend=False, title=None, y_title=None, x_title=None,
          hovermode="x unified", margin=None):
    """Apply the shared layout to a plotly figure in place and return it."""
    m = margin or dict(l=8, r=8, t=36 if title else 12, b=8)
    fig.update_layout(
        template=None,
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(family=FONT, size=12, color=TEXT),
        title=dict(text=title or "", font=dict(family=FONT, size=13, color=TEXT), x=0, xanchor="left", pad=dict(b=8)),
        height=height,
        margin=m,
        showlegend=showlegend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=11, color=AXIS), bgcolor=SURFACE),
        hovermode=hovermode,
        hoverlabel=dict(bgcolor=HOVER_BG, bordercolor="rgba(94,190,151,0.36)", font=dict(family=FONT, size=12, color=TEXT)),
        xaxis_title=x_title,
        yaxis_title=y_title,
        colorway=CATEGORICAL,
        separators=",.",
    )
    fig.update_xaxes(**_AXIS)
    fig.update_yaxes(**_AXIS)
    return fig


def line_figure(x, y, *, name=None, height=320, y_title=None, x_title=None,
                accent=ACCENT, fill=False, title=None, secondary=None):
    """Single-series line chart with one accent. ``secondary`` adds a quiet comparison line."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x, y=y, mode="lines", name=name or "",
        line=dict(color=accent, width=2.2, shape="spline", smoothing=0.6),
        fill="tozeroy" if fill else None,
        fillcolor=ACCENT_SOFT if fill else None,
        hovertemplate="%{x}<br><b>%{y:,.2f}</b><extra></extra>",
    ))
    if secondary is not None:
        sx, sy, sname = secondary
        fig.add_trace(go.Scatter(
            x=sx, y=sy, mode="lines", name=sname,
            line=dict(color=NEUTRAL_SERIES, width=1.5, dash="dot"),
            hovertemplate="%{x}<br><b>%{y:,.2f}</b><extra></extra>",
        ))
    return style(fig, height=height, showlegend=secondary is not None, y_title=y_title, x_title=x_title, title=title)


def bar_figure(labels, values, *, height=320, y_title=None, x_title=None, title=None,
               accent=ACCENT, horizontal=False, accent_index=None, color_map=None):
    """Bar chart; one accent on the highlighted bar, neutral elsewhere."""
    if color_map is not None:
        marker = dict(color=color_map)
    else:
        colors = [NEUTRAL_SERIES] * len(values)
        if accent_index is not None and 0 <= accent_index < len(colors):
            colors[accent_index] = accent
        else:
            colors = [accent] * len(values) if accent_index is None else colors
        marker = dict(color=colors)
    if horizontal:
        fig = go.Figure(go.Bar(x=values, y=labels, orientation="h", marker=marker,
                               hovertemplate="%{y}<br><b>%{x:,.2f}</b><extra></extra>"))
    else:
        fig = go.Figure(go.Bar(x=labels, y=values, marker=marker,
                               hovertemplate="%{x}<br><b>%{y:,.2f}</b><extra></extra>"))
    fig = style(fig, height=height, y_title=y_title, x_title=x_title, title=title, hovermode="closest")
    fig.update_xaxes(showgrid=horizontal, gridcolor=GRID)
    fig.update_yaxes(showgrid=not horizontal, gridcolor=GRID)
    return fig


def progress_value(value, *, label=None, height=8):
    """Return value clamped 0..1 for a progress bar (kept for parity)."""
    return max(0.0, min(1.0, float(value)))
