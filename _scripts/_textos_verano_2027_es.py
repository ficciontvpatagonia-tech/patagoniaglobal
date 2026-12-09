# -*- coding: utf-8 -*-
"""Textos ES de las 3 guías de verano 2027 (playas, ballenas/Valdés, lagos). Los usa _gen_verano_2027_es.py."""


def playas(G):
    c = G.card
    cuerpo = ""
    cuerpo += G.seccion("Las playas, de un vistazo", G.tabla(
        ["Playa", "Dónde", "Ideal para", "Desde la ciudad más cercana"],
        [
            ["El Cóndor", "Río Negro 🇦🇷", "Familias, acantilados, loros barranqueros", "30 km de Viedma"],
            ["Bahía Rosas y Bahía Creek", "Río Negro 🇦🇷", "Pesca de costa y playas casi vacías", "90 km de Viedma o más, con ripio"],
            ["Las Grutas", "Río Negro 🇦🇷", "El agua más templada de la Patagonia, vida de balneario", "En San Antonio Oeste"],
            ["Playas Doradas", "Río Negro 🇦🇷", "Tranquilidad, arena clara, golfo San Matías", "28 km de Sierra Grande"],
            ["Puerto Madryn", "Chubut 🇦🇷", "Ciudad con playa, buceo y snorkel con lobos marinos", "Centro de la ciudad"],
            ["Playa Unión", "Chubut 🇦🇷", "Olas, surf y toninas overas", "6 km de Rawson"],
            ["Camarones y Cabo Dos Bahías", "Chubut 🇦🇷", "Calas de agua clara, pingüinos y guanacos", "262 km de Rawson"],
            ["Rada Tilly", "Chubut 🇦🇷", "Bajadas amplias y lobería · <strong>hoy con aviso por el derrame</strong>", "15 km de Comodoro Rivadavia"],
        ],
        "Distancias aproximadas por ruta. En toda la costa atlántica patagónica las mareas son grandes: antes de bajar a una playa con acantilados, mirá la tabla de mareas del día."))

    cuerpo += G.seccion("¿Cuándo ir?", G.cuando([
        ("Diciembre", "Arranque de temporada", "Días larguísimos, poca gente y precios más bajos. El agua todavía está fría y el viento se hace sentir."),
        ("Enero · Febrero", "Temporada alta", "El agua más templada del año, todos los paradores abiertos y fiestas populares. Hay que reservar con tiempo, sobre todo en Las Grutas y Puerto Madryn."),
        ("Marzo", "El secreto del verano", "Menos gente, mar calmo muchos días y luz dorada. En Península Valdés empiezan las orcas."),
    ]))

    cuerpo += G.seccion("Río Negro: el golfo San Matías",
        c("costa-rio-negro-playa-acantilados.webp", "Playa ancha y acantilados blancos sobre el golfo San Matías, en la costa de Río Negro", "El Cóndor",
          ["🏖️ 30 km de Viedma", "🦜 Loros barranqueros", "🗼 Faro Río Negro"],
          "Es la primera gran playa de la costa patagónica viniendo del norte y la puerta del Camino de la Costa. Tiene playa ancha, acantilados donde anida la colonia de loros barranqueros más grande que se conoce y el faro Río Negro, señalado como el más antiguo de la Patagonia. Hacia el oeste, por la Ruta 1, aparece la lobería de Punta Bermeja, con lobos marinos de un pelo a pocos metros del mirador.",
          "<strong>Actividades:</strong> playa en familia, caminatas por el acantilado, la lobería de Punta Bermeja, pesca de costa y atardeceres sobre el mar.") +
        G.card(None, "", "Bahía Rosas y Bahía Creek",
          ["🎣 Pesca de costa", "🛣️ Ripio", "🏕️ Sin multitudes"],
          "Siguiendo el Camino de la Costa hacia el oeste aparecen playas casi vacías, con pocos servicios y mucho cielo. Bahía Rosas, a unos 90 km de Viedma, tiene aguas profundas muy buscadas para la pesca de costa. Es un tramo para ir con el tanque lleno, agua y la idea de estar solos.",
          "<strong>Ojo:</strong> buena parte del camino es de ripio y la señal de celular es escasa. Avisá a alguien a dónde vas.") +
        c("las-grutas-playa-temporada.webp", "La playa de Las Grutas llena de gente en temporada, al pie del acantilado", "Las Grutas",
          ["🌡️ El agua más templada", "🌊 Mareas de varios metros", "🏙️ Balneario completo"],
          "Es el balneario más concurrido de la Patagonia y tiene una razón: en pleno verano el agua del golfo San Matías suele rondar los 20 °C, mucho más que en el resto de la costa. Las grutas que le dan nombre están excavadas en el acantilado y se recorren con marea baja. Cuando el mar se retira, aparecen piletas naturales y kilómetros de arena firme. A pocos kilómetros están Piedras Coloradas, con rocas rojizas y médanos, y el Cañadón de las Ostras.",
          "<strong>Actividades:</strong> playa, piletas naturales, caminatas en bajamar, kayak, paseos a Piedras Coloradas y a Punta Perdices (San Antonio Este), que con marea baja muestra agua turquesa.") +
        c("las-grutas-cueva-atardecer.webp", "Atardecer desde una de las grutas del acantilado de Las Grutas", "Las grutas, con marea baja",
          ["⏱️ Mirá la tabla de mareas"],
          "Las cuevas del acantilado son la postal de la villa, pero el mar sube rápido. Entrá solo con marea bajando y salí con tiempo: cada año hay rescates de gente que quedó atrapada contra la roca.") +
        G.card(None, "", "Playas Doradas",
          ["🏖️ 28 km de Sierra Grande", "🌅 Arena clara", "🤫 Tranquila"],
          "Una villa chica frente al golfo San Matías, con más de 3 kilómetros de costa balnearia y arena dorada que le da el nombre. Es la alternativa calma a Las Grutas: menos gente, buena pesca y atardeceres largos. Funciona todo el año, pero en verano suma actividades en el agua y en la playa.",
          "<strong>Cómo llegar:</strong> desde Sierra Grande, sobre la Ruta Nacional 3, se toma el camino a la costa. Sierra Grande queda a unos 125 km al sur de San Antonio Oeste."))

    cuerpo += G.seccion("Chubut: golfos, pingüinos y bahías escondidas",
        c("puerto-madryn-playas-desde-muelle.webp", "Las playas de Puerto Madryn vistas desde el muelle", "Puerto Madryn",
          ["🤿 Capital Nacional del Buceo", "🦭 Snorkel con lobos marinos", "✈️ Aeropuerto propio"],
          "Es la ciudad con playa más completa de la Patagonia: costanera de varios kilómetros sobre el golfo Nuevo, paradores, deportes náuticos y la base para Península Valdés. En 2018 fue declarada Capital Nacional del Buceo. A 17 km está la reserva de Punta Loma, con una colonia de lobos marinos; ahí se hacen salidas guiadas de snorkel y buceo para nadar con los lobos jóvenes.",
          "<strong>Actividades:</strong> playa urbana, buceo y snorkel, kayak, Punta Loma, la playa agreste de Cerro Avanzado (17 km al sur) y El Doradillo, el área protegida donde en temporada se ven ballenas desde la orilla.") +
        c("puerto-madryn-costa-golfo-nuevo.webp", "Costa del golfo Nuevo cerca de Puerto Madryn, con playa y médanos", "Las playas fuera de la ciudad",
          ["🚗 Con auto", "🌬️ Llevá reparo"],
          "Saliendo de la costanera aparecen playas de médanos y agua clara casi sin gente. No tienen servicios: llevá agua, sombra y algo de abrigo, porque el viento cambia rápido.") +
        c("playa-union-aerea.webp", "Vista aérea de Playa Unión: la playa larga, el mar verde y la villa", "Playa Unión (Rawson)",
          ["🏄 Olas para surf", "🐬 Toninas overas", "🍤 Cantinas del puerto"],
          "El balneario de la capital de Chubut tiene unos 5 km de playa ancha de granza y mar abierto, con buenas olas para el surf. Desde Puerto Rawson salen navegaciones para ver toninas overas, uno de los delfines más chicos del mundo, blanco y negro.",
          "<strong>Cómo llegar:</strong> a 6 km de Rawson y a unos 20 km del aeropuerto de Trelew.") +
        c("playa-union-letras-costanera.webp", "Las letras de Playa Unión sobre la costanera, al atardecer", "La foto obligada",
          ["📸 Costanera"],
          "Las letras gigantes de Playa Unión frente al mar son la postal del balneario. Al atardecer, con el cielo naranja, se arma la fila para la foto.") +
        c("camarones-aerea.webp", "Vista aérea de Camarones: el pueblo, el muelle y la costa de agua verde", "Camarones y Cabo Dos Bahías",
          ["🐧 Pingüinos y guanacos", "💎 Agua turquesa", "🎣 Fiesta Nacional del Salmón"],
          "Camarones es un pueblo pesquero chico, declarado Poblado Histórico Nacional, frente a un mar de agua clarísima. A 28 km está Cabo Dos Bahías, puerta del Parque Interjurisdiccional Marino Costero Patagonia Austral: senderos junto al mar donde se ven pingüinos de Magallanes, lobos marinos y guanacos en el mismo paisaje. Las calas cercanas —Caleta Sara, Playa Elola, Playa Thompson— son de las más lindas y vacías de la costa. Más al sur, Bahía Bustamante, un antiguo pueblo de algueros convertido en estancia, completa el circuito.",
          "<strong>Actividades:</strong> senderismo costero, kayak y velero, avistaje de fauna, pesca. La <strong>Fiesta Nacional del Salmón</strong> se hace en verano (suele ser en febrero): confirmá la fecha con el municipio.") +
        c("camarones-letras.webp", "Las letras de colores de Camarones con el mar de fondo", "Bienvenidos a Camarones",
          ["📸 La foto de llegada"],
          "Las letras de colores a la entrada, con la bahía de fondo, son la primera postal del pueblo. Desde ahí ya se ve el agua clarísima que hace famoso al pueblo.") +
        c("rada-tilly-vista-punta-marques.webp", "Rada Tilly vista desde Punta Marqués, con la playa y la villa", "Rada Tilly",
          ["🏖️ 15 km de Comodoro", "🦭 Lobería de Punta Marqués", "⚠️ Aviso vigente"],
          "Se presenta como la villa balnearia más austral del continente: una bahía amplia entre dos puntas, con playa de marea larga y la reserva de Punta Marqués, donde hay lobería y mirador. Es el gran escape de verano de Comodoro Rivadavia.",
          "<strong>⚠️ Antes de ir:</strong> desde el 4 de diciembre de 2026 el Municipio recomienda <strong>no meterse al mar ni hacer actividades náuticas</strong>, después de que los líquidos del incendio en la planta de PECOM llegaran al arroyo La Mata y al mar. La medida sigue hasta que haya estudios técnicos. Las actividades en tierra continúan. Consultá los canales oficiales de Rada Tilly antes de viajar. <a href=\"20261206-rada-tilly-condiciona-su-temporada-y-espera-estudios-tur.html\">Leé nuestra nota</a>."))

    cuerpo += G.seccion("Más al sur: la costa de Santa Cruz",
        c("monte-leon-costa-aerea.webp", "Vista aérea de la costa del Parque Nacional Monte León: acantilados, una isla y el mar turquesa", "La costa de Santa Cruz",
          ["🐧 Pingüino de penacho amarillo", "🛶 Ría Deseado", "🏞️ Monte León"],
          "Al sur de Comodoro la costa se vuelve más salvaje y fría: no es para tomar sol sino para recorrer. La ría de Puerto Deseado se navega entre toninas, cormoranes y la isla Pingüino; Puerto San Julián guarda la historia de Magallanes, y el Parque Nacional Monte León tiene playas de bajamar y una pingüinera continental.",
          "<strong>Para quién:</strong> viajeros en auto que quieren naturaleza y no balneario."))

    cuerpo += G.seccion("Del lado del Pacífico: Chile",
        c("chiloe-islotes-punihuil.webp", "Los islotes de Puñihuil, cubiertos de verde, frente a la costa de Chiloé", "Chiloé y los lagos de Chile",
          ["🌊 Pacífico frío", "🐧 Puñihuil", "🏞️ Playas de lago"],
          "Del lado chileno, el Pacífico patagónico es frío y bravo: las playas de Chiloé, como Cucao o Mar Brava, son para caminar y mirar, no para nadar. Desde Puñihuil salen botes a ver pingüinos de Humboldt y de Magallanes. En Chile, el verano de playa se vive a orillas de los lagos: Llanquihue, Ranco o Panguipulli, con arena volcánica y volcanes de fondo. Los contamos en nuestra guía de lagos.",
          "Una sola Patagonia: mar de un lado, lagos del otro, y las dos se pueden unir en el mismo viaje."))

    cuerpo += G.seccion("Cómo llegar", G.llegar([
        ("✈️", "En avión", "Viedma (VDM) para El Cóndor y Las Grutas; Trelew (REL) y Puerto Madryn (PMY) para Madryn, Playa Unión y Camarones; Comodoro Rivadavia (CRD) para Rada Tilly y la costa sur. Mirá el <a href=\"../conectividad.html#vuelos\">tablero de vuelos de GP</a>."),
        ("🚌", "En bus", "Hay buses directos desde Buenos Aires a Las Grutas, Puerto Madryn y Comodoro. El viaje a Madryn ronda un día entero. Entre ciudades de la costa, los buses van por la Ruta 3."),
        ("🚗", "En auto", "La Ruta Nacional 3 une toda la costa. Desde Buenos Aires son unos 1.150 km a Las Grutas y unos 1.400 km a Puerto Madryn. Las playas chicas (Bahía Creek, Cabo Dos Bahías) tienen tramos de ripio."),
        ("🧭", "Entre playas", "Las Grutas–Puerto Madryn, unos 250 km. Puerto Madryn–Trelew, 65 km. Rawson–Camarones, 262 km (algo más de 3 horas). Camarones–Comodoro, unos 260 km. Ver <a href=\"../conectividad.html#rutas\">estado de rutas</a>."),
    ]))

    cuerpo += G.seccion("Dónde comer", G.comer([
        ("El Rey del Marisco", "Las Grutas · Av. Río Negro 856", "Un clásico de pescados y mariscos frescos. Las rabas son el pedido de entrada."),
        ("La Caracola", "Las Grutas", "Lleva más de 40 años con mariscos, pastas y carnes."),
        ("Tajamar", "Las Grutas", "Buena fama por su picada de mar para compartir."),
        ("Mariscos del Atlántico", "Puerto Madryn · Av. Rawson 288", "Pesca artesanal a pocas cuadras de la costa: cazuelas, pescado del día y salmón."),
        ("Cantinas de Puerto Rawson", "Playa Unión", "Junto a la flota pesquera, el langostino y el pescado llegan del barco a la mesa."),
        ("Cocina de mar en Camarones", "Camarones", "Pocos lugares y familiares, con pescado y mariscos de la zona. En temporada alta conviene reservar."),
    ], "Nombres tomados de guías y reseñas de viajeros. Los horarios y la apertura cambian cada temporada: confirmá antes de ir, sobre todo en pueblos chicos."))

    cuerpo += G.seccion("Consejos prácticos", G.consejos([
        "Mirá la tabla de mareas antes de bajar a playas con acantilados o grutas. El mar sube rápido.",
        "Protector solar alto aunque esté fresco: el sol del sur quema más de lo que parece.",
        "Llevá reparo o una carpa playera: el viento patagónico es parte del paisaje.",
        "Respetá a la fauna: no te acerques a lobos marinos ni a pingüinos y no los alimentes.",
        "En verano rige la emergencia ígnea: no hagas fuego en la playa ni en el campo.",
        "Reservá alojamiento con tiempo para enero y febrero, sobre todo en Las Grutas y Madryn.",
    ]))
    cuerpo += G.rel([
        ("/notas/guia-peninsula-valdes-ballenas.html", G.ruta("ballena-franca-salto-portada.webp"), "Guías", "Temporada de ballenas: todo lo que hay que saber"),
        ("/notas/20261206-rada-tilly-condiciona-su-temporada-y-espera-estudios-tur.html", "fotos/AMBIENTE/costa-atlantica-patagonica.webp", "Turismo", "Rada Tilly condiciona su temporada y espera estudios por el derrame en el mar"),
        ("/notas/guia-patagonia-argentina-chile.html", "fotos/guia-patagonia-argentina-chile-hero.webp", "Guías", "Patagonia Argentina y Chile: un solo viaje"),
    ])
    return dict(
        slug="guia-playas-patagonia",
        title="Verano en la playa: los mejores sitios de Patagonia — GLOBALpatagonia",
        desc="Agua templada en Las Grutas, calas turquesas en Camarones y snorkel con lobos en Madryn: las playas de la Patagonia una por una, con cómo llegar, dónde comer y qué hacer.",
        hero="playa-rio-negro-agua-clara.webp",
        hero_h="clamp(320px,52vw,620px)",
        hero_pos="center 40%;opacity:0.85",
        hero_alt="Una mujer con sombrero en el agua clara y poco profunda de una playa de Río Negro",
        tag="🏖️ Guía de verano",
        titulo="Verano en la playa",
        tagline="Los mejores sitios de Patagonia",
        ld_name="Playas de la Patagonia",
        keywords="playas patagonia, las grutas, playas doradas, puerto madryn playas, rada tilly, camarones chubut, el condor viedma, playa union, verano patagonia",
        intro="Entre Río Negro y Chubut hay playas de agua templada, calas casi vacías y mar compartido con lobos marinos. <strong>Las recorremos todas, de norte a sur</strong>. Un aviso antes de salir: <strong>en Rada Tilly se recomienda no entrar al mar</strong>.",
        cuerpo=cuerpo,
        fuentes="Información del Gobierno de Río Negro, la Municipalidad de Rada Tilly, guías turísticas de Chubut y notas de GLOBALpatagonia. Datos verificados al 8 de diciembre de 2026.",
    )


