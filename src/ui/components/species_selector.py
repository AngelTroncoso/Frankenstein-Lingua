"""
Species selector component – grid of clickable cards with family filtering.
"""
from __future__ import annotations

import streamlit as st

# ── Species catalogue ──────────────────────────────────────────────────────
SPECIES_DATA: dict[str, dict] = {
    "cachalote": {
        "emoji": "🐋",
        "label": "Cachalote",
        "family": "Cetáceos",
        "info": "Codas rítmicas · hasta 236 dB",
    },
    "delfin": {
        "emoji": "🐬",
        "label": "Delfín Mular",
        "family": "Cetáceos",
        "info": "Silbidos firma · 50–150 kHz",
    },
    "orca": {
        "emoji": "🐳",
        "label": "Orca",
        "family": "Cetáceos",
        "info": "Dialectos clánicos · 500 Hz–25 kHz",
    },
    "chimpance": {
        "emoji": "🦧",
        "label": "Chimpancé",
        "family": "Primates",
        "info": "Pant-hoots sintácticos",
    },
    "bonobo": {
        "emoji": "🐒",
        "label": "Bonobo",
        "family": "Primates",
        "info": "Peep-calls deícticos",
    },
    "vervet": {
        "emoji": "🐵",
        "label": "Vervet",
        "family": "Primates",
        "info": "Alarmas semánticas",
    },
    "cuervo": {
        "emoji": "🐦‍⬛",
        "label": "Cuervo",
        "family": "Córvidos",
        "info": "Señalamiento · teoría de la mente",
    },
    "loro_gris": {
        "emoji": "🦜",
        "label": "Loro Gris",
        "family": "Córvidos",
        "info": "Categorización conceptual",
    },
    "carbonero": {
        "emoji": "🐦",
        "label": "Carbonero",
        "family": "Córvidos",
        "info": "Sintaxis composicional ABC-D",
    },
    "elefante_africano": {
        "emoji": "🐘",
        "label": "Elefante Africano",
        "family": "Elefantes",
        "info": "Rumbles infrasónicos · 14–35 Hz",
    },
    "elefante_asiatico": {
        "emoji": "🐘",
        "label": "Elefante Asiático",
        "family": "Elefantes",
        "info": "Etiquetas nominales individuales",
    },
}

FAMILIES = ["Todos", "Cetáceos", "Primates", "Córvidos", "Elefantes"]

FAMILY_COLORS: dict[str, str] = {
    "Cetáceos":  "rgba(0,  242, 254, 0.18)",
    "Primates":  "rgba(168, 85, 247, 0.18)",
    "Córvidos":  "rgba(249,115,  22, 0.18)",
    "Elefantes": "rgba( 34,197,  94, 0.18)",
}


def render_species_selector(
    key: str = "species_selector",
    multi: bool = False,
) -> "str | list[str] | None":
    """Render a grid of species cards with family filter.

    Returns the selected species key (single) or a list of keys (multi).
    Uses ``st.session_state`` to persist the selection across reruns.
    """
    state_key = f"{key}_selected"
    if state_key not in st.session_state:
        st.session_state[state_key] = [] if multi else None

    # ── Family filter tabs ──────────────────────────────────────────────
    selected_family = st.radio(
        "Filtrar por familia",
        FAMILIES,
        horizontal=True,
        key=f"{key}_family_filter",
        label_visibility="collapsed",
    )

    filtered = {
        k: v for k, v in SPECIES_DATA.items()
        if selected_family == "Todos" or v["family"] == selected_family
    }

    # ── Build the card grid via HTML ────────────────────────────────────
    cards_html = '<div class="species-grid">'
    for species_key, meta in filtered.items():
        current = st.session_state[state_key]
        if multi:
            is_selected = species_key in (current or [])
        else:
            is_selected = species_key == current

        selected_cls = "selected" if is_selected else ""
        family_bg = FAMILY_COLORS.get(meta["family"], "transparent")

        cards_html += f"""
        <div class="species-card {selected_cls}"
             style="background: {'rgba(0,242,254,0.08)' if is_selected else family_bg};"
             title="{meta['label']} – {meta['info']}">
          <span class="species-emoji">{meta['emoji']}</span>
          <div class="species-name">{meta['label']}</div>
          <div class="species-info">{meta['info']}</div>
        </div>
        """
    cards_html += "</div>"

    st.markdown(cards_html, unsafe_allow_html=True)

    # ── Actual selection via native selectbox (accessible fallback) ─────
    options = list(filtered.keys())
    labels = [SPECIES_DATA[k]["label"] for k in options]

    if multi:
        chosen_labels = st.multiselect(
            "Selecciona especie(s)",
            labels,
            default=[SPECIES_DATA[k]["label"] for k in (st.session_state[state_key] or []) if k in filtered],
            key=f"{key}_multiselect",
            label_visibility="collapsed",
        )
        st.session_state[state_key] = [
            options[labels.index(lbl)] for lbl in chosen_labels if lbl in labels
        ]
        return st.session_state[state_key]
    else:
        current_label: str | None = None
        current = st.session_state[state_key]
        if current and current in filtered:
            current_label = SPECIES_DATA[current]["label"]

        default_idx = labels.index(current_label) if current_label in labels else 0
        chosen_label = st.selectbox(
            "Selecciona especie",
            labels,
            index=default_idx,
            key=f"{key}_selectbox",
            label_visibility="collapsed",
        )
        st.session_state[state_key] = options[labels.index(chosen_label)]
        return st.session_state[state_key]
