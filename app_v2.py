"""
Frankenstein Lingua v2 – Modern Glassmorphism UI
Hackathon Edition 2024

Run with:
    streamlit run app_v2.py
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

# ── Path setup (allow running from repo root) ─────────────────────────────
import sys

_ROOT = Path(__file__).parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

# ── Load env ──────────────────────────────────────────────────────────────
load_dotenv()

# ── Streamlit page config (must be first st call) ─────────────────────────
st.set_page_config(
    page_title="Frankenstein Lingua · Bioacoustic AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── UI system imports ──────────────────────────────────────────────────────
from src.ui.layouts.main_layout import (
    inject_global_styles,
    render_header,
    render_sidebar,
    render_footer,
)
from src.ui.components.audio_uploader import render_audio_uploader
from src.ui.components.species_selector import render_species_selector, SPECIES_DATA
from src.ui.components.metric_card import render_metrics_grid
from src.ui.components.audio_player import render_audio_player
from src.ui.components.spectrogram_viewer import render_spectrogram_viewer

# ── Business logic imports ─────────────────────────────────────────────────
from agent.frankenstein_agent import FrankensteinAgent  # type: ignore[import]
from agent.bioacoustics import (  # type: ignore[import]
    calcular_metricas_biolinguisticas,
    generar_sintetizador_audio_html,
    obtener_perfil_especie,
)

import pandas as pd
from datetime import datetime


# ═══════════════════════════════════════════════════════════════════════════
# Session initialisation
# ═══════════════════════════════════════════════════════════════════════════


def _init_session() -> None:
    if "historial" not in st.session_state:
        st.session_state.historial = []

    if "agente" not in st.session_state:
        provider = os.getenv("LLM_PROVIDER", "demo")
        api_key = model = None

        if provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            model = os.getenv("OPENAI_MODEL")
        elif provider == "mistral":
            api_key = os.getenv("MISTRAL_API_KEY")
            model = os.getenv("MISTRAL_MODEL")

        if not api_key and provider != "demo":
            provider = "demo"

        st.session_state.agente = FrankensteinAgent(
            llm_provider=provider,
            api_key=api_key,
            model=model,
        )
        st.session_state.provider = provider


# ═══════════════════════════════════════════════════════════════════════════
# Shared result renderer
# ═══════════════════════════════════════════════════════════════════════════


def _render_result(resultado: dict, titulo: str = "Traducción") -> None:
    """Render analysis result with modern metric cards, player, spectrogram."""
    confianza: int = resultado["confianza"]
    especie: str = resultado["tipo_ser"]

    with st.container(border=True):
        st.subheader(titulo)
        col_tipo, col_conf = st.columns([3, 1])
        with col_tipo:
            st.caption("Especie / Familia identificada")
            st.markdown(f"### {especie.title()}")
        with col_conf:
            st.metric("Confianza científica", f"{confianza}%")
        st.progress(confianza / 100)
        st.markdown(resultado["traduccion"])

        # Bioacoustic console
        st.caption("CONSOLA BIOACÚSTICA NEURAL")
        components.html(generar_sintetizador_audio_html(especie), height=135)

    # Metrics dashboard
    with st.expander("📊 Espectrograma Dinámico y Métricas Cuantitativas", expanded=True):
        metricas = calcular_metricas_biolinguisticas(resultado["traduccion"], especie)

        metrics_data = [
            {"value": metricas["entropia_shannon"],    "label": "Entropía de Shannon",   "unit": "bits"},
            {"value": metricas["frecuencia_pico"],     "label": "Frecuencia Pico",        "unit": "kHz"},
            {"value": f"{metricas['indice_sintaxis']}%", "label": "Complejidad Sintáctica", "unit": ""},
            {"value": metricas["rango_frecuencia"],    "label": "Canal de Transmisión",   "unit": ""},
        ]
        render_metrics_grid(metrics_data, columns=4)

        st.divider()

        col_spec, col_player = st.columns([2, 1])
        with col_spec:
            st.caption("Espectrograma de la señal (modo demo con datos sintéticos):")
            render_spectrogram_viewer(species=especie.lower().replace(" ", "_"), key=f"spec_{especie}")

        with col_player:
            st.caption("Reproductor de audio:")
            render_audio_player(title=f"Audio {especie.title()}")

    if resultado.get("evidencia"):
        with st.expander("Consultar evidencia científica", icon=":material/science:"):
            for ev in resultado["evidencia"]:
                st.markdown(f"- {ev}")

    st.warning(resultado["disclaimer"], icon=":material/info:")

    st.session_state.historial.append(
        {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "tipo": especie,
            "confianza": confianza,
            "traduccion": resultado["traduccion"],
        }
    )


# ═══════════════════════════════════════════════════════════════════════════
# Tab: Traducción Bioacústica
# ═══════════════════════════════════════════════════════════════════════════


def _tab_traduccion() -> None:
    st.header("Traducción e Interpretación Bioacústica", icon=":material/biotech:")
    st.write(
        "Describe una señal comunicativa observada en animales con alta capacidad cognitiva."
    )

    # Modern audio upload
    with st.container(border=True):
        st.markdown("#### 🎵 Audio (opcional)")
        audio_file = render_audio_uploader(key="traduccion_audio")

    with st.container(border=True):
        with st.form("traduccion_simple"):
            observacion = st.text_area(
                "Señal o conducta observada",
                placeholder=(
                    "Ejemplo: Un cachalote emite una serie de clics rítmicos en patrón "
                    "1+1+3 con modulación coordinada ante miembros de su clan matrilíneo."
                ),
                height=120,
            )
            csv_file = st.file_uploader(
                "Datos bioacústicos o telemetría (CSV opcional)",
                type=["csv"],
                help="Añade un CSV con datos de frecuencia o tiempo.",
            )
            submitted = st.form_submit_button("⚡ Decodificar Señal Bioacústica", type="primary", use_container_width=True)

    if submitted:
        if not observacion.strip():
            st.error("Describe una observación antes de continuar.")
            return
        with st.spinner("Analizando la señal bioacústica…"):
            if csv_file:
                with tempfile.TemporaryDirectory() as tmp:
                    csv_path = Path(tmp) / "sensores.csv"
                    csv_path.write_bytes(csv_file.getvalue())
                    resultado = st.session_state.agente.traducir(observacion, str(csv_path))
            else:
                resultado = st.session_state.agente.traducir(observacion)

        if "error" in resultado:
            st.error(f"Error: {resultado['error']}")
        else:
            _render_result(resultado)


# ═══════════════════════════════════════════════════════════════════════════
# Tab: Router Inter-Especies
# ═══════════════════════════════════════════════════════════════════════════


def _tab_router() -> None:
    st.header("🔀 Router Inter-Especies (Animal A ↔ Animal B)", icon=":material/swap_calls:")
    st.write(
        "**Transposición neural y bioacústica directa:** convierte la señal de una especie "
        "emisora al canal bioacústico nativo de la especie receptora."
    )

    especies_disp = [
        "Cachalote (Codas rítmicas submarinas)",
        "Delfín (Silbidos firma ultrasónicos)",
        "Chimpancé (Pant-hoots y tamborileo sísmico)",
        "Bonobo (Peep-calls y lexigramas deícticos)",
        "Elefante (Rumbles infrasónicos terrestres)",
        "Cuervo (Señalamiento y llamadas moduladas)",
        "Loro Gris Africano (Categorización conceptual)",
        "Carbonero Japonés (Sintaxis composicional ABC-D)",
    ]

    col1, col2 = st.columns(2)

    presets: dict[str, str] = {
        "cachalote": "Coda rítmica 1+1+3 advirtiendo presencia de orcas depredadoras",
        "delfín": "Silbido firma individual ascendente coordinando maniobra de cerco",
        "chimpancé": "Pant-hoots dobles alertando sobre frutos en árbol alto",
        "bonobo": "Vocalización peep modulada solicitando cooperación con gesto deíctico",
        "elefante": "Rumble de infrasonido nominal alertando sobre enjambre de abejas",
        "cuervo": "Graznido de reclutamiento con señalamiento hacia objeto desconocido",
        "loro": "Llamada referencial distinguiendo objeto grande de color rojo",
        "carbonero": "Combinación sintáctica ABC-D de alerta-reclutamiento",
    }

    with col1:
        with st.container(border=True):
            st.subheader("1. Especie Emisora (Origen)")
            sel_origen = st.selectbox("Emisor", especies_disp, index=0, key="router_origen")
            esp_origen = sel_origen.split()[0].lower()
            preset = presets.get(esp_origen, "Llamada de alerta y coordinación grupal")
            senal_input = st.text_area("Señal emitida en su sistema nativo", value=preset, height=100, key="router_senal")

    with col2:
        with st.container(border=True):
            st.subheader("2. Especie Receptora (Destino)")
            sel_destino = st.selectbox("Receptor", especies_disp, index=1, key="router_destino")
            esp_destino = sel_destino.split()[0].lower()
            perf_dest = obtener_perfil_especie(esp_destino)
            st.info(
                f"📡 {perf_dest['canal']} "
                f"(Frecuencia: {perf_dest['rango_frecuencia_hz'][0]} – {perf_dest['rango_frecuencia_hz'][1]} Hz)"
            )

    if st.button("⚡ Transpolar Protocolo Comunicativo (A ➔ B)", type="primary", use_container_width=True):
        with st.spinner(f"Transpolando señal de {esp_origen.title()} a {esp_destino.title()}…"):
            res = st.session_state.agente.traducir_interespecies(
                especie_origen=esp_origen,
                senal_origen=senal_input,
                especie_destino=esp_destino,
            )

        with st.container(border=True):
            st.subheader("⚡ Señal Transpuesta y Adaptada")
            m1, m2 = st.columns([3, 1])
            with m1:
                st.markdown(f"**Mensaje adaptado al sistema de {res['especie_destino']}:**")
                st.markdown(f"> *\"{res['senal_transpuesta']}\"*")
            with m2:
                st.metric("Inteligibilidad Teórica", f"{res['inteligibilidad_estimada']}%")
            st.markdown(f"**Mecanismo de transducción:** {res['mecanismo_biologico']}")

        with st.expander("🔬 Invariantes Semánticos Universales", expanded=True):
            inv = res["invariante_semantico"]
            ic1, ic2, ic3 = st.columns(3)
            ic1.markdown(f"**Intención:**\n{inv['intencion']}")
            ic2.markdown(f"**Valencia Afectiva:**\n{inv['valencia']}")
            ic3.markdown(f"**Nivel de Urgencia:**\n{inv['urgencia']}")

        st.caption(f"Audio bioacústico transpolar en canal de {res['especie_destino']}:")
        components.html(generar_sintetizador_audio_html(esp_destino), height=135)


# ═══════════════════════════════════════════════════════════════════════════
# Tab: Modo Frankenstein
# ═══════════════════════════════════════════════════════════════════════════


def _tab_frankenstein() -> None:
    st.header("Modo Frankenstein (Fusión Multi-Especies)", icon=":material/hub:")
    st.write(
        "Combina señales bioacústicas de diferentes especies para explorar la convergencia "
        "y encontrar principios universales de comunicación animal."
    )

    num_fuentes = st.number_input("Especies a combinar", min_value=2, max_value=4, value=2)

    observaciones: list[str] = []
    archivos_csv: list = []
    archivos_imagen: list = []

    for i in range(int(num_fuentes)):
        with st.container(border=True):
            st.subheader(f"Especie / Fuente {i + 1}")
            obs = st.text_area(
                "Describe la señal bioacústica o conductual",
                placeholder="Ejemplo: Un delfín mular reproduce su silbido firma individual.",
                height=90,
                key=f"frank_obs_{i}",
            )
            observaciones.append(obs)
            c_csv, c_img = st.columns(2)
            with c_csv:
                archivos_csv.append(st.file_uploader("Telemetría / CSV (opcional)", type=["csv"], key=f"frank_csv_{i}"))
            with c_img:
                archivos_imagen.append(
                    st.file_uploader("Foto o espectrograma (opcional)", type=["jpg", "jpeg", "png"], key=f"frank_img_{i}")
                )

    if st.button("⚡ Coser Señales Multi-Especie", type="primary", use_container_width=True):
        if not all(o.strip() for o in observaciones):
            st.error("Completa la observación de cada fuente antes de continuar.")
            return

        imagenes = [(a.getvalue(), a.type) if a else None for a in archivos_imagen]

        with tempfile.TemporaryDirectory() as tmp:
            csv_paths = []
            for i, csv_f in enumerate(archivos_csv):
                if csv_f:
                    p = Path(tmp) / f"sensores_{i}.csv"
                    p.write_bytes(csv_f.getvalue())
                    csv_paths.append(str(p))
                else:
                    csv_paths.append(None)

            with st.spinner("Sintetizando la comunicación de cada especie…"):
                resultado = st.session_state.agente.traducir_frankenstein(observaciones, csv_paths, imagenes)

        if "error" in resultado:
            st.error(f"Error: {resultado['error']}")
        else:
            _render_result(resultado, "Síntesis Multi-Especies Frankenstein")


# ═══════════════════════════════════════════════════════════════════════════
# Tab: Explorar Especie
# ═══════════════════════════════════════════════════════════════════════════


def _tab_explorar() -> None:
    st.header("🔭 Explorar Especie", icon=":material/biotech:")
    st.write("Selecciona una especie para explorar su perfil bioacústico y espectrograma de referencia.")

    selected = render_species_selector(key="explorar_selector")

    if selected:
        meta = SPECIES_DATA.get(selected, {})
        label = meta.get("label", selected)
        emoji = meta.get("emoji", "🐾")
        family = meta.get("family", "—")
        info = meta.get("info", "—")

        st.markdown(
            f"""
            <div class="glass-card" style="margin:1rem 0;">
              <div style="font-size:3rem;text-align:center;padding:0.5rem 0;">{emoji}</div>
              <h3 style="text-align:center;color:#00f2fe;margin:0.5rem 0;">{label}</h3>
              <div style="text-align:center;margin-bottom:1rem;">
                <span class="bio-badge">{family}</span>
              </div>
              <div style="color:#94a3b8;font-size:0.9rem;text-align:center;">{info}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_spec, col_player = st.columns([2, 1])
        with col_spec:
            st.caption(f"Espectrograma de referencia — {label}")
            render_spectrogram_viewer(species=selected, key=f"explorar_spec_{selected}")
        with col_player:
            st.caption("Reproductor de audio síntesis:")
            render_audio_player(title=f"{emoji} {label}")


