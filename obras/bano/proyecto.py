# Reforma de baño (Costa del Sol). Material: reel antiguo de la obra. Las fotos de antes y después están
# limpiadas (se quitó el logo viejo y el texto con IA, sin tocar el baño); el resto, tal cual.
exec(open(os.path.join(HERE, PROJ, "tiempos.py"), encoding="utf-8").read())
MAP_CLIP = None
T = {
 "es": dict(
    hook1="¿Pensando en", hook2="reformar tu baño?", hook_sub="REFORMA DE BAÑO · COSTA DEL SOL", hook_k=0.80,
    before="ANTES", brief="", ilus="Imagen ilustrativa",
    steps=["RETIRADA Y BASE", "PORCELÁNICO EFECTO MÁRMOL"],
    antes="ANTES", despues="DESPUÉS", after="Así quedó",
    scope_k="LA REFORMA", scope_t="Llave en mano",
    scope=["Retirada del alicatado antiguo", "Porcelánico efecto mármol", "Bañera revestida a juego",
           "Limpieza diaria y plazos cumplidos"],
    end_t="Tu baño, como nuevo", end_s="REFORMAS DE BAÑO · COSTA DEL SOL",
    cta="Pide tu presupuesto sin compromiso", cta_sub="PRESUPUESTO GRATIS · RESPUESTA EN 24 H",
    url="costadelsolreformas.com"),
 "en": dict(
    hook1="Thinking about", hook2="a new bathroom?", hook_sub="BATHROOM RENOVATION · COSTA DEL SOL", hook_k=0.80,
    before="BEFORE", brief="", ilus="Illustrative image",
    steps=["STRIP-OUT & BASE", "MARBLE-EFFECT PORCELAIN"],
    antes="BEFORE", despues="AFTER", after="The result",
    scope_k="THE RENOVATION", scope_t="Turnkey",
    scope=["Old tiles stripped out", "Marble-effect porcelain", "Matching bath panel",
           "Daily clean-up, on schedule"],
    end_t="Your bathroom, like new", end_s="BATHROOM RENOVATIONS · COSTA DEL SOL",
    cta="Ask for your free quote", cta_sub="FREE QUOTE · REPLY WITHIN 24 H",
    url="costadelsolreformas.com/en"),
}[LANG]
VO_TXT = {
 "es": ["¿Pensando en reformar tu baño? | Este se había quedado en otra época: | azulejo antiguo y bañera de esquina.",
        "Retiramos el alicatado | y preparamos bien la base.",
        "Y colocamos porcelánico efecto mármol, | pieza a pieza.",
        "Paredes, suelo y bañera, | todo a juego.",
        "Protegemos tu casa, | limpiamos cada día | y cumplimos los plazos.",
        "Y así quedó: | un baño luminoso y elegante.",
        "Pide tu presupuesto sin compromiso. | Costa del Sol Reformas."],
 "en": ["Thinking about a new bathroom? | This one was stuck in another era: | dated tiles and a corner bath.",
        "We stripped the old tiles | and prepared a solid base.",
        "Then laid marble-effect porcelain, | piece by piece.",
        "Walls, floor and bath, | all matching.",
        "We protect your home, | clean up every day | and stick to the schedule.",
        "And here's the result: | a bright, elegant bathroom.",
        "Costa del Sol Reformas. | Ask for your free quote."],
}[LANG]
VO_LEN = {"es": [5.88, 3.00, 3.32, 3.08, 3.87, 2.85, 3.08],      # voz: Eduardo Belmonte
          "en": [5.41, 2.69, 2.93, 2.19, 3.97, 3.40, 3.00]}[LANG]

S = lambda t, d, fn, fade=0.0, **kw: dict(t=t, d=d, fn=fn, fade=fade, kw=kw)
A = lambda n: os.path.join(ASSETS, n)
ANTES, DESP, FINAL = A("antes.jpg"), A("despues.jpg"), A("final.jpg")
P_ANTES, P_OBRA1, P_OBRA2 = A("p_antes.jpg"), A("p_obra1.jpg"), A("p_obra2.jpg")
TM = TIEMPOS[CUT]
VO_AT, TOTAL = TM.get("VO_AT_" + LANG, TM["VO_AT"]), TM["TOTAL"]
if CUT == "main":
    SHOTS = [
        S(0.0, 3.4, sc_hook_obra, a=ANTES, b=DESP, fy=0.55),
        S(3.4, 3.2, sc_clip, 0.3, name=P_ANTES, zoom=(1.0, 1.08), title=T["before"]),
        S(6.6, 3.4, sc_clip, 0.2, name=P_OBRA1, zoom=(1.0, 1.08), fx=0.55, step=1),
        S(10.0, 3.8, sc_clip, 0.2, name=P_OBRA2, zoom=(1.0, 1.08), fx=0.5, step=2),
        S(13.8, 3.8, sc_wipe_obra, 0.2, a=ANTES, b=DESP, la=T["antes"], lb=T["despues"], w=(0.6, 1.6), fy=0.55),
        S(17.6, 5.6, sc_scope, 0.3, bg=DESP, items_at=[0.5, 1.2, 1.9, 2.6]),
        S(23.2, 3.8, sc_clip, 0.3, name=FINAL, zoom=(1.0, 1.07), fy=0.55, title=T["after"]),
        S(27.0, 4.4, sc_end, 0.6, bg=FINAL, ilus=False),
    ]
else:
    SHOTS = [
        S(0.0, 3.2, sc_hook_obra, a=ANTES, b=DESP, fy=0.55),
        S(3.2, 2.8, sc_clip, 0.25, name=P_ANTES, zoom=(1.0, 1.08), title=T["before"]),
        S(6.0, 3.0, sc_clip, 0.2, name=P_OBRA1, zoom=(1.0, 1.08), fx=0.55, step=1),
        S(9.0, 3.2, sc_clip, 0.2, name=P_OBRA2, zoom=(1.0, 1.08), step=2),
        S(12.2, 3.6, sc_wipe_obra, 0.2, a=ANTES, b=DESP, la=T["antes"], lb=T["despues"], w=(0.5, 1.5), fy=0.55),
        S(15.8, 5.2, sc_scope, 0.3, bg=DESP, items_at=[0.5, 1.1, 1.7, 2.3]),
        S(21.0, 4.4, sc_clip, 0.3, name=FINAL, zoom=(1.0, 1.07), fy=0.55, title=T["after"]),
        S(25.4, 4.6, sc_end, 0.5, bg=FINAL, ilus=False),
    ]
