#!/usr/bin/env python3
"""
GLOBALpatagonia — Actualizador de Noticias
Diagramación fija (DIAGRAMACION.pdf):
  TAPA            → 1 principal + 2 secundarias (diario, Claude elige la más cubierta)
  NOTICIAS SEMANA → 8 cards: [tapa ayer + 2 sec ayer] + [5 sobrevivientes] (rotación)
  DEPORTES        → 7 slots en cascada diaria (principal + 2 sec + 4 row)
  NEGOCIOS        → 6 slots, +1 diario, –1 más antigua
  TURISMO         → 3 slots, +1 semanal (domingos)
  CULTURA         → 6 slots, +1 semanal (domingos)
  GUIAS           → manual, script no toca
  INFORMES        → manual, script no toca
  AGENDA          → purga vencidos + detecta nuevos en RSS
"""

import json
import sys
import os
import re
import random
import time
import calendar
import unicodedata
import urllib.request
import urllib.parse
from datetime import datetime


def slugify(text, max_len=55):
    text = unicodedata.normalize('NFKD', str(text)).encode('ascii', 'ignore').decode()
    text = re.sub(r'[^\w\s-]', '', text.lower())
    text = re.sub(r'[-\s]+', '-', text).strip('-')
    if len(text) > max_len:
        cut = text[:max_len]
        last_dash = cut.rfind('-')
        text = cut[:last_dash] if last_dash > max_len // 2 else cut
    return text

import feedparser
import anthropic


def llamar_llm(mensajes, max_tokens=10000, model_claude="claude-sonnet-4-6", forzar_claude=False):
    """Llama al LLM. Prioridad TEMPORAL (31/08/2026, a pedido de Marto): DeepSeek
    primero mientras tenga crédito cargado, Claude como red de seguridad si
    DeepSeek falla. Revertir el orden (Claude primero, DeepSeek fallback) cuando
    Marto avise que el crédito de DeepSeek se agotó.
    `forzar_claude=True` salta DeepSeek aunque haya crédito — usado como último
    recurso cuando DeepSeek respondió pero con JSON inválido (no es un error de
    conexión, así que el fallback automático de abajo no se activaba solo).
    Devuelve el texto de la respuesta. Relanza el último error si ningún
    proveedor disponible responde."""
    def _claude(mt):
        client = anthropic.Anthropic(api_key=API_KEY)
        response = client.messages.create(
            model=model_claude, max_tokens=mt, messages=mensajes
        )
        return response.content[0].text.strip()

    def _deepseek(mt):
        import openai
        ds_client = openai.OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")
        resp = ds_client.chat.completions.create(
            model="deepseek-chat", max_tokens=mt, messages=mensajes
        )
        return resp.choices[0].message.content.strip()

    if DEEPSEEK_API_KEY and not forzar_claude:
        try:
            # DeepSeek suele ser menos compacto que Claude para el mismo JSON:
            # se pide más margen de tokens para no truncar la respuesta a mitad del objeto.
            return _deepseek(int(max_tokens * 1.6))
        except Exception as e_ds:
            print(f" [DeepSeek falló: {e_ds} — fallback Claude]", end=" ", flush=True)
            return _claude(max_tokens)
    return _claude(max_tokens)

# ══════════════════════════════════════════════════════════
#  CONFIGURACIÓN
# ══════════════════════════════════════════════════════════

_env_path = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(_env_path):
    with open(_env_path) as _f:
        for _line in _f:
            _line = _line.strip()
            if _line and not _line.startswith("#") and "=" in _line:
                _k, _v = _line.split("=", 1)
                os.environ.setdefault(_k.strip(), _v.strip())

API_KEY             = os.environ.get("ANTHROPIC_API_KEY", "")
DEEPSEEK_API_KEY     = os.environ.get("DEEPSEEK_API_KEY", "")
UNSPLASH_ACCESS_KEY = os.environ.get("UNSPLASH_ACCESS_KEY", "")
BREVO_API_KEY       = os.environ.get("BREVO_API_KEY", "")
BREVO_LIST_ID       = 3

FUENTES_RSS = [
    # ── Argentina · Regionales ──
    {"nombre": "Diario Río Negro",        "url": "https://www.rionegro.com.ar/feed/",                    "region": "Río Negro"},
    {"nombre": "El Patagónico",           "url": "https://www.elpatagonico.com/rss/home.xml",         "region": "Chubut"},
    {"nombre": "El Chubut",               "url": "https://www.elchubut.com.ar/rss/portada.xml",          "region": "Chubut"},
    {"nombre": "ADN Sur",                 "url": "https://www.adnsur.com.ar/rss",                      "region": "Patagonia"},
    {"nombre": "Bariloche2000",           "url": "https://www.bariloche2000.com/rss/feed.xml",                  "region": "Bariloche"},
    {"nombre": "InfoFueguina",            "url": "https://www.infofueguina.com/feeds/rss",                     "region": "Tierra del Fuego"},
    {"nombre": "Sureño",                  "url": "https://www.surenio.com.ar/feed/",                     "region": "Tierra del Fuego"},
    {"nombre": "LMNeuquén",              "url": "https://www.lmneuquen.com/rss/ultimas-noticias.xml",                       "region": "Neuquén"},
    {"nombre": "Tiempo Sur",             "url": "https://www.tiemposur.com.ar/feed",                     "region": "Santa Cruz"},
    # ── Argentina · Nacional ──
    {"nombre": "La Nación",               "url": "https://www.lanacion.com.ar/arc/outboundfeeds/rss/",              "region": "Nacional"},
    {"nombre": "Infobae",                 "url": "https://www.infobae.com/arc/outboundfeeds/rss/?outputType=xml",                              "region": "Nacional"},
    {"nombre": "Clarín",                  "url": "https://www.clarin.com/rss/lo-ultimo/",                           "region": "Nacional"},
    {"nombre": "Página 12",               "url": "https://www.pagina12.com.ar/arc/outboundfeeds/rss/portada",       "region": "Nacional"},
    # ── Chile · Nacional ──
    {"nombre": "La Nación Chile",           "url": "https://www.lanacion.cl/feed/",                        "region": "Nacional Chile"},
    # ── Chile · Regionales ──
    {"nombre": "La Prensa Austral",       "url": "https://laprensaaustral.cl/feed/",                     "region": "Magallanes"},
    {"nombre": "Radio Santa María",       "url": "https://www.radiosantamaria.cl/feed/",                 "region": "Aysén"},
    {"nombre": "El Calbucano",            "url": "https://elcalbucano.cl/feed/",                         "region": "Los Lagos"},
    {"nombre": "Paislobo",                "url": "https://www.paislobo.cl/feeds/posts/default",          "region": "Los Lagos"},
    {"nombre": "Diario El Ranco",         "url": "https://www.diarioelranco.cl/feed",                   "region": "Los Ríos"},
    {"nombre": "El Magallánico",          "url": "https://www.elmagallanico.com/feed/",                  "region": "Magallanes"},
    {"nombre": "Diálogo Sur",             "url": "https://dialogosur.cl/feed/",                          "region": "Magallanes"},
    # ── Chile · Antártica ──
    {"nombre": "INACH",                   "url": "https://www.inach.cl/feed/",                           "region": "Antártica Chile"},
    # ── Antártida Argentina / Atlántico Sur ──
    {"nombre": "CADIC-CONICET",           "url": "https://cadic.conicet.gov.ar/feed/",                   "region": "Tierra del Fuego"},
    {"nombre": "MercoPress Antártida",    "url": "https://es.mercopress.com/rss/antartida",              "region": "Antártida"},
    # ── Islas Malvinas / Falkland Islands ──
    {"nombre": "Penguin News",            "url": "https://penguin-news.com/feed/",                        "region": "Malvinas", "idioma": "en"},
    # ── Deportes de aventura patagónicos ──
    {"nombre": "Club Andino Bariloche",   "url": "https://clubandino.org/feed/",                         "region": "Bariloche"},
    {"nombre": "Catedral Alta Patagonia", "url": "https://www.catedralaltapatagonia.com/feed/",           "region": "Bariloche"},
]

# Fuentes INACTIVAS: salieron de FUENTES_RSS el 16/11/2026 porque dejaron de publicar RSS.
# No se leen ni disparan el aviso diario de FEED CAÍDO. Se conservan para reactivarlas si el
# medio vuelve a tener RSS: basta con mover la línea de vuelta a FUENTES_RSS con la URL nueva.
FUENTES_RSS_INACTIVAS = [
    # el feed responde vacío; sin reemplazo todavía en Santa Cruz (queda Tiempo Sur)
    {"nombre": "La Opinión Austral",      "url": "https://laopinionaustral.com.ar/feed/",                "region": "Santa Cruz"},
    # sacó el RSS; reemplazada por El Chubut
    {"nombre": "Jornada Patagonia",       "url": "https://www.diariojornada.com.ar/rss/",                "region": "Chubut"},
    # sacó el RSS; Río Negro queda cubierto por Diario Río Negro y Bariloche2000
    {"nombre": "El Cordillerano",         "url": "https://www.elcordillerano.com.ar/rss/home.xml",       "region": "Río Negro"},
    # sacó el RSS; Neuquén queda cubierto por LMNeuquén
    {"nombre": "Neuquén Informa",         "url": "https://www.neuqueninforma.gob.ar/feed/",              "region": "Neuquén"},
    # sacó el RSS; reemplazada por Radio Santa María
    {"nombre": "El Divisadero",           "url": "https://www.eldivisadero.cl/feed/",                    "region": "Aysén"},
    # el dominio ya no resuelve; reemplazada por El Calbucano y Paislobo
    {"nombre": "El Llanquihue",           "url": "https://www.elllanquihue.cl/feed/",                    "region": "Los Lagos"},
    # sacó el RSS; Magallanes queda cubierto por La Prensa Austral, El Magallánico y Diálogo Sur
    {"nombre": "El Pingüino",             "url": "https://www.elpinguino.com/feed/",                     "region": "Magallanes"},
    # sacó el RSS; reemplazada por Diario El Ranco (La Unión)
    {"nombre": "Diario de Valdivia",      "url": "https://www.diariodevaldivia.cl/feed/",                "region": "Los Ríos"},
]

# Respaldo SIN ACTIVAR: sitemap de noticias de los medios que lo publican. Ningún código lo
# lee hoy. Si alguno vuelve a mover su RSS, se puede leer el sitemap en su lugar.
SITEMAPS_NOTICIAS_RESPALDO = {
    "El Patagónico": "https://www.elpatagonico.com/sitemap-news.xml",
    "ADN Sur":       "https://www.adnsur.com.ar/sitemap-news.xml",
    "InfoFueguina":  "https://www.infofueguina.com/sitemaps/index.xml",
    "LMNeuquén":     "https://www.lmneuquen.com/sitemap-news.xml",
    "El Chubut":     "https://www.elchubut.com.ar/sitemap-news.xml",
}

# Fuentes sin RSS: se scrapea el listado y se retienen solo notas que mencionen estas palabras
FUENTES_WEB = [
    {"nombre": "Ministerio de Defensa", "url": "https://www.argentina.gob.ar/defensa/noticias",
     "region": "Antártida", "base": "https://www.argentina.gob.ar",
     "filtro": r"ant[aá]rtic|ant[aá]rtid|irízar|irizar|marambio|base esperanza|base petrel|comando conjunto"},
]

def fetch_fuentes_web(trending_kw, titulos_vetados):
    """Scraper liviano de listados argentina.gob.ar (panels con <time datetime> + <h3>)."""
    import html as _html
    salida = []
    for f in FUENTES_WEB:
        print(f"  Leyendo: {f['nombre']} (web) ...", end=" ", flush=True)
        try:
            req = urllib.request.Request(f["url"], headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"})
            with urllib.request.urlopen(req, timeout=15) as r:
                raw = r.read(900000).decode("utf-8", errors="ignore")
            n = 0
            for m in re.finditer(r'<a href="(/noticias/[^"]+)"[^>]*>(.*?)</a>', raw, re.S):
                bloque = m.group(2)
                h3 = re.search(r"<h3>(.*?)</h3>", bloque, re.S)
                if not h3:
                    continue
                titulo = _html.unescape(re.sub(r"<[^>]+>", "", h3.group(1))).strip()
                bajada = _html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", (re.search(r'<p class="text-muted">(.*?)</p>', bloque, re.S) or [None, ""])[1]))).strip()
                if not re.search(f["filtro"], titulo + " " + bajada, re.I):
                    continue
                fecha = re.search(r"datetime='([\d-]+)", bloque)
                if fecha and (time.time() - time.mktime(time.strptime(fecha.group(1), "%Y-%m-%d"))) / 86400 > 14:
                    continue
                if any(v in titulo.lower() for v in titulos_vetados):
                    continue
                img = re.search(r"url\((https?://[^)]+)\)", bloque)
                salida.append({
                    "fuente": f["nombre"], "region": f["region"],
                    "titulo_original": titulo, "resumen_original": bajada[:250],
                    "url": f["base"] + m.group(1),
                    "imagen_rss": img.group(1) if img else "",
                    "score": puntuar_relevancia(titulo, bajada, trending_kw),
                })
                n += 1
            print(f"{n} antárticas")
        except Exception as e:
            print(f"error ({e})")
    return salida

PALABRAS_CLAVE = [
    # Provincias y regiones
    "patagonia", "neuquén", "neuquen", "río negro", "rio negro", "chubut",
    "santa cruz", "tierra del fuego",
    # Ciudades Argentina
    "bariloche", "ushuaia", "calafate", "chaltén", "chalten", "comodoro",
    "madryn", "trelew", "esquel", "zapala", "viedma", "bolsón", "bolson",
    "san martín de los andes", "junín de los andes", "río gallegos",
    "cipolletti", "general roca", "villa la angostura", "puerto madryn",
    "río colorado", "neuquén capital", "las heras", "perito moreno",
    "puerto deseado", "caleta olivia", "pico truncado", "chos malal",
    "plottier", "piedra buena", "comandante piedra buena", "los antiguos",
    # Chile
    "magallanes", "punta arenas", "puerto natales", "torres del paine",
    "coyhaique", "aysén", "aysen", "puerto aysén", "puerto aysen",
    "puerto montt", "chiloé", "chiloe",
    "valdivia", "osorno", "pucón", "pucon", "villa o'higgins",
    "cochrane", "caleta tortel", "puerto williams", "cabo de hornos",
    # Medio ambiente
    "glaciar", "glaciares", "ley de glaciares", "periglacial",
    "minería", "minero", "sobrepesca", "pesca ilegal", "zona económica exclusiva",
    "incendio", "incendio forestal", "contaminación", "derrame",
    "parque nacional", "reserva natural", "área protegida",
    "huemul", "cóndor", "ballena", "lobo marino", "puma", "guanaco",
    "macá tobiano", "fauna patagónica", "especie invasora", "jabalí",
    "microplástico", "cambio climático", "recurso hídrico",
    # Pueblos Originarios
    "mapuche", "tehuelche", "aonikenk", "aónikenk", "kawésqar", "kawesqar",
    "selknam", "selk'nam", "ona", "yagán", "yagan", "yámana", "yamana",
    "haush", "manekenk", "pueblo originario",
    "comunidad indígena", "territorio ancestral",
    # Deportes patagónicos
    "fitz roy", "cerro torre", "nahuel huapi",
    "trail running", "ultra trail", "patagonia run", "ultra fiord",
    "final frontier", "canotaje", "kayak", "escalada", "andinismo",
    "esquí", "esqui", "snowboard", "ski", "cerro catedral",
    "expedición", "trekking", "mountain bike", "ciclismo de montaña",
    "canapino", "turismo carretera", "automovilismo", "rally",
    # Producción y economía regional
    "langostino", "merluza", "pesca artesanal", "golfo san jorge",
    "vaca muerta", "petróleo", "gas patagónico", "energía eólica",
    "frutilla", "cereza", "fruta fina", "vitivinicultura",
    "ganadería patagónica", "oveja", "lana", "carne de guanaco",
    "conicet", "paleontología", "dinosaurio", "hallazgo fósil",
    # Conectividad e infraestructura
    "ruta 3", "ruta 22", "ruta 40", "paso fronterizo",
    "aeropuerto", "vuelo", "aerolíneas", "lade", "jetsmart", "flybondi",
    "conectividad aérea", "puente patagónico",
    # Cultura e historia
    "historia patagónica", "pionero", "inmigrante patagónico",
    "fiesta regional", "festival", "artista patagónico",
    # Islas Malvinas / Falkland Islands
    "malvinas", "falkland", "falklands", "stanley", "islas malvinas",
    "soberanía malvinas", "atlántico sur",
    # Atlántico Sur, islas y Antártida
    "antártida", "antartida", "antártica", "antartica",
    "base antártica", "campaña antártica", "continente blanco",
    "georgias del sur", "sandwich del sur", "aurora austral",
    "islas del atlántico sur", "territorio antártico",
    "dirección nacional del antártico", "dna antártida",
    "inach", "instituto antártico chileno",
    "rompehielos", "buque oceanográfico", "buque patrulla",
    "soberanía antártica", "tratado antártico",
    "isla de los estados", "isla grande de tierra del fuego",
    "canal beagle", "paso drake", "cabo de hornos",
    # Islas disputadas / soberanía austral
    "isla decepción", "islas orcadas", "orcadas del sur", "base orcadas",
    "isla picton", "isla lenox", "isla nueva", "picton lenox nueva",
    "islas del pacífico sur", "isla diego ramírez",
    # Servicios cotidianos
    "clima", "alerta meteorológica", "viento", "nevada", "temporal",
    # Servicio y trámites con anclaje patagónico (becas, subsidios, tarifas)
    "zona fría", "zona fria", "beca magallanes", "beca aysén", "beca aysen",
    "becas patagonia", "beca patagonia", "junaeb", "fuas",
]

# Notas de SERVICIO (dato práctico: quién, cuánto, hasta cuándo, cómo hacerlo).
# Solo suman puntaje: la nota ya pasó el filtro geográfico de PALABRAS_CLAVE.
_PALABRAS_SERVICIO = frozenset([
    "beca", "becas", "subsidio", "subsidios", "postulación", "postulacion",
    "postulaciones", "inscripciones", "plazo", "beneficio", "beneficios",
    "bono", "trámite", "tramite", "requisitos", "tarifa", "tarifas",
    "zona fría", "zona fria", "fuas", "junaeb", "cómo postular", "como postular",
    "fomento", "crédito", "credito", "créditos", "creditos", "financiamiento",
    "pyme", "pymes", "mipyme", "emprendedores", "emprendimiento", "capital semilla",
    "fondo concursable", "fondos concursables", "convocatoria", "sercotec", "corfo",
    "ayuda económica", "ayudas", "línea de crédito", "linea de credito",
])

MAX_HISTORIAL = 50   # artículos en historial.json

DIAS_ES  = ["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
MESES_ES = ["","Enero","Febrero","Marzo","Abril","Mayo","Junio",
            "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]


def fecha_display():
    hoy = datetime.now()
    return f"{DIAS_ES[hoy.weekday()]}, {hoy.day} de {MESES_ES[hoy.month]} de {hoy.year}"


def es_patagonica(titulo, resumen):
    texto = (titulo + " " + resumen).lower()
    return any(kw in texto for kw in PALABRAS_CLAVE)


# POLÍTICA PARTIDARIA: fuera (Marto, 02/01/2027: "noticias políticas no"). Partidos, internas, candidaturas y
# elecciones. No alcanza a Malvinas/soberanía ni a obras o medidas de gobierno con efecto en el territorio.
_POLITICA_PARTIDARIA = re.compile(
    r"libertad avanza|libertari[oa]s?\b|\bLLA\b|\bUCR\b|\bPJ\b|\bUDI\b|peronis|kirchneris|justicialis|radicalismo|"
    r"juntos por el cambio|frente amplio|partido republicano|renovaci[oó]n nacional|chile vamos|"
    r"precandidat|candidat[oa]s? a\b|candidatura|cierre de listas|\belecciones\b|electoral|balotaje|"
    r"intervenci[oó]n del partido|interna partidaria|encuesta pol[ií]tica", re.IGNORECASE)


def es_politica_partidaria(titulo):
    t = re.sub(r"\b(?:LLA|UCR|PJ|UDI)\b", lambda m: m.group(0) if m.group(0).isupper() else "", titulo or "")
    return bool(_POLITICA_PARTIDARIA.search(t))


# Keywords de alta prioridad editorial (peso x3 en el scoring)
_PALABRAS_PRIORITARIAS = frozenset([
    "glaciar", "glaciares", "ley de glaciares", "pesca ilegal",
    "incendio forestal", "incendio", "derrame", "contaminación",
    "mapuche", "tehuelche", "aonikenk", "kawésqar", "kawesqar", "selknam",
    "yagán", "yagan", "yámana", "yamana", "haush", "manekenk",
    "comunidad indígena", "pueblo originario",
    "malvinas", "falkland", "falklands", "antártida", "antartida",
    "soberanía", "inach",
])

_trending_cache = None  # se carga una sola vez por ejecución

def obtener_trending_keywords():
    """Trending searches de Google Trends para AR y CL. Retorna set vacío si falla."""
    global _trending_cache
    if _trending_cache is not None:
        return _trending_cache
    try:
        from pytrends.request import TrendReq
        pytrends = TrendReq(hl='es', tz=180, timeout=(10, 25), retries=1, backoff_factor=0.5)
        kws = set()
        for pais in ('argentina', 'chile'):
            try:
                df = pytrends.trending_searches(pn=pais)
                for term in df[0].str.lower().tolist():
                    kws.add(term)
                    kws.update(w for w in term.split() if len(w) > 3)
            except Exception:
                pass
        _trending_cache = kws
        print(f"  Trending AR+CL: {len(kws)} términos cargados")
        return kws
    except ImportError:
        print("  pytrends no disponible, scoring sin trending")
        _trending_cache = set()
        return set()
    except Exception as e:
        print(f"  Trending no disponible ({e}), scoring sin trending")
        _trending_cache = set()
        return set()


def puntuar_relevancia(titulo, resumen, trending_kw=frozenset()):
    """Cuenta coincidencias de keywords; las prioritarias pesan 3×, trending suma +5."""
    texto = (titulo + " " + resumen).lower()
    score = 0
    for kw in PALABRAS_CLAVE:
        if kw in texto:
            score += 3 if kw in _PALABRAS_PRIORITARIAS else 1
    if trending_kw and any(tk in texto for tk in trending_kw):
        score += 5
    if any(kw in texto for kw in _PALABRAS_SERVICIO):
        score += 4
    return score


def obtener_imagen_rss(entry):
    if hasattr(entry, "media_content") and entry.media_content:
        for m in entry.media_content:
            if m.get("type", "").startswith("image"):
                return m.get("url")
    if hasattr(entry, "enclosures") and entry.enclosures:
        for enc in entry.enclosures:
            if enc.get("type", "").startswith("image"):
                return enc.get("href")
    if hasattr(entry, "media_thumbnail") and entry.media_thumbnail:
        return entry.media_thumbnail[0].get("url")
    return None


# ══════════════════════════════════════════════════════════
#  HISTORIAL
# ══════════════════════════════════════════════════════════

def cargar_historial():
    path = os.path.join(os.path.dirname(__file__), "historial.json")
    if not os.path.exists(path):
        return []
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _id_a_año_mes(nid):
    """Extrae YYYY-MM del ID de nota: '20260416-1210-tapa' → '2026-04'."""
    import re
    m = re.match(r'^(\d{4})(\d{2})\d{2}-', str(nid))
    return f"{m.group(1)}-{m.group(2)}" if m else None


def guardar_historial(articulos):
    """Guarda los últimos MAX_HISTORIAL artículos. Los que salen van a archivo/YYYY-MM.json."""
    base         = os.path.dirname(__file__)
    path         = os.path.join(base, "historial.json")
    archivo_dir  = os.path.join(base, "archivo")
    os.makedirs(archivo_dir, exist_ok=True)

    descartadas = articulos[MAX_HISTORIAL:]
    if descartadas:
        # Agrupar por año-mes según el ID
        por_mes = {}
        for nota in descartadas:
            ym = _id_a_año_mes(nota.get("id", "")) or datetime.now().strftime("%Y-%m")
            por_mes.setdefault(ym, []).append(nota)

        total_nuevas = 0
        for ym, notas_mes in sorted(por_mes.items()):
            path_mes = os.path.join(archivo_dir, f"{ym}.json")
            try:
                with open(path_mes, encoding="utf-8") as f:
                    existentes = json.load(f)
            except Exception:
                existentes = []
            ids_existentes = {n.get("id") for n in existentes}
            nuevas = [n for n in notas_mes if n.get("id") not in ids_existentes]
            if nuevas:
                existentes.extend(nuevas)
                with open(path_mes, "w", encoding="utf-8") as f:
                    json.dump(existentes, f, ensure_ascii=False, indent=2)
                total_nuevas += len(nuevas)
        if total_nuevas:
            print(f"  → {total_nuevas} nota(s) archivadas en archivo/YYYY-MM.json")

    with open(path, "w", encoding="utf-8") as f:
        json.dump(articulos[:MAX_HISTORIAL], f, ensure_ascii=False, indent=2)


def _construir_indice_fotos(base):
    """Mapa {nombre-sin-extensión en minúsculas: ruta relativa real} de fotos/.
    Si un mismo nombre existe en varios formatos, prefiere .webp (el optimizado)."""
    idx = {}
    fotos_dir = os.path.join(base, "fotos")
    for root, _dirs, files in os.walk(fotos_dir):
        for fn in files:
            stem = os.path.splitext(fn)[0].lower()
            rel  = os.path.relpath(os.path.join(root, fn), base)
            if stem not in idx or fn.lower().endswith(".webp"):
                idx[stem] = rel
    return idx


def normalizar_ruta_foto(ref, base, fotos_idx):
    """Repara una referencia a foto cuyo archivo ya no existe en disco (típicamente por
    una migración .jpg/.jpeg→.webp o por moverla a una subcarpeta), buscando el archivo
    real por nombre de base. Deja intactas: URLs externas (Unsplash), rutas que ya
    resuelven, y fotos genuinamente ausentes (no hay reemplazo). Preserva la forma de la
    referencia original (URL absoluta / ruta-raíz / relativa)."""
    if not ref or not isinstance(ref, str):
        return ref
    raw = ref.split("?")[0].split("#")[0]
    if raw.startswith(("http://", "https://")):
        i = raw.find("globalpatagonia.org")
        if i == -1:
            return ref  # imagen externa (Unsplash, etc.) → no tocar
        local   = raw[i + len("globalpatagonia.org"):].lstrip("/")
        prefijo = "https://globalpatagonia.org/"
    elif raw.startswith("/"):
        local, prefijo = raw.lstrip("/"), "/"
    else:
        local, prefijo = raw, ""
    if not local.startswith("fotos/"):
        return ref
    if os.path.isfile(os.path.join(base, local)):
        return ref  # ya resuelve, nada que reparar
    real = fotos_idx.get(os.path.splitext(os.path.basename(local))[0].lower())
    return prefijo + real if real else ref  # sin reemplazo → se deja como está


def actualizar_search_index():
    """Construye/actualiza search-index.json con todas las notas publicadas."""
    base       = os.path.dirname(__file__)
    index_path = os.path.join(base, "search-index.json")

    try:
        with open(index_path, encoding="utf-8") as f:
            indice = json.load(f)
    except Exception:
        indice = []

    # Índice de fotos reales para auto-reparar rutas obsoletas (migraciones, mudanzas)
    fotos_idx = _construir_indice_fotos(base)

    # Auto-sanado: revalida y corrige las rutas de las entradas ya indexadas en cada corrida,
    # así una migración de fotos posterior nunca deja el buscador con imágenes rotas.
    reparadas = 0
    for n in indice:
        img = n.get("imagen")
        if img:
            nuevo = normalizar_ruta_foto(img, base, fotos_idx)
            if nuevo != img:
                n["imagen"] = nuevo
                reparadas += 1

    ids_existentes = {n["id"] for n in indice if n.get("id")}
    nuevas = []

    def _agregar(nota):
        nid = nota.get("id")
        if not nid or nid in ids_existentes:
            return
        ids_existentes.add(nid)
        nuevas.append({
            "id":       nid,
            "titulo":   nota.get("titulo", ""),
            "bajada":   nota.get("bajada", ""),
            "fecha":    nota.get("fecha", ""),
            "categoria": nota.get("categoria", nota.get("tag", "")),
            "imagen":   normalizar_ruta_foto(nota.get("imagen", ""), base, fotos_idx),
        })

    fuentes = [
        "historial.json", "noticias.json", "historias.json",
        "turismo.json", "deportes_feed.json", "propios.json",
        "propios_historial.json", "negocios.json", "guias.json",
        "cultura.json", "guias_historial.json", "deportes_historial.json",
    ]
    for nombre in fuentes:
        ruta = os.path.join(base, nombre)
        if not os.path.exists(ruta):
            continue
        try:
            with open(ruta, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                if data.get("tapa"):
                    _agregar(data["tapa"])
                for clave in ("secundarias", "noticias", "historias", "notas"):
                    for n in data.get(clave, []):
                        _agregar(n)
            elif isinstance(data, list):
                for n in data:
                    _agregar(n)
        except Exception:
            pass

    # Escanear archivo/YYYY-MM.json
    archivo_dir = os.path.join(base, "archivo")
    if os.path.isdir(archivo_dir):
        for fname in sorted(os.listdir(archivo_dir)):
            if fname.endswith(".json"):
                try:
                    with open(os.path.join(archivo_dir, fname), encoding="utf-8") as f:
                        for n in json.load(f):
                            _agregar(n)
                except Exception:
                    pass

    # Migración: leer archivo.json legado si existe
    archivo_legado = os.path.join(base, "archivo.json")
    if os.path.exists(archivo_legado):
        try:
            with open(archivo_legado, encoding="utf-8") as f:
                data = json.load(f)
            for n in data.get("notas", []):
                _agregar(n)
        except Exception:
            pass

    # El buscador enlaza a notas/ID.html: una entrada sin página manda al lector a un 404.
    # Se filtran las viejas y también las candidatas nuevas (entran cuando su página exista).
    def _tiene_pagina(n):
        return os.path.exists(os.path.join(base, "notas", f"{n.get('id')}.html"))
    antes = len(indice)
    indice = [n for n in indice if _tiene_pagina(n)]
    huerfanas = antes - len(indice)
    nuevas = [n for n in nuevas if _tiene_pagina(n)]

    if nuevas or reparadas or huerfanas:
        if nuevas:
            indice = nuevas + indice
            indice.sort(key=lambda n: n.get("fecha", ""), reverse=True)
        with open(index_path, "w", encoding="utf-8") as f:
            json.dump(indice, f, ensure_ascii=False, indent=2)
        partes = []
        if nuevas:
            partes.append(f"{len(nuevas)} nota(s) agregada(s)")
        if reparadas:
            partes.append(f"{reparadas} ruta(s) de foto auto-reparada(s)")
        if huerfanas:
            partes.append(f"{huerfanas} entrada(s) sin página quitada(s)")
        print(f"  → Índice de búsqueda: {', '.join(partes)} ({len(indice)} total)")
    else:
        print(f"  → Índice de búsqueda sin cambios ({len(indice)} notas)")


def cargar_vetadas():
    """Carga urls_vetadas.json → (set de URLs, lista de frases de título bloqueadas)."""
    ruta = os.path.join(os.path.dirname(__file__), "urls_vetadas.json")
    try:
        with open(ruta, encoding="utf-8") as f:
            data = json.load(f)
        urls    = set(data.get("urls", []))
        titulos = [t.lower() for t in data.get("titulos", [])]
        if urls or titulos:
            print(f"  Vetadas: {len(urls)} URLs · {len(titulos)} frases de título")
        return urls, titulos
    except FileNotFoundError:
        return set(), []
    except Exception as e:
        print(f"  ⚠ No se pudo leer urls_vetadas.json: {e}")
        return set(), []


def _normalizar_url(url):
    """Quita parámetros de tracking (UTM, fbclid, etc.) y trailing slash para comparación."""
    if not url:
        return ""
    from urllib.parse import urlparse, urlencode, parse_qs, urlunparse
    TRACKING = {'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content',
                'fbclid', 'gclid', 'mc_cid', 'mc_eid', 'ref', 'source'}
    try:
        p = urlparse(url)
        params = {k: v for k, v in parse_qs(p.query, keep_blank_values=False).items()
                  if k not in TRACKING}
        return urlunparse((p.scheme, p.netloc, p.path, p.params,
                           urlencode(params, doseq=True), '')).rstrip('/')
    except Exception:
        return url.rstrip('/')


_URLS_PUBLICADAS_PATH = os.path.join(os.path.dirname(__file__), "urls_publicadas.json")


def _cargar_urls_publicadas():
    """Carga el registro persistente de URLs publicadas (sobrevive al rolling de historial)."""
    try:
        with open(_URLS_PUBLICADAS_PATH, encoding="utf-8") as f:
            return {_normalizar_url(u) for u in json.load(f)}
    except FileNotFoundError:
        return set()
    except Exception as e:
        print(f"  ⚠ No se pudo leer urls_publicadas.json: {e}")
        return set()


def _persistir_urls_nuevas(articulos):
    """Agrega las URLs de los artículos al registro persistente."""
    existentes = _cargar_urls_publicadas()
    nuevas = {_normalizar_url(a.get("url_original", "")) for a in articulos
              if a.get("url_original")}
    nuevas.discard("")
    por_agregar = nuevas - existentes
    if por_agregar:
        existentes.update(por_agregar)
        with open(_URLS_PUBLICADAS_PATH, "w", encoding="utf-8") as f:
            json.dump(sorted(existentes), f, ensure_ascii=False, indent=2)
        print(f"  → {len(por_agregar)} URL(s) registradas en urls_publicadas.json")


def urls_ya_publicadas(historial):
    # URLs del historial rolling (últimas ~50 notas)
    urls = {_normalizar_url(a.get("url_original", "")) for a in historial
            if a.get("url_original")}
    # URLs históricas persistentes (todas las publicadas alguna vez)
    urls.update(_cargar_urls_publicadas())
    # URLs vetadas manualmente
    urls_v, _ = cargar_vetadas()
    urls.update({_normalizar_url(u) for u in urls_v})
    urls.discard("")
    return urls


# ══════════════════════════════════════════════════════════
#  Anti-duplicados temáticos
# ══════════════════════════════════════════════════════════

_STOPWORDS = {
    'para', 'como', 'entre', 'sobre', 'desde', 'hasta', 'cada', 'todo',
    'pero', 'muy', 'mas', 'los', 'las', 'una', 'uno', 'del', 'que', 'por',
    'con', 'sin', 'fue', 'era', 'han', 'sus', 'the', 'and', 'for', 'from',
    'tras', 'tres', 'esta', 'este', 'hace', 'tiene', 'ser', 'dos', 'vez',
    'mas', 'all', 'not', 'los', 'las', 'le', 'les', 'donde', 'cuando',
}


def _tokenizar_titulo(titulo):
    """Extrae palabras significativas de un título, usando prefijos (5 chars)
    para absorber variaciones de plural/singular (ej: antártico/antárticos)."""
    tokens = {w for w in re.findall(r'[a-záéíóúñ]{4,}', titulo.lower())
              if w not in _STOPWORDS}
    return {t[:5] for t in tokens}  # Prefix para unificar sing/plural


def verificar_duplicado_tematico(nota, historial, dias=5, dias_titulo=60, umbral_titulo=0.70):
    """Detecta si una nota cubre el mismo tema que otra ya publicada.
    - Últimos `dias`: mismo tema (similitud de título >= 30–40 %).
    - Hasta `dias_titulo`: título casi idéntico (>= umbral_titulo), para la misma
      noticia republicada semanas después (ej. "INACH invita a redescubrir el legado
      de Ramón Cañas", 28/09 y 25/10).
    Retorna (True, id_conflicto, similitud) o False."""
    from datetime import timedelta

    if not nota or not nota.get("titulo") or not nota.get("fuente"):
        return False

    tokens_nuevos = _tokenizar_titulo(nota["titulo"])
    if len(tokens_nuevos) < 2:
        return False

    hace_n_dias = (datetime.now() - timedelta(days=dias)).strftime('%Y%m%d')
    hace_titulo = (datetime.now() - timedelta(days=dias_titulo)).strftime('%Y%m%d')

    for art in historial:
        art_id = art.get("id", "")
        art_fecha = art_id[:8] if len(art_id) >= 8 else ""
        if art_fecha < hace_titulo:
            continue
        reciente = art_fecha >= hace_n_dias
        if not art.get("titulo"):
            continue

        tokens_art = _tokenizar_titulo(art["titulo"])
        if len(tokens_art) < 2:
            continue

        inter = tokens_nuevos & tokens_art
        union = tokens_nuevos | tokens_art
        sim = len(inter) / len(union) if union else 0

        # Mismo medio: umbral más bajo para atrapar eventos semanales repetidos
        misma_fuente = (art.get("fuente", "").lower() == nota.get("fuente", "").lower()
                        and art.get("fuente", ""))
        umbral = (0.30 if misma_fuente else 0.40) if reciente else umbral_titulo
        if sim >= umbral:
            return (True, art["id"], sim)

    return False


def buscar_reemplazo_en_historial(historial, ids_excluidos, dias=7):
    """Busca una nota de calidad en el historial para reemplazar una duplicada.
    Prioriza ex-tapas, luego por fecha más reciente."""
    from datetime import timedelta

    hace_n_dias = (datetime.now() - timedelta(days=dias)).strftime('%Y%m%d')
    ids_set = set(ids_excluidos)

    def _elegible(art):
        """Solo notas del robot con fecha en el ID. Las manuales/permanentes
        (c4-*, historia-*, cultura-*) y las de sección (excluir_feed) NUNCA
        pueden volver al feed de portada."""
        art_id = art.get("id", "")
        if art.get("excluir_feed"):
            return None
        if not art_id[:8].isdigit():
            return None
        if art_id in ids_set:
            return None
        if not art.get("titulo") or not art.get("cuerpo"):
            return None
        return art_id[:8]

    candidatas = []
    for art in historial:
        art_fecha = _elegible(art)
        if not art_fecha or art_fecha < hace_n_dias:
            continue
        es_tapa = art["id"].endswith("-tapa")
        candidatas.append((es_tapa, art_fecha, art))

    if not candidatas:
        # Ampliar a 14 días
        hace_14 = (datetime.now() - timedelta(days=14)).strftime('%Y%m%d')
        for art in historial:
            art_fecha = _elegible(art)
            if not art_fecha or art_fecha < hace_14 or art_fecha >= hace_n_dias:
                continue
            es_tapa = art["id"].endswith("-tapa")
            candidatas.append((es_tapa, art_fecha, art))

    if not candidatas:
        return None

    # Priorizar ex-tapas, luego más recientes
    return max(candidatas, key=lambda x: (x[0], x[1]))[2]


# ══════════════════════════════════════════════════════════
#  RSS
# ══════════════════════════════════════════════════════════

_UA_FEEDS = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"

REGIONES_CHILE = {
    "Nacional Chile", "Magallanes", "Aysén", "Los Lagos", "Los Ríos",
    "Antártica Chile", "Malvinas",
}

def fetch_noticias_crudas():
    ar, cl = [], []
    print(f"\n{'='*55}")
    print(f"  GLOBALpatagonia — Actualizando noticias")
    print(f"  {fecha_display()}")
    print(f"{'='*55}\n")

    trending_kw = obtener_trending_keywords()
    _, titulos_vetados = cargar_vetadas()

    fuentes_caidas = []
    for fuente in FUENTES_RSS:
        print(f"  Leyendo: {fuente['nombre']} ...", end=" ", flush=True)
        try:
            # UA de navegador: varios medios (p.ej. Penguin News) no responden al UA por defecto de feedparser.
            feed = feedparser.parse(fuente["url"], agent=_UA_FEEDS)
            # Feed caído ≠ día sin noticias: 404/403, HTML en vez de RSS o feed vacío dan 0 entradas
            # sin lanzar error. Se registra aparte para avisar en el Action.
            if not feed.entries:
                _status = getattr(feed, "status", None)
                _motivo = (f"HTTP {_status}" if _status and _status >= 400
                           else "no es RSS/Atom" if getattr(feed, "bozo", 0) else "feed vacío")
                fuentes_caidas.append(f"{fuente['nombre']} ({_motivo})")
                print(f"⚠ FEED CAÍDO — {_motivo}")
                continue
            encontradas = 0
            for entry in feed.entries[:20]:
                titulo  = entry.get("title", "")
                resumen = entry.get("summary", "")
                if not titulo:
                    continue
                # Descartar artículos publicados hace más de 14 días
                pub = entry.get("published_parsed")
                if pub:
                    age_days = (time.time() - calendar.timegm(pub)) / 86400
                    if age_days > 14:
                        continue
                # Descartar artículos con título vetado manualmente
                titulo_lower = titulo.lower()
                if any(frase in titulo_lower for frase in titulos_vetados):
                    continue
                if es_politica_partidaria(titulo):
                    continue
                if es_patagonica(titulo, resumen):
                    articulo = {
                        "fuente":           fuente["nombre"],
                        "region":           fuente["region"],
                        "titulo_original":  titulo,
                        "resumen_original": resumen[:250] if resumen else "",
                        "url":              entry.get("link", ""),
                        "imagen_rss":       obtener_imagen_rss(entry),
                        "score":            puntuar_relevancia(titulo, resumen, trending_kw),
                    }
                    if fuente["region"] in REGIONES_CHILE:
                        cl.append(articulo)
                    else:
                        ar.append(articulo)
                    encontradas += 1
            print(f"{encontradas} patagónicas")
        except Exception as e:
            fuentes_caidas.append(f"{fuente['nombre']} (error: {str(e)[:60]})")
            print(f"error ({e})")

    if fuentes_caidas:
        # Anotación visible en el resumen del run de GitHub Actions (no corta el flujo).
        print(f"\n::warning title=Fuentes caídas ({len(fuentes_caidas)} de {len(FUENTES_RSS)})::"
              + "; ".join(fuentes_caidas))

    for art in fetch_fuentes_web(trending_kw, titulos_vetados):
        (cl if art["region"] in REGIONES_CHILE else ar).append(art)

    # Ordenar por relevancia antes de recortar (las más patagónicas primero)
    ar.sort(key=lambda x: x["score"], reverse=True)
    cl.sort(key=lambda x: x["score"], reverse=True)

    # Pool balanceado: hasta 15 AR + hasta 10 CL (garantía mínima de cobertura chilena)
    pool = ar[:15] + cl[:10]
    print(f"\n  Total encontradas: {len(ar)+len(cl)} ({len(ar)} AR · {len(cl)} CL)")
    print(f"  Pool para Claude: {len(pool)} ({min(len(ar),15)} AR · {min(len(cl),10)} CL)\n")
    return pool


# ══════════════════════════════════════════════════════════
#  CLAUDE — REESCRITURA EDITORIAL
# ══════════════════════════════════════════════════════════

def texto_articulo_fuente(url, max_chars=2600):
    """Texto de los párrafos del artículo fuente (nombres, cifras, lugares). '' si falla."""
    import html as _html
    from urllib.error import URLError
    if not url:
        return ""
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })
        with urllib.request.urlopen(req, timeout=8) as resp:
            raw = resp.read(600000).decode("utf-8", errors="ignore")
        raw = re.sub(r"<(script|style|nav|footer|header)[^>]*>.*?</\1>", "", raw, flags=re.S | re.I)
        pars = []
        for p in re.findall(r"<p[^>]*>(.*?)</p>", raw, flags=re.S | re.I):
            t = re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", "", p))).strip()
            if len(t) >= 70:
                pars.append(t)
        return "\n".join(pars)[:max_chars]
    except Exception:
        return ""


def enriquecer_con_texto_fuente(noticias):
    """Agrega 'texto_fuente' a cada candidata (en paralelo) para que el LLM no escriba solo con el resumen RSS."""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=8) as ex:
        textos = list(ex.map(lambda n: texto_articulo_fuente(n.get("url", "")), noticias))
    for n, t in zip(noticias, textos):
        n["texto_fuente"] = t
    ok = sum(1 for t in textos if t)
    print(f"  Texto completo de la fuente leído: {ok}/{len(noticias)}")


def auditar_fidelidad(datos, noticias):
    """Avisa (no bloquea) si una nota generada trae cifras o nombres propios que no están en su fuente."""
    import unicodedata as _u
    def norm(t):
        return _u.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    por_url = {_normalizar_url(n["url"]): n for n in noticias}
    def notas_de(o):
        if isinstance(o, dict):
            if o.get("cuerpo") and o.get("url_original"):
                yield o
            for v in o.values():
                yield from notas_de(v)
        elif isinstance(o, list):
            for v in o:
                yield from notas_de(v)
    for nota in notas_de(datos):
        src = por_url.get(_normalizar_url(nota["url_original"]))
        if not src:
            continue
        base = norm(" ".join([src.get("titulo_original", ""), src.get("resumen_original", ""), src.get("texto_fuente", "")]))
        if not src.get("texto_fuente"):
            print(f"  ⚠ [{nota.get('id')}] sin texto completo de la fuente: revisar a mano")
            continue
        cuerpo = nota["cuerpo"]
        nums = {n for n in re.findall(r"\d[\d.,]*", cuerpo) if len(n) > 1 and n.strip(".,") not in base}
        nombres = {m for m in re.findall(r"(?<![.¿¡])\s([A-ZÁÉÍÓÚ][a-záéíóúñ]+(?:\s[A-ZÁÉÍÓÚ][a-záéíóúñ]+)+)", cuerpo) if norm(m) not in base}
        if nums or nombres:
            print(f"  ⚠ [{nota.get('id')}] datos que no están en la fuente → cifras: {sorted(nums)[:6]} · nombres: {sorted(nombres)[:6]}")


def reescribir_con_claude(noticias_crudas, historial, es_domingo=False):
    """
    Claude elige y reescribe notas NUEVAS del RSS de hoy para cada sección:
      - 1 tapa (la más cubierta por múltiples medios)
      - 2 secundarias (no deportes)
      - 1 deportes (para rotación diaria de Deportes y Aventura)
      - 1 negocios (economía/empresas)
      - 1 cultura (solo domingos)
      - 1 turismo (solo domingos)
      - 5 ticker
    Todo viene del RSS de hoy — nunca de notas viejas.
    """
    if not noticias_crudas:
        print("  ⚠ No se encontraron noticias patagónicas.")
        return None

    ya_publicadas   = urls_ya_publicadas(historial)
    noticias_nuevas = [n for n in noticias_crudas if _normalizar_url(n["url"]) not in ya_publicadas]
    print(f"  Noticias nuevas (no publicadas aún): {len(noticias_nuevas)}")

    if not noticias_nuevas:
        print("  ⚠ No hay noticias nuevas para agregar hoy.")
        return None

    enriquecer_con_texto_fuente(noticias_nuevas)
    listado = ""
    for i, n in enumerate(noticias_nuevas):
        bloque_texto = f"\nTexto de la fuente:\n{n['texto_fuente']}" if n.get("texto_fuente") else ""
        listado += f"""
--- Noticia {i+1} ---
Fuente: {n['fuente']} ({n['region']})
Título original: {n['titulo_original']}
Resumen: {n['resumen_original']}{bloque_texto}
URL: {n['url']}
"""

    # Títulos publicados en los últimos 5 días para que Claude evite repetir temas
    from datetime import timedelta
    hace_5_dias = (datetime.now() - timedelta(days=5)).strftime('%Y%m%d')
    titulos_recientes = []
    for art in historial:
        art_id = art.get("id", "")
        art_fecha = art_id[:8] if len(art_id) >= 8 else ""
        if art_fecha >= hace_5_dias and art.get("titulo"):
            titulos_recientes.append(f"- {art.get('titulo')}")
    temas_recientes_bloque = ""
    if titulos_recientes:
        temas_recientes_bloque = (
            "\nTEMAS YA CUBIERTOS en los últimos 5 días "
            "(NO elegir notas sobre el mismo tema aunque la URL sea diferente):\n"
            + "\n".join(titulos_recientes[:40])
            + "\n"
        )

    hoy = datetime.now().strftime('%Y%m%d-%H%M')

    seccion_domingo = ""
    if es_domingo:
        seccion_domingo = f"""
  "cultura": {{
    "id": "{hoy}-cul",
    "titulo": "Título (máx 12 palabras; oración completa con verbo, sin estilo telegráfico)",
    "bajada": "Una oración con dato concreto",
    "cuerpo": "Artículo completo con párrafos separados por \\n\\n (400-600 palabras)",
    "tag": "🎭 Cultura",
    "categoria": "cultura|historia|pueblos originarios",
    "fuente": "...",
    "url_original": "url completa",
    "pais": "argentina|chile|ambos|malvinas",
    "imagen": null,
    "imagen_keywords": "2-3 palabras en español",
    "excluir_feed": true
  }},
  "turismo": {{
    "id": "{hoy}-tur",
    "titulo": "Título (máx 12 palabras; oración completa con verbo, sin estilo telegráfico)",
    "bajada": "Una oración con dato concreto",
    "cuerpo": "Artículo completo con párrafos separados por \\n\\n (400-600 palabras)",
    "tag": "🏔 Turismo",
    "categoria": "turismo",
    "fuente": "...",
    "url_original": "url completa",
    "pais": "argentina|chile|ambos|malvinas",
    "imagen": null,
    "imagen_keywords": "2-3 palabras en español",
    "excluir_feed": true
  }},"""
    else:
        seccion_domingo = """
  "cultura": null,
  "turismo": null,"""

    prompt = f"""Sos el editor jefe de GLOBALpatagonia, el primer medio digital panpatagónico. Slogan: "Sur Global, principio de todo." Cobertura: Argentina y Chile sin fronteras.

IDENTIDAD EDITORIAL:
- La Patagonia no es periferia — es el comienzo. Escribís desde adentro, no desde Buenos Aires ni Santiago.
- Voz: directa, contextual, apasionada por la región, rigurosa. Nunca alarmista, nunca partidaria.
- Cada nota tiene perspectiva propia: qué significa para la Patagonia binacional, antecedentes, qué viene después.
- Si el hecho cruza la frontera Argentina-Chile, marcarlo siempre.
- NUNCA copiés párrafos de la fuente. Reescribí con voz propia.
- FIDELIDAD A LA FUENTE: usá los datos del "Texto de la fuente". Conservá los NOMBRES de investigadores, autoridades y organismos con su cargo (ej. quién lidera un proyecto, instituciones que participan), el lugar exacto, las cifras, fechas y citas relevantes. Es lo que más valoran los lectores. No inventes mecanismos, resultados ni cifras que la fuente no diga; si un dato no está en el texto, no lo agregues. El análisis propio va después de los hechos, nunca en su lugar.
- ESTILO GLOBALpatagonia: abrí con el hecho concreto (quién, qué, dónde, cuánto). Seguí con las personas e instituciones, cómo funciona o qué pasó, y el contexto regional. Cerrá con lo que significa para la Patagonia binacional (comparación con el otro lado de la frontera, antecedentes, qué falta o qué viene), marcando con claridad qué es dato de la fuente y qué es lectura nuestra. Una nota nuestra tiene que ser más completa y útil que la original, nunca más pobre ni con relleno genérico.

CRITERIO DE SELECCIÓN:
✓ Medio Ambiente: glaciares, agua, fauna, ecosistemas, legislación ambiental, especies invasoras, contaminación
✓ Pueblos Originarios: Tehuelche (Aónikenk), Mapuche, Selk'nam (Ona), Kawésqar (Alacalufe), Yagán (Yámana), Haush (Manekenk) — cualquier nota sobre estos pueblos entra siempre: territorio, derechos, lengua, cultura viva, comunidades actuales
✓ Deportes Patagónicos: SOLO deportes que se practican en o son distintivos de la Patagonia — trail running, escalada en roca/hielo, kayak de mar/río, ski/snowboard, mountainbike de montaña, triatlón, carreras de aventura, andinismo, trekking de larga distancia, surf en costas patagónicas, natación en aguas frías/lagos. EXCEPCIÓN PRIORITARIA: deportes inclusivos o adaptados para personas con discapacidad en Patagonia — cualquier deporte en formato inclusivo/adaptado entra siempre, independientemente del deporte específico (básquet en silla de ruedas, atletismo adaptado, natación para ciegos, taller deportivo inclusivo, etc.). La inclusión/adaptación es el valor editorial, no el deporte. DESCARTAR: rugby, fútbol, básquet, tenis, athletics, cualquier deporte de equipo nacional o internacional sin anclaje patagónico concreto (ej: Los Pumas, selección argentina, torneos nacionales) — EXCEPTO si son versión inclusiva o adaptada.
✓ Desarrollo & Producción: economía regional, pesca, ganadería, energía, infraestructura, conectividad
✓ Cultura: arte, música, identidad, historia, gastronomía, fiestas regionales, pioneros
✓ Ciencia & Tecnología: hallazgos CONICET, paleontología, innovación aplicada al territorio
✓ Turismo & Guías: destinos, temporadas, premios internacionales a Patagonia
✓ Negocios: empresas, producción, pesca comercial, energía, comercio, economía regional
✓ Servicio útil para residentes y viajeros (los lectores lo buscan y lo comparten): becas, fomento, créditos, ayudas y fondos para pymes y emprendedores (Sercotec, Corfo, capital semilla, convocatorias), subsidios, plazos de postulación, cambios de tarifas o beneficios (Zona Fría, subsidio de gas o luz, FUAS, becas Junaeb/Patagonia). Elegí estas notas cuando traen dato práctico (quién puede, cuánto, hasta cuándo, cómo se hace). Si hay una con plazo vigente o que cambia el bolsillo de los residentes, incluí al menos UNA como secundaria. Escribilas como guía: qué cambia, a quién afecta, pasos y fecha límite al principio.
✓ Atlántico Sur & Antártida: Malvinas, Georgias del Sur, Sándwich del Sur, Orcadas del Sur, isla Decepción, islas Picton/Lenox/Nueva, base antártica, soberanía, expediciones, tratado antártico, buques, paso Drake, canal Beagle, isla de los Estados. INACH (Instituto Antártico Chileno): sus notas son de alta prioridad — investigación científica, expediciones, biodiversidad antártica.

PRIORIDADES para la TAPA — orden estricto:
1. MEDIO AMBIENTE CRÍTICO: glaciares, pesca ilegal en ZEE, incendios, especies en peligro → TAPA AUTOMÁTICA.
2. PUEBLOS ORIGINARIOS: cualquier nota sobre comunidades originarias patagónicas con hecho concreto.
3. PRODUCCIÓN CON IDENTIDAD: historia de productor patagónico, primer hito económico local.
4. TURISMO & CULTURA: destinos, fiestas regionales, artistas, premiaciones.
5. DESARROLLO: infraestructura, conectividad, energía con impacto concreto.
TAPA: si la misma historia aparece en múltiples medios, tiene prioridad automática.

DESCARTAR SIEMPRE: policiales, accidentes de tránsito, crónica roja, economía nacional sin anclaje patagónico.
NADA DE POLÍTICA: descartá toda nota sobre partidos, internas, intervenciones partidarias, candidatos, listas, elecciones, encuestas, peleas o declaraciones entre dirigentes, aunque ocurra en la Patagonia. Una medida de gobierno solo entra si el centro de la nota es el hecho concreto (obra, servicio, ambiente, producción), no el dirigente.

FUENTES EN INGLÉS (Penguin News — Malvinas/Falkland Islands): las notas pueden llegar en inglés. Traducí y reescribí en español con voz propia. El campo "pais" para estas notas es "malvinas".

Tenés estas noticias NUEVAS de hoy disponibles:
{listado}

Tu tarea — elegí notas DISTINTAS para cada sección (sin repetir la misma URL en dos secciones).
Devolvé EXACTAMENTE este JSON (sin texto adicional):
{{
  "ticker": ["titular corto 1", "titular corto 2", "titular corto 3", "titular corto 4", "titular corto 5"],
  "tapa": {{
    "id": "{hoy}-tapa",
    "titulo": "Título reescrito (máx 15 palabras; oración completa con verbo, sin estilo telegráfico)",
    "bajada": "Bajada con contexto y ángulo propio (2-3 oraciones)",
    "cuerpo": "Artículo completo con párrafos separados por \\n\\n (450-650 palabras)",
    "tag": "emoji + categoría",
    "categoria": "medio ambiente|pueblos originarios|turismo|cultura|ciencia|producción|conectividad|bienestar|pesca|historia|general",
    "fuente": "Nombre del medio original",
    "url_original": "url completa",
    "pais": "argentina|chile|ambos|malvinas",
    "imagen": null,
    "imagen_keywords": "2-3 palabras en español"
  }},
  "secundarias": [
    {{
      "id": "{hoy}-sec1",
      "titulo": "Título (máx 12 palabras; oración completa con verbo, sin estilo telegráfico)",
      "bajada": "Una oración con dato concreto",
      "cuerpo": "Artículo completo con párrafos separados por \\n\\n (400-600 palabras)",
      "tag": "· Categoría ·",
      "categoria": "...",
      "fuente": "...",
      "url_original": "url completa",
      "pais": "argentina|chile|ambos|malvinas",
      "imagen": null,
      "imagen_keywords": "2-3 palabras en español"
    }},
    {{
      "id": "{hoy}-sec2",
      "titulo": "Título (máx 12 palabras; oración completa con verbo, sin estilo telegráfico)",
      "bajada": "Una oración con dato concreto",
      "cuerpo": "Artículo completo con párrafos separados por \\n\\n (400-600 palabras)",
      "tag": "· Categoría ·",
      "categoria": "...",
      "fuente": "...",
      "url_original": "url completa",
      "pais": "argentina|chile|ambos|malvinas",
      "imagen": null,
      "imagen_keywords": "2-3 palabras en español"
    }}
  ],
  "deportes": {{
    "id": "{hoy}-dep",
    "titulo": "Título (máx 12 palabras; oración completa con verbo, sin estilo telegráfico)",
    "bajada": "Una oración con dato concreto",
    "cuerpo": "Artículo completo con párrafos separados por \\n\\n (400-600 palabras)",
    "tag": "🏃 Deportes",
    "categoria": "deportes",
    "fuente": "...",
    "url_original": "url completa",
    "pais": "argentina|chile|ambos|malvinas",
    "imagen": null,
    "imagen_keywords": "2-3 palabras en español",
    "excluir_feed": true
  }},{seccion_domingo}
  "negocios": {{
    "id": "{hoy}-neg",
    "titulo": "Título sobre economía/empresas patagónicas (máx 12 palabras; oración completa con verbo, sin estilo telegráfico)",
    "bajada": "Una oración con dato económico concreto",
    "cuerpo": "Artículo completo con párrafos separados por \\n\\n (400-600 palabras)",
    "tag": "💼 Economía",
    "categoria": "economia",
    "fuente": "...",
    "url_original": "url completa",
    "pais": "argentina|chile|ambos|malvinas",
    "imagen": null,
    "imagen_keywords": "2-3 palabras en español",
    "excluir_feed": true
  }}
}}

REGLAS CRÍTICAS:
- COBERTURA BINACIONAL (OBLIGATORIO): al menos UNA de las dos secundarias debe ser de fuente chilena (región: Magallanes, Aysén, Los Lagos, Los Ríos, Nacional Chile, Antártica Chile). Si la tapa ya es chilena, igual una secundaria debe ser chilena. GLOBALpatagonia es panpatagónico — sin presencia chilena diaria no cumple su identidad editorial. Si no hay noticias chilenas disponibles hoy, indicarlo en "pais" igual.
- TAPA y SECUNDARIAS: nunca deportes, aventura, trail, escalada, ski, kayak, natación — esos van solo a "deportes".
- DEPORTES — criterio excluyente: la nota debe ser sobre un deporte que se practica EN la Patagonia o es identitario de la región: trail running, escalada en roca/hielo, kayak de mar o río, ski/snowboard en cerros patagónicos, mountainbike de montaña, triatlón, carreras de aventura, andinismo, trekking, surf costero, natación en lagos/ríos/mar patagónico. PRIORIDAD ESPECIAL — deportes inclusivos/adaptados: cualquier nota sobre deporte inclusivo o adaptado para personas con discapacidad en Patagonia entra SIEMPRE en deportes, sin importar el deporte específico (básquet en silla de ruedas, atletismo adaptado, talleres deportivos inclusivos, natación para personas ciegas, etc.) — la inclusión/adaptación es el valor editorial. VETO ABSOLUTO solo para versiones NO inclusivas (poné null si solo hay estas): rugby (incluyendo Los Pumas, Los Pumas 7s, URBA, selección argentina de rugby), fútbol (cualquier liga, cualquier equipo, cualquier selección), básquet, tenis, atletismo de pista, selecciones nacionales de cualquier deporte, torneos nacionales/internacionales de deportes convencionales (SVNS, Hong Kong Sevens, Sudamericano de atletismo, etc.). Un deporte es patagónico si el EVENTO o el ATLETA es de una ciudad o provincia de la Patagonia — no alcanza con que el deportista sea "argentino". Si la nota de deportes no cumple este criterio, poné null aunque haya notas disponibles.
- Cada sección debe usar una noticia DISTINTA (URLs diferentes).
- Si no hay nota de deportes patagónicos disponible hoy, poné null en "deportes".
- Si no hay nota de economía/empresas, poné null en "negocios".
{"- HOY ES DOMINGO: completar cultura y turismo con notas del RSS de hoy." if es_domingo else "- Hoy no es domingo: cultura y turismo van en null."}
- IMÁGENES — imagen_keywords: describí siempre el HECHO FÍSICO o el LUGAR, nunca a un político ni a una declaración institucional. Ejemplos correctos: "incendio edificio noche", "bomberos rescate", "glaciar patagonia", "ballena atlántico sur". Ejemplos incorrectos: "gobernador santa cruz", "ministro conferencia prensa".
- IMÁGENES — skip_og_image: si la url_original es principalmente sobre reacciones o declaraciones de políticos (gobernador, ministro, intendente, diputado, senador, presidente) ante un hecho noticioso, agregá `"skip_og_image": true` a la nota. Esto le dice al sistema que ignore la foto del artículo fuente (que suele mostrar al político) y busque en Unsplash usando imagen_keywords.
{temas_recientes_bloque}"""

    def _extraer_json(texto):
        if "```" in texto:
            for parte in texto.split("```"):
                p = parte.strip()
                if p.startswith("json"):
                    texto = p[4:].strip(); break
                elif p.strip().startswith("{"):
                    texto = p.strip(); break
        inicio = texto.find("{")
        fin    = texto.rfind("}") + 1
        if inicio >= 0 and fin > inicio:
            texto = texto[inicio:fin]
        return texto

    def _reparar_json(texto):
        """Arregla el defecto más común de DeepSeek en este JSON: comas colgantes
        antes de un } o ] de cierre (p.ej. último campo de un objeto o último
        elemento del ticker)."""
        return re.sub(r',(\s*[}\]])', r'\1', texto)

    ultimo_error = None
    ultimo_texto = ""
    for intento in range(1, 4):
        sufijo = f" (intento {intento}/3)" if intento > 1 else ""
        print(f"  Enviando a LLM para reescritura editorial...{sufijo}", end=" ", flush=True)
        try:
            mensajes = [{"role": "user", "content": prompt}]
            if intento > 1 and ultimo_texto:
                mensajes.append({"role": "assistant", "content": ultimo_texto})
                mensajes.append({"role": "user", "content":
                    "Tu respuesta anterior no era JSON válido. "
                    "Devolvé ÚNICAMENTE el objeto JSON pedido, sin texto antes ni después, "
                    "asegurándote de escapar correctamente comillas y saltos de línea dentro de las strings."
                })
            ultimo_texto = llamar_llm(mensajes, max_tokens=10000, forzar_claude=(intento == 3))
            texto = _extraer_json(ultimo_texto)
            try:
                datos = json.loads(texto)
            except json.JSONDecodeError:
                datos = json.loads(_reparar_json(texto))  # si también falla, sube al except de abajo
            print("OK")
            auditar_fidelidad(datos, noticias_nuevas)
            return datos
        except json.JSONDecodeError as e:
            ultimo_error = e
            print(f"error parseando JSON: {e}")
            if intento == 1:
                debug_path = os.path.join(os.path.dirname(__file__), "debug_claude_response.txt")
                try:
                    with open(debug_path, "w") as f:
                        f.write(ultimo_texto)
                    print(f"  Respuesta guardada en {debug_path}")
                except Exception:
                    pass
            if intento < 3:
                time.sleep(3)
        except Exception as e:
            print(f"error: {e}")
            return None
    return None


# ══════════════════════════════════════════════════════════
#  IMÁGENES
# ══════════════════════════════════════════════════════════

def fotos_propias_disponibles():
    fotos_dir   = os.path.join(os.path.dirname(__file__), "fotos")
    indice_path = os.path.join(fotos_dir, "index.json")

    # Cargar index.json (keywords enriquecidos manuales)
    indexadas = {}
    try:
        with open(indice_path, encoding="utf-8") as f:
            for entry in json.load(f):
                indexadas[entry["archivo"]] = entry
    except Exception:
        pass

    # Auto-descubrir todos los archivos de imagen en fotos/ y subcarpetas
    # Ignorar: fotos de artículos (foto-YYYYMMDD-* o YYYYMMDD-*), versiones _ig, carpeta INSTAGRAM
    import glob as _glob
    resultado = list(indexadas.values())
    archivos_indexados = set(indexadas.keys())

    # Carátulas de la Cinemateca (videos.json) NO son fotos editoriales: son
    # afiches de películas/documentales. Sin esto, un póster cuyo nombre de
    # archivo comparte un epíteto con un titular (ej. "fin del mundo" →
    # "encuentros-fin-del-mundo-poster") se asignaba a una nota que nada tiene
    # que ver. Se excluyen tanto los thumbnails declarados en videos.json como
    # cualquier archivo con marca de afiche en el nombre.
    cinemateca_thumbs = set()
    try:
        with open(os.path.join(os.path.dirname(__file__), "videos.json"), encoding="utf-8") as f:
            for v in json.load(f):
                th = (v.get("thumbnail") or "").strip()
                if th.startswith("fotos/"):
                    cinemateca_thumbs.add(th[len("fotos/"):])
    except Exception:
        pass

    for ext in ("*.jpg", "*.jpeg", "*.webp", "*.png"):
        for ruta in _glob.glob(os.path.join(fotos_dir, "**", ext), recursive=True):
            nombre    = os.path.basename(ruta)
            rel       = os.path.relpath(ruta, fotos_dir)   # e.g. "CIUDADES/bariloche.jpg"
            if rel in archivos_indexados:
                continue
            # Saltar carpeta INSTAGRAM
            if rel.startswith("INSTAGRAM" + os.sep):
                continue
            # Saltar carátulas de la Cinemateca y afiches/posters de cine
            if rel.replace(os.sep, "/") in cinemateca_thumbs:
                continue
            if re.search(r'(^|[-_])(poster|afiche|caratula|thumbnail|thumb)([-_]|\.)', nombre, re.IGNORECASE):
                continue
            # Excluir fotos institucionales/políticas sensibles del pool general.
            # Solo entran al scoring si la nota las menciona explícitamente
            # (imagen_keywords o título con esas palabras exactas).
            if re.search(r'(^|[-_])(monumento|bandera|escudo)([-_.]|$)', nombre, re.IGNORECASE):
                continue
            # Saltar fotos de artículos individuales
            if re.match(r'(foto-)?\d{8}-', nombre):
                continue
            if re.search(r'_ig\.(jpg|jpeg|webp|png)$', nombre, re.IGNORECASE):
                continue
            # Generar keywords desde el nombre del archivo (sin extensión, sin subcarpeta)
            slug   = re.sub(r'\.(jpg|jpeg|webp|png)$', '', nombre.lower(), flags=re.IGNORECASE)
            partes = [p for p in re.split(r'[-_]+', slug) if len(p) >= 3]
            frases = partes + [f"{partes[i]} {partes[i+1]}" for i in range(len(partes)-1)]
            resultado.append({
                "archivo":     rel.replace(os.sep, "/"),
                "descripcion": slug.replace("-", " "),
                "keywords":    frases,
            })

    return resultado


def _es_imagen_raster(contenido, minimo=5_000):
    """True si los bytes son una imagen real (JPEG/PNG/WebP/GIF) de tamaño razonable.
    Evita guardar como .jpg los SVG/HTML de error que devuelven algunos diarios
    (caso real 07/07/2026: ícono SVG de 161 bytes quedó como foto de nota)."""
    if not contenido or len(contenido) < minimo:
        return False
    return (contenido[:3] == b"\xff\xd8\xff"                                # JPEG
            or contenido[:8] == b"\x89PNG\r\n\x1a\n"                        # PNG
            or (contenido[:4] == b"RIFF" and contenido[8:12] == b"WEBP")    # WebP
            or contenido[:6] in (b"GIF87a", b"GIF89a"))                     # GIF


def extraer_og_image(url_articulo, nota_id):
    """Descarga la og:image del artículo fuente y la guarda en fotos/."""
    if not url_articulo:
        return None
    try:
        import re
        req = urllib.request.Request(url_articulo, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        match = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']', html)
        if not match:
            match = re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']', html)

        if match:
            img_url = match.group(1).strip()
        else:
            # Sitios sin og:image (ej. INACH): buscar primera foto del artículo
            m = re.search(r'<img[^>]+src=["\']([^"\']+/uploads/[^"\']+\.(?:jpg|jpeg|png|webp))["\']', html, re.IGNORECASE)
            if not m:
                return None
            img_url = m.group(1).strip()
        if not img_url.startswith("http"):
            return None

        ext = img_url.split("?")[0].rsplit(".", 1)[-1].lower()
        if ext not in ("jpg", "jpeg", "png", "webp"):
            ext = "jpg"

        base_dir      = os.path.dirname(__file__)
        filename      = f"foto-{nota_id}.{ext}"
        filename_webp = f"foto-{nota_id}.webp"
        ruta_local    = os.path.join(base_dir, "fotos", filename)
        ruta_webp     = os.path.join(base_dir, "fotos", filename_webp)

        if os.path.exists(ruta_webp):
            return f"fotos/{filename_webp}"
        if os.path.exists(ruta_local):
            return f"fotos/{filename}"

        img_req = urllib.request.Request(img_url, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })
        with urllib.request.urlopen(img_req, timeout=10) as resp:
            contenido = resp.read()

        if not _es_imagen_raster(contenido):
            return None

        with open(ruta_local, "wb") as f:
            f.write(contenido)

        _recortar_banner(ruta_local, url_articulo)
        ruta_final = _convertir_a_webp(ruta_local)
        return f"fotos/{os.path.basename(ruta_final)}"

    except Exception as e:
        print(f"(og:image error: {e})")
        return None


def extraer_galeria_articulo(url_articulo, nota_id):
    """Descarga fotos del cuerpo del artículo fuente (máx 4)."""
    if not url_articulo:
        return []
    try:
        import re
        req = urllib.request.Request(url_articulo, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })
        with urllib.request.urlopen(req, timeout=12) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        CONTENEDORES = [
            r'<article\b[^>]*>(.*?)</article>',
            r'<div[^>]+class=["\'][^"\']*(?:article-body|article-content|nota-cuerpo|'
            r'nota-body|entry-content|post-content|single-content|'
            r'news-content|td-post-content|article__body|story-body|'
            r'content-body|body-content|article_body)[^"\']*["\'][^>]*>(.*?)</div>',
        ]
        cuerpo_html = None
        for patron in CONTENEDORES:
            m = re.search(patron, html, re.DOTALL | re.IGNORECASE)
            if m:
                cuerpo_html = m.group(m.lastindex)
                break

        if not cuerpo_html:
            return []

        candidatas = []
        for m in re.finditer(r'data-src=["\']([^"\']+)["\']', cuerpo_html):
            candidatas.append(m.group(1))
        for m in re.finditer(r'<img[^>]+src=["\']([^"\']+)["\']', cuerpo_html):
            candidatas.append(m.group(1))

        base = url_articulo.split("/")[0] + "//" + url_articulo.split("/")[2]
        vistas = set()
        urls_limpias = []
        for url in candidatas:
            if url.startswith("/"):
                url = base + url
            if not url.startswith("http"):
                continue
            url_lower = url.lower()
            if any(x in url_lower for x in [
                ".gif", "miniatura", "thumbnail", "thumb", "logo",
                "favicon", "icon", "avatar", "pixel", "1x1", "spacer",
                "publicidad", "banner", "promo", "ads/", "/ad-", "widget",
            ]):
                continue
            if not re.search(r'\.(jpg|jpeg|png|webp)(\?|$)', url_lower):
                continue
            url_base = url.split("?")[0]
            if url_base in vistas:
                continue
            vistas.add(url_base)
            urls_limpias.append(url)
            if len(urls_limpias) >= 6:
                break

        fotos_dir = os.path.join(os.path.dirname(__file__), "fotos")
        galeria   = []
        descargadas = 0
        for i, img_url in enumerate(urls_limpias):
            if descargadas >= 4:
                break
            ext = re.search(r'\.(jpg|jpeg|png|webp)', img_url.lower())
            ext = ext.group(1) if ext else "jpg"
            if ext == "jpeg":
                ext = "jpg"
            filename   = f"foto-{nota_id}-g{i+1}.{ext}"
            ruta_local = os.path.join(fotos_dir, filename)
            if os.path.exists(ruta_local):
                galeria.append(f"fotos/{filename}")
                descargadas += 1
                continue
            try:
                img_req = urllib.request.Request(img_url, headers={
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
                })
                with urllib.request.urlopen(img_req, timeout=10) as resp:
                    contenido = resp.read()
                if not _es_imagen_raster(contenido, minimo=10_000):
                    continue
                with open(ruta_local, "wb") as f:
                    f.write(contenido)
                _recortar_banner(ruta_local, url_articulo)
                galeria.append(f"fotos/{filename}")
                descargadas += 1
            except Exception:
                continue

        return galeria

    except Exception as e:
        print(f"(galeria error: {e})")
        return []


# Tokens (sin acentos) que identifican una foto como "de pueblos originarios".
# Si una foto tiene alguno de estos en sus keywords, queda sujeta al gate.
_FOTO_PUEBLOS_ORIGINARIOS = frozenset([
    "tehuelche", "aonikenk", "mapuche", "kawesqar", "selknam",
    "yagan", "yamana", "haush", "manekenk",
    "originarios", "originaria", "indigenas", "indigena",
])
# Tokens que deben aparecer en la nota para que una foto de pueblos originarios
# sea elegible. Sin alguno de estos, esas fotos se descartan para la nota.
_NOTA_PUEBLOS_ORIGINARIOS = frozenset([
    "tehuelche", "aonikenk", "mapuche", "kawesqar", "selknam", "selk",
    "ona", "yagan", "yamana", "haush", "manekenk",
    "originario", "originarios", "originaria", "originarias",
    "indigena", "indigenas", "ancestral", "ancestrales",
])

# Gate de ciudad: una foto canónica de una ciudad concreta NO debe asignarse a
# una nota que trata sobre OTRA ciudad. Cada entrada es la tupla de tokens
# (ya sin acentos) que deben aparecer juntos para identificar a esa ciudad.
# Las ciudades de una sola palabra distintiva bastan con ese token; las de dos
# (ej. "puerto williams") requieren ambos para no confundirse entre sí
# (puerto madryn / puerto natales / puerto williams comparten "puerto").
# Sin esto, el epíteto compartido "fin del mundo" hacía que la foto del Tren de
# Ushuaia se le asignara a notas de Puerto Williams, y casos análogos.
_CIUDADES_FOTO = (
    ("bariloche",), ("ushuaia",), ("calafate",), ("chalten",),
    ("comodoro",), ("madryn",), ("trelew",), ("esquel",), ("zapala",),
    ("viedma",), ("bolson",), ("cipolletti",), ("plottier",), ("trevelin",),
    ("angostura",), ("coyhaique",), ("valdivia",), ("osorno",), ("porvenir",),
    ("chiloe",), ("pucon",), ("cochrane",),
    ("punta", "arenas"), ("puerto", "natales"), ("puerto", "montt"),
    ("puerto", "varas"), ("puerto", "williams"), ("puerto", "deseado"),
    ("puerto", "aysen"), ("rio", "gallegos"), ("caleta", "olivia"),
    ("pico", "truncado"), ("chos", "malal"), ("piedra", "buena"),
    ("cabo", "hornos"), ("cabo", "froward"),
)


def _ciudades_en(tokens):
    """Devuelve el set de ciudades canónicas presentes en un set de tokens."""
    return {c for c in _CIUDADES_FOTO if all(t in tokens for t in c)}


# Tokens de geografía NO-visual (provincias, regiones, países, gentilicios).
# Que una foto y una nota compartan provincia no dice nada sobre el TEMA:
# "santa-cruz-vigia-atardecer" no ilustra un colapso eléctrico en Santa Cruz,
# ni "eclipse-recorrido-rio-negro-2027" una ley de carne de jabalí en Río Negro
# (casos reales 15/07/2026). Estos tokens pueden SUMAR como desempate, pero una
# foto necesita al menos un match temático (no-geográfico) para ser candidata.
# Las CIUDADES no van acá a propósito: una foto de la ciudad sí es una imagen
# válida de una nota sobre esa ciudad (gate _CIUDADES_FOTO aparte).
_GEO_NO_VISUAL = frozenset([
    "argentina", "argentino", "argentina", "argentinos", "argentinas",
    "chile", "chileno", "chilena", "chilenos", "chilenas",
    "patagonia", "patagonico", "patagonica", "patagonicos", "patagonicas",
    "chubut", "neuquen", "neuquino", "neuquina", "pampa",
    "magallanes", "aysen", "antartica", "antartida",
    "santa", "cruz", "rio", "negro", "tierra", "fuego",
    "provincia", "provincial", "region", "regional",
    "sur", "norte", "austral", "cordillera", "andes",
])

# Tokens débiles: números, preposiciones y descriptores de la TOMA (no del
# sujeto). "guia-why-laguna-tres-argentina" no ilustra "tres ciudades sin luz"
# porque compartan la palabra "tres". Tampoco cuentan como match temático.
_TOKENS_DEBILES = frozenset([
    "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez",
    "del", "los", "las", "por", "con", "para", "sin", "mas", "desde", "hacia", "entre",
    "guia", "foto", "imagen", "vista", "panoramica", "panoramico",
    "aereo", "aerea", "atardecer", "amanecer", "nocturna", "nocturno",
])

_NO_TEMATICOS = _GEO_NO_VISUAL | _TOKENS_DEBILES


def candidatas_foto_propia(nota, fotos, usadas=None, n=6):
    """Devuelve las fotos propias candidatas para una nota, mejor primero.

    Scoring (acumulativo):
    - keyword de la foto aparece en imagen_keywords de la nota (+2 por match exacto de palabra, +1 por substring)
    - keyword de la foto aparece en el título de la nota (+2)

    Regla central: los matches puramente geográficos (_GEO_NO_VISUAL) suman al
    score total pero NO al score temático. Una foto sin score temático (≥2)
    no es candidata — compartir provincia no es compartir tema.

    `usadas`: fotos ya asignadas en este run — se excluyen para no repetir la
    misma imagen en dos notas del mismo día.

    Retorna lista de dicts {archivo, descripcion, keywords, score_topico, score}."""
    import re as _re

    def _tokenize(s):
        if not s:
            return set()
        import unicodedata as _ud
        s = _ud.normalize("NFD", s.lower())
        s = "".join(c for c in s if _ud.category(c) != "Mn")
        return set(_re.findall(r'[a-z]+', s))

    kw_img   = (nota.get("imagen_keywords") or "").lower()
    titulo   = (nota.get("titulo") or "").lower()
    pais     = (nota.get("pais") or "").lower()
    contexto = f"{kw_img} {titulo} {pais}"

    tokens_kw     = _tokenize(kw_img)
    tokens_titulo = _tokenize(titulo)
    tokens_ctx    = _tokenize(contexto)

    # Gate de pueblos originarios: una foto de pueblos originarios solo se
    # ofrece a notas que realmente tratan sobre el tema. Evita que keywords
    # genéricas de esas fotos (ej. "historia patagonia", "patagonia historia")
    # se las asignen a notas que nada tienen que ver (infraestructura,
    # deportes, economía, etc.).
    nota_es_originarios = bool(tokens_ctx & _NOTA_PUEBLOS_ORIGINARIOS)

    # Ciudades sobre las que trata la nota (si las hay). Si la nota no menciona
    # ninguna ciudad reconocida, el gate de ciudad queda inactivo.
    nota_ciudades = _ciudades_en(tokens_ctx)

    # Palabras en imagen_keywords/título que "aterrizan" a Argentina o Chile.
    # Usadas para el gate de país en fotos institucionales.
    _KW_ARGENTINA = {"argentina", "malvinas", "neuquen", "bariloche", "ushuaia",
                     "comodoro", "viedma", "kirchner", "peronismo", "diputados", "senado"}
    _KW_CHILE     = {"chile", "chilena", "chileno", "magallanes", "aysen", "coyhaique",
                     "punta arenas", "puntarenas", "valdivia", "osorno", "atacama"}
    nota_es_chile = (pais == "chile") or bool(tokens_ctx & _KW_CHILE - _KW_ARGENTINA)

    candidatas = []

    for foto in fotos:
        archivo_rel = foto.get("archivo", "")
        if usadas and f"fotos/{archivo_rel}" in usadas:
            continue

        if not nota_es_originarios:
            tokens_foto = set()
            for kw in foto.get("keywords", []):
                tokens_foto |= _tokenize(kw)
            if tokens_foto & _FOTO_PUEBLOS_ORIGINARIOS:
                continue

        # Gate de país para fotos institucionales:
        # Si la nota es chilena, las fotos de INSTITUCIONES/ con marcadores
        # argentinos (malvinas, diputados, congreso, escudo) quedan excluidas
        # salvo que la nota las mencione explícitamente en imagen_keywords.
        if nota_es_chile and archivo_rel.startswith("INSTITUCIONES/"):
            nombre_foto = os.path.basename(archivo_rel).lower()
            _MARCADORES_AR = re.compile(
                r'malvinas|diputados|congreso|escudo|kirchner|senado|conicet'
            )
            if _MARCADORES_AR.search(nombre_foto):
                kw_explicito = bool(_re.search(r'malvinas|congreso|diputados', kw_img))
                if not kw_explicito:
                    continue

        # Gate de ciudad: si la foto es claramente de una ciudad concreta y la
        # nota trata sobre otra(s) ciudad(es) distinta(s), descartar la foto.
        # Se basa SOLO en el nombre de archivo (no en keywords genéricas).
        if nota_ciudades:
            foto_ciudades = _ciudades_en(_tokenize(os.path.basename(foto.get("archivo", ""))))
            if foto_ciudades and foto_ciudades.isdisjoint(nota_ciudades):
                continue

        # Fotos de INSTITUCIONES requieren un score mínimo más alto:
        # no deben ganar como fallback genérico, solo cuando hay match real.
        _score_minimo = 4 if archivo_rel.startswith("INSTITUCIONES/") else 2
        score        = 0
        score_topico = 0
        for kw in foto.get("keywords", []):
            kw_l      = kw.lower()
            tokens_kw_foto = _tokenize(kw_l)
            add = 0
            # Match exacto de palabra (todos los tokens del keyword están en el contexto)
            if tokens_kw_foto and tokens_kw_foto.issubset(tokens_ctx):
                add += 2 * len(tokens_kw_foto)
            # Match de substrings en imagen_keywords
            elif kw_l in kw_img:
                add += 1
            # Match en título (más peso)
            if tokens_kw_foto and tokens_kw_foto.issubset(tokens_titulo):
                add += 2
            if not add:
                continue
            score += add
            # Solo cuenta como temático si el keyword tiene al menos un token
            # que no sea geografía no-visual ni palabra débil (números,
            # preposiciones, descriptores de toma).
            if tokens_kw_foto - _NO_TEMATICOS:
                score_topico += add
        if score_topico >= _score_minimo:
            candidatas.append({
                "archivo":      archivo_rel,
                "descripcion":  foto.get("descripcion", ""),
                "keywords":     foto.get("keywords", []),
                "score_topico": score_topico,
                "score":        score,
            })

    candidatas.sort(key=lambda c: (-c["score_topico"], -c["score"], c["archivo"]))
    # Dedupe .jpg/.webp del mismo archivo (misma toma dos veces gasta lugares):
    # gana la primera aparición; a igual score el sort pone .jpg antes, pero
    # preferimos .webp si existe entre las candidatas.
    por_stem = {}
    for c in candidatas:
        stem = re.sub(r'\.(jpg|jpeg|webp|png)$', '', c["archivo"], flags=re.IGNORECASE)
        previa = por_stem.get(stem)
        if previa is None:
            por_stem[stem] = c
        elif c["archivo"].lower().endswith(".webp") and (c["score_topico"], c["score"]) == (previa["score_topico"], previa["score"]):
            por_stem[stem] = c
    unicas = sorted(por_stem.values(), key=lambda c: (-c["score_topico"], -c["score"], c["archivo"]))
    return unicas[:n]


def buscar_foto_propia(nota, fotos):
    """Compatibilidad: mejor candidata como (ruta, score) — score 0 = sin match."""
    cands = candidatas_foto_propia(nota, fotos)
    if cands:
        return f"fotos/{cands[0]['archivo']}", cands[0]["score_topico"]
    return None, 0


def elegir_foto_propia_claude(nota, candidatas):
    """Árbitro final: Claude decide si alguna candidata realmente ilustra la nota.

    El scoring por keywords no distingue "invierno" (palabra genérica de estación)
    de "guanaco" (tema real). Antes de fijar una foto propia, se le muestra a
    Claude el título/bajada de la nota y las candidatas: elige UNA o NINGUNA.

    Retorna (ruta|None, motivo). Si la API falla, cae a la mejor candidata solo
    si su match temático es fuerte (score_topico ≥ 6); si no, None → Unsplash."""
    lista = "\n".join(
        f"- {c['archivo']} — {c['descripcion']}" for c in candidatas
    )
    prompt = f"""Sos el editor fotográfico de un diario patagónico. Elegí la foto de archivo que ilustra correctamente esta nota.

NOTA:
Título: {nota.get('titulo', '')}
Bajada: {nota.get('bajada', '')}
Tema visual buscado: {nota.get('imagen_keywords', '')}

FOTOS DISPONIBLES (nombre de archivo — descripción; ordenadas por afinidad de keywords, la primera suele ser la más cercana):
{lista}

Reglas:
- La foto tiene que ilustrar el TEMA de la nota, no solo coincidir en provincia o lugar. Una postal turística NO ilustra un apagón, un mapa de eclipse NO ilustra una ley de carne.
- Si la nota es sobre una ciudad/lugar en sí (turismo, obras, aniversario), una foto de esa ciudad sí sirve.
- Si ninguna foto corresponde de verdad al tema, respondé NINGUNA. Es mejor no elegir nada que elegir una foto fuera de contexto.

Respondé SOLO con el nombre de archivo exacto (tal como figura arriba) o NINGUNA."""
    try:
        eleccion = llamar_llm([{"role": "user", "content": prompt}], max_tokens=100)
        eleccion = eleccion.strip('"').strip("`")
        if eleccion.upper().startswith("NINGUNA"):
            return None, "arbitro: ninguna corresponde"
        for c in candidatas:
            if c["archivo"] == eleccion or eleccion.endswith(c["archivo"]):
                return f"fotos/{c['archivo']}", f"arbitro eligió (topico {c['score_topico']})"
        # Respuesta no reconocida → mismo criterio conservador que un error de API
        print(f" [arbitro respuesta no reconocida: {eleccion[:60]!r}]", end="")
    except Exception as e:
        print(f" [arbitro falló: {e}]", end="")
    top = candidatas[0]
    if top["score_topico"] >= 6:
        return f"fotos/{top['archivo']}", f"sin arbitro, match fuerte (topico {top['score_topico']})"
    return None, "sin arbitro y match débil"


def _unsplash_query(keywords):
    try:
        query = urllib.parse.quote(keywords)
        url   = f"https://api.unsplash.com/search/photos?query={query}&per_page=5&orientation=landscape&client_id={UNSPLASH_ACCESS_KEY}"
        req   = urllib.request.Request(url, headers={"Accept-Version": "v1"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data    = json.loads(resp.read())
            results = data.get("results", [])
            if results:
                return results[0]["urls"]["full"]
    except Exception:
        pass
    return None


def buscar_imagen_unsplash(keywords, pais=""):
    if not UNSPLASH_ACCESS_KEY or UNSPLASH_ACCESS_KEY == "PEGAR_ACA_TU_UNSPLASH_KEY":
        return None
    resultado = _unsplash_query(keywords)
    if resultado:
        return resultado
    primera = keywords.split()[0] if keywords else "patagonia"
    resultado = _unsplash_query(f"{primera} patagonia")
    if resultado:
        return resultado
    # Último recurso: paisaje genérico de patagonia, pero SIN sesgar el país
    # (antes decía siempre "argentina" y una nota chilena sin resultados
    # terminaba con foto de El Chaltén/Fitz Roy — caso Magallanes 07/08/2026)
    generico = {
        "chile": "patagonia chile landscape",
        "argentina": "patagonia argentina landscape",
    }.get(pais, "patagonia landscape")
    return _unsplash_query(generico)


def _recortar_banner(ruta_local, url_fuente=""):
    """Detecta y elimina banners de diarios pegados al borde inferior de la imagen.
    Para Tiempo Sur: recorte específico del banner rojo corporativo (#E3001B aprox).
    Para otros medios: detección genérica por color de fila."""
    try:
        from PIL import Image
        import numpy as np
        img = Image.open(ruta_local).convert("RGB")
        arr = np.array(img)
        h, w = arr.shape[:2]
        if h < 100:
            return

        # TiempoSur: siempre recortar el 22% inferior (banner rojo fijo)
        if "tiemposur" in url_fuente.lower():
            corte = int(h * 0.78)
            img.crop((0, 0, w, corte)).save(ruta_local, quality=90)
            return

        def es_banner_generico(fila):
            r, g, b = fila[:,0], fila[:,1], fila[:,2]
            rojo    = np.mean((r > 160) & (g < 80)  & (b < 80))   > 0.7
            blanco  = np.mean((r > 220) & (g > 220) & (b > 220))  > 0.7
            negro   = np.mean((r < 40)  & (g < 40)  & (b < 40))   > 0.7
            naranja = np.mean((r > 200) & (g > 80)  & (g < 160) & (b < 60)) > 0.7
            return rojo or blanco or negro or naranja

        zona = int(h * 0.25)
        corte = h
        for i in range(h - 1, h - zona - 1, -1):
            if not es_banner_generico(arr[i]):
                corte = i + 1
                break

        if corte < h:
            img = img.crop((0, 0, w, corte))
            img.save(ruta_local, quality=90)

        # Forzar ratio máximo Instagram (1.91:1)
        img2 = Image.open(ruta_local).convert("RGB")
        w2, h2 = img2.size
        if h2 > 0 and w2 / h2 > 1.91:
            new_w = int(h2 * 1.91)
            left  = (w2 - new_w) // 2
            img2.crop((left, 0, left + new_w, h2)).save(ruta_local, quality=90)

    except Exception:
        pass


def _convertir_a_webp(ruta_original):
    """Convierte una imagen a WebP, borra el original y retorna la nueva ruta.
    Si falla o ya es WebP, retorna la ruta original sin cambios."""
    if not ruta_original or ruta_original.endswith(".webp"):
        return ruta_original
    try:
        from PIL import Image
        ruta_webp = ruta_original.rsplit(".", 1)[0] + ".webp"
        with Image.open(ruta_original) as img:
            modo = "RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB"
            img_conv = img.convert(modo)
            # Limitar ancho máximo a 1200px para reducir peso en web
            if img_conv.width > 1200:
                ratio = 1200 / img_conv.width
                new_h = int(img_conv.height * ratio)
                img_conv = img_conv.resize((1200, new_h), Image.LANCZOS)
            img_conv.save(ruta_webp, "WEBP", quality=82, method=4)
        os.remove(ruta_original)
        return ruta_webp
    except Exception:
        return ruta_original


def _descargar_imagen_externa(url_http, nota_id, sufijo=""):
    if not url_http or not url_http.startswith("http"):
        return None
    try:
        base_dir = os.path.dirname(__file__)
        ext = url_http.split("?")[0].rsplit(".", 1)[-1].lower()
        if ext not in ("jpg", "jpeg", "png", "webp"):
            ext = "jpg"
        filename      = f"foto-{nota_id}{sufijo}.{ext}"
        filename_webp = f"foto-{nota_id}{sufijo}.webp"
        ruta_local    = os.path.join(base_dir, "fotos", filename)
        ruta_webp     = os.path.join(base_dir, "fotos", filename_webp)
        # Si ya existe la versión webp, usar esa directamente
        if os.path.exists(ruta_webp):
            return f"fotos/{filename_webp}"
        if os.path.exists(ruta_local):
            return f"fotos/{filename}"
        req = urllib.request.Request(url_http, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })
        with urllib.request.urlopen(req, timeout=12) as resp:
            contenido = resp.read()
        if not _es_imagen_raster(contenido):
            return None
        with open(ruta_local, "wb") as f:
            f.write(contenido)
        _recortar_banner(ruta_local)
        if ext == "webp":
            # Redimensionar webps descargados directamente (no pasan por _convertir_a_webp)
            try:
                from PIL import Image as _PilR
                with _PilR.open(ruta_local) as _im:
                    if _im.width > 1200:
                        ratio = 1200 / _im.width
                        _im2 = _im.convert("RGB").resize((1200, int(_im.height * ratio)), _PilR.LANCZOS)
                        _im2.save(ruta_local, "WEBP", quality=82, method=4)
            except Exception:
                pass
        ruta_final = _convertir_a_webp(ruta_local)
        # Descartar imágenes demasiado pequeñas (píxeles insuficientes para lucir bien)
        try:
            from PIL import Image as _PilChk
            with _PilChk.open(ruta_final) as _im:
                w, h = _im.size
            if w < 600 or h < 400:
                print(f"muy pequeña ({w}×{h}), descartada")
                for _f in (ruta_final, ruta_local):
                    try: os.remove(_f)
                    except FileNotFoundError: pass
                return None
        except Exception:
            pass
        return f"fotos/{os.path.basename(ruta_final)}"
    except Exception:
        return None


def _foto_fallback(fotos_usadas):
    return "logo-globalpatagonia.webp"
    return None


def imagen_de_pagina_publicada(nota_id):
    """REGLA FIJA: si la nota ya tiene página estática publicada (notas/{id}.html),
    su foto es la fuente de verdad. El index DEBE mostrar exactamente esa misma foto.
    Prioridad absoluta a la foto que Marto subió manualmente (queda horneada en la página
    y nunca se reescribe por el exists-guard). Devuelve ruta local o None."""
    base = os.path.dirname(__file__)
    ruta = os.path.join(base, "notas", f"{nota_id}.html")
    if not os.path.exists(ruta):
        return None
    try:
        with open(ruta, encoding="utf-8") as f:
            html = f.read()
    except Exception:
        return None
    import re as _re
    m = _re.search(r'<meta\s+property="og:image"\s+content="([^"]+)"', html)
    if not m:
        m = _re.search(r'<img\s+class="nota-imagen"\s+src="([^"]+)"', html)
    if not m:
        return None
    src = m.group(1).strip()
    # Normalizar a ruta local (fotos/...): quitar dominio si lo trae
    for pref in ("https://globalpatagonia.org/", "http://globalpatagonia.org/", "/"):
        if src.startswith(pref):
            src = src[len(pref):]
            break
    # Ignorar placeholders genéricos del template (no son foto real de la nota)
    if not src or "torres-del-paine" in src or src.endswith("logo-globalpatagonia.webp"):
        return None
    # Verificar que el archivo exista en disco antes de fijarlo
    if not src.startswith("http") and not os.path.exists(os.path.join(base, src)):
        return None
    return src


# ══════════════════════════════════════════════════════════
#  FOTO DE NOTA — MÁXIMA RESOLUCIÓN, SIN DEGRADAR, SIN MARCAS AJENAS
#  (16/10/2026, a pedido de Marto: solo notas futuras)
#  Antes se tomaba SIEMPRE la miniatura del RSS (800px, a veces 800x328) y se
#  recomprimía 2 veces (JPEG q90 en el recorte + WebP q82). Ahora: se juntan
#  todas las candidatas de la fuente (RSS + og:image + twitter:image, y su versión
#  sin sufijo de tamaño), se elige la de más píxeles que Claude (visión) confirme
#  sin logo/marca de agua/banner/viñeta de otro medio (si la marca está cerca de un
#  borde se prueba un recorte mínimo antes de descartar la foto), se recortan solo bordes
#  planos y se guarda UNA vez en WebP 1600px q85 sin agrandar.
# ══════════════════════════════════════════════════════════

_UA_IMG = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
FOTO_ANCHO_MAX = 1600
FOTO_CALIDAD   = 85


def _bytes_imagen(url, timeout=12):
    try:
        req = urllib.request.Request(url, headers=_UA_IMG)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
        # AVIF (El Patagónico lo usa desde dic. 2026): no se reconocía y la nota salía con el logo
        # (tapa glaciares de roca, 26/12/2026). Se pasa a JPEG y sigue el camino de siempre.
        if data[4:12] in (b"ftypavif", b"ftypavis"):
            import io
            from PIL import Image
            buf = io.BytesIO()
            Image.open(io.BytesIO(data)).convert("RGB").save(buf, "JPEG", quality=95)
            data = buf.getvalue()
        return data if _es_imagen_raster(data) else None
    except Exception:
        return None


def _variantes_url_hd(url):
    """Versiones probables de MAYOR resolución de la misma foto (primero la HD, luego la original)."""
    import re
    out = []
    if "auth=" not in url:  # URLs firmadas (resizer de Página12, etc.) no se tocan
        u = re.sub(r'-\d{2,4}x\d{2,4}(?=\.(?:jpe?g|png|webp)(?:\?|$))', '', url)   # WordPress: foto-300x200.jpg → foto.jpg
        u = re.sub(r'([?&](?:w|width|resize)=)\d+', lambda m: m.group(1) + "1600", u)
        # El Chubut declara un recorte de 600×365 (?&cw=600&ch=365), menor al mínimo de 600×400: se
        # descartaba siempre y salía el logo o una foto ajena. Sin parámetros baja la original.
        if "pxbcdn." in u:
            u = u.split("?")[0]
        if u != url:
            out.append(u)
    out.append(url)
    return out


def _urls_imagen_pagina(url_articulo, cuerpo=True):
    """og:image / twitter:image del artículo fuente (y, si cuerpo=True, las fotos del texto)."""
    import re
    if not url_articulo:
        return []
    try:
        req = urllib.request.Request(url_articulo, headers=_UA_IMG)
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception:
        return []
    urls = []
    # ADN Sur: su og:image es una tarjeta con el logo encima; la foto limpia está en los datos
    # estructurados (primaryImageOfPage) y en el cuerpo.
    if "adnsur.com.ar" in url_articulo:
        pat = r'https://adnsur-assets[^"\s]+?/720\.jpe?g'
        m = re.search(r'"primaryImageOfPage".{0,200}?(' + pat + ')', html, re.DOTALL)
        if m:
            urls.append(m.group(1))
        if cuerpo:
            urls += [u for u in dict.fromkeys(re.findall(pat, html[max(html.lower().find("<h1"), 0):])) if u not in urls][:4]
    for prop in ("og:image:secure_url", "og:image", "twitter:image", "twitter:image:src"):
        for pat in (rf'<meta[^>]+(?:property|name)=["\']{prop}["\'][^>]+content=["\']([^"\']+)["\']',
                    rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']{prop}["\']'):
            m = re.search(pat, html, re.IGNORECASE)
            if not m or not m.group(1).strip():
                continue
            # Tiempo Sur declara la foto con dirección relativa (/uploads/…) y con su franja roja (_zocalo801);
            # la misma foto limpia es _main1 (29/12/2026: se ignoraba y salió un dibujo de IA con policías).
            u = urllib.parse.urljoin(url_articulo, m.group(1).strip())
            u = re.sub(r'_zocalo\d+\.jpe?g$', '_main1.jpg', u)
            if u.startswith("http") and u not in urls:
                urls.append(u)
    # Fotos DENTRO del cuerpo del artículo (16/12/2026, Marto: "usar siempre la del medio").
    # Algunos medios (INACH, WordPress sin plugin SEO) no declaran og:image y solo tienen las
    # fotos en el texto → antes se caía a Unsplash (caso Matices/INACH: salió un Van Gogh).
    for u in _imgs_cuerpo_articulo(html, url_articulo) if cuerpo else []:
        if u not in urls:
            urls.append(u)
    return urls


_IMG_EXCLUIR = ("logo", "icon", "avatar", "gravatar", "emoji", "banner", "publicidad", "sponsor",
                "/ads/", "pixel", "spinner", "placeholder", "favicon", "whatsapp-icon", "whatsapp.", "facebook", "twitter")   # "WhatsApp-Image-2026…" SÍ es una foto


def _imgs_cuerpo_articulo(html, url_articulo, maximo=4):
    """Fotos del cuerpo de la nota (en orden de aparición): primero dentro de <article>/entry-content;
    si no hay contenedor reconocible, las <img> después del <h1>. Excluye logos, íconos, svg y gif."""
    import re
    zona = None
    for pat in (r'<div[^>]+class=["\'][^"\']*(?:entry-content|post-content|article-body|td-post-content|nota-cuerpo|single-content)[^"\']*["\'][^>]*>(.*)',
                r'<article\b[^>]*>(.*?)</article>'):
        m = re.search(pat, html, re.IGNORECASE | re.DOTALL)
        if m:
            zona = m.group(1)[:200000]
            break
    if zona is None:
        i = html.lower().find("<h1")
        zona = html[i:i + 200000] if i >= 0 else ""
    out = []
    for tag in re.findall(r'<img\b[^>]*>', zona, re.IGNORECASE):
        src = None
        ss = re.search(r'\b(?:data-lazy-srcset|data-srcset|srcset)=["\']([^"\']+)["\']', tag, re.IGNORECASE)
        if ss:   # la variante más ancha del srcset
            pares = []
            for p in ss.group(1).split(","):
                partes = p.strip().split()
                if partes:
                    w = int(re.sub(r'\D', '', partes[1]) or 0) if len(partes) > 1 else 0
                    pares.append((w, partes[0]))
            if pares:
                src = max(pares)[1]
        if not src:
            m = re.search(r'\b(?:data-lazy-src|data-src|src)=["\']([^"\']+)["\']', tag, re.IGNORECASE)
            src = m.group(1) if m else None
        if not src or src.startswith("data:"):
            continue
        src = urllib.parse.urljoin(url_articulo, src.strip())
        low = src.lower().split("?")[0]
        if low.endswith((".svg", ".gif")) or any(x in low for x in _IMG_EXCLUIR):
            continue
        # WordPress: imagen subida hace más de ~2 meses = aviso/adorno fijo del sitio, no la foto de la
        # noticia (17/12/2026: salió un aviso de autos Recasur/Derco de 2023 en una nota de Aysén).
        m = re.search(r'/uploads/(?:sites/\d+/)?(20\d\d)/(\d\d)/', low)
        if m:
            hoy = datetime.now()
            if (hoy.year - int(m.group(1))) * 12 + hoy.month - int(m.group(2)) > 2:
                continue
        if src not in out:
            out.append(src)
        if len(out) >= maximo:
            break
    return out


_PROMPT_REVISION_FOTO = """Sos el editor fotográfico de un diario de la Patagonia argentina y chilena. Revisá si esta foto se puede publicar con esta noticia.

NOTICIA: {TEMA}

1) MARCAS: buscá elementos gráficos AGREGADOS sobre la foto: logo o marca de agua de un medio o agencia, franja con texto o titular, texto sobreimpreso, crédito impreso, marco. NO cuentan los carteles, uniformes, banderas, pantallas o letreros que son parte de la escena real. Cajas en coordenadas 0 a 1 desde la esquina superior izquierda. Un collage o captura de pantalla entera lleva una caja que cubre casi toda la imagen.
2) "publicidad": true si la imagen es un aviso comercial, banner, flyer, afiche promocional, placa, logo o pieza de diseño (de cualquier marca, comercio, institución o evento) en vez de una foto periodística.
3) "incompatible": true si la foto claramente NO puede ilustrar esta noticia: muestra otro tema, otro lugar reconocible u otro hecho; o un paisaje imposible para el lugar (montañas nevadas o palmeras tropicales en una noticia de la costa atlántica patagónica); o es una imagen genérica sin relación con el asunto. Retratos o actos con protagonistas de la noticia, el lugar del hecho, o gente, objetos y vehículos del tema SÍ sirven: false. Ante una duda razonable: false.
4) "relacion": de 0 a 3, cuánto ilustra ESTA noticia. 3 = muestra el hecho, su lugar o sus protagonistas; 2 = muestra claramente el tema concreto; 1 = vínculo flojo o genérico (un patrullero, un paisaje cualquiera, gente sin relación clara); 0 = nada que ver.
5) "fondo_medio": true si es una toma de estudio de radio, TV o redacción con el logo del propio medio de fondo.
6) "cabeza_cortada": true si a la persona principal se le corta la cabeza o la cara contra el borde.

Respondé SOLO con JSON: {"limpia": true|false, "marcas": [{"que": "...", "caja": [x0, y0, x1, y1]}], "publicidad": false, "incompatible": false, "relacion": 3, "fondo_medio": false, "cabeza_cortada": false, "motivo": "máximo 12 palabras"}"""

MODELO_REVISION_FOTO = "anthropic/claude-haiku-5.5"   # vía fal.ai (secreto FAL_KEY); ~US$0,0003 por foto


def _vision_fal(prompt, b64):
    if not FAL_KEY:
        raise RuntimeError("sin FAL_KEY")
    body = json.dumps({"model": MODELO_REVISION_FOTO, "prompt": prompt,
                       "image_urls": ["data:image/jpeg;base64," + b64]}).encode()
    req = urllib.request.Request("https://fal.run/openrouter/router/vision", data=body, method="POST",
                                 headers={"Authorization": f"Key {FAL_KEY}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read())["output"]


def _vision_anthropic(prompt, b64):
    client = anthropic.Anthropic(api_key=API_KEY)
    r = client.messages.create(
        model="claude-haiku-4-5", max_tokens=500,
        messages=[{"role": "user", "content": [
            {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b64}},
            {"type": "text", "text": prompt}]}])
    return r.content[0].text


_PROMPT_SEGUNDA_MIRADA = """Mirá esta foto de prensa. Otro revisor cree que tiene logos o textos AGREGADOS POR EDICIÓN, pero suele confundirse con carteles reales. Decidí vos.

ESCENA (no es problema): todo lo que estaba físicamente en el lugar cuando se sacó la foto: pantalla gigante o proyección detrás de la gente, telón, banner, pendón, bandera, cartel, afiche o diploma en la mano, mantel, uniforme, vehículo, micrófono con logo. Señales: gente u objetos lo tapan en parte, tiene perspectiva, bordes, estructura o luz del lugar.
AGREGADO (es problema): marca de agua, sello, logo, franja, titular o crédito puesto digitalmente ENCIMA de la foto terminada. Señales: flota plano sobre la imagen, suele estar en una esquina o al pie, nada de la escena lo tapa, no sigue la perspectiva.
"es_pieza": true solo si la imagen ENTERA es un aviso, flyer, afiche, placa, collage o captura, y no una foto de un lugar real con gente u objetos (aunque en esa foto se vea un cartel o una pantalla).

Respondé SOLO con JSON. Primero enumerá cada logo o texto visible: {"elementos": [{"que": "...", "tipo": "escena" | "agregado", "caja": [x0, y0, x1, y1]}], "es_pieza": false}. Cajas de 0 a 1 desde la esquina superior izquierda."""


def _segunda_mirada(b64):
    """Antes de descartar una foto por "logo" o "publicidad", se confirma si eso está pegado encima o es
    parte de la escena. 27/12/2026: la foto del acto de Sercotec Aysén se rechazaba siempre por la pantalla
    gigante del escenario, y la nota salió con el logo. Devuelve (cajas agregadas, es_pieza) o None."""
    for _ in range(3):
        try:
            txt = _vision_fal(_PROMPT_SEGUNDA_MIRADA, b64)
            d = json.loads(txt[txt.find("{"):txt.rfind("}") + 1])
            cajas = []
            for e in d["elementos"]:
                if e.get("tipo") == "agregado":
                    x0, y0, x1, y1 = [max(0.0, min(1.0, float(v))) for v in e["caja"]]
                    if x1 > x0 and y1 > y0:
                        cajas.append([x0, y0, x1, y1])
            return cajas, bool(d.get("es_pieza"))
        except Exception as e:
            print(f"[segunda mirada falló: {str(e)[:80]}]", end=" ")
    return None


def _revisar_foto(data, nota=None):
    """CONTROL DE FOTOS (17/12/2026, Marto: "que no haya fotos erradas en las notas, menos publicitarias").
    Un modelo de visión mira la foto JUNTO con el título de la noticia. Devuelve dict con limpia, marcas
    (cajas 0–1), publicidad, incompatible, relacion (0–3), fondo_medio, cabeza_cortada y motivo; o None si
    ningún proveedor respondió. Antes dependía solo del crédito de Anthropic y, agotado, pasaba cualquier
    foto: aviso de autos en una nota de jardines, Torres del Paine en una de Rada Tilly."""
    import base64, io
    from PIL import Image
    nota = nota or {}
    tema = f"{nota.get('titulo', '')}. {nota.get('bajada', '')}".strip()[:700]
    try:
        im = Image.open(io.BytesIO(data)).convert("RGB")
        im.thumbnail((900, 900))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=78)
        b64 = base64.b64encode(buf.getvalue()).decode()
    except Exception as e:
        print(f"[foto ilegible: {str(e)[:80]}]", end=" ")
        return None
    prompt = _PROMPT_REVISION_FOTO.replace("{TEMA}", tema or "(sin título)")
    for nombre, fn in (("fal", _vision_fal), ("fal", _vision_fal), ("anthropic", _vision_anthropic)):
        try:
            txt = fn(prompt, b64)
            d = json.loads(txt[txt.find("{"):txt.rfind("}") + 1])
            cajas = []
            for m in d.get("marcas") or []:
                c = m.get("caja") if isinstance(m, dict) else None
                if c and len(c) == 4:
                    x0, y0, x1, y1 = [max(0.0, min(1.0, float(v))) for v in c]
                    if x1 > x0 and y1 > y0:
                        cajas.append([x0, y0, x1, y1])
            fondo = bool(d.get("fondo_medio"))
            publicidad = bool(d.get("publicidad"))
            if (cajas or publicidad) and not fondo:
                segunda = _segunda_mirada(b64)
                if segunda is not None:
                    if (cajas and not segunda[0]) or (publicidad and not segunda[1]):
                        print("[segunda mirada: el cartel o logo es parte de la escena]", end=" ")
                    cajas, publicidad = segunda
            if fondo:                                # estudio con logo del propio medio: no se arregla recortando
                cajas = [[0.0, 0.0, 1.0, 1.0]]
            return {"limpia": not cajas, "marcas": cajas, "fondo_medio": fondo,
                    "publicidad": publicidad, "incompatible": bool(d.get("incompatible")),
                    "relacion": int(d.get("relacion", 0)), "cabeza_cortada": bool(d.get("cabeza_cortada")),
                    "motivo": str(d.get("motivo", ""))[:120]}
        except Exception as e:
            print(f"[revisión {nombre} falló: {str(e)[:120]}]", end=" ")
    print("::warning::Revisión de fotos sin servicio (fal.ai y Anthropic): solo se aceptan fotos declaradas por el medio")
    return None


def _motivo_rechazo(res, declarada):
    """Por qué NO se puede usar la foto ('' = se puede). declarada: es la foto que el propio medio marcó
    como la de esa noticia; las demás (cuerpo, web, archivo, IA) tienen que demostrar que corresponden."""
    if res is None:
        return "" if declarada else "sin revisión no se usa una foto no declarada por el medio"
    if res["publicidad"]:
        return f"PUBLICIDAD ({res['motivo']})"
    if res["incompatible"]:
        return f"no corresponde a la noticia ({res['motivo']})"
    if not declarada and res["relacion"] < 2:
        return f"relación floja con la noticia ({res['motivo']})"
    return ""


def _revisar_archivo(rel, nota, motivos=None):
    """Control de una foto ya guardada en fotos/ (archivo propio, IA, galería). True = se puede usar."""
    try:
        with open(os.path.join(os.path.dirname(__file__), rel), "rb") as f:
            res = _revisar_foto(f.read(), nota)
    except Exception as e:
        print(f"[no se pudo leer {rel}: {str(e)[:80]}]", end=" ")
        return False
    motivo = _motivo_rechazo(res, declarada=False)
    if not motivo and res["marcas"]:
        motivo = "tiene logo o texto sobreimpreso"
    if motivo:
        print(f"    [control] {os.path.basename(rel)} ✗ {motivo}")
        if motivos is not None:
            motivos.append(motivo)
    return not motivo


def _recorte_minimo(size, marcas, margen=0.02, max_lado=0.25, min_area=0.70):
    """Recorte mínimo que deja afuera TODAS las marcas, cortando cada una desde el borde más cercano.
    Devuelve (izq, arr, der, abj) en píxeles, o None si la marca está muy adentro de la foto
    (no se arregla con un recorte razonable: se descarta la candidata)."""
    w, h = size
    corte = {"t": 0.0, "b": 0.0, "l": 0.0, "r": 0.0}
    for x0, y0, x1, y1 in marcas:
        opciones = {"t": y1 + margen, "b": (1 - y0) + margen, "l": x1 + margen, "r": (1 - x0) + margen}
        lado = min(opciones, key=opciones.get)
        corte[lado] = max(corte[lado], opciones[lado])
    if any(v > max_lado for v in corte.values()):
        return None
    if (1 - corte["l"] - corte["r"]) * (1 - corte["t"] - corte["b"]) < min_area:
        return None
    return (int(w * corte["l"]), int(h * corte["t"]), int(w * corte["r"]), int(h * corte["b"]))


def _aplicar_recorte_sin_perdida(data, box):
    """Recorta y devuelve PNG (sin pérdida): el único encode con pérdida sigue siendo el WebP final."""
    import io
    from PIL import Image
    l, t, r, b = box
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im = im.crop((l, t, im.width - r, im.height - b))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue(), im.size


def _recortar_bordes_planos(img, url_fuente=""):
    """Recorta SOLO franjas planas en los 4 bordes (barras negras/blancas, banners de color sólido).
    Máx. 25% por lado; nunca toca contenido con textura. Sin guardar: devuelve la imagen PIL."""
    import numpy as np
    w, h = img.size
    if h < 100 or w < 100:
        return img
    arr = np.asarray(img.convert("RGB"), dtype=np.int16)

    # Banner corporativo de color sólido al pie (Tiempo Sur y similares): se mide el alto REAL
    # (antes se cortaba un 22% fijo y se perdía parte de la foto). Fila de banner = ≥60% de píxeles
    # del color dominante de la última fila (el texto/logo blanco del banner no llega a romper ese umbral).
    ref = np.median(arr[h - 1], axis=0)
    n_banner = 0
    for i in range(h - 1, h - int(h * 0.30) - 1, -1):
        if (np.abs(arr[i] - ref).max(axis=1) < 45).mean() >= 0.60:
            n_banner += 1
        else:
            break
    if n_banner >= max(12, int(h * 0.04)) and ref.std() > 0:   # banner real (no una franja gris/negra: de eso se ocupa abajo)
        if ("tiemposur" in url_fuente.lower()) or (ref[0] > 150 and ref[1] < 90 and ref[2] < 90):   # solo rojo corporativo; mar/cielo/pasto NO se tocan
            img = img.crop((0, 0, w, h - n_banner))
            w, h = img.size
            arr = np.asarray(img.convert("RGB"), dtype=np.int16)

    def plana(linea):                              # fila/columna de un solo color (sin textura)
        return linea.std(axis=0).max() < 2          # color prácticamente puro (barras blancas/negras, letterbox)

    def contar(rango, eje):
        n = 0
        for i in rango:
            if plana(arr[i] if eje == 0 else arr[:, i]):
                n += 1
            else:
                break
        return n

    top    = min(contar(range(0, int(h * .25)), 0), int(h * .25))
    bottom = min(contar(range(h - 1, h - int(h * .25) - 1, -1), 0), int(h * .25))
    left   = min(contar(range(0, int(w * .25)), 1), int(w * .25))
    right  = min(contar(range(w - 1, w - int(w * .25) - 1, -1), 1), int(w * .25))
    if top < 3: top = 0
    if bottom < 3: bottom = 0
    if left < 3: left = 0
    if right < 3: right = 0
    if not (top or bottom or left or right):
        return img
    return img.crop((left, top, w - right, h - bottom))


def _guardar_foto_nota(data, nota_id, url_fuente=""):
    """Un solo encode: recorte de bordes planos (en memoria) → WebP 1600px q85, sin agrandar."""
    import io
    from PIL import Image
    base = os.path.dirname(__file__)
    ruta = os.path.join(base, "fotos", f"foto-{nota_id}.webp")
    im = Image.open(io.BytesIO(data))
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
    if im.mode == "RGBA":                           # transparencias → fondo blanco (evita bordes negros)
        fondo = Image.new("RGB", im.size, (255, 255, 255)); fondo.paste(im, mask=im.split()[-1]); im = fondo
    im = _recortar_bordes_planos(im, url_fuente)
    if im.width > FOTO_ANCHO_MAX:                   # solo reducir, nunca agrandar
        im = im.resize((FOTO_ANCHO_MAX, int(im.height * FOTO_ANCHO_MAX / im.width)), Image.LANCZOS)
    im.save(ruta, "WEBP", quality=FOTO_CALIDAD, method=6)
    return f"fotos/foto-{nota_id}.webp", im.size


def elegir_mejor_foto_fuente(nota, nota_id, urls_directas=None):
    """Devuelve ruta local de la mejor foto de la fuente o None (→ sigue la cadena).
    urls_directas: lista de URLs de imagen ya encontradas (paso 3, búsqueda en la web).
    Primero la foto que el medio DECLARA como la de la nota (og:image / RSS); si no sirve, las del cuerpo,
    con control más estricto (ahí se cuelan avisos y notas relacionadas)."""
    base = os.path.dirname(__file__)
    ya = os.path.join(base, "fotos", f"foto-{nota_id}.webp")
    if os.path.exists(ya):
        return f"fotos/foto-{nota_id}.webp"

    if urls_directas:
        return _elegir_entre(urls_directas, nota, nota_id, declarada=False)
    url_nota = nota.get("url_original", "")
    usar_pagina = not nota.get("skip_og_image")
    declaradas = _urls_imagen_pagina(url_nota, cuerpo=False) if usar_pagina else []
    rss = nota.get("imagen", "")
    if rss and str(rss).startswith("http"):
        declaradas.append(rss)
    # Medios que suelen imprimir su logo: solo con control estricto (nunca sin revisión).
    con_logo = any(d in str(url_nota).lower() for d in FUENTES_FOTO_CON_LOGO)
    limpias = [u for u in declaradas if "//adnsur-assets" in u]
    if con_logo and limpias:      # ADN Sur: la foto principal viene limpia; la tarjeta og:image trae el logo encima
        declaradas = limpias
    # Sin servicio de revisión (02/01/2027: fal.ai retirado por costo) vale la foto principal del medio de
    # la nota. La de OTRO medio no: suele traer su logo (prueba 02/01: La Opinión Austral). Antes salía el LOGO (30 y 31/12/2026).
    sin_revision_ok = (bool(limpias) or not con_logo) and not nota.get("_estricta")
    tandas = [(declaradas, not con_logo and not nota.get("_estricta"))]   # otro medio: también estricto
    if usar_pagina:
        tandas.append(([u for u in _urls_imagen_pagina(url_nota) if u not in declaradas], False))
    for urls, declarada in tandas:
        if urls:
            es_principal = urls is declaradas and sin_revision_ok
            ruta = _elegir_entre(urls, dict(nota, _sin_revision_ok=es_principal), nota_id, declarada)
            if ruta:
                return ruta
    return None


def _elegir_entre(urls, nota, nota_id, declarada):
    """De una lista de URLs, la foto más grande que pase el control (_revisar_foto). None si ninguna pasa."""
    from PIL import Image
    import io, hashlib
    vistas, cand = set(), []
    for u in urls:
        for v in _variantes_url_hd(u):
            data = _bytes_imagen(v)
            if not data:
                continue
            h = hashlib.md5(data).hexdigest()
            if h in vistas:
                break
            vistas.add(h)
            try:
                w, hh = Image.open(io.BytesIO(data)).size
            except Exception:
                break
            if w >= 600 and hh >= 400:
                cand.append((w * hh, w, hh, v, data))
            break                                   # la primera variante que baja es la HD; no repetir
    if not cand:
        print("sin candidatas ≥600×400")
        return None
    if declarada:                                   # cuerpo/web: se respeta el orden del medio o del buscador
        cand.sort(key=lambda c: c[0], reverse=True)
    print(f"{len(cand)} candidata(s): " + ", ".join(f"{c[1]}×{c[2]}" for c in cand), end=" · ")

    # Tiempo Sur: sus fotos de estudio (fondo rojo con el logo "Tiempo 97.5 FM" de su propia radio/redacción)
    # no se usan (Marto, 28/10/2026). Regla sin visión: mucho rojo corporativo → se descarta la candidata.
    if "tiemposur" in str(nota.get("url_original", "")).lower():
        sin_rojo = []
        for c in cand:
            try:
                import numpy as np
                a = np.asarray(Image.open(io.BytesIO(c[4])).convert("RGB"), dtype=np.int16)
                rojo = ((a[..., 0] > 130) & (a[..., 1] < 80) & (a[..., 2] < 80) & (a[..., 0] - a[..., 1] > 80)).mean()
            except Exception:
                rojo = 0.0
            if rojo >= 0.12:
                print(f"{c[1]}×{c[2]} fondo rojo de estudio de Tiempo Sur ✗", end=" · ")
            else:
                sin_rojo.append(c)
        cand = sin_rojo
        if not cand:
            print("→ alternativa (foto propia/Unsplash por tema)")
            return None

    elegida = reserva = None
    for area, w, hh, v, data in cand[:4]:
        res = _revisar_foto(data, nota)
        motivo = _motivo_rechazo(res, declarada or (res is None and bool(nota.get("_sin_revision_ok"))))
        if motivo:
            print(f"{w}×{hh} ✗ {motivo}", end=" · ")
            continue
        if res is not None and res["limpia"] and res["cabeza_cortada"]:   # solo si no hay otra mejor
            print(f"{w}×{hh} cabeza cortada, queda de reserva", end=" · ")
            reserva = reserva or (w, hh, v, data)
            continue
        if res is None or res["limpia"]:
            elegida = (w, hh, v, data)
            break
        # Marca ajena: antes de descartar, probar un recorte mínimo desde el borde más cercano
        box = _recorte_minimo((w, hh), res["marcas"])
        if box:
            data2, tam2 = _aplicar_recorte_sin_perdida(data, box)
            res2 = _revisar_foto(data2, nota)
            if res2 is not None and res2.get("cabeza_cortada"):
                print(f"{w}×{hh} el recorte corta una cabeza ✗", end=" · ")
            elif res2 is None or res2["limpia"]:
                print(f"{w}×{hh} con marca → recorte mínimo {tam2[0]}×{tam2[1]} ✓", end=" · ")
                elegida = (tam2[0], tam2[1], v, data2)
                break
        print(f"{w}×{hh} con marca ajena sin arreglo ✗", end=" · ")
    elegida = elegida or reserva
    if not elegida:
        print("ninguna pasa el control → alternativa")
        return None
    w, hh, v, data = elegida
    ruta, tam = _guardar_foto_nota(data, nota_id, v)
    print(f"elegida {w}×{hh} → guardada {tam[0]}×{tam[1]}")
    return ruta



_STOP_TIT = set("""para por con sin del las los una uno unos unas que como más mas sus ante tras desde hasta
entre sobre este esta estos estas fue son ser han hay será tiene tras durante según donde cuando
año años nuevo nueva hoy ayer""".split())


def _sin_tildes(txt):
    """Minúsculas sin tildes. SIEMPRE antes de separar en palabras: si se separa primero, "arsénico" queda
    "arse"+"nico" y se pierde en la búsqueda (23/12/2026: tapa de PECOM y glider del INACH salieron con el logo)."""
    t = unicodedata.normalize("NFKD", str(txt).lower())
    return "".join(ch for ch in t if not unicodedata.combining(ch))


def _palabras_clave_titulo(txt):
    return {w for w in re.findall(r"[a-z0-9]+", _sin_tildes(txt)) if len(w) > 3 and w not in _STOP_TIT}


def _preguntar_texto(prompt, max_tokens=300):
    """Pregunta corta de texto: el proveedor de siempre y, si falla, fal.ai."""
    try:
        return llamar_llm([{"role": "user", "content": prompt}], max_tokens=max_tokens)
    except Exception as e:
        if not FAL_KEY:
            raise
        print(f"[texto por fal.ai: {str(e)[:60]}]", end=" ")
        req = urllib.request.Request(
            "https://fal.run/openrouter/router", method="POST",
            data=json.dumps({"model": MODELO_REVISION_FOTO, "prompt": prompt}).encode(),
            headers={"Authorization": f"Key {FAL_KEY}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read())["output"].strip()


def _nombres_propios(nota, maximo=3):
    """Nombres propios de 2+ palabras de la nota (programa, festival, barco, persona), los más largos
    primero. Cada medio titula distinto, pero el nombre se repite: "Aysén Reactívate Multisectorial"."""
    txt = f"{nota.get('bajada', '')} {re.sub('<[^>]+>', ' ', str(nota.get('cuerpo', '')))}"
    txt = txt.split("Lectura GLOBALpatagonia")[0]
    pal = r"[A-ZÁÉÍÓÚÑ][A-Za-zÁÉÍÓÚÑÜáéíóúñü]{2,}"
    conteo = {}
    for m in re.finditer(rf"{pal}(?:\s+(?:de\s+|del\s+|la\s+)*{pal})+", txt):
        n = _sin_tildes(re.sub(r"\s+", " ", m.group(0)))
        conteo[n] = conteo.get(n, 0) + 1
    fuente = _sin_tildes(nota.get("fuente", ""))
    orden = sorted((n for n in conteo if n not in fuente and "patagonia" != n),
                   key=lambda n: (-min(len(_palabras_clave_titulo(n)), 4), -conteo[n]))
    return orden[:maximo]


def _misma_noticia(nota, items):
    """De [(título, resumen, url)], las que cuentan EL MISMO HECHO que la nota (lo decide el modelo de texto)."""
    if not items:
        return []
    lista = "\n".join(f"{i}. {t} — {re.sub('<[^>]+>', ' ', d)[:200]}" for i, (t, d, _) in enumerate(items, 1))
    prompt = ("¿Cuáles de estas publicaciones cuentan EXACTAMENTE el mismo hecho que la nota (mismo acto, "
              "anuncio o suceso), y no solo el mismo tema o lugar? Ante la duda, no la incluyas.\n\n"
              f"NOTA: {nota.get('titulo', '')}. {nota.get('bajada', '')}\n\nPUBLICACIONES:\n{lista}\n\n"
              "Respondé SOLO con una lista JSON de números, por ejemplo [1, 3], o [].")
    try:
        txt = _preguntar_texto(prompt, 100)
        nums = json.loads(re.search(r"\[[\d,\s]*\]", txt).group(0))
        return [items[n - 1] for n in nums if 0 < n <= len(items)]
    except Exception as e:
        print(f"[no se pudo comparar noticias: {str(e)[:80]}]", end=" ")
        return []


def _foto_por_nombre_propio(nota, nota_id, dom_fuente, vistos):
    import xml.etree.ElementTree as ET
    probados = 0
    for q in _nombres_propios(nota):
        print(f"    [{nota_id}] misma noticia por nombre propio: '{q}' ...", end=" ", flush=True)
        try:
            req = urllib.request.Request(
                "https://www.bing.com/news/search?format=rss&q=" + urllib.parse.quote(q), headers=_UA_IMG)
            with urllib.request.urlopen(req, timeout=10) as resp:
                crudos = list(ET.fromstring(resp.read()).iter("item"))
        except Exception as e:
            print(f"búsqueda falló ({str(e)[:80]})")
            continue
        items = []
        for it in crudos[:10]:
            link = it.findtext("link") or ""
            u = urllib.parse.parse_qs(urllib.parse.urlparse(link).query).get("url", [link])[0]
            dom = urllib.parse.urlparse(u).netloc.replace("www.", "")
            if u.startswith("http") and dom and dom != dom_fuente and u not in vistos:
                items.append((it.findtext("title") or "", it.findtext("description") or "", u))
        iguales = _misma_noticia(nota, items)
        print(f"{len(items)} resultado(s), {len(iguales)} del mismo hecho")
        for tit, _, u in iguales:
            vistos.add(u)
            probados += 1
            print(f"      → {urllib.parse.urlparse(u).netloc}: «{tit[:70]}» ...", end=" ", flush=True)
            ruta = elegir_mejor_foto_fuente(dict(nota, url_original=u, imagen="", skip_og_image=False, _estricta=True), nota_id)
            if ruta or probados >= 5:
                return ruta
    return None


def buscar_foto_otro_medio(nota, nota_id):
    """Si la fuente no tiene foto usable: busca LA MISMA noticia en otro medio (Bing Noticias)
    y usa su foto (16/12/2026, Marto: "si falla buscar la misma foto en otro medio, la misma
    foto que se nombra"). Solo acepta resultados cuyo título comparte las palabras clave del
    nuestro, para no traer una foto de otro tema."""
    import xml.etree.ElementTree as ET
    titulo = nota.get("titulo_original") or nota.get("titulo") or ""
    clave = _palabras_clave_titulo(titulo) | _palabras_clave_titulo(nota.get("titulo", ""))
    if len(clave) < 3:
        return None
    dom_fuente = urllib.parse.urlparse(nota.get("url_original", "")).netloc.replace("www.", "")
    # Palabras del título en su orden (los nombres propios suelen ir primero); Bing exige
    # todas → si no hay resultados se reintenta con menos palabras.
    orden = []
    for w in re.findall(r"[a-z0-9]+", _sin_tildes(titulo)):
        if w in clave and w not in orden:
            orden.append(w)
    # Se prueba con cada vez menos palabras hasta dar con una foto: que el buscador devuelva algo no
    # alcanza, tiene que ser la misma noticia.
    probados, vistos, previas = 0, set(), set()
    # También el final del título, donde suele estar lo más específico ("mision glider antartica").
    for palabras in (orden[:6], orden[:4], orden[-3:], orden[:3], orden[:2]):
        q = " ".join(palabras)
        if q in previas:
            continue
        previas.add(q)
        print(f"    [{nota_id}] misma noticia en otro medio: '{q}' ...", end=" ", flush=True)
        try:
            req = urllib.request.Request(
                "https://www.bing.com/news/search?format=rss&q=" + urllib.parse.quote(q), headers=_UA_IMG)
            with urllib.request.urlopen(req, timeout=10) as resp:
                items = list(ET.fromstring(resp.read()).iter("item"))
        except Exception as e:
            print(f"búsqueda falló ({str(e)[:80]})")
            continue
        print(f"{len(items)} resultado(s)")
        for item in items:
            tit = item.findtext("title") or ""
            link = item.findtext("link") or ""
            u = urllib.parse.parse_qs(urllib.parse.urlparse(link).query).get("url", [link])[0]
            dom = urllib.parse.urlparse(u).netloc.replace("www.", "")
            if not u.startswith("http") or not dom or dom == dom_fuente or u in vistos:
                continue
            comunes = clave & _palabras_clave_titulo(tit)
            if len(comunes) < 3 or len(comunes) < 0.4 * min(len(clave), len(_palabras_clave_titulo(tit)) or 1):
                continue
            vistos.add(u)
            probados += 1
            print(f"      → {dom}: «{tit[:70]}» ...", end=" ", flush=True)
            ruta = elegir_mejor_foto_fuente(dict(nota, url_original=u, imagen="", skip_og_image=False, _estricta=True), nota_id)
            if ruta:
                return ruta
            if probados >= 5:
                break
        if probados >= 5:
            break
    if not probados:
        print("ningún otro medio con la misma noticia")
    return _foto_por_nombre_propio(nota, nota_id, dom_fuente, vistos)


_BANCOS_STOCK = ("shutterstock", "alamy", "gettyimages", "istockphoto", "dreamstime", "123rf",
                 "depositphotos", "unsplash", "pexels", "pixabay", "freepik", "pinterest", "scribd",
                 "adobe.com", "vecteezy", "canstockphoto")


def buscar_foto_web(nota, nota_id):
    """Paso 3: búsqueda a fondo en la web (Bing Imágenes) de LA MISMA foto: solo imágenes cuya
    página tiene un título con las palabras clave de la noticia; nunca bancos de stock."""
    import html as _html
    titulo = nota.get("titulo_original") or nota.get("titulo") or ""
    clave = _palabras_clave_titulo(titulo) | _palabras_clave_titulo(nota.get("titulo", ""))
    if len(clave) < 3:
        return None
    orden = []
    for w in re.findall(r"[a-z0-9]+", _sin_tildes(titulo)):
        if w in clave and w not in orden:
            orden.append(w)
    for q in dict.fromkeys([" ".join(orden[:6]), " ".join(orden[:4])] + _nombres_propios(nota, 2)):
        print(f"    [{nota_id}] búsqueda web de la foto: '{q}' ...", end=" ", flush=True)
        # La página común de Bing dejó de traer los resultados en el HTML (dic. 2026): se usa la dirección
        # que carga las tandas de imágenes, que sí los trae.
        try:
            req = urllib.request.Request("https://www.bing.com/images/async?first=0&count=35&mmasync=1&q="
                                         + urllib.parse.quote(q), headers=_UA_IMG)
            with urllib.request.urlopen(req, timeout=12) as resp:
                pag = resp.read().decode("utf-8", errors="ignore")
        except Exception as e:
            print(f"falló ({str(e)[:80]})")
            continue
        urls, dudosas = [], []
        for m in re.findall(r'\bm="(\{[^"]+\})"', pag):
            try:
                d = json.loads(_html.unescape(m))
            except Exception:
                continue
            murl, purl, t = d.get("murl", ""), d.get("purl", ""), d.get("t", "")
            dom = (urllib.parse.urlparse(purl).netloc + urllib.parse.urlparse(murl).netloc).lower()
            if not murl.startswith("http") or any(s in dom for s in _BANCOS_STOCK + FUENTES_FOTO_CON_LOGO):
                continue
            comunes = clave & (_palabras_clave_titulo(t) | _palabras_clave_titulo(purl.replace("-", " ")))
            if len(comunes) >= 3 and len(comunes) >= 0.4 * min(len(clave), 8):
                urls.append(murl)
            else:
                dudosas.append((t, str(d.get("desc", "")) + " " + purl, murl))
        urls = (urls + [u for _, _, u in _misma_noticia(nota, dudosas[:12])])[:4]
        if urls:
            print(f"{len(urls)} coincidencia(s) ·", end=" ")
            ruta = elegir_mejor_foto_fuente(dict(nota, imagen=""), nota_id, urls_directas=urls)
            if ruta:
                return ruta
        else:
            print("sin coincidencias")
    return None


FAL_KEY = os.environ.get("FAL_KEY", "")


def generar_foto_ia(nota, nota_id, evitar=""):
    """Paso 5 (último): imagen ILUSTRATIVA generada con IA (fal.ai FLUX dev, ~US$0,03).
    Estilo ilustración editorial, sin texto ni personas reconocibles; la página de la nota
    muestra 'Imagen ilustrativa generada con IA' (archivo *-ia.webp)."""
    if not FAL_KEY:
        return None
    import io
    from PIL import Image
    tema = f"{nota.get('titulo', '')}. {nota.get('bajada', '')}"[:600]
    # Primero se piensa la ESCENA concreta de la noticia. Con el título solo, el generador devolvía un
    # paisaje cualquiera (27/12/2026: una ruta vacía para una nota de subsidios a pymes).
    pedido = ("You are the photo editor of a Patagonian newspaper. Describe in English, in at most 60 words, ONE "
              "concrete scene that illustrates this news story at first glance: who is doing what, with which "
              "objects, in which real place and season (December to March is summer). Show the SUBJECT of the story "
              "(the activity, trade, animal, machine or public service involved), not a generic landscape. Do not "
              "mention signs, text, logos, flags or real named people. Do not invent disasters or injuries. "
              # 29/12/2026 (Marto): el generador dibuja policías y patrulleros de EE. UU.
              "Never include police, soldiers, uniforms, patrol cars or any vehicle: for stories about security or "
              "controls, show the event, town or product involved instead. Vegetation, houses and clothing must be "
              "those of that exact Patagonian place.\n\n"
              f"NEWS (Spanish): {tema}\n{re.sub('<[^>]+>', ' ', str(nota.get('cuerpo', '')))[:900]}\n")
    if evitar:
        pedido += f"\nA previous image was rejected because: {evitar}. Propose a clearly different, more specific scene.\n"
    try:
        escena = _preguntar_texto(pedido + "\nAnswer only with the scene.", 200)[:600]
        print(f"    [{nota_id}] escena para IA: {escena[:160]}")
    except Exception as e:
        print(f"    [{nota_id}] sin escena para IA ({str(e)[:80]})")
        escena = f"Subject of the news (in Spanish): {tema}"
    # Sin nombrar banderas ni texto: mencionarlos (aunque sea para prohibirlos) hace que aparezcan.
    prompt = ("Editorial illustration for a news article from Patagonia (southern Argentina and Chile), "
              "painterly digital art style, clearly an illustration and not a photograph, natural light. "
              f"{escena} "
              "The people, objects and activity are the main focus; the background fits real Patagonia. "
              "Clean, uncluttered composition with blank plain surfaces: walls, poles and boards are empty "
              "and unmarked. People appear small, from behind or anonymous.")
    print(f"    [{nota_id}] generando imagen con IA ...", end=" ", flush=True)
    try:
        body = json.dumps({"prompt": prompt, "image_size": {"width": 1536, "height": 864}, "num_images": 1,
                           "enable_safety_checker": True}).encode()
        req = urllib.request.Request("https://fal.run/fal-ai/flux/dev", data=body, method="POST",
                                     headers={"Authorization": f"Key {FAL_KEY}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=90) as resp:
            url = json.loads(resp.read())["images"][0]["url"]
        data = _bytes_imagen(url, timeout=30)
        if not data:
            raise ValueError("no se pudo bajar la imagen")
        im = Image.open(io.BytesIO(data)).convert("RGB")
        if im.width > FOTO_ANCHO_MAX:
            im = im.resize((FOTO_ANCHO_MAX, int(im.height * FOTO_ANCHO_MAX / im.width)), Image.LANCZOS)
        rel = f"fotos/foto-{nota_id}-ia.webp"
        im.save(os.path.join(os.path.dirname(__file__), rel), "WEBP", quality=FOTO_CALIDAD, method=6)
        print(f"OK → {rel}")
        return rel
    except Exception as e:
        print(f"falló ({str(e)[:120]})")
        return None


FUENTES_FOTO_CON_LOGO = ("adnsur.com.ar",)


def resolver_imagen(nota, fotos_propias, fotos_usadas):
    """Jerarquía: página publicada (FIJA) > medio de la nota > otro medio > web > archivo propio > IA > logo. Siempre ruta local."""
    nota_id = nota.get("id", "sin-id")

    # REGLA FIJA: el index siempre muestra la MISMA foto que la página de la nota.
    # Si la nota ya está publicada, anclamos a su foto (prioridad foto manual de Marto).
    publicada = imagen_de_pagina_publicada(nota_id)
    if publicada:
        print(f"    [{nota_id}] foto fijada desde página publicada → {publicada}")
        return publicada

    original = dict(nota)
    mejor = "_buscar"
    # Foto de la fuente: la de mayor resolución, sin marcas de otros medios (ver bloque FOTO DE NOTA)
    if mejor: print(f"    [{nota_id}] foto fuente (mejor resolución)...", end=" ", flush=True)
    try:
        mejor = elegir_mejor_foto_fuente(nota, nota_id) if mejor else None
        if mejor:
            return mejor
        if not nota.get("skip_og_image"):
            print("    → sin foto de fuente utilizable; se busca en otros medios")
        nota = dict(nota, imagen="", skip_og_image=True)   # ya evaluadas: no repetir el flujo viejo
    except Exception as e:
        print(f"falló ({e}) → flujo anterior")

    # ORDEN DE FOTOS (Marto, 16/12/2026):
    #   1) foto del medio de la nota (arriba)  2) la misma noticia en otro medio
    #   3) búsqueda a fondo en la web de la misma foto  4) archivo propio  5) generar con IA
    # Unsplash queda FUERA: buscar por tema traía fotos que parecen de la noticia y no lo son
    # (un Van Gogh en la nota de Matices/INACH, 13/12/2026).
    for paso, fn in (("otro medio", buscar_foto_otro_medio), ("búsqueda web", buscar_foto_web)):
        try:
            r = fn(nota, nota_id)
            if r:
                return r
        except Exception as e:
            print(f"    [{nota_id}] {paso} falló ({str(e)[:120]})")

    # Notas marcadas "declaraciones de políticos": se saltea su foto al principio, pero una foto real del
    # hecho es mejor que un dibujo de IA o una de archivo (casos nodo meteorológico y aviones de Chubut).
    if original.get("skip_og_image"):
        print(f"    [{nota_id}] foto de la fuente (protagonistas)...", end=" ", flush=True)
        try:
            r = elegir_mejor_foto_fuente(dict(original, skip_og_image=False), nota_id)
            if r:
                return r
        except Exception as e:
            print(f"falló ({str(e)[:120]})")

    candidatas = candidatas_foto_propia(nota, fotos_propias, usadas=fotos_usadas)
    if candidatas:
        foto_propia, motivo = elegir_foto_propia_claude(nota, candidatas)
        if foto_propia and not _revisar_archivo(foto_propia, nota):
            foto_propia, motivo = None, "no pasó el control"
        if foto_propia:
            fotos_usadas.add(foto_propia)
            print(f"    [{nota_id}] foto propia: {foto_propia} ({motivo}) ✓")
            return foto_propia
        print(f"    [{nota_id}] archivo propio descartado ({motivo}) → IA")

    # Hasta 3 intentos: si el control la rechaza, el motivo se le pasa al siguiente.
    evitar = ""
    for _ in range(3):
        ia = generar_foto_ia(nota, nota_id, evitar)
        if not ia:
            break
        motivos = []
        if _revisar_archivo(ia, nota, motivos):
            return ia
        evitar = "; ".join(motivos)[:200]
        os.remove(os.path.join(os.path.dirname(__file__), ia))

    fallback = _foto_fallback(fotos_usadas)
    if fallback:
        print(f"    [{nota_id}] fallback: {fallback}")
        print(f"::warning::La nota {nota_id} salió con el LOGO: falló toda la búsqueda de foto")
        return fallback

    return None


# ══════════════════════════════════════════════════════════
#  NOTICIAS.JSON — CONSTRUCCIÓN CON ROTACIÓN
# ══════════════════════════════════════════════════════════

def ids_publicados_en_secciones():
    """Recolecta todos los IDs ya publicados en cualquier sección del sitio.
    Usado para evitar duplicados cross-sección en cualquier rotación."""
    base = os.path.dirname(__file__)

    def _ids(archivo, *campos):
        ids = set()
        try:
            with open(os.path.join(base, archivo), encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, list):
                for x in d:
                    ids.add(x.get("id"))
            else:
                for campo in campos:
                    v = d.get(campo)
                    if isinstance(v, dict):
                        ids.add(v.get("id"))
                    elif isinstance(v, list):
                        for x in v:
                            ids.add(x.get("id"))
        except Exception:
            pass
        return ids - {None}

    return (
        _ids("noticias.json",      "tapa", "secundarias", "noticias", "historias") |
        _ids("deportes_feed.json", "principal", "secundarias", "row_cards") |
        _ids("negocios.json") |
        _ids("turismo.json") |
        _ids("cultura.json") |
        _ids("historias.json",     "notas") |
        _ids("propios.json")
    )


def cargar_noticias_previas():
    """
    Gestiona noticias_ayer.json: la PRIMERA vez que corre en el día copia
    noticias.json (= estado de ayer) a noticias_ayer.json y lo marca con la
    fecha. Re-runs del mismo día reusan noticias_ayer.json sin re-copiarlo,
    evitando que el segundo run borre la acumulación de tarjetas.
    """
    base         = os.path.dirname(__file__)
    ruta_actual  = os.path.join(base, "noticias.json")
    ruta_ayer    = os.path.join(base, "noticias_ayer.json")
    hoy          = datetime.now().strftime("%Y-%m-%d")

    # Si ya existe noticias_ayer.json copiado HOY → usarlo directamente
    if os.path.exists(ruta_ayer):
        try:
            with open(ruta_ayer, encoding="utf-8") as f:
                ayer = json.load(f)
            if ayer.get("_copiado_el", "") == hoy:
                return ayer
        except Exception:
            pass

    # Primera corrida del día: copiar noticias.json → noticias_ayer.json
    if not os.path.exists(ruta_actual):
        return {}
    try:
        with open(ruta_actual, encoding="utf-8") as f:
            actual = json.load(f)
        actual["_copiado_el"] = hoy
        with open(ruta_ayer, "w", encoding="utf-8") as f:
            json.dump(actual, f, ensure_ascii=False, indent=2)
        print(f"  ✓ noticias_ayer.json guardado ({hoy})")
        return actual
    except Exception:
        return {}


def cargar_historias_permanentes():
    ruta = os.path.join(os.path.dirname(__file__), "historias.json")
    if not os.path.exists(ruta):
        return []
    try:
        with open(ruta, encoding="utf-8") as f:
            data = json.load(f)
        return data.get("notas", [])
    except Exception:
        return []


def construir_noticias_json(tapa, secundarias, prev_tapa, prev_secundarias, prev_noticias, ticker):
    """
    TAPA: tapa (principal) + secundarias[0] + secundarias[1]
    NOTICIAS DE LA SEMANA (8 cards):
      - [prev_tapa, prev_sec0, prev_sec1] = las 3 de ayer → pasan a posiciones 4,5,6
      - + prev_noticias[:5] → posiciones 7 al 11
      - Se eliminan las que estaban en posiciones 9,10,11 (las más antiguas)
    """
    hoy = datetime.now()

    ids_portada = {tapa.get("id")} | {s.get("id") for s in secundarias}
    def _no_duplica(n):
        return n.get("id") not in ids_portada

    noticias_semana = []
    if prev_tapa and _no_duplica(prev_tapa):
        noticias_semana.append(prev_tapa)
    for s in (prev_secundarias or [])[:2]:
        if _no_duplica(s):
            noticias_semana.append(s)
    for n in (prev_noticias or []):
        if len(noticias_semana) >= 8:
            break
        if _no_duplica(n):
            noticias_semana.append(n)

    historias = cargar_historias_permanentes()

    return {
        "generado":      hoy.isoformat(),
        "fecha_display": fecha_display(),
        "ticker":        ticker,
        "tapa":          tapa,
        "secundarias":   secundarias[:2],
        "noticias":      noticias_semana[:8],
        "historias":     historias,
    }


def guardar_json(datos):
    ruta = os.path.join(os.path.dirname(__file__), "noticias.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    print(f"\n  ✓ noticias.json guardado")


def _notas_de_fuente(path):
    """Devuelve todas las notas (dicts con 'id') de cualquier JSON de contenido,
    sin importar su forma: lista directa, {"notas":[...]}, feed de sección
    ({"principal","secundarias","row_cards"}) o noticias.json
    ({"tapa","secundarias","noticias","historias"}). Se usa para garantizar que
    cualquier nota manual cargada en cualquier sección reciba su página estática."""
    try:
        with open(path, encoding="utf-8") as f:
            datos = json.load(f)
    except Exception:
        return []
    out = []
    def _recoger(v):
        if isinstance(v, dict) and v.get("id"):
            out.append(v)
        elif isinstance(v, list):
            out.extend(x for x in v if isinstance(x, dict) and x.get("id"))
    if isinstance(datos, list):
        _recoger(datos)
    elif isinstance(datos, dict):
        for v in datos.values():
            _recoger(v)
    return out


def inyectar_tapa_en_index(datos):
    """Inyecta HTML de tapa+secundarias+8 noticias directamente en index.html.
    Elimina la dependencia de JS para el above-the-fold, reduciendo LCP ~3.9s → ~1.5s."""
    import html as htmllib

    base = os.path.dirname(__file__)
    index_path = os.path.join(base, "index.html")
    if not os.path.exists(index_path):
        return

    with open(index_path, encoding="utf-8") as f:
        contenido = f.read()

    if "<!-- TAPA-STATIC-START -->" not in contenido:
        print("  ⚠ Marcadores TAPA-STATIC no encontrados en index.html — omitiendo inyección")
        return

    def e(s):
        return htmllib.escape(str(s or ""))

    def bandera_html(pais):
        if pais == "chile":  return '<span style="font-size:11px;opacity:0.8;">🇨🇱</span> '
        if pais == "ambos":  return '<span style="font-size:11px;opacity:0.8;">🇦🇷🇨🇱</span> '
        return '<span style="font-size:11px;opacity:0.8;">🇦🇷</span> '

    def norm_tag(t):
        return re.sub(r"medio ambiente", "Ambiente", str(t or ""), flags=re.IGNORECASE)

    def fecha_desde_id(nid):
        m = re.match(r'^(\d{4})(\d{2})(\d{2})', nid or '')
        return f"{m.group(3)}/{m.group(2)}/{m.group(1)}" if m else ""

    t         = datos.get("tapa", {})
    s         = datos.get("secundarias", [])[:2]
    noticias  = datos.get("noticias", [])[:8]

    CARD_COLORS = ["card-azul", "card-verde", "card-gris", "card-cafe"]
    SEC_COLORS  = ["nota-sec-1", "nota-sec-2"]
    TAG_CLASSES = {
        "turismo": "tag-turismo", "aventura": "tag-social", "deportes": "tag-social",
        "medio ambiente": "tag-turismo", "ambiente": "tag-turismo",
        "social": "tag-social", "policial": "tag-policial",
        "política": "tag-social", "economía": "tag-social",
        "historia": "tag-historia", "pesca": "tag-turismo", "general": "tag-social",
    }

    # ── Preload estático en <head> ────────────────────────────────────────────
    preload_html = ""
    if t.get("imagen"):
        preload_html = f'<link rel="preload" as="image" href="{e(t["imagen"])}">'

    # ── Tapa principal ────────────────────────────────────────────────────────
    tapa_img = t.get("imagen", "")
    if tapa_img:
        tapa_bg  = f"background-image:url('{e(tapa_img)}');background-size:cover;background-position:center;"
        tapa_cls = "img-cover"
    else:
        tapa_bg  = "background:linear-gradient(160deg,#0e1a26 0%,#1c2d3d 45%,#4a7a9a 100%);"
        tapa_cls = "img-placeholder"

    tapa_id = e(t.get("id", "tapa"))
    tapa_html = f"""
    <a class="nota-tapa nota-tapa-top" href="/notas/{tapa_id}.html">
      <div class="nota-tapa-texto">
        <div class="tag">{norm_tag(t.get("tag")) or "🗞️ Tapa"}</div>
        <h3>{e(t.get("titulo", ""))}</h3>
        <p>{bandera_html(t.get("pais"))}{e(t.get("bajada", ""))}</p>
      </div>
      <div class="{tapa_cls}" style="width:100%;height:480px;display:block;{tapa_bg}"></div>
    </a>"""

    for i, n in enumerate(s):
        sec_img = n.get("imagen", "")
        sec_bg  = f"background-image:url('{e(sec_img)}');background-size:cover;background-position:center;" if sec_img else ""
        sec_cls = SEC_COLORS[i] if i < len(SEC_COLORS) else ""
        sec_id  = e(n.get("id", f"sec{i+1}"))
        tapa_html += f"""
    <a class="nota-secundaria nota-secundaria-top" href="/notas/{sec_id}.html">
      <div class="nota-secundaria-texto">
        <div class="tag">{norm_tag(n.get("tag")) or "🗞️ Noticias"}</div>
        <h3>{e(n.get("titulo", ""))}</h3>
        <p>{bandera_html(n.get("pais"))}{e(n.get("bajada", ""))}</p>
      </div>
      <div class="img-placeholder {sec_cls}" style="width:100%;height:238px;{sec_bg}"></div>
    </a>"""

    # ── 8 noticias de la semana ───────────────────────────────────────────────
    noticias_html = ""
    for i, n in enumerate(noticias):
        color_cls = CARD_COLORS[i % len(CARD_COLORS)]
        cat       = (n.get("categoria") or n.get("tag") or "").lower()
        tag_cls   = TAG_CLASSES.get(cat, "tag-social")
        img       = n.get("imagen", "")
        bg        = f"background-image:url('{e(img)}');background-size:cover;background-position:center;" if img else ""
        nid       = e(n.get("id", f"n{i+1}"))
        tag_txt   = norm_tag(n.get("tag", ""))
        noticias_html += f"""
    <a class="noticia-card" href="/notas/{nid}.html">
      <div class="card-img {color_cls}" style="{bg}"></div>
      <div class="card-body">
        <div class="card-tag {tag_cls}">{tag_txt}</div>
        <h3>{e(n.get("titulo", ""))}</h3>
        <div class="card-meta">{bandera_html(n.get("pais"))} · {fecha_desde_id(n.get("id")) or e(n.get("meta", ""))}</div>
      </div>
    </a>"""

    # ── Aplicar los tres reemplazos ───────────────────────────────────────────
    nuevo = re.sub(
        r"<!-- TAPA-PRELOAD-START -->.*?<!-- TAPA-PRELOAD-END -->",
        f"<!-- TAPA-PRELOAD-START -->{preload_html}<!-- TAPA-PRELOAD-END -->",
        contenido, flags=re.DOTALL
    )
    nuevo = re.sub(
        r"<!-- TAPA-STATIC-START -->.*?<!-- TAPA-STATIC-END -->",
        f"<!-- TAPA-STATIC-START -->{tapa_html}\n  <!-- TAPA-STATIC-END -->",
        nuevo, flags=re.DOTALL
    )
    nuevo = re.sub(
        r"<!-- NOTICIAS-STATIC-START -->.*?<!-- NOTICIAS-STATIC-END -->",
        f"<!-- NOTICIAS-STATIC-START -->{noticias_html}\n  <!-- NOTICIAS-STATIC-END -->",
        nuevo, flags=re.DOTALL
    )

    # ── Fecha de cabecera y ticker estáticos (fallback sin JS / para Google) ──
    if datos.get("fecha_display"):
        nuevo = re.sub(r'(<span class="fecha" id="fecha-display">)[^<]*(</span>)',
                       lambda m: f'{m.group(1)}{e(datos["fecha_display"])} · Patagonia Argentina y Chilena{m.group(2)}',
                       nuevo, count=1)
    if datos.get("ticker"):
        nuevo = re.sub(r'(id="ticker-texto">)[^<]*(</div>)',
                       lambda m: f'{m.group(1)}\n    {e(" · ".join(datos["ticker"]))}\n  {m.group(2)}',
                       nuevo, count=1)

    # ── Inyectar fb:pages meta tag ───────────────────────────────────────────
    # (reemplaza también un ID viejo ya escrito: antes solo cambiaba el marcador
    #  la primera vez y la home quedó con un ID de página anterior)
    fb_page_id = os.environ.get("FACEBOOK_PAGE_ID", "").strip()
    if fb_page_id:
        nuevo = _RE_FB_PAGES.sub(f'<meta property="fb:pages" content="{fb_page_id}"/>', nuevo, count=1)

    with open(index_path, "w", encoding="utf-8") as f:
        f.write(nuevo)
    print(f"  Tapa inyectada en index.html ✓ ({len(noticias)} noticias semana)")


# ══════════════════════════════════════════════════════════
#  AGENDA
# ══════════════════════════════════════════════════════════

PALABRAS_EVENTO = [
    "festival", "carrera", "maratón", "maratón", "trail", "ultratrail",
    "muestra", "exposición", "feria", "fiesta regional", "fiesta nacional",
    "congreso", "encuentro", "torneo", "campeonato", "competencia",
    "convocatoria abierta", "ciclo de cine", "ciclo cultural",
    "regata", "travesía", "expedición", "kayak", "ski", "snowboard",
    "semana de", "aniversario", "celebración", "recital", "concierto",
    "fiesta", "teatro", "obra de", "show", "gira", "se realizará", "se llevará a cabo",
    "edición", "inscripciones", "abre su", "desembarca", "llega a", "se presentará",
]


def cargar_agenda():
    ruta = os.path.join(os.path.dirname(__file__), "agenda.json")
    if not os.path.exists(ruta):
        return []
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def guardar_agenda(eventos):
    ruta = os.path.join(os.path.dirname(__file__), "agenda.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(eventos, f, ensure_ascii=False, indent=2)


def es_evento(titulo, resumen):
    texto = (titulo + " " + resumen).lower()
    return any(kw in texto for kw in PALABRAS_EVENTO) and es_patagonica(titulo, resumen)


def actualizar_agenda(noticias_crudas):
    """Purga eventos vencidos y detecta nuevos en RSS."""
    agenda = cargar_agenda()
    hoy    = datetime.now().strftime("%Y-%m-%d")

    antes  = len(agenda)
    agenda = [e for e in agenda if (e.get("fecha_fin") or e.get("fecha", "")) >= hoy]
    purgados = antes - len(agenda)
    if purgados:
        print(f"  Agenda: {purgados} evento(s) vencido(s) eliminado(s)")

    ids_existentes = {e.get("id", "") for e in agenda}
    candidatos = [n for n in noticias_crudas if es_evento(n["titulo_original"], n["resumen_original"])]

    if not candidatos:
        print("  Agenda: sin eventos nuevos detectados en RSS")
        guardar_agenda(agenda)
        return

    print(f"  Agenda: {len(candidatos)} posible(s) evento(s) encontrado(s)")

    listado = ""
    for i, n in enumerate(candidatos[:15]):
        listado += f"""
--- Candidato {i+1} ---
Fuente: {n['fuente']} ({n['region']})
Título: {n['titulo_original']}
Resumen: {n['resumen_original']}
URL: {n['url']}
"""

    prompt = f"""Sos el editor de agenda de GLOBALpatagonia. Hoy es {hoy}.

Analizá estas noticias y extraé los eventos FUTUROS (posteriores a hoy) con fecha definida en la Patagonia argentina o chilena: festival, carrera, muestra, fiesta, torneo, congreso, recital, obra de teatro, certamen deportivo, etc. Incluí también eventos futuros mencionados de pasada dentro de una noticia. Si falta el año, inferilo (el próximo que corresponda a partir de hoy). Ignorá eventos que ya ocurrieron, inauguraciones de obras y nombramientos.

Noticias candidatas:
{listado}

Para cada evento válido generá un objeto JSON con estos campos exactos:
- id: slug único (ej: "festival-kayak-bariloche-2026")
- titulo: nombre del evento
- fecha: "YYYY-MM-DD" (primer día)
- fecha_fin: "YYYY-MM-DD" o null si es un solo día
- fecha_display: texto legible en español (ej: "8 al 12 de abril" o "15 de mayo")
- lugar: ciudad/lugar específico
- region: "Provincia/Región, País"
- pais: "AR" o "CL"
- categoria: "deportes" | "musica" (solo recitales y conciertos) | "cultura" (fiestas, festivales, encuentros, muestras, teatro) | "gastronomia" | "desarrollo" | "naturaleza"
- emoji: un emoji representativo
- descripcion: 1-2 oraciones descriptivas

Respondé SOLO con un array JSON válido. Si no hay eventos válidos respondé []."""

    try:
        texto = llamar_llm([{"role": "user", "content": prompt}], max_tokens=2000)
        if "```" in texto:
            for parte in texto.split("```"):
                p = parte.strip()
                if p.startswith("json"):
                    texto = p[4:].strip(); break
                elif p.startswith("[") or p.startswith("{"):
                    texto = p; break
        inicio = texto.find("[")
        fin    = texto.rfind("]") + 1
        if inicio >= 0 and fin > inicio:
            texto = texto[inicio:fin]
        nuevos = json.loads(texto)
        if not nuevos:
            print(f"  Agenda: el modelo devolvió [] para {len(candidatos[:15])} candidato(s): "
                  + " | ".join(n['titulo_original'][:60] for n in candidatos[:5]))

        agregados = 0
        for e in nuevos:
            if e.get("id") and e["id"] not in ids_existentes and e.get("fecha", "") >= hoy:
                agenda.append(e)
                ids_existentes.add(e["id"])
                agregados += 1

        print(f"  Agenda: {agregados} evento(s) nuevo(s) agregado(s)")
    except Exception as ex:
        print(f"  Agenda: error procesando con Claude ({ex})")

    agenda.sort(key=lambda e: e.get("fecha", ""))
    guardar_agenda(agenda)


# ══════════════════════════════════════════════════════════
#  ROTACIONES DE SECCIONES
# ══════════════════════════════════════════════════════════

def es_propio(articulo):
    """Artículo de GLOBALpatagonia / J. Martineau — excluir de rotaciones automáticas."""
    fuente = articulo.get("fuente", "") or ""
    autor  = articulo.get("autor", "")  or ""
    return (
        "GLOBALpatagonia" in fuente or
        "Martineau" in autor or
        "GLOBALpatagonia" in autor or
        articulo.get("propio") is True
    )


def rotar_deportes(nota):
    """
    Cascada diaria — 7 posiciones. Recibe la nota fresca reescrita por Claude hoy.
      nueva → principal
      old principal → secundarias[0]
      old secundarias[0] → secundarias[1]
      old secundarias[1] → row_cards[0]
      old row_cards[0..2] → row_cards[1..3]
      old row_cards[3] → eliminado
    """
    if not nota:
        print("  Deportes: sin nota nueva para rotar hoy.")
        return

    ruta = os.path.join(os.path.dirname(__file__), "deportes_feed.json")
    try:
        with open(ruta, encoding="utf-8") as f:
            feed = json.load(f)
    except Exception:
        return

    nueva = nota

    def to_card(art):
        return {
            "id":     art.get("id", ""),
            "tag":    art.get("tag", "🏃 Deportes"),
            "titulo": art.get("titulo", ""),
            "bajada": art.get("bajada", ""),
            "imagen": art.get("imagen", ""),
            "meta":   art.get("meta", ""),
        }

    old_principal   = feed.get("principal", {})
    old_secundarias = feed.get("secundarias", [])
    old_row         = feed.get("row_cards", [])

    # Nueva nota entra como principal
    feed["principal"] = to_card(nueva)

    # Construcción de nuevas secundarias
    new_sec = []
    if old_principal.get("id"):
        new_sec.append(old_principal)
    if old_secundarias:
        new_sec.append(old_secundarias[0])
    feed["secundarias"] = new_sec[:2]

    # Construcción de nueva fila (max 4)
    new_row = []
    if len(old_secundarias) > 1:
        new_row.append(old_secundarias[1])
    new_row += old_row[:3]
    feed["row_cards"] = new_row[:4]

    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(feed, f, ensure_ascii=False, indent=2)
    print(f"  Deportes rotado: [{nueva['id']}] '{nueva['titulo'][:55]}…'")


def rotar_negocios(nota):
    """
    Agrega nota al frente de negocios.json. Mantiene máximo 6 (posiciones 1,2,3,5,6,7).
    Se llama cada vez que el script corre con una nota de economía/empresas.
    """
    ruta = os.path.join(os.path.dirname(__file__), "negocios.json")
    try:
        with open(ruta, encoding="utf-8") as f:
            actual = json.load(f)
    except Exception:
        actual = []

    hoy_str = datetime.now().strftime("%d de %B de %Y")
    entrada = {
        "id":              nota.get("id", ""),
        "titulo":          nota.get("titulo", ""),
        "bajada":          nota.get("bajada", ""),
        "cuerpo":          nota.get("cuerpo", ""),
        "tag":             nota.get("tag", "💼 Economía"),
        "categoria":       nota.get("categoria", "economia"),
        "fuente":          nota.get("fuente", "GLOBALpatagonia"),
        "autor":           "Redacción GLOBALpatagonia",
        "pais":            nota.get("pais", "argentina"),
        "imagen":          nota.get("imagen", ""),
        "imagen_keywords": nota.get("imagen_keywords", ""),
        "url_original":    nota.get("url_original", ""),
        "meta":            f"Hoy · GLOBALpatagonia",
        "excluir_feed":    True,
    }

    nuevo = [entrada] + actual[:5]   # max 6
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(nuevo, f, ensure_ascii=False, indent=2)
    print(f"  Negocios rotado: [{nota.get('id')}] '{nota.get('titulo','')[:55]}…'")


def rotar_cultura(nota):
    """
    Domingos: agrega la nota fresca de Claude al frente de cultura.json.
    Mantiene máximo 6: hasta 3 rotativos al frente + permanentes al final (nunca se borran).
    """
    if not nota:
        return

    ruta = os.path.join(os.path.dirname(__file__), "cultura.json")
    try:
        with open(ruta, encoding="utf-8") as f:
            cultura_actual = json.load(f)
    except Exception:
        cultura_actual = []

    permanentes  = [n for n in cultura_actual if n.get("permanente")]
    rotativos    = [n for n in cultura_actual if not n.get("permanente")]

    max_rotativos = max(1, 6 - len(permanentes))   # cuántos slots quedan para rotativos

    entrada = {
        "id":        nota["id"],
        "titulo":    nota["titulo"],
        "bajada":    nota.get("bajada", ""),
        "imagen":    nota.get("imagen", ""),
        "tag":       nota.get("tag", "🎭 Cultura"),
        "categoria": nota.get("categoria", "cultura"),
        "meta":      nota.get("meta", ""),
        "pais":      nota.get("pais", "argentina"),
    }

    nuevos_rotativos = [entrada] + rotativos[:max_rotativos - 1]
    cultura_nuevo = nuevos_rotativos + permanentes
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(cultura_nuevo, f, ensure_ascii=False, indent=2)
    print(f"  Cultura rotada (domingo): [{nota['id']}] '{nota['titulo'][:60]}…'")


def rotar_turismo(nota):
    """
    Domingos: agrega la nota fresca de Claude al frente de turismo.json.
    Mantiene máximo 7 (1 principal + 2 secundarias + 4 fichas inferiores).
    """
    if not nota:
        return

    ruta = os.path.join(os.path.dirname(__file__), "turismo.json")
    try:
        with open(ruta, encoding="utf-8") as f:
            turismo_actual = json.load(f)
    except Exception:
        turismo_actual = []

    entrada = {
        "id":           nota["id"],
        "badge":        "TURISMO",
        "titulo":       nota["titulo"],
        "bajada":       nota.get("bajada", ""),
        "imagen":       nota.get("imagen", ""),
        "meta":         nota.get("meta", ""),
        "url_original": nota.get("url_original", ""),
    }

    turismo_nuevo = [entrada] + turismo_actual[:6]   # max 7
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(turismo_nuevo, f, ensure_ascii=False, indent=2)
    print(f"  Turismo rotado (domingo): [{nota['id']}] '{nota['titulo'][:60]}…'")


# ══════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════

def _purgar_tarjetas_ig(dias=0):
    """Red de seguridad: borra tarjetas de Instagram (fotos/**/AAAAMMDD-…_ig.jpg/.webp) de días anteriores
    que hayan quedado (p. ej. la copia .webp que agrega Optimizar Imágenes). El borrado normal lo hace el
    workflow apenas se publica en Instagram.
    Son de un solo uso: Instagram guarda su copia al publicar. Acumuladas (~210 MB en 4 meses)
    hacían que el deploy de GitHub Pages pasara los 10 min y fallara (11/12/2026, aprobado por Marto).
    El commit del run usa `git add fotos/`, que también registra los borrados."""
    import glob as _glob
    from datetime import timedelta
    corte = (datetime.now() - timedelta(days=dias)).strftime("%Y%m%d")
    fotos_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fotos")
    borradas = 0
    for ruta in _glob.glob(os.path.join(fotos_dir, "**", "*_ig.*"), recursive=True):
        nombre = os.path.basename(ruta)
        if not re.match(r"^\d{8}-", nombre) or not re.search(r"_ig\.(jpe?g|webp)$", nombre):
            continue
        if nombre[:8] < corte:
            try:
                os.remove(ruta)
                borradas += 1
            except OSError:
                pass
    if borradas:
        print(f"  Tarjetas IG viejas borradas: {borradas}")


def main():
    _purgar_tarjetas_ig()
    # 1. Cargar historial y noticias previas (para rotación)
    historial     = cargar_historial()
    noticias_prev = cargar_noticias_previas()

    prev_tapa        = noticias_prev.get("tapa")
    prev_secundarias = noticias_prev.get("secundarias", [])
    prev_noticias    = noticias_prev.get("noticias", [])

    es_domingo = datetime.now().weekday() == 6
    print(f"\n  Historial actual: {len(historial)} artículos")
    if es_domingo:
        print("  Hoy es domingo — se actualizan Cultura y Turismo")

    # 2. Obtener noticias crudas de RSS
    noticias_crudas = fetch_noticias_crudas()

    # 3. Claude elige y reescribe notas FRESCAS del RSS para cada sección
    resultado = reescribir_con_claude(noticias_crudas, historial, es_domingo=es_domingo)
    if not resultado:
        print("\n  ✗ No se generaron artículos nuevos.\n")
        sys.exit(1)

    tapa        = resultado.get("tapa", {})
    secundarias = resultado.get("secundarias", [])[:2]
    deportes    = resultado.get("deportes")
    negocios    = resultado.get("negocios")
    cultura     = resultado.get("cultura") if es_domingo else None
    turismo     = resultado.get("turismo") if es_domingo else None
    ticker      = resultado.get("ticker", [])

    # ══ Verificar duplicados temáticos contra historial reciente ══
    ids_portada = set()
    for n in [tapa] + secundarias:
        if n and n.get("id"):
            ids_portada.add(n.get("id"))

    for nombre, nota in [("Tapa", tapa)] + [(f"Secundaria {i+1}", s) for i, s in enumerate(secundarias)]:
        if not nota or not nota.get("titulo"):
            continue
        dup = verificar_duplicado_tematico(nota, historial)
        if dup:
            dup_id, sim = dup[1], dup[2]
            print(f"\n  ⚠ DUPLICADO TEMÁTICO: {nombre}")
            print(f"     \"{nota['titulo'][:80]}...\"")
            print(f"     Similitud {sim:.0%} con: {dup_id}")
            print(f"     Misma fuente: {nota.get('fuente')}")

            reemplazo = buscar_reemplazo_en_historial(historial, ids_portada)
            if reemplazo:
                print(f"     → Reemplazando con: {reemplazo['titulo'][:80]}...")
                for k in ('titulo', 'bajada', 'cuerpo', 'tag', 'categoria', 'fuente',
                          'url_original', 'pais', 'imagen', 'imagen_keywords', 'meta', 'galeria'):
                    if k in reemplazo:
                        nota[k] = reemplazo[k]
                nota['id'] = reemplazo['id']
                nota['_reemplazo_por_dup'] = True
                ids_portada.add(reemplazo['id'])
            else:
                print(f"     ⚠ Sin reemplazo disponible — se mantiene (revisar manualmente)")

    # Notas de sección (deportes/negocios/cultura/turismo): mismo control contra el
    # historial Y contra la portada de hoy (antes solo se revisaban tapa+secundarias,
    # y una nota de sección podía repetir el tema de una de portada el mismo día).
    _hoy_tmp = datetime.now().strftime('%Y%m%d')
    _portada_hoy = [{"id": f"{_hoy_tmp}-portada-{i}", "titulo": n.get("titulo"), "fuente": n.get("fuente")}
                    for i, n in enumerate([tapa] + secundarias) if n and n.get("titulo")]
    _secciones = {"deportes": deportes, "negocios": negocios, "cultura": cultura, "turismo": turismo}
    # Misma URL de origen = misma noticia. Pasó 17 veces: la misma nota publicada en
    # portada y en Economía/Deportes el mismo día con títulos distintos.
    _urls_usadas = {_normalizar_url(n.get("url_original", "")) for n in [tapa] + secundarias if n}
    _urls_usadas |= urls_ya_publicadas(historial)
    _urls_usadas.discard("")
    for _nombre, _nota in _secciones.items():
        if not _nota or not _nota.get("titulo"):
            continue
        _u = _normalizar_url(_nota.get("url_original", ""))
        if _u and _u in _urls_usadas:
            print(f"\n  ⚠ DUPLICADO POR URL en sección {_nombre}: \"{_nota['titulo'][:70]}\" "
                  f"(misma fuente que otra nota de hoy o ya publicada) → se omite")
            _secciones[_nombre] = None
            continue
        if _u:
            _urls_usadas.add(_u)
        _dup = verificar_duplicado_tematico(_nota, _portada_hoy + list(historial))
        if _dup:
            print(f"\n  ⚠ DUPLICADO TEMÁTICO en sección {_nombre}: \"{_nota['titulo'][:70]}\" "
                  f"(similitud {_dup[2]:.0%} con {_dup[1]}) → se omite")
            _secciones[_nombre] = None
    deportes, negocios, cultura, turismo = (_secciones["deportes"], _secciones["negocios"],
                                            _secciones["cultura"], _secciones["turismo"])

    # Slugificar IDs de notas auto-generadas
    hoy_slug = datetime.now().strftime('%Y%m%d')
    _slug_sufijos = {'tapa': 'tapa', 'sec1': 'sec1', 'sec2': 'sec2',
                     'dep': 'dep', 'neg': 'neg', 'cul': 'cul', 'tur': 'tur'}
    for sufijo, nota in [('tapa', tapa), ('dep', deportes), ('neg', negocios),
                         ('cul', cultura), ('tur', turismo)]:
        if nota and nota.get('titulo') and not nota.get('_reemplazo_por_dup'):
            nota['id'] = f"{hoy_slug}-{slugify(nota['titulo'])}-{sufijo}"
    for i, nota in enumerate(secundarias, 1):
        if nota and nota.get('titulo') and not nota.get('_reemplazo_por_dup'):
            nota['id'] = f"{hoy_slug}-{slugify(nota['titulo'])}-sec{i}"

    # Normalizar tag: "Medio Ambiente" → "Ambiente"
    for nota in [tapa, deportes, negocios, cultura, turismo] + secundarias:
        if nota and nota.get("tag"):
            import re
            nota["tag"] = re.sub(r"medio ambiente", "Ambiente", nota["tag"], flags=re.IGNORECASE)

    # 4. Resolver imágenes para todas las notas frescas
    notas_con_imagen = [tapa] + secundarias
    for n in [deportes, negocios, cultura, turismo]:
        if n:
            notas_con_imagen.append(n)

    fotos_propias = fotos_propias_disponibles()
    if fotos_propias:
        print(f"\n  Fotos propias en biblioteca: {len(fotos_propias)}")
    print("\n  Resolviendo imágenes...")
    fotos_usadas = set()
    for nota in notas_con_imagen:
        nota["imagen"] = resolver_imagen(nota, fotos_propias, fotos_usadas)
        if "meta" not in nota:
            nota["meta"] = f"Hoy · {nota.get('fuente','GLOBALpatagonia')}"

    # 4b. Descargar galerías internas
    print("\n  Descargando galerías...")
    for nota in notas_con_imagen:
        url = nota.get("url_original", "")
        if url and url.startswith("http"):
            galeria = [g for g in extraer_galeria_articulo(url, nota["id"]) if _revisar_archivo(g, nota)]
            if galeria:
                nota["galeria"] = galeria
                print(f"    [{nota['id']}] galería: {len(galeria)} foto(s)")

    # 5. Agregar al historial: tapa + secundarias + notas de sección (con cuerpo)
    # Las notas de reemplazo (_reemplazo_por_dup) ya están en historial, no se duplican
    extras = []
    for nota_sec in [deportes, negocios, cultura, turismo]:
        if nota_sec and nota_sec.get("cuerpo"):
            nota_sec["excluir_feed"] = True
            extras.append(nota_sec)
    nuevas = [n for n in [tapa] + secundarias + extras if not n.get('_reemplazo_por_dup')]
    for n in [tapa] + secundarias + extras:
        n.pop('_reemplazo_por_dup', None)
    historial = nuevas + historial
    guardar_historial(historial)
    _persistir_urls_nuevas(nuevas)
    print(f"\n  Artículos nuevos en historial: {len(nuevas)}")

    # 6. Rotaciones — cada sección recibe su nota fresca de Claude
    rotar_deportes(deportes)
    rotar_negocios(negocios) if negocios else print("  Negocios: sin nota de economía hoy.")
    rotar_cultura(cultura)   # solo si es_domingo y cultura no es None
    rotar_turismo(turismo)   # solo si es_domingo y turismo no es None

    # 7. Construir noticias.json con rotación de tapa
    datos = construir_noticias_json(
        tapa, secundarias,
        prev_tapa, prev_secundarias, prev_noticias,
        ticker
    )

    # 7b. Verificar que todas las notas en feed tienen imagen existente
    fotos_usadas_final = set()
    for art in [datos["tapa"]] + datos["secundarias"] + datos["noticias"]:
        img = art.get("imagen", "")
        if not img or not os.path.exists(img):
            fb = _foto_fallback(fotos_usadas_final)
            if fb:
                print(f"  ⚠ Sin foto: [{art.get('id')}] → fallback {fb}")
                art["imagen"] = fb
        else:
            fotos_usadas_final.add(img)

    guardar_json(datos)
    print(f"  Feed: tapa + {len(datos['secundarias'])} sec + {len(datos['noticias'])} noticias semana")

    # 7c. Inyectar tapa+noticias en index.html para eliminar LCP dependiente de JS
    print(f"\n  Inyectando tapa en index.html...")
    inyectar_tapa_en_index(datos)
    sincronizar_fb_pages()

    # 8. Agenda
    print(f"\n  Actualizando agenda...")
    actualizar_agenda(noticias_crudas)

    # 9. Publicar en Telegram, Facebook e Instagram
    # Las 3 notas de tapa van a todas las redes
    notas_tapa_redes = [n for n in [tapa] + secundarias if n]

    # Generar imágenes con overlay de texto para Instagram (tapa + secciones + informes)
    print(f"\n  Generando imágenes para Instagram...")
    _base_dir = os.path.dirname(__file__)
    for _nota_ig in notas_tapa_redes:
        _img_local = os.path.join(_base_dir, _nota_ig.get("imagen", ""))
        if os.path.exists(_img_local):
            _generar_imagen_ig(_img_local, _nota_ig.get("titulo", ""), _nota_ig.get("tag", ""), nota_id=_nota_ig.get("id", ""))
    # Secciones: la nota que publica solo_instagram() es la PRIMERA de cada archivo (puede ser una manual,
    # p. ej. una guía destacada en turismo.json), no necesariamente la automática de hoy → leerla del disco
    # (fix 11/12/2026: la guía de ballenas se salteaba en IG todos los días por no tener tarjeta)
    _secs_disco = []
    for _arch, _ext in (("deportes_feed.json", lambda d: d.get("principal") if isinstance(d, dict) else None),
                        ("negocios.json", lambda d: d[0] if isinstance(d, list) and d else None),
                        ("cultura.json",  lambda d: d[0] if isinstance(d, list) and d else None),
                        ("turismo.json",  lambda d: d[0] if isinstance(d, list) and d else None)):
        try:
            with open(os.path.join(_base_dir, _arch), encoding="utf-8") as _fs:
                _n = _ext(json.load(_fs))
            if _n:
                _secs_disco.append(_n)
        except Exception:
            pass
    _ids_vistos = set()
    for _nota_sec_ig in [n for n in [deportes, negocios, cultura, turismo] + _secs_disco if n]:
        if _nota_sec_ig.get("id") in _ids_vistos:
            continue
        _ids_vistos.add(_nota_sec_ig.get("id"))
        _img_sec_ig = os.path.join(_base_dir, _nota_sec_ig.get("imagen", ""))
        if os.path.exists(_img_sec_ig):
            _generar_imagen_ig(_img_sec_ig, _nota_sec_ig.get("titulo", ""), _nota_sec_ig.get("tag", ""), nota_id=_nota_sec_ig.get("id", ""))
    try:
        with open(os.path.join(_base_dir, "propios.json"), encoding="utf-8") as _fp:
            _propios_ig = json.load(_fp)
        if _propios_ig:
            _p0 = _propios_ig[0]
            _img_p = os.path.join(_base_dir, _p0.get("imagen", ""))
            if os.path.exists(_img_p):
                _generar_imagen_ig(_img_p, _p0.get("titulo", ""), _p0.get("tag", "📋 Informe"), nota_id=_p0.get("id", ""))
    except Exception:
        pass

    # Generar páginas estáticas ANTES de publicar en redes y newsletter.
    # Cobertura COMPLETA: además de la selección del día, recorre el historial y
    # todos los feeds de sección. Así CUALQUIER nota manual cargada en cualquier
    # parte (tapa, turismo, deportes, negocios, cultura, guías, informes) recibe
    # su página estática indexable con SEO completo, sin intervención manual.
    # generar_paginas_og NUNCA sobreescribe páginas existentes → solo crea las que
    # faltan. historial.json va primero porque guarda el cuerpo completo.
    print(f"\n  Generando páginas estáticas...")
    _notas_og = [tapa] + secundarias + [n for n in [deportes, negocios, cultura, turismo] if n]
    for _fuente in ("historial.json", "propios.json", "propios_historial.json",
                    "historias.json", "noticias.json", "turismo.json",
                    "deportes_feed.json", "negocios.json", "cultura.json", "guias.json"):
        _notas_og += _notas_de_fuente(os.path.join(os.path.dirname(__file__), _fuente))
    _notas_og_filtradas = [n for n in _notas_og if isinstance(n, dict) and n.get("id")]
    generar_paginas_og(_notas_og_filtradas)

    print(f"\n  Publicando en Telegram...")
    for nota in notas_tapa_redes:
        publicar_telegram(nota)
    publicar_telegram_informe_nuevo()

    # Facebook (tapa + 1ª secundaria) se publica DESPUÉS del push, en el paso
    # --solo-facebook del workflow: la tarjeta de link necesita la nota online.
    # Acá solo sale el informe nuevo (si su página ya está online va como tarjeta;
    # si no, como foto).
    print(f"\n  Publicando informe en Facebook (si hay nuevo)...")
    publicar_facebook_informe_nuevo()

    print(f"\n  Enviando newsletter...")
    enviar_newsletter()

    # Instagram solo se publica en --solo-instagram (después del push, cuando las imágenes están en Pages)

    # 9b. Publicar secciones automáticas (deportes / negocios / turismo / cultura)
    _sec_state_path = os.path.join(_base_dir, "telegram_state.json")
    try:
        with open(_sec_state_path, encoding="utf-8") as _f:
            _sec_state = json.load(_f)
    except Exception:
        _sec_state = {}

    _secciones_hoy = [
        (deportes, "deportes"),
        (negocios, "negocios"),
        (cultura,  "cultura"),
        (turismo,  "turismo"),
    ]
    for _ns, _clave in _secciones_hoy:
        if not _ns:
            continue
        _ns_id = _ns.get("id", "")
        if not _ns_id:
            continue
        if _sec_state.get(f"ultimo_{_clave}_telegram") != _ns_id:
            print(f"\n  Publicando {_clave} en Telegram...")
            publicar_telegram(_ns)
            _sec_state[f"ultimo_{_clave}_telegram"] = _ns_id
        # Facebook ya no publica secciones (23/11/2026): se bajó a 2-3 posteos/día
        # (tapa + 1ª secundaria + informe nuevo) para no cansar al seguidor.

    with open(_sec_state_path, "w", encoding="utf-8") as _f:
        json.dump(_sec_state, _f, ensure_ascii=False, indent=2)

    # 9c. Publicar notas manuales nuevas (cualquier nota con "postear_redes": true no posteada aún)
    publicar_notas_manuales_nuevas()

    print(f"\n  Actualizando índice de búsqueda...")
    actualizar_search_index()

    # _notas_og_filtradas ya fue generado antes de publicar en redes

    print(f"\n  Actualizando archivo estático en index.html...")
    actualizar_archivo_en_index(_notas_og_filtradas)

    print(f"\n  Generando páginas de temas...")
    generar_paginas_temas(_notas_og_filtradas)

    print(f"\n  Generando feed RSS...")
    generar_feed_rss()

    print(f"\n  Actualizando sitemap...")
    actualizar_sitemap()

    # El news sitemap lo genera el paso `generar_sitemap_news.py` del workflow,
    # que escribe sitemap-news.xml — el nombre que referencian robots.txt y Google.
    # Antes generar_news_sitemap() escribía aquí news-sitemap.xml (nombre huérfano
    # que nadie referenciaba): doble generador → fuente recurrente de inconsistencias.

    print(f"\n  ✓ Listo — {fecha_display()}")
    print(f"{'='*55}\n")


# ══════════════════════════════════════════════════════════
#  PÁGINAS ESTÁTICAS PARA SEO (contenido completo, sin JS)
# ══════════════════════════════════════════════════════════

def _reescribir_rutas_fotos(html):
    """En páginas estáticas (notas/), las rutas relativas 'fotos/' deben ser
    '../fotos/' (la página vive un nivel abajo). Reescribe src/href/url() que
    apunten a 'fotos/' sin tocar las absolutas (http) ni las que ya tienen '../'."""
    return re.sub(r'((?:src|href)=["\']|url\(["\']?)fotos/', r'\1../fotos/', html)


def _render_cuerpo_html(cuerpo):
    """Convierte cuerpo de nota a HTML. Bloques que empiezan con '<' van como raw HTML."""
    import html as htmllib
    if not cuerpo:
        return ""
    if cuerpo.strip().startswith("<"):
        return _reescribir_rutas_fotos(cuerpo)
    out = []
    for bloque in cuerpo.split("\n\n"):
        bloque = bloque.strip()
        if not bloque:
            continue
        if bloque.startswith("<"):
            out.append(bloque)
        elif bloque.startswith("## "):
            out.append(f"<h3>{htmllib.escape(bloque[3:])}</h3>")
        elif re.search(r"<[a-zA-Z]", bloque):
            out.append(f"<p>{bloque}</p>")
        else:
            out.append(f"<p>{htmllib.escape(bloque)}</p>")
    return _reescribir_rutas_fotos("\n".join(out))


# ── "También te puede interesar" (sección de notas relacionadas) ──
# Misma lógica/estilos que agregar_relacionadas.py, pero integrada al flujo
# diario para que TODA nota nueva nazca con la sección sin correr nada a mano.

_RELACIONADAS_CSS = (
    ".relacionadas{margin-top:48px;padding-top:24px;border-top:2px solid #e0ddd8;}"
    ".relacionadas-titulo{font-size:11px;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#5a6070;margin-bottom:20px;}"
    ".relacionadas-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;}"
    ".rel-card{cursor:pointer;border-radius:4px;overflow:hidden;background:white;transition:transform 0.2s;text-decoration:none;color:inherit;display:block;}"
    ".rel-card:hover{transform:translateY(-2px);}"
    ".rel-img{width:100%;height:100px;object-fit:cover;display:block;background:linear-gradient(160deg,#0e1a26,#1c2d3d);}"
    ".rel-body{padding:10px 12px 12px;}"
    ".rel-tag{font-size:9px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#3a7a5a;margin-bottom:4px;}"
    ".rel-titulo{font-size:13px;font-weight:600;line-height:1.35;color:#252830;}"
    "@media(max-width:600px){.relacionadas-grid{grid-template-columns:1fr 1fr;}}"
    "@media(max-width:480px){.relacionadas-grid{grid-template-columns:1fr;}}"
)


def _rel_norm_tag(tag):
    """Limpia emoji/puntos y devuelve solo el texto de la etiqueta."""
    if not tag:
        return "Patagonia"
    m = re.search(r'[A-Za-záéíóúüñÁÉÍÓÚÜÑ\d]', tag)
    if not m:
        return "Patagonia"
    result = tag[m.start():].strip().rstrip('·').strip()
    return result or "Patagonia"


def _rel_abs_img(imagen):
    if not imagen:
        return ""
    if imagen.startswith("http"):
        return imagen
    return "https://globalpatagonia.org/" + imagen


def _build_rel_pool(notas):
    """Pool {id: {id, titulo, tag, imagen}} a partir de la lista de notas."""
    pool = {}
    for n in notas:
        if not isinstance(n, dict):
            continue
        nid = n.get("id")
        if not nid:
            continue
        pool[nid] = {
            "id": nid,
            "titulo": n.get("titulo", ""),
            "tag": n.get("tag", ""),
            "imagen": _rel_abs_img(n.get("imagen", "")),
        }
    return pool


_REL_LANG_SUFIJOS = ("-en", "-pt", "-zh")


def _rel_base_lang(nid):
    """Devuelve (id_base, lang) — lang None si la nota es la versión ES/base."""
    for s in _REL_LANG_SUFIJOS:
        if nid.endswith(s):
            return nid[: -len(s)], s[1:]
    return nid, None


def _pick_related(nid, nota_tag, pool, n=3):
    """Selecciona n notas: primero mismo tag, luego otras. Determinístico por id.
    Nunca ofrece variantes de idioma de la MISMA nota; en páginas ES solo
    candidatas ES, y en páginas -en/-pt/-zh prefiere notas del mismo idioma
    (si no alcanzan, completa con ES de otras notas)."""
    base, lang = _rel_base_lang(nid)
    others, es_extra = [], []
    for k, v in pool.items():
        if k == nid:
            continue
        kbase, klang = _rel_base_lang(k)
        if kbase == base:
            continue  # variante de idioma de la misma nota: jamás recomendar
        if klang == lang:
            others.append(v)
        elif lang is not None and klang is None:
            es_extra.append(v)  # fallback para páginas traducidas con poco set
    if lang is not None and len(others) < n:
        vistos = {_rel_base_lang(x["id"])[0] for x in others}
        for v in es_extra:
            vb = _rel_base_lang(v["id"])[0]
            if vb not in vistos:
                others.append(v)
                vistos.add(vb)
    rng = random.Random(nid)
    clean = _rel_norm_tag(nota_tag).lower()
    same = [x for x in others if _rel_norm_tag(x["tag"]).lower() == clean]
    diff = [x for x in others if _rel_norm_tag(x["tag"]).lower() != clean]
    rng.shuffle(same)
    rng.shuffle(diff)
    return (same + diff)[:n]


def _make_rel_html(notes):
    """HTML de la sección 'También te puede interesar' para las notas dadas."""
    import html as htmllib
    if not notes:
        return ""
    cards = ""
    for n in notes:
        titulo = htmllib.escape(str(n["titulo"] or ""), quote=True)
        if n["imagen"]:
            img = (f'<img class="rel-img" src="{htmllib.escape(n["imagen"], quote=True)}" '
                   f'alt="{titulo}" loading="lazy" decoding="async" onerror="this.style.display=\'none\'">')
        else:
            img = '<div class="rel-img"></div>'
        tag = htmllib.escape(_rel_norm_tag(n["tag"]))
        cards += (
            f'<a class="rel-card" href="/notas/{htmllib.escape(str(n["id"]), quote=True)}.html">'
            f'{img}'
            f'<div class="rel-body">'
            f'<div class="rel-tag">{tag}</div>'
            f'<div class="rel-titulo">{htmllib.escape(str(n["titulo"] or ""))}</div>'
            f'</div></a>'
        )
    return (
        '\n    <div class="relacionadas">'
        '\n      <div class="relacionadas-titulo">También te puede interesar</div>'
        f'\n      <div class="relacionadas-grid">{cards}</div>'
        '\n    </div>'
    )


# ── Bloques compartidos por las plantillas (mismos que aplica _scripts/retro_fix_notas.py) ──
# Fuentes: <link> no bloqueante en vez de @import dentro del CSS (bloqueaba el primer render).
_FUENTES_URL = "https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Inter:wght@300;400;500;600&display=swap"
_FUENTES_HEAD = (
    '<link rel="preconnect" href="https://fonts.googleapis.com"/>\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>\n'
    f'  <link rel="stylesheet" href="{_FUENTES_URL}" media="print" onload="this.media=\'all\'"/>\n'
    f'  <noscript><link rel="stylesheet" href="{_FUENTES_URL}"/></noscript>'
)

# OneSignal en notas: el SDK se carga y el aviso de suscripción aparece recién después
# de que el lector hizo scroll (no tapa el encabezado ni compite con la carga inicial).
_ONESIGNAL_NOTAS = (
    '<script>/* gp-onesignal: el SDK se carga y el aviso aparece recien despues de scroll */\n'
    '(function(){var hecho=false;function ir(){if(hecho)return;'
    'if((window.scrollY||document.documentElement.scrollTop||0)<600)return;hecho=true;'
    "window.removeEventListener('scroll',ir);"
    'window.OneSignalDeferred=window.OneSignalDeferred||[];'
    'OneSignalDeferred.push(async function(OneSignal){'
    'await OneSignal.init({appId:"d351217a-5fe8-4af2-bb35-fffdafb5e30f"});'
    'try{if(OneSignal.Notifications.isPushSupported()&&!OneSignal.Notifications.permission)'
    'OneSignal.Slidedown.promptPush();}catch(e){}});'
    "var s=document.createElement('script');"
    "s.src='https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js';s.defer=true;"
    "document.head.appendChild(s);}"
    "window.addEventListener('scroll',ir,{passive:true});})();</script>"
)


def _dimensiones_imagen(imagen):
    """(ancho, alto) reales de una imagen local; (1200, 630) si es externa o no se puede leer."""
    try:
        if imagen and not str(imagen).startswith("http"):
            from PIL import Image
            with Image.open(os.path.join(os.path.dirname(__file__), imagen)) as im:
                return im.size
    except Exception:
        pass
    return (1200, 630)


def _limpiar_etiqueta(txt):
    """Etiqueta para metadatos (keywords, article:section): sin emojis, banderas ni adornos '·'.
    El texto visible de la nota no pasa por acá."""
    t = unicodedata.normalize("NFC", str(txt or ""))
    t = "".join(c for c in t if c != "·" and unicodedata.category(c) not in ("So", "Sk", "Cf", "Mn", "Me", "Cs", "Co"))
    return re.sub(r"\s+", " ", t).strip(" ,-")


def _fecha_iso_completa(fecha_dia):
    """'2026-11-15' → '2026-11-15T06:00:00-03:00' (hora de Argentina). Si la fecha es hoy, usa la hora real."""
    from datetime import timezone, timedelta
    ahora = datetime.now(timezone(timedelta(hours=-3)))
    hora = ahora.strftime("%H:%M:%S") if ahora.strftime("%Y-%m-%d") == fecha_dia else "06:00:00"
    return f"{fecha_dia}T{hora}-03:00"


# Páginas fijas de la raíz que llevan fb:pages. El valor sale SIEMPRE del secret
# FACEBOOK_PAGE_ID (igual que en las notas): no se escribe a mano en el HTML.
_RE_FB_PAGES = re.compile(r'<meta\s+property="fb:pages"\s+content="[^"]*"\s*/?>|<!-- FB-PAGES-META -->')

def sincronizar_fb_pages():
    """Pone el fb:pages del secret en la home y en las páginas de servicio."""
    import glob as _glob
    fb_id = os.environ.get("FACEBOOK_PAGE_ID", "").strip()
    if not fb_id:
        return
    base = os.path.dirname(os.path.abspath(__file__))
    meta = f'<meta property="fb:pages" content="{fb_id}"/>'
    paginas = (["index.html", "clima.html", "mareas.html", "cotizaciones.html", "conectividad.html"]
               + sorted(os.path.basename(x) for x in _glob.glob(os.path.join(base, "clima-*.html"))))
    for nombre in paginas:
        ruta = os.path.join(base, nombre)
        if not os.path.isfile(ruta):
            continue
        with open(ruta, encoding="utf-8") as f:
            orig = f.read()
        nuevo = _RE_FB_PAGES.sub(meta, orig, count=1)
        if nuevo != orig:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(nuevo)
            print(f"  fb:pages actualizado en {nombre}")


# Área táctil de 44px en los enlaces chicos de la nota, sin cambiar su aspecto
# (mismo bloque que agrega _scripts/retro_fix_notas.py a las notas existentes).
_TAP_CSS = ('<style>/* gp-tap: area tactil de 44px sin cambiar el aspecto */'
            '.volver,a.nota-tag,.lang-switcher a,.btn-c,.nota-fuente a{position:relative}'
            '.volver::after,a.nota-tag::after,.nota-fuente a::after{content:"";position:absolute;inset:-12px -4px}'
            '.lang-switcher a::after,.btn-c::after{content:"";position:absolute;inset:-9px -4px}</style>')


def generar_paginas_og(notas):
    """Genera notas/[id].html con contenido completo — indexable por Google sin JS."""
    import html as htmllib
    import json as _json

    base = os.path.dirname(__file__)
    notas_dir = os.path.join(base, "notas")
    os.makedirs(notas_dir, exist_ok=True)

    # Pool para "También te puede interesar" — la lista que llega ya es la unión
    # de todas las fuentes (historial, secciones, informes…), igual que el pool
    # que arma agregar_relacionadas.py.
    rel_pool = _build_rel_pool(notas)

    generadas = 0
    for nota in notas:
        nid = nota.get("id", "")
        if not nid:
            continue

        titulo    = nota.get("titulo", "GLOBALpatagonia")
        bajada    = nota.get("bajada", "")
        cuerpo    = nota.get("cuerpo", "")
        tag       = nota.get("tag", "")
        fuente    = nota.get("fuente", "GLOBALpatagonia")
        fecha_raw = nota.get("fecha", nota.get("meta", ""))
        pais      = nota.get("pais", "")
        imagen    = nota.get("imagen", "")
        imagen_abs = (imagen if imagen and imagen.startswith("http") else
                      f"https://globalpatagonia.org/{imagen}" if imagen else
                      "https://globalpatagonia.org/fotos/torres-del-paine.webp")
        static_url = f"https://globalpatagonia.org/notas/{nid}.html"
        interactive_url = f"https://globalpatagonia.org/nota.html?id={nid}"

        def e(s): return htmllib.escape(str(s or ""))
        def ea(s): return htmllib.escape(str(s or ""), quote=True)

        # Fecha ISO para JSON-LD
        fecha_iso = datetime.now().strftime("%Y-%m-%d")
        if fecha_raw:
            m = re.match(r"(\d{4}-\d{2}-\d{2})", str(fecha_raw))
            if m:
                fecha_iso = m.group(1)
        fecha_iso = _fecha_iso_completa(fecha_iso)
        tag_meta = _limpiar_etiqueta(tag)
        _kw = []
        for _k in ("patagonia", _limpiar_etiqueta({"argentina": "argentina", "chile": "chile",
                   "ambos": "argentina, chile", "malvinas": "malvinas"}.get(pais, "")), tag_meta):
            for _p in _k.split(","):
                _p = _p.strip()
                if _p and _p.lower() not in [x.lower() for x in _kw]:
                    _kw.append(_p)
        _ogw, _ogh = _dimensiones_imagen(imagen)

        pais_label = {"argentina": "🇦🇷 Argentina", "chile": "🇨🇱 Chile",
                      "ambos": "🇦🇷🇨🇱 Argentina · Chile", "malvinas": "🇦🇷 Malvinas"}.get(pais, "🌎 Patagonia")

        hreflang_tags = ""
        if nota.get("titulo_en"):
            en_url = f"https://globalpatagonia.org/notas/{nid}-en.html"
            hreflang_tags += f'<link rel="alternate" hreflang="en" href="{ea(en_url)}"/>\n  '
        if nota.get("titulo_pt"):
            pt_url = f"https://globalpatagonia.org/notas/{nid}-pt.html"
            hreflang_tags += f'<link rel="alternate" hreflang="pt" href="{ea(pt_url)}"/>\n  '
        if nota.get("titulo_zh"):
            zh_url = f"https://globalpatagonia.org/notas/{nid}-zh.html"
            hreflang_tags += f'<link rel="alternate" hreflang="zh-Hans" href="{ea(zh_url)}"/>\n  '
        if hreflang_tags:
            hreflang_tags = (f'<link rel="alternate" hreflang="es" href="{ea(static_url)}"/>\n  '
                             + hreflang_tags)
            hreflang_tags += f'<link rel="alternate" hreflang="x-default" href="{ea(static_url)}"/>\n  '

        autor     = nota.get("autor", "")
        propio    = nota.get("propio", False)
        # Firma Martineau → author Person con URL a la página de autor (E-E-A-T:
        # Google asocia todas las notas firmadas a una misma entidad-autor).
        firma_martineau = bool(propio and autor and "Martineau" in autor)

        jsonld = _json.dumps({
            "@context": "https://schema.org",
            "@type": "NewsArticle",
            "headline": titulo,
            "description": bajada,
            "image": imagen_abs,
            "datePublished": fecha_iso,
            "dateModified": fecha_iso,
            "url": static_url,
            "inLanguage": "es",
            "keywords": ", ".join(_kw),
            "publisher": {
                "@type": "NewsMediaOrganization",
                "name": "GLOBALpatagonia",
                "url": "https://globalpatagonia.org/",
                "logo": {"@type": "ImageObject", "url": "https://globalpatagonia.org/icon-512.png",
                         "width": 512, "height": 512}
            },
            "author": ({"@type": "Person", "name": autor,
                        "url": "https://globalpatagonia.org/autor-j-martineau.html"}
                       if firma_martineau
                       else {"@type": "Organization", "name": fuente or "GLOBALpatagonia"}),
            "isPartOf": {"@type": "CreativeWork", "name": "GLOBALpatagonia"}
        }, ensure_ascii=False, indent=2)

        # Enlace al hub de su tema (nota → categoría). De-orfaniza las páginas
        # temas/ y le da a Google una ruta de rastreo nota→hub→otras notas.
        _cat0 = str(nota.get("categoria", "")).split("|")[0].strip()
        _tema_slug = _slug_categoria(_cat0) if _cat0 else ""
        # Solo enlazar si el hub existe en disco (un tema con <2 notas no tiene
        # página → evita 404). generar_paginas_temas corre en cada run y crea/
        # actualiza las páginas; las de runs previos ya están commiteadas.
        tema_link = (f"../temas/{_tema_slug}.html"
                     if _tema_slug in _TEMA_LABELS
                     and os.path.isfile(os.path.join(notas_dir, "..", "temas", f"{_tema_slug}.html"))
                     else "")

        cuerpo_html = _render_cuerpo_html(cuerpo)

        # "También te puede interesar" — 3 notas (mismo tag primero)
        relacionadas_html = _make_rel_html(_pick_related(nid, tag, rel_pool, n=3))

        # SEO #1 — imagen principal como <img> real (indexable por Google Imágenes
        # y Discover; alt = título; carga prioritaria para mejorar LCP).
        # width/height = tamaño REAL del archivo (reserva el espacio exacto → sin salto de layout).
        _iw, _ih = _dimensiones_imagen(imagen)
        imagen_block = (f'<img class="nota-imagen" src="{ea(imagen_abs)}" alt="{ea(titulo)}" '
                        f'width="{_iw}" height="{_ih}" fetchpriority="high" decoding="async"/>'
                        if imagen else '<div class="nota-imagen-placeholder"></div>')
        if imagen and imagen.endswith("-ia.webp"):   # transparencia: foto generada con IA (paso 5)
            imagen_block += ('<p style="margin:-24px 0 28px;font-size:12px;color:#5a6070;font-style:italic;">'
                             'Imagen ilustrativa generada con IA.</p>')

        # SEO #2 — meta description recortada a ~155 chars en corte limpio de palabra
        # (la bajada completa sigue intacta en el cuerpo de la nota).
        _bajada = (bajada or "").strip()
        if len(_bajada) > 155:
            meta_desc = _bajada[:155].rsplit(" ", 1)[0].rstrip(" ,.;:—-") + "…"
        else:
            meta_desc = _bajada

        # SEO #3 — el <title> nunca debe pasar de ~60 chars (Google lo corta).
        # Se agrega el sufijo de marca SOLO si el total sigue entrando en 60;
        # si no, va el título solo. (El sufijo " — GLOBALpatagonia" son 18 chars,
        # así que el umbral real es título ≤ 42. Antes el umbral ">52" dejaba
        # pasar títulos de 43–60 con sufijo → 61–78 chars cortados en el SERP.)
        _SUFIJO_MARCA = " — GLOBALpatagonia"
        title_tag = (f"{titulo}{_SUFIJO_MARCA}"
                     if len(titulo) + len(_SUFIJO_MARCA) <= 60 else titulo)

        # Firma en la meta de la nota. Si es Martineau, avatar + nombre enlazan
        # a la página de autor (autor-j-martineau.html).
        if firma_martineau:
            firma_html = (f'<a href="../autor-j-martineau.html" '
                          f'style="display:flex;align-items:center;gap:10px;color:inherit;text-decoration:none;">'
                          f'<img src="../fotos/PERSONAJES/avatar-j-martineau.webp" alt="{ea(autor)}" class="autor-avatar"/>'
                          f'<span>{e(autor)}</span></a>')
        elif propio and autor:
            firma_html = (f'<img src="../fotos/PERSONAJES/avatar-j-martineau.webp" '
                          f'alt="{ea(autor)}" class="autor-avatar"/><span>{e(autor)}</span>')
        elif autor:
            firma_html = f'<span>{e(autor)}</span>'
        else:
            firma_html = ''

        # Bloque de fuente al pie: los propios son producción original (no
        # llevan "elaborada con información de"), el resto atribuye al medio.
        if propio:
            fuente_html = ('<div class="nota-fuente"><strong>Informe original de GLOBALpatagonia.</strong> '
                           + (f'Por <a href="../autor-j-martineau.html" style="color:#252830;font-weight:600;">{e(autor)}</a>.'
                              if firma_martineau else '')
                           + '</div>')
        else:
            _url_fuente = str(nota.get("url_original", "") or "")
            _fuente_nombre = (f'<a href="{ea(_url_fuente)}" target="_blank" rel="noopener" '
                              f'style="color:inherit;"><strong>{e(fuente)}</strong></a>'
                              if _url_fuente.startswith("http") else f'<strong>{e(fuente)}</strong>')
            fuente_html = (f'<div class="nota-fuente"><strong>Fuente original:</strong> '
                           f'Esta nota fue elaborada con información de {_fuente_nombre}.</div>')

        html_out = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>{e(title_tag)}</title>
  <meta name="description" content="{ea(meta_desc)}"/>
  <link rel="canonical" href="{ea(static_url)}"/>
  {hreflang_tags}<meta property="og:site_name" content="GLOBALpatagonia"/>
  <meta property="og:type" content="article"/>
  <meta property="og:url" content="{ea(static_url)}"/>
  <meta property="og:title" content="{ea(titulo)} — GLOBALpatagonia"/>
  <meta property="og:description" content="{ea(bajada)}"/>
  <meta property="og:image" content="{ea(imagen_abs)}"/>
  <meta property="og:image:width" content="{_ogw}"/>
  <meta property="og:image:height" content="{_ogh}"/>
  <meta name="twitter:card" content="summary_large_image"/>
  <meta name="twitter:site" content="@GLOBALpatagonia"/>
  <meta name="twitter:title" content="{ea(titulo)} — GLOBALpatagonia"/>
  <meta name="twitter:description" content="{ea(bajada)}"/>
  <meta name="twitter:image" content="{ea(imagen_abs)}"/>
  <meta property="article:published_time" content="{ea(fecha_iso)}"/>
  <meta property="article:author" content="https://www.facebook.com/PatagoniaGLOBAL"/>
  {f'<meta property="article:section" content="{ea(tag_meta)}"/>' if tag_meta else ''}
  {f'<meta property="fb:pages" content="{ea(os.environ.get("FACEBOOK_PAGE_ID", ""))}"/>' if os.environ.get("FACEBOOK_PAGE_ID") else ''}
  <script type="application/ld+json">{jsonld}</script>
  <link rel="icon" type="image/svg+xml" href="../favicon.svg"/>
  <!-- Google Analytics -->
  <script>if(localStorage.getItem('gp_admin')==='1'){{window['ga-disable-G-5FP2F41BZG']=true;}}</script>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-5FP2F41BZG"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-5FP2F41BZG');</script>
  {_FUENTES_HEAD}
  <style>
    :root{{--verde:#1c2d3d;--azul-claro:#8ab8d4;--gris-oscuro:#252830;--gris-medio:#5a6070;--crema:#f0ede8;}}
    *{{margin:0;padding:0;box-sizing:border-box;}}
    body{{font-family:'Inter',sans-serif;background:var(--crema);color:var(--gris-oscuro);}}
    header{{background:var(--verde);}}
    .top-bar{{background:#252830;display:flex;justify-content:space-between;align-items:center;padding:6px 40px;font-size:11px;color:#aaa;}}
    .header-main{{display:flex;flex-direction:column;align-items:center;padding:20px 40px 14px;}}
    .logo-tagline{{font-size:11px;color:#8ab8d4;letter-spacing:4px;text-transform:uppercase;margin-bottom:4px;}}
    .logo-img{{height:60px;width:auto;max-width:100%;display:block;}}
    nav{{background:var(--verde);display:flex;justify-content:center;gap:0;border-top:1px solid rgba(255,255,255,0.08);}}
    nav a{{color:rgba(255,255,255,0.75);text-decoration:none;font-size:12px;font-weight:600;letter-spacing:1px;text-transform:uppercase;padding:12px 18px;border-bottom:3px solid transparent;transition:all 0.2s;}}
    nav a:hover{{color:#8ab8d4;border-bottom-color:#8ab8d4;}}
    .container{{max-width:800px;margin:0 auto;padding:0 20px;}}
    .volver{{display:inline-flex;align-items:center;gap:6px;margin:28px 0 24px;font-size:12px;font-weight:600;letter-spacing:1px;text-transform:uppercase;color:#3a5a7a;text-decoration:none;}}
    .volver:hover{{color:var(--verde);}}
    .nota-tag{{display:inline-block;background:var(--verde);color:#8ab8d4;font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;padding:4px 12px;border-radius:2px;margin-bottom:18px;}}
    a.nota-tag{{text-decoration:none;transition:background 0.2s;}}
    a.nota-tag:hover{{background:#2a4358;}}
    .nota-titulo{{font-family:'Playfair Display',serif;font-size:clamp(28px,5vw,48px);font-weight:900;line-height:1.15;color:var(--gris-oscuro);margin-bottom:20px;letter-spacing:-0.5px;}}
    .nota-bajada{{font-size:19px;font-weight:400;color:var(--gris-medio);line-height:1.65;margin-bottom:24px;border-left:4px solid #8ab8d4;padding-left:18px;font-style:italic;}}
    .nota-meta{{font-size:11px;color:#aaa;letter-spacing:1px;text-transform:uppercase;margin-bottom:28px;display:flex;align-items:center;gap:16px;flex-wrap:wrap;padding-bottom:16px;border-bottom:1px solid #e0ddd8;}}
    .nota-fuente{{margin-top:40px;padding:16px 20px;background:white;border-radius:4px;border-left:3px solid #5a6070;font-size:12px;color:#5a6070;}}
    .nota-fuente strong{{color:#252830;}}
    .nota-imagen-wrap{{width:100%;height:420px;background-size:cover;background-position:center;border-radius:4px;margin-bottom:32px;overflow:hidden;}}
    .nota-imagen{{width:100%;height:auto;max-height:560px;object-fit:contain;object-position:center;background:#1c2d3d;border-radius:4px;margin-bottom:32px;display:block;}}
    @media(max-width:600px){{.nota-imagen{{max-height:380px;}}}}
    .autor-avatar{{width:96px;height:96px;border-radius:50%;object-fit:cover;border:3px solid #7aadcc;vertical-align:middle;margin-right:10px;}}
    .nota-imagen-placeholder{{width:100%;height:320px;background:linear-gradient(160deg,#0e1a26 0%,#1c2d3d 45%,#4a7a9a 100%);border-radius:4px;margin-bottom:32px;}}
    .nota-cuerpo p{{font-size:17.5px;line-height:1.85;color:#2a2a2a;margin-bottom:24px;}}
    .nota-cuerpo p:first-of-type{{font-size:20px;line-height:1.8;color:#1c2d3d;font-weight:400;border-left:4px solid #7aadcc;padding-left:20px;margin-bottom:32px;}}
    .nota-cuerpo h3{{font-family:'Playfair Display',serif;font-size:clamp(20px,3vw,28px);font-weight:700;color:var(--verde);margin:48px 0 16px;padding-bottom:10px;border-bottom:3px solid var(--azul-claro);line-height:1.2;}}
    .ver-completo{{display:inline-flex;align-items:center;gap:8px;margin:32px 0;padding:12px 24px;background:var(--verde);color:white;text-decoration:none;border-radius:3px;font-size:13px;font-weight:600;letter-spacing:1px;text-transform:uppercase;}}
    .ver-completo:hover{{opacity:0.85;}}
    {_RELACIONADAS_CSS}
    .divider-footer{{height:2px;background:linear-gradient(90deg,#1c2d3d,#7aadcc,#1c2d3d);}}
    footer{{background:#1c2d3d;color:rgba(255,255,255,0.6);text-align:center;padding:32px 20px;}}
    .footer-logo{{font-family:'Playfair Display',serif;font-size:22px;font-weight:900;color:white;letter-spacing:1px;margin-bottom:6px;}}
    .footer-logo span{{color:#8ab8d4;font-weight:400;font-style:italic;}}
    .footer-copy{{font-size:11px;letter-spacing:1px;margin-top:12px;color:rgba(255,255,255,0.35);}}
    @media(max-width:600px){{.top-bar{{padding:6px 16px;}}.logo-img{{height:46px;}}nav{{flex-wrap:wrap;}}nav a{{padding:10px 10px;font-size:10px;}}}}
  </style>
{_TAP_CSS}
</head>
<body>
<header>
  <div class="top-bar">
    <span>Patagonia Argentina y Chilena</span>
    <span style="color:#8ab8d4;font-weight:600;">Sur Global, principio de todo.</span>
  </div>
  <div class="header-main">
    <div class="logo-tagline">Sur Global, principio de todo.</div>
    <a href="../" style="text-decoration:none">
      <img src="../logo-globalpatagonia.webp" alt="GLOBALpatagonia" class="logo-img" width="1440" height="321"/>
    </a>
  </div>
  <nav>
    <a href="../">Inicio</a>
    <a href="../#sec-noticias">Noticias</a>
    <a href="../#sec-deportes">Deportes &amp; Actividades</a>
    <a href="../#sec-turismo">Turismo &amp; Guías</a>
    <a href="../#sec-historia">Cultura Patagónica</a>
    <a href="../buscar.html">Buscar</a>
  </nav>
</header>

<div class="container">
  <a href="../" class="volver">← Inicio</a>
  <article>
    {f'<a class="nota-tag" href="{ea(tema_link)}">{e(tag)}</a>' if (tag and tema_link) else (f'<div class="nota-tag">{e(tag)}</div>' if tag else '')}
    <h1 class="nota-titulo">{e(titulo)}</h1>
    {f'<p class="nota-bajada">{e(bajada)}</p>' if bajada else ''}
    <div class="nota-meta">
      {firma_html}
      {f'<span>{e(pais_label)}</span>' if pais else ''}
    </div>
    {imagen_block}
    <div class="nota-cuerpo">{cuerpo_html}</div>
    {fuente_html}
    {relacionadas_html}
    <div class="compartir-bloque" id="compartir-bloque"></div>
    <a href="../" class="ver-completo">← Más noticias en GLOBALpatagonia</a>
  </article>
</div>

<div class="divider-footer"></div>
<footer>
  <div class="footer-logo"><span>global</span>PATAGONIA</div>
  <div style="font-size:11px;letter-spacing:2px;text-transform:uppercase;color:rgba(255,255,255,0.3);margin-top:4px;">Argentina · Chile · Sin fronteras</div>
  <div class="footer-copy">© 2026 GLOBALpatagonia · globalpatagonia.org</div>
</footer>
<script>
(function(){{
  var href = encodeURIComponent(window.location.href);
  var titulo = encodeURIComponent(document.title.replace(' — GLOBALpatagonia','').replace(' - GLOBALpatagonia',''));
  var mailSubject = encodeURIComponent(document.title.replace(' — GLOBALpatagonia','').replace(' - GLOBALpatagonia',''));
  var mailBody = encodeURIComponent(document.title + '\\n' + window.location.href);
  var div = document.getElementById('compartir-bloque');
  if (!div) return;
  div.innerHTML =
    '<span style="font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#7a7a7a;display:block;margin-bottom:10px;">Compartir</span>' +
    '<div style="display:flex;flex-wrap:wrap;gap:8px;">' +
    '<a style="display:inline-flex;align-items:center;padding:8px 14px;border-radius:3px;font-size:12px;font-weight:600;text-decoration:none;color:white;background:#25D366;" href="https://wa.me/?text='+titulo+'%20'+href+'" target="_blank" rel="noopener">WhatsApp</a>' +
    '<a style="display:inline-flex;align-items:center;padding:8px 14px;border-radius:3px;font-size:12px;font-weight:600;text-decoration:none;color:white;background:#000;" href="https://twitter.com/intent/tweet?text='+titulo+'&url='+href+'" target="_blank" rel="noopener">X</a>' +
    '<a style="display:inline-flex;align-items:center;padding:8px 14px;border-radius:3px;font-size:12px;font-weight:600;text-decoration:none;color:white;background:#1877F2;" href="https://www.facebook.com/sharer/sharer.php?u='+href+'" target="_blank" rel="noopener">Facebook</a>' +
    '<a style="display:inline-flex;align-items:center;padding:8px 14px;border-radius:3px;font-size:12px;font-weight:600;text-decoration:none;color:white;background:#0A66C2;" href="https://www.linkedin.com/sharing/share-offsite/?url='+href+'" target="_blank" rel="noopener">LinkedIn</a>' +
    '<a style="display:inline-flex;align-items:center;padding:8px 14px;border-radius:3px;font-size:12px;font-weight:600;text-decoration:none;color:white;background:#555;" href="mailto:?subject='+mailSubject+'&body='+mailBody+'">Email</a>' +
    '<button style="display:inline-flex;align-items:center;padding:8px 14px;border-radius:3px;font-size:12px;font-weight:600;cursor:pointer;border:none;color:white;background:#3a5a7a;" onclick="navigator.clipboard.writeText(window.location.href);this.textContent=\\x27¡Copiado!\\x27">Copiar enlace</button>' +
    '</div>';
}})();
</script>
{_ONESIGNAL_NOTAS}
</body>
</html>"""

        ruta = os.path.join(notas_dir, f"{nid}.html")
        # Si el archivo ya existe, nunca sobreescribir — protege notas manuales,
        # colaboradores, guías y cualquier página con contenido enriquecido.
        # El Action solo crea HTMLs nuevos para notas que aún no los tienen.
        if os.path.exists(ruta):
            continue
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(html_out)
        generadas += 1

    print(f"  Páginas estáticas generadas: {generadas}")


# ══════════════════════════════════════════════════════════
#  PÁGINAS DE TEMAS (SEO navegación por categoría)
# ══════════════════════════════════════════════════════════

_TEMA_LABELS = {
    "medio-ambiente":     "Medio Ambiente",
    "economia":           "Economía",
    "produccion":         "Producción",
    "cultura":            "Cultura",
    "ciencia":            "Ciencia",
    "deportes":           "Deportes & Aventura",
    "turismo":            "Turismo",
    "conectividad":       "Conectividad",
    "historia":           "Historia",
    "pueblos-originarios":"Pueblos Originarios",
    "bienestar":          "Bienestar",
    "sociedad":           "Sociedad",
    "soberania":          "Soberanía",
}

def _slug_categoria(cat):
    import unicodedata
    cat = cat.strip().lower()
    cat = unicodedata.normalize("NFD", cat)
    cat = "".join(c for c in cat if unicodedata.category(c) != "Mn")
    cat = cat.replace(" ", "-")
    return cat


def generar_paginas_temas(notas_all):
    """Genera temas/[slug].html — una página indexable por Google por cada categoría."""
    import html as htmllib

    def e(s):  return htmllib.escape(str(s or ""))
    def ea(s): return htmllib.escape(str(s or ""), quote=True)

    base      = os.path.dirname(__file__)
    temas_dir = os.path.join(base, "temas")
    os.makedirs(temas_dir, exist_ok=True)

    # Agrupar notas por slug de categoría (normalizado)
    por_tema = {}
    for nota in notas_all:
        if not isinstance(nota, dict):
            continue
        cat_raw = nota.get("categoria", "").strip()
        _segs = [_slug_categoria(x) for x in cat_raw.split("|") if x.strip()]
        # Soberanía: los informes de Malvinas/Atlántico Sur traen categorías compuestas
        # ("soberania|malvinas|geopolitica") que antes no caían en ningún tema.
        if "soberania" in _segs or "soberan" in str(nota.get("tag", "")).lower():
            slug = "soberania"
        else:
            if not cat_raw or cat_raw == "general":
                continue
            slug = _slug_categoria(cat_raw)
        if slug not in _TEMA_LABELS:
            continue
        por_tema.setdefault(slug, [])
        nid = nota.get("id", "")
        if nid and not any(n.get("id") == nid for n in por_tema[slug]):
            por_tema[slug].append(nota)

    # Ordenar cada tema por fecha descendente
    for slug in por_tema:
        por_tema[slug].sort(key=lambda n: str(n.get("fecha", n.get("meta", ""))), reverse=True)

    # Slugs que tendrán página (≥2 notas) — para la barra de navegación entre
    # hubs. Malla completa: cada hub enlaza a todos los demás, reforzando el
    # enlazado interno y dándole a Google más rutas de rastreo entre temas.
    slugs_pub = [s for s, ns in por_tema.items() if len(ns) >= 2]

    generadas = 0
    for slug, notas in por_tema.items():
        if len(notas) < 2:
            continue
        label    = _TEMA_LABELS[slug]
        _nav_items = "".join(
            f'<a href="{o}.html">{_TEMA_LABELS[o]}</a>'
            for o in sorted(slugs_pub, key=lambda x: _TEMA_LABELS[x]) if o != slug)
        tema_nav_html = (f'<nav class="temas-nav" aria-label="Otros temas">'
                         f'<span class="temas-nav-tit">Otros temas</span>{_nav_items}</nav>'
                         if _nav_items else "")
        tema_url = f"https://globalpatagonia.org/temas/{slug}.html"
        desc_seo = f"Todas las noticias de {label} en la Patagonia argentina y chilena — GLOBALpatagonia"

        # Generar cards de notas
        cards_html = ""
        for nota in notas[:30]:
            nid     = nota.get("id", "")
            titulo  = nota.get("titulo", "")
            bajada  = nota.get("bajada", "")
            imagen  = nota.get("imagen", "")
            fecha   = str(nota.get("fecha", nota.get("meta", "")))[:10]
            fuente  = nota.get("fuente", "")
            img_url = (f"https://globalpatagonia.org/{imagen}"
                       if imagen else "https://globalpatagonia.org/fotos/torres-del-paine.webp")
            nota_url = f"../notas/{nid}.html"
            cards_html += f"""
  <article class="tema-card">
    <a href="{ea(nota_url)}" class="card-img-wrap">
      <img src="{ea(img_url)}" alt="{ea(titulo)}" loading="lazy"/>
    </a>
    <div class="card-body">
      <h2 class="card-titulo"><a href="{ea(nota_url)}">{e(titulo)}</a></h2>
      {f'<p class="card-bajada">{e(bajada)}</p>' if bajada else ''}
      <div class="card-meta">{e(fuente)}{f" · {fecha}" if fecha else ""}</div>
    </div>
  </article>"""

        html_out = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>{e(label)} en la Patagonia — GLOBALpatagonia</title>
  <meta name="description" content="{ea(desc_seo)}"/>
  <link rel="canonical" href="{ea(tema_url)}"/>
  <meta property="og:site_name" content="GLOBALpatagonia"/>
  <meta property="og:type" content="website"/>
  <meta property="og:url" content="{ea(tema_url)}"/>
  <meta property="og:title" content="{ea(label)} en la Patagonia — GLOBALpatagonia"/>
  <meta property="og:description" content="{ea(desc_seo)}"/>
  <meta property="og:image" content="https://globalpatagonia.org/fotos/torres-del-paine.webp"/>
  <link rel="icon" type="image/svg+xml" href="../favicon.svg"/>
  <script>if(localStorage.getItem('gp_admin')==='1'){{window['ga-disable-G-5FP2F41BZG']=true;}}</script>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-5FP2F41BZG"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-5FP2F41BZG');</script>
  {_FUENTES_HEAD}
  <style>
    :root{{--verde:#1c2d3d;--azul-claro:#8ab8d4;--gris-oscuro:#252830;--gris-medio:#5a6070;--crema:#f0ede8;}}
    *{{margin:0;padding:0;box-sizing:border-box;}}
    body{{font-family:'Inter',sans-serif;background:var(--crema);color:var(--gris-oscuro);}}
    header{{background:var(--verde);}}
    .top-bar{{background:#252830;display:flex;justify-content:space-between;align-items:center;padding:6px 40px;font-size:11px;color:#aaa;}}
    .header-main{{display:flex;flex-direction:column;align-items:center;padding:20px 40px 14px;}}
    .logo-tagline{{font-size:11px;color:#8ab8d4;letter-spacing:4px;text-transform:uppercase;margin-bottom:4px;}}
    .logo-img{{height:60px;width:auto;max-width:100%;display:block;}}
    nav{{background:var(--verde);display:flex;justify-content:center;gap:0;border-top:1px solid rgba(255,255,255,0.08);}}
    nav a{{color:rgba(255,255,255,0.75);text-decoration:none;font-size:12px;font-weight:600;letter-spacing:1px;text-transform:uppercase;padding:12px 18px;border-bottom:3px solid transparent;transition:all 0.2s;}}
    nav a:hover{{color:#8ab8d4;border-bottom-color:#8ab8d4;}}
    .container{{max-width:1100px;margin:0 auto;padding:0 20px;}}
    .page-header{{padding:40px 0 32px;border-bottom:2px solid #d8d4ce;margin-bottom:36px;}}
    .page-tag{{display:inline-block;background:var(--verde);color:#8ab8d4;font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;padding:4px 12px;border-radius:2px;margin-bottom:14px;}}
    .page-titulo{{font-family:'Playfair Display',serif;font-size:clamp(32px,5vw,52px);font-weight:900;line-height:1.1;color:var(--gris-oscuro);margin-bottom:10px;}}
    .page-desc{{font-size:15px;color:var(--gris-medio);}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:28px;padding-bottom:60px;}}
    .tema-card{{background:white;border-radius:4px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.07);transition:transform 0.2s,box-shadow 0.2s;}}
    .tema-card:hover{{transform:translateY(-3px);box-shadow:0 6px 20px rgba(0,0,0,0.12);}}
    .card-img-wrap{{display:block;height:180px;overflow:hidden;background:#1c2d3d;}}
    .card-img-wrap img{{width:100%;height:100%;object-fit:cover;transition:transform 0.3s;}}
    .tema-card:hover .card-img-wrap img{{transform:scale(1.03);}}
    .card-body{{padding:18px 20px 20px;}}
    .card-titulo{{font-family:'Playfair Display',serif;font-size:17px;font-weight:700;line-height:1.3;margin-bottom:10px;}}
    .card-titulo a{{color:var(--gris-oscuro);text-decoration:none;}}
    .card-titulo a:hover{{color:var(--verde);}}
    .card-bajada{{font-size:13px;color:var(--gris-medio);line-height:1.6;margin-bottom:12px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;}}
    .card-meta{{font-size:11px;color:#aaa;letter-spacing:0.5px;text-transform:uppercase;}}
    .volver{{display:inline-flex;align-items:center;gap:6px;margin:28px 0;font-size:12px;font-weight:600;letter-spacing:1px;text-transform:uppercase;color:#3a5a7a;text-decoration:none;}}
    .volver:hover{{color:var(--verde);}}
    .temas-nav{{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;padding:28px 0 60px;border-top:1px solid #d8d4ce;}}
    .temas-nav-tit{{font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:var(--verde);margin-right:4px;}}
    .temas-nav a{{font-size:12px;color:#5a6070;text-decoration:none;letter-spacing:0.5px;}}
    .temas-nav a:hover{{color:var(--verde);text-decoration:underline;}}
    .divider-footer{{height:2px;background:linear-gradient(90deg,#1c2d3d,#7aadcc,#1c2d3d);}}
    footer{{background:#1c2d3d;color:rgba(255,255,255,0.6);text-align:center;padding:32px 20px;}}
    .footer-logo{{font-family:'Playfair Display',serif;font-size:22px;font-weight:900;color:white;letter-spacing:1px;margin-bottom:6px;}}
    .footer-logo span{{color:#8ab8d4;font-weight:400;font-style:italic;}}
    .footer-copy{{font-size:11px;letter-spacing:1px;margin-top:12px;color:rgba(255,255,255,0.35);}}
    @media(max-width:600px){{.top-bar{{padding:6px 16px;}}.logo-img{{height:46px;}}nav{{flex-wrap:wrap;}}nav a{{padding:10px 10px;font-size:10px;}}.grid{{grid-template-columns:1fr;}}}}
  </style>
</head>
<body>
<header>
  <div class="top-bar">
    <span>Patagonia Argentina y Chilena</span>
    <span style="color:#8ab8d4;font-weight:600;">Sur Global, principio de todo.</span>
  </div>
  <div class="header-main">
    <div class="logo-tagline">Sur Global, principio de todo.</div>
    <a href="../" style="text-decoration:none">
      <img src="../logo-globalpatagonia.webp" alt="GLOBALpatagonia" class="logo-img" width="1440" height="321"/>
    </a>
  </div>
  <nav>
    <a href="../">Inicio</a>
    <a href="../#sec-noticias">Noticias</a>
    <a href="../#sec-deportes">Deportes &amp; Actividades</a>
    <a href="../#sec-turismo">Turismo &amp; Guías</a>
    <a href="../#sec-historia">Cultura Patagónica</a>
    <a href="../buscar.html">Buscar</a>
  </nav>
</header>

<div class="container">
  <a href="../" class="volver">← Inicio</a>
  <div class="page-header">
    <div class="page-tag">Tema</div>
    <h1 class="page-titulo">{e(label)}</h1>
    <p class="page-desc">Noticias de {e(label)} en la Patagonia argentina y chilena</p>
  </div>
  <div class="grid">
{cards_html}
  </div>
  {tema_nav_html}
</div>

<div class="divider-footer"></div>
<footer>
  <div class="footer-logo"><span>global</span>PATAGONIA</div>
  <div style="font-size:11px;letter-spacing:2px;text-transform:uppercase;color:rgba(255,255,255,0.3);margin-top:4px;">Argentina · Chile · Sin fronteras</div>
  <div class="footer-copy">© 2026 GLOBALpatagonia · globalpatagonia.org</div>
</footer>
</body>
</html>"""

        ruta = os.path.join(temas_dir, f"{slug}.html")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(html_out)
        generadas += 1

    print(f"  Páginas de temas generadas: {generadas}")


# ══════════════════════════════════════════════════════════
#  ARCHIVO ESTÁTICO EN INDEX.HTML (crawl budget)
# ══════════════════════════════════════════════════════════

def actualizar_archivo_en_index(notas):
    """Inyecta links estáticos a todas las notas en index.html entre marcadores.
    Google sigue estos links al rastrear el home, aumentando el crawl budget de cada nota."""
    import html as htmllib
    base = os.path.dirname(__file__)
    index_path = os.path.join(base, "index.html")
    if not os.path.exists(index_path):
        return

    with open(index_path, encoding="utf-8") as f:
        contenido = f.read()

    if "<!-- ARCHIVO-STATIC-START -->" not in contenido:
        print("  ⚠ Marcadores ARCHIVO-STATIC no encontrados en index.html — omitiendo")
        return

    # Ordenar por fecha descendente
    def _fecha_nota(n):
        return n.get("fecha") or n.get("id", "") or ""
    notas_ord = sorted(notas, key=_fecha_nota, reverse=True)

    links = []
    seen = set()
    for n in notas_ord:
        nid = n.get("id", "")
        titulo = n.get("titulo", "")
        if not nid or not titulo:
            continue
        if nid in seen:        # evita duplicados en el archivo (misma nota repetida)
            continue
        seen.add(nid)
        url = f"/notas/{nid}.html"
        cat = n.get("categoria", n.get("tag", "")).replace("·", "").strip()
        cat_html = f'<span class="arc-cat">{htmllib.escape(cat)}</span> ' if cat else ""
        links.append(f'    <li>{cat_html}<a href="{url}">{htmllib.escape(titulo)}</a></li>')

    bloque = (
        "<!-- ARCHIVO-STATIC-START -->\n"
        '<section id="archivo-notas" style="background:#f0ede8;padding:32px 20px 40px;border-top:1px solid #ddd;">\n'
        '  <div style="max-width:900px;margin:0 auto;">\n'
        '    <p style="font-size:10px;letter-spacing:3px;text-transform:uppercase;color:#6e5236;font-weight:700;margin-bottom:16px;">Archivo de notas</p>\n'
        '    <ul style="list-style:none;columns:2;column-gap:32px;" id="archivo-lista">\n'
        + "\n".join(links) + "\n"
        '    </ul>\n'
        '  </div>\n'
        '</section>\n'
        '<style>\n'
        '#archivo-notas a{font-size:13px;color:#1c2d3d;text-decoration:none;line-height:1.9;}\n'
        '#archivo-notas a:hover{text-decoration:underline;}\n'
        '#archivo-notas .arc-cat{font-size:10px;color:#6e5236;font-weight:600;letter-spacing:1px;text-transform:uppercase;}\n'
        '@media(max-width:600px){#archivo-notas ul{columns:1;}}\n'
        '</style>\n'
        "<!-- ARCHIVO-STATIC-END -->"
    )

    nuevo = re.sub(
        r"<!-- ARCHIVO-STATIC-START -->.*?<!-- ARCHIVO-STATIC-END -->",
        bloque,
        contenido,
        flags=re.DOTALL
    )
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(nuevo)
    print(f"  Archivo estático: {len(links)} links en index.html")


# ══════════════════════════════════════════════════════════
#  RSS FEED (Google News / lectores RSS)
# ══════════════════════════════════════════════════════════

def generar_feed_rss():
    """Genera feed.xml con las últimas 50 noticias — compatible con Google News."""
    import xml.etree.ElementTree as ET
    from email.utils import format_datetime
    from datetime import timezone

    base = os.path.dirname(__file__)

    def fecha_rfc2822(nota_id):
        try:
            yyyymmdd = nota_id[:8]
            dt = datetime.strptime(yyyymmdd, "%Y%m%d").replace(
                hour=9, tzinfo=timezone.utc
            )
            return format_datetime(dt)
        except Exception:
            return format_datetime(datetime.now(tz=timezone.utc))

    def imagen_abs(img):
        if not img:
            return "https://globalpatagonia.org/fotos/torres-del-paine.webp"
        if img.startswith("http"):
            return img
        return f"https://globalpatagonia.org/{img}"

    # Recolectar notas únicas (noticias.json primero, luego historial.json)
    vistas = set()
    notas = []

    def _es_noindex(nid):
        try:
            with open(os.path.join(base, "notas", f"{nid}.html"), encoding="utf-8") as _f:
                _h = _f.read(20000)
                return "noindex" in _h or "gp-duplicada-de" in _h
        except Exception:
            return False

    def agregar(n):
        nid = n.get("id", "")
        if not nid or nid in vistas or _es_noindex(nid):
            return
        vistas.add(nid)
        notas.append(n)

    try:
        with open(os.path.join(base, "noticias.json"), encoding="utf-8") as f:
            nj = json.load(f)
        tapa = nj.get("tapa") or {}
        if tapa.get("id"):
            agregar(tapa)
        for n in (nj.get("secundarias") or []):
            agregar(n)
        for n in (nj.get("ticker") or []):
            agregar(n)
    except Exception:
        pass

    try:
        with open(os.path.join(base, "historial.json"), encoding="utf-8") as f:
            hist = json.load(f)
        for n in hist[:80]:
            agregar(n)
    except Exception:
        pass

    notas = notas[:50]

    # Construir XML con string (para control fino de namespaces)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0"',
        '  xmlns:media="http://search.yahoo.com/mrss/"',
        '  xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">',
        '  <channel>',
        '    <title>GLOBALpatagonia</title>',
        '    <link>https://globalpatagonia.org/</link>',
        '    <description>Sur Global, principio de todo. Noticias de la Patagonia argentina y chilena.</description>',
        '    <language>es-ar</language>',
        '    <managingEditor>hola@globalpatagonia.org (GLOBALpatagonia)</managingEditor>',
        '    <webMaster>hola@globalpatagonia.org</webMaster>',
        f'    <lastBuildDate>{format_datetime(datetime.now(tz=timezone.utc))}</lastBuildDate>',
        '    <image>',
        '      <url>https://globalpatagonia.org/logo-globalpatagonia.png</url>',
        '      <title>GLOBALpatagonia</title>',
        '      <link>https://globalpatagonia.org/</link>',
        '    </image>',
    ]

    import html as htmllib
    for n in notas:
        nid  = n.get("id", "")
        url  = f"https://globalpatagonia.org/notas/{nid}.html"
        titulo  = htmllib.escape(n.get("titulo", ""))
        bajada  = htmllib.escape(n.get("bajada", n.get("titulo", "")))
        pub     = fecha_rfc2822(nid)
        img     = imagen_abs(n.get("imagen", ""))
        fuente  = htmllib.escape(n.get("fuente", "GLOBALpatagonia"))

        lines += [
            '    <item>',
            f'      <title>{titulo}</title>',
            f'      <link>{url}</link>',
            f'      <guid isPermaLink="true">{url}</guid>',
            f'      <description>{bajada}</description>',
            f'      <pubDate>{pub}</pubDate>',
            f'      <author>hola@globalpatagonia.org ({fuente})</author>',
            f'      <media:content url="{img}" medium="image"/>',
            '      <news:news>',
            '        <news:publication>',
            '          <news:name>GLOBALpatagonia</news:name>',
            '          <news:language>es</news:language>',
            '        </news:publication>',
            f'        <news:publication_date>{pub}</news:publication_date>',
            f'        <news:title>{titulo}</news:title>',
            '      </news:news>',
            '    </item>',
        ]

    lines += ['  </channel>', '</rss>']

    feed_path = os.path.join(base, "feed.xml")
    with open(feed_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"  feed.xml generado — {len(notas)} artículos")


# ══════════════════════════════════════════════════════════
#  SITEMAP
# ══════════════════════════════════════════════════════════

def actualizar_sitemap():
    """Regenera sitemap.xml con todas las notas actualmente accesibles."""
    base = os.path.dirname(__file__)
    today = datetime.now().strftime("%Y-%m-%d")

    def _fecha_de_id(nid):
        """Infiere la fecha de publicación desde el ID (formato YYYYMMDD-...)."""
        try:
            if len(nid) >= 8 and nid[:8].isdigit():
                return datetime.strptime(nid[:8], "%Y%m%d").strftime("%Y-%m-%d")
        except Exception:
            pass
        return today

    fuentes = [
        "historial.json", "noticias.json", "historias.json",
        "turismo.json", "guias.json", "deportes_feed.json", "propios.json",
        "propios_historial.json", "negocios.json",
    ]
    ids = {}        # id → fecha
    historias_ids = set()  # IDs de historias permanentes (priority alta, monthly)
    for nombre in fuentes:
        path = os.path.join(base, nombre)
        if not os.path.exists(path):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            # historias.json tiene estructura {"_info": ..., "notas": [...]}
            if isinstance(data, dict) and "notas" in data:
                lista = data["notas"]
                es_historias = True
            elif isinstance(data, list):
                lista = data
                es_historias = False
            else:
                continue
            for nota in lista:
                if isinstance(nota, dict) and nota.get("id"):
                    nid = nota["id"]
                    if nid not in ids:
                        ids[nid] = nota.get("fecha") or _fecha_de_id(nid)
                    if es_historias:
                        historias_ids.add(nid)
        except Exception:
            pass

    # Escanear archivo/YYYY-MM.json para incluir notas históricas
    archivo_dir = os.path.join(base, "archivo")
    if os.path.isdir(archivo_dir):
        for fname in sorted(os.listdir(archivo_dir)):
            if not fname.endswith(".json"):
                continue
            try:
                with open(os.path.join(archivo_dir, fname), encoding="utf-8") as f:
                    for nota in json.load(f):
                        nid = nota.get("id")
                        if nid and nid not in ids:
                            ids[nid] = nota.get("fecha") or _fecha_de_id(nid)
            except Exception:
                pass

    # Migración: archivo.json legado
    archivo_legado = os.path.join(base, "archivo.json")
    if os.path.exists(archivo_legado):
        try:
            with open(archivo_legado, encoding="utf-8") as f:
                data = json.load(f)
            for nota in data.get("notas", []):
                nid = nota.get("id")
                if nid and nid not in ids:
                    ids[nid] = nota.get("fecha") or _fecha_de_id(nid)
        except Exception:
            pass

    # Solo stubs técnicos sin contenido propio — todo lo demás debe aparecer en Google
    _EXCLUDE_ROOT = {
        'index.html',   # servido como / — ya está en la lista como raíz
        'nota.html',    # stub redirect → /notas/X.html
        'guia.html',    # stub redirect → /notas/X.html
        '404.html',     # página de error HTTP
    }
    # Overrides de prioridad/frecuencia para páginas conocidas
    _PAGE_CONFIG = {
        'agenda.html':       ("daily",   "0.7"),
        'videos.html':       ("weekly",  "0.7"),
        'clima.html':        ("daily",   "0.7"),
        'acerca.html':       ("monthly", "0.5"),
        'autor-j-martineau.html': ("weekly", "0.6"),
        'apoyanos.html':     ("monthly", "0.4"),
        'privacidad.html':   ("monthly", "0.3"),
        'buscar.html':       ("monthly", "0.4"),
        'colaboradores.html': ("monthly", "0.4"),
        'publicidad.html':   ("monthly", "0.3"),
    }
    static = [("https://globalpatagonia.org/", today, "daily", "1.0")]
    for _fname in sorted(os.listdir(base)):
        if not _fname.endswith('.html') or not os.path.isfile(os.path.join(base, _fname)):
            continue
        if _fname in _EXCLUDE_ROOT:
            continue
        try:
            with open(os.path.join(base, _fname), encoding='utf-8') as _fh:
                _head = _fh.read(20000)
            if 'noindex' in _head or 'gp-duplicada-de' in _head:
                continue  # página excluida explícitamente — no va al sitemap
        except Exception:
            continue
        _freq, _prio = _PAGE_CONFIG.get(_fname, ("monthly", "0.5"))
        static.append((f"https://globalpatagonia.org/{_fname}", today, _freq, _prio))

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, lastmod, freq, prio in static:
        lines += [f"  <url>", f"    <loc>{loc}</loc>",
                  f"    <lastmod>{lastmod}</lastmod>",
                  f"    <changefreq>{freq}</changefreq>",
                  f"    <priority>{prio}</priority>", f"  </url>"]

    # Escanear notas/ directamente — captura todo HTML no incluido en los JSONs
    notas_dir = os.path.join(base, "notas")

    def _es_redirect_stub(fpath):
        """Excluye del sitemap toda página que no deba indexarse: redirects
        (meta-refresh o JS location.replace a CUALQUIER destino) y cualquier
        página marcada con noindex. Antes solo detectaba redirects a nota.html,
        por lo que stubs de slug viejo (p.ej. guia-calafate-4-dias → guia-calafate)
        se colaban al sitemap y Google los reportaba como duplicados."""
        try:
            with open(fpath, encoding="utf-8") as fh:
                head = fh.read(2000)
            return ('http-equiv="refresh"' in head or
                    'window.location.replace' in head or
                    'noindex' in head or
                    'gp-duplicada-de' in head)   # copia con canonical a la original
        except Exception:
            return False

    if os.path.isdir(notas_dir):
        for fname in sorted(os.listdir(notas_dir)):
            if not fname.endswith(".html"):
                continue
            fpath = os.path.join(notas_dir, fname)
            if _es_redirect_stub(fpath):
                continue
            nid = fname[:-5]  # quitar .html
            if nid not in ids:
                # inferir fecha de modificación del archivo
                mtime = os.path.getmtime(fpath)
                ids[nid] = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")

    for nid, fecha in sorted(ids.items(), key=lambda x: x[1], reverse=True):
        # Guard único para TODAS las fuentes (JSON o escaneo de directorio):
        # solo va al sitemap si existe el archivo estático y NO es stub/noindex.
        # Antes los ids venidos de los JSONs se emitían sin verificar el HTML,
        # por eso entraban stubs de slug viejo (duplicados en GSC) y se podían
        # listar URLs sin archivo (404 / soft-404).
        fpath = os.path.join(notas_dir, f"{nid}.html")
        if not os.path.isfile(fpath) or _es_redirect_stub(fpath):
            continue
        es_historia = nid in historias_ids
        freq = "monthly" if es_historia else "weekly"
        prio = "0.9" if es_historia else "0.8"
        lines += [f"  <url>",
                  f"    <loc>https://globalpatagonia.org/notas/{nid}.html</loc>",
                  f"    <lastmod>{fecha}</lastmod>",
                  f"    <changefreq>{freq}</changefreq>",
                  f"    <priority>{prio}</priority>", f"  </url>"]

    # Páginas de temas navegables
    temas_dir = os.path.join(base, "temas")
    if os.path.isdir(temas_dir):
        for fname in sorted(os.listdir(temas_dir)):
            if fname.endswith(".html"):
                slug = fname[:-5]
                lines += [f"  <url>",
                          f"    <loc>https://globalpatagonia.org/temas/{slug}.html</loc>",
                          f"    <lastmod>{today}</lastmod>",
                          f"    <changefreq>daily</changefreq>",
                          f"    <priority>0.7</priority>", f"  </url>"]

    lines.append("</urlset>")

    sitemap_path = os.path.join(base, "sitemap.xml")
    with open(sitemap_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"    Sitemap OK — {len(ids)} notas + {len(static)} páginas estáticas")


# ══════════════════════════════════════════════════════════
#  GOOGLE NEWS SITEMAP
# ══════════════════════════════════════════════════════════

def generar_news_sitemap():
    """Genera news-sitemap.xml con artículos de las últimas 48h — Google News."""
    from datetime import timezone, timedelta

    base = os.path.dirname(__file__)
    ahora = datetime.now(timezone.utc)
    hace_48h = ahora - timedelta(hours=48)

    def fecha_w3c(nota_id):
        """Convierte ID YYYYMMDD a fecha W3C con timezone Argentina (UTC−3)."""
        try:
            yyyymmdd = nota_id[:8]
            dt = datetime.strptime(yyyymmdd, "%Y%m%d").replace(
                hour=9, minute=0, second=0, tzinfo=timezone(timedelta(hours=-3))
            )
            return dt.isoformat()
        except Exception:
            return ahora.astimezone(timezone(timedelta(hours=-3))).isoformat()

    def fecha_de_id_a_datetime(nota_id):
        try:
            return datetime.strptime(nota_id[:8], "%Y%m%d").replace(tzinfo=timezone.utc)
        except Exception:
            return ahora

    # Recolectar notas de noticias.json (tapa + secundarias + ticker)
    vistas = set()
    notas = []

    def agregar(n, fuente_json="noticias.json"):
        nid = n.get("id", "")
        if not nid or nid in vistas:
            return
        dt = fecha_de_id_a_datetime(nid)
        if dt < hace_48h:
            return
        vistas.add(nid)
        notas.append((n, dt))

    try:
        with open(os.path.join(base, "noticias.json"), encoding="utf-8") as f:
            nj = json.load(f)
        tapa = nj.get("tapa") or {}
        if tapa.get("id"):
            agregar(tapa)
        for n in (nj.get("secundarias") or []):
            agregar(n)
        for n in (nj.get("ticker") or []):
            agregar(n)
    except Exception:
        pass

    # También incluir propios de las últimas 48h
    try:
        with open(os.path.join(base, "propios.json"), encoding="utf-8") as f:
            propios = json.load(f)
        for n in (propios if isinstance(propios, list) else propios.get("notas", [])):
            agregar(n)
    except Exception:
        pass

    if not notas:
        print("  News Sitemap: sin artículos en las últimas 48h, se omite.")
        return

    import html as htmllib
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">',
    ]

    for n, _ in sorted(notas, key=lambda x: x[0].get("id", ""), reverse=True):
        nid = n.get("id", "")
        url = f"https://globalpatagonia.org/notas/{nid}.html"
        titulo = htmllib.escape(n.get("titulo", "GLOBALpatagonia"))
        pub_date = fecha_w3c(nid)
        lang = n.get("lang", "es")
        if lang == "en":
            news_lang = "en"
        elif lang == "pt":
            news_lang = "pt"
        elif lang == "zh":
            news_lang = "zh-Hans"
        else:
            news_lang = "es"

        lines += [
            "  <url>",
            f"    <loc>{url}</loc>",
            "    <news:news>",
            "      <news:publication>",
            "        <news:name>GLOBALpatagonia</news:name>",
            f"        <news:language>{news_lang}</news:language>",
            "      </news:publication>",
            f"      <news:publication_date>{pub_date}</news:publication_date>",
            f"      <news:title>{titulo}</news:title>",
            "    </news:news>",
            "  </url>",
        ]

    lines.append("</urlset>")

    sitemap_path = os.path.join(base, "news-sitemap.xml")
    with open(sitemap_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"  News Sitemap OK — {len(notas)} artículos (últimas 48h)")


# ══════════════════════════════════════════════════════════
#  TELEGRAM
# ══════════════════════════════════════════════════════════

def _aviso_red(texto):
    """Deja la falla de una red como aviso amarillo en el run de GitHub (antes quedaba
    solo en el log y el job terminaba en verde sin que nadie se enterara)."""
    print(f"  {texto}")
    print(f"::warning title=Redes sociales::{texto}")


def _telegram_enviar(token, method, fields, file_path=None, intentos=3):
    """_telegram_request con reintentos SIN riesgo de duplicar:
    - reintenta solo si Telegram no llegó a recibir el mensaje (no se pudo conectar,
      429 "demasiadas solicitudes" o error 5xx del servidor);
    - si se corta esperando la respuesta (timeout de lectura) NO reintenta, porque
      el mensaje pudo haberse publicado igual.
    Devuelve el dict de respuesta de Telegram; lanza la excepción si no hubo forma."""
    import socket
    espera = 5
    for intento in range(1, intentos + 1):
        try:
            r = _telegram_request(token, method, fields, file_path=file_path)
        except (socket.timeout, TimeoutError):
            raise
        except (ConnectionRefusedError, socket.gaierror, OSError) as e:
            if intento == intentos:
                raise
            print(f"  Telegram: sin conexión ({e.__class__.__name__}), reintento {intento + 1}/{intentos} en {espera}s…")
            time.sleep(espera); espera *= 3
            continue
        codigo = r.get("error_code") or 0
        if r.get("ok") or not (codigo == 429 or codigo >= 500) or intento == intentos:
            return r
        espera_srv = int((r.get("parameters") or {}).get("retry_after") or espera)
        print(f"  Telegram: error {codigo}, reintento {intento + 1}/{intentos} en {espera_srv}s…")
        time.sleep(espera_srv); espera *= 3
    return r


def _telegram_request(token, method, fields, file_path=None):
    """Hace un POST a la API de Telegram. Si file_path está presente, sube la imagen."""
    import http.client, uuid, mimetypes

    boundary = uuid.uuid4().hex
    lines = []

    for key, val in fields.items():
        lines += [
            f"--{boundary}",
            f'Content-Disposition: form-data; name="{key}"',
            "",
            str(val),
        ]

    if file_path and os.path.exists(file_path):
        filename = os.path.basename(file_path)
        mime     = mimetypes.guess_type(filename)[0] or "image/jpeg"
        with open(file_path, "rb") as f:
            img_bytes = f.read()
        lines += [
            f"--{boundary}",
            f'Content-Disposition: form-data; name="photo"; filename="{filename}"',
            f"Content-Type: {mime}",
            "",
        ]
        body = ("\r\n".join(lines) + "\r\n").encode() + img_bytes + f"\r\n--{boundary}--\r\n".encode()
    else:
        lines.append(f"--{boundary}--")
        body = "\r\n".join(lines).encode()

    # 60 s: subir la foto puede tardar más de 20 s (el 15/11 fallaron 5 de 6 envíos por timeout)
    conn = http.client.HTTPSConnection("api.telegram.org", timeout=60)
    conn.request(
        "POST",
        f"/bot{token}/{method}",
        body,
        {"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    resp = conn.getresponse()
    return json.loads(resp.read())


def publicar_telegram(tapa):
    """Publica la tapa del día en el canal de Telegram con foto."""
    token   = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    channel = os.environ.get("TELEGRAM_CHANNEL_ID", "")
    if not token or not channel:
        print("  Telegram: sin credenciales, se omite.")
        return

    titulo  = tapa.get("titulo", "")
    bajada  = tapa.get("bajada", "")
    nota_id = tapa.get("id", "")
    imagen  = tapa.get("imagen", "")
    pais    = tapa.get("pais", "")
    tag     = tapa.get("tag", "🗞️")

    banderas = {"argentina": "🇦🇷", "chile": "🇨🇱", "ambos": "🇦🇷🇨🇱", "malvinas": "🗺️"}
    bandera  = banderas.get(pais, "")
    link     = f"https://globalpatagonia.org/notas/{nota_id}.html"

    # HTML es más seguro que Markdown para caracteres especiales
    caption = (
        f"{tag} {bandera}\n\n"
        f"<b>{titulo}</b>\n\n"
        f"{bajada}\n\n"
        f'<a href="{link}">Leer nota completa →</a>\n\n'
        f"<i>GLOBALpatagonia · Sur Global, principio de todo.</i>"
    )

    ruta_img = os.path.join(os.path.dirname(__file__), imagen) if imagen else ""
    ruta_img = ruta_img if os.path.exists(ruta_img) else ""

    try:
        if ruta_img:
            resultado = _telegram_enviar(token, "sendPhoto", {
                "chat_id":    channel,
                "caption":    caption,
                "parse_mode": "HTML",
            }, file_path=ruta_img)
        else:
            resultado = _telegram_enviar(token, "sendMessage", {
                "chat_id":                  channel,
                "text":                     caption,
                "parse_mode":               "HTML",
                "disable_web_page_preview": "false",
            })

        if resultado.get("ok"):
            print(f"  Telegram OK ✓ [{nota_id}]")
        else:
            _aviso_red(f"Telegram error [{nota_id}]: {resultado.get('description')}")
    except Exception as e:
        _aviso_red(f"Telegram falló [{nota_id}]: {e} (no se reintenta para no duplicar el posteo)")


def _informes_pendientes(state, propios, plataforma):
    """Retorna lista de informes de propios.json no publicados aún en la plataforma.
    Migra automáticamente del campo 'ultimo_informe_X' al set 'informes_X_posteados'."""
    set_key = f"informes_{plataforma}_posteados"
    old_key = f"ultimo_informe_{plataforma}"
    if set_key not in state:
        ultimo = state.get(old_key, "")
        ids = [p.get("id", "") for p in propios]
        if ultimo and ultimo in ids:
            # Marcar como posteados todos los que están desde 'ultimo' hacia atrás (más viejos)
            state[set_key] = ids[ids.index(ultimo):]
        else:
            state[set_key] = [ultimo] if ultimo else []
    posteados = set(state[set_key])
    return [p for p in propios if p.get("id", "") not in posteados]


def _marcar_informe_posteado(state, informe_id, plataforma):
    """Registra un informe como publicado (set + campo legacy)."""
    set_key = f"informes_{plataforma}_posteados"
    posteados = set(state.get(set_key, []))
    posteados.add(informe_id)
    state[set_key] = list(posteados)
    state[f"ultimo_informe_{plataforma}"] = informe_id


def publicar_telegram_informe_nuevo():
    """Publica en Telegram todos los informes de propios.json aún no publicados."""
    token   = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    channel = os.environ.get("TELEGRAM_CHANNEL_ID", "")
    if not token or not channel:
        return

    base_dir   = os.path.dirname(__file__)
    state_path = os.path.join(base_dir, "telegram_state.json")
    propios_path = os.path.join(base_dir, "propios.json")

    try:
        with open(propios_path, encoding="utf-8") as f:
            propios = json.load(f)
    except Exception:
        return

    if not propios:
        return

    try:
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    except Exception:
        state = {}

    pendientes = _informes_pendientes(state, propios, "telegram")
    if not pendientes:
        return

    for informe in pendientes:
        informe_id = informe.get("id", "")
        titulo = informe.get("titulo", "")
        bajada = informe.get("bajada", "")
        imagen = informe.get("imagen", "")
        tag    = informe.get("tag", "📋 Informe")
        link   = f"https://globalpatagonia.org/notas/{informe_id}.html"

        caption = (
            f"{tag}\n\n"
            f"<b>{titulo}</b>\n\n"
            f"{bajada}\n\n"
            f'<a href="{link}">Leer informe completo →</a>\n\n'
            f"<i>GLOBALpatagonia · Sur Global, principio de todo.</i>"
        )

        ruta_img = os.path.join(base_dir, imagen) if imagen else ""
        ruta_img = ruta_img if os.path.exists(ruta_img) else ""

        try:
            if ruta_img:
                resultado = _telegram_enviar(token, "sendPhoto", {
                    "chat_id":    channel,
                    "caption":    caption,
                    "parse_mode": "HTML",
                }, file_path=ruta_img)
            else:
                resultado = _telegram_enviar(token, "sendMessage", {
                    "chat_id":    channel,
                    "text":       caption,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": "false",
                })

            if resultado.get("ok"):
                _marcar_informe_posteado(state, informe_id, "telegram")
                with open(state_path, "w", encoding="utf-8") as f:
                    json.dump(state, f, ensure_ascii=False, indent=2)
                print(f"  Telegram informe OK ✓ [{informe_id}]")
            else:
                _aviso_red(f"Telegram informe error [{informe_id}]: {resultado.get('description')}")
        except Exception as e:
            _aviso_red(f"Telegram informe falló [{informe_id}]: {e}")


def _seleccionar_notas_binacionales(tapa, secundarias):
    """De tapa + secundarias, devuelve [nota_argentina, nota_chilena].
    Si no hay una de cada país, devuelve las dos primeras disponibles."""
    todas = [n for n in ([tapa] + list(secundarias)) if n]
    ar = next((n for n in todas if n.get("pais") == "argentina"), None)
    cl = next((n for n in todas if n.get("pais") == "chile"), None)

    # Si hay una de cada país, publicar ambas
    if ar and cl:
        return [ar, cl]
    # Si solo hay de un país, publicar las dos primeras disponibles
    return todas[:2] if len(todas) >= 2 else todas


def _renovar_token_facebook(token):
    """Intercambia el token actual por uno long-lived y obtiene el Page Access Token real.
    Retorna (page_token, page_id_real) — usa el page_id correcto aunque el secret esté mal."""
    app_id     = os.environ.get("FACEBOOK_APP_ID", "")
    app_secret = os.environ.get("FACEBOOK_APP_SECRET", "")
    page_id    = os.environ.get("FACEBOOK_PAGE_ID", "")
    if not app_id or not app_secret or not token:
        return token, page_id
    try:
        # Paso 1: exchange → long-lived token
        params = urllib.parse.urlencode({
            "grant_type":        "fb_exchange_token",
            "client_id":         app_id,
            "client_secret":     app_secret,
            "fb_exchange_token": token,
        })
        url = f"https://graph.facebook.com/oauth/access_token?{params}"
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode())
        nuevo = data.get("access_token", "")
        if not nuevo:
            return token, page_id

        # Paso 2a: intentar /me/accounts (funciona si el token es un User Token)
        try:
            accounts_url = f"https://graph.facebook.com/me/accounts?access_token={nuevo}"
            with urllib.request.urlopen(accounts_url, timeout=15) as resp2:
                accounts = json.loads(resp2.read().decode())
            pages = accounts.get("data", [])
            for page in pages:
                if page.get("id") == page_id:
                    print("  Facebook: token renovado automáticamente ✓")
                    return page["access_token"], page["id"]
            if pages:
                first = pages[0]
                if page_id and page_id != first["id"]:
                    print(f"  Facebook: ADVERTENCIA — page_id '{page_id}' no coincide, usando página '{first.get('name','')}' ({first['id']})")
                print("  Facebook: token renovado automáticamente ✓")
                return first["access_token"], first["id"]
        except Exception as e_acc:
            print(f"  Facebook: /me/accounts no disponible ({e_acc.__class__.__name__}), probando /me...")

        # Paso 2b: si el token YA ES un page token, /me devuelve el ID de la propia página
        try:
            me_url = f"https://graph.facebook.com/me?fields=id,name&access_token={nuevo}"
            with urllib.request.urlopen(me_url, timeout=15) as resp3:
                me_data = json.loads(resp3.read().decode())
            actual_id = me_data.get("id", "")
            if actual_id:
                if page_id and page_id != actual_id:
                    print(f"  Facebook: page_id del secret ('{page_id}') != real ('{actual_id}' — {me_data.get('name','')}). Usando el real.")
                print("  Facebook: token renovado automáticamente ✓")
                return nuevo, actual_id
        except Exception as e_me:
            print(f"  Facebook: /me también falló ({e_me.__class__.__name__})")

        print("  Facebook: token renovado automáticamente ✓")
        return nuevo, page_id
    except Exception as e:
        print(f"  Facebook: no se pudo renovar el token ({e}), se usa el existente.")
    return token, page_id


def _fb_publicar_link(page_id, page_token, mensaje, link, nota_id=""):
    """Publica en Facebook como TARJETA DE LINK (toda la imagen es clickeable y lleva
    a la nota). Antes se posteaba foto + link escondido en el texto → <1 clic cada 3
    posteos (diagnóstico 23/11/2026).

    Facebook arma la tarjeta leyendo las etiquetas og: de la página, así que la nota
    TIENE que estar online. Devuelve el id del post, o None si no se pudo (página no
    online, error de API o la tarjeta salió sin imagen) → el llamador cae al formato
    foto de siempre, así nunca se pierde un posteo."""
    import time as _t
    graph = "https://graph.facebook.com/v21.0"

    # 1. La nota tiene que responder 200 (si se publica antes del deploy, FB guarda
    #    una tarjeta rota en su caché).
    online = False
    for intento in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(link, method="HEAD"), timeout=20) as r:
                if r.status == 200:
                    online = True
                    break
        except Exception:
            pass
        if intento < 3:
            _t.sleep(30)
    if not online:
        print(f"  Facebook: la nota todavía no está online, se publica como foto [{nota_id}]")
        return None

    # 2. Pedirle a FB que lea la página fresca (evita caché vieja o vacía).
    try:
        data = urllib.parse.urlencode({"id": link, "scrape": "true", "access_token": page_token}).encode()
        urllib.request.urlopen(urllib.request.Request(f"{graph}/", data=data, method="POST"), timeout=30).read()
    except Exception as e:
        print(f"  Facebook: scrape previo falló ({e}), se sigue igual")

    # 3. Publicar el link.
    try:
        data = urllib.parse.urlencode({"message": mensaje, "link": link, "access_token": page_token}).encode()
        with urllib.request.urlopen(urllib.request.Request(f"{graph}/{page_id}/feed", data=data, method="POST"), timeout=30) as resp:
            post_id = json.loads(resp.read().decode()).get("id")
    except urllib.error.HTTPError as e:
        print(f"  Facebook link falló {e.code} [{nota_id}]: {e.read().decode('utf-8', 'replace')[:200]}")
        return None
    except Exception as e:
        print(f"  Facebook link falló [{nota_id}]: {e}")
        return None
    if not post_id:
        return None

    # 4. Verificar que la tarjeta salió CON imagen; si no, borrarla y caer a foto.
    try:
        q = urllib.parse.urlencode({"fields": "full_picture", "access_token": page_token})
        with urllib.request.urlopen(f"{graph}/{post_id}?{q}", timeout=30) as resp:
            tiene_img = bool(json.loads(resp.read().decode()).get("full_picture"))
    except Exception:
        tiene_img = True   # si no se puede verificar, se deja el post (no duplicar)
    if not tiene_img:
        try:
            data = urllib.parse.urlencode({"access_token": page_token}).encode()
            urllib.request.urlopen(urllib.request.Request(f"{graph}/{post_id}", data=data, method="DELETE"), timeout=30).read()
            print(f"  Facebook: la tarjeta salió sin imagen, se borró y se publica como foto [{nota_id}]")
            return None
        except Exception as e:
            print(f"  Facebook: tarjeta sin imagen y no se pudo borrar ({e}); se deja [{nota_id}]")
    return post_id


def publicar_facebook(tapa):
    """Publica una nota en la página de Facebook: primero como tarjeta de link
    (_fb_publicar_link); si no se puede, como foto con el link en el texto."""
    page_id    = os.environ.get("FACEBOOK_PAGE_ID", "")
    page_token = os.environ.get("FACEBOOK_PAGE_TOKEN", "")
    if not page_token:
        print("  Facebook: sin credenciales, se omite.")
        return
    page_token, page_id = _renovar_token_facebook(page_token)
    if not page_id:
        print("  Facebook: no se encontró página, se omite.")
        return

    titulo  = tapa.get("titulo", "")
    bajada  = tapa.get("bajada", "")
    nota_id = tapa.get("id", "")
    imagen  = tapa.get("imagen", "")
    pais    = tapa.get("pais", "")

    banderas = {"argentina": "🇦🇷", "chile": "🇨🇱", "ambos": "🇦🇷🇨🇱", "malvinas": "🗺️"}
    bandera  = banderas.get(pais, "")
    link     = f"https://globalpatagonia.org/notas/{nota_id}.html"

    mensaje = (
        f"{bandera} {titulo}\n\n"
        f"{bajada}\n\n"
        f"🔗 {link}\n\n"
        f"GLOBALpatagonia · Sur Global, principio de todo.\n"
        f"globalpatagonia.org"
    )

    # Tarjeta de link: el texto no repite la URL (la tarjeta ya es el link).
    mensaje_link = f"{bandera} {titulo}\n\n{bajada}".strip()
    if _fb_publicar_link(page_id, page_token, mensaje_link, link, nota_id):
        print(f"  Facebook OK ✓ (tarjeta de link) [{nota_id}]")
        return True

    ruta_img = os.path.join(os.path.dirname(__file__), imagen) if imagen else ""
    ruta_img = ruta_img if os.path.exists(ruta_img) else ""

    # Convertir WebP a JPEG si es necesario (Facebook no acepta WebP)
    jpg_tmp = None
    if ruta_img and ruta_img.lower().endswith(".webp"):
        import tempfile
        from PIL import Image as _PilImg
        jpg_tmp = tempfile.mktemp(suffix=".jpg")
        try:
            with _PilImg.open(ruta_img) as _wim:
                _wim.convert("RGB").save(jpg_tmp, "JPEG", quality=88)
            ruta_img = jpg_tmp
        except Exception as _we:
            print(f"  WebP→JPEG falló: {_we}")
            jpg_tmp = None
            ruta_img = ""

    try:
        api_url = f"https://graph.facebook.com/v21.0/{page_id}"

        if ruta_img:
            # Publicar con foto via /photos
            with open(ruta_img, "rb") as img_file:
                boundary = "----GLOBALpatagonia"
                body = (
                    f"--{boundary}\r\n"
                    f'Content-Disposition: form-data; name="caption"\r\n\r\n'
                    f"{mensaje}\r\n"
                    f"--{boundary}\r\n"
                    f'Content-Disposition: form-data; name="access_token"\r\n\r\n'
                    f"{page_token}\r\n"
                    f"--{boundary}\r\n"
                    f'Content-Disposition: form-data; name="source"; filename="foto.jpg"\r\n'
                    f"Content-Type: image/jpeg\r\n\r\n"
                ).encode() + img_file.read() + f"\r\n--{boundary}--\r\n".encode()

            if jpg_tmp and os.path.exists(jpg_tmp):
                os.unlink(jpg_tmp)

            req = urllib.request.Request(
                f"{api_url}/photos",
                data=body,
                headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
                method="POST"
            )
        else:
            # Publicar solo texto + link
            data = urllib.parse.urlencode({
                "message":      mensaje,
                "link":         link,
                "access_token": page_token,
            }).encode()
            req = urllib.request.Request(f"{api_url}/feed", data=data, method="POST")

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                resultado = json.loads(resp.read().decode())
            if resultado.get("id"):
                print(f"  Facebook OK ✓ [{nota_id}]")
            else:
                _aviso_red(f"Facebook error [{nota_id}]: {resultado}")
        except urllib.error.HTTPError as http_err:
            detalle = http_err.read().decode("utf-8", errors="replace")
            _aviso_red(f"Facebook falló {http_err.code} [{nota_id}]: {detalle[:300]}")

    except Exception as e:
        _aviso_red(f"Facebook falló [{nota_id}]: {e}")


def publicar_facebook_informe_nuevo():
    """Publica en Facebook el informe más reciente de propios.json si es nuevo."""
    page_id    = os.environ.get("FACEBOOK_PAGE_ID", "")
    page_token = os.environ.get("FACEBOOK_PAGE_TOKEN", "")
    if not page_token:
        return
    page_token, page_id = _renovar_token_facebook(page_token)
    if not page_id:
        return

    base_dir     = os.path.dirname(__file__)
    state_path   = os.path.join(base_dir, "telegram_state.json")
    propios_path = os.path.join(base_dir, "propios.json")

    try:
        with open(propios_path, encoding="utf-8") as f:
            propios = json.load(f)
    except Exception:
        return

    if not propios:
        return

    try:
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    except Exception:
        state = {}

    pendientes = _informes_pendientes(state, propios, "facebook")
    if not pendientes:
        return

    api_url = f"https://graph.facebook.com/v21.0/{page_id}"

    for informe in pendientes:
        informe_id = informe.get("id", "")
        titulo = informe.get("titulo", "")
        bajada = informe.get("bajada", "")
        imagen = informe.get("imagen", "")
        tag    = informe.get("tag", "📋 Informe")
        link   = f"https://globalpatagonia.org/notas/{informe_id}.html"

        mensaje = (
            f"{tag} {titulo}\n\n"
            f"{bajada}\n\n"
            f"🔗 {link}\n\n"
            f"GLOBALpatagonia · Sur Global, principio de todo.\n"
            f"globalpatagonia.org"
        )

        # Primero como tarjeta de link; si no se puede, foto como siempre.
        if _fb_publicar_link(page_id, page_token, f"{tag} {titulo}\n\n{bajada}".strip(), link, informe_id):
            _marcar_informe_posteado(state, informe_id, "facebook")
            with open(state_path, "w", encoding="utf-8") as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
            print(f"  Facebook informe OK ✓ (tarjeta de link) [{informe_id}]")
            continue

        ruta_img = os.path.join(base_dir, imagen) if imagen else ""
        ruta_img = ruta_img if os.path.exists(ruta_img) else ""

        jpg_tmp = None
        if ruta_img and ruta_img.lower().endswith(".webp"):
            import tempfile
            from PIL import Image as _PilImg
            jpg_tmp = tempfile.mktemp(suffix=".jpg")
            try:
                with _PilImg.open(ruta_img) as _wim:
                    _wim.convert("RGB").save(jpg_tmp, "JPEG", quality=88)
                ruta_img = jpg_tmp
            except Exception as _we:
                print(f"  WebP→JPEG falló: {_we}")
                jpg_tmp = None
                ruta_img = ""

        try:
            if ruta_img:
                boundary = "----GLOBALpatagonia"
                with open(ruta_img, "rb") as img_file:
                    body = (
                        f"--{boundary}\r\n"
                        f'Content-Disposition: form-data; name="caption"\r\n\r\n'
                        f"{mensaje}\r\n"
                        f"--{boundary}\r\n"
                        f'Content-Disposition: form-data; name="access_token"\r\n\r\n'
                        f"{page_token}\r\n"
                        f"--{boundary}\r\n"
                        f'Content-Disposition: form-data; name="source"; filename="foto.jpg"\r\n'
                        f"Content-Type: image/jpeg\r\n\r\n"
                    ).encode() + img_file.read() + f"\r\n--{boundary}--\r\n".encode()

                if jpg_tmp and os.path.exists(jpg_tmp):
                    os.unlink(jpg_tmp)

                req = urllib.request.Request(
                    f"{api_url}/photos",
                    data=body,
                    headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
                    method="POST"
                )
            else:
                data = urllib.parse.urlencode({
                    "message":      mensaje,
                    "link":         link,
                    "access_token": page_token,
                }).encode()
                req = urllib.request.Request(f"{api_url}/feed", data=data, method="POST")

            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    resultado = json.loads(resp.read().decode())
                if resultado.get("id"):
                    _marcar_informe_posteado(state, informe_id, "facebook")
                    with open(state_path, "w", encoding="utf-8") as f:
                        json.dump(state, f, ensure_ascii=False, indent=2)
                    print(f"  Facebook informe OK ✓ [{informe_id}]")
                else:
                    _aviso_red(f"Facebook informe error [{informe_id}]: {resultado}")
            except urllib.error.HTTPError as http_err:
                detalle = http_err.read().decode("utf-8", errors="replace")
                _aviso_red(f"Facebook informe falló {http_err.code} [{informe_id}]: {detalle[:300]}")

        except Exception as e:
            _aviso_red(f"Facebook informe falló [{informe_id}]: {e}")


def _nl_seccion_html(label, nota, color_label="#7aadcc"):
    """Genera bloque HTML de una sección para el newsletter (deportes, turismo, etc.)."""
    if not nota:
        return ""
    n_id    = nota.get("id", "")
    titulo  = nota.get("titulo", "")
    bajada  = nota.get("bajada", "")
    imagen  = nota.get("imagen", "")
    link    = f"https://globalpatagonia.org/notas/{n_id}.html"
    if imagen and not imagen.startswith("http"):
        imagen = f"https://globalpatagonia.org/{imagen}"
    img_tag = f'<img src="{imagen}" alt="" width="520" style="width:100%;max-width:520px;height:220px;object-fit:cover;display:block;border-radius:4px;margin-bottom:14px;" />' if imagen else ""
    return f"""
        <tr><td style="padding:28px 40px 0 40px;border-top:1px solid #e8e4de;">
          {img_tag}
          <div style="font-family:Inter,sans-serif;font-size:0.68rem;font-weight:700;letter-spacing:0.12em;
                      color:{color_label};text-transform:uppercase;margin-bottom:8px;">{label}</div>
          <div style="font-family:'Playfair Display',Georgia,serif;font-size:1.15rem;font-weight:700;
                      color:#1c2d3d;line-height:1.3;margin-bottom:8px;">{titulo}</div>
          <div style="font-family:Inter,sans-serif;font-size:0.88rem;color:#555;line-height:1.55;
                      margin-bottom:12px;">{bajada}</div>
          <a href="{link}" style="font-family:Inter,sans-serif;font-size:0.83rem;font-weight:600;
                                   color:#1c2d3d;text-decoration:underline;">Leer más →</a>
        </td></tr>"""


def enviar_newsletter():
    """Crea y envía la campaña diaria de newsletter via Brevo.
    Incluye: tapa (3 notas) + informes nuevos + deportes + economía + turismo (semanal) + cultura (semanal) + guías nuevas."""
    if not BREVO_API_KEY:
        print("  Newsletter: BREVO_API_KEY no configurada, saltando.")
        return
    # Remitente: debe ser un remitente verificado en Brevo. Sale del secret
    # BREVO_SENDER_EMAIL (no se escribe en el repo, que es público).
    if not os.environ.get("BREVO_SENDER_EMAIL"):
        print("::warning::Newsletter NO enviado: falta el secret BREVO_SENDER_EMAIL")
        return

    base_dir   = os.path.dirname(__file__)
    state_path = os.path.join(base_dir, "telegram_state.json")

    try:
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    except Exception:
        state = {}

    hoy = datetime.now().strftime("%Y-%m-%d")
    if state.get("ultimo_newsletter") == hoy:
        print(f"  Newsletter: ya enviado hoy ({hoy}), saltando.")
        return

    # ── Leer noticias del día ────────────────────────────────────────────────
    try:
        with open(os.path.join(base_dir, "noticias.json"), encoding="utf-8") as f:
            noticias_data = json.load(f)
    except Exception:
        noticias_data = {}

    tapa        = noticias_data.get("tapa") or {}
    secundarias = noticias_data.get("secundarias", [])[:2]

    if not tapa:
        print("  Newsletter: noticias.json sin tapa, saltando.")
        return

    # ── Leer secciones ──────────────────────────────────────────────────────
    def _leer_json(nombre):
        try:
            with open(os.path.join(base_dir, nombre), encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    dep_data     = _leer_json("deportes_feed.json")
    deportes     = dep_data.get("principal") if isinstance(dep_data, dict) else (dep_data[0] if isinstance(dep_data, list) and dep_data else None)

    neg_data     = _leer_json("negocios.json")
    economia     = neg_data[0] if isinstance(neg_data, list) and neg_data else None

    tur_data     = _leer_json("turismo.json")
    turismo_nota = None
    if isinstance(tur_data, list) and tur_data:
        tur_id = tur_data[0].get("id", "")
        if state.get("ultimo_turismo_newsletter") != tur_id:
            turismo_nota = tur_data[0]
            state["ultimo_turismo_newsletter"] = tur_id
    elif isinstance(tur_data, dict):
        tur_id = tur_data.get("principal", {}).get("id", "") if tur_data.get("principal") else ""
        if tur_id and state.get("ultimo_turismo_newsletter") != tur_id:
            turismo_nota = tur_data.get("principal")
            state["ultimo_turismo_newsletter"] = tur_id

    cul_data     = _leer_json("cultura.json")
    cultura_nota = None
    if isinstance(cul_data, list) and cul_data:
        cul_id = cul_data[0].get("id", "")
        if state.get("ultimo_cultura_newsletter") != cul_id:
            cultura_nota = cul_data[0]
            state["ultimo_cultura_newsletter"] = cul_id

    propios_data = _leer_json("propios.json") or []
    informe_nota = None
    if propios_data:
        inf_id = propios_data[0].get("id", "")
        if state.get("ultimo_informe_newsletter") != inf_id:
            informe_nota = propios_data[0]
            state["ultimo_informe_newsletter"] = inf_id

    guias_data  = _leer_json("guias.json") or []
    nl_guias_enviadas = set(state.get("guias_newsletter_enviadas", []))
    guias_nuevas = [g for g in guias_data if g.get("postear_redes") and g.get("id", "") not in nl_guias_enviadas]
    guia_nota   = guias_nuevas[0] if guias_nuevas else None
    if guia_nota:
        nl_guias_enviadas.add(guia_nota.get("id", ""))
        state["guias_newsletter_enviadas"] = list(nl_guias_enviadas)

    fecha_dd_mm = datetime.now().strftime("%d/%m/%Y")

    # ── Bloque tapa ─────────────────────────────────────────────────────────
    tapa_id     = tapa.get("id", "")
    tapa_titulo = tapa.get("titulo", "")
    tapa_bajada = tapa.get("bajada", "")
    tapa_imagen = tapa.get("imagen", "")
    tapa_link   = f"https://globalpatagonia.org/notas/{tapa_id}.html"
    if tapa_imagen and not tapa_imagen.startswith("http"):
        tapa_imagen = f"https://globalpatagonia.org/{tapa_imagen}"
    tapa_img_tag = f'<img src="{tapa_imagen}" alt="" width="520" style="width:100%;max-width:520px;height:auto;display:block;border-radius:4px;margin-bottom:20px;" />' if tapa_imagen else ""

    # ── Bloques secundarias ─────────────────────────────────────────────────
    sec_rows = ""
    for s in secundarias:
        s_id    = s.get("id", "")
        s_tit   = s.get("titulo", "")
        s_link  = f"https://globalpatagonia.org/notas/{s_id}.html"
        sec_rows += (
            f'<tr><td style="padding:10px 0;border-bottom:1px solid #e8e4de;">'
            f'<a href="{s_link}" style="font-family:Inter,sans-serif;font-size:0.93rem;color:#1c2d3d;'
            f'text-decoration:none;font-weight:500;">{s_tit}</a></td></tr>\n'
        )
    sec_block = (
        f'<tr><td style="padding:24px 40px 0 40px;">'
        f'<div style="font-family:Inter,sans-serif;font-size:0.68rem;font-weight:700;letter-spacing:0.12em;'
        f'color:#7aadcc;text-transform:uppercase;margin-bottom:14px;">Más noticias</div>'
        f'<table width="100%" cellpadding="0" cellspacing="0">{sec_rows}</table></td></tr>'
    ) if sec_rows else ""

    # ── Bloque informe ──────────────────────────────────────────────────────
    informe_block = ""
    if informe_nota:
        inf_id    = informe_nota.get("id", "")
        inf_tit   = informe_nota.get("titulo", "")
        inf_baj   = informe_nota.get("bajada", "")
        inf_link  = f"https://globalpatagonia.org/notas/{inf_id}.html"
        informe_block = f"""
        <tr><td style="padding:28px 40px 0 40px;border-top:1px solid #e8e4de;">
          <div style="background:#f0ede8;border-left:4px solid #7aadcc;padding:20px 24px;border-radius:4px;">
            <div style="font-family:Inter,sans-serif;font-size:0.68rem;font-weight:700;letter-spacing:0.12em;
                        color:#7aadcc;text-transform:uppercase;margin-bottom:8px;">Informe especial</div>
            <div style="font-family:'Playfair Display',Georgia,serif;font-size:1.15rem;font-weight:700;
                        color:#1c2d3d;margin-bottom:8px;">{inf_tit}</div>
            <div style="font-family:Inter,sans-serif;font-size:0.88rem;color:#444;margin-bottom:14px;
                        line-height:1.5;">{inf_baj}</div>
            <a href="{inf_link}" style="font-family:Inter,sans-serif;font-size:0.85rem;font-weight:600;
                                        color:#1c2d3d;text-decoration:underline;">Leer informe →</a>
          </div>
        </td></tr>"""

    # ── Secciones dinámicas ─────────────────────────────────────────────────
    dep_block     = _nl_seccion_html("Deportes & Aventura",       deportes,     "#8c6b4a")
    eco_block     = _nl_seccion_html("Economía & Empresas",       economia,     "#7aadcc")
    tur_block     = _nl_seccion_html("Turismo en Patagonia",      turismo_nota, "#7aadcc")
    cul_block     = _nl_seccion_html("Cultura Patagónica",        cultura_nota, "#7aadcc")
    guia_block    = _nl_seccion_html("Guía",                      guia_nota,    "#8c6b4a")

    html_content = f"""<!DOCTYPE html>
<html lang="es">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f0ede8;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f0ede8;">
    <tr><td align="center" style="padding:0;">
      <table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#ffffff;">

        <!-- Header -->
        <tr><td style="background:#1c2d3d;padding:28px 40px;text-align:center;">
          <div style="font-family:'Playfair Display',Georgia,serif;font-size:1.6rem;font-weight:900;
                      color:#f0ede8;letter-spacing:0.02em;">
            GLOBAL<span style="color:#7aadcc">patagonia</span>
          </div>
          <div style="font-family:Inter,sans-serif;font-size:0.72rem;color:#7aadcc;
                      letter-spacing:0.1em;margin-top:6px;text-transform:uppercase;">
            Sur Global, principio de todo &nbsp;·&nbsp; {fecha_dd_mm}
          </div>
        </td></tr>

        <!-- Tapa -->
        <tr><td style="padding:32px 40px 0 40px;">
          {tapa_img_tag}
          <div style="font-family:Inter,sans-serif;font-size:0.68rem;font-weight:700;letter-spacing:0.12em;
                      color:#7aadcc;text-transform:uppercase;margin-bottom:10px;">Tapa del día</div>
          <div style="font-family:'Playfair Display',Georgia,serif;font-size:1.5rem;font-weight:700;
                      color:#1c2d3d;line-height:1.25;margin-bottom:12px;">{tapa_titulo}</div>
          <div style="font-family:Inter,sans-serif;font-size:0.92rem;color:#444;
                      line-height:1.6;margin-bottom:18px;">{tapa_bajada}</div>
          <a href="{tapa_link}" style="display:inline-block;background:#1c2d3d;color:#f0ede8;
                                       font-family:Inter,sans-serif;font-size:0.85rem;font-weight:600;
                                       padding:10px 22px;border-radius:5px;text-decoration:none;">
            Leer más →
          </a>
        </td></tr>

        {sec_block}
        {informe_block}
        {dep_block}
        {eco_block}
        {tur_block}
        {cul_block}
        {guia_block}

        <!-- Separador -->
        <tr><td style="padding:32px 40px 0 40px;"></td></tr>

        <!-- Footer -->
        <tr><td style="background:#1c2d3d;padding:24px 40px;text-align:center;">
          <a href="https://globalpatagonia.org" style="font-family:'Playfair Display',Georgia,serif;
                                                        font-size:1rem;font-weight:900;color:#f0ede8;
                                                        text-decoration:none;">
            GLOBAL<span style="color:#7aadcc">patagonia</span>
          </a>
          <div style="font-family:Inter,sans-serif;font-size:0.72rem;color:rgba(240,237,232,0.5);
                      margin-top:10px;line-height:1.6;">
            Recibiste este email porque te suscribiste en
            <a href="https://globalpatagonia.org" style="color:#7aadcc;text-decoration:none;">globalpatagonia.org</a>
          </div>
        </td></tr>

      </table>
    </td></tr>
  </table>
</body>
</html>"""

    # ── Crear y enviar campaña en Brevo ─────────────────────────────────────
    try:
        campaign_payload = json.dumps({
            "name":        f"GLOBALpatagonia — {fecha_dd_mm}",
            "subject":     f"El Sur de hoy — {fecha_dd_mm}",
            "sender":      {"name": "GLOBALpatagonia", "email": os.environ["BREVO_SENDER_EMAIL"]},
            "type":        "classic",
            "htmlContent": html_content,
            "recipients":  {"listIds": [BREVO_LIST_ID]}
        }).encode("utf-8")

        req_create = urllib.request.Request(
            "https://api.brevo.com/v3/emailCampaigns",
            data=campaign_payload,
            headers={
                "api-key":      BREVO_API_KEY,
                "accept":       "application/json",
                "content-type": "application/json"
            },
            method="POST"
        )
        with urllib.request.urlopen(req_create, timeout=30) as resp:
            resultado = json.loads(resp.read().decode())

        campaign_id = resultado.get("id")
        if not campaign_id:
            print(f"  Newsletter: error al crear campaña — {resultado}")
            return

        req_send = urllib.request.Request(
            f"https://api.brevo.com/v3/emailCampaigns/{campaign_id}/sendNow",
            data=b"{}",
            headers={
                "api-key":      BREVO_API_KEY,
                "accept":       "application/json",
                "content-type": "application/json"
            },
            method="POST"
        )
        with urllib.request.urlopen(req_send, timeout=30) as resp_send:
            resp_send.read()

        state["ultimo_newsletter"] = hoy
        with open(state_path, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
        print(f"  Newsletter OK ✓ campaña {campaign_id} enviada ({fecha_dd_mm})")

    except urllib.error.HTTPError as http_err:
        detalle = http_err.read().decode("utf-8", errors="replace")
        print(f"  Newsletter falló {http_err.code}: {detalle}")
    except Exception as e:
        print(f"  Newsletter falló: {e}")


def _generar_imagen_ig(ruta_local, titulo, tag="", nota_id=""):
    """Genera imagen portrait 4:5 (1080×1350) con diseño GLOBALpatagonia para Instagram.
    Layout: header con logo | foto grande | sección oscura con tag + título + CTA.
    Guarda como fotos/{nota_id}_ig.jpg (o {base}_ig.jpg si no hay nota_id). Retorna la ruta o None si falla."""
    try:
        from PIL import Image, ImageDraw, ImageFont
        import os as _os, numpy as np

        # ── Dimensiones ───────────────────────────────────────────────────────────
        ANCHO    = 1080
        ALTO     = 1350
        H_HEADER = 65
        H_FOTO   = 780   # foto: y=65 → y=845
        Y_DARK   = 845   # sección oscura: y=845 → y=1350

        # ── Paleta GLOBALpatagonia ────────────────────────────────────────────────
        C_DARK   = (28,  45,  61)    # #1c2d3d azul oscuro
        C_TEAL   = (122, 173, 204)   # #7aadcc azul glacial
        C_BLANCO = (255, 255, 255)
        C_CREMA  = (240, 237, 232)   # #f0ede8
        C_SHADOW = (10,  20,  30)

        # ── Canvas oscuro base ────────────────────────────────────────────────────
        canvas = Image.new("RGB", (ANCHO, ALTO), C_DARK)
        draw   = ImageDraw.Draw(canvas)

        # ── Foto: recortar en ratio 1080:780 y pegar ─────────────────────────────
        img = Image.open(ruta_local).convert("RGB")
        w, h = img.size
        target_ratio = ANCHO / H_FOTO   # 1080/780 ≈ 1.385
        img_ratio    = w / h
        if img_ratio > target_ratio:
            new_w = int(h * target_ratio)
            left  = (w - new_w) // 2
            img   = img.crop((left, 0, left + new_w, h))
        else:
            new_h = int(w / target_ratio)
            top   = (h - new_h) // 3    # ligero sesgo hacia arriba para retratos
            img   = img.crop((0, top, w, top + new_h))
        img = img.resize((ANCHO, H_FOTO), Image.LANCZOS)
        canvas.paste(img, (0, H_HEADER))

        # ── Gradiente suave al pie de la foto (transición foto→sección oscura) ───
        arr        = np.array(canvas, dtype=np.float32)
        grad_start = H_HEADER + H_FOTO - 120   # últimos 120px de la foto
        azul_np    = np.array(C_DARK,  dtype=np.float32)
        for y in range(grad_start, H_HEADER + H_FOTO):
            t       = (y - grad_start) / 120
            alpha   = t * 0.75
            arr[y]  = arr[y] * (1 - alpha) + azul_np * alpha
        canvas = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        draw   = ImageDraw.Draw(canvas)

        # ── Fuentes ───────────────────────────────────────────────────────────────
        def _fuente(paths, size):
            for p in paths:
                if _os.path.exists(p):
                    try: return ImageFont.truetype(p, size)
                    except Exception: pass
            return ImageFont.load_default(size=size)

        # Paths: Ubuntu/GitHub Actions primero, macOS como fallback
        _sans_bold = [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/Library/Fonts/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/Library/Fonts/Arial.ttf",
        ]
        _sans_reg = [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/Library/Fonts/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
        _arial_black = [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",  # Ubuntu (pre-instalado)
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",          # Ubuntu fallback
            "/System/Library/Fonts/Supplemental/Arial Black.ttf",            # macOS
            "/Library/Fonts/Arial Black.ttf",
        ]

        font_logo_bold = _fuente(_sans_bold,   38)
        font_logo_reg  = _fuente(_sans_reg,    38)
        font_titulo    = _fuente(_arial_black, 82)
        font_tag       = _fuente(_sans_bold,   34)
        font_cta       = _fuente(_sans_bold,   38)

        # ── Header: "GLOBALpatagonia" centrado ───────────────────────────────────
        bb_g    = draw.textbbox((0, 0), "GLOBAL",     font=font_logo_bold)
        bb_p    = draw.textbbox((0, 0), "patagonia",  font=font_logo_reg)
        total_w = (bb_g[2] - bb_g[0]) + (bb_p[2] - bb_p[0])
        x0      = (ANCHO - total_w) // 2
        y0      = (H_HEADER - (bb_g[3] - bb_g[1])) // 2
        draw.text((x0,                      y0), "GLOBAL",    font=font_logo_bold, fill=C_TEAL)
        draw.text((x0 + bb_g[2] - bb_g[0], y0), "patagonia", font=font_logo_reg,  fill=C_BLANCO)

        # ── Badge de tag (al inicio de la sección oscura, sobre la foto) ─────────
        PADDING = 60
        if tag:
            import re as _re
            _tag_limpio = _re.sub(r"[^\w\sáéíóúüñÁÉÍÓÚÜÑ&/\-]", "", tag).strip().strip("- ").strip()
            tag_txt = f"- {_tag_limpio} -"
            bb_tag  = draw.textbbox((0, 0), tag_txt, font=font_tag)
            tag_w   = (bb_tag[2] - bb_tag[0]) + 44
            tag_h   = (bb_tag[3] - bb_tag[1]) + 18
            tag_x   = PADDING
            tag_y   = Y_DARK - tag_h - 18
            draw.rectangle([(tag_x, tag_y), (tag_x + tag_w, tag_y + tag_h)], fill=C_TEAL)
            draw.text((tag_x + 22, tag_y + 9), tag_txt, font=font_tag, fill=C_DARK)

        # ── Título (sección oscura) ───────────────────────────────────────────────
        MAX_PX   = ANCHO - PADDING * 2
        titulo_s = titulo.replace("\n", " ").strip()
        words    = titulo_s.split()
        lines    = []
        current  = ""
        for idx_w, word in enumerate(words):
            test = (current + " " + word).strip() if current else word
            bb   = draw.textbbox((0, 0), test, font=font_titulo)
            if bb[2] - bb[0] <= MAX_PX:
                current = test
            else:
                if current:
                    lines.append(current)
                if len(lines) >= 2:
                    remaining = word + " " + " ".join(words[idx_w + 1:])
                    current   = remaining.strip()
                    break
                current = word
        if current:
            lines.append(current)
        lines = lines[:3]
        if lines:
            last = lines[-1]
            bb   = draw.textbbox((0, 0), last, font=font_titulo)
            if bb[2] - bb[0] > MAX_PX:
                while " " in last:
                    last = last.rsplit(" ", 1)[0]
                    bb   = draw.textbbox((0, 0), last + "…", font=font_titulo)
                    if bb[2] - bb[0] <= MAX_PX:
                        break
                lines[-1] = last + "…"

        LINE_H  = 100
        y_txt   = Y_DARK + 42
        for linea in lines:
            draw.text((PADDING + 2, y_txt + 2), linea, font=font_titulo, fill=C_SHADOW)
            draw.text((PADDING,     y_txt),     linea, font=font_titulo, fill=C_CREMA)
            y_txt += LINE_H

        # ── Guardar _ig.jpg ───────────────────────────────────────────────────────
        # Usar nota_id como nombre de archivo para evitar que Instagram cachee 404 de runs anteriores
        if nota_id:
            fotos_dir = _os.path.join(_os.path.dirname(ruta_local))
            ruta_ig = _os.path.join(fotos_dir, nota_id + "_ig.jpg")
        else:
            base    = ruta_local.rsplit(".", 1)[0]
            ruta_ig = base + "_ig.jpg"
        canvas.save(ruta_ig, "JPEG", quality=92)
        print(f"  IG overlay → {_os.path.basename(ruta_ig)}")
        return ruta_ig

    except Exception as e:
        print(f"  _generar_imagen_ig falló: {e}")
        return None

# ══════════════════════════════════════════════════════════
#  INSTAGRAM
# ══════════════════════════════════════════════════════════

def _apta_instagram(ruta_rel):
    """True si la imagen local es JPEG con proporción entre 4:5 y 1.91:1, lo que acepta
    Instagram. Evita el error 400 'aspect ratio not supported' (código 36003)."""
    try:
        from PIL import Image
        with Image.open(os.path.join(os.path.dirname(__file__), ruta_rel)) as im:
            if im.format != "JPEG":
                return False
            w, h = im.size
        return 0.8 <= (w / h) <= 1.91
    except Exception:
        return False


_IG_LUGARES = [
    # (patrón en título/bajada/fuente, hashtag) — orden = prioridad
    (r"bariloche|cerro catedral|nahuel huapi", "#Bariloche"),
    (r"el bols[oó]n", "#ElBolson"),
    (r"villa la angostura", "#VillaLaAngostura"),
    (r"san mart[ií]n de los andes", "#SanMartinDeLosAndes"),
    (r"ushuaia", "#Ushuaia"),
    (r"r[ií]o grande", "#RioGrande"),
    (r"tierra del fuego", "#TierraDelFuego"),
    (r"el calafate|perito moreno", "#ElCalafate"),
    (r"el chalt[eé]n|fitz ?roy", "#ElChalten"),
    (r"r[ií]o gallegos", "#RioGallegos"),
    (r"santa cruz", "#SantaCruz"),
    (r"puerto madryn|pen[ií]nsula vald[eé]s", "#PuertoMadryn"),
    (r"trelew", "#Trelew"),
    (r"comodoro", "#ComodoroRivadavia"),
    (r"esquel", "#Esquel"),
    (r"chubut", "#Chubut"),
    (r"neuqu[eé]n|vaca muerta", "#Neuquen"),
    (r"viedma|r[ií]o negro", "#RioNegro"),
    (r"malvinas", "#Malvinas"),
    (r"ant[aá]rti", "#Antartida"),
    (r"punta arenas", "#PuntaArenas"),
    (r"puerto natales", "#PuertoNatales"),
    (r"torres del paine", "#TorresDelPaine"),
    (r"puerto williams|navarino|cabo de hornos", "#PuertoWilliams"),
    (r"magallanes", "#Magallanes"),
    (r"coyhaique|ays[eé]n", "#Aysen"),
    (r"carretera austral", "#CarreteraAustral"),
    (r"chilo[eé]", "#Chiloe"),
    (r"puerto montt", "#PuertoMontt"),
    (r"puerto varas", "#PuertoVaras"),
    (r"osorno", "#Osorno"),
    (r"valdivia|los r[ií]os", "#Valdivia"),
    (r"los lagos", "#LosLagos"),
]


def _hashtags_ig(nota, extra="#Noticias"):
    """Hashtags de Instagram: marca + país + hasta 3 lugares detectados en la nota
    (23/11/2026: antes eran 5 fijos genéricos; los de lugar traen gente nueva)."""
    import re as _re_h
    # De la fuente solo vale la región entre paréntesis ("Paislobo (Los Lagos)"):
    # el nombre del medio (p. ej. "Bariloche2000") no dice dónde pasó la nota.
    region_fuente = " ".join(_re_h.findall(r"\(([^)]*)\)", str(nota.get("fuente", ""))))
    texto = " ".join([str(nota.get("titulo", "")), str(nota.get("bajada", "")), region_fuente]).lower()
    pais = nota.get("pais", "")
    tags = ["#Patagonia", "#GLOBALpatagonia", extra, "#SurGlobal"]
    if pais in ("argentina", "ambos"):
        tags.append("#PatagoniaArgentina")
    if pais in ("chile", "ambos"):
        tags.append("#PatagoniaChilena")
    lugares = []
    for patron, tag in _IG_LUGARES:
        if tag not in lugares and _re_h.search(patron, texto):
            lugares.append(tag)
        if len(lugares) == 3:
            break
    return " ".join(dict.fromkeys(tags + lugares))


_IG_SIGUE = "\n\nSigue en globalpatagonia.org · link en la bio"


def publicar_instagram(tapa):
    """Publica la tapa del día en Instagram Business via Graph API (2 pasos: container → publish).
    Devuelve True si publicó con éxito, False en cualquier otro caso."""
    ig_user_id   = os.environ.get("INSTAGRAM_BUSINESS_ACCOUNT_ID", "")
    access_token = os.environ.get("FACEBOOK_PAGE_TOKEN", "")
    if not ig_user_id or not access_token:
        print("  Instagram: sin credenciales, se omite.")
        return False
    access_token, _ = _renovar_token_facebook(access_token)

    titulo  = tapa.get("titulo", "")
    bajada  = tapa.get("bajada", "")
    nota_id = tapa.get("id", "")
    imagen  = tapa.get("imagen", "")
    pais    = tapa.get("pais", "")

    if not imagen:
        print("  Instagram: sin imagen, se omite.")
        return False

    banderas  = {"argentina": "🇦🇷", "chile": "🇨🇱", "ambos": "🇦🇷🇨🇱", "malvinas": "🗺️"}
    bandera   = banderas.get(pais, "")
    base_dir  = os.path.dirname(__file__)
    # Buscar _ig.jpg: primero por nota_id (nombre único), fallback por nombre de imagen
    _ig_by_id   = os.path.join(base_dir, "fotos", nota_id + "_ig.jpg") if nota_id else ""
    _ig_by_name = os.path.join(base_dir, imagen.rsplit(".", 1)[0] + "_ig.jpg") if imagen else ""
    # _generar_imagen_ig guarda la tarjeta junto a la foto: si la foto está en una subcarpeta
    # (fotos/AMBIENTE/…, fotos propias de archivo), la tarjeta queda ahí y no en fotos/ (fix 11/12/2026)
    _ig_rel_dir = (os.path.dirname(imagen) + "/" + nota_id + "_ig.jpg") if (nota_id and imagen and os.path.dirname(imagen)) else ""
    if _ig_by_id and os.path.exists(_ig_by_id):
        imagen_ig     = f"fotos/{nota_id}_ig.jpg"
    elif _ig_rel_dir and os.path.exists(os.path.join(base_dir, _ig_rel_dir)):
        imagen_ig     = _ig_rel_dir
    elif _ig_by_name and os.path.exists(_ig_by_name):
        imagen_ig     = imagen.rsplit(".", 1)[0] + "_ig.jpg"
    else:
        imagen_ig     = None
    image_url_ig   = f"https://globalpatagonia.org/{imagen_ig}" if imagen_ig else None
    # La original solo sirve de respaldo si Instagram la acepta (JPEG y proporción válida)
    image_url_orig = f"https://globalpatagonia.org/{imagen}" if _apta_instagram(imagen) else None
    image_url = image_url_ig or image_url_orig
    if not image_url:
        _aviso_red(f"Instagram [{nota_id}]: sin tarjeta _ig.jpg y la foto original no es apta "
                   f"(Instagram solo acepta JPEG entre 4:5 y 1.91:1); se omite")
        return False

    hashtags = _hashtags_ig(tapa)
    cuerpo_raw = tapa.get("cuerpo", "")
    if not cuerpo_raw.strip() and nota_id:
        # Los JSON de sección (deportes/cultura/turismo) solo guardan el resumen;
        # el texto completo vive en historial.json (ver CLAUDE.md "Notas completas").
        for _h in cargar_historial():
            if _h.get("id") == nota_id and _h.get("cuerpo"):
                cuerpo_raw = _h["cuerpo"]
                break
    # Limpiar HTML si lo hubiera
    import re as _re
    cuerpo_texto = _re.sub(r"<[^>]+>", "", cuerpo_raw).strip()
    encabezado = f"{bandera} {titulo}\n\n{bajada}\n\n"
    pie = f"\n\n{hashtags}"
    disponible = 2200 - len(encabezado) - len(pie)
    if len(cuerpo_texto) > disponible:
        # Truncar en el último párrafo completo que quepa y avisar que sigue en la web
        disponible -= len(_IG_SIGUE)
        corte = cuerpo_texto[:disponible].rfind("\n\n")
        cuerpo_texto = cuerpo_texto[:corte if corte > 0 else disponible].rstrip() + "…" + _IG_SIGUE
    caption = encabezado + cuerpo_texto + pie

    try:
        api_base = f"https://graph.facebook.com/v21.0/{ig_user_id}"

        # Paso 1: crear media container (con fallback a imagen original si _ig.jpg falla)
        def _crear_container_ig(url_img):
            data = urllib.parse.urlencode({
                "image_url":    url_img,
                "caption":      caption,
                "access_token": access_token,
            }).encode()
            req = urllib.request.Request(f"{api_base}/media", data=data, method="POST")
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode())

        try:
            resultado = _crear_container_ig(image_url)
        except urllib.error.HTTPError as http_err:
            detalle = http_err.read().decode("utf-8", errors="replace")
            # Si falló con la imagen _ig.jpg, reintentar con la original
            if image_url_ig and image_url_orig and image_url != image_url_orig:
                print(f"  Instagram _ig.jpg falló ({http_err.code}): {detalle[:200]}, reintentando con imagen original...")
                try:
                    resultado = _crear_container_ig(image_url_orig)
                except urllib.error.HTTPError as http_err2:
                    detalle2 = http_err2.read().decode("utf-8", errors="replace")
                    _aviso_red(f"Instagram container falló {http_err2.code} [{nota_id}]: {detalle2[:300]}")
                    return False
            else:
                _aviso_red(f"Instagram container falló {http_err.code} [{nota_id}]: {detalle[:300]}")
                return False

        creation_id = resultado.get("id")
        if not creation_id:
            print(f"  Instagram container error: {resultado}")
            return False

        # Esperar a que el container esté listo (poll de status)
        import time
        for intento in range(12):
            time.sleep(5)
            try:
                poll_url = (f"https://graph.facebook.com/v21.0/{creation_id}"
                            f"?fields=status_code&access_token={access_token}")
                req_poll = urllib.request.Request(poll_url)
                with urllib.request.urlopen(req_poll, timeout=15) as rp:
                    status_data = json.loads(rp.read().decode())
                status_code = status_data.get("status_code", "")
                if status_code == "FINISHED":
                    break
                if status_code == "ERROR":
                    print(f"  Instagram container ERROR de procesamiento")
                    return False
            except Exception:
                pass
        else:
            print(f"  Instagram container timeout (no FINISHED)")
            return False

        # Paso 2: publicar el container
        data = urllib.parse.urlencode({
            "creation_id":  creation_id,
            "access_token": access_token,
        }).encode()
        req = urllib.request.Request(f"{api_base}/media_publish", data=data, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                resultado = json.loads(resp.read().decode())
            if resultado.get("id"):
                print(f"  Instagram OK ✓ [{nota_id}]")
                return True
            else:
                print(f"  Instagram publish error: {resultado}")
                return False
        except urllib.error.HTTPError as http_err:
            detalle = http_err.read().decode("utf-8", errors="replace")
            _aviso_red(f"Instagram publish falló {http_err.code} [{nota_id}]: {detalle[:300]}")
            return False

    except Exception as e:
        _aviso_red(f"Instagram falló [{nota_id}]: {e}")
        return False


def publicar_instagram_informe_nuevo():
    """Publica en Instagram el informe más reciente de propios.json si es nuevo."""
    ig_user_id   = os.environ.get("INSTAGRAM_BUSINESS_ACCOUNT_ID", "")
    access_token = os.environ.get("FACEBOOK_PAGE_TOKEN", "")
    if not ig_user_id or not access_token:
        return
    access_token, _ = _renovar_token_facebook(access_token)

    base_dir     = os.path.dirname(__file__)
    state_path   = os.path.join(base_dir, "telegram_state.json")
    propios_path = os.path.join(base_dir, "propios.json")

    try:
        with open(propios_path, encoding="utf-8") as f:
            propios = json.load(f)
    except Exception:
        return

    if not propios:
        return

    try:
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    except Exception:
        state = {}

    # Instagram: publicar de a uno por run (el más reciente pendiente)
    pendientes = _informes_pendientes(state, propios, "instagram")
    if not pendientes:
        return
    informe    = pendientes[0]
    informe_id = informe.get("id", "")

    titulo = informe.get("titulo", "")
    bajada = informe.get("bajada", "")
    imagen = informe.get("imagen", "")
    tag    = informe.get("tag", "📋 Informe")

    if not imagen:
        return

    base_dir_i = os.path.dirname(__file__)
    # Buscar la tarjeta _ig.jpg igual que la tapa: primero por id del informe, luego por nombre de imagen.
    # (La tarjeta se genera en el run principal como fotos/{informe_id}_ig.jpg — antes solo se buscaba
    #  por nombre de imagen y nunca se encontraba → caía al WebP original, que Instagram rechaza.)
    _ig_by_id_i   = os.path.join(base_dir_i, "fotos", informe_id + "_ig.jpg") if informe_id else ""
    _ig_by_name_i = os.path.join(base_dir_i, imagen.rsplit(".", 1)[0] + "_ig.jpg") if imagen else ""
    _ig_rel_dir_i = (os.path.dirname(imagen) + "/" + informe_id + "_ig.jpg") if (informe_id and imagen and os.path.dirname(imagen)) else ""
    if _ig_by_id_i and os.path.exists(_ig_by_id_i):
        imagen_ig_i = f"fotos/{informe_id}_ig.jpg"
    elif _ig_rel_dir_i and os.path.exists(os.path.join(base_dir_i, _ig_rel_dir_i)):
        imagen_ig_i = _ig_rel_dir_i
    elif _ig_by_name_i and os.path.exists(_ig_by_name_i):
        imagen_ig_i = imagen.rsplit(".", 1)[0] + "_ig.jpg"
    else:
        imagen_ig_i = None
    image_url_ig_i   = f"https://globalpatagonia.org/{imagen_ig_i}" if imagen_ig_i else None
    image_url_orig_i = f"https://globalpatagonia.org/{imagen}" if _apta_instagram(imagen) else None
    image_url = image_url_ig_i or image_url_orig_i
    if not image_url:
        _aviso_red(f"Instagram informe [{informe_id}]: sin tarjeta _ig.jpg y la foto original no es apta; se omite")
        return

    # Caption con la nota completa (igual que la tapa): cabecera + cuerpo + hashtags, recortado a 2200.
    import re as _re_i
    hashtags_i   = _hashtags_ig(informe, extra="#Informe")
    cuerpo_i     = _re_i.sub(r"<[^>]+>", "", informe.get("cuerpo", "")).strip()
    encabezado_i = f"{tag} {titulo}\n\n{bajada}\n\n"
    pie_i        = f"\n\n{hashtags_i}"
    disponible_i = 2200 - len(encabezado_i) - len(pie_i)
    if len(cuerpo_i) > disponible_i:
        disponible_i -= len(_IG_SIGUE)
        corte_i  = cuerpo_i[:disponible_i].rfind("\n\n")
        cuerpo_i = cuerpo_i[:corte_i if corte_i > 0 else disponible_i].rstrip() + "…" + _IG_SIGUE
    caption = encabezado_i + cuerpo_i + pie_i

    try:
        api_base = f"https://graph.facebook.com/v21.0/{ig_user_id}"

        # Paso 1: crear container (con fallback a imagen original si _ig.jpg falla)
        def _crear_container_informe_ig(url_img):
            data = urllib.parse.urlencode({
                "image_url":    url_img,
                "caption":      caption,
                "access_token": access_token,
            }).encode()
            req = urllib.request.Request(f"{api_base}/media", data=data, method="POST")
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode())

        try:
            resultado = _crear_container_informe_ig(image_url)
        except urllib.error.HTTPError as http_err:
            detalle = http_err.read().decode("utf-8", errors="replace")
            if image_url_ig_i and image_url_orig_i and image_url != image_url_orig_i:
                print(f"  Instagram informe _ig.jpg falló ({http_err.code}), reintentando con imagen original...")
                try:
                    resultado = _crear_container_informe_ig(image_url_orig_i)
                except urllib.error.HTTPError as http_err2:
                    detalle2 = http_err2.read().decode("utf-8", errors="replace")
                    _aviso_red(f"Instagram informe container falló {http_err2.code} [{informe_id}]: {detalle2[:300]}")
                    return
            else:
                _aviso_red(f"Instagram informe container falló {http_err.code} [{informe_id}]: {detalle[:300]}")
                return

        creation_id = resultado.get("id")
        if not creation_id:
            print(f"  Instagram informe container error: {resultado}")
            return

        # Esperar a que el container esté listo
        import time
        for intento in range(12):
            time.sleep(5)
            try:
                poll_url = (f"https://graph.facebook.com/v21.0/{creation_id}"
                            f"?fields=status_code&access_token={access_token}")
                req_poll = urllib.request.Request(poll_url)
                with urllib.request.urlopen(req_poll, timeout=15) as rp:
                    status_data = json.loads(rp.read().decode())
                status_code = status_data.get("status_code", "")
                if status_code == "FINISHED":
                    break
                if status_code == "ERROR":
                    print(f"  Instagram informe container ERROR")
                    return
            except Exception:
                pass
        else:
            print(f"  Instagram informe container timeout")
            return

        # Paso 2: publicar
        data = urllib.parse.urlencode({
            "creation_id":  creation_id,
            "access_token": access_token,
        }).encode()
        req = urllib.request.Request(f"{api_base}/media_publish", data=data, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                resultado = json.loads(resp.read().decode())
            if resultado.get("id"):
                _marcar_informe_posteado(state, informe_id, "instagram")
                with open(state_path, "w", encoding="utf-8") as f:
                    json.dump(state, f, ensure_ascii=False, indent=2)
                print(f"  Instagram informe OK ✓ [{informe_id}]")
            else:
                print(f"  Instagram informe publish error: {resultado}")
        except urllib.error.HTTPError as http_err:
            detalle = http_err.read().decode("utf-8", errors="replace")
            _aviso_red(f"Instagram informe publish falló {http_err.code} [{informe_id}]: {detalle[:300]}")

    except Exception as e:
        _aviso_red(f"Instagram informe falló [{informe_id}]: {e}")


def publicar_notas_manuales_nuevas():
    """Publica en Telegram y Facebook notas manuales con campo 'postear_redes': true que aún no fueron posteadas."""
    base_dir   = os.path.dirname(__file__)
    state_path = os.path.join(base_dir, "telegram_state.json")
    try:
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    except Exception:
        state = {}

    manuales_posteadas = set(state.get("manuales_posteadas", []))

    # JSONs de sección donde pueden aparecer notas manuales
    fuentes_manuales = [
        "turismo.json",
        "deportes_feed.json",
        "negocios.json",
        "cultura.json",
        "guias.json",
        "historias.json",
    ]

    nuevas = []
    for archivo in fuentes_manuales:
        path = os.path.join(base_dir, archivo)
        if not os.path.exists(path):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                datos = json.load(f)
        except Exception:
            continue
        # Normalizar a lista de notas
        if isinstance(datos, dict):
            notas_candidatas = [datos.get("principal")] + datos.get("secundarias", []) + datos.get("row_cards", [])
        else:
            notas_candidatas = datos
        for nota in notas_candidatas:
            if not nota:
                continue
            if not nota.get("postear_redes"):
                continue
            nota_id = nota.get("id", "")
            if nota_id and nota_id not in manuales_posteadas:
                nuevas.append(nota)

    if not nuevas:
        return

    print(f"\n  Notas manuales a publicar: {len(nuevas)}")
    for nota in nuevas:
        nota_id = nota.get("id", "")
        # Generar _ig.jpg con nota_id como nombre de archivo
        img_local = os.path.join(base_dir, nota.get("imagen", ""))
        if os.path.exists(img_local):
            _generar_imagen_ig(img_local, nota.get("titulo", ""), nota.get("tag", ""), nota_id=nota_id)
        # Telegram
        print(f"  Manual Telegram: [{nota_id}]...")
        publicar_telegram(nota)
        # Facebook
        print(f"  Manual Facebook: [{nota_id}]...")
        publicar_facebook(nota)
        manuales_posteadas.add(nota_id)

    state["manuales_posteadas"] = list(manuales_posteadas)
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def solo_instagram():
    """Modo post-push: lee noticias.json y publica en Instagram."""
    base_dir      = os.path.dirname(__file__)
    noticias_path = os.path.join(base_dir, "noticias.json")
    try:
        with open(noticias_path, encoding="utf-8") as f:
            noticias = json.load(f)
    except Exception as e:
        print(f"  Instagram (post-push): no se pudo leer noticias.json — {e}")
        return
    tapa        = noticias.get("tapa", {})
    secundarias = noticias.get("secundarias", [])
    # Las 3 notas de tapa van a Instagram (misma regla que Telegram/Facebook)
    notas_ig    = [n for n in [tapa] + secundarias if n]

    state_path = os.path.join(base_dir, "telegram_state.json")
    try:
        with open(state_path, encoding="utf-8") as f:
            ig_state = json.load(f)
    except Exception:
        ig_state = {}

    tapa_ig_posteadas = set(ig_state.get("tapa_ig_posteadas", []))
    for nota_ig in notas_ig:
        nid = nota_ig.get("id", "")
        if nid in tapa_ig_posteadas:
            continue
        print(f"\n  Publicando tapa en Instagram (post-push)…")
        if publicar_instagram(nota_ig) and nid:
            tapa_ig_posteadas.add(nid)
    ig_state["tapa_ig_posteadas"] = list(tapa_ig_posteadas)

    print("\n  Publicando informe en Instagram (post-push)…")
    publicar_instagram_informe_nuevo()

    # publicar_instagram_informe_nuevo() escribe su propio estado en disco: recargar
    # para no pisarlo con la copia vieja (si no, el informe se repostea cada día).
    try:
        with open(state_path, encoding="utf-8") as f:
            _estado_disco = json.load(f)
        for _k, _v in _estado_disco.items():
            if _k.startswith("informes_") or _k == "ultimo_informe_instagram":
                ig_state[_k] = _v
    except Exception:
        pass

    # Secciones automáticas (ig_state ya cargado arriba)

    secciones_archivos = [
        ("deportes_feed.json", "deportes",  lambda d: d.get("principal")),
        ("negocios.json",      "negocios",  lambda d: d[0] if d else None),
        ("cultura.json",       "cultura",   lambda d: d[0] if d else None),
        ("turismo.json",       "turismo",   lambda d: d[0] if d else None),
    ]
    for archivo, clave, extractor in secciones_archivos:
        sec_path = os.path.join(base_dir, archivo)
        if not os.path.exists(sec_path):
            continue
        try:
            with open(sec_path, encoding="utf-8") as f:
                sec_data = json.load(f)
        except Exception:
            continue
        nota_sec = extractor(sec_data)
        if not nota_sec:
            continue
        sec_id = nota_sec.get("id", "")
        if not sec_id:
            continue
        if ig_state.get(f"ultimo_{clave}_instagram") == sec_id:
            continue
        print(f"\n  Publicando {clave} en Instagram (post-push)…")
        if publicar_instagram(nota_sec):
            ig_state[f"ultimo_{clave}_instagram"] = sec_id

    # Notas manuales en Instagram (fallback al campo viejo para migración)
    manuales_ig_posteadas = set(ig_state.get("manuales_ig_posteadas") or ig_state.get("manuales_posteadas", []))
    # También excluir notas que ya se postearon como sección en este mismo run
    _ya_posteadas_como_seccion = {
        ig_state.get(f"ultimo_{c}_instagram") for c in ["deportes", "negocios", "cultura", "turismo"]
    } - {None}
    manuales_ig_posteadas |= _ya_posteadas_como_seccion

    fuentes_manuales_ig = [
        ("turismo.json",       lambda d: d if isinstance(d, list) else []),
        ("deportes_feed.json", lambda d: [d.get("principal")] + d.get("secundarias", []) + d.get("row_cards", [])),
        ("negocios.json",      lambda d: d if isinstance(d, list) else []),
        ("cultura.json",       lambda d: d if isinstance(d, list) else []),
        ("guias.json",         lambda d: d if isinstance(d, list) else []),
        ("historias.json",     lambda d: d if isinstance(d, list) else []),
    ]
    for archivo, extractor_m in fuentes_manuales_ig:
        path_m = os.path.join(base_dir, archivo)
        if not os.path.exists(path_m):
            continue
        try:
            with open(path_m, encoding="utf-8") as f:
                datos_m = json.load(f)
        except Exception:
            continue
        for nota_m in extractor_m(datos_m):
            if not nota_m or not nota_m.get("postear_redes"):
                continue
            mid = nota_m.get("id", "")
            if mid and mid not in manuales_ig_posteadas:
                print(f"\n  Manual Instagram: [{mid}]…")
                if publicar_instagram(nota_m):
                    manuales_ig_posteadas.add(mid)

    ig_state["manuales_ig_posteadas"] = list(manuales_ig_posteadas)
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(ig_state, f, ensure_ascii=False, indent=2)

    print("\n  ✓ Instagram post-push listo")


def solo_facebook():
    """Postea las notas del día a Facebook sin correr el script completo.
    Deduplica con `tapa_facebook_posteadas` (telegram_state.json), igual que la
    tapa de Instagram, para que un posteo manual fuera de horario no repita lo
    ya publicado por el run de la mañana."""
    base_dir = os.path.dirname(__file__)
    try:
        with open(os.path.join(base_dir, "noticias.json"), encoding="utf-8") as f:
            noticias = json.load(f)
    except Exception as e:
        print(f"  Error leyendo noticias.json: {e}")
        return

    state_path = os.path.join(base_dir, "telegram_state.json")
    try:
        with open(state_path, encoding="utf-8") as f:
            fb_state = json.load(f)
    except Exception:
        fb_state = {}
    tapa_fb_posteadas = list(fb_state.get("tapa_facebook_posteadas", []))  # lista: conserva orden

    tapa        = noticias.get("tapa", {})
    secundarias = noticias.get("secundarias", [])
    # Solo tapa + 1ª secundaria (23/11/2026: de 5-6 posteos/día a 2-3).
    notas       = [n for n in [tapa] + secundarias[:1] if n]

    print(f"\n  Publicando notas de tapa en Facebook (con deduplicación)...")
    for nota in notas:
        nid = nota.get("id", "")
        if nid and nid in tapa_fb_posteadas:
            print(f"  → ya posteada, se omite [{nid}]")
            continue
        print(f"  → [{nid}] {nota.get('titulo','')[:60]}")
        publicar_facebook(nota)
        if nid:
            tapa_fb_posteadas.append(nid)

    # Negocios ya no se publica en Facebook (23/11/2026, menos posteos por día).

    # Persistir estado (en local; en el Action manual no se commitea, no molesta)
    fb_state["tapa_facebook_posteadas"] = list(tapa_fb_posteadas)[-300:]
    try:
        with open(state_path, "w", encoding="utf-8") as f:
            json.dump(fb_state, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

    print("\n  ✓ Facebook manual listo")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--solo-instagram":
        solo_instagram()
    elif len(sys.argv) > 1 and sys.argv[1] == "--solo-facebook":
        solo_facebook()
    else:
        main()
