# 🧱 Minecraft Texture Mixer

Aplicação web em **Python + Flask** para **misturar vários resource packs de Minecraft em um só**. Você envia os packs que gosta, escolhe, item por item, de qual pack quer cada textura, e o app gera um `.zip` pronto para usar no jogo.

<!-- Coloque aqui um print da tela de seleção com seus packs, ex.: ![Tela de seleção](docs/selecao.png) -->

## 🎯 O problema
Todo jogador de PvP conhece essa situação: um pack tem a espada perfeita, outro tem a lã mais limpa, e um terceiro tem os corações que você quer. Juntar tudo isso na mão significa abrir vários `.zip`, achar o caminho certo de cada textura (que ainda muda entre versões, como `block/` ou `blocks/` e `item/` ou `items/`) e montar um pack novo do zero.

## ⚙️ Como funciona
1. **Upload:** você envia um ou mais resource packs (`.zip`).
2. **Análise:** o app lê o `pack.mcmeta` (incluindo os códigos de cor `§` do nome do pack) e procura as texturas que conhece em cada pack, aceitando as convenções de caminho antigas e as novas.
3. **Prévia:** cada textura aparece numa grade organizada por categoria (Blocos, Minérios, Ferramentas, Armaduras…), com um seletor para escolher de qual pack ela vem.
   - Texturas animadas (ex.: Esfera de Fogo) são convertidas em **GIF** a partir do `.mcmeta`.
   - Os ícones de **coração** e **fome** são recortados automaticamente do sprite sheet `gui/icons.png`.
   - Quando um pack não tem uma textura, o app usa a textura padrão como alternativa.
4. **Geração:** o app monta um novo resource pack com as texturas escolhidas e um `pack.mcmeta` próprio, pronto para baixar.

São quase 60 itens suportados: lã, tábuas, pedra, minérios, espadas, picaretas, machados, pás, enxadas, armaduras completas, arco, flecha, maçã dourada, olho do fim, ícones da HUD e mais.

## 🛠️ Tecnologias
Python · Flask · Pillow (processamento de imagem e GIFs) · Jinja2 · Tailwind CSS · JavaScript/jQuery

## 🚀 Como rodar
```bash
git clone https://github.com/GabrielMendesdc/MC-texture-creator.git
cd MC-texture-creator

python -m venv venv
# Windows: venv\Scripts\activate | Linux/macOS: source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # e defina uma SECRET_KEY
python app.py
```
Depois, acesse **http://localhost:5000**.

### Texturas padrão (opcional, mas recomendado)
As texturas originais do Minecraft **não estão no repositório**, porque são propriedade da Mojang. Sem elas o app funciona, mas os itens que nenhum pack enviado tem ficam sem prévia e não entram no pack final. Para ter o fallback completo:

- **`default.zip`** na raiz do projeto: um resource pack com as texturas padrão (a pasta `assets/minecraft/textures` extraída do `.jar` da sua versão do jogo).
- **`static/vanilla_previews/`**: PNGs das texturas padrão usados nas prévias (ex.: `diamond_sword.png`, `stone.png`). Os nomes esperados estão em `initialize_vanilla_preview_map()`, no arquivo `preview_final_v3.py`.

## 📂 Estrutura
```
app.py                 # Rotas Flask: upload, seleção, geração e download do pack
preview_final_v3.py    # Mapeamento de texturas, análise dos packs, GIFs e recorte de ícones
crop_utils.py          # Utilitários de recorte com detecção de resolução (ainda não integrados ao app)
templates/             # Páginas (upload, seleção, download)
static/                # CSS e JavaScript da interface
test_border_system.py  # Teste do sistema de bordas das prévias (usa preview_fixed.py)
```

## 📌 Próximos passos
- Permitir escolher a versão do Minecraft (hoje o pack é gerado com `pack_format` 15, ou seja, 1.20.x)
- Unificar `preview_fixed.py` e `preview_final_v3.py` em um só módulo
- Transformar o teste em testes automatizados com `pytest`
- Fazer o deploy online para usar sem instalar nada

## 📄 Licença
Distribuído sob a licença MIT. Veja [LICENSE](LICENSE).

> Projeto não oficial, sem vínculo com a Mojang ou a Microsoft. Minecraft é marca registrada da Mojang Studios.
