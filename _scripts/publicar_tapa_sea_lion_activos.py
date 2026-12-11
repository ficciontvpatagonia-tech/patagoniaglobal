#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tapa manual 11/12/2026: Londres evalúa embargar activos argentinos por las sanciones de Sea Lion (El Destape / The Telegraph).
Uso:  python3 _scripts/publicar_tapa_sea_lion_activos.py preview   → ~/Desktop/PREVIEW_tapa_sea_lion.html (no toca el sitio)
      python3 _scripts/publicar_tapa_sea_lion_activos.py publicar  → tapa + cascada (tapa→sec1, sec1→sec2, sec2→noticias[])"""
import os, sys, html
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
os.chdir(BASE)
from datetime import datetime

tapa = {
    "titulo": "Malvinas: Londres evalúa embargar activos argentinos si avanzan las sanciones por Sea Lion",
    "bajada": "Según The Telegraph, el Gobierno británico prepara una legislación para que las empresas del proyecto petrolero puedan cobrarse con bienes argentinos en el Reino Unido. Londres no lo confirmó oficialmente.",
    "cuerpo": (
        "El Gobierno británico tendría listas medidas de represalia contra la Argentina si se concretan las sanciones económicas que la administración de Javier Milei "
        "anunció contra personas y empresas vinculadas a Sea Lion, el yacimiento petrolero ubicado al norte de las Islas Malvinas. Según publicó este viernes el diario "
        "británico The Telegraph, la respuesta incluiría la incautación de activos argentinos en territorio del Reino Unido para compensar a las compañías alcanzadas por las penalidades.\n\n"
        "De acuerdo con ese medio, el Gobierno laborista redacta una legislación \"contundente\" frente a la amenaza argentina sobre las tareas de perforación en Sea Lion. "
        "Londres no confirmó oficialmente la información y el Foreign Office no respondió a una consulta de la agencia EFE.\n\n"
        "## Cómo funcionaría la represalia\n\n"
        "El mes pasado, el ministro de Comercio británico, Blair McDougall, ya había anticipado el camino: \"El Gobierno ha anunciado su intención de introducir medidas "
        "en virtud de la legislación de Protección de Intereses Comerciales (PTI) como parte de la respuesta del Reino Unido a las medidas argentinas específicas dirigidas "
        "a la actividad comercial lícita vinculada a las Islas Malvinas\". También fijó un plazo: \"Una vez que Argentina publique el texto final de sus medidas, estimamos "
        "que las medidas PTI del Reino Unido podrían entrar en vigor en aproximadamente dos o tres meses\".\n\n"
        "Ese esquema permitiría a las empresas británicas demandar a los responsables de aplicar las sanciones para recuperar sus pérdidas. Según la legislación vigente, "
        "el reclamo podría extenderse a la incautación y venta de los activos que esos responsables tengan en Gran Bretaña, incluidas acciones en compañías británicas. "
        "En la misma línea, la ministra de Asuntos Exteriores, Uma Kumaran, dijo la semana pasada ante la Cámara de los Comunes que el Gobierno examina todos los aspectos "
        "de su relación con la Argentina y considera todas las medidas disponibles.\n\n"
        "## Qué sanciona la Argentina\n\n"
        "Después del revés en el Tribunal Internacional del Derecho del Mar, que en Hamburgo rechazó por 18 votos contra 3 el pedido argentino de medidas provisionales "
        "para frenar Sea Lion, el Gobierno abrió procedimientos sancionatorios contra cuatro nuevos actores. Uno es la empresa Subsea 7, que según Presidencia participaría "
        "en la instalación de la infraestructura submarina del yacimiento. Los otros tres son los fondos Ayalim Mutual Funds Ltd., Tamir Fishman Mutual Funds Ltd. y "
        "More Mutual Funds, accionistas de Navitas Petroleum, la operadora del proyecto. Con ellos, las personas y entidades alcanzadas por los expedientes rondan las 70.\n\n"
        "La Oficina del Presidente sostuvo que avanzará contra todos los que intervengan en la explotación de recursos naturales argentinos sin autorización: tanto las "
        "empresas que operan en el área como las que aportan bienes, servicios o financiamiento. \"Ninguna forma de participación quedará exenta de responsabilidad\", "
        "advirtió el comunicado oficial. La base legal es la Ley 26.659, que prevé inhabilitaciones de cinco a veinte años, y el oficialismo impulsa en el Congreso la "
        "ley de Defensa de la Soberanía Nacional para endurecer las penas.\n\n"
        "## Lo que viene\n\n"
        "El plazo de dos o tres meses que maneja Londres empieza a correr recién cuando la Argentina publique el texto final de sus medidas. Si las dos partes cumplen "
        "lo que anunciaron, la disputa por Sea Lion pasaría del terreno diplomático y judicial al patrimonial: sanciones argentinas contra las empresas del proyecto de un "
        "lado, demandas en tribunales británicos contra bienes argentinos del otro.\n\n"
        "Para la Patagonia, que comparte con las islas las aguas del Atlántico Sur, la escalada vuelve a poner al yacimiento en el centro de la agenda regional. "
        "La extracción está prevista para marzo de 2028 y el tribunal arbitral que reclama la Argentina todavía debe constituirse."
    ),
    "tag": "🛢️ Atlántico Sur",
    "categoria": "general",
    "fuente": "El Destape",
    "url_original": "https://www.eldestapeweb.com/politica/malvinas-plan-evalua-londres-quedarse-activos-argentinos-conflicto-sea-lion-20261211111420",
    "pais": "argentina",
    "imagen": "fotos/ENERGIA/plataforma-offshore-mar-abierto.webp",
    "imagen_keywords": "plataforma petrolera offshore",
}
TICKER = "Malvinas: Londres evalúa embargar activos argentinos si avanzan las sanciones por Sea Lion"


def preview():
    e = html.escape
    parr = []
    for b in tapa["cuerpo"].split("\n\n"):
        parr.append(f"<h3>{e(b[3:])}</h3>" if b.startswith("## ") else f"<p>{e(b)}</p>")
    out = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>PREVIEW tapa Sea Lion</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>body{{background:#f0ede8;font-family:Inter,sans-serif;color:#252830;margin:0}}.w{{max-width:780px;margin:0 auto;padding:30px 20px}}
.lbl{{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:#8c6b4a;margin:30px 0 8px}}
.card{{background:#1c2d3d;color:#fff}}.card .t{{padding:22px}}.tag{{font-size:12px;color:#7aadcc;text-transform:uppercase;letter-spacing:.08em}}
h1,h2{{font-family:'Playfair Display',serif}}h1{{font-size:34px;line-height:1.15;margin:8px 0}}.img{{height:420px;background:url('{BASE}/{tapa["imagen"]}') center/cover}}
h3{{font-family:'Playfair Display',serif;font-size:22px;margin:28px 0 6px;color:#1c2d3d}}p{{line-height:1.7;font-size:17px}}.baj{{font-size:19px;color:#555}}</style></head><body><div class="w">
<div class="lbl">Así se ve en la tapa</div>
<div class="card"><div class="t"><div class="tag">{e(tapa['tag'])}</div><h1>{e(tapa['titulo'])}</h1><p>🇦🇷 {e(tapa['bajada'])}</p></div><div class="img"></div></div>
<div class="lbl">Así se ve la nota</div>
<div class="tag" style="color:#8c6b4a">{e(tapa['tag'])}</div><h1 style="color:#1c2d3d">{e(tapa['titulo'])}</h1><p class="baj">{e(tapa['bajada'])}</p>
<img src="{BASE}/{tapa['imagen']}" style="width:100%">{''.join(parr)}
<p style="font-size:13px;color:#888">Fuente: {e(tapa['fuente'])} · Ticker: {e(TICKER)}</p></div></body></html>"""
    ruta = os.path.expanduser("~/Desktop/PREVIEW_tapa_sea_lion.html")
    open(ruta, "w", encoding="utf-8").write(out)
    print("PREVIEW:", ruta, "·", len(tapa["cuerpo"].split()), "palabras")


