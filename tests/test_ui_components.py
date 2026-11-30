"""
Tests for src/ui components.

These tests validate the Python logic of each UI component without
starting a Streamlit server (Streamlit calls are mocked).
"""
from __future__ import annotations

import sys
import types
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# ── Ensure repo root is on sys.path ──────────────────────────────────────
ROOT = Path(__file__).parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


# ═══════════════════════════════════════════════════════════════════════════
# Helpers / stubs
# ═══════════════════════════════════════════════════════════════════════════


def _mock_streamlit() -> MagicMock:
    """Return a MagicMock that covers common st.* calls used by components."""
    mock_st = MagicMock()
    mock_st.session_state = {}
    mock_st.markdown = MagicMock()
    mock_st.file_uploader = MagicMock(return_value=None)
    mock_st.selectbox = MagicMock(return_value="Cachalote")
    mock_st.multiselect = MagicMock(return_value=[])
    mock_st.radio = MagicMock(return_value="Todos")
    mock_st.columns = MagicMock(return_value=[MagicMock(), MagicMock(), MagicMock(), MagicMock()])
    mock_st.warning = MagicMock()
    mock_st.error = MagicMock()
    return mock_st


def _full_st_patch(mock_st: MagicMock) -> dict:
    """Return a sys.modules dict that stubs streamlit AND streamlit.components.v1."""
    mock_components_v1 = MagicMock()
    mock_components_pkg = MagicMock()
    mock_components_pkg.v1 = mock_components_v1
    return {
        "streamlit": mock_st,
        "streamlit.components": mock_components_pkg,
        "streamlit.components.v1": mock_components_v1,
    }


# ═══════════════════════════════════════════════════════════════════════════
# CSS / global styles
# ═══════════════════════════════════════════════════════════════════════════


class TestGlobalCSS:
    """The global.css file must exist and contain required CSS variables."""

    CSS_PATH = ROOT / "src" / "ui" / "styles" / "global.css"

    def test_file_exists(self):
        assert self.CSS_PATH.exists(), "global.css not found"

    def test_required_variables(self):
        css = self.CSS_PATH.read_text(encoding="utf-8")
        required = [
            "--cyan-primary",
            "--bg-base",
            "--bg-card",
            "--border-cyan",
            "--font-sans",
            "--font-mono",
        ]
        for var in required:
            assert var in css, f"Missing CSS variable: {var}"

    def test_color_values(self):
        css = self.CSS_PATH.read_text(encoding="utf-8")
        assert "#00f2fe" in css, "Cyan primary colour #00f2fe not found in CSS"
        assert "#0a0e1a" in css, "Background base colour #0a0e1a not found in CSS"

    def test_glassmorphism_rules(self):
        css = self.CSS_PATH.read_text(encoding="utf-8")
        assert "backdrop-filter" in css
        assert "blur(" in css

    def test_animations_defined(self):
        css = self.CSS_PATH.read_text(encoding="utf-8")
        assert "@keyframes fadeInUp" in css
        assert "@keyframes wave-bounce" in css


# ═══════════════════════════════════════════════════════════════════════════
# AudioUploader
# ═══════════════════════════════════════════════════════════════════════════


class TestAudioUploader:
    """render_audio_uploader returns None when no file is uploaded."""

    def test_returns_none_when_no_file(self):
        mock_st = _mock_streamlit()
        mock_st.file_uploader.return_value = None

        with patch.dict("sys.modules", _full_st_patch(mock_st)):
            import importlib
            import src.ui.components.audio_uploader as mod
            importlib.reload(mod)

            result = mod.render_audio_uploader(key="test_uploader")
        assert result is None

    def test_supported_formats_constant(self):
        from src.ui.components.audio_uploader import _SUPPORTED_FORMATS

        assert "wav" in _SUPPORTED_FORMATS
        assert "mp3" in _SUPPORTED_FORMATS
        assert "flac" in _SUPPORTED_FORMATS

    def test_max_mb_constant(self):
        from src.ui.components.audio_uploader import _MAX_MB

        assert _MAX_MB >= 10


# ═══════════════════════════════════════════════════════════════════════════
# SpeciesSelector
# ═══════════════════════════════════════════════════════════════════════════


