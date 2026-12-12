import io
import os
import sys
import zipfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import preview_final_v3  # noqa: E402


def _png():
    buf = io.BytesIO()
    Image.new("RGBA", (16, 16), (150, 100, 50, 255)).save(buf, "PNG")
    return buf.getvalue()


def test_tabuas_com_nome_antigo_1_8_entram_no_cache(tmp_path, monkeypatch):
    with zipfile.ZipFile(tmp_path / "default.zip", "w") as z:
        z.writestr("assets/minecraft/textures/blocks/planks_oak.png", _png())
    monkeypatch.setattr(preview_final_v3, "DEFAULT_TEXTURES_CACHE", {})
    preview_final_v3.load_default_zip_textures(str(tmp_path))
    cache = preview_final_v3.DEFAULT_TEXTURES_CACHE
    assert cache["Madeira (Tábuas)"]["internal_path"] == "assets/minecraft/textures/blocks/planks_oak.png"
