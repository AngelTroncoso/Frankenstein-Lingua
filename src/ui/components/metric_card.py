"""
Metric card component with glassmorphism styling and animated entry.
"""
from __future__ import annotations

import streamlit as st


def render_metric_card(
    value: str | int | float,
    label: str,
    unit: str = "",
    delta: float | None = None,
    delta_label: str = "",
    color: str = "#00f2fe",
    key: str | None = None,
) -> None:
    """Render a single animated metric card.

    Args:
        value:       Main value to display (large, monospace).
        label:       Card title shown below the value.
        unit:        Optional unit string (e.g. "Hz", "%", "dB").
        delta:       Optional percentage change. Positive is green, negative red.
        delta_label: Short description of the delta (e.g. "vs baseline").
        color:       CSS color for the value text. Defaults to cyan.
        key:         Optional unique key for Streamlit re-renders.
    """
    delta_html = ""
    if delta is not None:
        sign = "+" if delta >= 0 else ""
        cls = "positive" if delta >= 0 else "negative"
        arrow = "▲" if delta >= 0 else "▼"
        delta_html = (
            f'<div class="metric-delta {cls}">'
            f"{arrow} {sign}{delta:.1f}%"
            f"{'&nbsp;' + delta_label if delta_label else ''}"
            f"</div>"
        )

    unit_html = f'<div class="metric-unit">{unit}</div>' if unit else ""

    animation_delay = ""
    if key:
        # Stagger cards by extracting trailing digit from key
        import hashlib
        idx = int(hashlib.md5(key.encode()).hexdigest(), 16) % 6
        animation_delay = f"animation-delay: {idx * 0.07:.2f}s;"

    st.markdown(
        f"""
        <div class="metric-card" style="{animation_delay}">
          <div class="metric-value" style="color: {color};">{value}</div>
          {unit_html}
          <div class="metric-label">{label}</div>
          {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metrics_grid(metrics: list[dict], columns: int = 4) -> None:
    """Render multiple metric cards in a responsive grid.

    Each dict in *metrics* may contain:
      - value (required)
      - label (required)
      - unit, delta, delta_label, color (all optional)
    """
    cols = st.columns(columns)
    for i, metric in enumerate(metrics):
        with cols[i % columns]:
            render_metric_card(
                value=metric["value"],
                label=metric["label"],
                unit=metric.get("unit", ""),
                delta=metric.get("delta"),
                delta_label=metric.get("delta_label", ""),
                color=metric.get("color", "#00f2fe"),
                key=f"metric_{i}_{metric['label']}",
            )