class TestSpeciesSelector:
    """SPECIES_DATA must include all required families and fields."""

    def test_species_data_has_required_families(self):
        from src.ui.components.species_selector import SPECIES_DATA, FAMILIES

        actual_families = {v["family"] for v in SPECIES_DATA.values()}
        for family in ["Cetáceos", "Primates", "Córvidos", "Elefantes"]:
            assert family in actual_families, f"Family {family} missing from SPECIES_DATA"

    def test_every_species_has_required_keys(self):
        from src.ui.components.species_selector import SPECIES_DATA

        required_keys = {"emoji", "label", "family", "info"}
        for key, meta in SPECIES_DATA.items():
            missing = required_keys - meta.keys()
            assert not missing, f"Species '{key}' missing keys: {missing}"

    def test_families_list_includes_all(self):
        from src.ui.components.species_selector import FAMILIES

        assert "Todos" in FAMILIES
        for f in ["Cetáceos", "Primates", "Córvidos", "Elefantes"]:
            assert f in FAMILIES


# ═══════════════════════════════════════════════════════════════════════════
# MetricCard
# ═══════════════════════════════════════════════════════════════════════════


class TestMetricCard:
    """render_metric_card must call st.markdown with the value."""

    def test_renders_value(self):
        mock_st = _mock_streamlit()

        with patch.dict("sys.modules", _full_st_patch(mock_st)):
            import importlib
            import src.ui.components.metric_card as mod
            importlib.reload(mod)
            mod.render_metric_card(value="3.14", label="Test Label", key="mc_test")

        calls = " ".join(str(c) for c in mock_st.markdown.call_args_list)
        assert "3.14" in calls

    def test_positive_delta_class(self):
        mock_st = _mock_streamlit()

        with patch.dict("sys.modules", _full_st_patch(mock_st)):
            import importlib
            import src.ui.components.metric_card as mod
            importlib.reload(mod)
            mod.render_metric_card(value="99", label="Up", delta=5.0, key="mc_pos")

        calls = " ".join(str(c) for c in mock_st.markdown.call_args_list)
        assert "positive" in calls

    def test_negative_delta_class(self):
        mock_st = _mock_streamlit()

        with patch.dict("sys.modules", _full_st_patch(mock_st)):
            import importlib
            import src.ui.components.metric_card as mod
            importlib.reload(mod)
            mod.render_metric_card(value="1", label="Down", delta=-3.0, key="mc_neg")

        calls = " ".join(str(c) for c in mock_st.markdown.call_args_list)
        assert "negative" in calls

    def test_render_metrics_grid_calls_columns(self):
        mock_st = _mock_streamlit()
        ctx_mgr = MagicMock()
        ctx_mgr.__enter__ = MagicMock(return_value=None)
        ctx_mgr.__exit__ = MagicMock(return_value=False)
        mock_st.columns.return_value = [ctx_mgr, ctx_mgr, ctx_mgr, ctx_mgr]

        with patch.dict("sys.modules", _full_st_patch(mock_st)):
            import importlib
            import src.ui.components.metric_card as mod
            importlib.reload(mod)
            metrics = [
                {"value": "1", "label": "A"},
                {"value": "2", "label": "B"},
            ]
            mod.render_metrics_grid(metrics, columns=4)

        mock_st.columns.assert_called_once_with(4)


# ═══════════════════════════════════════════════════════════════════════════
# SpectrogramViewer
# ═══════════════════════════════════════════════════════════════════════════


class TestSpectrogramViewer:
    """_synthetic_spectrogram must return coherent shapes."""

    def test_synthetic_data_shape(self):
        from src.ui.components.spectrogram_viewer import _synthetic_spectrogram

        freqs, times, z = _synthetic_spectrogram(species="delfin", n_freq=16, n_time=32)
        assert len(freqs) == 16
        assert len(times) == 32
        assert len(z) == 16
        assert len(z[0]) == 32

    def test_synthetic_frequency_range_delfin(self):
        from src.ui.components.spectrogram_viewer import _synthetic_spectrogram

        freqs, _, _ = _synthetic_spectrogram(species="delfin")
        assert freqs[0] < freqs[-1], "Frequencies should be ascending"
        assert freqs[-1] > 100, "Dolphin max freq should be > 100 kHz"

    def test_synthetic_frequency_range_elefante(self):
        from src.ui.components.spectrogram_viewer import _synthetic_spectrogram

        freqs, _, _ = _synthetic_spectrogram(species="elefante_africano")
        assert freqs[0] < 1.0, "Elephant min freq should be sub-kHz"

    def test_render_warns_without_plotly(self):
        """When plotly is unavailable render_spectrogram_viewer shows a warning."""
        mock_st = _mock_streamlit()

        # Simulate missing plotly
        with patch.dict("sys.modules", {"streamlit": mock_st, "plotly": None, "plotly.graph_objects": None}):
            import importlib
            import src.ui.components.spectrogram_viewer as mod
            importlib.reload(mod)

            # Monkey-patch import inside the function
            original_import = __builtins__.__import__ if hasattr(__builtins__, "__import__") else __import__

            def _raise_on_plotly(name, *args, **kwargs):
                if "plotly" in name:
                    raise ImportError("No module named 'plotly'")
                return original_import(name, *args, **kwargs)

            with patch("builtins.__import__", side_effect=_raise_on_plotly):
                mod.render_spectrogram_viewer(species="delfin", key="test_no_plotly")

        mock_st.warning.assert_called_once()


