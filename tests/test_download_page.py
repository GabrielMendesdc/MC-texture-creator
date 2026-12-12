import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402

NOME = "Combined_Pack_123.zip"


def _html(nome=NOME):
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client().get(f"/download_pack_page/{nome}").get_data(as_text=True)


def test_tem_link_de_download_do_pack():
    assert f'href="/download/{NOME}"' in _html()


def test_explica_onde_instalar():
    html = _html()
    assert "resourcepacks" in html
    assert "Criar outro pack" in html


def test_nao_carrega_style_css():
    assert "css/style.css" not in _html()


def test_nome_malicioso_escapado():
    assert "<img src=x onerror=alert(1)>" not in _html("<img src=x onerror=alert(1)>.zip")
