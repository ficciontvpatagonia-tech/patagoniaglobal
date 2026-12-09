#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera 3 guías de verano (ES) con la estructura de guia-esquel.html:
  notas/guia-playas-patagonia.html
  notas/guia-peninsula-valdes-ballenas.html
  notas/guia-lagos-patagonicos.html
Preview local: NO publica (no toca JSON ni sitemap). Fotos: Wikimedia Commons con crédito."""
import re, os, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
esq = open(f"{BASE}/notas/guia-esquel.html", encoding="utf-8").read()

EXTRA_CSS = """
    .tabla-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin-bottom:8px;}
    .gp-tabla{width:100%;border-collapse:collapse;background:white;border-radius:6px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.07);font-size:14px;}
    .gp-tabla th{background:var(--verde);color:white;text-align:left;padding:12px 14px;font-size:12px;letter-spacing:1px;text-transform:uppercase;}
    .gp-tabla td{padding:12px 14px;border-bottom:1px solid #e8e5e0;vertical-align:top;line-height:1.5;color:#2a2a2a;}
    .gp-tabla tr:last-child td{border-bottom:none;}
    .gp-tabla td:first-child{font-weight:700;color:var(--verde);}
    .nota-oficial{font-size:13px;color:#5a6070;background:#e9f1f6;border-left:4px solid #8ab8d4;padding:12px 16px;border-radius:3px;margin-top:14px;line-height:1.6;}
    .aviso{background:#fff7e6;border:1px solid #f0d9a8;border-left:6px solid #e59500;border-radius:6px;padding:20px 22px;margin:6px 0 16px;box-shadow:0 2px 8px rgba(0,0,0,0.05);}
    .aviso h3{font-family:'Playfair Display',serif;font-size:19px;color:#7a4a00;margin-bottom:8px;}
    .aviso p{font-size:15px;line-height:1.7;color:#3a3a3a;margin:0 0 8px;}
    .aviso p:last-child{margin-bottom:0;}
    .chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 12px;}
    .chip{display:inline-block;background:#eef3f6;color:#1c2d3d;font-size:12px;font-weight:600;padding:4px 10px;border-radius:14px;line-height:1.4;}
    .dato{font-size:14px;line-height:1.6;color:#3a3a3a;margin-top:10px;padding-top:10px;border-top:1px dashed #e0ddd8;}
    .dato strong{color:var(--verde);}
    .credito{font-size:11px;color:#8a8a8a;font-style:italic;margin-top:10px;}
    .credito a{color:#8a8a8a;}
    .hero-cred{position:absolute;right:12px;top:10px;font-size:10px;color:rgba(255,255,255,0.75);text-shadow:0 1px 2px rgba(0,0,0,0.6);}

    .ficha{background:linear-gradient(160deg,#16283a,#1c2d3d 60%,#23405a);color:#e8eef3;border-radius:8px;padding:26px 24px 22px;box-shadow:0 4px 14px rgba(0,0,0,0.15);margin:6px 0 10px;}
    .ficha-top{font-size:10px;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#8ab8d4;}
    .ficha h3{font-family:'Playfair Display',serif;font-size:clamp(24px,3.4vw,34px);color:#fff;margin:4px 0 2px;}
    .ficha .cientifico{font-style:italic;color:#a9c3d6;font-size:14px;margin-bottom:14px;}
    .ficha svg{width:100%;height:auto;display:block;margin:4px 0 6px;}
    .ficha-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:14px 0 18px;}
    .ficha-stat{background:rgba(255,255,255,0.06);border:1px solid rgba(138,184,212,0.25);border-radius:6px;padding:12px 14px;}
    .ficha-stat .n{font-family:'Playfair Display',serif;font-size:24px;font-weight:700;color:#fff;line-height:1.1;}
    .ficha-stat .l{font-size:12px;color:#a9c3d6;margin-top:4px;line-height:1.4;}
    .ficha-cols{display:grid;grid-template-columns:1fr 1fr;gap:18px;}
    .ficha-cols h4{font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#8ab8d4;margin-bottom:8px;}
    .ficha-cols ul{list-style:none;padding:0;margin:0;}
    .ficha-cols li{font-size:14px;line-height:1.55;color:#e8eef3;padding:7px 0;border-bottom:1px solid rgba(255,255,255,0.08);}
    .ficha-cols li:last-child{border-bottom:none;}
    .ficha-cols li strong{color:#fff;}
    .ficha-pie{font-size:11px;color:#8aa3b6;margin-top:14px;font-style:italic;}
    @media(max-width:640px){.ficha-grid{grid-template-columns:1fr 1fr;}.ficha-cols{grid-template-columns:1fr;}}
    .fuentes{font-size:12px;color:#7a7a7a;line-height:1.7;}
    .fuentes a{color:#3a5a7a;}
"""

CREDITS = {  # archivo -> (autor, licencia, página de Commons)
 "las-grutas-cueva-atardecer.webp": ("Bnitezkar", "CC BY-SA 4.0", "File:Playa de Las Grutas. Río Negro. Argentina.jpg"),
 "las-grutas-playa.webp": ("Diegazo2000", "CC BY-SA 4.0", "File:Playa de Las Grutas por D2000.JPG"),
 "puerto-madryn-playas-desde-muelle.webp": ("Banfield", "CC BY-SA 2.5 AR", "File:Puerto Madryn - Vista de las playas desde el muelle Luis Piedrabuena.jpg"),
 "puerto-madryn-costa-golfo-nuevo.webp": ("Paco Martinez", "CC BY-SA 3.0", "File:Vista a una playa en Puerto Madryn..JPG"),
 "rada-tilly-vista-punta-marques.webp": ("Ivotoledo45", "CC BY 4.0", "File:Rada Tilly Marques 2023.jpg"),
 "cabo-dos-bahias-guanaco-pinguinos.webp": ("Dr.Haus", "CC BY-SA 3.0", "File:Guanacos and Magellanic penguins.JPG"),
 "el-condor-playa-marea-baja.webp": ("MrFran55", "CC BY-SA 3.0", "File:Playabalnearioelcondor.JPG"),
 "playa-union-rawson-atardecer.webp": ("Roberto De Los Rios", "CC0", "File:Playa Unión - Rawson Chubut - Patagonia.jpg"),
 "ballena-franca-salto-valdes.webp": ("Hugo Hulsberg", "CC0", "File:Eubalaena australis 98405964.jpg"),
 "ballena-franca-golfo-valdes.webp": ("Fernanda Cabral Jeronimo", "CC BY-SA 4.0", "File:Southern Right Whale - Península Valdés.jpg"),
 "ballena-franca-cola-el-doradillo.webp": ("Robertnegri", "CC BY-SA 4.0", "File:Danzando en el Doradillo.jpg"),
 "ballena-franca-cola-puerto-piramides.webp": ("LOA56", "CC BY-SA 4.0", "File:Puerto Pirámides Argentina.jpg"),
 "ballena-franca-madre-cria.webp": ("Fernanda Cabral Jeronimo", "CC BY-SA 4.0", "File:Mother and calf - Right whale.jpg"),
 "punta-tombo-pinguinos-magallanes.webp": ("Ankara / 99of9", "CC BY-SA 3.0", "File:PuntaTombo2007c.jpg"),
 "elefantes-marinos-valdes.webp": ("Eberhardt TRAVEL", "CC BY 3.0", "File:Seeelefanten Halbinsel Valdes.jpg"),
 "caleta-valdes-panoramica.webp": ("Calamarcito", "CC BY-SA 4.0", "File:Caleta Valdes.jpg"),
 "lago-puelo-turquesa.webp": ("flopisubmarina", "CC BY 2.0", "File:Lago Puelo (2731008045).jpg"),
 "lago-general-carrera-costa-sur.webp": ("Abbagliati", "CC BY-SA 4.0", "File:Lago General Carrera Febrero 2017.jpg"),
 "capilla-de-marmol-general-carrera.webp": ("Jpmorenosanchez", "CC BY-SA 4.0", "File:Lago General Carrera - Capillas de Mármol.jpg"),
 "san-martin-de-los-andes-playa-lacar.webp": ("Nsimean", "CC0", "File:Playa san martin de los andes lago lacar.jpg"),
 "lago-traful-vista.webp": ("Juan José Cardozo", "CC BY-SA 4.0", "File:Vista Lago Traful.jpg"),
 "lago-futalaufquen.webp": ("Endosimbiosis", "CC BY-SA 4.0", "File:Lago Futalaufquen-2020.jpg"),
 "lago-correntoso.webp": ("Azahel", "CC BY-SA 3.0", "File:Lago Correntoso Playa.JPG"),
 "lago-todos-los-santos-navegacion.webp": ("Draceane", "CC BY-SA 4.0", "File:Lago Todos los Santos, 2019 (04).jpg"),
 "petrohue-lago-todos-los-santos-osorno.webp": ("Carlos Teixidor Cadenas", "CC BY 4.0", "File:El lago Todos los Santos, Región de Los Lagos, Chile.jpg"),
 "chiloe-islotes-punihuil.webp": ("Rjcastillo", "CC BY-SA 4.0", "File:Islotes de Puñihuil A74117620240109.jpg"),
 "frutillar-lago-llanquihue-osorno.webp": ("Sauri1983", "CC BY-SA 4.0", "File:Lago Llanquihue y Volcán Osorno, Frutillar.jpg"),
}
PARTS = {}
FOLDER = {k: ("FAUNA" if (k.startswith("ballena") or k.startswith("punta-tombo") or k.startswith("elefantes")) else "CIUDADES") for k in CREDITS}

def ruta(f):
    if f not in FOLDER:
        return f"fotos/{'FAUNA' if os.path.exists(f'{BASE}/fotos/FAUNA/{f}') else 'CIUDADES'}/{f}"
    return f"fotos/{FOLDER[f]}/{f}"

def cred(f):
    if f not in CREDITS:
        return ""
    a, lic, page = CREDITS[f]
    url = "https://commons.wikimedia.org/wiki/" + page.replace(" ", "_")
    return f'<div class="credito">Foto: {a} / <a href="{url}" target="_blank" rel="noopener">Wikimedia Commons</a> ({lic})</div>'

def img(f, alt):
    return f'<div class="foto-ratio"><img src="../{ruta(f)}" alt="{alt}" loading="lazy"/></div>'

def card(f, alt, h, chips, p, dato=""):
    ch = "".join(f'<span class="chip">{c}</span>' for c in chips)
    d = f'<div class="dato">{dato}</div>' if dato else ""
    top = img(f, alt) if f else ""
    return f'''    <div class="guia-item">
      {top}
      <div class="guia-item-body">
        <h3>{h}</h3>
        <div class="chips">{ch}</div>
        <p>{p}</p>{d}
        {cred(f) if f else ""}
      </div>
    </div>
'''

def tabla(cols, rows, nota=""):
    th = "".join(f"<th>{c}</th>" for c in cols)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    n = f'<div class="nota-oficial">{nota}</div>' if nota else ""
    return f'<div class="tabla-scroll"><table class="gp-tabla"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>{n}'

def cuando(cards):
    out = '<div class="cuando-grid">'
    for mes, t, p in cards:
        out += f'<div class="cuando-card"><div class="mes">{mes}</div><div class="titulo-cuando">{t}</div><p>{p}</p></div>'
    return out + "</div>"

def llegar(items):
    out = '<div class="llegar-grid">'
    for ic, h, p in items:
        out += f'<div class="llegar-item"><div class="icono">{ic}</div><h4>{h}</h4><p>{p}</p></div>'
    return out + "</div>"

def comer(items, nota):
    out = '<div class="comer-grid">'
    for h, d, p in items:
        out += f'<div class="comer-item"><div class="comer-item-body"><h4>{h}</h4><div class="comer-dir">{d}</div><p>{p}</p></div></div>'
    return out + f'</div><div class="nota-oficial">{nota}</div>'

def consejos(items):
    return '<div class="consejo-grid">' + "".join(f'<div class="consejo-item">{c}</div>' for c in items) + "</div>"

def seccion(h2, html):
    return f'''  <div class="guia-seccion">
    <h2>{h2}</h2>
    {html}
  </div>
'''

def rel(cards):
    out = '''  <div class="relacionadas">
    <div class="relacionadas-titulo">También te puede interesar</div>
    <div class="relacionadas-grid">
'''
    for href, imgsrc, tag, t in cards:
        out += f'''      <a class="rel-card" href="{href}">
        <img class="rel-img" src="https://globalpatagonia.org/{imgsrc}" alt="{t}"/>
        <div class="rel-body"><div class="rel-tag">{tag}</div><div class="rel-titulo">{t}</div></div>
      </a>
'''
    return out + "    </div>\n  </div>\n"

def build(slug, title, desc, hero, hero_alt, tag, titulo, tagline, ld_name, keywords, intro, cuerpo, fuentes, hero_pos=None, hero_h=None):
    head = esq[:esq.index('<div class="hero">')]
    head = head.replace("Esquel: guía de viaje — La puerta de la Patagonia — GLOBALpatagonia", title)
    head = re.sub(r'Esquel es una ciudad tranquila[^"]*?Trevelin\.', desc.replace("\\", ""), head)
    head = head.replace("guia-esquel", slug)
    habs = "https://globalpatagonia.org/" + ruta(hero)
    head = head.replace("https://globalpatagonia.org/fotos/CIUDADES/esquel-trochita-nieve.webp", habs)
    head = head.replace("https://globalpatagonia.org/fotos/CIUDADES/esquel-trochita-nieve.jpg", habs)
    import subprocess
    w, h = subprocess.check_output(["magick", "identify", "-format", "%w %h", f"{BASE}/{ruta(hero)}"]).decode().split()
    head = head.replace('<meta property="og:image:width" content="786"/>', f'<meta property="og:image:width" content="{w}"/>')
    head = head.replace('<meta property="og:image:height" content="366"/>', f'<meta property="og:image:height" content="{h}"/>')
    head = head.replace('"@type":"TouristDestination","name":"Esquel"', f'"@type":"TouristDestination","name":{json.dumps(ld_name, ensure_ascii=False)}')
    # keywords del JSON-LD de Esquel (si existen) -> propias
    head = re.sub(r'"keywords":"[^"]*"', '"keywords":' + json.dumps(keywords, ensure_ascii=False), head)
    head = head.replace("  </style>", EXTRA_CSS + "  </style>", 1)
    if hero in CREDITS:
        a, lic, page = CREDITS[hero]
        hcred = f'<div class="hero-cred">Foto: {a} / Wikimedia Commons ({lic})</div>'
    else:
        hcred = ""
    hst = f' style="height:{hero_h};"' if hero_h else ""
    hero_html = f'''<div class="hero"{hst}>
  <img src="../{ruta(hero)}" alt="{hero_alt}"{f' style="object-position:{hero_pos};"' if hero_pos else ""}/>
  {hcred}
  <div class="hero-overlay">
    <div class="hero-tag">{tag}</div>
    <h1 class="hero-titulo">{titulo}</h1>
    <div class="hero-tagline">{tagline}</div>
  </div>
</div>

<div class="container">
  <a href="../" class="volver">← Inicio</a>
    <div class="lang-switcher">
      <a href="{slug}.html" class="active">ES</a>
      <a href="{slug}-en.html">EN</a>
      <a href="{slug}-pt.html">PT</a>
      <a href="{slug}-zh.html">中文</a>
    </div>

  <p class="guia-intro">{intro}</p>

'''
    pie = f'''  <div class="guia-seccion">
    <h2>Fuentes y fotos</h2>
    <p class="fuentes">{fuentes} Las fotos de Wikimedia Commons tienen licencia libre y su crédito figura debajo de cada una.</p>
  </div>
'''
    tail_body = '''
  <div class="compartir-bloque" id="compartir-bloque"></div>
  <a href="../#sec-turismo" class="ver-mas">← Más guías en GLOBALpatagonia</a>
</div>

'''
    tail = esq[esq.index('<div class="divider-footer">'):]
    out = head + hero_html + cuerpo + pie + tail_body + tail
    PARTS[slug] = dict(body=hero_html + cuerpo + pie + tail_body, hero=hero, w=w, h=h, ld_name=ld_name, keywords=keywords)
    open(f"{BASE}/notas/{slug}.html", "w", encoding="utf-8").write(out)
    print("OK", slug, len(out))

def generar(solo=None, escribir=True):
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import _textos_verano_2027_es as T
    for g in T.GUIAS:
        d = g(sys.modules[__name__])
        if solo and d["slug"] != solo:
            continue
        build(**d)

if __name__ == "__main__":
    generar()