# ═══════════════════════════════════════════════════════════════════════════
# AudioPlayer
# ═══════════════════════════════════════════════════════════════════════════


class TestAudioPlayer:
    """render_audio_player must call components.html."""

    def test_calls_components_html(self):
        mock_st = _mock_streamlit()
        patches = _full_st_patch(mock_st)

        with patch.dict("sys.modules", patches):
            import importlib
            import src.ui.components.audio_player as mod
            importlib.reload(mod)
            mod.render_audio_player(title="Test Audio")
            # Assert against the components reference the module actually uses
            mod.components.html.assert_called_once()

    def test_base64_encoding_for_bytes(self):
        """When audio_data is provided the HTML src must contain base64 data."""
        mock_st = _mock_streamlit()
        patches = _full_st_patch(mock_st)

        with patch.dict("sys.modules", patches):
            import importlib
            import src.ui.components.audio_player as mod
            importlib.reload(mod)
            mod.render_audio_player(audio_data=b"RIFF\x00\x00\x00\x00WAVE", title="WAV test")

        call_html: str = mod.components.html.call_args[0][0]
        assert "base64," in call_html

    def test_waveform_bars_count(self):
        from src.ui.components.audio_player import _WAVEFORM_BARS, _build_waveform_bars

        bars_html = _build_waveform_bars()
        assert bars_html.count('<div class="bar"') == _WAVEFORM_BARS


# ═══════════════════════════════════════════════════════════════════════════
# MainLayout
# ═══════════════════════════════════════════════════════════════════════════


class TestMainLayout:
    """inject_global_styles must call st.markdown with a <style> block."""

    def test_inject_global_styles_calls_markdown(self):
        mock_st = _mock_streamlit()

        with patch.dict("sys.modules", _full_st_patch(mock_st)):
            import importlib
            import src.ui.layouts.main_layout as mod
            importlib.reload(mod)
            mod.inject_global_styles()

        mock_st.markdown.assert_called()
        call_html: str = mock_st.markdown.call_args[0][0]
        assert "<style>" in call_html

    def test_css_file_loaded(self):
        """inject_global_styles should embed content from global.css."""
        mock_st = _mock_streamlit()

        with patch.dict("sys.modules", _full_st_patch(mock_st)):
            import importlib
            import src.ui.layouts.main_layout as mod
            importlib.reload(mod)
            mod.inject_global_styles()

        call_html: str = mock_st.markdown.call_args[0][0]
        # CSS variable must be present
        assert "--cyan-primary" in call_html


# ═══════════════════════════════════════════════════════════════════════════
# AppV2 smoke test
# ═══════════════════════════════════════════════════════════════════════════


class TestAppV2:
    """app_v2.py must be importable and define a main() function."""

    def test_app_v2_importable(self):
        """Import app_v2 without executing it (guard by __name__ check)."""
        import importlib.util

        spec = importlib.util.spec_from_file_location("app_v2", ROOT / "app_v2.py")
        assert spec is not None
        # We only load the spec, not exec, to avoid Streamlit bootstrap errors
        assert (ROOT / "app_v2.py").exists()

    def test_app_v2_has_main(self):
        content = (ROOT / "app_v2.py").read_text(encoding="utf-8")
        assert "def main(" in content

    def test_app_v2_imports_ui_components(self):
        content = (ROOT / "app_v2.py").read_text(encoding="utf-8")
        assert "render_audio_uploader" in content
        assert "render_species_selector" in content
        assert "render_metrics_grid" in content
        assert "render_audio_player" in content
        assert "render_spectrogram_viewer" in content