def ballenas(G):
    c = G.card
    cuerpo = ""
    cuerpo += f'''  <div class="aviso">
    <h3>🐋 ¿Todavía hay ballenas?</h3>
    <p>La temporada de la ballena franca austral en Península Valdés va de <strong>junio a diciembre</strong>. Las operadoras dan la temporada alta hasta <strong>mediados de diciembre</strong>: si viajás en estos días todavía hay chances, pero cada semana quedan menos. Desde fines de diciembre, Valdés cambia de protagonistas: pingüinos, lobos y elefantes marinos, y desde marzo, las orcas.</p>
  </div>
'''
    cuerpo += G.seccion("Conocé a la ballena franca", """<div class="ficha">
      <div class="ficha-top">Ficha · Monumento Natural Nacional</div>
      <h3>Ballena franca austral</h3>
      <div class="cientifico">Eubalaena australis</div>
      <svg viewBox="0 0 640 230" role="img" aria-label="Dibujo de una ballena franca austral de perfil comparada con una persona: mide hasta 16 metros">
        <defs><linearGradient id="bf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5d6f80"/><stop offset="1" stop-color="#2f3e4c"/></linearGradient></defs>
        <path d="M150 52 l-10 -30 M150 52 l10 -30" stroke="#cfe3f0" stroke-width="3" stroke-linecap="round" opacity="0.8"/>
        <path d="M22 112 C30 80 60 58 100 52 C150 44 200 50 260 62 C340 76 420 88 490 104 C510 108 525 110 540 110 L585 70 C592 64 602 66 598 76 L572 112 L600 150 C604 160 592 162 586 156 L540 118 C520 120 500 124 470 130 C400 146 330 158 250 160 C190 161 130 156 90 146 C55 138 28 128 22 112 Z" fill="url(#bf)"/>
        <path d="M200 150 C205 175 215 196 236 204 C248 208 254 200 250 190 C244 176 236 162 232 152 Z" fill="#3a4a59"/>
        <path d="M26 114 C70 96 120 92 175 128" stroke="#1b2733" stroke-width="3" fill="none"/>
        <circle cx="168" cy="118" r="4" fill="#1b2733"/>
        <ellipse cx="44" cy="92" rx="11" ry="7" fill="#e9e1cf"/><ellipse cx="70" cy="70" rx="9" ry="6" fill="#e9e1cf"/>
        <ellipse cx="100" cy="60" rx="12" ry="6" fill="#e9e1cf"/><circle cx="125" cy="57" r="4" fill="#e9e1cf"/><circle cx="138" cy="56" r="3.5" fill="#e9e1cf"/>
        <ellipse cx="60" cy="118" rx="7" ry="4" fill="#e9e1cf"/><circle cx="160" cy="104" r="4" fill="#e9e1cf"/>
        <g fill="#cfe3f0"><circle cx="618" cy="168" r="5"/><rect x="614" y="174" width="8" height="30" rx="3"/></g>
        <line x1="22" y1="216" x2="600" y2="216" stroke="#8ab8d4" stroke-width="1.5"/>
        <line x1="22" y1="210" x2="22" y2="222" stroke="#8ab8d4" stroke-width="1.5"/><line x1="600" y1="210" x2="600" y2="222" stroke="#8ab8d4" stroke-width="1.5"/>
        <text x="311" y="211" text-anchor="middle" font-family="Inter,sans-serif" font-size="13" fill="#cfe3f0">hasta 16 metros</text>
        <text x="618" y="228" text-anchor="middle" font-family="Inter,sans-serif" font-size="10" fill="#a9c3d6">1,70 m</text>
        <text x="66" y="30" font-family="Inter,sans-serif" font-size="11" fill="#cfe3f0">soplo en V</text>
        <text x="40" y="176" font-family="Inter,sans-serif" font-size="11" fill="#cfe3f0">callosidades</text>
        <path d="M70 166 L58 124" stroke="#cfe3f0" stroke-width="1" opacity="0.7"/>
        <text x="330" y="54" font-family="Inter,sans-serif" font-size="11" fill="#cfe3f0">sin aleta dorsal</text>
      </svg>
      <div class="ficha-grid">
        <div class="ficha-stat"><div class="n">16 m</div><div class="l">de largo, los adultos más grandes</div></div>
        <div class="ficha-stat"><div class="n">40–50 t</div><div class="l">de peso aproximado</div></div>
        <div class="ficha-stat"><div class="n">~5 m</div><div class="l">mide la cría al nacer</div></div>
        <div class="ficha-stat"><div class="n">1 año</div><div class="l">dura la gestación, aproximadamente</div></div>
        <div class="ficha-stat"><div class="n">3 años</div><div class="l">entre una cría y la siguiente, en general</div></div>
        <div class="ficha-stat"><div class="n">+70</div><div class="l">años de vida estimados</div></div>
      </div>
      <div class="ficha-cols">
        <div><h4>Cómo reconocerla</h4><ul>
          <li><strong>No tiene aleta dorsal:</strong> el lomo es liso.</li>
          <li><strong>Callosidades blancas en la cabeza,</strong> distintas en cada ballena, como una huella digital.</li>
          <li><strong>Soplo en forma de V,</strong> porque tiene dos orificios separados.</li>
          <li><strong>Boca muy arqueada,</strong> con barbas largas para filtrar el alimento.</li>
        </ul></div>
        <div><h4>Para saber</h4><ul>
          <li>Se alimenta de krill y copépodos en aguas frías del sur; en Valdés casi no come: viene a reproducirse.</li>
          <li>Se llamó <strong>franca</strong> porque era la ballena "fácil" para los balleneros: lenta, costera y flotaba al morir.</li>
          <li>En Argentina es <strong>Monumento Natural Nacional</strong> desde 1984.</li>
          <li>En Valdés se la estudia por fotoidentificación desde 1970: es uno de los seguimientos de ballenas más largos del mundo.</li>
        </ul></div>
      </div>
      <div class="ficha-pie">Ilustración propia de GLOBALpatagonia, a escala aproximada. Datos de referencia del Instituto de Conservación de Ballenas y literatura científica.</div>
    </div>""")
    cuerpo += G.seccion("Qué se ve y cuándo", G.tabla(
        ["Animal", "Cuándo", "Dónde"],
        [
            ["Ballena franca austral", "Junio a diciembre · pico entre septiembre y noviembre", "Golfo Nuevo y golfo San José: Puerto Pirámides y El Doradillo"],
            ["Pingüino de Magallanes", "Septiembre a abril", "Punta Tombo, Estancia San Lorenzo, Cabo Dos Bahías"],
            ["Elefante marino del sur", "Todo el año · cría de agosto a noviembre, muda en verano", "Punta Delgada, Caleta Valdés, Punta Norte"],
            ["Lobo marino de un pelo", "Todo el año · nacen las crías en enero", "Punta Loma, Punta Norte, Punta Pirámide"],
            ["Orca", "Marzo a abril, con varamientos para cazar crías de lobo", "Punta Norte; en primavera también Caleta Valdés"],
            ["Tonina overa", "Verano", "Playa Unión y Puerto Rawson"],
        ],
        "Fechas aproximadas: la naturaleza no lee calendarios. Las orcas se ven en contadas jornadas y con paciencia; no hay garantía."))

    cuerpo += G.seccion("La temporada de ballenas",
        c("ballena-franca-golfo-valdes.webp", "Dos ballenas francas australes en el golfo, con los acantilados de Península Valdés de fondo", "Ballena franca austral",
          ["📅 Junio a diciembre", "🌍 Patrimonio UNESCO", "🐋 Zona de cría"],
          "Cada año, la ballena franca austral llega a los golfos de Península Valdés para aparearse, parir y criar a sus ballenatos. La península es Patrimonio de la Humanidad desde 1999 y alberga la mayor concentración conocida de esta especie, que estuvo al borde de la extinción por la caza y hoy volvió en números que sorprenden. La temporada 2026 abrió el 9 de junio, cuando se cumplieron 40 años del primer avistaje embarcado.",
          "El Instituto de Conservación de Ballenas sigue a la población temporada tras temporada. En octubre hubo alarma por una mortalidad alta de ballenas en la zona: <a href=\"20261014-alarma-en-puerto-madryn-por-mortalidad-de-ballenas-sec2.html\">leé nuestra nota</a>.") +
        c("ballena-franca-cola-puerto-piramides.webp", "La cola de una ballena franca frente al pueblo de Puerto Pirámides", "Avistaje embarcado desde Puerto Pirámides",
          ["⛵ Único puerto de salida", "⏱️ 1 a 2 horas", "🎟️ Desde unos $137.000"],
          "Las salidas en barco se hacen solo desde Puerto Pirámides, el único pueblo dentro de la península. Seis empresas están habilitadas y trabajan con concesiones de largo plazo que fijan distancias y reglas para no molestar a los animales. Las tarifas 2026 informadas para adultos arrancan cerca de $137.000 a $150.000 según la empresa y la temporada; hay descuentos para residentes y franquicias para niños pequeños, jubilados y personas con discapacidad.",
          "<strong>Consejo:</strong> la primera salida de la mañana suele tener mar más calmo. Si hay viento fuerte, Prefectura cierra el puerto: dejá un día de margen.") +
        c("ballena-franca-cola-el-doradillo.webp", "La cola de una ballena franca a pocos metros de la costa de El Doradillo", "El Doradillo: ballenas desde la orilla, gratis",
          ["🆓 Sin costo", "🚗 15 km de Madryn", "🌊 Mejor con marea alta"],
          "A pocos kilómetros de Puerto Madryn, el área natural protegida El Doradillo permite ver ballenas a metros de la playa, sin subir a un barco. En 2026 se inauguró su nuevo acceso pavimentado. Lo ideal es ir con marea alta, en silencio y sin bajar al agua: las madres con cría se acercan solas.",
          "<strong>Respetá:</strong> no uses drones sin permiso, no entres al mar y no te acerques a los animales.") +
        c("ballena-franca-madre-cria.webp", "Una ballena franca madre con su cría cerca de la costa", "Madres y crías",
          ["🍼 Ballenatos"],
          "Hacia el final de la temporada se ven sobre todo madres con crías que ya ganaron peso para el viaje al sur. Es el momento más tierno del avistaje, y también el más delicado: cuanto más lejos se mantengan las personas, mejor."))

    cuerpo += G.seccion("Si venís en verano: el otro Valdés",
        c("punta-tombo-pinguinos-magallanes.webp", "Dos pingüinos de Magallanes en la reserva de Punta Tombo", "Punta Tombo",
          ["🐧 Septiembre a abril", "🚶 Caminás entre nidos", "📍 110 km de Trelew"],
          "Es la colonia continental más grande de pingüinos de Magallanes de Sudamérica. Una pasarela atraviesa el área de nidos y los pingüinos cruzan delante tuyo. La temporada 2026/2027 abrió el 14 de septiembre; la anterior recibió más de 96.000 visitantes. En verano se ven los pichones creciendo y los adultos yendo y viniendo del mar.",
          "<strong>Horario de referencia:</strong> todos los días de 8 a 18 en temporada (confirmá el de este año). La entrada se paga en el lugar, con tarifas distintas para residentes y extranjeros.") +
        c("elefantes-marinos-valdes.webp", "Elefantes marinos descansando en una playa de canto rodado en Península Valdés", "Elefantes marinos en Punta Delgada y Caleta Valdés",
          ["🦭 Todo el año", "🌅 Muda en verano"],
          "Península Valdés tiene una de las pocas colonias continentales del elefante marino del sur. En verano los adultos llegan a las playas a mudar la piel y pasan días quietos sobre el canto rodado: se ven muy bien desde los miradores de Punta Delgada y Caleta Valdés.") +
        c("caleta-valdes-panoramica.webp", "La Caleta Valdés con su lengua de arena y el mar de fondo", "Caleta Valdés y Punta Norte",
          ["🐋 Orcas desde marzo", "🛣️ Ripio"],
          "Caleta Valdés es una lengua de agua protegida del mar abierto, con playas de pedregullo y fauna en cada parada. Más al norte, Punta Norte es el lugar donde, entre marzo y abril, las orcas se varan a propósito en la orilla para cazar crías de lobo marino: una conducta que casi no se ve en ningún otro lugar del mundo.",
          "<strong>Ojo:</strong> los caminos internos de la península son de ripio y las distancias, largas. Manejá despacio y llevá combustible desde Puerto Pirámides."))

    cuerpo += G.seccion("Cómo llegar", G.llegar([
        ("✈️", "En avión", "Trelew (REL) es el aeropuerto con más vuelos, a 65 km de Puerto Madryn. Puerto Madryn (PMY) tiene vuelos según temporada. Mirá el <a href=\"../conectividad.html#vuelos\">tablero de vuelos de GP</a>."),
        ("🚌", "En bus", "Hay buses directos desde Buenos Aires a Puerto Madryn y Trelew. Desde Madryn salen buses y excursiones a Puerto Pirámides."),
        ("🚗", "En auto", "Puerto Madryn–Puerto Pirámides, unos 100 km de asfalto. Al entrar a la península se paga el acceso al área protegida, en el istmo Carlos Ameghino."),
        ("🧭", "Distancias útiles", "Trelew–Punta Tombo, unos 110 km. Puerto Pirámides–Punta Norte y Punta Delgada, más de 70 km de ripio cada una. Un día completo por la península es lo mínimo."),
    ]))

    cuerpo += G.seccion("Dónde comer", G.comer([
        ("La Covacha", "Puerto Pirámides · 1ª bajada al mar", "Deck con vista al golfo, pescado, rabas y pizzas. Una de las más recomendadas del pueblo."),
        ("Ribera Marina", "Puerto Pirámides · 1ª bajada al mar", "Cocina casera que mezcla lo mediterráneo y lo patagónico."),
        ("Mariscos del Atlántico", "Puerto Madryn · Av. Rawson 288", "Pesca artesanal, cazuelas y pescado del día."),
        ("Casas de té galesas", "Gaiman", "A 17 km de Trelew, el té galés con tortas es una tradición que viene de la colonización galesa iniciada en 1865. Plas y Coed y Ty Te Caerdydd son dos de las más conocidas."),
    ], "Nombres tomados de guías y reseñas de viajeros. Horarios y apertura cambian cada temporada: confirmá antes de ir."))

    cuerpo += G.seccion("Consejos prácticos", G.consejos([
        "Reservá el avistaje con anticipación en temporada alta, pero pagá cuando el puerto esté confirmado abierto.",
        "Llevá campera rompeviento y gorro aunque sea verano: en el barco hace frío.",
        "Binoculares y teleobjetivo hacen la diferencia en Punta Delgada, Caleta Valdés y Punta Norte.",
        "Cargá combustible en Puerto Pirámides: dentro de la península no hay estaciones.",
        "No te acerques a la fauna ni la alimentes. En las loberías respetá las sogas y miradores.",
        "Consultá el estado de Punta Loma antes de reservar snorkel con lobos: las salidas se suspendieron en temporadas pasadas por gripe aviar.",
    ]))
    cuerpo += G.rel([
        ("/notas/20260406-propio-ballenas-chiloe.html", "fotos/FAUNA/ballena.webp", "Informes", "El mayor santuario de ballenas azules del mundo está en Chiloé"),
        ("/notas/20260531-ballena-azul-frente-a-frente-el-avistaje-que-redefine-tur.html", "fotos/foto-20260531-ballena-azul-frente-a-frente-el-avistaje-que-redefine-tur.webp", "Turismo", "Ballena azul frente a frente: el avistaje que redefine el mar patagónico"),
        ("/notas/guia-patagonia-argentina-chile.html", "fotos/guia-patagonia-argentina-chile-hero.webp", "Guías", "Patagonia Argentina y Chile: un solo viaje"),
    ])
    return dict(
        slug="guia-peninsula-valdes-ballenas",
        title="Temporada de ballenas: todo lo que hay que saber — GLOBALpatagonia",
        desc="Últimos días para ver ballenas en Península Valdés, cuánto cuesta el avistaje y todo lo que sigue en verano: pingüinos en Punta Tombo, elefantes marinos y las orcas de Punta Norte.",
        hero="ballena-franca-salto-portada.webp",
        hero_pos="center 32%",
        hero_alt="Una ballena franca austral salta fuera del agua y muestra sus callosidades blancas",
        tag="🐋 Guía de naturaleza",
        titulo="Temporada de ballenas: todo lo que hay que saber",
        tagline="Península Valdés: cuándo verlas, cómo y qué viene después",
        ld_name="Península Valdés",
        keywords="ballenas peninsula valdes, temporada ballenas 2026, avistaje puerto piramides, el doradillo, punta tombo pinguinos, orcas punta norte, elefantes marinos",
        intro="Pocos lugares en el mundo permiten ver ballenas <strong>desde la playa</strong>. Quedan los últimos días de temporada, y cuando se van, Valdés sigue con pingüinos, elefantes marinos y <strong>orcas que cazan en la orilla</strong>.",
        cuerpo=cuerpo,
        fuentes="Información del Gobierno de Chubut, el Instituto de Conservación de Ballenas, operadores de avistaje y notas de GLOBALpatagonia. Precios informados para la temporada 2026: confirmalos con cada empresa. Datos verificados al 8 de diciembre de 2026.",
    )


