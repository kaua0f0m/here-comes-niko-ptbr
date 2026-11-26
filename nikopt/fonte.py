"""Acentos nas fontes do jogo.

As fontes TextMeshPro (SDF) do Here Comes Niko! só têm ASCII; sem isso as letras acentuadas
caem numa fonte reserva de traço diferente. Aqui os 24 glifos acentuados (á à â ã é ê í ó ô õ ú,
maiúsculas e ç/Ç) são montados a partir da vírgula e do til da própria fonte, o atlas ganha o
dobro da altura para caber os novos glifos e o material é atualizado.
"""
import numpy as np
from PIL import Image

CH = "áàâãéêíóôõúÁÀÂÃÉÊÍÓÔÕÚçÇ"
# acento: (glifo, espelhar, espaço vertical, deslocamento x)
TIL = ("~", False, 3, 0); CIR = ("cir", False, 3, 0); GRA = ("gra", False, 3, 0); AGU = ("agu", False, 3, 0); CED = (",", False, 2, 1)
MAPA = {"á": ("a", AGU), "à": ("a", GRA), "â": ("a", CIR), "ã": ("a", TIL), "é": ("e", AGU), "ê": ("e", CIR), "í": ("i", AGU),
        "ó": ("o", AGU), "ô": ("o", CIR), "õ": ("o", TIL), "ú": ("u", AGU),
        "Á": ("A", AGU), "À": ("A", GRA), "Â": ("A", CIR), "Ã": ("A", TIL), "É": ("E", AGU), "Ê": ("E", CIR), "Í": ("I", AGU),
        "Ó": ("O", AGU), "Ô": ("O", CIR), "Õ": ("O", TIL), "Ú": ("U", AGU), "ç": ("c", CED), "Ç": ("C", CED)}


