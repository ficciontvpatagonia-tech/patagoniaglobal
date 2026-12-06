#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Replanteo (dic 2026) de notas/guia-patagonia-argentina-chile(.html/-en.html):
una sola Patagonia, los dos países en un mismo viaje. Mantiene URL y secciones existentes y suma:
recuadro 'una sola Patagonia', itinerarios de 2 semanas día por día, Cruce Andino, tabla completa de
pasos de frontera + qué saber antes de cruzar, preguntas frecuentes (FAQPage) y aviso de salud.
Corrige: cargo de cruce de auto (~USD 50-100, desactualizado), entrada Torres del Paine (~USD 35, sin confirmar),
'peso argentino vs peso chileno'.
Uso: python3 _replantear_guia_arg_chile.py <carpeta_destino>   (por defecto escribe en notas/)"""
import os, re, sys, json, html as H
import _textos_guia_arg_chile as X
import _textos_guia_arg_chile_pt_zh as PZ
X.T.update(PZ.T)

BASE = X.BASE
SLUG = "guia-patagonia-argentina-chile"

CSS = """
    .una-sola{background:var(--verde);color:white;border-radius:6px;padding:22px 26px;margin:0 0 36px;box-shadow:0 2px 10px rgba(0,0,0,0.12);}
    .una-sola .us-tag{font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#8ab8d4;margin-bottom:8px;}
    .una-sola p{font-size:16px;line-height:1.7;margin:0 0 8px;color:rgba(255,255,255,0.92);}
    .una-sola p:last-child{margin:0;}
    .tabla-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;}
    .gp-tabla{width:100%;border-collapse:collapse;background:white;border-radius:6px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.07);font-size:14px;}
    .gp-tabla th{background:var(--verde);color:white;text-align:left;padding:12px 14px;font-size:12px;letter-spacing:1px;text-transform:uppercase;}
    .gp-tabla td{padding:12px 14px;border-bottom:1px solid #e8e5e0;vertical-align:top;line-height:1.5;color:#2a2a2a;}
    .gp-tabla tr:last-child td{border-bottom:none;}
    .gp-tabla td:first-child{font-weight:700;color:var(--verde);}
    .itin-card{background:white;border-radius:6px;box-shadow:0 2px 8px rgba(0,0,0,0.07);overflow:hidden;margin-bottom:22px;}
    .itin-card img{width:100%;height:260px;object-fit:cover;display:block;}
    .itin-head{padding:18px 22px 6px;}
    .itin-head h3{font-family:'Playfair Display',serif;font-size:22px;color:var(--verde);margin-bottom:6px;}
    .itin-chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:6px;}
    .itin-chip{background:#e9f1f6;color:#1c2d3d;font-size:12px;font-weight:600;padding:4px 10px;border-radius:12px;}
    .itin-card .gp-tabla{box-shadow:none;border-radius:0;}
    .itin-pie{font-size:14px;color:#5a6070;padding:12px 22px 18px;line-height:1.6;}
    .faq-item{background:white;border-radius:6px;padding:18px 22px;margin-bottom:12px;box-shadow:0 2px 6px rgba(0,0,0,0.06);}
    .faq-item h3{font-family:'Playfair Display',serif;font-size:18px;color:var(--verde);margin-bottom:6px;}
    .faq-item p{font-size:15px;line-height:1.7;color:#3a3a3a;margin:0;}
    .nota-oficial{font-size:13px;color:#5a6070;background:#e9f1f6;border-left:4px solid #8ab8d4;padding:12px 16px;border-radius:3px;margin-top:14px;line-height:1.6;}
    .cruce-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;}
    .cruce-item{background:white;border-radius:6px;padding:16px 18px;box-shadow:0 2px 6px rgba(0,0,0,0.06);font-size:15px;line-height:1.6;color:#2a2a2a;}
    .aviso-salud{background:#fff7e6;border:1px solid #f0d9a8;border-left:6px solid #e59500;border-radius:6px;padding:22px 24px;margin-top:6px;box-shadow:0 2px 8px rgba(0,0,0,0.05);}
    .aviso-salud h3{font-family:'Playfair Display',serif;font-size:20px;color:#7a4a00;margin-bottom:10px;}
    .aviso-salud p{font-size:15px;line-height:1.7;color:#3a3a3a;margin:0 0 10px;}
    .aviso-salud ul{margin:6px 0 12px 20px;}
    .aviso-salud li{font-size:15px;line-height:1.65;color:#3a3a3a;margin-bottom:6px;}
    .aviso-salud .fin{font-size:13px;color:#7a5a20;margin:10px 0 0;}
    @media(max-width:600px){.itin-card img{height:190px;}.cruce-grid{grid-template-columns:1fr;}}
"""

# ---- textos propios del replanteo (el resto viene de _textos_guia_arg_chile)
R = {
 "es": dict(
   title="Patagonia Argentina y Chile: los dos países en un solo viaje, con itinerarios de 2 semanas (Guía 2026–27)",
   hero="Patagonia Argentina y Chile: los dos países en un solo viaje (2026–27)",
   desc="Una sola Patagonia, dos países, un mismo viaje: itinerarios de 2 semanas día por día, pasos de frontera, Cruce Andino, cómo llegar, parques nacionales y preguntas frecuentes.",
   us_tag="Una sola Patagonia",
   us=["¿Argentina o Chile? <strong>Las dos.</strong> La cordillera es la frontera, pero la región es una sola: El Calafate y Puerto Natales están a unas 4 a 7 horas de bus; Bariloche y Puerto Varas, a unas 6 a 7.",
       "<strong>Con dos semanas</strong> recorrés los dos lados en un mismo viaje: más abajo tenés dos itinerarios armados, día por día."],
   s_itin="Dos semanas, un solo viaje: itinerarios día por día",
   border_h="Cruces de frontera en la Patagonia",
   faq0=("¿Conviene visitar la Patagonia argentina o la chilena?", "Las dos, en el mismo viaje. Es una sola región: del lado argentino están los glaciares más accesibles y el trekking de un día en El Chaltén; del chileno, Torres del Paine, los fiordos y la Carretera Austral. La frontera se cruza en pocas horas de bus."),
   renta_old=re.compile(r"pagar un cargo \(~USD 50–100\)\."),
   renta_new="pagar un cargo extra, que cambia según la empresa y la ciudad: pedí el precio total por escrito. Más detalles en el <a href='guia-circuito-austral.html'>Circuito Austral</a>.",
   tdp_old="Entrada: ~USD 35 (temporada alta).", tdp_new="Entrada paga: se compra online con anticipación en pasesparques.cl.",
   peso_old="Peso argentino vs peso chileno — conviene llevar ambos.", peso_new="Peso argentino y peso chileno — conviene llevar ambos.",
 ),
 "en": dict(
   title="Patagonia Argentina Chile Travel: Both Countries in One Trip, with 2-Week Itineraries (2026–27 Guide)",
   hero="Patagonia Argentina Chile Travel: Both Countries in One Trip (2026–27 Guide)",
   desc="One Patagonia, two countries, one trip: 2-week itineraries day by day, border crossings, the Andean Lakes Crossing, how to get there, national parks and FAQs.",
   us_tag="One Patagonia",
   us=["Argentina or Chile? <strong>Both.</strong> The Andes are the border, but the region is one: El Calafate and Puerto Natales are about 4 to 7 hours apart by bus; Bariloche and Puerto Varas, about 6 to 7.",
       "<strong>With two weeks</strong> you can see both sides in a single trip: below are two ready-made itineraries, day by day."],
   s_itin="Two weeks, one trip: day-by-day itineraries",
   border_h="Border Crossings in Patagonia (Argentina–Chile)",
   faq0=("Should I visit Argentine or Chilean Patagonia?", "Both, in the same trip. It is one region: the Argentine side has the most accessible glaciers and the day hikes of El Chaltén; the Chilean side has Torres del Paine, the fjords and the Carretera Austral. The border is only a few hours away by bus."),
   renta_old=re.compile(r"pay a fee \(~USD 50[–-]100\)\."),
   renta_new="pay an extra fee, which varies by company and city: ask for the total price in writing. More details in the <a href='guia-circuito-austral-en.html'>Austral Circuit</a>.",
   tdp_old="Entry fee: ~USD 35 (high season).", tdp_new="Entry fee applies: buy it online in advance at pasesparques.cl.",
   peso_old="Argentine peso vs Chilean peso — it's worth carrying both.", peso_new="Argentine peso and Chilean peso — it's worth carrying both.",
 ),
}
R.update(PZ.R)


def bloques(lang):
    t, r = X.T[lang], R[lang]
    una = f'''
  <div class="una-sola">
    <div class="us-tag">{r["us_tag"]}</div>
    {"".join(f"<p>{p}</p>" for p in r["us"])}
  </div>
'''
    c = t["ruta_cols"]; cards = ""
    for x in t["rutas"]:
        chips = "".join(f'<span class="itin-chip">{k}</span>' for k in x["chips"])
        fl = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in x["filas"])
        cards += f'''<div class="itin-card">
<img src="../fotos/CIUDADES/{x["img"]}" alt="{x["alt"]}" loading="lazy"/>
<div class="itin-head"><h3>{x["h"]}</h3><div class="itin-chips">{chips}</div></div>
<div class="tabla-scroll"><table class="gp-tabla"><thead><tr><th>{c[0]}</th><th>{c[1]}</th><th>{c[2]}</th></tr></thead><tbody>{fl}</tbody></table></div>
<div class="itin-pie">{x["pie"]}</div>
</div>
'''
    itin = f'''
<section class="guia-seccion" id="itinerarios">
<h2>{r["s_itin"]}</h2>
<p class="sec-intro">{t["rutas_intro"]}</p>
{cards}<h3>{t["s_cruce"]}</h3>
<p>{t["cruce"]}</p>
</section>
'''
    ph = t["pasos_head"]
    pf = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in t["pasos"])
    cons = "".join(f'<div class="cruce-item">{k}</div>' for k in t["frontera"])
    titulo_border = r["border_h"]
    border = f'''<section class="guia-seccion" id="border">
<h2>{titulo_border}</h2>
<div class="tabla-scroll"><table class="gp-tabla">
<thead><tr><th>{ph[0]}</th><th>{ph[1]}</th><th>{ph[2]}</th></tr></thead>
<tbody>{pf}</tbody>
</table></div>
<div class="nota-oficial">{t["pasos_nota"]}</div>
<h3>{t["s_frontera"]}</h3>
<div class="cruce-grid">{cons}</div>
</section>
'''
    faqs = [r["faq0"]] + t["faq"][1:]
    faq = "".join(f'<div class="faq-item"><h3>{q}</h3><p>{a}</p></div>' for q, a in faqs)
    sal = "".join(f"<li>{k}</li>" for k in t["salud"])
    extra = f'''<section class="guia-seccion" id="faq">
<h2>{t["s_faq"]}</h2>
{faq}
</section>

<section class="guia-seccion" id="salud">
<h2>{t["s_salud"]}</h2>
<div class="aviso-salud">
<h3>{t["salud_h"]}</h3>
<p>{t["salud_p"]}</p>
<ul>{sal}</ul>
<p class="fin">{t["salud_fin"]}</p>
</div>
</section>

'''
    return una, itin, border, extra, faqs


def rehacer(lang, src):
    r = R[lang]
    s = src
    old_title = re.search(r"<title>(.*?)</title>", s).group(1)
    old_desc = re.search(r'<meta name="description" content="(.*?)"/>', s).group(1)
    s = s.replace(old_title, H.escape(r["title"], quote=False)).replace(old_desc, H.escape(r["desc"]))
    s = re.sub(r'(<div class="hero-titulo">)(.*?)(</div>)', lambda m: m.group(1) + r["hero"] + m.group(3), s, count=1)
    s = s.replace("  </style>", CSS + "  </style>", 1)
    una, itin, border, extra, faqs = bloques(lang)
    # recuadro "una sola Patagonia" antes de la primera sección
    s = s.replace('  <section class="guia-seccion" id="why">', una + '  <section class="guia-seccion" id="why">', 1)
    # itinerarios después de las rutas
    s = s.replace('<section class="guia-seccion" id="flights">', itin + '\n<section class="guia-seccion" id="flights">', 1)
    # reemplazar sección de frontera
    s, n = re.subn(r'<section class="guia-seccion" id="border">.*?</section>\n', lambda m: border, s, count=1, flags=re.S)
    assert n == 1
    # FAQ + salud antes del cierre "plan"
    s = s.replace('<section class="guia-seccion" id="plan">', extra + '<section class="guia-seccion" id="plan">', 1)
    # correcciones de datos
    s, n1 = r["renta_old"].subn(r["renta_new"], s); assert n1 == 1, "renta"
    assert r["tdp_old"] in s and r["peso_old"] in s
    s = s.replace(r["tdp_old"], r["tdp_new"]).replace(r["peso_old"], r["peso_new"])
    # links internos a guías del mismo idioma ya vienen bien en X.T; FAQPage JSON-LD
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in faqs]}
    if '"FAQPage"' not in s:
        s = s.replace('  <link rel="alternate" hreflang="es"', '  <script type="application/ld+json">' + json.dumps(faq, ensure_ascii=False) + '</script>\n  <link rel="alternate" hreflang="es"', 1)
    # JSON-LD principal: headline/description nuevos si existen
    s = re.sub(r'("headline":\s*)"[^"]*"', lambda m: m.group(1) + json.dumps(r["title"], ensure_ascii=False), s, count=1)
    for k in ("una-sola", 'id="itinerarios"', 'id="faq"', 'id="salud"', "Integración Austral"):
        assert k in s, k
    return s


if __name__ == "__main__":
    dest = sys.argv[1] if len(sys.argv) > 1 else f"{BASE}/notas"
    for lang in ("es", "en", "pt", "zh"):
        sfx = "" if lang == "es" else "-" + lang
        src = open(f"{BASE}/notas/{SLUG}{sfx}.html", encoding="utf-8").read()
        out = rehacer(lang, src)
        p = f"{dest}/{SLUG}{sfx}.html"
        open(p, "w", encoding="utf-8").write(out)
        print("OK", p, len(src), "→", len(out))