def publicar():
    import actualizar_noticias as A
    tapa["id"] = f"{datetime.now():%Y%m%d}-{A.slugify(tapa['titulo'])}-tapa"
    tapa["meta"] = "Hoy · El Destape"
    historial = A.cargar_historial()
    if any(n.get("id") == tapa["id"] for n in historial):
        sys.exit("Ya publicada: " + tapa["id"])
    prev = A.cargar_noticias_previas()
    prev_tapa, prev_sec, prev_not = prev.get("tapa"), prev.get("secundarias", []), prev.get("noticias", [])

    tapa["excluir_feed"] = True
    A.guardar_historial([tapa] + historial)
    A._persistir_urls_nuevas([tapa])

    nuevas_sec = [prev_tapa, prev_sec[0]]
    ticker = [TICKER] + (prev.get("ticker") or [])[:4]
    datos = A.construir_noticias_json(tapa, nuevas_sec, prev_tapa, prev_sec, prev_not, ticker)
    if prev_sec[1:] and prev_sec[1].get("id") not in {n.get("id") for n in datos["noticias"]}:
        datos["noticias"] = ([prev_sec[1]] + datos["noticias"])[:8]
    A.guardar_json(datos)
    A.inyectar_tapa_en_index(datos)

    notas = [tapa]
    for f in ("historial.json", "propios.json", "propios_historial.json", "historias.json", "noticias.json", "turismo.json",
              "deportes_feed.json", "negocios.json", "cultura.json", "guias.json"):
        notas += A._notas_de_fuente(os.path.join(BASE, f))
    notas = [n for n in notas if isinstance(n, dict) and n.get("id")]
    A.generar_paginas_og(notas)
    A.actualizar_search_index()
    A.actualizar_archivo_en_index(notas)
    A.generar_paginas_temas(notas)
    A.generar_feed_rss()
    A.actualizar_sitemap()
    print("OK", tapa["id"])


if __name__ == "__main__":
    {"preview": preview, "publicar": publicar}[sys.argv[1] if len(sys.argv) > 1 else "preview"]()
