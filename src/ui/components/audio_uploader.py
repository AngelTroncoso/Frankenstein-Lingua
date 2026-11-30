"""
Audio uploader component with drag-and-drop visual feedback.

Renders a styled upload zone and returns the uploaded file via
Streamlit's native file_uploader widget.
"""
from __future__ import annotations

import streamlit as st


_SUPPORTED_FORMATS = ["wav", "mp3", "flac", "ogg", "m4a"]
_MAX_MB = 50


def render_audio_uploader(
    label: str = "Carga tu archivo de audio",
    key: str = "audio_uploader",
) -> "st.runtime.uploaded_file_manager.UploadedFile | None":
    """Render a modern drag-and-drop audio upload zone.

    Returns the uploaded file object or None if no file has been uploaded.
    """
    # Visual drag-and-drop zone (decorative HTML; actual upload below)
    st.markdown(
        """
        <div class="upload-zone" id="upload-zone">
          <span class="upload-icon">🎵</span>
          <div class="upload-title">Arrastra tu audio aquí</div>
          <div class="upload-hint">WAV · MP3 · FLAC · OGG · M4A &nbsp;|&nbsp; Máx. 50 MB</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded = st.file_uploader(
        label,
        type=_SUPPORTED_FORMATS,
        key=key,
        label_visibility="collapsed",
        help=f"Formatos soportados: {', '.join(f.upper() for f in _SUPPORTED_FORMATS)}. "
             f"Tamaño máximo: {_MAX_MB} MB.",
    )

    if uploaded is not None:
        size_mb = len(uploaded.getvalue()) / (1024 * 1024)
        file_type = uploaded.type or "audio/unknown"

        if size_mb > _MAX_MB:
            st.markdown(
                f"""
                <div style="
                  background: rgba(239,68,68,0.12);
                  border: 1px solid rgba(239,68,68,0.4);
                  border-radius: 10px;
                  padding: 0.75rem 1rem;
                  color: #fca5a5;
                  font-size: 0.85rem;
                  margin-top: 0.5rem;
                ">
                  ⚠️ Archivo demasiado grande ({size_mb:.1f} MB). Límite: {_MAX_MB} MB.
                </div>
                """,
                unsafe_allow_html=True,
            )
            return None

        # Success preview card
        st.markdown(
            f"""
            <div style="
              background: rgba(0,242,254,0.07);
              border: 1px solid rgba(0,242,254,0.35);
              border-radius: 12px;
              padding: 0.9rem 1.1rem;
              margin-top: 0.6rem;
              display: flex;
              align-items: center;
              gap: 0.75rem;
            ">
              <span style="font-size:1.6rem;">🎧</span>
              <div>
                <div style="font-weight:600;color:#e2e8f0;font-size:0.9rem;">
                  {uploaded.name}
                </div>
                <div style="color:#64748b;font-size:0.76rem;margin-top:2px;">
                  {file_type} &nbsp;·&nbsp; {size_mb:.2f} MB
                </div>
              </div>
              <span style="margin-left:auto;color:#22c55e;font-size:1.2rem;">✓</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Animated progress bar shown while processing is expected
        if st.session_state.get(f"{key}_processing", False):
            st.markdown(
                """
                <div class="progress-bar-wrapper">
                  <div class="progress-bar-fill"></div>
                </div>
                <div style="color:#64748b;font-size:0.75rem;margin-top:4px;text-align:center;">
                  Procesando audio…
                </div>
                """,
                unsafe_allow_html=True,
            )

    return uploaded
