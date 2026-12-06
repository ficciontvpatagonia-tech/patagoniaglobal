#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Guía 'Argentina o Chile: ¿qué Patagonia elegir?' (ES + EN), sobre la plantilla de guia-esquel.
Objetivo SEO: búsquedas en inglés 'argentina or chile patagonia', 'argentina vs chile patagonia',
'2 weeks argentina chile', 'road trip chile argentina', 'argentina chile border' (Search Console, dic 2026).
Preview local: NO toca guias.json, sitemap ni git."""
import re, os, json, html as H

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = "guia-argentina-o-chile-patagonia"
HERO = "fotos/CIUDADES/chalten-fitz-roy-atardecer.webp"
HERO_ABS = "https://globalpatagonia.org/" + HERO

EXTRA_CSS = """
    .tabla-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;}
    .gp-tabla{width:100%;border-collapse:collapse;background:white;border-radius:6px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.07);font-size:14px;}
    .gp-tabla th{background:var(--verde);color:white;text-align:left;padding:12px 14px;font-size:12px;letter-spacing:1px;text-transform:uppercase;}
    .gp-tabla td{padding:12px 14px;border-bottom:1px solid #e8e5e0;vertical-align:top;line-height:1.5;color:#2a2a2a;}
    .gp-tabla tr:last-child td{border-bottom:none;}
    .gp-tabla td:first-child{font-weight:700;color:var(--verde);}
    .respuesta-corta{background:var(--verde);color:white;border-radius:6px;padding:22px 26px;margin:0 0 36px;box-shadow:0 2px 10px rgba(0,0,0,0.12);}
    .respuesta-corta .rc-tag{font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#8ab8d4;margin-bottom:8px;}
    .respuesta-corta p{font-size:16px;line-height:1.7;margin:0 0 8px;color:rgba(255,255,255,0.92);}
    .respuesta-corta p:last-child{margin:0;}
    .ruta-card{background:white;border-radius:6px;box-shadow:0 2px 8px rgba(0,0,0,0.07);overflow:hidden;margin-bottom:22px;}
    .ruta-card img{width:100%;height:260px;object-fit:cover;display:block;}
    .ruta-head{padding:18px 22px 6px;}
    .ruta-head h3{font-family:'Playfair Display',serif;font-size:22px;color:var(--verde);margin-bottom:6px;}
    .ruta-chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:6px;}
    .ruta-chip{background:#e9f1f6;color:#1c2d3d;font-size:12px;font-weight:600;padding:4px 10px;border-radius:12px;}
    .ruta-card .gp-tabla{box-shadow:none;border-radius:0;}
    .ruta-pie{font-size:14px;color:#5a6070;padding:12px 22px 18px;line-height:1.6;}
    .faq-item{background:white;border-radius:6px;padding:18px 22px;margin-bottom:12px;box-shadow:0 2px 6px rgba(0,0,0,0.06);}
    .faq-item h3{font-family:'Playfair Display',serif;font-size:18px;color:var(--verde);margin-bottom:6px;}
    .faq-item p{font-size:15px;line-height:1.7;color:#3a3a3a;margin:0;}
    .nota-oficial{font-size:13px;color:#5a6070;background:#e9f1f6;border-left:4px solid #8ab8d4;padding:12px 16px;border-radius:3px;margin-top:14px;line-height:1.6;}
    .aviso-salud{background:#fff7e6;border:1px solid #f0d9a8;border-left:6px solid #e59500;border-radius:6px;padding:22px 24px;margin-top:6px;box-shadow:0 2px 8px rgba(0,0,0,0.05);}
    .aviso-salud h3{font-family:'Playfair Display',serif;font-size:20px;color:#7a4a00;margin-bottom:10px;}
    .aviso-salud p{font-size:15px;line-height:1.7;color:#3a3a3a;margin:0 0 10px;}
    .aviso-salud ul{margin:6px 0 12px 20px;}
    .aviso-salud li{font-size:15px;line-height:1.65;color:#3a3a3a;margin-bottom:6px;}
    .aviso-salud .fin{font-size:13px;color:#7a5a20;margin:10px 0 0;}
    @media(max-width:600px){.ruta-card img{height:190px;}}
"""

# ------------------------------------------------------------------ TEXTOS
T = {}
T["es"] = dict(
    title="¿Patagonia argentina o chilena? Cómo elegir y cómo recorrer las dos en 2 semanas — GLOBALpatagonia",
    desc="Argentina o Chile: qué lado de la Patagonia elegir según tu viaje, comparación lado a lado, dos itinerarios de 2 semanas por ambos países, los pasos de frontera y preguntas frecuentes.",
    tag="🧭 Guía de viaje · Argentina y Chile",
    h1="¿Argentina o Chile?",
    tagline="Qué Patagonia elegir, y cómo recorrer las dos en dos semanas",
    hero_alt="El Fitz Roy al atardecer sobre El Chaltén, en la Patagonia argentina",
    volver="← Inicio",
    intro="Es la pregunta que se hace casi todo el que planea su primer viaje: ¿Patagonia argentina o chilena? La respuesta corta es que no hace falta elegir. La frontera corre por la cordillera y los dos lados están a pocas horas de bus. Pero cada lado tiene su carácter, y si el tiempo es poco conviene saber qué ofrece cada uno. Esta guía te ayuda a decidir y te propone dos recorridos de dos semanas por ambos países.",
    rc_tag="La respuesta corta",
    rc=["<strong>Con una semana:</strong> elegí un lado según lo que buscás. Glaciares y caminatas de un día desde un pueblo: Argentina (El Calafate y El Chaltén). Trekking de varios días entre refugios: Chile (Torres del Paine).",
        "<strong>Con dos semanas:</strong> hacé los dos. El Calafate y Puerto Natales están a unas 4 a 7 horas de bus, frontera incluida."],
    s_comp="Argentina y Chile, lado a lado",
    comp_head=["", "🇦🇷 Patagonia argentina", "🇨🇱 Patagonia chilena"],
    comp=[
        ["Paisaje", "Estepa abierta, lagos glaciarios enormes y la cordillera al oeste. Horizontes largos y viento.", "Fiordos, bosque húmedo, volcanes y montañas que caen al mar. Más verde y más vertical."],
        ["Los íconos", "Glaciar Perito Moreno, Fitz Roy y El Chaltén, Bariloche, Ushuaia, Península Valdés.", "Torres del Paine, Carretera Austral, Chiloé, Puerto Varas y el volcán Osorno, los pingüinos de Punta Arenas."],
        ["Caminatas", "Muchos senderos de un día que salen desde el mismo pueblo, sobre todo en El Chaltén.", "Travesías de varios días con refugios y campings, como el circuito W y el O en Torres del Paine, con reserva obligatoria."],
        ["Aeropuertos de entrada", "Bariloche (BRC), El Calafate (FTE), Ushuaia (USH). Conexiones desde Buenos Aires.", "Puerto Montt (PMC), Punta Arenas (PUQ), Balmaceda (BBA). Conexiones desde Santiago."],
        ["Cómo moverse", "Distancias muy largas: conviene combinar vuelos internos con bus o auto.", "En el sur, bus y auto. En la Carretera Austral, mucho ripio y algunos tramos en transbordador."],
        ["Ideal para", "Glaciares, trekking de un día, ski en invierno, fauna marina en la costa atlántica.", "Trekking de varios días, road trip salvaje, lagos y volcanes, islas y fiordos."],
    ],
    s_quien="¿Qué lado según lo que buscás?",
    quien=[
        ("calafate-pasarelas-vista.webp", "Pasarelas frente al glaciar Perito Moreno", "Querés ver el glaciar más famoso → 🇦🇷 El Calafate", "El Perito Moreno se ve desde pasarelas a pocos metros del frente de hielo, en navegación o caminando sobre el glaciar. Es la visita más fácil de toda la Patagonia: no hace falta estar en forma. <a href='guia-calafate.html'>Guía de El Calafate →</a>"),
        ("chalten-laguna-tres-trekker.webp", "Caminante frente a la Laguna de los Tres y el Fitz Roy", "Caminatas de un día, sin carpa → 🇦🇷 El Chaltén", "Los senderos a la Laguna de los Tres y a la Laguna Torre salen del mismo pueblo. Volvés a dormir a una cama, con cerveza artesanal incluida. <a href='guia-chalten.html'>Guía de El Chaltén →</a>"),
        ("torres-del-paine-cuernos-lago.webp", "Los Cuernos del Paine sobre un lago turquesa", "Un trekking de varios días → 🇨🇱 Torres del Paine", "El circuito W (4 a 5 días) y el O (7 a 9) son de los trekkings más famosos del mundo. Hay que reservar refugios o campings con mucha anticipación. <a href='guia-torres-del-paine.html'>Guía de Torres del Paine →</a>"),
        ("puerto-varas-volcan-osorno-velero.webp", "Velero en el lago Llanquihue con el volcán Osorno de fondo", "Lagos y volcanes, viaje tranquilo → 🇦🇷 + 🇨🇱 los dos", "Bariloche y Puerto Varas están a unas 6 a 7 horas de bus. Es la forma más sencilla de conocer los dos países en una sola semana. <a href='guia-bariloche.html'>Guía de Bariloche →</a>"),
        ("../AMBIENTE/aysen-lago-bosque-cordillera.webp", "Lago y bosque en la región de Aysén, sobre la Carretera Austral", "Un road trip salvaje → 🇨🇱 Carretera Austral", "Más de 1.200 km de bosques, ríos y glaciares, con pueblos chicos y largos tramos de ripio. Pide al menos dos semanas solo para ella."),
        ("ushuaia-beagle-faro-eclaireures.webp", "Faro Les Éclaireurs en el canal Beagle", "Llegar al fin del mundo → 🇦🇷 Ushuaia", "La ciudad más austral del mundo, entre la montaña y el canal Beagle. Se combina con un vuelo desde El Calafate o por tierra desde Punta Arenas. <a href='guia-ushuaia.html'>Guía de Ushuaia →</a>"),
    ],
    s_rutas="Dos semanas por los dos países",
    rutas_intro="Dos recorridos de 14 días que cruzan la frontera una sola vez y terminan en un aeropuerto distinto del de llegada. Así no hay que volver sobre tus pasos.",
    ruta_cols=["Días", "Dónde", "Qué hacer"],
    rutas=[
        dict(img="torres-del-paine-hero.webp", alt="Las Torres del Paine sobre la laguna al amanecer",
             h="Ruta 1 · Glaciares y Torres (sur)",
             chips=["14 días", "El Calafate → Punta Arenas", "1 cruce de frontera", "Para caminantes"],
             filas=[["1 a 3", "El Calafate 🇦🇷", "Glaciar Perito Moreno: pasarelas y navegación. Laguna Nimez."],
                    ["4 a 6", "El Chaltén 🇦🇷", "Laguna de los Tres y Laguna Torre. Bus desde El Calafate: unos 215 km, cerca de 3 horas."],
                    ["7", "El Calafate 🇦🇷", "Vuelta y noche de descanso antes de cruzar."],
                    ["8", "Puerto Natales 🇨🇱", "Bus con cruce de frontera, 4 a 7 horas. Compras para el trekking."],
                    ["9 a 12", "Torres del Paine 🇨🇱", "Circuito W, con refugios o campings reservados."],
                    ["13", "Punta Arenas 🇨🇱", "Bus de unas 3 horas. Paseo por la ciudad y el estrecho de Magallanes."],
                    ["14", "Punta Arenas 🇨🇱", "Pingüinera en temporada y vuelo de salida."]],
             pie="¿Preferís terminar en Ushuaia? Mirá el <a href='guia-circuito-austral.html'>Circuito Austral de 12 días</a>, que sigue por tierra hasta el fin del mundo."),
        dict(img="bariloche-llao-llao-panoramica.webp", alt="Panorámica del Llao Llao y los lagos de Bariloche",
             h="Ruta 2 · Lagos y volcanes (norte)",
             chips=["14 días", "Bariloche → Puerto Montt", "1 cruce de frontera", "Viaje tranquilo"],
             filas=[["1 a 4", "Bariloche 🇦🇷", "Circuito Chico, Llao Llao, lago Nahuel Huapi y cerros con vista."],
                    ["5", "Villa La Angostura 🇦🇷", "Bosque de Arrayanes y el camino de los lagos."],
                    ["6", "Puerto Varas 🇨🇱", "Cruce por el paso Cardenal Samoré: unas 6 a 7 horas de bus desde Bariloche. O el Cruce Andino por los lagos (ver abajo)."],
                    ["7 a 9", "Puerto Varas 🇨🇱", "Volcán Osorno, saltos del Petrohué, Frutillar y el lago Llanquihue."],
                    ["10 a 12", "Chiloé 🇨🇱", "Transbordador por el canal de Chacao. Palafitos de Castro e iglesias de madera, Patrimonio de la Humanidad."],
                    ["13 y 14", "Puerto Montt 🇨🇱", "Mariscos en Angelmó y vuelo de salida."]],
             pie="Con más tiempo, desde Puerto Montt arranca la Carretera Austral hacia el sur."),
    ],
    s_cruce="Cruce Andino: la frontera por los lagos",
    cruce="Entre Bariloche y Puerto Varas hay una alternativa al bus: el Cruce Andino, que combina tramos en bus con tres navegaciones, por los lagos Nahuel Huapi, Frías y Todos los Santos. Dura unas 12 a 13 horas y se contrata con el operador. Cuesta bastante más que el bus, pero el viaje en sí se convierte en una excursión.",
    s_pasos="Los pasos de frontera para viajeros",
    pasos_head=["Paso", "Une", "Sirve para"],
    pasos=[
        ["Cardenal Samoré", "Villa La Angostura 🇦🇷 – Osorno 🇨🇱", "Bariloche ↔ Puerto Varas y Puerto Montt en bus o auto. Asfaltado; en invierno puede cerrar por nieve."],
        ["Pérez Rosales (Cruce Andino)", "Puerto Frías 🇦🇷 – Peulla 🇨🇱", "El cruce por los lagos, con operador."],
        ["Futaleufú", "Trevelin y Esquel 🇦🇷 – Futaleufú 🇨🇱", "Entrar a la Carretera Austral norte desde Argentina."],
        ["Río Jeinimeni", "Los Antiguos 🇦🇷 – Chile Chico 🇨🇱", "Lago General Carrera y la Carretera Austral sur."],
        ["Río Don Guillermo", "El Calafate 🇦🇷 – Cerro Castillo 🇨🇱", "El Calafate ↔ Torres del Paine y Puerto Natales. Es el que usan los buses."],
        ["Dorotea", "Río Turbio 🇦🇷 – Puerto Natales 🇨🇱", "Alternativa para llegar a Puerto Natales."],
        ["Integración Austral", "Río Gallegos 🇦🇷 – Punta Arenas 🇨🇱", "El paso más transitado del sur, por la ruta 3."],
        ["San Sebastián", "Tierra del Fuego, entre los dos países", "Punta Arenas ↔ Ushuaia por tierra."],
    ],
    pasos_nota="Horarios y estado de los pasos cambian con la temporada y el clima. Consultá siempre los sitios oficiales antes de salir: pasos internacionales en argentina.gob.ar y en el Servicio Nacional de Aduanas de Chile.",
    s_frontera="Qué saber antes de cruzar",
    frontera=[
        "<strong>Documentos:</strong> pasaporte o el documento válido para tu nacionalidad. Los requisitos de visa dependen del país de origen: revisalos antes del viaje.",
        "<strong>Comida:</strong> Chile controla con mucho rigor el ingreso de alimentos. No lleves fruta fresca, carne, lácteos, miel ni semillas, y declará todo lo que tengas. Las multas son altas.",
        "<strong>Auto alquilado:</strong> para cruzar hace falta un permiso de la empresa, pedido con días de anticipación. No todas lo dan. Ver los detalles en el <a href='guia-circuito-austral.html'>Circuito Austral</a>.",
        "<strong>Dinero:</strong> son dos monedas, el peso argentino y el peso chileno. Llevá algo de efectivo de cada país para los pueblos chicos.",
        "<strong>Tiempo en frontera:</strong> en temporada alta las filas pueden ser largas. Dejá margen en el día del cruce.",
        "<strong>Señal:</strong> en la ruta y en los parques casi no hay conexión. Descargá mapas sin conexión antes de salir.",
    ],
    s_cuando="¿Cuándo ir?",
    cuando=[("Nov · Dic", "Inicio de temporada", "Días largos, menos gente y mejores precios. Viento fuerte en el sur."),
            ("Ene · Feb", "Pleno verano", "El mejor clima y todo abierto, pero es temporada alta: reservá vuelos, buses y alojamiento con tiempo."),
            ("Mar · Abr", "Otoño", "Bosques rojizos y menos visitantes. Hay menos salidas de buses y barcos.")],
    cuando_nota="En invierno (junio a septiembre) los dos países tienen centros de ski. Ver la <a href='ski-patagonia-2026.html'>guía de ski en la Patagonia</a>.",
    s_faq="Preguntas frecuentes",
    faq=[
        ("¿Es mejor la Patagonia argentina o la chilena?", "Ninguna es mejor: son distintas. Argentina tiene los glaciares más accesibles y el trekking de un día en El Chaltén. Chile tiene Torres del Paine, los fiordos y la Carretera Austral. Si podés, combiná las dos."),
        ("¿Se pueden recorrer las dos en dos semanas?", "Sí. Dos semanas alcanzan para una de las dos rutas de esta guía: glaciares y Torres del Paine en el sur, o lagos y volcanes en el norte. Hacer las dos en el mismo viaje necesita al menos tres semanas."),
        ("¿Cuál es el cruce más fácil entre Argentina y Chile?", "En el sur, El Calafate–Puerto Natales por el paso Río Don Guillermo, con buses diarios en temporada. En el norte, Bariloche–Puerto Varas por el paso Cardenal Samoré."),
        ("¿A qué aeropuerto conviene llegar?", "Para el sur, El Calafate (FTE) o Punta Arenas (PUQ). Para el norte, Bariloche (BRC) o Puerto Montt (PMC). Llegar por un país y salir por el otro ahorra días de viaje."),
        ("¿Se puede cruzar la frontera con un auto alquilado?", "Sí, con un permiso que se pide a la empresa con anticipación y un costo extra. No todas las empresas ni todos los autos lo permiten, y en general hay que devolver el auto en el país donde se alquiló."),
        ("¿Cuál es el mejor mes para viajar?", "De noviembre a marzo para trekking y días largos. Diciembre y marzo combinan buen clima con menos gente que enero y febrero."),
    ],
    s_salud="Exigencia física y preparación",
    salud_h="⚠️ Antes de reservar, evaluá si estás en condiciones",
    salud_p="Los dos recorridos tienen muchas horas de viaje por tierra, y la ruta sur incluye caminatas largas en El Chaltén y Torres del Paine, con viento fuerte y clima que cambia rápido. Los servicios médicos quedan lejos en varios tramos.",
    salud=["<strong>Hacete un control médico completo antes de viajar</strong> y consultá si tu estado de salud es adecuado para caminatas largas. Es especialmente importante si tenés problemas cardíacos o de presión, respiratorios, de rodillas o columna, diabetes, o si tomás medicación.",
           "<strong>Entrená con anticipación:</strong> caminatas largas con mochila y cuestas durante varias semanas.",
           "<strong>Considerá ir con guía habilitado</strong>, sobre todo si no tenés experiencia o si viajás fuera de temporada.",
           "<strong>Contratá un seguro de viaje con cobertura médica y de rescate</strong> que incluya trekking."],
    salud_fin="Esta guía es informativa y no reemplaza la opinión de un médico ni de un guía profesional.",
    rel_t="También te puede interesar",
    rel=[("guia-patagonia-argentina-chile", "CIUDADES/calafate-glaciar-aereo-atardecer.webp", "Patagonia argentina y chilena: guía para recorrer los dos países"),
         ("guia-circuito-austral", "CIUDADES/calafate-glaciar-tempanos-aereo.webp", "Circuito Austral: 12 días de El Calafate a Ushuaia"),
         ("guia-torres-del-paine", "CIUDADES/torres-del-paine-hero.webp", "Torres del Paine: circuitos W y O, glaciares y fauna")],
    rel_tag="Guías",
    mas="← Más guías en GLOBALpatagonia",
)

T["en"] = dict(
    title="Argentina or Chile Patagonia? How to Choose — and a 2-Week Itinerary Through Both — GLOBALpatagonia",
    desc="Argentina vs Chile Patagonia: which side to visit for your trip, a side-by-side comparison, two 2-week road trip itineraries through both countries, the border crossings and FAQs.",
    tag="🧭 Travel Guide · Argentina & Chile",
    h1="Argentina or Chile?",
    tagline="Which Patagonia to choose, and how to see both in two weeks",
    hero_alt="Mount Fitz Roy at sunset above El Chaltén, in Argentine Patagonia",
    volver="← Home",
    intro="It is the question almost everyone asks when planning a first trip: Argentine or Chilean Patagonia? The short answer is that you don't have to choose. The border runs along the Andes, and the two sides are only a few hours apart by bus. But each side has its own character, and if your time is limited it helps to know what each one offers. This guide helps you decide and suggests two two-week routes through both countries.",
    rc_tag="The short answer",
    rc=["<strong>One week:</strong> pick one side based on what you want. Glaciers and day hikes from a town: Argentina (El Calafate and El Chaltén). A multi-day trek between refuges: Chile (Torres del Paine).",
        "<strong>Two weeks:</strong> do both. El Calafate and Puerto Natales are about 4 to 7 hours apart by bus, border included."],
    s_comp="Argentina vs Chile, side by side",
    comp_head=["", "🇦🇷 Argentine Patagonia", "🇨🇱 Chilean Patagonia"],
    comp=[
        ["Landscape", "Open steppe, huge glacial lakes and the Andes to the west. Long horizons and wind.", "Fjords, rainforest, volcanoes and mountains dropping into the sea. Greener and more vertical."],
        ["Highlights", "Perito Moreno Glacier, Fitz Roy and El Chaltén, Bariloche, Ushuaia, Península Valdés.", "Torres del Paine, the Carretera Austral, Chiloé, Puerto Varas and Osorno Volcano, the penguins of Punta Arenas."],
        ["Hiking", "Plenty of day hikes that start right from town, especially in El Chaltén.", "Multi-day treks with refuges and campsites, like the W and O circuits in Torres del Paine, with mandatory bookings."],
        ["Gateway airports", "Bariloche (BRC), El Calafate (FTE), Ushuaia (USH). Connections via Buenos Aires.", "Puerto Montt (PMC), Punta Arenas (PUQ), Balmaceda (BBA). Connections via Santiago."],
        ["Getting around", "Very long distances: combine domestic flights with buses or a car.", "Buses and cars in the south. On the Carretera Austral, lots of gravel and a few ferry sections."],
        ["Best for", "Glaciers, day hikes, winter skiing, marine wildlife on the Atlantic coast.", "Multi-day trekking, wild road trips, lakes and volcanoes, islands and fjords."],
    ],
    s_quien="Which side for your kind of trip?",
    quien=[
        ("calafate-pasarelas-vista.webp", "Walkways facing the Perito Moreno Glacier", "You want the most famous glacier → 🇦🇷 El Calafate", "Perito Moreno can be seen from walkways a short distance from the ice front, by boat, or by walking on the glacier itself. It is the easiest visit in all of Patagonia: no fitness required. <a href='guia-calafate-en.html'>El Calafate guide →</a>"),
        ("chalten-laguna-tres-trekker.webp", "Hiker facing Laguna de los Tres and Fitz Roy", "Day hikes, no tent → 🇦🇷 El Chaltén", "The trails to Laguna de los Tres and Laguna Torre start in the village itself. You sleep in a bed every night, craft beer included. <a href='guia-chalten-en.html'>El Chaltén guide →</a>"),
        ("torres-del-paine-cuernos-lago.webp", "The Cuernos del Paine above a turquoise lake", "A multi-day trek → 🇨🇱 Torres del Paine", "The W circuit (4 to 5 days) and the O (7 to 9) are among the most famous treks in the world. Refuges or campsites must be booked well in advance. <a href='guia-torres-del-paine-en.html'>Torres del Paine guide →</a>"),
        ("puerto-varas-volcan-osorno-velero.webp", "Sailboat on Lake Llanquihue with Osorno Volcano behind", "Lakes and volcanoes, an easy trip → 🇦🇷 + 🇨🇱 both", "Bariloche and Puerto Varas are about 6 to 7 hours apart by bus. It is the simplest way to see both countries in a single week. <a href='guia-bariloche-en.html'>Bariloche guide →</a>"),
        ("../AMBIENTE/aysen-lago-bosque-cordillera.webp", "Lake and forest in the Aysén region, along the Carretera Austral", "A wild road trip → 🇨🇱 Carretera Austral", "More than 1,200 km of forests, rivers and glaciers, with small villages and long gravel stretches. It needs at least two weeks on its own."),
        ("ushuaia-beagle-faro-eclaireures.webp", "Les Éclaireurs Lighthouse in the Beagle Channel", "Reaching the end of the world → 🇦🇷 Ushuaia", "The southernmost city in the world, between the mountains and the Beagle Channel. Combine it with a flight from El Calafate or overland from Punta Arenas. <a href='guia-ushuaia-en.html'>Ushuaia guide →</a>"),
    ],
    s_rutas="Two weeks through both countries",
    rutas_intro="Two 14-day routes that cross the border only once and end at a different airport from the one you arrive at, so you never have to backtrack.",
    ruta_cols=["Days", "Where", "What to do"],
    rutas=[
        dict(img="torres-del-paine-hero.webp", alt="The Torres del Paine above the lagoon at sunrise",
             h="Route 1 · Glaciers and Towers (south)",
             chips=["14 days", "El Calafate → Punta Arenas", "1 border crossing", "For hikers"],
             filas=[["1 to 3", "El Calafate 🇦🇷", "Perito Moreno Glacier: walkways and boat trip. Laguna Nimez."],
                    ["4 to 6", "El Chaltén 🇦🇷", "Laguna de los Tres and Laguna Torre. Bus from El Calafate: about 215 km, around 3 hours."],
                    ["7", "El Calafate 🇦🇷", "Back for a rest night before crossing."],
                    ["8", "Puerto Natales 🇨🇱", "Bus with a border crossing, 4 to 7 hours. Shopping for the trek."],
                    ["9 to 12", "Torres del Paine 🇨🇱", "The W circuit, with refuges or campsites booked."],
                    ["13", "Punta Arenas 🇨🇱", "About 3 hours by bus. Walk around the city and the Strait of Magellan."],
                    ["14", "Punta Arenas 🇨🇱", "Penguin colony in season and flight out."]],
             pie="Rather finish in Ushuaia? See the <a href='guia-circuito-austral-en.html'>12-day Austral Circuit</a>, which continues overland to the end of the world."),
        dict(img="bariloche-llao-llao-panoramica.webp", alt="Panoramic view of Llao Llao and the lakes of Bariloche",
             h="Route 2 · Lakes and volcanoes (north)",
             chips=["14 days", "Bariloche → Puerto Montt", "1 border crossing", "Easy pace"],
             filas=[["1 to 4", "Bariloche 🇦🇷", "Circuito Chico, Llao Llao, Lake Nahuel Huapi and viewpoint hills."],
                    ["5", "Villa La Angostura 🇦🇷", "The Arrayanes Forest and the Seven Lakes area."],
                    ["6", "Puerto Varas 🇨🇱", "Cross at Cardenal Samoré Pass: about 6 to 7 hours by bus from Bariloche. Or take the Andean Lakes Crossing (see below)."],
                    ["7 to 9", "Puerto Varas 🇨🇱", "Osorno Volcano, Petrohué Falls, Frutillar and Lake Llanquihue."],
                    ["10 to 12", "Chiloé 🇨🇱", "Ferry across the Chacao Channel. Stilt houses in Castro and wooden churches, a UNESCO World Heritage Site."],
                    ["13 and 14", "Puerto Montt 🇨🇱", "Seafood at Angelmó and flight out."]],
             pie="With more time, the Carretera Austral starts south from Puerto Montt."),
    ],
    s_cruce="The Andean Lakes Crossing",
    cruce="Between Bariloche and Puerto Varas there is an alternative to the bus: the Cruce Andino (Andean Lakes Crossing), which combines bus legs with three boat trips across lakes Nahuel Huapi, Frías and Todos los Santos. It takes about 12 to 13 hours and is booked with the operator. It costs much more than the bus, but the journey itself becomes the excursion.",
    s_pasos="Border crossings for travelers",
    pasos_head=["Crossing", "Connects", "Use it for"],
    pasos=[
        ["Cardenal Samoré", "Villa La Angostura 🇦🇷 – Osorno 🇨🇱", "Bariloche ↔ Puerto Varas and Puerto Montt by bus or car. Paved; may close for snow in winter."],
        ["Pérez Rosales (Lakes Crossing)", "Puerto Frías 🇦🇷 – Peulla 🇨🇱", "The lake crossing, with an operator."],
        ["Futaleufú", "Trevelin and Esquel 🇦🇷 – Futaleufú 🇨🇱", "Entering the northern Carretera Austral from Argentina."],
        ["Río Jeinimeni", "Los Antiguos 🇦🇷 – Chile Chico 🇨🇱", "Lake General Carrera and the southern Carretera Austral."],
        ["Río Don Guillermo", "El Calafate 🇦🇷 – Cerro Castillo 🇨🇱", "El Calafate ↔ Torres del Paine and Puerto Natales. The one buses use."],
        ["Dorotea", "Río Turbio 🇦🇷 – Puerto Natales 🇨🇱", "An alternative route into Puerto Natales."],
        ["Integración Austral", "Río Gallegos 🇦🇷 – Punta Arenas 🇨🇱", "The busiest crossing in the south, on Route 3."],
        ["San Sebastián", "Tierra del Fuego, between both countries", "Punta Arenas ↔ Ushuaia overland."],
    ],
    pasos_nota="Opening hours and road conditions change with the season and the weather. Always check the official sites before you set off: international crossings on argentina.gob.ar and Chile's National Customs Service.",
    s_frontera="What to know before crossing",
    frontera=[
        "<strong>Documents:</strong> your passport or the valid document for your nationality. Visa requirements depend on where you are from: check them before your trip.",
        "<strong>Food:</strong> Chile is very strict about food imports. Do not carry fresh fruit, meat, dairy, honey or seeds, and declare everything you have. Fines are high.",
        "<strong>Rental car:</strong> you need a permit from the rental company, requested days in advance. Not all of them grant it. Details in the <a href='guia-circuito-austral-en.html'>Austral Circuit</a>.",
        "<strong>Money:</strong> there are two currencies, the Argentine peso and the Chilean peso. Carry some cash of each for small towns.",
        "<strong>Time at the border:</strong> queues can be long in high season. Leave some slack on crossing day.",
        "<strong>Signal:</strong> there is almost no coverage on the road and in the parks. Download offline maps before you go.",
    ],
    s_cuando="When to go?",
    cuando=[("Nov · Dec", "Start of the season", "Long days, fewer people and better prices. Strong wind in the south."),
            ("Jan · Feb", "High summer", "The best weather and everything open, but it is high season: book flights, buses and lodging early."),
            ("Mar · Apr", "Autumn", "Red forests and fewer visitors. Fewer bus and boat departures.")],
    cuando_nota="In winter (June to September) both countries have ski resorts. See the <a href='ski-patagonia-2026-en.html'>Patagonia ski guide</a>.",
    s_faq="Frequently asked questions",
    faq=[
        ("Is Patagonia better in Argentina or Chile?", "Neither is better: they are different. Argentina has the most accessible glaciers and the day hikes of El Chaltén. Chile has Torres del Paine, the fjords and the Carretera Austral. If you can, combine both."),
        ("Can you see Argentina and Chile Patagonia in two weeks?", "Yes. Two weeks are enough for one of the two routes in this guide: glaciers and Torres del Paine in the south, or lakes and volcanoes in the north. Doing both in the same trip needs at least three weeks."),
        ("What is the easiest border crossing between Argentina and Chile?", "In the south, El Calafate–Puerto Natales via the Río Don Guillermo crossing, with daily buses in season. In the north, Bariloche–Puerto Varas via Cardenal Samoré Pass."),
        ("Which airport should I fly into?", "For the south, El Calafate (FTE) or Punta Arenas (PUQ). For the north, Bariloche (BRC) or Puerto Montt (PMC). Flying into one country and out of the other saves days of travel."),
        ("Can I drive a rental car across the border?", "Yes, with a permit requested from the rental company in advance, at an extra cost. Not every company or car allows it, and the car usually has to be returned in the country where you rented it."),
        ("What is the best month to visit?", "November to March for hiking and long days. December and March combine good weather with fewer people than January and February."),
    ],
    s_salud="Physical demands and preparation",
    salud_h="⚠️ Before you book, make sure you are fit for it",
    salud_p="Both routes involve many hours of overland travel, and the southern route includes long hikes in El Chaltén and Torres del Paine, with strong wind and weather that changes fast. Medical services are far away on several stretches.",
    salud=["<strong>Get a full medical check-up before you travel</strong> and ask whether your health is suitable for long hikes. This is especially important if you have heart or blood pressure problems, respiratory, knee or back problems, diabetes, or take medication.",
           "<strong>Train in advance:</strong> long walks with a backpack and hills for several weeks.",
           "<strong>Consider going with a licensed guide</strong>, especially if you lack experience or travel off-season.",
           "<strong>Get travel insurance with medical and rescue cover</strong> that includes trekking."],
    salud_fin="This guide is for information only and does not replace the advice of a doctor or a professional guide.",
    rel_t="You may also like",
    rel=[("guia-patagonia-argentina-chile-en", "CIUDADES/calafate-glaciar-aereo-atardecer.webp", "Patagonia Argentina Chile Travel: How to Visit Both Countries in One Trip"),
         ("guia-circuito-austral-en", "CIUDADES/calafate-glaciar-tempanos-aereo.webp", "Austral Circuit: 12 days from El Calafate to Ushuaia"),
         ("guia-torres-del-paine-en", "CIUDADES/torres-del-paine-hero.webp", "Torres del Paine: W and O circuits, glaciers and wildlife")],
    rel_tag="Guides",
    mas="← More guides at GLOBALpatagonia",
)

# ------------------------------------------------------------------ ARMADO
def body(lang):
    t = T[lang]
    sfx = "" if lang == "es" else "-" + lang
    o = []
    o.append(f'''<div class="hero">
  <img src="../{HERO}" alt="{t["hero_alt"]}"/>
  <div class="hero-overlay">
    <div class="hero-tag">{t["tag"]}</div>
    <h1 class="hero-titulo">{t["h1"]}</h1>
    <div class="hero-tagline">{t["tagline"]}</div>
  </div>
</div>

<div class="container">
  <a href="../" class="volver">{t["volver"]}</a>
    <div class="lang-switcher">
      <a href="{SLUG}.html"{' class="active"' if lang=="es" else ""}>ES</a>
      <a href="{SLUG}-en.html"{' class="active"' if lang=="en" else ""}>EN</a>
    </div>

  <p class="guia-intro">{t["intro"]}</p>

  <div class="respuesta-corta">
    <div class="rc-tag">{t["rc_tag"]}</div>
    {"".join(f"<p>{p}</p>" for p in t["rc"])}
  </div>
''')
    # comparación
    h = t["comp_head"]
    filas = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in t["comp"])
    o.append(f'''
  <div class="guia-seccion">
    <h2>{t["s_comp"]}</h2>
    <div class="tabla-scroll"><table class="gp-tabla">
      <thead><tr><th>{h[0]}</th><th>{h[1]}</th><th>{h[2]}</th></tr></thead>
      <tbody>{filas}</tbody>
    </table></div>
  </div>
''')
    # según lo que buscás
    items = ""
    for src, alt, hh, p in t["quien"]:
        items += f'''    <div class="guia-item">
      <div class="foto-ratio"><img src="../fotos/CIUDADES/{src}" alt="{alt}" loading="lazy"/></div>
      <div class="guia-item-body"><h3>{hh}</h3><p>{p}</p></div>
    </div>
'''
    o.append(f'''
  <div class="guia-seccion">
    <h2>{t["s_quien"]}</h2>
{items}  </div>
''')
    # rutas
    rr = ""
    c = t["ruta_cols"]
    for r in t["rutas"]:
        chips = "".join(f'<span class="ruta-chip">{x}</span>' for x in r["chips"])
        fl = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in r["filas"])
        rr += f'''    <div class="ruta-card">
      <img src="../fotos/CIUDADES/{r["img"]}" alt="{r["alt"]}" loading="lazy"/>
      <div class="ruta-head"><h3>{r["h"]}</h3><div class="ruta-chips">{chips}</div></div>
      <div class="tabla-scroll"><table class="gp-tabla"><thead><tr><th>{c[0]}</th><th>{c[1]}</th><th>{c[2]}</th></tr></thead><tbody>{fl}</tbody></table></div>
      <div class="ruta-pie">{r["pie"]}</div>
    </div>
'''
    o.append(f'''
  <div class="guia-seccion">
    <h2>{t["s_rutas"]}</h2>
    <p class="guia-texto" style="font-size:16px;line-height:1.75;margin-bottom:18px;">{t["rutas_intro"]}</p>
{rr}  </div>

  <div class="guia-seccion">
    <h2>{t["s_cruce"]}</h2>
    <div class="guia-item guia-item-noimg"><p>{t["cruce"]}</p></div>
  </div>
''')
    # pasos
    ph = t["pasos_head"]
    pf = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in t["pasos"])
    cons = "".join(f'<div class="consejo-item">{x}</div>' for x in t["frontera"])
    o.append(f'''
  <div class="guia-seccion">
    <h2>{t["s_pasos"]}</h2>
    <div class="tabla-scroll"><table class="gp-tabla">
      <thead><tr><th>{ph[0]}</th><th>{ph[1]}</th><th>{ph[2]}</th></tr></thead>
      <tbody>{pf}</tbody>
    </table></div>
    <div class="nota-oficial">{t["pasos_nota"]}</div>
  </div>

  <div class="guia-seccion">
    <h2>{t["s_frontera"]}</h2>
    <div class="consejo-grid">{cons}</div>
  </div>
''')
    cards = "".join(f'''<div class="cuando-card"><div class="mes">{m}</div><div class="titulo-cuando">{tt}</div><p>{p}</p></div>''' for m, tt, p in t["cuando"])
    faq = "".join(f'<div class="faq-item"><h3>{q}</h3><p>{a}</p></div>' for q, a in t["faq"])
    sal = "".join(f"<li>{x}</li>" for x in t["salud"])
    rel = "".join(f'''
      <a class="rel-card" href="/notas/{i}.html">
        <img class="rel-img" src="https://globalpatagonia.org/fotos/{im}" alt="{tt}" loading="lazy"/>
        <div class="rel-body"><div class="rel-tag">{t["rel_tag"]}</div><div class="rel-titulo">{tt}</div></div>
      </a>''' for i, im, tt in t["rel"])
    o.append(f'''
  <div class="guia-seccion">
    <h2>{t["s_cuando"]}</h2>
    <div class="cuando-grid">{cards}</div>
    <div class="nota-oficial">{t["cuando_nota"]}</div>
  </div>

  <div class="guia-seccion">
    <h2>{t["s_faq"]}</h2>
    {faq}
  </div>

  <div class="guia-seccion">
    <h2>{t["s_salud"]}</h2>
    <div class="aviso-salud">
      <h3>{t["salud_h"]}</h3>
      <p>{t["salud_p"]}</p>
      <ul>{sal}</ul>
      <p class="fin">{t["salud_fin"]}</p>
    </div>
  </div>

  <div class="relacionadas">
    <div class="relacionadas-titulo">{t["rel_t"]}</div>
    <div class="relacionadas-grid">{rel}
    </div>
  </div>

  <div class="compartir-bloque" id="compartir-bloque"></div>
  <a href="../#sec-turismo" class="ver-mas">{t["mas"]}</a>
</div>

''')
    return "".join(o)


def head(lang):
    t = T[lang]
    sfx = "" if lang == "es" else "-" + lang
    src = open(f"{BASE}/notas/guia-esquel{sfx}.html", encoding="utf-8").read()
    hd = src[:src.index('<div class="hero">')]
    old_t = re.search(r"<title>(.*?)</title>", hd).group(1)
    old_d = re.search(r'<meta name="description" content="(.*?)"/>', hd).group(1)
    hd = hd.replace(old_t, H.escape(t["title"], quote=False)).replace(old_d, H.escape(t["desc"]))
    hd = hd.replace("guia-esquel", SLUG)
    hd = re.sub(r"https://globalpatagonia\.org/fotos/CIUDADES/esquel-trochita-nieve\.(webp|jpg)", HERO_ABS, hd)
    # hreflang: solo ES y EN existen
    hd = re.sub(r'\s*<link rel="alternate" hreflang="(pt|zh-Hans)"[^>]*/>', "", hd)
    url = f"https://globalpatagonia.org/notas/{SLUG}{sfx}.html"
    art = {"@context": "https://schema.org", "@type": "Article", "headline": t["title"].split(" — ")[0],
           "description": t["desc"], "image": HERO_ABS, "url": url, "inLanguage": lang,
           "author": {"@type": "Organization", "name": "GLOBALpatagonia"},
           "publisher": {"@type": "NewsMediaOrganization", "name": "GLOBALpatagonia", "url": "https://globalpatagonia.org/"}}
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}
    ld = ('<script type="application/ld+json">' + json.dumps(art, ensure_ascii=False) + '</script>\n  '
          '<script type="application/ld+json">' + json.dumps(faq, ensure_ascii=False) + '</script>')
    hd = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: ld, hd, count=1, flags=re.S)
    hd = hd.replace("  </style>", EXTRA_CSS + "  </style>", 1)
    assert "Esquel" not in hd and "esquel" not in hd, re.findall(r".{40}[Ee]squel.{40}", hd)
    return hd, src[src.index('<div class="divider-footer">'):]


if __name__ == "__main__":
    import sys
    destino = sys.argv[1] if len(sys.argv) > 1 else f"{BASE}/notas"
    for lang in ("es", "en"):
        hd, tail = head(lang)
        out = hd + body(lang) + tail
        sfx = "" if lang == "es" else "-" + lang
        p = f"{destino}/{SLUG}{sfx}.html"
        open(p, "w", encoding="utf-8").write(out)
        print("OK", p, len(out))