# ═══════════════════════════════════════════════════════════════════════════
# Tab: Ejemplos Guiados
# ═══════════════════════════════════════════════════════════════════════════


def _tab_ejemplos() -> None:
    st.header("Ejemplos Guiados de Demostración", icon=":material/play_circle:")
    st.write("Escenarios preconfigurados para una demo de 90 segundos frente a los jueces:")

    col1, col2, col3 = st.columns(3)
    with col1:
        with st.container(border=True):
            st.subheader("🐬 Cachalote (Project CETI)")
            st.caption("Codas rítmicas con combinatoria y alfabeto acústico.")
            if st.button("Probar Cachalote", key="ej1", use_container_width=True):
                obs = "Un cachalote emite una coda rítmica de clics con patrón 1+1+3 y tempo coordinado ante miembros de su clan matrilíneo"
                with st.spinner("Decodificando coda bioacústica…"):
                    resultado = st.session_state.agente.traducir(obs)
                _render_result(resultado)

    with col2:
        with st.container(border=True):
            st.subheader("🦧 Chimpancé (Sintaxis)")
            st.caption("Secuencias ordenadas de pant-hoots y percusión.")
            if st.button("Probar Chimpancé", key="ej2", use_container_width=True):
                obs = "Un chimpancé emite secuencias ordenadas de pant-hoots combinadas con tamborileo de raíces al avistar aliados"
                with st.spinner("Decodificando sintaxis vocal…"):
                    resultado = st.session_state.agente.traducir(obs)
                _render_result(resultado)

    with col3:
        with st.container(border=True):
            st.subheader("🐘 Elefante (Infrasonido)")
            st.caption("Rumble infrasónico con etiqueta nominal individual.")
            if st.button("Probar Elefante", key="ej3", use_container_width=True):
                obs = "Un elefante africano emite un rumble de infrasonido de baja frecuencia con etiqueta nominal dirigida a su cría"
                with st.spinner("Decodificando infrasonido sísmico…"):
                    resultado = st.session_state.agente.traducir(obs)
                _render_result(resultado)


