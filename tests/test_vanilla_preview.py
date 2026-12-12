import io
import os
import sys

import pytest
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
import preview_final_v3  # noqa: E402


def _png(size, color=(200, 50, 50, 255)):
    buf = io.BytesIO()
    Image.new("RGBA", size, color).save(buf, "PNG")
    return buf.getvalue()


@pytest.fixture
def client(monkeypatch):
    cache = {
        "Espada de Diamante": {"data": _png((16, 16)), "internal_path": "x", "original_filename": "diamond_sword.png"},
        "Maçã Dourada": {"data": _png((16, 16)), "internal_path": "x", "original_filename": "apple_golden.png"},
        "_icons_png": {"data": _png((256, 256)), "internal_path": "x", "original_filename": "icons.png"},
    }
    monkeypatch.setattr(preview_final_v3, "DEFAULT_TEXTURES_CACHE", cache)
    monkeypatch.setattr(preview_final_v3, "_default_zip_loaded", True)
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client(), cache


def test_item_no_cache_retorna_png(client):
    c, cache = client
    r = c.get("/vanilla_preview/Espada de Diamante")
    assert r.status_code == 200
    assert r.mimetype == "image/png"
    assert r.data == cache["Espada de Diamante"]["data"]


def test_item_ausente_404(client):
    c, _ = client
    assert c.get("/vanilla_preview/Madeira (Tábuas)").status_code == 404


def test_chave_interna_do_cache_404(client):
    c, _ = client
    assert c.get("/vanilla_preview/_icons_png").status_code == 404


def test_coracao_recortado_9x9(client):
    c, _ = client
    r = c.get("/vanilla_preview/Ícone de Coração")
    assert r.status_code == 200
    assert Image.open(io.BytesIO(r.data)).size == (9, 9)


def test_generate_vanilla_usa_caminho_do_default_zip(client, tmp_path, monkeypatch):
    import zipfile
    c, cache = client
    cache["Lã"] = {"data": _png((16, 16)), "internal_path": "assets/minecraft/textures/blocks/wool_colored_white.png",
                   "original_filename": "wool_colored_white.png"}
    monkeypatch.setitem(app_module.app.config, "GENERATED_PACKS_FOLDER", str(tmp_path))
    c.post("/generate", data={"select_Lã": "default"})
    (gerado,) = tmp_path.glob("*.zip")
    with zipfile.ZipFile(gerado) as z:
        assert z.read("assets/minecraft/textures/blocks/wool_colored_white.png") == cache["Lã"]["data"]


def test_nome_com_acento_url_encoded(client):
    c, _ = client
    assert c.get("/vanilla_preview/Ma%C3%A7%C3%A3%20Dourada").status_code == 200
