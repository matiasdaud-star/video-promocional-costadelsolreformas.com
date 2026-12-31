# Reforma integral en El Higuerón (Benalmádena). Material: fotos del vídeo antiguo de la obra terminada (480p),
# recortadas por abajo para quitar los rótulos y el logo viejos (assets/*.jpg). Mapa: clips/cg_mapa_* (Benalmádena).
exec(open(os.path.join(HERE, PROJ, "tiempos.py"), encoding="utf-8").read())
MAP_CLIP = "cg_mapa"
T = {
 "es": dict(
    hook1="Reforma integral", hook2="en El Higuerón", hook_sub="BENALMÁDENA · COSTA DEL SOL", hook_k=0.74,
    before="", brief="EL ENCARGO", ilus="Imagen ilustrativa",
    steps=["COCINA", "BAÑO", "DORMITORIO", "SALÓN"],
    antes="ANTES", despues="DESPUÉS", after="Así quedó",
    scope_k="LA REFORMA", scope_t="Alto nivel",
    scope=["Diseño a medida", "Cocina, baño y dormitorios", "Armarios y carpintería", "Con nuestro propio equipo"],
    end_t="Tu casa, a otro nivel", end_s="REFORMAS INTEGRALES · COSTA DEL SOL",
    cta="Pide tu presupuesto sin compromiso", cta_sub="PRESUPUESTO GRATIS · RESPUESTA EN 24 H",
    url="costadelsolreformas.com"),
 "en": dict(
    hook1="Full renovation", hook2="in El Higuerón", hook_sub="BENALMÁDENA · COSTA DEL SOL", hook_k=0.74,
    before="", brief="THE BRIEF", ilus="Illustrative image",
    steps=["KITCHEN", "BATHROOM", "BEDROOM", "LIVING ROOM"],
    antes="BEFORE", despues="AFTER", after="The result",
    scope_k="THE RENOVATION", scope_t="High-end",
    scope=["Bespoke design", "Kitchen, bath & bedrooms", "Wardrobes & joinery", "By our own team"],
    end_t="Your home, next level", end_s="FULL RENOVATIONS · COSTA DEL SOL",
    cta="Ask for your free quote", cta_sub="FREE QUOTE · REPLY WITHIN 24 H",
    url="costadelsolreformas.com/en"),
}[LANG]
VO_TXT = {
 "es": ["En El Higuerón, Benalmádena, | una reforma integral de alto nivel.",
        "Cocina en negro y madera, | abierta al salón.",
        "Baño con lavabo sobre encimera | y grifería negra.",
        "Dormitorio con un cabecero | de madera hecho a medida.",
        "Armarios empotrados | y un salón cálido y acogedor.",
        "Diseño y construcción, | con nuestro propio equipo.",
        "Pide tu presupuesto sin compromiso. | Costa del Sol Reformas."],
 "en": ["In El Higuerón, Benalmádena, | a high-end full renovation.",
        "A black and wood kitchen, | open to the living room.",
        "A bathroom with a vessel basin | and black fittings.",
        "A bedroom with a made-to-measure | wooden headboard wall.",
        "Built-in wardrobes, | and a warm, cosy living room.",
        "Designed and built | by our own team.",
        "Costa del Sol Reformas. | Ask for your free quote."],
}[LANG]
VO_LEN = {"es": [3.71, 2.69, 3.08, 3.08, 3.40, 2.69, 3.08],      # voz: Eduardo Belmonte
          "en": [3.32, 3.08, 3.32, 3.08, 3.24, 2.69, 3.00]}[LANG]

S = lambda t, d, fn, fade=0.0, **kw: dict(t=t, d=d, fn=fn, fade=fade, kw=kw)
A = lambda n: os.path.join(ASSETS, n + ".jpg")
TM = TIEMPOS[CUT]
VO_AT, TOTAL = TM.get("VO_AT_" + LANG, TM["VO_AT"]), TM["TOTAL"]
if CUT == "main":
    SHOTS = [
        S(0.0, 3.4, sc_hook_obra, a=A("cocina"), b=A("salon")),
        S(3.4, 4.0, sc_map, 0.25, speed=0.95),
        S(7.4, 1.8, sc_clip, 0.3, name=A("cocina"), zoom=(1.0, 1.07), step=1),
        S(9.2, 1.6, sc_clip, 0.2, name=A("cocina2"), zoom=(1.06, 1.0), step=1),
        S(10.8, 3.8, sc_clip, 0.2, name=A("bano"), zoom=(1.0, 1.08), step=2),
        S(14.6, 1.6, sc_clip, 0.2, name=A("dorm"), zoom=(1.0, 1.06), step=3),
        S(16.2, 1.4, sc_clip, 0.2, name=A("dorm2"), zoom=(1.06, 1.0), step=3),
        S(17.6, 1.8, sc_clip, 0.2, name=A("armario"), zoom=(1.0, 1.06), step=3),
        S(19.4, 2.6, sc_clip, 0.2, name=A("salon"), zoom=(1.0, 1.07), step=4),
        S(22.0, 5.0, sc_scope, 0.3, bg=A("salon"), items_at=[0.5, 1.1, 1.7, 2.3]),
        S(27.0, 3.0, sc_clip, 0.3, name=A("cocina3"), zoom=(1.0, 1.06), title=T["after"]),
        S(30.0, 4.6, sc_end, 0.6, bg=A("cocina"), ilus=False),
    ]
else:
    SHOTS = [
        S(0.0, 3.2, sc_hook_obra, a=A("cocina"), b=A("salon")),
        S(3.2, 2.8, sc_map, 0.25, speed=1.45),
        S(6.0, 1.6, sc_clip, 0.2, name=A("cocina"), zoom=(1.0, 1.07), step=1),
        S(7.6, 1.4, sc_clip, 0.2, name=A("cocina2"), zoom=(1.06, 1.0), step=1),
        S(9.0, 2.0, sc_clip, 0.2, name=A("bano"), zoom=(1.0, 1.07), step=2),
        S(11.0, 1.6, sc_clip, 0.2, name=A("dorm"), zoom=(1.0, 1.06), step=3),
        S(12.6, 1.2, sc_clip, 0.2, name=A("dorm2"), zoom=(1.06, 1.0), step=3),
        S(13.8, 1.6, sc_clip, 0.2, name=A("armario"), zoom=(1.0, 1.06), step=3),
        S(15.4, 2.0, sc_clip, 0.2, name=A("salon"), zoom=(1.0, 1.07), step=4),
        S(17.4, 4.4, sc_scope, 0.3, bg=A("salon"), items_at=[0.4, 0.9, 1.4, 1.9]),
        S(21.8, 2.8, sc_clip, 0.2, name=A("cocina3"), zoom=(1.0, 1.06), title=T["after"]),
        S(24.6, 2.4, sc_clip, 0.2, name=A("dorm"), zoom=(1.08, 1.0)),
        S(27.0, 3.0, sc_end, 0.5, bg=A("cocina"), ilus=False),
    ]
