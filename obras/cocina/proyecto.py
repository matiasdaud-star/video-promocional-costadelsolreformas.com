# Cocina en Arroyo de la Miel (Benalmádena): suelo, pared efecto cemento, muebles y barra. Material: reel antiguo
# de la obra (480p), recortado por arriba para quitar la marca de agua (clips/ck_*). Mapa: clips/cg_mapa_* (Benalmádena).
exec(open(os.path.join(HERE, PROJ, "tiempos.py"), encoding="utf-8").read())
MAP_CLIP = "cg_mapa"
T = {
 "es": dict(
    hook1="Cocina en Arroyo", hook2="antes y después", hook_sub="REFORMA DE COCINA · ARROYO DE LA MIEL", hook_k=0.72,
    before="ANTES", brief="EL ENCARGO", ilus="Imagen ilustrativa",
    steps=["LA OBRA", "SUELO Y PARED", "COCINA NUEVA"],
    antes="ANTES", despues="DESPUÉS", after="Así quedó",
    scope_k="LA REFORMA", scope_t="Cocina completa",
    scope=["Suelo efecto madera", "Pared efecto cemento", "Muebles y encimera nuevos", "Barra de desayuno"],
    end_t="Tu cocina, como nueva", end_s="REFORMAS INTEGRALES · COSTA DEL SOL",
    cta="Pide tu presupuesto sin compromiso", cta_sub="PRESUPUESTO GRATIS · RESPUESTA EN 24 H",
    url="costadelsolreformas.com"),
 "en": dict(
    hook1="Arroyo kitchen", hook2="before & after", hook_sub="KITCHEN RENOVATION · ARROYO DE LA MIEL", hook_k=0.72,
    before="BEFORE", brief="THE BRIEF", ilus="Illustrative image",
    steps=["THE WORKS", "FLOOR & WALL", "NEW KITCHEN"],
    antes="BEFORE", despues="AFTER", after="The result",
    scope_k="THE RENOVATION", scope_t="Complete kitchen",
    scope=["Wood-effect flooring", "Cement-effect wall", "New units & worktop", "Breakfast bar"],
    end_t="Your kitchen, like new", end_s="FULL RENOVATIONS · COSTA DEL SOL",
    cta="Ask for your free quote", cta_sub="FREE QUOTE · REPLY WITHIN 24 H",
    url="costadelsolreformas.com/en"),
}[LANG]
VO_TXT = {
 "es": ["En Arroyo de la Miel, | esta cocina pedía un cambio.",
        "Con la obra en marcha, | protegimos todo y renovamos el espacio.",
        "Suelo nuevo efecto madera | y una pared con acabado efecto cemento.",
        "Muebles blancos, encimera a juego | y electrodomésticos de acero.",
        "Y una barra para desayunar, | con mucha luz natural.",
        "Así quedó: | una cocina luminosa y práctica.",
        "Pide tu presupuesto sin compromiso. | Costa del Sol Reformas."],
 "en": ["In Arroyo de la Miel, | this kitchen needed a change.",
        "With the works under way, | we protected everything and got started.",
        "New wood-effect flooring, | and a cement-effect feature wall.",
        "White units, a matching worktop | and stainless steel appliances.",
        "Plus a breakfast bar, | with plenty of natural light.",
        "The result: | a bright, practical kitchen.",
        "Costa del Sol Reformas. | Ask for your free quote."],
}[LANG]
VO_LEN = {"es": [2.69, 3.24, 4.44, 3.40, 3.08, 2.93, 3.08],      # voz: Eduardo Belmonte
          "en": [3.24, 3.32, 3.55, 4.28, 3.40, 3.47, 3.00]}[LANG]

S = lambda t, d, fn, fade=0.0, **kw: dict(t=t, d=d, fn=fn, fade=fade, kw=kw)
ANTES = os.path.join(ASSETS, "antes.jpg")
DESP = os.path.join(ASSETS, "despues.jpg")
DESP2 = os.path.join(ASSETS, "desp2.jpg")
TM = TIEMPOS[CUT]
VO_AT, TOTAL = TM.get("VO_AT_" + LANG, TM["VO_AT"]), TM["TOTAL"]
if CUT == "main":
    SHOTS = [
        S(0.0, 3.4, sc_hook_obra, a=ANTES, b=DESP),
        S(3.4, 3.6, sc_map, 0.25),
        S(7.0, 1.4, sc_clip, 0.3, name="ck_antes1", t0=0.0, speed=0.9, step=1),
        S(8.4, 1.2, sc_clip, 0.2, name="ck_antes2", t0=0.0, speed=0.8, step=1),
        S(9.6, 1.8, sc_clip, 0.2, name="ck_antes3", t0=0.0, step=1),
        S(11.4, 2.8, sc_wipe_obra, 0.2, a=ANTES, b=DESP, la=T["antes"], lb=T["despues"], w=(0.5, 1.4)),
        S(14.2, 2.2, sc_clip, 0.2, name="ck_desp1", t0=0.0, speed=0.8, step=2),
        S(16.4, 3.4, sc_clip, 0.2, name="ck_desp2", t0=0.0, speed=0.47, zoom=(1.0, 1.07), step=3),
        S(19.8, 4.6, sc_clip, 0.2, name="ck_desp3", t0=0.0, speed=0.76, zoom=(1.0, 1.06)),
        S(24.4, 4.4, sc_scope, 0.3, bg=("clip", "ck_desp4", 0.0, 0.3), items_at=[0.4, 1.0, 1.6, 2.2]),
        S(28.8, 3.8, sc_clip, 0.3, name="ck_desp4", t0=0.0, speed=0.95, zoom=(1.0, 1.05), title=T["after"]),
        S(32.6, 4.6, sc_end, 0.6, bg=DESP, ilus=False),
    ]
else:
    SHOTS = [
        S(0.0, 3.2, sc_hook_obra, a=ANTES, b=DESP),
        S(3.2, 2.8, sc_map, 0.25, speed=1.45),
        S(6.0, 1.2, sc_clip, 0.2, name="ck_antes1", t0=0.0, step=1),
        S(7.2, 1.0, sc_clip, 0.2, name="ck_antes2", t0=0.0, step=1),
        S(8.2, 1.4, sc_clip, 0.2, name="ck_antes3", t0=0.3, step=1),
        S(9.6, 2.8, sc_wipe_obra, 0.2, a=ANTES, b=DESP, la=T["antes"], lb=T["despues"], w=(0.4, 1.2)),
        S(12.4, 1.6, sc_clip, 0.2, name="ck_desp1", t0=0.1, step=2),
        S(14.0, 1.6, sc_clip, 0.2, name="ck_desp2", t0=0.0, step=3),
        S(15.6, 2.8, sc_clip, 0.2, name="ck_desp3", t0=0.4, speed=0.9),
        S(18.4, 4.2, sc_scope, 0.3, bg=("clip", "ck_desp4", 0.0, 0.3), items_at=[0.4, 0.9, 1.4, 1.9]),
        S(22.6, 3.8, sc_clip, 0.2, name="ck_desp4", t0=0.0, speed=0.95, title=T["after"]),
        S(26.4, 3.6, sc_end, 0.5, bg=DESP, ilus=False),
    ]
