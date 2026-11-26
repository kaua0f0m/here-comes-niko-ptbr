# Here Comes Niko! — Tradução PT-BR

Tradução para português do Brasil do jogo **Here Comes Niko!** (Frog Vibes, Steam).

> Tradução de fãs, sem fins lucrativos e sem vínculo com a Frog Vibes, **feita por IA (Claude Code, Sonnet) e testada no jogo pelo criador**. Você precisa ter o jogo original na Steam; o instalador **não contém nem distribui nenhum arquivo do jogo**, ele altera a sua cópia local.

## O que está traduzido

- Todos os diálogos do jogo: as 722 falas de todas as fases, da casa, do trem e os textos gerais.
- **Acentos funcionando no jogo:** as fontes originais só têm letras sem acento, então o instalador monta `á à â ã é ê í ó ô õ ú ç` (e as maiúsculas) com os próprios traços de cada fonte (Frog Scribble, Sniglet, Milkshake, Vanilla, Pixel e Bubblegum).
- Os nomes de personagens e lugares ficam em inglês, como no original.

## Instalação (Windows)

1. Baixe o `HereComesNiko-PTBR-vX.Y.Z.zip` na aba **Releases** e extraia.
2. Feche o jogo.
3. Execute `Instalar-HereComesNiko-PTBR.exe` e escolha **1 — Instalar**. Leva de 1 a 2 minutos.
4. Abra o jogo normalmente pela Steam, com o idioma em **English** (a tradução fica no lugar do inglês).

O instalador encontra o jogo sozinho (biblioteca Steam); se não achar, ele pede a pasta que contém `Here Comes Niko!.exe`.

**Desinstalar:** rode o instalador de novo e escolha **2 — Restaurar**, ou use *Propriedades > Arquivos instalados > Verificar integridade* na Steam.

**Depois de uma atualização do jogo:** rode o instalador de novo. Ele percebe que a Steam trocou os arquivos, refaz o backup e procura os textos mesmo se os arquivos mudarem de nome. Falas novas que a tradução ainda não tem aparecem em inglês.

### Aviso do Windows / antivírus

O `.exe` não é assinado digitalmente (assinatura custa caro para projetos de fãs). O Windows SmartScreen pode mostrar "O Windows protegeu o computador": clique em **Mais informações > Executar assim mesmo**. Alguns antivírus marcam programas empacotados com PyInstaller por engano. Se preferir não rodar o `.exe`, use o código-fonte abaixo, que faz exatamente a mesma coisa.

## Rodando pelo código-fonte

Requer Python 3.11+ no Windows.

```bash
pip install -r requirements.txt
python instalar.py                 # menu interativo
python instalar.py instalar --jogo "C:\Program Files (x86)\Steam\steamapps\common\Here Comes Niko"
python instalar.py restaurar
```

Para gerar o `.exe`: `compilar.bat`.

## Como funciona

| Etapa | O que faz |
|---|---|
| Textos | O jogo usa Addressables (Unity). As falas ficam em TextAssets `Text<Lugar>_en` dentro dos bundles de `StreamingAssets/aa/StandaloneWindows64`. O instalador troca cada fala pela tradução de `dados/` (casando pela chave e pela ordem) e regrava os bundles. |
| Fontes | Compõe os glifos acentuados a partir da vírgula e do til das próprias fontes TextMeshPro (SDF), dobra a altura do atlas e atualiza o material. |
| Catálogo | O `catalog.json` guarda o CRC de cada bundle; como os bundles mudaram, os CRCs são zerados (mesmo tamanho, só os dígitos trocados) para o jogo aceitar os arquivos. |

Os originais ficam em `_backup_ptbr` dentro da pasta do jogo (cerca de 1 GB, porque os bundles são grandes).

## Problemas conhecidos

- Textos desenhados dentro de imagens (como o logo) não foram traduzidos.
- As fontes KTEGAKI e mikiyu (usadas no japonês) não foram mexidas.
- Testado na build `12160917` da Steam. Atualizações do jogo podem exigir uma nova versão da tradução.

## Créditos

- Criador: [kaua0f0m](https://kaua0f0m.github.io/here-comes-niko.html)
- Tradução: Claude Code (Sonnet), modelo de IA da Anthropic, com testes no jogo pelo criador
- Jogo original: Frog Vibes

Código do instalador: licença MIT (`LICENSE`). Textos traduzidos: CC BY-NC 4.0 (`LICENSE-TRADUCAO.txt`).
