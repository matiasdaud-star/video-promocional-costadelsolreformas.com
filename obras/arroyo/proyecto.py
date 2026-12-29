# Cocina, baño y suelos · Arroyo de la Miel (Benalmádena). Material: reel antiguo de la obra, recortado
# por abajo para quitar la marca de agua vieja (clips/ao_*).
exec(open(os.path.join(HERE, PROJ, "tiempos.py"), encoding="utf-8").read())
MAP_CLIP = "cg_mapa"          # el mapa de Benalmádena de la caseta (Arroyo de la Miel está en Benalmádena)
T = {
 "es": dict(
    hook1="De los años 90", hook2="a estrenar", hook_sub="REFORMA · ARROYO DE LA MIEL", hook_k=0.86,
    before="ANTES", brief="EL ENCARGO", ilus="Imagen ilustrativa",
    real="ANTES", ia_t="Y así quedó | la cocina",
    steps=["NIVELACIÓN", "VENTANAS NUEVAS", "SUELO NUEVO"],
    terrazo="SUELO ANTIGUO", nuevo="SUELO NUEVO", after="Así quedó",
    scope_k="LA REFORMA", scope_t="Llave en mano",
    scope=["Suelo nuevo en toda la casa", "Nivelación del pavimento", "Ventanas nuevas", "Baño renovado", "Cocina nueva"],
    end_t="Tu casa, como nueva", end_s="REFORMAS INTEGRALES · COSTA DEL SOL",
    cta="Pide tu presupuesto sin compromiso", cta_sub="PRESUPUESTO GRATIS · RESPUESTA EN 24 H",
    url="costadelsolreformas.com"),
 "en": dict(
    hook1="From the 90s", hook2="to brand new", hook_sub="RENOVATION · ARROYO DE LA MIEL", hook_k=0.86,
    before="BEFORE", brief="THE BRIEF", ilus="Illustrative image",
    real="BEFORE", ia_t="And here's how | the kitchen turned out",
    steps=["LEVELLING", "NEW WINDOWS", "NEW FLOORING"],
    terrazo="OLD FLOOR", nuevo="NEW FLOOR", after="The result",
    scope_k="THE RENOVATION", scope_t="Turnkey",
    scope=["New flooring throughout", "Floor levelling", "New windows", "Bathroom renovated", "New kitchen"],
    end_t="Your home, like new", end_s="FULL RENOVATIONS · COSTA DEL SOL",
    cta="Ask for your free quote", cta_sub="FREE QUOTE · REPLY WITHIN 24 H",
    url="costadelsolreformas.com/en"),
}[LANG]
VO_TXT = {
 "es": ["En Arroyo de la Miel, este piso seguía como en los noventa: | suelo de terrazo, ventanas viejas | y una cocina cansada.",
        "Primero, fuera el suelo antiguo, | y nivelamos todo el pavimento.",
        "Después, cambiamos todas las ventanas.",
        "Y un suelo nuevo efecto madera, | continuo, de las habitaciones a la cocina.",
        "Suelos, ventanas y baño renovados, | con nuestro propio equipo | y sin complicaciones para el cliente.",
        "Y así quedó la cocina: | muebles nuevos, diseñados a medida.",
        "Pide tu presupuesto sin compromiso. | Costa del Sol Reformas."],
 "en": ["In Arroyo de la Miel, this flat was still stuck in the nineties: | terrazzo floors, old windows | and a tired kitchen.",
        "First, the old floor came up, | and we levelled the whole subfloor.",
        "Then we replaced every window.",
        "And new wood-effect flooring, | running seamlessly from the bedrooms to the kitchen.",
        "Floors, windows and bathroom renovated, | by our own team, | with no hassle for the client.",
        "And here's how the kitchen turned out: | new units, designed to measure.",
        "Costa del Sol Reformas. | Ask for your free quote."],
}[LANG]
VO_LEN = {"es": [7.24, 3.47, 2.12, 5.72, 5.96, 3.63, 3.08],      # voz: Eduardo Belmonte
          "en": [6.19, 3.16, 2.12, 4.28, 6.43, 4.05, 3.00]}[LANG]  # inglés también con Eduardo

