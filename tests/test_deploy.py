import importlib
import io
import os
import sys
import time
import zipfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
import preview  # noqa: E402


def _png():
    buf = io.BytesIO()
    Image.new("RGBA", (16, 16), (10, 20, 30, 255)).save(buf, "PNG")
    return buf.getvalue()


def test_init_app_data_carrega_o_default_zip(tmp_path, monkeypatch):
    with zipfile.ZipFile(tmp_path / "default.zip", "w") as z:
        z.writestr("assets/minecraft/textures/items/diamond_sword.png", _png())
    monkeypatch.setattr(preview, "DEFAULT_TEXTURES_CACHE", {})
    monkeypatch.setattr(preview, "_default_zip_loaded", False)
    monkeypatch.setitem(app_module.app.config, "APP_ROOT", str(tmp_path))
    app_module.init_app_data()
    assert "Espada de Diamante" in preview.DEFAULT_TEXTURES_CACHE


def test_wsgi_expoe_o_app_ja_inicializado(monkeypatch):
    chamadas = []
    monkeypatch.setattr(app_module, "init_app_data", lambda: chamadas.append(1))
    sys.modules.pop("wsgi", None)
    wsgi = importlib.import_module("wsgi")
    assert wsgi.app is app_module.app
    assert chamadas == [1]


def test_limpeza_apaga_so_os_arquivos_antigos(tmp_path, monkeypatch):
    for key in ("UPLOAD_FOLDER", "GENERATED_PACKS_FOLDER", "TEMP_PREVIEW_FOLDER"):
        pasta = tmp_path / key
        pasta.mkdir()
        monkeypatch.setitem(app_module.app.config, key, str(pasta))
    velho = tmp_path / "UPLOAD_FOLDER" / "velho.zip"
    novo = tmp_path / "GENERATED_PACKS_FOLDER" / "novo.zip"
    pasta_velha = tmp_path / "TEMP_PREVIEW_FOLDER" / "pack-velho"
    velho.write_bytes(b"x")
    novo.write_bytes(b"x")
    pasta_velha.mkdir()
    (pasta_velha / "img.png").write_bytes(b"x")
    dez_horas_atras = time.time() - 10 * 3600
    os.utime(velho, (dez_horas_atras, dez_horas_atras))
    os.utime(pasta_velha, (dez_horas_atras, dez_horas_atras))

    app_module.cleanup_old_files(max_age_seconds=6 * 3600)

    assert not velho.exists()
    assert not pasta_velha.exists()
    assert novo.exists()


def test_upload_grande_demais_mostra_aviso(monkeypatch):
    monkeypatch.setitem(app_module.app.config, "MAX_CONTENT_LENGTH", 100)
    app_module.app.config["TESTING"] = True
    data = {"texture_packs": (io.BytesIO(b"x" * 1000), "grande.zip")}
    r = app_module.app.test_client().post("/upload", data=data, content_type="multipart/form-data")
    assert r.status_code == 413
    assert "grande demais" in r.get_data(as_text=True)


def test_limite_de_upload_padrao_200mb():
    assert app_module.app.config["MAX_CONTENT_LENGTH"] == 200 * 1024 * 1024
