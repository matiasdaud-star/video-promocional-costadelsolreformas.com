# Piso en Torremolinos: reforma integral (cocina, armarios, baño, suelos y pintura). Material: reel antiguo
# del piso terminado (720p), recortado por arriba para quitar la marca de agua (clips/tm_*). Mapa: clips/tm_mapa_*.
exec(open(os.path.join(HERE, PROJ, "tiempos.py"), encoding="utf-8").read())
MAP_CLIP = "tm_mapa"
T = {
 "es": dict(
    hook1="Piso en Torremolinos", hook2="llave en mano", hook_sub="REFORMA INTEGRAL · TORREMOLINOS", hook_k=0.72,
    before="", brief="EL ENCARGO", ilus="Imagen ilustrativa",
    steps=["COCINA", "ARMARIOS", "BAÑO"],
    antes="ANTES", despues="DESPUÉS", after="Así quedó",
    scope_k="LA REFORMA", scope_t="Llave en mano",
    scope=["Cocina a medida", "Armarios empotrados", "Baño renovado", "Suelo y pintura nuevos"],
    end_t="Tu casa, lista para vivir", end_s="REFORMAS INTEGRALES · COSTA DEL SOL",
    cta="Pide tu presupuesto sin compromiso", cta_sub="PRESUPUESTO GRATIS · RESPUESTA EN 24 H",
    url="costadelsolreformas.com"),
 "en": dict(
    hook1="Torremolinos flat", hook2="turnkey", hook_sub="FULL RENOVATION · TORREMOLINOS", hook_k=0.72,
    before="", brief="THE BRIEF", ilus="Illustrative image",
    steps=["KITCHEN", "WARDROBES", "BATHROOM"],
    antes="BEFORE", despues="AFTER", after="The result",
    scope_k="THE RENOVATION", scope_t="Turnkey",
    scope=["Made-to-measure kitchen", "Built-in wardrobes", "Renovated bathroom", "New flooring & paint"],
    end_t="Your home, ready to move in", end_s="FULL RENOVATIONS · COSTA DEL SOL",
    cta="Ask for your free quote", cta_sub="FREE QUOTE · REPLY WITHIN 24 H",
    url="costadelsolreformas.com/en"),
}[LANG]
VO_TXT = {
 "es": ["En Torremolinos, | reformamos este piso de arriba abajo.",
        "Cocina nueva a medida, | con encimera y frente efecto mármol.",
        "Armarios empotrados, | hechos a medida por dentro y por fuera.",
        "Baño renovado, | con mueble de madera y mampara de cristal.",
        "Suelo efecto madera en toda la casa | y paredes recién pintadas.",
        "Y así quedó: | listo para entrar a vivir.",
        "Pide tu presupuesto sin compromiso. | Costa del Sol Reformas."],
 "en": ["In Torremolinos, | we renovated this flat from top to bottom.",
        "A new made-to-measure kitchen, | with a marble-effect worktop and splashback.",
        "Built-in wardrobes, | made to measure inside and out.",
        "A renovated bathroom, | with a wooden vanity and a glass screen.",
        "Wood-effect flooring throughout, | and freshly painted walls.",
        "And here's the result: | ready to move in.",
        "Costa del Sol Reformas. | Ask for your free quote."],
}[LANG]
VO_LEN = {"es": [3.32, 3.24, 3.71, 3.97, 3.55, 3.00, 3.08],      # voz: Eduardo Belmonte
          "en": [3.63, 4.13, 3.40, 3.71, 3.79, 2.35, 3.00]}[LANG]

S = lambda t, d, fn, fade=0.0, **kw: dict(t=t, d=d, fn=fn, fade=fade, kw=kw)
SALON = os.path.join(ASSETS, "salon.jpg")
COCINA = os.path.join(ASSETS, "cocina.jpg")
TM = TIEMPOS[CUT]
VO_AT, TOTAL = TM.get("VO_AT_" + LANG, TM["VO_AT"]), TM["TOTAL"]
if CUT == "main":
    SHOTS = [
        S(0.0, 3.4, sc_hook_obra, a=SALON, b=COCINA),
        S(3.4, 3.6, sc_map, 0.25),
        S(7.0, 2.2, sc_clip, 0.3, name="tm_cocina", t0=0.0, speed=0.65, step=1),
        S(9.2, 1.6, sc_clip, 0.2, name="tm_cocina2", t0=0.0, speed=0.75, step=1),
        S(10.8, 1.6, sc_clip, 0.2, name="tm_estante", t0=0.0, speed=0.9, step=1),
        S(12.4, 1.2, sc_clip, 0.2, name="tm_dorm", t0=0.4, step=2),
        S(13.6, 1.6, sc_clip, 0.2, name="tm_armario", t0=0.0, step=2),
        S(15.2, 1.2, sc_clip, 0.2, name="tm_armario2", t0=0.3, step=2),
        S(16.4, 3.8, sc_clip, 0.2, name="tm_bano", t0=0.0, speed=0.33, zoom=(1.0, 1.08), step=3),
        S(20.2, 5.8, sc_scope, 0.3, bg=("clip", "tm_salon", 0.0, 0.3), items_at=[0.5, 1.2, 1.9, 2.6]),
        S(26.0, 4.0, sc_clip, 0.3, name="tm_salon", t0=0.0, speed=0.5, zoom=(1.0, 1.06), title=T["after"]),
        S(30.0, 4.6, sc_end, 0.6, bg=SALON, ilus=False),
    ]
else:
    SHOTS = [
        S(0.0, 3.2, sc_hook_obra, a=SALON, b=COCINA),
        S(3.2, 2.8, sc_map, 0.25, speed=1.45),
        S(6.0, 1.6, sc_clip, 0.2, name="tm_cocina", t0=0.2, speed=0.8, step=1),
        S(7.6, 1.2, sc_clip, 0.2, name="tm_cocina2", t0=0.1, step=1),
        S(8.8, 1.2, sc_clip, 0.2, name="tm_estante", t0=0.2, step=1),
        S(10.0, 1.2, sc_clip, 0.2, name="tm_dorm", t0=0.4, step=2),
        S(11.2, 1.4, sc_clip, 0.2, name="tm_armario", t0=0.2, step=2),
        S(12.6, 1.2, sc_clip, 0.2, name="tm_armario2", t0=0.3, step=2),
        S(13.8, 2.0, sc_clip, 0.2, name="tm_bano", t0=0.0, speed=0.6, step=3),
        S(15.8, 4.8, sc_scope, 0.3, bg=("clip", "tm_salon", 0.0, 0.3), items_at=[0.4, 0.9, 1.4, 1.9]),
        S(20.6, 3.4, sc_clip, 0.2, name="tm_salon", t0=0.0, speed=0.6, title=T["after"]),
        S(24.0, 3.0, sc_clip, 0.2, name="tm_cocina", t0=0.0, speed=0.5, zoom=(1.0, 1.08)),
        S(27.0, 3.0, sc_end, 0.5, bg=SALON, ilus=False),
    ]
