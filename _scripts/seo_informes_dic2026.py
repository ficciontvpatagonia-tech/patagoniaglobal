#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SEO de informes y notas (dic 2026). Solo toca metadatos y atributos de imagen: NO cambia el texto visible
(h1, cuerpo) de las notas de Marto.
 A) <title> y meta description a medida para informes recientes y los que reciben búsquedas (Search Console 90 días).
 B) Descripciones cortadas con '…' en informes: se rehacen desde la descripción completa del JSON-LD, cortando en frase.
 C) Imágenes: alt roto por comillas (tierras-extranjeros-en), alt vacío en tarjetas 'También te puede interesar'
    (se usa el título de la tarjeta).
Idempotente. Uso: python3 _scripts/seo_informes_dic2026.py"""
import os, re, glob, json, html as H

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = f"{BASE}/notas"

A = {
 "20261201-propio-ayudas-incentivos-patagonia": {
   "": ("Ayudas e incentivos vigentes en la Patagonia argentina y chilena",
        "Becas, capital semilla, subsidios al empleo, incentivos fiscales y fondos de garantía: los programas vigentes en Argentina y Chile, con sus enlaces oficiales."),
   "-en": ("Grants and incentives in Patagonia, Argentina and Chile",
           "Scholarships, seed capital, employment subsidies, tax incentives and guarantee funds: the programs available in Argentina and Chile, with official links."),
   "-pt": ("Ajudas e incentivos vigentes na Patagônia argentina e chilena",
           "Bolsas, capital semente, subsídios ao emprego, incentivos fiscais e fundos de garantia: os programas vigentes na Argentina e no Chile, com links oficiais."),
 },
 "20261112-propio-malvinas-transparencia-exco": {
   "": ("Malvinas: el reclamo argentino, excusa para ocultar faltas de transparencia",
        "El gobierno británico en las Islas Malvinas retuvo los documentos de su Consejo Ejecutivo (ExCo) alegando “riesgos geopolíticos”: un patrón para eludir la transparencia."),
   "-en": ("Malvinas: the Argentine claim as an excuse to hide a lack of transparency",
           "The British government in the Malvinas Islands withheld its Executive Council (ExCo) papers citing “geopolitical risks”: a familiar pattern to avoid transparency."),
   "-pt": ("Malvinas: a reivindicação argentina como desculpa para esconder falta de transparência",
           "O governo britânico nas Ilhas Malvinas reteve os documentos do seu Conselho Executivo (ExCo) alegando “riscos geopolíticos”: um padrão para fugir da transparência."),
 },
 "20261027-propio-argos-georgia": {
   "": ("Argos Georgia: la tragedia que expone al Gobierno británico de Malvinas",
        "El pesquero Argos Georgia se hundió en 2024 al este de Malvinas: 13 muertos. Un informe británico revela fallas técnicas y un pedido de auxilio tardío."),
   "-en": ("Argos Georgia: the tragedy that exposes the British Government of the Malvinas",
           "The fishing vessel Argos Georgia sank east of the Malvinas in 2024, killing 13. An official British report reveals technical failures and a late distress call."),
   "-pt": ("Argos Georgia: a tragédia que expõe o Governo britânico das Malvinas",
           "O pesqueiro Argos Georgia afundou em 2024 a leste das Malvinas: 13 mortos. Um relatório britânico revela falhas técnicas e um pedido de socorro tardio."),
 },
 "20260510-propio-cerro-catedral": {
   "": ("Cerro Catedral: historia, origen del nombre y el mayor centro de esquí de Sudamérica",
        "Por qué se llama Cerro Catedral y cómo pasó de una ladera sin nombre en 1934 al mayor centro de esquí de Sudamérica: 120 km de pistas y 38 medios de elevación."),
   "-en": ("Cerro Catedral, Bariloche: history, name and South America's largest ski resort",
           "Why it is called Cerro Catedral and how a nameless slope climbed in 1934 became South America's largest ski resort, near Bariloche: 120 km of runs and 38 lifts."),
   "-pt": ("Cerro Catedral, Bariloche: história, origem do nome e a maior estação de esqui da América do Sul",
           "Por que se chama Cerro Catedral e como uma encosta sem nome em 1934 virou a maior estação de esqui da América do Sul: 120 km de pistas e 38 meios de elevação."),
 },
 "20260531-propio-puente-chacao": {
   "": ("Puente Chacao: Chiloé dejará de ser isla en 2028 — GLOBALpatagonia", None),
   "-en": ("Chacao Bridge: Chiloé will no longer be an island in 2028 — GLOBALpatagonia", None),
   "-pt": ("Ponte Chacao: Chiloé deixará de ser ilha em 2028 — GLOBALpatagonia", None),
 },
 "20260629-propio-datacenter-ia-patagonia": {
   "": ("Datacenters en la Patagonia: ¿anuncio vacío o realidad?", None),
   "-en": ("Data centers in Patagonia: empty announcement or reality?", None),
   "-pt": ("Data centers na Patagônia: anúncio vazio ou realidade?", None),
 },
}


def set_meta(s, prop_re, value):
    return re.sub(prop_re, lambda m: m.group(1) + H.escape(value) + m.group(2), s, count=1)


def set_desc(s, d):
    s = set_meta(s, r'(<meta name="description" content=")[^"]*(")', d)
    s = set_meta(s, r'(<meta property="og:description" content=")[^"]*(")', d)
    s = set_meta(s, r'(<meta name="twitter:description" content=")[^"]*(")', d)
    return s


def recortar(full, lim=160):
    full = re.sub(r"\s+", " ", full).strip()
    if len(full) <= lim:
        return full
    cut = full[:lim]
    for sep in (". ", "? ", "! "):
        i = cut.rfind(sep)
        if i >= 80:
            return cut[:i + 1]
    for sep in (": ", "; ", " — ", ", "):
        i = cut.rfind(sep)
        if i >= 90:
            return cut[:i].rstrip(" ,;:—") + "."
    return cut[:cut.rfind(" ")].rstrip(" ,;:—") + "…"


def jsonld_desc(s):
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            j = json.loads(m)
        except Exception:
            continue
        if isinstance(j, dict) and j.get("description"):
            return j["description"]
    return None


cambios = {}
def marcar(f, que):
    cambios.setdefault(os.path.basename(f), []).append(que)

# ---- A) a medida
for base, langs in A.items():
    for sfx, (t, d) in langs.items():
        f = f"{N}/{base}{sfx}.html"
        s0 = s = open(f, encoding="utf-8").read()
        s = re.sub(r"<title>.*?</title>", lambda m: "<title>" + H.escape(t, quote=False) + "</title>", s, count=1, flags=re.S)
        if d:
            s = set_desc(s, d)
        if s != s0:
            open(f, "w", encoding="utf-8").write(s); marcar(f, "título/descripción")

# ---- B) descripciones con '…' en informes
for f in sorted(glob.glob(f"{N}/*-propio-*.html")):
    s0 = s = open(f, encoding="utf-8").read()
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    if not m or not H.unescape(m.group(1)).endswith("…"):
        continue
    full = jsonld_desc(s)
    if not full or full.endswith("…"):
        continue
    nueva = recortar(full)
    if nueva.endswith("…"):
        continue  # no mejora: se deja como estaba
    s = set_desc(s, nueva)
    if s != s0:
        open(f, "w", encoding="utf-8").write(s); marcar(f, "descripción completa")

# ---- C1) alt roto por comillas
f = f"{N}/20260806-propio-tierras-extranjeros-en.html"
s0 = s = open(f, encoding="utf-8").read()
s = s.replace('alt=""Argentina for sale" sign next to the national flag, in the Patagonian countryside"',
              'alt="&quot;Argentina for sale&quot; sign next to the national flag, in the Patagonian countryside"')
if s != s0:
    open(f, "w", encoding="utf-8").write(s); marcar(f, "alt roto")

# ---- C2) alt vacío en tarjetas relacionadas → título de la tarjeta
card = re.compile(r'(<a class="rel-card"[^>]*>\s*<img class="rel-img[^"]*" src="[^"]*" )alt=""(.*?<div class="rel-titulo">)(.*?)(</div>)', re.S)
for f in sorted(glob.glob(f"{N}/*.html")):
    s0 = s = open(f, encoding="utf-8").read()
    if 'alt=""' not in s or "rel-card" not in s:
        continue
    s = card.sub(lambda m: m.group(1) + 'alt="' + H.escape(H.unescape(re.sub("<[^>]+>", "", m.group(3)).strip())) + '"' + m.group(2) + m.group(3) + m.group(4), s)
    if s != s0:
        open(f, "w", encoding="utf-8").write(s); marcar(f, "alt tarjetas")

for k, v in sorted(cambios.items()):
    print(f"{k}: {', '.join(v)}")
print("TOTAL archivos:", len(cambios))
