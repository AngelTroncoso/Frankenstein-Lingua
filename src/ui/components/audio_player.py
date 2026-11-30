"""
Modern audio player component with animated waveform visualisation.

Uses the browser's native <audio> element wrapped in a custom dark UI,
injected via st.components.v1.html.
"""
from __future__ import annotations

import base64

import streamlit as st
import streamlit.components.v1 as components


_WAVEFORM_BARS = 32  # number of animated bars in the visualiser


def _build_waveform_bars() -> str:
    """Return HTML for animated waveform bars."""
    bars = ""
    for i in range(_WAVEFORM_BARS):
        height = 20 + (i % 7) * 8  # vary heights for organic look
        dur = 0.6 + (i % 5) * 0.12
        delay = (i % _WAVEFORM_BARS) * 0.04
        bars += (
            f'<div class="bar" style="'
            f"height:{height}px;"
            f"--dur:{dur:.2f}s;"
            f"animation-delay:{delay:.2f}s;"
            f'"></div>'
        )
    return bars


def render_audio_player(
    audio_data: bytes | None = None,
    audio_path: str | None = None,
    mime: str = "audio/wav",
    title: str = "Audio Bioacústico",
    height: int = 160,
) -> None:
    """Render a styled audio player with an animated waveform.

    Pass either *audio_data* (raw bytes) or *audio_path* (file path on disk).
    If neither is provided, renders a placeholder UI.
    """
    src = ""
    if audio_data is not None:
        b64 = base64.b64encode(audio_data).decode()
        src = f"data:{mime};base64,{b64}"
    elif audio_path is not None:
        try:
            with open(audio_path, "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode()
            src = f"data:{mime};base64,{b64}"
        except FileNotFoundError:
            st.warning(f"Archivo de audio no encontrado: {audio_path}")
            return

    audio_element = (
        f'<audio id="fl-audio" src="{src}" preload="metadata"></audio>'
        if src
        else '<audio id="fl-audio" preload="none"></audio>'
    )

    waveform_bars = _build_waveform_bars()

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{
        background: rgba(14,22,40,0.0);
        font-family: 'Space Grotesk', sans-serif;
        color: #e2e8f0;
      }}
      .player-wrap {{
        background: rgba(14,22,40,0.75);
        border: 1px solid rgba(0,242,254,0.25);
        border-radius: 14px;
        padding: 1rem 1.25rem;
        backdrop-filter: blur(14px);
      }}
      .player-title {{
        font-size: 0.78rem;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.7px;
        margin-bottom: 0.6rem;
      }}
      .waveform-bars {{
        display: flex;
        align-items: center;
        gap: 3px;
        height: 44px;
        margin-bottom: 0.75rem;
      }}
      .waveform-bars .bar {{
        width: 3px;
        background: #00f2fe;
        border-radius: 2px;
        opacity: 0.75;
        transform-origin: center;
        animation: wave-bounce var(--dur, 0.8s) ease-in-out infinite alternate;
      }}
      .waveform-bars.paused .bar {{ animation-play-state: paused; opacity: 0.35; }}
      @keyframes wave-bounce {{
        0%   {{ transform: scaleY(0.2); }}
        100% {{ transform: scaleY(1.0); }}
      }}
      .controls {{
        display: flex;
        align-items: center;
        gap: 0.75rem;
      }}
      .btn-play {{
        width: 40px; height: 40px;
        border-radius: 50%;
        background: linear-gradient(135deg, #00f2fe, #4facfe);
        border: none;
        cursor: pointer;
        display: flex; align-items: center; justify-content: center;
        box-shadow: 0 4px 14px rgba(0,242,254,0.4);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
        flex-shrink: 0;
      }}
      .btn-play:hover {{ transform: scale(1.08); box-shadow: 0 6px 22px rgba(0,242,254,0.6); }}
      .btn-play svg {{ fill: #040914; }}
      .time-label {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        color: #64748b;
        white-space: nowrap;
      }}
      .progress-wrap {{
        flex: 1;
        height: 4px;
        background: rgba(255,255,255,0.1);
        border-radius: 2px;
        cursor: pointer;
        position: relative;
      }}
      .progress-fill {{
        height: 100%;
        background: linear-gradient(90deg, #00f2fe, #4facfe);
        border-radius: 2px;
        width: 0%;
        transition: width 0.1s linear;
      }}
      .no-src {{ color: #64748b; font-size: 0.82rem; text-align: center; padding: 0.5rem 0; }}
    </style>
    </head>
    <body>
    {audio_element}
    <div class="player-wrap">
      <div class="player-title">🎵 {title}</div>
      <div class="waveform-bars paused" id="waveform">
        {waveform_bars}
      </div>
      {'<div class="no-src">No hay fuente de audio — reproduce desde la API de análisis</div>' if not src else ''}
      <div class="controls">
        <button class="btn-play" id="btn-play" onclick="togglePlay()" {'disabled' if not src else ''}>
          <svg id="play-icon" viewBox="0 0 24 24" width="18" height="18">
            <path d="M8 5v14l11-7z"/>
          </svg>
        </button>
        <span class="time-label" id="current-time">0:00</span>
        <div class="progress-wrap" id="progress-wrap" onclick="seek(event)">
          <div class="progress-fill" id="progress-fill"></div>
        </div>
        <span class="time-label" id="total-time">0:00</span>
      </div>
    </div>
    <script>
      const audio = document.getElementById('fl-audio');
      const waveform = document.getElementById('waveform');
      const playIcon = document.getElementById('play-icon');
      const currentTimeEl = document.getElementById('current-time');
      const totalTimeEl = document.getElementById('total-time');
      const progressFill = document.getElementById('progress-fill');

      function fmt(s) {{
        const m = Math.floor(s / 60);
        const sec = Math.floor(s % 60).toString().padStart(2, '0');
        return m + ':' + sec;
      }}

      audio.addEventListener('loadedmetadata', () => {{
        totalTimeEl.textContent = fmt(audio.duration);
      }});

      audio.addEventListener('timeupdate', () => {{
        currentTimeEl.textContent = fmt(audio.currentTime);
        if (audio.duration) {{
          progressFill.style.width = (audio.currentTime / audio.duration * 100) + '%';
        }}
      }});

      audio.addEventListener('ended', () => {{
        waveform.classList.add('paused');
        playIcon.innerHTML = '<path d="M8 5v14l11-7z"/>';
      }});

      function togglePlay() {{
        if (audio.paused) {{
          audio.play();
          waveform.classList.remove('paused');
          playIcon.innerHTML = '<path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>';
        }} else {{
          audio.pause();
          waveform.classList.add('paused');
          playIcon.innerHTML = '<path d="M8 5v14l11-7z"/>';
        }}
      }}

      function seek(e) {{
        const rect = document.getElementById('progress-wrap').getBoundingClientRect();
        const ratio = (e.clientX - rect.left) / rect.width;
        if (audio.duration) audio.currentTime = ratio * audio.duration;
      }}
    </script>
    </body>
    </html>
    """
    components.html(html, height=height, scrolling=False)
