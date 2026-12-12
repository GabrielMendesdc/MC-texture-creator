import io
import os
import sys
import zipfile

import pytest
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
import preview_final_v3  # noqa: E402

ICONS = "assets/minecraft/textures/gui/icons.png"
VERMELHO = (255, 0, 0, 255)
AZUL = (0, 0, 255, 255)


def _png(size, color):
    buf = io.BytesIO()
    Image.new("RGBA", size, color).save(buf, "PNG")
    return buf.getvalue()


@pytest.fixture
def client(monkeypatch, tmp_path):
    cache = {"_icons_png": {"data": _png((256, 256), VERMELHO), "internal_path": ICONS, "original_filename": "icons.png"}}
    monkeypatch.setattr(preview_final_v3, "DEFAULT_TEXTURES_CACHE", cache)
    (tmp_path / "out").mkdir()
    (tmp_path / "up").mkdir()
    monkeypatch.setitem(app_module.app.config, "GENERATED_PACKS_FOLDER", str(tmp_path / "out"))
    monkeypatch.setitem(app_module.app.config, "UPLOAD_FOLDER", str(tmp_path / "up"))
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client(), tmp_path


def _pack_azul(c, tmp_path, size=256):
    """Cria um pack enviado com icons.png todo azul e registra na sessão."""
    with zipfile.ZipFile(tmp_path / "up" / "p1.zip", "w") as z:
        z.writestr(ICONS, _png((size, size), AZUL))
    textura = {"static_url_path": "x", "original_internal_path": ICONS, "is_default": False}
    with c.session_transaction() as s:
        s["uploaded_packs_data"] = [{"id": "p1", "name": "Azul.zip", "available_textures": {
            "Ícone de Coração": textura, "Ícone de Comida": textura}}]


def _icons_gerado(tmp_path):
    (gerado,) = (tmp_path / "out").glob("*.zip")
    with zipfile.ZipFile(gerado) as z:
        assert z.namelist().count(ICONS) == 1
        return Image.open(io.BytesIO(z.read(ICONS))).convert("RGBA")


def test_coracao_e_fome_vanilla_entram_no_pack(client):
    c, tmp = client
    c.post("/generate", data={"select_Ícone_de_Coração": "default", "select_Ícone_de_Comida": "default"})
    img = _icons_gerado(tmp)
    assert img.getpixel((55, 4)) == VERMELHO
    assert img.getpixel((55, 30)) == VERMELHO


def test_coracao_do_pack_e_fome_vanilla_no_mesmo_icons(client):
    c, tmp = client
    _pack_azul(c, tmp)
    c.post("/generate", data={"select_Ícone_de_Coração": "p1", "select_Ícone_de_Comida": "default"})
    img = _icons_gerado(tmp)
    assert img.getpixel((55, 4)) == AZUL       # faixa dos corações vem do pack
    assert img.getpixel((55, 30)) == VERMELHO  # faixa da fome vem do vanilla
    assert img.getpixel((10, 100)) == AZUL     # o resto do icons.png é o do pack


def test_pack_hd_mantem_resolucao(client):
    c, tmp = client
    _pack_azul(c, tmp, size=512)
    c.post("/generate", data={"select_Ícone_de_Coração": "default", "select_Ícone_de_Comida": "p1"})
    img = _icons_gerado(tmp)
    assert img.size == (512, 512)
    assert img.getpixel((110, 8)) == VERMELHO  # corações vanilla, escalados 2x
    assert img.getpixel((110, 60)) == AZUL


def test_erro_ao_gerar_mostra_mensagem(client, monkeypatch):
    c, _ = client

    def quebra(*a, **k):
        raise OSError("disco cheio")

    monkeypatch.setattr(app_module.zipfile, "ZipFile", quebra)
    r = c.post("/generate", data={"select_Lã": "default"})
    assert r.status_code == 200
    assert "Erro ao gerar o pack" in r.get_data(as_text=True)
