# 🧱 Minecraft Texture Mixer

Aplicação web em **Python + Flask** para **misturar vários resource packs de Minecraft em um só**. Você envia os packs que gosta, escolhe, item por item, de qual pack quer cada textura, e o app gera um `.zip` pronto para usar no jogo.

![Tela inicial do Minecraft Texture Mixer](docs/tela-inicial.png)

| Escolha de texturas | Pack pronto |
|---|---|
| ![Tela de seleção: a textura de cada pack lado a lado com a vanilla](docs/tela-selecao.png) | ![Tela de download com o passo a passo de instalação](docs/tela-download.png) |

## 🎯 O problema
Todo jogador de PvP conhece essa situação: um pack tem a espada perfeita, outro tem a lã mais limpa, e um terceiro tem os corações que você quer. Juntar tudo isso na mão significa abrir vários `.zip`, achar o caminho certo de cada textura (que ainda muda entre versões, como `block/` ou `blocks/` e `item/` ou `items/`) e montar um pack novo do zero.

## ⚙️ Como funciona
1. **Upload:** você envia um ou mais resource packs (`.zip`).
2. **Análise:** o app lê o `pack.mcmeta` (incluindo os códigos de cor `§` do nome do pack) e procura as texturas que conhece em cada pack, aceitando as convenções de caminho antigas e as novas.
3. **Escolha:** cada item mostra, lado a lado, a versão de cada pack e a **Vanilla**, organizados por categoria (Blocos, Minérios, Ferramentas, Armaduras, Itens, Interface). É só clicar na que você quer.
   - Texturas animadas (ex.: Esfera de Fogo) são convertidas em **GIF** a partir do `.mcmeta`.
   - Os ícones de **coração** e **fome** são recortados automaticamente do sprite sheet `gui/icons.png`.
4. **Geração:** o app monta um novo resource pack com as texturas escolhidas e um `pack.mcmeta` próprio, pronto para baixar.
   - A versão do Minecraft (`pack_format`) vem detectada dos packs enviados e pode ser trocada na tela de seleção, da 1.6 à 1.21.4. O app não converte nomes de texturas entre versões, então o ideal é usar a mesma versão dos seus packs.
   - Coração e fome dividem o mesmo `icons.png`: o app monta um só, com cada faixa vinda da fonte escolhida (inclusive em packs HD).

São quase 60 itens suportados: lã, tábuas, pedra, minérios, espadas, picaretas, machados, pás, enxadas, armaduras completas, arco, flecha, maçã dourada, olho do fim, ícones da HUD e mais.

## 🛠️ Tecnologias
Python · Flask · Pillow (processamento de imagem e GIFs) · Jinja2 · Tailwind CSS · JavaScript · pytest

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
As texturas originais do Minecraft **não estão no repositório**, porque são propriedade da Mojang. Sem elas o app funciona, mas a opção **Vanilla** fica sem prévia e não entra no pack final. Para ativá-la, coloque na raiz do projeto um **`default.zip`**: um resource pack com as texturas padrão (a pasta `assets/minecraft/textures` extraída do `.jar` da sua versão do jogo). O app carrega esse arquivo na memória ao iniciar e usa ele tanto nas prévias quanto no pack gerado.

## 🧪 Testes
```bash
pip install -r requirements-dev.txt
python -m pytest tests
```
Os testes não dependem do `default.zip` nem de packs reais: usam texturas falsas geradas na hora.

## 📂 Estrutura
```
app.py                 # Rotas Flask: upload, seleção, geração e download do pack
preview.py             # Mapeamento de texturas, análise dos packs, GIFs e recorte de ícones
templates/             # Páginas (upload, seleção, download), só com Tailwind
tests/                 # Testes automatizados (pytest)
docs/                  # Prints usados neste README
```

## 📌 Próximos passos
- Converter os nomes das texturas entre versões (ex.: `blocks/` da 1.8 para `block/` da 1.13+), para misturar packs de versões diferentes
- Fazer o deploy online para usar sem instalar nada

## 📄 Licença
Distribuído sob a licença MIT. Veja [LICENSE](LICENSE).

> Projeto não oficial, sem vínculo com a Mojang ou a Microsoft. Minecraft é marca registrada da Mojang Studios.
