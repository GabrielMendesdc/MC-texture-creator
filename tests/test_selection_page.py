import json
import os
import sys

from flask import render_template

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402

CATEGORIAS = ["Blocos", "Minérios", "Ferramentas", "Armaduras", "Itens", "Interface"]


def _render(packs):
    with app_module.app.test_request_context():
        return render_template(
            "selection.html",
            uploaded_packs_data=packs,
            all_item_types=[],
            vanilla_preview_map_json_string=json.dumps({}),
            textures_dict={},
        )


def _pack(name):
    return {
        "id": "p1",
        "name": name,
        "formatted_name": name,
        "available_textures": {
            "Espada de Diamante": {"static_url_path": "/temp_previews/p1/s.png", "original_internal_path": "x", "is_default": False},
            "Lã": {"static_url_path": "/temp_previews/p1/default_w.png", "original_internal_path": "x", "is_default": True},
        },
    }


def test_todas_as_categorias_aparecem():
    html = _render([_pack("Meu Pack.zip")])
    for cat in CATEGORIAS:
        assert cat in html


def test_usa_rota_vanilla_preview():
    assert "/vanilla_preview/" in _render([_pack("Meu Pack.zip")])


def test_nome_malicioso_nao_aparece_cru():
    html = _render([_pack("<script>alert(1)</script>.zip")])
    assert "<script>alert(1)</script>" not in html


def test_sem_packs_mostra_aviso_e_link():
    html = _render([])
    assert "Nenhum pack" in html
    assert 'href="/"' in html


def test_seletor_de_versao_vem_com_a_detectada():
    pack = _pack("Meu Pack.zip")
    pack["pack_format"] = 1
    html = _render([pack])
    assert 'name="pack_format"' in html
    assert '<option value="1" selected>' in html
    assert "1.8.9" in html


def test_avisa_quando_packs_sao_de_versoes_diferentes():
    a, b = _pack("A.zip"), _pack("B.zip")
    a["pack_format"], b["pack_format"] = 1, 15
    assert "versões diferentes" in _render([a, b])
    a["pack_format"] = 15
    assert "versões diferentes" not in _render([a, b])


def test_sem_default_zip_vanilla_fica_escondida(monkeypatch):
    import preview
    monkeypatch.setattr(preview, "DEFAULT_TEXTURES_CACHE", {})
    html = _render([_pack("Meu Pack.zip")])
    assert "const VANILLA_DISPONIVEL = false;" in html
    assert "textura padrão do jogo" in html  # avisa que os itens faltando não se perdem


def test_com_default_zip_vanilla_aparece(monkeypatch):
    import preview
    monkeypatch.setattr(preview, "DEFAULT_TEXTURES_CACHE", {"Lã": {"data": b"", "internal_path": "x"}})
    html = _render([_pack("Meu Pack.zip")])
    assert "const VANILLA_DISPONIVEL = true;" in html
    assert "textura padrão do jogo" not in html


def test_nao_carrega_style_css():
    assert "css/style.css" not in _render([_pack("Meu Pack.zip")])