def lagos(G):
    c = G.card
    cuerpo = ""
    cuerpo += G.seccion("Los lagos, de norte a sur", G.tabla(
        ["Lago", "País", "Base", "Ideal para"],
        [
            ["Lácar", "🇦🇷 (y Pirihueico 🇨🇱)", "San Martín de los Andes", "Playa de lago, navegación, cruce a Chile por Hua Hum"],
            ["Ruta de los Siete Lagos", "🇦🇷", "San Martín – Villa La Angostura", "Viaje en auto entre lagos, miradores y playas"],
            ["Traful", "🇦🇷", "Villa Traful", "Silencio, pesca y buceo en un bosque sumergido"],
            ["Nahuel Huapi", "🇦🇷", "Bariloche y Villa La Angostura", "Navegaciones, playas, isla Victoria y Arrayanes"],
            ["Todos los Santos y Llanquihue", "🇨🇱", "Puerto Varas y Frutillar", "Volcanes, kayak, Cruce Andino y kuchen"],
            ["Puelo y Los Alerces", "🇦🇷", "Lago Puelo y Esquel", "Agua turquesa, alerces milenarios, kayak"],
            ["General Carrera / Buenos Aires", "🇨🇱 🇦🇷", "Puerto Río Tranquilo y Los Antiguos", "Capillas de Mármol en kayak o bote"],
            ["Argentino, Viedma y Pehoé", "🇦🇷 🇨🇱", "El Calafate, El Chaltén y Torres del Paine", "Glaciares y montañas"],
        ],
        "El agua de los lagos patagónicos es fría todo el año, incluso en enero. Los más chicos y bajos se templan un poco más."))

    cuerpo += G.seccion("¿Cuándo ir?", G.cuando([
        ("Diciembre", "Verde y sin gente", "Días largos, ríos con mucha agua y la temporada de pesca recién abierta. Algunas navegaciones todavía tienen horario reducido."),
        ("Enero · Febrero", "Temporada alta", "Las playas de lago se llenan, todas las navegaciones funcionan y los pasos con Chile tienen más movimiento. Reservá con tiempo."),
        ("Marzo · Abril", "Otoño dorado", "Bosques que cambian de color, menos viento y precios más bajos. Ideal para el Cruce Andino y la Ruta de los Siete Lagos."),
    ]))

    cuerpo += G.seccion("Neuquén: Lácar, Siete Lagos y Traful",
        c("san-martin-de-los-andes-playa-lacar.webp", "La playa del lago Lácar en San Martín de los Andes, llena de gente en verano", "Lago Lácar (San Martín de los Andes)",
          ["🏖️ Playa urbana", "⛵ Navegación a Quila Quina", "🇨🇱 Paso Hua Hum"],
          "San Martín de los Andes tiene su playa sobre el Lácar, a pasos del centro. En verano salen lanchas a Quila Quina, una playa en tierras de la comunidad mapuche Curruhuinca, y a Hua Hum, en el extremo oeste. Por ahí se cruza a Chile: el paso Hua Hum lleva al lago Pirihueico, que se atraviesa en balsa hasta Puerto Fuy, camino a Panguipulli.",
          "<strong>Actividades:</strong> playa, kayak, navegaciones, playa Catritre, el mirador Arrayán y el cruce en balsa por el Pirihueico (confirmá horarios del paso y de la balsa antes de ir).") +
        c("lago-correntoso.webp", "La playa del lago Correntoso, cerca de Villa La Angostura", "La Ruta de los Siete Lagos",
          ["🛣️ ~110 km asfaltados", "📸 Miradores", "🏕️ Campings"],
          "Es el tramo de la Ruta 40 entre San Martín de los Andes y Villa La Angostura, unos 110 km asfaltados que bordean los lagos Machónico, Escondido, Villarino, Falkner, Espejo y Correntoso, entre otros. Neuquén ya trabaja para sumar Meliquina y Lolog y convertirla en el Paseo de los Nueve Lagos. Se hace en un día, pero vale la pena dormir en el camino.",
          "<strong>Imperdibles:</strong> la playa del lago Falkner, el mirador del Villarino, el Espejo Chico y el río Correntoso, uno de los más cortos del mundo.") +
        c("lago-traful-vista.webp", "Vista del lago Traful desde su costa sudoeste", "Lago Traful",
          ["🎣 Pesca", "🤿 Bosque sumergido", "🤫 Villa chica"],
          "Villa Traful es un pueblo de pocas casas frente a un lago de agua transparente. Se va por la calma, la pesca con mosca y el bosque sumergido, unos cipreses que quedaron bajo el agua y se ven buceando o con snorkel. El Mirador del Viento, sobre un paredón, da la mejor vista del lago."))

    cuerpo += G.seccion("Nahuel Huapi y el cruce a Chile por los lagos",
        G.card(None, "", "Lago Nahuel Huapi (Bariloche y Villa La Angostura)",
          ["⛵ Isla Victoria", "🌳 Bosque de Arrayanes", "🏖️ Playas de lago"],
          "El gran lago de la Patagonia norte. Desde Bariloche y Villa La Angostura salen navegaciones a la isla Victoria y al Bosque de Arrayanes, y en verano las playas de lago —Playa Bonita, Villa Tacul o Playa Mansa en La Angostura— se llenan. Te lo contamos en detalle en <a href=\"guia-bariloche.html\">nuestra guía de Bariloche</a>.",
          "<strong>Cómo llegar:</strong> aeropuerto de Bariloche (BRC), con vuelos diarios desde Buenos Aires.") +
        c("lago-todos-los-santos-navegacion.webp", "Navegación por el lago Todos los Santos con el volcán Osorno al fondo", "El Cruce Andino",
          ["🛳️ 3 navegaciones", "⏱️ Unas 12 horas", "🇦🇷➡️🇨🇱"],
          "La forma más linda de pasar de un país al otro: de Bariloche a Puerto Varas (o al revés) por los lagos Nahuel Huapi, Frías y Todos los Santos, con tramos en bus entre puertos y el cruce de frontera en Puerto Frías. Funciona todo el año; en verano se almuerza en Puerto Blest y se para en los Saltos del Petrohué. Las tarifas 2026 informadas van desde unos USD 253 para residentes de Argentina y Chile hasta USD 280 a 390 según la agencia.",
          "<strong>Ojo:</strong> no se puede ir y volver en el día. Dormí al menos una noche del otro lado.") +
        c("frutillar-lago-llanquihue-osorno.webp", "El lago Llanquihue y el volcán Osorno vistos desde Frutillar", "Lago Llanquihue (Puerto Varas y Frutillar)",
          ["🌋 Volcán Osorno", "🎼 Teatro del Lago", "🍰 Kuchen"],
          "Es el lago más grande que está entero en Chile, con el volcán Osorno como telón. Puerto Varas y Frutillar conservan la arquitectura de los colonos alemanes, y la tradición del kuchen con café se sigue cada tarde. El Teatro del Lago de Frutillar, sobre el agua, tiene programación todo el verano.",
          "<strong>Actividades:</strong> playas de arena volcánica, kayak y SUP, bicicleta por la costanera, excursión a los Saltos del Petrohué y al volcán Osorno.") +
        c("petrohue-lago-todos-los-santos-osorno.webp", "Playa de arena negra en Petrohué con el volcán Osorno detrás", "Petrohué y el lago Todos los Santos",
          ["🌊 Agua verde esmeralda", "🌋 Arena volcánica"],
          "Dentro del Parque Nacional Vicente Pérez Rosales, Petrohué es el punto de partida de la navegación del Cruce Andino y tiene una playa de arena negra frente al Osorno. Muy cerca están los saltos del río Petrohué, sobre roca volcánica."))

    cuerpo += G.seccion("Comarca Andina y Los Alerces",
        c("lago-puelo-turquesa.webp", "El lago Puelo, de agua turquesa, rodeado de montañas", "Lago Puelo",
          ["💎 Agua turquesa", "⛵ Navegación a la frontera", "🏕️ Parque Nacional"],
          "Dentro del Parque Nacional Lago Puelo, a pocos kilómetros de El Bolsón, el lago sorprende por su color. Tiene playa, senderos cortos y navegaciones que llegan hasta el límite con Chile. Es de los lagos donde más gente se anima a meterse al agua en verano.",
          "<strong>Actividades:</strong> playa, kayak, senderos al mirador del lago, navegación y, muy cerca, el lago Epuyén.") +
        c("lago-futalaufquen.webp", "Costa del lago Futalaufquen en el Parque Nacional Los Alerces", "Lago Futalaufquen y el Parque Nacional Los Alerces",
          ["🌲 Alerces milenarios", "🌍 Patrimonio UNESCO", "📍 Cerca de Esquel"],
          "El Futalaufquen es la entrada al Parque Nacional Los Alerces, Patrimonio de la Humanidad. Desde Puerto Limonao sale la navegación que cruza los lagos hasta el Alerzal Milenario, donde vive un alerce de más de 2.600 años. Los lagos Verde, Menéndez y Rivadavia completan el parque. Más detalles en <a href=\"guia-esquel.html\">nuestra guía de Esquel</a>.",
          "<strong>Del otro lado:</strong> por el paso Futaleufú se llega en poco tiempo a Futaleufú (Chile), famoso por el rafting en su río."))

    cuerpo += G.seccion("Aysén: el lago de los dos nombres",
        c("lago-general-carrera-costa-sur.webp", "El lago General Carrera visto desde su orilla sur, en Aysén", "General Carrera en Chile, Buenos Aires en Argentina",
          ["🇨🇱🇦🇷 Compartido", "🌊 Azul intenso", "🛣️ Carretera Austral"],
          "Es uno de los lagos más grandes de Sudamérica y el mejor ejemplo de una sola Patagonia: el mismo espejo de agua se llama General Carrera en Chile y Buenos Aires en Argentina. Del lado argentino, Los Antiguos es la capital de la cereza; del chileno, Chile Chico y Puerto Río Tranquilo. Las une el paso Río Jeinimeni.",
          "<strong>Cómo llegar:</strong> por Chile, aeropuerto de Balmaceda (BBA), cerca de Coyhaique, y Carretera Austral al sur. Por Argentina, Ruta 40 hasta Perito Moreno y Los Antiguos.") +
        c("capilla-de-marmol-general-carrera.webp", "La Capilla de Mármol, una roca tallada por el agua en el lago General Carrera", "Las Capillas de Mármol",
          ["🛶 Kayak o bote", "⏱️ 1,5 a 3 horas", "📍 Puerto Río Tranquilo"],
          "Formaciones de mármol que el agua del lago fue tallando durante miles de años, con cuevas y columnas que cambian de color según la luz. Desde Puerto Río Tranquilo salen botes de cerca de hora y media y salidas en kayak de unas tres horas; la tarifa de kayak informada en 2026 ronda los CLP 60.000 a 66.000 por persona.",
          "<strong>Consejo:</strong> salí temprano, cuando el lago está calmo. Con viento, las salidas se suspenden."))

    cuerpo += G.seccion("Santa Cruz y Magallanes: lagos de glaciar",
        G.card(None, "", "San Martín en Argentina, O'Higgins en Chile",
          ["🇦🇷🇨🇱 Compartido", "🥾 Cruce a pie y en barco", "📅 Solo en verano"],
          "El otro gran lago de dos nombres, con brazos de agua turquesa que se meten entre montañas y glaciares. Es considerado el lago más profundo de América. En verano se hace uno de los cruces más aventureros entre los dos países: desde El Chaltén se llega al Lago del Desierto, se camina hasta Candelario Mancilla y se navega el O'Higgins hasta Villa O'Higgins, donde termina la Carretera Austral.",
          "<strong>Ojo:</strong> es un cruce de varios días, con tramos a pie o a caballo y barcos que solo funcionan en temporada. Consultá horarios y requisitos de frontera antes de salir.") +
        G.card(None, "", "Lago Argentino, Viedma y los lagos de Torres del Paine",
          ["🧊 Glaciares", "🏔️ Fitz Roy y Torres"],
          "En el sur, los lagos son de deshielo: celestes y lechosos. El Lago Argentino, el más grande que está entero en Argentina, rodea al glaciar Perito Moreno; el Viedma queda frente a El Chaltén; y del lado chileno, el Pehoé y el Grey son el corazón de Torres del Paine. No son para nadar, sino para navegar entre témpanos. Los contamos en nuestras guías de <a href=\"guia-calafate.html\">El Calafate</a>, <a href=\"guia-chalten.html\">El Chaltén</a> y <a href=\"guia-torres-del-paine.html\">Torres del Paine</a>."))

    cuerpo += G.seccion("Cómo llegar y cómo cruzar", G.llegar([
        ("✈️", "Aeropuertos", "Argentina: Bariloche (BRC), Chapelco–San Martín de los Andes (CPC), Esquel (EQS) y El Calafate (FTE). Chile: Puerto Montt (PMC), Osorno (ZOS) y Balmaceda (BBA). Mirá el <a href=\"../conectividad.html#vuelos\">tablero de vuelos de GP</a>."),
        ("🛂", "Pasos con Chile", "Cardenal Samoré (Villa La Angostura–Osorno), Hua Hum (con balsa por el Pirihueico), Puerto Frías (Cruce Andino), Futaleufú (Esquel–Futaleufú) y Río Jeinimeni (Los Antiguos–Chile Chico). Los horarios cambian por temporada: <a href=\"../conectividad.html#rutas\">consultá antes de salir</a>."),
        ("🚗", "En auto", "Bariloche–Villa La Angostura, unos 80 km; Villa La Angostura–San Martín de los Andes, unos 110 km; Bariloche–Lago Puelo, unos 125 km. Para cruzar a Chile con auto alquilado hace falta permiso de la empresa."),
        ("🚌", "En bus", "Hay buses entre Bariloche, San Martín, El Bolsón y Esquel, y buses internacionales Bariloche–Osorno–Puerto Montt por Cardenal Samoré."),
    ]))

    cuerpo += G.seccion("Dónde comer", G.comer([
        ("Casa de Té Arrayán", "San Martín de los Andes", "Abierta desde 1939, con vista al Lácar. Una de las casas de té históricas de la Patagonia."),
        ("Casa Valdés", "Puerto Varas", "Pescados y mariscos con vista al lago y al volcán Osorno. Un clásico de la ciudad."),
        ("Mesa Tropera", "Puerto Varas", "Pizzas y cerveza propia frente al Llanquihue."),
        ("Kuchen en Frutillar", "Frutillar", "La tradición alemana del café con torta: varias casas de té y pastelerías sobre la costanera."),
        ("Ahumados y truchas", "Comarca Andina y Bariloche", "Trucha, ciervo y quesos de la zona, cerveza artesanal y frutas finas de El Bolsón."),
        ("Cerezas de Los Antiguos", "Los Antiguos", "En enero las chacras venden cerezas, dulces y licores. La Fiesta de la Cereza es en enero."),
    ], "Nombres tomados de guías y reseñas de viajeros. Horarios y apertura cambian cada temporada: confirmá antes de ir."))

    cuerpo += G.seccion("Consejos prácticos", f'''<div class="aviso">
    <h3>⚠️ Agua fría y viento: cuidado en el lago</h3>
    <p>El agua de los lagos patagónicos está fría aun en verano y el viento puede levantar olas en minutos. En kayak o SUP usá siempre chaleco salvavidas, no te alejes de la costa y no salgas solo. Si el lago se pica, volvé.</p>
  </div>
''' + G.consejos([
        "Limpiá y secá botas, kayaks y equipos de pesca al pasar de un lago a otro, sobre todo entre países: así se evita que se disperse el alga didymo.",
        "Pesca: la temporada va aproximadamente de noviembre a abril y necesitás el permiso de cada provincia o país.",
        "No hagas fuego: rige la emergencia ígnea en los parques nacionales argentinos hasta abril de 2027 y en Chile la prohibición de quemas.",
        "Llevá pesos argentinos y chilenos si vas a cruzar: en pasos y balsas no siempre hay tarjeta.",
        "Revisá el horario de cada paso fronterizo el mismo día: cambian por temporada y por clima.",
        "Reservá con tiempo el Cruce Andino y las navegaciones de enero y febrero.",
    ]))
    cuerpo += G.rel([
        ("/notas/guia-patagonia-argentina-chile.html", "fotos/guia-patagonia-argentina-chile-hero.webp", "Guías", "Patagonia Argentina y Chile: un solo viaje"),
        ("/notas/guia-bariloche.html", "fotos/CIUDADES/bariloche-lago-nahuel-huapi.webp", "Guías", "Bariloche: guía de viaje"),
        ("/notas/guia-playas-patagonia.html", G.ruta("playa-rio-negro-agua-clara.webp"), "Guías", "Verano en la playa: los mejores sitios de Patagonia"),
    ])
    return dict(
        slug="guia-lagos-patagonicos",
        title="Verano en los lagos de Patagonia: guía de Argentina y Chile — GLOBALpatagonia",
        desc="Agua turquesa, volcanes y lagos con un nombre en cada país: la guía para un verano de lago en lago por Argentina y Chile, con playas, cruces, dónde comer y qué hacer.",
        hero="lago-ohiggins-san-martin.webp",
        hero_alt="Camino de ripio junto a un lago patagónico de agua turquesa, entre montañas",
        tag="🏞️ Guía de verano",
        titulo="Verano en los lagos de Patagonia",
        tagline="Agua turquesa, dos países, un solo viaje",
        ld_name="Lagos de la Patagonia (Argentina y Chile)",
        keywords="lagos patagonia, lagos argentina chile, ruta siete lagos, cruce andino, lago general carrera, capillas de marmol, lago puelo, lago llanquihue, lago lacar, verano patagonia",
        intro="Hay lagos que tienen <strong>un nombre en cada país</strong> y otros que se cruzan en barco para pasar de Argentina a Chile. Esta guía los recorre de norte a sur, <strong>con playas, cruces y dónde comer</strong>.",
        cuerpo=cuerpo,
        fuentes="Información de turismo de Neuquén, Parques Nacionales, operadores del Cruce Andino y de Puerto Río Tranquilo, y notas de GLOBALpatagonia. Precios informados para 2026: confirmalos con cada empresa. Datos verificados al 8 de diciembre de 2026.",
    )


GUIAS = [ballenas, playas, lagos]
