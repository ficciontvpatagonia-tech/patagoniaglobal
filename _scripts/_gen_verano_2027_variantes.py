#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EN/PT/ZH de las guías de verano 2027 a partir del cuerpo ES + traducciones propias (segmentos alineados).
Uso: python3 _gen_verano_2027_variantes.py <slug> [dump]
  dump -> escribe los segmentos ES numerados (para traducir). Sin dump -> genera las 3 variantes.
Preview local: NO publica."""
import re, os, sys, json, html as H, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gen_verano_2027_es as G
BASE = G.BASE
FLAG = {"en": "EN", "pt": "PT", "zh": "中文"}
SEG_RE = re.compile(r'>([^<>]+)<|alt="([^"]+)"|aria-label="([^"]+)"')

def segmentos(body):
    out = []
    for m in SEG_RE.finditer(body):
        t = next(g for g in m.groups() if g is not None)
        if t.strip():
            out.append(t.strip())
    return out

def traducir(body, tr):
    i = [0]
    def f(m):
        g = m.groups(); t = next(x for x in g if x is not None)
        if not t.strip():
            return m.group(0)
        k = i[0]; i[0] += 1
        new = tr[k]
        if new is None:
            return m.group(0)
        if g[0] is not None:
            lead = t[:len(t) - len(t.lstrip())]; trail = t[len(t.rstrip()):]
            return ">" + lead + new + trail + "<"
        attr = "alt" if g[1] is not None else "aria-label"
        return f'{attr}="' + H.escape(new, quote=True) + '"'
    out = SEG_RE.sub(f, body)
    assert i[0] == len(tr), (i[0], len(tr))
    return out

def main(slug, dump=False):
    G.generar(solo=slug)
    P = G.PARTS[slug]
    segs = segmentos(P["body"])
    if dump:
        for k, s in enumerate(segs):
            print(f"{k}\t{s}")
        return
    T = importlib.import_module("_tr_" + slug.replace("-", "_"))
    for lang in ("en", "pt", "zh"):
        tr = getattr(T, lang.upper())
        assert len(tr) == len(segs), (lang, len(tr), len(segs))
        title, desc = T.META[lang]
        esq = open(f"{BASE}/notas/guia-esquel-{lang}.html", encoding="utf-8").read()
        head = esq[:esq.index('<div class="hero">')]
        old_title = re.search(r"<title>(.*?)</title>", head).group(1)
        old_desc = re.search(r'<meta name="description" content="(.*?)"/>', head).group(1)
        head = head.replace(old_title, H.escape(title, quote=False)).replace(old_desc, H.escape(desc))
        head = re.sub(r'("headline":\s*)"[^"]*"', lambda m: m.group(1) + json.dumps(title, ensure_ascii=False), head)
        head = head.replace("guia-esquel", slug)
        habs = "https://globalpatagonia.org/" + G.ruta(P["hero"])
        head = re.sub(r"https://globalpatagonia\.org/fotos/CIUDADES/esquel-trochita-nieve\.(webp|jpg)", habs, head)
        head = re.sub(r'<meta property="og:image:width" content="\d+"/>', f'<meta property="og:image:width" content="{P["w"]}"/>', head)
        head = re.sub(r'<meta property="og:image:height" content="\d+"/>', f'<meta property="og:image:height" content="{P["h"]}"/>', head)
        head = re.sub(r'"name":\s*"Esquel"', '"name": ' + json.dumps(T.LD_NAME[lang], ensure_ascii=False), head)
        head = re.sub(r'"keywords":\s*"[^"]*"', '"keywords": ' + json.dumps(T.KEYWORDS[lang], ensure_ascii=False), head)
        head = re.sub(r'("description":\s*)"[^"]*"', lambda m: m.group(1) + json.dumps(desc, ensure_ascii=False), head, count=1)
        head = head.replace("  </style>", G.EXTRA_CSS + "  </style>", 1)
        rest = re.findall(r".{40}Esquel.{40}", head)
        assert not rest, rest
        body = traducir(P["body"], tr)
        body = body.replace(' class="active">ES', '>ES').replace(f'-{lang}.html">{FLAG[lang]}', f'-{lang}.html" class="active">{FLAG[lang]}')
        # links internos a la variante del mismo idioma si existe
        def rel(m):
            base = m.group(1)
            return f'href="{m.group(0)[6:m.start(1)-m.start(0)]}{base}-{lang}.html"' if os.path.exists(f"{BASE}/notas/{base}-{lang}.html") else m.group(0)
        body = re.sub(r'href="(?:/notas/)?([a-z0-9-]+)\.html"', lambda m: m.group(0).replace(m.group(1) + ".html", m.group(1) + f"-{lang}.html") if (os.path.exists(f"{BASE}/notas/{m.group(1)}-{lang}.html") or m.group(1) in T.HERMANAS) else m.group(0), body)
        body = body.replace('href="../#sec-turismo"', 'href="../#sec-turismo"')
        tail = esq[esq.index('<div class="divider-footer">'):]
        out = head + body + tail
        p = f"{BASE}/notas/{slug}-{lang}.html"
        open(p, "w", encoding="utf-8").write(out)
        print("OK", p, len(out))

if __name__ == "__main__":
    main(sys.argv[1], dump=len(sys.argv) > 2 and sys.argv[2] == "dump")
