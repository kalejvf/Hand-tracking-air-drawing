"""Smoke test de la interfaz: ejecuta app.py sin navegador real.

``streamlit_webrtc`` necesita una sesión real de Streamlit, así que aquí
se sustituye por un contexto falso. Lo que se valida es que la página se
construye sin excepciones: título, controles, textos y panel de estado.
"""

import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from streamlit.testing.v1 import AppTest


class FakeState:
    playing = False
    signalling = False


class FakeContext:
    state = FakeState()
    video_processor = None


@pytest.fixture()
def app(monkeypatch):
    import streamlit_webrtc

    monkeypatch.setattr(
        streamlit_webrtc, "webrtc_streamer", lambda *a, **k: FakeContext(), raising=False
    )
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.run()
    return at


def test_la_pagina_se_construye_sin_errores(app):
    assert not app.exception, [e.value for e in app.exception]
    assert any("Dibujo en el Aire" in t.value for t in app.title)


def test_controles_del_pincel(app):
    etiquetas = [s.label for s in app.selectbox]
    assert "Color del trazo" in etiquetas

    sliders = {s.label: s.value for s in app.slider}
    assert sliders["Grosor del pincel"] == 6
    assert 0.0 <= sliders["Suavizado del trazo"] <= 0.9

    checkboxes = {c.label: c.value for c in app.checkbox}
    assert checkboxes["Modo espejo (recomendado)"] is True

    assert any("Limpiar lienzo" in b.label for b in app.button)


def test_panel_de_estado_sin_camara(app):
    assert any("INICIAR" in i.value for i in app.info)
    texto = " ".join(str(m.value) for m in app.markdown)
    assert "esperando cámara" in texto.lower() or "Estado en tiempo real" in texto
