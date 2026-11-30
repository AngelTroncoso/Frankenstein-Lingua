"""
Interactive spectrogram viewer using Plotly heatmap with viridis colormap.

Renders either real spectrogram data (numpy array) or synthetic demo data.
"""
from __future__ import annotations

import math
import random

import streamlit as st


def _synthetic_spectrogram(
    species: str = "delfin",
    n_freq: int = 64,
    n_time: int = 128,
) -> tuple[list[float], list[float], list[list[float]]]:
    """Generate synthetic spectrogram data for demo mode.

    Returns (freqs_khz, times_s, z_matrix) suitable for a heatmap.
    """
    # Frequency range per species
    ranges = {
        "cachalote":          (0.1,  25.0),
        "delfin":             (0.5, 150.0),
        "orca":               (0.5,  25.0),
        "chimpance":          (0.1,   8.0),
        "bonobo":             (0.1,   8.0),
        "elefante_africano":  (0.01,  2.0),
        "elefante_asiatico":  (0.01,  2.0),
        "cuervo":             (0.3,   8.0),
        "loro_gris":          (0.3,   8.0),
        "carbonero":          (2.0,  10.0),
    }
    f_min, f_max = ranges.get(species, (0.1, 10.0))
    freqs = [f_min + (f_max - f_min) * i / (n_freq - 1) for i in range(n_freq)]
    times = [i * 0.05 for i in range(n_time)]

    rng = random.Random(hash(species) & 0xFFFFFFFF)

    # Noise floor
    z = [[rng.uniform(-40, -30) for _ in range(n_time)] for _ in range(n_freq)]

    # Add a few harmonic ridges
    harmonics = 3
    f_fund_idx = n_freq // 4
    for h in range(1, harmonics + 1):
        fi = min(f_fund_idx * h, n_freq - 1)
        amplitude = 15 - h * 4
        for ti in range(n_time):
            t = times[ti]
            envelope = math.exp(-((t - n_time * 0.025) ** 2) / 2.5)
            noise = rng.uniform(-3, 3)
            z[fi][ti] += amplitude * envelope + noise
            if fi + 1 < n_freq:
                z[fi + 1][ti] += amplitude * 0.5 * envelope

    return freqs, times, z


def render_spectrogram_viewer(
    z: "list[list[float]] | None" = None,
    freqs: "list[float] | None" = None,
    times: "list[float] | None" = None,
    species: str = "delfin",
    title: str | None = None,
    height: int = 380,
    key: str = "spectrogram",
) -> None:
    """Render an interactive Plotly heatmap spectrogram.

    If *z*, *freqs*, and *times* are not provided, generates synthetic demo data
    for the given *species*.

    Args:
        z:       2D matrix [freq × time] of power values in dB.
        freqs:   List of frequency bin centres in kHz.
        times:   List of time bin centres in seconds.
        species: Species key used to generate synthetic data when z is None.
        title:   Chart title. Defaults to "Espectrograma — <species>".
        height:  Chart height in pixels.
        key:     Unique Streamlit key to avoid duplicate element warnings.
    """
    try:
        import plotly.graph_objects as go
    except ImportError:
        st.warning("Plotly no está instalado. Instala con: `pip install plotly`")
        return

    if z is None or freqs is None or times is None:
        freqs, times, z = _synthetic_spectrogram(species)

    chart_title = title or f"Espectrograma — {species.replace('_', ' ').title()}"

    # Annotate top-3 peak frequencies
    # Flatten to find peak positions
    peak_annotations = []
    flat_max = -999.0
    peak_fi, peak_ti = 0, 0
    for fi, row in enumerate(z):
        for ti, val in enumerate(row):
            if val > flat_max:
                flat_max = val
                peak_fi, peak_ti = fi, ti

    if freqs and times:
        peak_annotations.append(
            dict(
                x=times[peak_ti],
                y=freqs[peak_fi],
                text=f"Peak {freqs[peak_fi]:.2f} kHz",
                showarrow=True,
                arrowhead=2,
                arrowcolor="#00f2fe",
                font=dict(color="#00f2fe", size=11, family="JetBrains Mono"),
                bgcolor="rgba(14,22,40,0.75)",
                bordercolor="#00f2fe",
                borderwidth=1,
            )
        )

    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            x=times,
            y=freqs,
            colorscale="Viridis",
            colorbar=dict(
                title=dict(text="dB", font=dict(color="#94a3b8", size=11)),
                tickfont=dict(color="#94a3b8", size=10),
                bgcolor="rgba(0,0,0,0)",
                bordercolor="rgba(0,242,254,0.2)",
            ),
            hovertemplate="Time: %{x:.2f}s<br>Freq: %{y:.2f} kHz<br>Power: %{z:.1f} dB<extra></extra>",
        )
    )

    fig.update_layout(
        title=dict(
            text=chart_title,
            font=dict(color="#e2e8f0", size=14, family="Space Grotesk"),
            x=0.0,
        ),
        paper_bgcolor="rgba(14,22,40,0.0)",
        plot_bgcolor="rgba(9,15,28,0.85)",
        xaxis=dict(
            title="Tiempo (s)",
            color="#64748b",
            gridcolor="rgba(255,255,255,0.05)",
            zerolinecolor="rgba(255,255,255,0.1)",
        ),
        yaxis=dict(
            title="Frecuencia (kHz)",
            color="#64748b",
            gridcolor="rgba(255,255,255,0.05)",
            zerolinecolor="rgba(255,255,255,0.1)",
        ),
        margin=dict(l=60, r=20, t=50, b=50),
        annotations=peak_annotations,
        dragmode="zoom",
        height=height,
    )

    fig.update_xaxes(
        showgrid=True,
        gridwidth=1,
        tickfont=dict(color="#64748b", size=10),
    )
    fig.update_yaxes(
        showgrid=True,
        gridwidth=1,
        tickfont=dict(color="#64748b", size=10),
    )

    st.plotly_chart(fig, use_container_width=True, key=key)
