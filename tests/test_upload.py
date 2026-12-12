import io
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402

ERRO_EXTENSAO = "Apenas arquivos .zip"


@pytest.fixture
def client(monkeypatch, tmp_path):
    def analise_falsa(filepath, pack_upload_id, *a):
        return {"id": pack_upload_id, "name": "x", "available_textures": {}}

    monkeypatch.setattr(app_module, "analyze_resource_pack_with_defaults", analise_falsa)
    # As três pastas em tmp: o upload roda a limpeza de arquivos antigos e não pode tocar nas reais
    for key in ("UPLOAD_FOLDER", "GENERATED_PACKS_FOLDER", "TEMP_PREVIEW_FOLDER"):
        monkeypatch.setitem(app_module.app.config, key, str(tmp_path))
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


def _envia(c, nome):
    data = {"texture_packs": (io.BytesIO(b"PK"), nome)}
    return c.post("/upload", data=data, content_type="multipart/form-data").get_data(as_text=True)


def test_aceita_zip_minusculo(client):
    assert ERRO_EXTENSAO not in _envia(client, "Pack.zip")


def test_aceita_zip_maiusculo(client):
    assert ERRO_EXTENSAO not in _envia(client, "Pack.ZIP")


def test_recusa_outra_extensao(client):
    assert ERRO_EXTENSAO in _envia(client, "Pack.rar")