S = lambda t, d, fn, fade=0.0, **kw: dict(t=t, d=d, fn=fn, fade=fade, kw=kw)
COC_ANTES = ("clip", "ao_cocina_antes", 0.4)
COC_IA = os.path.join(ASSETS, "cocina_ia.jpg")      # cocina renovada generada con IA (ilustrativa)
COC_REAL = os.path.join(ASSETS, "cocina_antes.jpg")
PAS_ANTES = ("clip", "ao_pasillo", 1.5)
PAS_DESP = ("clip", "ao_suelo", 0.3)
TM = TIEMPOS[CUT]
VO_AT, TOTAL = TM.get("VO_AT_" + LANG, TM["VO_AT"]), TM["TOTAL"]
if CUT == "main":
    SHOTS = [
        S(0.0, 3.4, sc_hook_obra, a=COC_REAL, b=COC_IA, ilus=True),
        S(3.4, 3.6, sc_map, 0.25),
        S(7.0, 2.2, sc_clip, 0.3, name="ao_dorm", t0=0.2, zoom=(1.0, 1.06), title=T["before"]),
        S(9.2, 2.2, sc_clip, 0.2, name="ao_cocina_antes", t0=0.2, zoom=(1.02, 1.08)),
        S(11.4, 3.2, sc_clip, 0.25, name="ao_nivel", t0=0.4, zoom=(1.0, 1.05), step=1),
        S(14.6, 3.0, sc_clip, 0.2, name="ao_ventana", t0=1.8, zoom=(1.0, 1.04), step=2),
        S(17.6, 4.8, sc_clip, 0.2, name="ao_suelo", t0=0.0, speed=0.27, zoom=(1.0, 1.08), step=3),
        S(22.4, 3.0, sc_wipe_obra, 0.2, a=PAS_ANTES, b=PAS_DESP, la=T["terrazo"], lb=T["nuevo"], w=(0.5, 1.3)),
        S(25.4, 6.2, sc_scope, 0.3, bg=("clip", "ao_suelo", 0.0, 0.2), items_at=[0.5, 1.2, 2.0, 2.6]),
        S(31.6, 4.4, sc_ia, 0.3, a=COC_REAL, b=COC_IA, la=T["real"], w=(0.5, 1.3)),
        S(36.0, 5.4, sc_end, 0.6, bg=COC_IA),
    ]
else:
    SHOTS = [
        S(0.0, 3.2, sc_hook_obra, a=COC_REAL, b=COC_IA, ilus=True),
        S(3.2, 2.8, sc_map, 0.25, speed=1.45),
        S(6.0, 1.6, sc_clip, 0.2, name="ao_dorm", t0=0.4, title=T["before"]),
        S(7.6, 2.0, sc_clip, 0.2, name="ao_nivel", t0=0.8, step=1),
        S(9.6, 2.0, sc_clip, 0.2, name="ao_ventana", t0=2.4, step=2),
        S(11.6, 3.6, sc_clip, 0.2, name="ao_suelo", t0=0.0, speed=0.36, zoom=(1.0, 1.08), step=3),
        S(15.2, 2.4, sc_wipe_obra, 0.2, a=PAS_ANTES, b=PAS_DESP, la=T["terrazo"], lb=T["nuevo"], w=(0.35, 1.0)),
        S(17.6, 5.0, sc_scope, 0.3, bg=("clip", "ao_suelo", 0.0, 0.2), items_at=[0.5, 1.1, 1.7, 2.3]),
        S(22.6, 4.2, sc_ia, 0.25, a=COC_REAL, b=COC_IA, la=T["real"], w=(0.5, 1.3)),
        S(26.8, 3.2, sc_end, 0.5, bg=COC_IA),
    ]
