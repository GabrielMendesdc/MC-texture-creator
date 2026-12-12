import io
import os
import sys
import zipfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import preview  # noqa: E402


def _png():
    buf = io.BytesIO()
    Image.new("RGBA", (16, 16), (150, 100, 50, 255)).save(buf, "PNG")
    return buf.getvalue()


def test_pack_usa_a_variacao_principal_e_nao_a_primeira_do_zip(tmp_path):
    import app as app_module
    zip_path = tmp_path / "pack.zip"
    with zipfile.ZipFile(zip_path, "w") as z:  # ordem alfabética: acácia e preta vêm antes
        for nome in ["planks_acacia", "planks_oak", "wool_colored_black", "wool_colored_white"]:
            z.writestr(f"assets/minecraft/textures/blocks/{nome}.png", _png())
    with app_module.app.test_request_context():
        result = preview.analyze_resource_pack(str(zip_path), "p1", str(tmp_path / "prev"))
    tex = result["available_textures"]
    assert tex["Madeira (Tábuas)"]["original_internal_path"].endswith("planks_oak.png")
    assert tex["Lã"]["original_internal_path"].endswith("wool_colored_white.png")


def test_analise_guarda_o_pack_format(tmp_path):
    import json
    import app as app_module
    zip_path = tmp_path / "pack.zip"
    with zipfile.ZipFile(zip_path, "w") as z:
        z.writestr("pack.mcmeta", json.dumps({"pack": {"pack_format": 1, "description": "Meu pack"}}))
    with app_module.app.test_request_context():
        result = preview.analyze_resource_pack(str(zip_path), "p1", str(tmp_path / "prev"))
    assert result["pack_format"] == 1


def _cache_limpo(monkeypatch):
    monkeypatch.setattr(preview, "DEFAULT_TEXTURES_CACHE", {})
    monkeypatch.setattr(preview, "_default_zip_loaded", False)


def test_tabuas_com_nome_antigo_1_8_entram_no_cache(tmp_path, monkeypatch):
    with zipfile.ZipFile(tmp_path / "default.zip", "w") as z:
        z.writestr("assets/minecraft/textures/blocks/planks_oak.png", _png())
    _cache_limpo(monkeypatch)
    preview.load_default_zip_textures(str(tmp_path))
    cache = preview.DEFAULT_TEXTURES_CACHE
    assert cache["Madeira (Tábuas)"]["internal_path"] == "assets/minecraft/textures/blocks/planks_oak.png"
    assert len(cache) == 1  # só a textura do zip falso, nada do default.zip real


def test_sem_default_zip_na_pasta_informada_nao_carrega(tmp_path, monkeypatch):
    _cache_limpo(monkeypatch)
    assert preview.load_default_zip_textures(str(tmp_path)) is False
    assert preview.DEFAULT_TEXTURES_CACHE == {}