def corrigir(objs, fonte):
    """objs: {path_id: objeto} do bundle; fonte: objeto MonoBehaviour da fonte TMP. Retorna False se já tinha acentos."""
    t = fonte.read_typetree()
    if any(c["m_Unicode"] == ord("ã") for c in t["m_CharacterTable"]):
        return False
    ATL = t["m_AtlasTextures"][0]["m_PathID"]; MAT = t["material"]["m_PathID"]
    tex = objs[ATL].read_typetree()
    W = tex["m_Width"]; H = tex["m_Height"]; P = t["m_AtlasPadding"]
    assert tex["m_TextureFormat"] == 1, "atlas em formato inesperado"
    raw = bytes(tex["image data"])
    if len(raw) == W * H:
        A = np.frombuffer(raw, dtype=np.uint8).reshape(H, W).copy()
    else:   # textura guardada em .resS: lê pela imagem (alfa, de cima p/ baixo) e inverte p/ linhas de baixo p/ cima
        A = np.flipud(np.array(objs[ATL].read().image.getchannel("A"))).copy()
        assert A.shape == (H, W)
    gl = {g["m_Index"]: g for g in t["m_GlyphTable"]}
    ch = {c["m_Unicode"]: gl[c["m_GlyphIndex"]] for c in t["m_CharacterTable"]}

    def info(u):
        g = ch[ord(u)]; m = g["m_Metrics"]; r = g["m_GlyphRect"]
        bot = round(m["m_HorizontalBearingY"] - m["m_Height"])
        return dict(bx=round(m["m_HorizontalBearingX"]), top=bot + r["m_Height"], adv=m["m_HorizontalAdvance"], x=r["m_X"], y=r["m_Y"], w=r["m_Width"], h=r["m_Height"])

    def patch(i, flip=False, cut_dot=False):
        x, y, w, h = i["x"], i["y"], i["w"], i["h"]
        pt = np.zeros((h + 2 * P, w + 2 * P), np.uint8)
        y0, y1, x0, x1 = y - P, y + h + P, x - P, x + w + P
        sy0, sx0 = max(y0, 0), max(x0, 0); sy1, sx1 = min(y1, H), min(x1, W)
        pt[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = A[sy0:sy1, sx0:sx1]
        if cut_dot:   # tira o pingo do i antes de pôr o acento
            rows = [(pt[P + r, P:P + w] >= 128).any() for r in range(h)]
            r = h - 1
            while r >= 0 and not rows[r]: r -= 1
            while r >= 0 and rows[r]: r -= 1
            gap_top = r
            while r >= 0 and not rows[r]: r -= 1
            stem_top = r
            cut = stem_top + 1 + (gap_top - stem_top) // 2
            pt[P + cut:, :] = 0
            pt = pt[:P + cut + P, :]
            i = dict(i, h=cut, top=i["top"] - (h - cut))
        if flip:
            pt = pt[:, ::-1].copy()
        return pt, i

    def norm(pt):
        ys, xs = np.where(pt >= 128); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        out = np.zeros((y1 - y0 + 2 * P, x1 - x0 + 2 * P), np.uint8)
        sy0, sx0 = max(y0 - P, 0), max(x0 - P, 0); sy1, sx1 = min(y1 + P, pt.shape[0]), min(x1 + P, pt.shape[1])
        out[sy0 - (y0 - P):sy1 - (y0 - P), sx0 - (x0 - P):sx1 - (x0 - P)] = pt[sy0:sy1, sx0:sx1]
        return out, dict(w=x1 - x0, h=y1 - y0)

    def rot(pt, deg):
        big = np.zeros((pt.shape[0] + 16, pt.shape[1] + 16), np.uint8); big[8:-8, 8:-8] = pt
        return np.array(Image.fromarray(big).rotate(deg, resample=Image.BICUBIC, expand=True))

    def comma_acc(kind):
        pc, _ = patch(info(","))
        if kind == "agu":
            return norm(rot(pc, 12))
        if kind == "gra":
            a, d = norm(rot(pc, 12)); return a[:, ::-1].copy(), d
        L, d = norm(rot(pc, 30)); wl, hl = d["w"], d["h"]; ov = 4   # circunflexo: duas vírgulas inclinadas
        out = np.zeros((L.shape[0], L.shape[1] * 2 - 2 * P - ov), np.uint8)
        out[:, :L.shape[1]] = L; x0 = wl - ov
        out[:, x0:x0 + L.shape[1]] = np.maximum(out[:, x0:x0 + L.shape[1]], L[:, ::-1])
        return out, dict(w=2 * wl - ov, h=hl)

    def compose(base, acc, kind):
        pb, ib = patch(info(base), cut_dot=(base == "i"))
        if acc[0] in ("agu", "gra", "cir"):
            pa, d = comma_acc(acc[0]); ia = dict(w=d["w"], h=d["h"])
        elif acc[0] == "~":
            pa, _ = patch(info("~")); pa, d = norm(pa); ia = dict(w=d["w"], h=d["h"])
        else:
            pa, ia = patch(info(acc[0]), flip=acc[1])
        if acc[0] == "~" and base.islower():
            f = min(1.0, (ib["w"] + 2) / ia["w"])
            pa = np.array(Image.fromarray(pa).resize((max(1, round(pa.shape[1] * f)), max(1, round(pa.shape[0] * f))), Image.BILINEAR))
            ia = dict(ia, w=pa.shape[1] - 2 * P, h=pa.shape[0] - 2 * P)
        bx, bw, bh, btop = ib["bx"], ib["w"], ib["h"], ib["top"]; bbot = btop - bh
        aw, ah = ia["w"], ia["h"]
        ax = bx + bw // 2 - aw // 2 + acc[3]
        abot = bbot + acc[2] - ah if kind == "below" else btop + acc[2]
        xmin = min(bx, ax); xmax = max(bx + bw, ax + aw); ymin = min(bbot, abot); ymax = max(btop, abot + ah)
        cv = np.zeros((ymax - ymin + 2 * P, xmax - xmin + 2 * P), np.uint8)

        def paste(pt, px, pyb):
            ox = px - xmin; oy = pyb - ymin
            cv[oy:oy + pt.shape[0], ox:ox + pt.shape[1]] = np.maximum(cv[oy:oy + pt.shape[0], ox:ox + pt.shape[1]], pt)
        paste(pb, bx, bbot); paste(pa, ax, abot)
        return cv, dict(bx=xmin, top=ymax, w=xmax - xmin, h=ymax - ymin, adv=ib["adv"])

    NH = H * 2
    N = np.zeros((NH, W), np.uint8); N[:H] = A
    cx, cy, rowh = P, H + P, 0
    newg, newc = [], []
    idx = max(gl) + 1
    for c in CH:
        b, a = MAPA[c]
        cv, m = compose(b, a, "below" if a is CED else "above")
        ch_, cw_ = cv.shape
        if cx + cw_ > W:
            cx = P; cy += rowh; rowh = 0
        N[cy - P:cy - P + ch_, cx - P:cx - P + cw_] = cv
        rect = dict(m_X=cx, m_Y=cy, m_Width=m["w"], m_Height=m["h"])
        newg.append({"m_Index": idx, "m_Metrics": {"m_Width": float(m["w"]), "m_Height": float(m["h"]), "m_HorizontalBearingX": float(m["bx"]),
                     "m_HorizontalBearingY": float(m["top"]), "m_HorizontalAdvance": float(m["adv"])},
                     "m_GlyphRect": rect, "m_Scale": 1.0, "m_AtlasIndex": 0, "m_ClassDefinitionType": 0})
        newc.append({"m_ElementType": 1, "m_Unicode": ord(c), "m_GlyphIndex": idx, "m_Scale": 1.0})
        idx += 1; cx += cw_ + 1; rowh = max(rowh, ch_ + 1)

    t["m_GlyphTable"] += newg; t["m_CharacterTable"] += newc
    t["m_UsedGlyphRects"] += [g["m_GlyphRect"] for g in newg]
    t["m_AtlasHeight"] = NH
    fonte.save_typetree(t)
    tex["m_Height"] = NH; tex["m_CompleteImageSize"] = NH * W; tex["image data"] = N.tobytes(); tex["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}
    objs[ATL].save_typetree(tex)
    mt = objs[MAT].read_typetree()
    mt["m_SavedProperties"]["m_Floats"] = [(f[0], float(NH)) if f[0] == "_TextureHeight" else tuple(f) for f in mt["m_SavedProperties"]["m_Floats"]]
    objs[MAT].save_typetree(mt)
    return True
