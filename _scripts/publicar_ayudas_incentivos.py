#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Informe "La Patagonia también respira: ayudas e incentivos productivos vigentes" (01/12/2026).
Firma J. Martineau. Contenido ES/EN/PT/ZH escrito a mano (sin API)."""
import json

BASE = "/Users/jm/Desktop/CLAUDCODE/GLOBAL PATAGONIA"
PROPIOS = f"{BASE}/propios.json"
HISTORIAL = f"{BASE}/propios_historial.json"
MAX_ACTIVOS = 7

BID = "20261201-propio-ayudas-incentivos-patagonia"
IMG_PORTADA = "fotos/ayudas-incentivos-empresario.webp"
IMG_BECAS = "fotos/ayudas-incentivos-becas-estudiante.webp"
IMG_EMPLEO = "fotos/ayudas-incentivos-trabajadores.webp"

# ── Estilos (scoped, nombres únicos) ────────────────────────────────────────
CSS = """<style>
.ayuda-pais{font-family:'Playfair Display',serif;font-size:1.55rem;font-weight:700;color:#1c2d3d;margin:2.6rem 0 .4rem;line-height:1.2}
.ayuda-sub{font-size:.82rem;font-weight:700;letter-spacing:.13em;text-transform:uppercase;color:#8c6b4a;margin:2.1rem 0 .85rem}
.ayuda-card{background:#fff;border:1px solid #e5dfd6;border-left:4px solid #7aadcc;border-radius:6px;padding:1rem 1.15rem;margin:0 0 .85rem;box-shadow:0 1px 2px rgba(28,45,61,.04)}
.ayuda-card .t{font-weight:700;color:#1c2d3d;margin:0 0 .45rem;line-height:1.35}
.ayuda-card .t .n{display:inline-block;background:#1c2d3d;color:#fff;border-radius:50%;min-width:1.45rem;height:1.45rem;line-height:1.45rem;text-align:center;font-size:.78rem;margin-right:.5rem;padding:0 .2rem;box-sizing:border-box}
.ayuda-card .d{margin:0 0 .55rem;color:#333;line-height:1.65;font-size:1rem}
.ayuda-link{font-size:.88rem;line-height:1.75;color:#333}
.ayuda-link a{color:#1c5d8a;text-decoration:none;border-bottom:1px solid #7aadcc}
.ayuda-link a:hover{color:#7aadcc}
.ayuda-img{margin:2.1rem 0}
.ayuda-img img{width:100%;border-radius:6px;display:block}
.ayuda-outro{margin:2.4rem 0 0;padding:1.05rem 1.2rem;background:#f4f1ea;border-radius:6px;font-size:.95rem;color:#333;line-height:1.7}
</style>"""


def card(n, t, d, links, li=0):
    """links: lista de (es,en,pt,zh,href) — href '' = texto plano.
    li = índice de idioma (0=es,1=en,2=pt,3=zh): elige la etiqueta traducida."""
    out_links = []
    for labels, href in ((l[:4], l[4]) for l in links):
        etiqueta = labels[li]
        if href:
            if href.startswith("mailto:"):
                out_links.append(f'<span>📧 <a href="{href}">{etiqueta}</a></span>')
            else:
                out_links.append(f'<span>🔗 <a href="{href}" target="_blank" rel="noopener">{etiqueta}</a></span>')
        else:
            out_links.append(f"<span>🔗 {etiqueta}</span>")
    lk = '<div class="ayuda-link">' + " &nbsp;·&nbsp; ".join(out_links) + "</div>"
    return (f'<div class="ayuda-card"><div class="t"><span class="n">{n}</span>{t}</div>'
            f'<div class="d">{d}</div>{lk}</div>')


def img(src, alt):
    return f'<div class="ayuda-img"><img src="{src}" alt="{alt}" loading="lazy" decoding="async"></div>'


# ── Ítems: (titulo, desc) por idioma + links (es,en,pt,zh,href) ────────────
# formato: dict(t=(es,en,pt,zh), d=(es,en,pt,zh), links=[...])
ITEMS = [
dict(t=("Becas PAE – Universidad de San Andrés (Chubut y Santa Cruz)",
        "PAE Scholarships – Universidad de San Andrés (Chubut and Santa Cruz)",
        "Bolsas PAE – Universidade de San Andrés (Chubut e Santa Cruz)",
        "PAE 奖学金——圣安德烈斯大学（丘布特省和圣克鲁斯省）"),
     d=("Cobertura del 100% del arancel universitario, alojamiento y gastos de manutención para estudiantes mujeres de Chubut y Santa Cruz interesadas en carreras como Negocios Digitales, Ciencias del Comportamiento, Ingeniería Industrial e Ingeniería en Inteligencia Artificial. La convocatoria es anual; la próxima edición se anunciará para 2027.",
        "100% coverage of university tuition, accommodation and living expenses for female students from Chubut and Santa Cruz interested in degrees such as Digital Business, Behavioural Sciences, Industrial Engineering and Artificial Intelligence Engineering. The call is annual; the next edition will be announced for 2027.",
        "Cobertura de 100% da mensalidade universitária, alojamento e despesas de manutenção para estudantes mulheres de Chubut e Santa Cruz interessadas em cursos como Negócios Digitais, Ciências do Comportamento, Engenharia Industrial e Engenharia em Inteligência Artificial. A chamada é anual; a próxima edição será anunciada para 2027.",
        "面向丘布特省和圣克鲁斯省的女大学生，提供 100% 的学费、住宿和生活费用资助，面向数字商务、行为科学、工业工程和人工智能工程等专业。每年申报一次；下一届将于 2027 年公布。"),
     links=[("Sitio oficial y bases","Official site and terms","Site oficial e bases","官方网站及条件","https://www.becaspae.com")]),

dict(t=("Becas Universitarias PAE – Región del Golfo San Jorge y Neuquén",
        "PAE University Scholarships – Gulf of San Jorge Region and Neuquén",
        "Bolsas Universitárias PAE – Região do Golfo San Jorge e Neuquén",
        "PAE 大学奖学金——圣豪尔赫湾地区和内乌肯省"),
     d=("Programa con más de 20 años de trayectoria, destinado a estudiantes ingresantes o avanzados de carreras de ingeniería (Petróleo, Química, Mecánica, Electrónica, Electromecánica, Industrial, Civil, Forestal) y Geología, en universidades públicas de Chubut, Santa Cruz y Neuquén. La convocatoria es anual; la próxima edición se anunciará para 2027.",
        "A programme with more than 20 years of history, aimed at new or advanced students of engineering (Petroleum, Chemical, Mechanical, Electronic, Electromechanical, Industrial, Civil, Forestry) and Geology at public universities in Chubut, Santa Cruz and Neuquén. The call is annual; the next edition will be announced for 2027.",
        "Programa com mais de 20 anos de trajetória, destinado a estudantes ingressantes ou avançados de cursos de engenharia (Petróleo, Química, Mecânica, Eletrônica, Eletromecânica, Industrial, Civil, Florestal) e Geologia, em universidades públicas de Chubut, Santa Cruz e Neuquén. A chamada é anual; a próxima edição será anunciada para 2027.",
        "拥有 20 多年历史的项目，面向丘布特、圣克鲁斯和内乌肯省公立大学的工程专业（石油、化学、机械、电子、机电、工业、土木、林业）和地质学专业的新生或在读学生。每年申报一次；下一届将于 2027 年公布。"),
     links=[("Sitio oficial y bases","Official site and terms","Site oficial e bases","官方网站及条件","https://www.becaspae.com")]),

dict(t=("Becas Fundación YPF","YPF Foundation Scholarships","Bolsas Fundación YPF","YPF 基金会奖学金"),
     d=("254 estudiantes de carreras estratégicas para el sector energético integran el ciclo 2026, con 69 nuevos becarios incorporados en abril. Cubre provincias como Chubut, Neuquén, Río Negro, Santa Cruz y Tierra del Fuego. La inscripción es anual; la próxima convocatoria se anunciará para 2027.",
        "254 students on strategic degrees for the energy sector make up the 2026 cohort, with 69 new scholarship holders joining in April. It covers provinces such as Chubut, Neuquén, Río Negro, Santa Cruz and Tierra del Fuego. Enrolment is annual; the next call will be announced for 2027.",
        "254 estudantes de carreiras estratégicas para o setor energético integram o ciclo 2026, com 69 novos bolsistas incorporados em abril. Cobre províncias como Chubut, Neuquén, Río Negro, Santa Cruz e Terra do Fogo. A inscrição é anual; a próxima chamada será anunciada para 2027.",
        "2026 年度共 254 名能源领域战略性专业学生入选，其中 4 月新增 69 名获奖者。覆盖丘布特、内乌肯、里奥内格罗、圣克鲁斯和火地岛等省份。报名每年一次；下一届将于 2027 年公布。"),
     links=[("Sitio oficial y formulario","Official site and application form","Site oficial e formulário","官方网站及申请表","https://becas.fundacionypf.org.ar/")]),

dict(t=("Becas Universitarias Newmont – Santa Cruz",
        "Newmont University Scholarships – Santa Cruz",
        "Bolsas Universitárias Newmont – Santa Cruz",
        "纽蒙特大学奖学金——圣克鲁斯省"),
     d=("Diez jóvenes santacruceños fueron seleccionados en 2026. El programa contempla un aporte económico mensual para manutención y materiales de estudio, inicialmente por 12 meses con posibilidad de renovación, más mentorías con profesionales de la compañía y visitas a la operación minera. Dirigido a estudiantes de Ingeniería Electromecánica, Ingeniería Química y Geología en UTN y UNPA.",
        "Ten young people from Santa Cruz were selected in 2026. The programme provides a monthly allowance for living costs and study materials, initially for 12 months with the possibility of renewal, plus mentoring with company professionals and visits to the mining operation. Aimed at Electromechanical Engineering, Chemical Engineering and Geology students at UTN and UNPA.",
        "Dez jovens de Santa Cruz foram selecionados em 2026. O programa prevê um aporte econômico mensal para manutenção e materiais de estudo, inicialmente por 12 meses com possibilidade de renovação, além de mentorias com profissionais da companhia e visitas à operação mineradora. Destinado a estudantes de Engenharia Eletromecânica, Engenharia Química e Geologia na UTN e na UNPA.",
        "2026 年共选出 10 名圣克鲁斯省青年。项目提供每月生活费和学材补助，最初为期 12 个月、可续期，另含公司专业人员导师指导和矿区参观。面向 UTN 和 UNPA 的机电工程、化学工程和地质学专业学生。"),
     links=[("Programa de Becas de Grado Newmont","Newmont Degree Scholarship Programme","Programa de Bolsas de Graduação Newmont","纽蒙特学位奖学金项目",""),
            ("programascomunitarios_cn@newmont.com","programascomunitarios_cn@newmont.com","programascomunitarios_cn@newmont.com","programascomunitarios_cn@newmont.com","mailto:programascomunitarios_cn@newmont.com")]),

dict(t=("Becas «Acompañamiento a las Trayectorias Académicas» – UNPA Caleta Olivia",
        "«Academic Trajectory Support» Scholarships – UNPA Caleta Olivia",
        "Bolsas «Acompanhamento às Trajetórias Acadêmicas» – UNPA Caleta Olivia",
        "“学业路径陪伴”奖学金——UNPA 卡莱塔奥利维亚校区"),
     d=("Estímulo de $180.000 mensuales durante cuatro meses (septiembre a diciembre de 2026) para estudiantes avanzados de la Unidad Académica Caleta Olivia que hayan aprobado más del 75% de la carrera, estén cursando materias o en proceso de tesis y tengan promedio no inferior a 7. La convocatoria 2026 tuvo 12 beneficiarios y se articula con el Programa de Acompañamiento a las Trayectorias Académicas.",
        "A $180,000 monthly grant for four months (September to December 2026) for advanced students at the Caleta Olivia Academic Unit who have passed more than 75% of their degree, are taking courses or working on their thesis, and have an average of no less than 7. The 2026 call had 12 recipients and is linked to the Academic Trajectory Support Programme.",
        "Estímulo de $180.000 mensais durante quatro meses (setembro a dezembro de 2026) para estudantes avançados da Unidade Acadêmica Caleta Olivia que tenham aprovado mais de 75% do curso, estejam cursando disciplinas ou em processo de tese e tenham média não inferior a 7. A chamada de 2026 teve 12 beneficiários e se articula com o Programa de Acompanhamento às Trajetórias Acadêmicas.",
        "面向卡莱塔奥利维亚校区的在读高年级学生，提供每月 180,000 比索、为期四个月（2026 年 9 月至 12 月）的资助，要求已通过 75% 以上课程、正在修课或撰写论文、平均分不低于 7。2026 年度共有 12 名受益人，与“学业路径陪伴”项目相衔接。"),
     links=[("Información oficial","Official information","Informação oficial","官方信息","https://www.uaco.unpa.edu.ar")]),

dict(t=("Becas Fundación Banco del Chubut – Convocatoria 2027",
        "Banco del Chubut Foundation Scholarships – 2027 Call",
        "Bolsas Fundación Banco del Chubut – Chamada 2027",
        "丘布特银行基金会奖学金——2027 年度申报"),
     d=("Lanzadas en el marco del festival «Alta Data» (noviembre de 2026), amplían las posibilidades de acceso a la educación superior e incorporan carreras terciarias, tecnicaturas y diplomaturas en modalidad virtual.",
        "Launched as part of the «Alta Data» festival (November 2026), they broaden access to higher education and add tertiary courses, technical programmes and diplomas delivered online.",
        "Lançadas no marco do festival «Alta Data» (novembro de 2026), ampliam as possibilidades de acesso à educação superior e incorporam cursos terciários, cursos técnicos e especializações na modalidade virtual.",
        "在“Alta Data”节（2026 年 11 月）上推出，扩大了接受高等教育的机会，并纳入大专课程、技术课程和在线文凭课程。"),
     links=[("Información","Information","Informação","信息","https://www.fundacionbancodelchubut.org.ar")]),

dict(t=("«Incubar Futuro» – Chubut","«Incubar Futuro» – Chubut","«Incubar Futuro» – Chubut","“孵化未来”——丘布特省"),
     d=("Aportes de $2 millones por proyecto ganador (cuatro categorías: ambiental, sociocomunitaria, creativa y digital; $8 millones en total). Dirigido a jóvenes de 16 a 23 años con una idea de proyecto productivo o emprendimiento en marcha. Lanzado en noviembre de 2026 en el festival «Alta Data» en Trelew.",
        "Grants of $2 million per winning project (four categories: environmental, social-community, creative and digital; $8 million in total). Aimed at young people aged 16 to 23 with an idea for a productive project or a business under way. Launched in November 2026 at the «Alta Data» festival in Trelew.",
        "Aportes de $2 milhões por projeto vencedor (quatro categorias: ambiental, sociocomunitária, criativa e digital; $8 milhões no total). Dirigido a jovens de 16 a 23 anos com uma ideia de projeto produtivo ou empreendimento em andamento. Lançado em novembro de 2026 no festival «Alta Data» em Trelew.",
        "每个获奖项目资助 200 万比索（四个类别：环保、社会公益、创意和数字；总额 800 万比索）。面向 16 至 23 岁、拥有生产性项目创意或正在创业的年轻人。2026 年 11 月在特雷利乌的“Alta Data”节上推出。"),
     links=[("Bases y condiciones","Terms and conditions","Bases e condições","申报条件","https://www.fundacionbancodelchubut.org.ar")]),

dict(t=("Emprendedoras y Emprendedores de Río Negro 2026",
        "Río Negro Entrepreneurs 2026",
        "Empreendedoras e Empreendedores de Río Negro 2026",
        "里奥内格罗省创业者 2026"),
     d=("Programa anual de Banco Patagonia y Fundación Nobleza Obliga. En su 11ª edición (2026), cerca de 1.000 proyectos se inscribieron y los tres ganadores se repartieron $5.500.000 en capital semilla ($2.500.000 para el 1° puesto, $1.900.000 para el 2° y $1.100.000 para el 3°), más una Mención Especial de $600.000 con perspectiva de género. Todos los participantes accedieron a capacitaciones en IA, finanzas, marketing y negociación.",
        "An annual programme by Banco Patagonia and Fundación Nobleza Obliga. In its 11th edition (2026), nearly 1,000 projects applied and the three winners shared $5,500,000 in seed capital ($2,500,000 for 1st place, $1,900,000 for 2nd and $1,100,000 for 3rd), plus a $600,000 Special Mention with a gender perspective. All participants gained access to training in AI, finance, marketing and negotiation.",
        "Programa anual do Banco Patagonia e da Fundación Nobleza Obliga. Em sua 11ª edição (2026), cerca de 1.000 projetos se inscreveram e os três vencedores dividiram $5.500.000 em capital semente ($2.500.000 para o 1º lugar, $1.900.000 para o 2º e $1.100.000 para o 3º), além de uma Menção Especial de $600.000 com perspectiva de gênero. Todos os participantes tiveram acesso a capacitações em IA, finanças, marketing e negociação.",
        "由巴塔哥尼亚银行和 Nobleza Obliga 基金会主办的年度项目。第 11 届（2026 年）共收到近 1000 个项目申报，前三名共获得 550 万比索种子资金（第一名 250 万、第二名 190 万、第三名 110 万），另设 60 万比索的性别视角特别提名奖。所有参赛者均可参加人工智能、金融、营销和谈判培训。"),
     links=[("Sitio oficial","Official site","Site oficial","官方网站","https://www.emprendedoresrionegro.com")]),

dict(t=("RIMI – Régimen de Incentivo para las Medianas Inversiones (Ley 27.802)",
        "RIMI – Incentive Regime for Medium-Sized Investments (Law 27,802)",
        "RIMI – Regime de Incentivo para as Médias Inversões (Lei 27.802)",
        "RIMI——中型投资激励制度（第 27,802 号法律）"),
     d=("Régimen nacional dirigido a MiPyMEs que realicen inversiones productivas. Beneficios: amortización acelerada en Ganancias, devolución anticipada de IVA y reducción del IVA eléctrico para riego agroindustrial. Montos mínimos de inversión: USD 150.000 (micro), USD 600.000 (pequeña), USD 900.000 (mediana tramo 1) y USD 9.000.000 (mediana tramo 2). Para sistemas de riego, eficiencia energética y mallas antigranizo no hay monto mínimo.",
        "A national regime aimed at MSMEs making productive investments. Benefits: accelerated depreciation under income tax, early VAT refund and a reduction of the VAT on electricity for agro-industrial irrigation. Minimum investment amounts: USD 150,000 (micro), USD 600,000 (small), USD 900,000 (medium tier 1) and USD 9,000,000 (medium tier 2). For irrigation systems, energy efficiency and anti-hail netting there is no minimum.",
        "Regime nacional dirigido a MiPyMEs que realizem investimentos produtivos. Benefícios: amortização acelerada no imposto de renda, devolução antecipada de IVA e redução do IVA elétrico para irrigação agroindustrial. Montantes mínimos de investimento: USD 150.000 (micro), USD 600.000 (pequena), USD 900.000 (média faixa 1) e USD 9.000.000 (média faixa 2). Para sistemas de irrigação, eficiência energética e telas antigranizo não há montante mínimo.",
        "面向进行生产性投资的中小微企业的全国性制度。优惠包括：所得税加速摊销、增值税提前返还，以及农工业灌溉用电增值税减免。最低投资额：15 万美元（微型）、60 万美元（小型）、90 万美元（中型第一档）和 900 万美元（中型第二档）。灌溉系统、能效和防冰雹网项目无最低投资额。"),
     links=[("Información oficial (ARCA)","Official information (ARCA)","Informação oficial (ARCA)","官方信息（ARCA）","https://www.argentina.gob.ar")]),

dict(t=("«Invierta en Neuquén» (Ley 3.502)","«Invest in Neuquén» (Law 3,502)","«Invista em Neuquén» (Lei 3.502)","“投资内乌肯”（第 3,502 号法律）"),
     d=("Régimen provincial de promoción de inversiones. Otorga estabilidad fiscal por hasta 10 años, exenciones impositivas, acceso a tierras públicas, garantías del FOGANEU y líneas de financiamiento a tasas subsidiadas. Dirigido a sectores como energía, logística, agroindustria, ciencia y tecnología, turismo, salud e hidrocarburos.",
        "A provincial investment promotion regime. It grants fiscal stability for up to 10 years, tax exemptions, access to public land, FOGANEU guarantees and financing lines at subsidised rates. Aimed at sectors such as energy, logistics, agri-industry, science and technology, tourism, health and hydrocarbons.",
        "Regime provincial de promoção de investimentos. Concede estabilidade fiscal por até 10 anos, isenções fiscais, acesso a terras públicas, garantias do FOGANEU e linhas de financiamento com taxas subsidiadas. Dirigido a setores como energia, logística, agroindústria, ciência e tecnologia, turismo, saúde e hidrocarbonetos.",
        "省级投资促进制度。提供最长 10 年的财政稳定性、税收减免、公共土地准入、FOGANEU 担保和贴息融资渠道。面向能源、物流、农工业、科技、旅游、健康和油气等行业。"),
     links=[("Sitio oficial","Official site","Site oficial","官方网站","https://invierta.neuquen.gob.ar")]),

dict(t=("Régimen de Promoción Económica e Industrial – Río Negro (Ley 5.766)",
        "Economic and Industrial Promotion Regime – Río Negro (Law 5,766)",
        "Regime de Promoção Econômica e Industrial – Río Negro (Lei 5.766)",
        "经济和工业促进制度——里奥内格罗省（第 5,766 号法律）"),
     d=("Dirigido a PYMES que amplíen su capacidad operativa en más del 50%, se trasladen a la provincia o se radiquen en parques industriales. Beneficios: exención o reducción de tributos provinciales por hasta 15 años o un bono de crédito fiscal endosable de hasta el 20% de la inversión (hasta el 40% en proyectos liderados por mujeres), estabilidad fiscal por 10 años y prioridad en créditos subsidiados.",
        "Aimed at SMEs that expand their operating capacity by more than 50%, move to the province or set up in industrial parks. Benefits: exemption or reduction of provincial taxes for up to 15 years, or a transferable tax-credit voucher of up to 20% of the investment (up to 40% for women-led projects), 10 years of fiscal stability and priority access to subsidised credit.",
        "Dirigido a PMEs que ampliem sua capacidade operacional em mais de 50%, se transfiram para a província ou se instalem em parques industriais. Benefícios: isenção ou redução de tributos provinciais por até 15 anos ou um bônus de crédito fiscal endossável de até 20% do investimento (até 40% em projetos liderados por mulheres), estabilidade fiscal por 10 anos e prioridade em créditos subsidiados.",
        "面向经营能力扩大 50% 以上、迁入本省或入驻工业园区的中小企业。优惠包括：最长 15 年减免省级税费，或获得最高相当于投资额 20% 的可背书税收抵免券（女性主导的项目最高 40%）、10 年财政稳定性以及贴息贷款的优先权。"),
     links=[("Información oficial (ADERN)","Official information (ADERN)","Informação oficial (ADERN)","官方信息（ADERN）","https://www.adern.gob.ar")]),

dict(t=("Régimen de Tierra del Fuego (Ley 19.640)",
        "Tierra del Fuego Regime (Law 19,640)",
        "Regime da Terra do Fogo (Lei 19.640)",
        "火地岛制度（第 19,640 号法律）"),
     d=("Régimen de promoción industrial con beneficios fiscales y aduaneros para empresas radicadas en el territorio. Vigencia extendida hasta el 31 de diciembre de 2038.",
        "An industrial promotion regime with tax and customs benefits for companies based in the territory. Extended until 31 December 2038.",
        "Regime de promoção industrial com benefícios fiscais e aduaneiros para empresas instaladas no território. Vigência estendida até 31 de dezembro de 2038.",
        "面向在本地区设立企业的工业促进制度，提供税收和海关优惠。有效期延长至 2038 年 12 月 31 日。"),
     links=[("Información oficial: Régimen de la Ley N° 19.640","Official information: Law No. 19,640 Regime","Informação oficial: Regime da Lei Nº 19.640","官方信息：第 19,640 号法律制度","")]),

dict(t=("FOGANEU (Neuquén) y FOGARIO (Río Negro)",
        "FOGANEU (Neuquén) and FOGARIO (Río Negro)",
        "FOGANEU (Neuquén) e FOGARIO (Río Negro)",
        "FOGANEU（内乌肯）和 FOGARIO（里奥内格罗）"),
     d=("Fondos de garantía provinciales que permiten a proveedores locales acceder a financiamiento de largo plazo sin quedar limitados por el análisis de balances históricos.",
        "Provincial guarantee funds that allow local suppliers to access long-term financing without being constrained by the analysis of historical balance sheets.",
        "Fundos de garantia provinciais que permitem a fornecedores locais acessar financiamento de longo prazo sem ficarem limitados pela análise de balanços históricos.",
        "省级担保基金，使本地供应商能够获得长期融资，而不受历史资产负债表分析的限制。"),
     links=[("FOGANEU: Fondo de Garantías del Neuquén","FOGANEU: Neuquén Guarantee Fund","FOGANEU: Fundo de Garantias do Neuquén","FOGANEU：内乌肯担保基金",""),
            ("FOGARIO","FOGARIO","FOGARIO","FOGARIO","https://www.fogario.rionegro.gov.ar")]),

dict(t=("Becas Patagonia (fusión de Beca Aysén, Beca Patagonia Aysén y Beca Magallanes)",
        "Patagonia Scholarships (merger of Beca Aysén, Beca Patagonia Aysén and Beca Magallanes)",
        "Bolsas Patagonia (fusão da Beca Aysén, Beca Patagonia Aysén e Beca Magallanes)",
        "巴塔哥尼亚奖学金（艾森奖学金、巴塔哥尼亚艾森奖学金和麦哲伦奖学金合并）"),
     d=("A partir de 2027, las tres becas históricas se fusionan en un programa unificado. Los montos de referencia de la Beca Magallanes y Antártica Chilena (BMA) son de $1.090.650 anuales de libre disposición, distribuidos en hasta 10 cuotas.",
        "From 2027, the three historic scholarships merge into a single programme. The reference amounts for the Magallanes and Chilean Antarctic Scholarship (BMA) are $1,090,650 per year of unrestricted use, paid in up to 10 instalments.",
        "A partir de 2027, as três bolsas históricas se fundem em um programa unificado. Os valores de referência da Beca Magallanes e Antártica Chilena (BMA) são de $1.090.650 anuais de livre disposição, distribuídos em até 10 parcelas.",
        "自 2027 年起，三项传统奖学金合并为统一项目。麦哲伦和智利南极奖学金（BMA）的参考金额为每年 1,090,650 比索、自由支配，最多分 10 期发放。"),
     links=[("Información oficial (ChileAtiende): Beca Patagonia Aysén (BPA)","Official information (ChileAtiende): Beca Patagonia Aysén (BPA)","Informação oficial (ChileAtiende): Beca Patagonia Aysén (BPA)","官方信息（ChileAtiende）：巴塔哥尼亚艾森奖学金（BPA）","https://www.chileatiende.cl")]),

dict(t=("Becas Laborales SENCE – Magallanes","SENCE Labour Scholarships – Magallanes","Bolsas Laborais SENCE – Magallanes","SENCE 劳动奖学金——麦哲伦大区"),
     d=("Programa de capacitación gratuita en oficios, incluyendo cursos de conducción y operación de maquinaria pesada (75 becas anunciadas en octubre de 2026) y formación para personas con discapacidad.",
        "A free training programme in trades, including driving and heavy-machinery operation courses (75 scholarships announced in October 2026) and training for people with disabilities.",
        "Programa de capacitação gratuita em ofícios, incluindo cursos de condução e operação de máquinas pesadas (75 bolsas anunciadas em outubro de 2026) e formação para pessoas com deficiência.",
        "免费职业技能培训项目，包括驾驶和重型机械操作课程（2026 年 10 月宣布 75 个名额）以及面向残障人士的培训。"),
     links=[("Postulación","Application","Inscrição","报名","https://www.eligetucurso.sence.cl")]),

dict(t=("Capital Semilla Emprende – Sercotec Magallanes",
        "Capital Semilla Emprende – Sercotec Magallanes",
        "Capital Semilla Emprende – Sercotec Magallanes",
        "创业种子资金 – Sercotec 麦哲伦"),
     d=("Subsidio de $3.500.000 para la creación de nuevos negocios. Entre $3 millones y $3,3 millones se destinan a inversiones en activos, habilitación de infraestructura y capital de trabajo; entre $200.000 y $500.000 a acciones de gestión empresarial. El beneficiario debe aportar el 3% del subsidio.",
        "A $3,500,000 subsidy for the creation of new businesses. Between $3 million and $3.3 million goes to investment in assets, infrastructure set-up and working capital; between $200,000 and $500,000 to business management actions. The beneficiary must contribute 3% of the subsidy.",
        "Subsídio de $3.500.000 para a criação de novos negócios. Entre $3 milhões e $3,3 milhões são destinados a investimentos em ativos, habilitação de infraestrutura e capital de giro; entre $200.000 e $500.000 a ações de gestão empresarial. O beneficiário deve aportar 3% do subsídio.",
        "为创办新企业提供 350 万比索补贴。其中 300 万至 330 万比索用于资产投资、基础设施建设和流动资金；20 万至 50 万比索用于企业管理行动。受益人须自筹补贴额的 3%。"),
     links=[("Bases y postulación","Terms and application","Bases e inscrição","申报条件及报名","https://www.sercotec.cl")]),

dict(t=("Capital Semilla Modo Empleo – Sercotec Magallanes",
        "Capital Semilla Modo Empleo – Sercotec Magallanes",
        "Capital Semilla Modo Empleo – Sercotec Magallanes",
        "就业模式种子资金 – Sercotec 麦哲伦"),
     d=("Subsidio no reembolsable de $3 millones, más asesoría y acompañamiento especializado, para la creación de nuevas pymes formales. Diseñado para fomentar la empleabilidad de personas que llevan al menos seis meses sin trabajo.",
        "A non-reimbursable $3 million subsidy, plus specialised advice and support, for the creation of new formal SMEs. Designed to foster the employability of people who have been out of work for at least six months.",
        "Subsídio não reembolsável de $3 milhões, mais assessoria e acompanhamento especializado, para a criação de novas pymes formais. Projetado para fomentar a empregabilidade de pessoas que estão há pelo menos seis meses sem trabalho.",
        "为创办新的正规中小企业提供 300 万比索无需偿还的补贴，另加专业咨询和陪伴支持。旨在提升失业至少六个月人员的就业能力。"),
     links=[("Bases y postulación","Terms and application","Bases e inscrição","申报条件及报名","https://www.sercotec.cl")]),

dict(t=("Capital Pioneras – Sercotec Aysén","Capital Pioneras – Sercotec Aysén","Capital Pioneras – Sercotec Aysén","先锋女性种子资金 – Sercotec 艾森"),
     d=("Subsidio de $3.500.000 para emprendedoras mujeres mayores de 18 años, con un aporte empresarial del 3%. Orientado a concretar planes de trabajo y fortalecer negocios liderados por mujeres en la región de Aysén.",
        "A $3,500,000 subsidy for women entrepreneurs over 18, with a 3% business contribution. Aimed at carrying out work plans and strengthening women-led businesses in the Aysén region.",
        "Subsídio de $3.500.000 para mulheres empreendedoras maiores de 18 anos, com um aporte empresarial de 3%. Orientado a concretizar planos de trabalho e fortalecer negócios liderados por mulheres na região de Aysén.",
        "面向 18 岁以上女性创业者提供 350 万比索补贴，企业自筹 3%。旨在落实工作计划、壮大艾森大区由女性主导的企业。"),
     links=[("Bases y postulación","Terms and application","Bases e inscrição","申报条件及报名","https://www.sercotec.cl")]),

dict(t=("Crece Multisectorial – Sercotec Aysén","Crece Multisectorial – Sercotec Aysén","Crece Multisectorial – Sercotec Aysén","多行业成长基金 – Sercotec 艾森"),
     d=("Fondo concursable para fortalecer la gestión de micro y pequeñas empresas y cooperativas. Un máximo de $1 millón puede destinarse a acciones de gestión empresarial (capacitación, asistencia técnica, marketing).",
        "A competitive fund to strengthen the management of micro and small businesses and cooperatives. Up to $1 million can be allocated to business management actions (training, technical assistance, marketing).",
        "Fundo concursável para fortalecer a gestão de micro e pequenas empresas e cooperativas. Um máximo de $1 milhão pode ser destinado a ações de gestão empresarial (capacitação, assistência técnica, marketing).",
        "竞标性基金，用于强化微型和小型企业及合作社的管理。最多 100 万比索可用于企业管理行动（培训、技术援助、营销）。"),
     links=[("Bases y postulación","Terms and application","Bases e inscrição","申报条件及报名","https://www.sercotec.cl")]),

dict(t=("Innova Región – Corfo Magallanes","Innova Región – Corfo Magallanes","Innova Región – Corfo Magallanes","区域创新 – Corfo 麦哲伦"),
     d=("Cofinancia proyectos de nuevos productos, procesos o servicios desde prototipo hasta validación comercial. Tope: $60.000.000 por proyecto. Cofinanciamiento: hasta 80% para micro y pequeña empresa, 60% para mediana y 40% para grande, con +10% adicional para empresas lideradas por mujeres.",
        "Co-finances projects for new products, processes or services from prototype to commercial validation. Cap: $60,000,000 per project. Co-financing: up to 80% for micro and small businesses, 60% for medium and 40% for large, with an additional +10% for women-led businesses.",
        "Cofinancia projetos de novos produtos, processos ou serviços desde o protótipo até a validação comercial. Teto: $60.000.000 por projeto. Cofinanciamento: até 80% para micro e pequena empresa, 60% para média e 40% para grande, com +10% adicional para empresas lideradas por mulheres.",
        "为新产品、新流程或新服务项目提供共同资助，从原型到商业验证。每个项目上限 6000 万比索。共同资助比例：微型和小型企业最高 80%、中型 60%、大型 40%，女性主导企业再增加 10%。"),
     links=[("Bases y postulación","Terms and application","Bases e inscrição","申报条件及报名","https://www.corfo.gob.cl")]),

dict(t=("Activa Desarrolla Inversión – Corfo Aysén",
        "Activa Desarrolla Inversión – Corfo Aysén",
        "Activa Desarrolla Inversión – Corfo Aysén",
        "Activa 投资发展 – Corfo 艾森"),
     d=("Financia hasta el 60% del costo total del proyecto, con un tope de $30 millones por iniciativa, para empresas que buscan fortalecer su capacidad productiva.",
        "Finances up to 60% of the total project cost, with a cap of $30 million per initiative, for businesses seeking to strengthen their productive capacity.",
        "Financia até 60% do custo total do projeto, com teto de $30 milhões por iniciativa, para empresas que buscam fortalecer sua capacidade produtiva.",
        "为希望增强生产能力的企业提供资助，最高覆盖项目总成本的 60%，每项计划上限 3000 万比索。"),
     links=[("Bases y postulación","Terms and application","Bases e inscrição","申报条件及报名","https://www.corfo.cl")]),

dict(t=("Bienes Públicos, Súmate a Innovar y PDT – Corfo Aysén",
        "Public Goods, Súmate a Innovar and PDT – Corfo Aysén",
        "Bens Públicos, Súmate a Innovar e PDT – Corfo Aysén",
        "公共产品、加入创新和 PDT – Corfo 艾森"),
     d=("Instrumentos de apoyo a la innovación y transferencia tecnológica. Bienes Públicos financia soluciones de uso colectivo para sectores productivos; Súmate a Innovar conecta empresas con especialistas y centros de conocimiento; PDT reduce brechas de productividad en pymes mediante transferencia de conocimiento.",
        "Instruments supporting innovation and technology transfer. Public Goods finances shared-use solutions for productive sectors; Súmate a Innovar connects businesses with specialists and knowledge centres; PDT closes productivity gaps in SMEs through knowledge transfer.",
        "Instrumentos de apoio à inovação e transferência tecnológica. Bens Públicos financia soluções de uso coletivo para setores produtivos; Súmate a Innovar conecta empresas com especialistas e centros de conhecimento; PDT reduz lacunas de produtividade em pymes por meio de transferência de conhecimento.",
        "支持创新和技术转移的工具。公共产品资助面向生产部门的集体使用解决方案；加入创新帮助企业对接专家和知识中心；PDT 通过知识转移缩小中小企业的生产率差距。"),
     links=[("Información oficial","Official information","Informação oficial","官方信息","https://www.corfo.cl")]),

dict(t=("Digitaliza tu Almacén 2026 – Sercotec Aysén",
        "Digitaliza tu Almacén 2026 – Sercotec Aysén",
        "Digitaliza tu Almacén 2026 – Sercotec Aysén",
        "2026 商店数字化 – Sercotec 艾森"),
     d=("Subsidios de hasta $3 millones para que 23 negocios de barrio incorporen herramientas digitales, con un 83% de proyectos liderados por mujeres.",
        "Subsidies of up to $3 million so that 23 neighbourhood shops can adopt digital tools, with 83% of projects led by women.",
        "Subsídios de até $3 milhões para que 23 negócios de bairro incorporem ferramentas digitais, com 83% dos projetos liderados por mulheres.",
        "为 23 家社区商店提供最高 300 万比索补贴，帮助其引入数字化工具，其中 83% 的项目由女性主导。"),
     links=[("Bases y postulación","Terms and application","Bases e inscrição","申报条件及报名","https://www.sercotec.cl")]),

dict(t=("Programa de Fortalecimiento del Litoral – Corfo Aysén",
        "Coastline Strengthening Programme – Corfo Aysén",
        "Programa de Fortalecimento do Litoral – Corfo Aysén",
        "海岸线强化计划 – Corfo 艾森"),
     d=("Inversión de $490 millones en cinco líneas: Áreas de Manejo, Bienes Públicos, Red Asociativa, Red Proveedores y PAR Islas Huichas.",
        "An investment of $490 million across five lines: Management Areas, Public Goods, Associative Network, Supplier Network and PAR Islas Huichas.",
        "Investimento de $490 milhões em cinco linhas: Áreas de Manejo, Bens Públicos, Rede Associativa, Rede Fornecedores e PAR Islas Huichas.",
        "在五个方向投入 4.9 亿比索：管理区、公共产品、协作网络、供应商网络和 PAR 韦查斯群岛。"),
     links=[("Información oficial","Official information","Informação oficial","官方信息","https://www.corfo.cl")]),

dict(t=("DFL-15 – Magallanes","DFL-15 – Magallanes","DFL-15 – Magallanes","DFL-15 – 麦哲伦"),
     d=("Franquicia tributaria que bonifica el 20% de las inversiones o reinversiones productivas ejecutadas por micro, pequeñas y medianas empresas en zonas extremas. La convocatoria 2026 abrió el 15 de noviembre y cierra el 31 de diciembre.",
        "A tax credit that reimburses 20% of productive investments or reinvestments made by micro, small and medium-sized businesses in extreme zones. The 2026 call opened on 15 November and closes on 31 December.",
        "Franquia tributária que bonifica 20% dos investimentos ou reinvestimentos produtivos executados por micro, pequenas e médias empresas em zonas extremas. A chamada de 2026 abriu em 15 de novembro e encerra em 31 de dezembro.",
        "一种税收优惠，对在极端地区开展生产性投资或再投资的中小微企业补贴其 20%。2026 年度申报于 11 月 15 日开放，12 月 31 日截止。"),
     links=[("Bases y postulación","Terms and application","Bases e inscrição","申报条件及报名","https://www.corfo.gob.cl")]),

dict(t=("Subsidio a la Contratación – SENCE Magallanes",
        "Hiring Subsidy – SENCE Magallanes",
        "Subsídio à Contratação – SENCE Magallanes",
        "雇佣补贴 – SENCE 麦哲伦"),
     d=("Bonifica hasta el 50% de un Ingreso Mínimo Mensual por cada trabajador hombre contratado y hasta el 60% en el caso de trabajadoras, por un período máximo de cuatro meses. Dispone de 399 cupos para la región.",
        "Reimburses up to 50% of a Monthly Minimum Income for each male worker hired and up to 60% for female workers, for a maximum of four months. There are 399 places available for the region.",
        "Bonifica até 50% de uma Renda Mínima Mensal por cada trabalhador homem contratado e até 60% no caso de trabalhadoras, por um período máximo de quatro meses. Dispõe de 399 vagas para a região.",
        "每雇佣一名男性工人，最多补贴一份月最低收入的 50%；女性工人最高 60%，最长为四个月。本大区共有 399 个名额。"),
     links=[("Postulación","Application","Inscrição","报名","https://www.subsidioalempleo.cl")]),

dict(t=("Cupón «Pesca Artesanal» – Magallanes","«Pesca Artesanal» Voucher – Magallanes","Cupom «Pesca Artesanal» – Magallanes","“手工渔业”券 – 麦哲伦"),
     d=("Aporte de $100.000 mensuales por embarcación (hasta 6 cuotas, tope de $600.000 por beneficiario), exclusivo para compra de combustible en estaciones de servicio.",
        "A $100,000 monthly contribution per vessel (up to 6 instalments, capped at $600,000 per beneficiary), exclusively for buying fuel at service stations.",
        "Aporte de $100.000 mensais por embarcação (até 6 parcelas, teto de $600.000 por beneficiário), exclusivo para compra de combustível em postos de serviço.",
        "每艘船每月补贴 10 万比索（最多 6 期，每个受益人上限 60 万比索），仅用于在加油站购买燃料。"),
     links=[("Información oficial: ChileAtiende – Cupón Pesca Artesanal","Official information: ChileAtiende – Pesca Artesanal Voucher","Informação oficial: ChileAtiende – Cupom Pesca Artesanal","官方信息：ChileAtiende – 手工渔业券","https://www.chileatiende.cl")]),
]


# ── Introducción / cierre (por idioma) ─────────────────────────────────────
INTRO = {
"es": ("En un contexto de crisis económica, ajuste fiscal, inflación, sequías y creciente incertidumbre para producir y emprender, la Patagonia argentina y chilena no solo enfrenta dificultades: también cuenta con un conjunto de herramientas concretas que siguen vigentes para sostener el empleo, la formación y la inversión productiva. Becas para estudiantes, capital semilla para emprendedores, incentivos fiscales para la inversión, subsidios al empleo y al combustible, fondos de garantía y programas de financiamiento de Corfo y Sercotec conforman un entramado de apoyo que, lejos de ser una promesa declamada, está disponible —con montos, requisitos y fechas— para quienes buscan abrirse camino en el sur. Este informe reúne, uno por uno, esos programas vigentes, con los enlaces para acceder a la información oficial, porque conocerlos y difundirlos también es una forma de respirar en medio de la tormenta."),
"en": ("Against a backdrop of economic crisis, fiscal adjustment, inflation, droughts and growing uncertainty for producing and doing business, Argentine and Chilean Patagonia does not only face difficulties: it also has a set of concrete tools that remain in force to sustain jobs, training and productive investment. Student scholarships, seed capital for entrepreneurs, tax incentives for investment, employment and fuel subsidies, guarantee funds and Corfo and Sercotec financing programmes make up a support network that, far from being a hollow promise, is available —with amounts, requirements and deadlines— for those seeking to forge a path in the south. This report gathers, one by one, those programmes in force in 2026, with the links to access the official information, because knowing them and spreading the word is also a way to breathe in the middle of the storm."),
"pt": ("Em um contexto de crise econômica, ajuste fiscal, inflação, secas e crescente incerteza para produzir e empreender, a Patagônia argentina e chilena não apenas enfrenta dificuldades: também conta com um conjunto de ferramentas concretas que seguem vigentes para sustentar o emprego, a formação e o investimento produtivo. Bolsas para estudantes, capital semente para empreendedores, incentivos fiscais para o investimento, subsídios ao emprego e ao combustível, fundos de garantia e programas de financiamento da Corfo e do Sercotec formam uma rede de apoio que, longe de ser uma promessa vazia, está disponível —com valores, requisitos e prazos— para quem busca abrir caminho no sul. Este informe reúne, um a um, esses programas vigentes em 2026, com os links para acessar a informação oficial, porque conhecê-los e divulgá-los também é uma forma de respirar em meio à tormenta."),
"zh": ("在经济危机、财政调整、通货膨胀、干旱以及生产和创业不确定性日益加剧的背景下，阿根廷和智利的巴塔哥尼亚不仅面临困难，也拥有一整套仍在生效的具体工具，用以支撑就业、培训和生产性投资。学生奖学金、创业者种子资金、投资税收激励、就业和燃料补贴、担保基金以及 Corfo 和 Sercotec 的融资计划，共同构成一张支持网络——它绝非空洞的承诺，而是以明确的金额、要求和期限提供给所有希望在南纬之地开辟道路的人。本报告逐项梳理了 2026 年仍生效的这些计划，并附上获取官方信息的链接，因为了解并传播它们，也是在风暴中呼吸的一种方式。"),
}

OUTRO = {
"es": "Este listado es una fotografía de los programas vigentes o de convocatoria anual en la Patagonia argentina y chilena. Algunos instrumentos son de ventanilla permanente (como los regímenes de promoción provincial o el RIMI), otros tienen fechas de cierre específicas (DFL-15 hasta el 31 de diciembre, por ejemplo) y varios son de convocatoria anual. Conocerlos, difundirlos y usarlos es también una forma de hacer que la rueda siga girando en el sur.",
"en": "This list is a snapshot of the programmes in force or running annual calls in Argentine and Chilean Patagonia. Some instruments are permanently open (such as the provincial promotion regimes or RIMI), others have specific closing dates (DFL-15 until 31 December, for example) and several run annual calls. Knowing them, spreading the word and using them is also a way to keep the wheel turning in the south.",
"pt": "Esta lista é um retrato dos programas vigentes ou de chamada anual na Patagônia argentina e chilena. Alguns instrumentos são de janela permanente (como os regimes de promoção provincial ou o RIMI), outros têm datas de encerramento específicas (DFL-15 até 31 de dezembro, por exemplo) e vários são de chamada anual. Conhecê-los, divulgá-los e usá-los também é uma forma de manter a roda girando no sul.",
"zh": "这份清单是阿根廷和智利巴塔哥尼亚地区现行有效或每年申报的计划的一幅快照。有些工具是长期开放的（如省级促进制度或 RIMI），有些则有特定的截止日期（例如 DFL-15 截至 12 月 31 日），还有一些是年度申报。了解、传播并使用它们，同样是让南方的车轮继续转动的一种方式。",
}

# ── Secciones: (clave de país/sub, rango de ítems 1..27, imagen a insertar antes) ──
# Imagen: None, o ("IMG_*", alt por idioma)
PAIS = {
"es": "🇦🇷 Argentina", "en": "🇦🇷 Argentina", "pt": "🇦🇷 Argentina", "zh": "🇦🇷 阿根廷",
}
PAIS_CL = {
"es": "🇨🇱 Chile (Regiones de Aysén y Magallanes)",
"en": "🇨🇱 Chile (Aysén and Magallanes Regions)",
"pt": "🇨🇱 Chile (Regiões de Aysén e Magallanes)",
"zh": "🇨🇱 智利（艾森和麦哲伦大区）",
}
SUB = {
"becas": ("Becas y formación", "Scholarships and training", "Bolsas e formação", "奖学金与培训"),
"semilla": ("Capital semilla y emprendimiento", "Seed capital and entrepreneurship", "Capital semente e empreendedorismo", "种子资金与创业"),
"inversion": ("Incentivos a la inversión y la producción", "Investment and production incentives", "Incentivos ao investimento e à produção", "投资与生产激励"),
"becas_cl": ("Becas y formación", "Scholarships and training", "Bolsas e formação", "奖学金与培训"),
"financia": ("Capital semilla y financiamiento (Sercotec y Corfo)", "Seed capital and financing (Sercotec and Corfo)", "Capital semente e financiamento (Sercotec e Corfo)", "种子资金与融资（Sercotec 和 Corfo）"),
"empleo": ("Subsidios al empleo y sectores específicos (Chile)", "Employment subsidies and specific sectors (Chile)", "Subsídios ao emprego e setores específicos (Chile)", "就业补贴及特定行业（智利）"),
}

ALT_BECAS = ("Estudiante sonriente", "Smiling student", "Estudante sorridente", "微笑的学生")
ALT_EMPLEO = ("Trabajadores contentos", "Happy workers", "Trabalhadores contentes", "开心的工人们")


# ── Estructura de secciones ────────────────────────────────────────────────
def build_cuerpo(lang):
    LI = {"es":0,"en":1,"pt":2,"zh":3}[lang]
    def t(tup): return tup[LI]
    def item_html(n):
        it = ITEMS[n-1]
        tit = t(it["t"]); des = t(it["d"])
        return card(n, tit, des, it["links"], LI)

    out = [CSS, "<p>" + INTRO[lang] + "</p>"]
    out.append('<div class="ayuda-pais">' + PAIS[lang] + "</div>")
    # ARGENTINA
    out.append('<div class="ayuda-sub">' + t(SUB["becas"]) + "</div>")
    for n in range(1, 7): out.append(item_html(n))
    out.append(img(IMG_BECAS, t(ALT_BECAS)))
    out.append('<div class="ayuda-sub">' + t(SUB["semilla"]) + "</div>")
    for n in range(7, 9): out.append(item_html(n))
    out.append('<div class="ayuda-sub">' + t(SUB["inversion"]) + "</div>")
    for n in range(9, 14): out.append(item_html(n))
    # CHILE
    out.append('<div class="ayuda-pais">' + PAIS_CL[lang] + "</div>")
    out.append('<div class="ayuda-sub">' + t(SUB["becas_cl"]) + "</div>")
    for n in range(14, 16): out.append(item_html(n))
    out.append('<div class="ayuda-sub">' + t(SUB["financia"]) + "</div>")
    for n in range(16, 26): out.append(item_html(n))
    out.append(img(IMG_EMPLEO, t(ALT_EMPLEO)))
    out.append('<div class="ayuda-sub">' + t(SUB["empleo"]) + "</div>")
    for n in range(26, 28): out.append(item_html(n))
    out.append('<div class="ayuda-outro">' + OUTRO[lang] + "</div>")
    return "\n".join(out)


DATELINE = '<div style="font-size:.85rem;letter-spacing:.05em;text-transform:uppercase;color:#7aadcc;font-weight:600;margin-bottom:1.2rem">{}</div>'

entrada = {
    "id": BID,
    "titulo": "La Patagonia también respira: ayudas e incentivos productivos vigentes en la región",
    "bajada": "Becas, capital semilla, incentivos fiscales, subsidios al empleo y fondos de garantía: el mapa de herramientas vigentes en Argentina y Chile para sostener la formación, la inversión y el trabajo en el sur, con los enlaces oficiales.",
    "cuerpo": DATELINE.format("Patagonia — Informe GLOBALpatagonia") + "\n\n" + build_cuerpo("es"),
    "titulo_en": "Patagonia also breathes: productive aid and incentives in force in the region",
    "bajada_en": "Scholarships, seed capital, tax incentives, employment subsidies and guarantee funds: the map of tools in force in Argentina and Chile to sustain training, investment and work in the south, with the official links.",
    "cuerpo_en": DATELINE.format("Patagonia — GLOBALpatagonia Report") + "\n\n" + build_cuerpo("en"),
    "titulo_pt": "A Patagônia também respira: ajudas e incentivos produtivos vigentes na região",
    "bajada_pt": "Bolsas, capital semente, incentivos fiscais, subsídios ao emprego e fundos de garantia: o mapa de ferramentas vigentes na Argentina e no Chile para sustentar a formação, o investimento e o trabalho no sul, com os links oficiais.",
    "cuerpo_pt": DATELINE.format("Patagônia — Informe GLOBALpatagonia") + "\n\n" + build_cuerpo("pt"),
    "titulo_zh": "巴塔哥尼亚也在呼吸：该地区现行的生产性扶持与激励措施",
    "bajada_zh": "奖学金、种子资金、税收激励、就业补贴和担保基金：阿根廷和智利为支撑南方的培训、投资和就业而现行有效的工具一览，附官方链接。",
    "cuerpo_zh": DATELINE.format("巴塔哥尼亚 — GLOBALpatagonia 报道") + "\n\n" + build_cuerpo("zh"),
    "tag": "💰 Ayudas & Incentivos",
    "categoria": "economia|produccion",
    "fuente": "GLOBALpatagonia",
    "autor": "J. Martineau",
    "propio": True,
    "url_original": "",
    "pais": "argentina|chile",
    "imagen": IMG_PORTADA,
    "imagen_keywords": "ayudas incentivos produccion becas capital semilla argentina chile patagonia",
    "hashtags_en": "#Patagonia #Argentina #Chile #Incentives #Economy",
    "meta": "Informe · GLOBALpatagonia",
    "excluir_feed": True,
    "galeria": [],
    "fecha": "2026-12-01",
}

if __name__ == "__main__":
    propios = json.load(open(PROPIOS, encoding="utf-8"))
    historial = json.load(open(HISTORIAL, encoding="utf-8"))
    if any(p["id"] == BID for p in propios):
        raise SystemExit("Ya existe — abortando")
    if len(propios) >= MAX_ACTIVOS:
        m = propios.pop()
        historial.insert(0, m)
        print("Movido al historial:", m["id"])
    propios.insert(0, entrada)
    json.dump(propios, open(PROPIOS, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(historial, open(HISTORIAL, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("OK propios[0] =", BID, "| activos:", len(propios))
