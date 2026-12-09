#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publica UNA guía de verano 2027 (páginas ya generadas en notas/): la suma al inicio de guias.json,
search-index.json y sitemap.xml (ES + EN/PT/ZH si existen). Con lagos, Ski 2026 sale de la grilla
(pasa a guias_historial.json; su página sigue online). NO hace commit ni push: imprime los archivos.
La semana de salida también entra primera en turismo.json (el Action la va corriendo los domingos).
Uso: python3 _scripts/publicar_guia_verano.py <slug> [AAAA-MM-DD]
     python3 _scripts/publicar_guia_verano.py --programadas   (workflow diario: publica las de CALENDARIO con fecha <= hoy, hora AR)"""
import json, os, sys, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
GUIAS = {
 "guia-peninsula-valdes-ballenas": dict(destino="Temporada de ballenas", tagline="Península Valdés: cuándo verlas, cómo y qué viene después",
   imagen="fotos/FAUNA/ballena-franca-salto-portada.webp", titulo="Temporada de ballenas: todo lo que hay que saber",
   descripcion="Últimos días para ver ballenas en Península Valdés, cuánto cuesta el avistaje y todo lo que sigue en verano: pingüinos en Punta Tombo, elefantes marinos y las orcas de Punta Norte."),
 "guia-playas-patagonia": dict(destino="Verano en la playa", tagline="Los mejores sitios de Patagonia",
   imagen="fotos/CIUDADES/playa-rio-negro-agua-clara.webp", titulo="Verano en la playa: los mejores sitios de Patagonia", descripcion=None),
 "guia-lagos-patagonicos": dict(destino="Lagos de Patagonia", tagline="Agua turquesa, dos países, un solo viaje",
   imagen="fotos/CIUDADES/lago-ohiggins-san-martin.webp", titulo="Verano en los lagos de Patagonia", descripcion=None),
}
CALENDARIO = {"2026-12-10": "guia-peninsula-valdes-ballenas", "2026-12-17": "guia-playas-patagonia", "2026-12-24": "guia-lagos-patagonicos"}

def publicar(slug, fecha):
    g = dict(GUIAS[slug])
    # Las páginas esperan en _programadas/notas/ (fuera del sitemap automático) hasta su fecha
    for l in ("", "-en", "-pt", "-zh"):
        src = f"_programadas/notas/{slug}{l}.html"
        if os.path.exists(src) and not os.path.exists(f"notas/{slug}{l}.html"):
            os.rename(src, f"notas/{slug}{l}.html")
    if not os.path.exists(f"notas/{slug}.html"):
        print(f"SIN PÁGINA notas/{slug}.html — no se publica"); return []
    return _publicar(slug, fecha, g)

def _publicar(slug, fecha, g):
    if not g["descripcion"]:
        import re, html
        g["descripcion"] = html.unescape(re.search(r'<meta name="description" content="(.*?)"', open(f"notas/{slug}.html").read()).group(1))
    cambiados = []
    def dump(p, d):
        open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"); cambiados.append(p)

    guias = json.load(open("guias.json"))
    nueva = not any(x["id"] == slug for x in guias)
    if nueva:
        guias.insert(0, dict(id=slug, destino=g["destino"], tagline=g["tagline"], imagen=g["imagen"], descripcion=g["descripcion"]))
        if slug == "guia-lagos-patagonicos":
            hist = json.load(open("guias_historial.json"))
            for x in [x for x in guias if x["id"] == "ski-patagonia-2026"]:
                guias.remove(x); hist.insert(0, x)
            dump("guias_historial.json", hist)
        dump("guias.json", guias)

    si = json.load(open("search-index.json"))
    if not any(x["id"] == slug for x in si):
        si.insert(0, dict(id=slug, titulo=g["titulo"], bajada=g["descripcion"], fecha=fecha, categoria="turismo", imagen=g["imagen"]))
        dump("search-index.json", si)

    sm = open("sitemap.xml", encoding="utf-8").read()
    urls = [f"notas/{slug}.html"] + [f"notas/{slug}-{l}.html" for l in ("en", "pt", "zh") if os.path.exists(f"notas/{slug}-{l}.html")]
    nuevos = "".join(f"  <url>\n    <loc>https://globalpatagonia.org/{u}</loc>\n    <lastmod>{fecha}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>{'0.85' if i == 0 else '0.8'}</priority>\n  </url>\n"
                     for i, u in enumerate(urls) if f"/{u}</loc>" not in sm)
    if nuevos:
        open("sitemap.xml", "w", encoding="utf-8").write(sm.replace("</urlset>", nuevos + "</urlset>")); cambiados.append("sitemap.xml")
    tur = json.load(open("turismo.json"))
    if nueva and not any(x.get("id") == slug for x in tur):   # solo al salir; después el Action la corre
        tur = [dict(id=slug, badge="GUÍA DE VERANO", titulo=g["titulo"], bajada=g["descripcion"], imagen=g["imagen"], meta="GLOBALpatagonia", url_original="")] + tur[:6]
        dump("turismo.json", tur)
    return cambiados + (urls if cambiados else [])


if __name__ == "__main__":
    if sys.argv[1] == "--programadas":
        hoy = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)).date().isoformat()
        out = []
        for f, sl in sorted(CALENDARIO.items()):
            if f <= hoy:
                out += publicar(sl, f)
    else:
        out = publicar(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else datetime.date.today().isoformat())
    print("\n".join(out))
