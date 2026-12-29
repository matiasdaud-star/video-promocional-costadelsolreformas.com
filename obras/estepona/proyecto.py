# Villa con vistas al mar · Estepona: terraza de la piscina y fachada. Material: reel antiguo de la obra (720p),
# recortado por arriba para quitar los textos viejos (clips/es_*). Mapa: clips/es_mapa_* (make_map.py).
exec(open(os.path.join(HERE, PROJ, "tiempos.py"), encoding="utf-8").read())
MAP_CLIP = "es_mapa"
T = {
 "es": dict(
    hook1="Villa en Estepona", hook2="como nueva", hook_sub="TERRAZA Y FACHADA · ESTEPONA", hook_k=0.78,
    before="ANTES", brief="EL ENCARGO", ilus="Imagen ilustrativa",
    steps=["TERRAZA DE LA PISCINA", "FACHADA"],
    antes="ANTES", despues="DESPUÉS", after="Así quedó",
    scope_k="LA REFORMA", scope_t="Llave en mano",
    scope=["Pavimento nuevo en la piscina", "Fachada pintada de blanco", "Puerta de garaje nueva", "Con nuestro propio equipo"],
    end_t="Tu casa, como nueva", end_s="REFORMAS INTEGRALES · COSTA DEL SOL",
    cta="Pide tu presupuesto sin compromiso", cta_sub="PRESUPUESTO GRATIS · RESPUESTA EN 24 H",
    url="costadelsolreformas.com"),
 "en": dict(
    hook1="Estepona villa", hook2="like new", hook_sub="POOL TERRACE & FACADE · ESTEPONA", hook_k=0.78,
    before="BEFORE", brief="THE BRIEF", ilus="Illustrative image",
    steps=["POOL TERRACE", "FACADE"],
    antes="BEFORE", despues="AFTER", after="The result",
    scope_k="THE RENOVATION", scope_t="Turnkey",
    scope=["New pool paving", "Facade painted white", "New garage door", "By our own team"],
    end_t="Your home, like new", end_s="FULL RENOVATIONS · COSTA DEL SOL",
    cta="Ask for your free quote", cta_sub="FREE QUOTE · REPLY WITHIN 24 H",
    url="costadelsolreformas.com/en"),
}[LANG]
VO_TXT = {
 "es": ["En Estepona, esta villa con vistas al mar | pedía una puesta a punto.",
        "Empezamos por la terraza de la piscina: | fuera el suelo antiguo.",
        "Y un pavimento nuevo, claro y elegante, | alrededor de toda la piscina.",
        "Después, la fachada: de amarillo a blanco, | con pintura nueva | y una nueva puerta de garaje.",
        "Terraza y fachada renovadas, | con nuestro propio equipo.",
        "Y así quedó: | una villa lista para disfrutar.",
        "Pide tu presupuesto sin compromiso. | Costa del Sol Reformas."],
 "en": ["In Estepona, this sea-view villa | needed a refresh.",
        "We started with the pool terrace: | the old paving came up.",
        "And new paving, light and elegant, | all around the pool.",
        "Then the facade: from yellow to white, | freshly painted, | with a new garage door.",
        "Terrace and facade renovated, | by our own team.",
        "And here's the result: | a villa ready to enjoy.",
        "Costa del Sol Reformas. | Ask for your free quote."],
}[LANG]
VO_LEN = {"es": [4.21, 3.63, 4.60, 4.91, 3.40, 2.85, 3.08],      # voz: Eduardo Belmonte
          "en": [3.55, 3.47, 3.40, 5.25, 4.44, 2.93, 3.00]}[LANG]

S = lambda t, d, fn, fade=0.0, **kw: dict(t=t, d=d, fn=fn, fade=fade, kw=kw)
F_ANTES = os.path.join(ASSETS, "fachada_antes.jpg")
F_DESP = os.path.join(ASSETS, "fachada_desp.jpg")
TM = TIEMPOS[CUT]
VO_AT, TOTAL = TM.get("VO_AT_" + LANG, TM["VO_AT"]), TM["TOTAL"]
if CUT == "main":
    SHOTS = [
        S(0.0, 3.4, sc_hook_obra, a=F_ANTES, b=F_DESP),
        S(3.4, 3.6, sc_map, 0.25),
        S(7.0, 2.4, sc_clip, 0.3, name="es_interior", t0=0.0, zoom=(1.0, 1.06)),
        S(9.4, 1.6, sc_clip, 0.2, name="es_piscina_antes", t0=0.0, zoom=(1.0, 1.05), step=1),
        S(11.0, 2.0, sc_clip, 0.2, name="es_piscina_obra", t0=0.0, zoom=(1.0, 1.05), step=1),
        S(13.0, 3.6, sc_clip, 0.2, name="es_piscina_desp", t0=0.0, speed=0.75, zoom=(1.0, 1.06)),
        S(16.6, 2.2, sc_clip, 0.2, name="es_fachada_antes", t0=0.0, zoom=(1.0, 1.05), step=2),
        S(18.8, 3.4, sc_clip, 0.2, name="es_fachada_obra", t0=0.0, zoom=(1.0, 1.05), step=2),
        S(22.2, 3.2, sc_wipe_obra, 0.2, a=F_ANTES, b=F_DESP, la=T["antes"], lb=T["despues"], w=(0.5, 1.4)),
        S(25.4, 5.6, sc_scope, 0.3, bg=("clip", "es_piscina_desp", 0.0, 0.3), items_at=[0.5, 1.2, 1.9, 2.6]),
        S(31.0, 4.0, sc_clip, 0.3, name="es_fachada_desp", t0=0.4, speed=0.9, zoom=(1.0, 1.06), title=T["after"]),
        S(35.0, 4.6, sc_end, 0.6, bg=F_DESP, ilus=False),
    ]
else:
    SHOTS = [
        S(0.0, 3.2, sc_hook_obra, a=F_ANTES, b=F_DESP),
        S(3.2, 2.8, sc_map, 0.25, speed=1.45),
        S(6.0, 1.8, sc_clip, 0.2, name="es_interior", t0=0.4),
        S(7.8, 1.4, sc_clip, 0.2, name="es_piscina_antes", t0=0.1, step=1),
        S(9.2, 1.6, sc_clip, 0.2, name="es_piscina_obra", t0=0.3, step=1),
        S(10.8, 2.6, sc_clip, 0.2, name="es_piscina_desp", t0=0.0, zoom=(1.0, 1.06)),
        S(13.4, 1.8, sc_clip, 0.2, name="es_fachada_antes", t0=0.3, step=2),
        S(15.2, 2.8, sc_clip, 0.2, name="es_fachada_obra", t0=0.4, step=2),
        S(18.0, 2.8, sc_wipe_obra, 0.2, a=F_ANTES, b=F_DESP, la=T["antes"], lb=T["despues"], w=(0.4, 1.2)),
        S(20.8, 4.2, sc_scope, 0.3, bg=("clip", "es_piscina_desp", 0.0, 0.3), items_at=[0.4, 0.9, 1.4, 1.9]),
        S(25.0, 2.0, sc_clip, 0.2, name="es_fachada_desp", t0=1.0, title=T["after"]),
        S(27.0, 3.0, sc_end, 0.5, bg=F_DESP, ilus=False),
    ]
