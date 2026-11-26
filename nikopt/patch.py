"""Grava a tradução nos bundles (Addressables) do jogo e libera o catálogo."""
import glob
import json
import os
import re

from .core import AA, BUNDLES, carregar_dados, ler_texto
from . import fonte

# fontes TextMeshPro que ganham acentos, e em qual bundle elas estavam na build testada
FONTES = {"a4dc630e50c85f608dd3df9197c8c340.bundle": ["Frog Scribble SDF", "Sniglet", "Milkshake", "Vanilla", "Pixel"],
          "447be39b0b20a658df43e620b3af7f60.bundle": ["Bubblegum"]}
NOMES_FONTES = {n for ns in FONTES.values() for n in ns}


def _textos():
    """{nome do TextAsset: texto traduzido} para cada arquivo em dados/."""
    out = {}
    for n in carregar_dados("_bundles.json"):
        if n.endswith("_en"):
            out[n] = ler_texto(n + ".json")
    return out


def _mesclar(original, traduzido):
    """Usa a ordem e as chaves do arquivo do jogo; troca só o que existe na tradução.
    Assim, se uma atualização trouxer falas novas, elas aparecem em inglês em vez de sumir."""
    try:
        o = json.loads(original); t = json.loads(traduzido)
    except ValueError:
        return traduzido
    # a mesma chave pode aparecer várias vezes (ex.: BugQuest), então casa pela ordem de aparição de cada chave
    tr, vistos = {}, {}
    for i in t.get("items", []):
        k = i["key"]; n = vistos[k] = vistos.get(k, 0) + 1
        tr[(k, n)] = i["value"]
    vistos = {}
    for i in o.get("items", []):
        k = i.get("key"); n = vistos[k] = vistos.get(k, 0) + 1
        if (k, n) in tr:
            i["value"] = tr[(k, n)]
    return json.dumps(o, ensure_ascii=False)


def _alvos(game, textos, log):
    """{bundle: (textos, fontes)} — usa os nomes da build testada; se algum sumiu, procura em todos."""
    pasta = os.path.join(game, *BUNDLES.split("/"))
    idx = carregar_dados("_bundles.json")
    alvos = {}
    for n in textos:
        for b in idx.get(n, []):
            alvos.setdefault(b, [set(), set()])[0].add(n)
    for b, ns in FONTES.items():
        alvos.setdefault(b, [set(), set()])[1].update(ns)
    if all(os.path.isfile(os.path.join(pasta, b)) for b in alvos):
        return alvos
    log("  Os arquivos do jogo mudaram de nome (atualização?). Procurando os textos e as fontes em todos os bundles...")
    import UnityPy
    alvos = {}
    for f in sorted(glob.glob(os.path.join(pasta, "*.bundle"))):
        try:
            e = UnityPy.load(f)
        except Exception:
            continue
        for o in e.objects:
            if o.type.name == "TextAsset":
                nome = o.peek_name() if hasattr(o, "peek_name") else o.read().m_Name
                if nome in textos:
                    alvos.setdefault(os.path.basename(f), [set(), set()])[0].add(nome)
            elif o.type.name == "MonoBehaviour":
                try:
                    tt = o.read_typetree()
                except Exception:
                    continue
                if tt.get("m_Name") in NOMES_FONTES and "m_GlyphTable" in tt:
                    alvos.setdefault(os.path.basename(f), [set(), set()])[1].add(tt["m_Name"])
    return alvos


def aplicar_bundles(bk, log=print):
    import UnityPy
    textos = _textos()
    alvos = _alvos(bk.game, textos, log)
    feitos_txt, feitos_fonte = set(), set()
    for i, (b, (nomes, fontes)) in enumerate(sorted(alvos.items()), 1):
        rel = BUNDLES + "/" + b
        orig = bk.original(rel)
        e = UnityPy.load(orig)
        objs = {o.path_id: o for o in e.objects}
        for o in e.objects:
            if o.type.name == "TextAsset" and nomes:
                d = o.read()
                if d.m_Name in nomes:
                    atual = d.m_Script if isinstance(d.m_Script, str) else bytes(d.m_Script).decode("utf-8")
                    d.m_Script = _mesclar(atual, textos[d.m_Name])
                    d.save(); feitos_txt.add(d.m_Name)
            elif o.type.name == "MonoBehaviour" and fontes:
                try:
                    tt = o.read_typetree()
                except Exception:
                    continue
                if tt.get("m_Name") in fontes and "m_GlyphTable" in tt:
                    fonte.corrigir(objs, o); feitos_fonte.add(tt["m_Name"])
        with open(bk.atual(rel), "wb") as f:
            f.write(e.file.save(packer="lz4"))
        bk.registrar(rel)
        log(f"  [{i}/{len(alvos)}] {b[:12]}...  {len(nomes)} texto(s), {len(fontes)} fonte(s)")
    faltou = set(textos) - feitos_txt
    if faltou:
        log("  Aviso: não encontrei estes textos no jogo: " + ", ".join(sorted(faltou)))
    faltou = NOMES_FONTES - feitos_fonte
    if faltou:
        log("  Aviso: não encontrei estas fontes (alguns acentos podem sair em outra fonte): " + ", ".join(sorted(faltou)))


def liberar_catalogo(bk, log=print):
    """O catálogo do Addressables guarda o CRC de cada bundle; com os bundles alterados o jogo recusaria
    carregá-los. Zera os CRCs (troca os dígitos por 0 + espaços, mantendo o mesmo tamanho)."""
    rel = AA + "/catalog.json"
    orig = bk.original(rel)
    texto = open(orig, encoding="utf-8", newline="").read()
    velho = json.loads(texto)["m_ExtraDataString"]
    import base64
    raw = base64.b64decode(velho)
    pad = re.compile(rb'"\x00m\x00_\x00C\x00r\x00c\x00"\x00:\x00((?:[0-9]\x00)+)')
    n = 0

    def zera(m):
        nonlocal n
        n += 1
        k = len(m.group(1)) // 2
        return m.group(0)[:len(m.group(0)) - len(m.group(1))] + b"0\x00" + b" \x00" * (k - 1)
    raw = pad.sub(zera, raw)
    novo = base64.b64encode(raw).decode("ascii")
    assert texto.count(velho) == 1 and len(novo) == len(velho)
    with open(bk.atual(rel), "w", encoding="utf-8", newline="") as f:   # troca só esse trecho; o resto do arquivo fica igual
        f.write(texto.replace(velho, novo))
    bk.registrar(rel)
    log(f"  {n} verificações de CRC desligadas no catálogo")