# ═══════════════════════════════════════════════════════════════════════════
# Tab: Historial
# ═══════════════════════════════════════════════════════════════════════════


def _tab_historial() -> None:
    st.header("Historial de Análisis", icon=":material/history:")

    if not st.session_state.historial:
        st.info("Las interpretaciones que generes durante esta sesión aparecerán aquí.")
        return

    df = pd.DataFrame(st.session_state.historial).rename(
        columns={
            "timestamp": "Fecha y hora",
            "tipo": "Especie / Ser",
            "confianza": "Confianza (%)",
            "traduccion": "Interpretación",
        }
    )
    with st.container(border=True):
        st.dataframe(df, hide_index=True, use_container_width=True)
        st.download_button(
            label="⬇️ Descargar Historial CSV",
            data=df.to_csv(index=False),
            file_name=f"frankenstein_bioacoustic_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )


# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════


def main() -> None:
    inject_global_styles()
    _init_session()

    provider = st.session_state.get("provider", "demo")
    render_header(provider=provider)
    render_sidebar(provider=provider)

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        [
            ":material/biotech: Traducción",
            ":material/swap_calls: Router Inter-Especies",
            ":material/hub: Modo Frankenstein",
            ":material/search: Explorar Especie",
            ":material/play_circle: Ejemplos",
            ":material/history: Historial",
        ]
    )

    with tab1:
        _tab_traduccion()
    with tab2:
        _tab_router()
    with tab3:
        _tab_frankenstein()
    with tab4:
        _tab_explorar()
    with tab5:
        _tab_ejemplos()
    with tab6:
        _tab_historial()

    render_footer()


if __name__ == "__main__":
    main()
