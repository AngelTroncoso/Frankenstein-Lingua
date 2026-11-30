"""
Main layout helpers for Frankenstein Lingua.

inject_global_styles()  – inject the design system CSS into Streamlit.
render_header()         – hero header with logo and status badge.
render_sidebar()        – modern collapsible sidebar.
render_footer()         – footer with credits.
"""
from __future__ import annotations

from pathlib import Path

import streamlit as st

_CSS_PATH = Path(__file__).parent.parent / "styles" / "global.css"


def _load_css() -> str:
    """Read the global CSS file; fall back to empty string if not found."""
    try:
        return _CSS_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def inject_global_styles() -> None:
    """Inject the global design-system CSS and Google Fonts into Streamlit."""
    css = _load_css()
    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True,
    )


def render_header(
    provider: str = "demo",
    show_image: bool = True,
) -> None:
    """Render the application hero header.

    Args:
        provider:   Current LLM provider (used to show status badge).
        show_image: Whether to render the hero SVG image.
    """
    hero_img_path = Path(__file__).parent.parent.parent.parent / "assets" / "ecosistema.svg"

    with st.container(border=True):
        col_title, col_img = st.columns([1.6, 1])

        with col_title:
            st.markdown(
                '<span class="bio-badge">UNIVERSAL BIOACOUSTIC AGENT</span>'
                '<span class="bio-badge">COGNICIÓN COMPARADA</span>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<h1 class="hero-title">⚡ Frankenstein Lingua</h1>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<p class="hero-subtitle">'
                "Decodificación bioacústica y síntesis comunicativa entre las especies más cercanas "
                "al lenguaje: <b>Cetáceos, Primates, Córvidos y Elefantes</b>."
                "</p>",
                unsafe_allow_html=True,
            )

            if provider == "demo":
                st.warning(
                    "Modo Demo Científico · Síntesis y análisis bioacústico con datos curados.",
                    icon=":material/science:",
                )
            else:
                st.success(
                    f"Motor IA Conectado: {provider.upper()}",
                    icon=":material/check_circle:",
                )

        with col_img:
            if show_image and hero_img_path.exists():
                st.image(str(hero_img_path), caption="Protocolos de comunicación avanzada", width=320)
            else:
                st.markdown(
                    """
                    <div style="
                      text-align:center;
                      font-size:5rem;
                      padding:1rem 0;
                      filter: drop-shadow(0 0 18px rgba(0,242,254,0.4));
                    ">🧬</div>
                    """,
                    unsafe_allow_html=True,
                )


def render_sidebar(provider: str = "demo") -> None:
    """Render the modern sidebar with species info and system status."""
    with st.sidebar:
        st.markdown(
            """
            <div style="text-align:center;padding:0.5rem 0 1rem;">
              <div style="font-size:2.2rem;filter:drop-shadow(0 0 12px rgba(0,242,254,0.5));">⚡</div>
              <div style="font-weight:700;font-size:1.1rem;color:#00f2fe;">Frankenstein Lingua</div>
              <div style="font-size:0.72rem;color:#64748b;letter-spacing:0.5px;">
                BIOACOUSTIC AI PLATFORM
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        st.subheader("🌊 Especies en Estudio")
        st.markdown(
            "- 🐋 **Cetáceos:** Cachalote, Delfín, Orca\n"
            "- 🦧 **Primates:** Chimpancé, Bonobo, Vervet\n"
            "- 🐦 **Aves:** Cuervo, Loro Gris, Carbonero\n"
            "- 🐘 **Elefantes:** Rumbles infrasónicos"
        )

        st.divider()

        st.subheader("🔬 Motor de Inferencia")
        badge_color = "#22c55e" if provider != "demo" else "#f59e0b"
        st.markdown(
            f"""
            <div style="
              background: rgba(255,255,255,0.05);
              border: 1px solid rgba(255,255,255,0.1);
              border-radius: 8px;
              padding: 0.6rem 0.8rem;
              font-size: 0.82rem;
            ">
              <span style="color:{badge_color};font-weight:700;">●</span>
              &nbsp; <b>Modo:</b> <code style="color:#00f2fe;">{provider.upper()}</code>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if provider == "demo":
            st.caption("Configura `OPENAI_API_KEY` o `MISTRAL_API_KEY` en `.env` para LLM en tiempo real.")

        st.divider()

        # Knowledge base stats
        try:
            import sys
            from pathlib import Path as _P

            root = _P(__file__).parent.parent.parent.parent
            if str(root) not in sys.path:
                sys.path.insert(0, str(root))
            from agent.tools import cargar_patrones  # type: ignore[import]

            num = len(cargar_patrones())
            st.markdown(
                f"""
                <div style="
                  background: rgba(0,242,254,0.07);
                  border: 1px solid rgba(0,242,254,0.2);
                  border-radius: 8px;
                  padding: 0.6rem 0.8rem;
                  font-size: 0.82rem;
                  color: #94a3b8;
                ">
                  ✓ <b style="color:#00f2fe;">{num}</b> patrones bioacústicos validados
                </div>
                """,
                unsafe_allow_html=True,
            )
        except Exception:
            pass

        st.divider()

        with st.expander("ℹ️ Acerca del Proyecto"):
            st.write(
                "Inspirado en Project CETI e investigaciones de *Nature* sobre "
                "sintaxis animal, codas de cachalotes y etiquetas nominales en elefantes."
            )
            st.caption("Versión 2.0.0 · Hackathon Edition · Branch: hackathon-upgrade-2024")


def render_footer() -> None:
    """Render the application footer."""
    st.markdown(
        """
        <div class="app-footer">
          ⚡ <b>Frankenstein Lingua</b> · Bioacoustic AI Platform ·
          <a href="https://github.com/AngelTroncoso/Frankenstein-Lingua" target="_blank">GitHub</a>
          &nbsp;·&nbsp;
          Hackathon Edition 2024 · Built with Streamlit &amp; LangGraph
        </div>
        """,
        unsafe_allow_html=True,
    )
