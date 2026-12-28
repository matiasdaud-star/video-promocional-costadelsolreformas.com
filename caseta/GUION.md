# Caseta mini gimnasio en terraza · Benalmádena

Encargo: caseta de madera maciza en la terraza de un ático en Benalmádena para montar un gimnasio privado, con la instalación completa (luz, enchufes y aire acondicionado).

Seguimos el mismo modelo que el vídeo de la pared de TV:
- gancho en el primer segundo;
- mapa;
- medidas animadas;
- pasos numerados;
- antes y después con barrido dorado;
- subtítulos karaoke;
- tarjeta final.

Los formatos son los mismos de la felicitación de Navidad: 9:16, 4:5, 1:1 y 16:9.

## Datos (ficha técnica del fabricante, `assets/ficha_tecnica_caseta.pdf`)

| Dato | Valor |
|---|---|
| Medidas exteriores | 4,50 × 4,50 m |
| Medidas interiores | 4,30 × 4,30 m |
| Superficie útil | 18,6 m² |
| Altura máxima | 2,43 m |
| Altura en el alero | 2,09 m |
| Paredes | 40 mm |
| Puerta doble | 1,62 × 1,88 m |
| Ventanas | 2, de 0,87 × 1,25 m |
| Palé | 1.300 kg, 480 × 120 × 65 cm |

La marca del fabricante no aparece en el vídeo.

## Corte completo (47,5 s, voz en off)

| Tiempo | Plano | Animación / texto | Voz (ES) |
|---|---|---|---|
| 0,0 | Terraza vacía → barrido → caseta-gimnasio *(imagen ilustrativa)* | «¿Un gimnasio en tu terraza?» | — |
| 3,6 | Mapa: zoom de la Tierra a Benalmádena | EL ENCARGO | «En Benalmádena, nuestro cliente quería un gimnasio en casa. La solución estaba en su terraza.» |
| 8,2 | Terraza con la madera apilada | — | |
| 10,8 | Camión grúa | 01 · SUBIDA CON GRÚA | «Mil trescientos kilos de madera, subidos con grúa hasta lo más alto del edificio.» |
| 12,8 | Izado | Trayectoria dorada; contador «1.300 kg»; chip «PALÉ 480 × 120 × 65 cm» | |
| 15,2 | Gancho contra el cielo | — | |
| 16,8 | Plano animado | Muros que se dibujan, puerta doble que se abre, ventanas, cotas que cuentan «4,50 m», «18,6 m² útiles», fichas (altura, puerta, ventanas), iconos de luz, enchufes y clima | «Una caseta de madera maciza de cuatro metros y medio por cuatro y medio: dieciocho metros cuadrados útiles.» |
| 24,6 | Paredes | 02 · MONTAJE | «Nuestro equipo propio levanta las paredes, monta el tejado y protege la madera con barniz.» |
| 27,0 | Tejado | 03 · TEJADO | |
| 29,4 | Madera en crudo → barnizada (barrido) | 04 · BARNIZADO | |
| 32,0 | Máquina de aire exterior | 05 · INSTALACIÓN; llamada «AIRE ACONDICIONADO» | «Y la instalación completa: luz, enchufes y aire acondicionado.» |
| 34,4 | Interior | Llamada «ENCHUFES Y LUZ» con seguimiento del enchufe | |
| 36,8 | Fachada terminada | — | «El resultado: un gimnasio privado, a un paso de casa.» |
| 38,8 | Interior real → gimnasio equipado *(imagen ilustrativa)* | «Tu gimnasio, a un paso de casa» | |
| 41,6 | Tarjeta final | «Tu gimnasio en casa»; teléfono; web | «Pide tu presupuesto sin compromiso. Costa del Sol Reformas.» |

Voces:
- Español: Eduardo Belmonte, la voz clonada del project manager, porque tiene acento de España. La primera versión con Marisol está en `vo_es_marisol/`.
- Inglés: también Eduardo Belmonte (la primera versión con Harrison está en `vo_en_harrison/`).

La música es `audio/musica_v3_vidiq.mp3`, a 126 BPM, empalmada por compases.

## Reel de 30 s (solo música)

Tiene la misma estructura, más rápida y sin voz. Los textos en pantalla cuentan la historia.

## Imágenes con IA

El gimnasio equipado no existe en fotos: lo generamos con IA a partir de la caseta real (`ia/gym_exterior_b.png` y `ia/gym_interior_a.png`). Aparece en dos momentos y siempre con la etiqueta «Imagen ilustrativa»:
- en el gancho;
- en el plano final.

Al publicar en YouTube hay que marcar «contenido alterado o sintético».

## Archivos

- `render_caseta.py FORMATO LANG CORTE`: genera el vídeo mudo.
- `render_all.sh`: genera los 16 vídeos.
- `mix_caseta.py CORTE LANG`: mezcla el audio y lo une a cada formato.
- Salida: `out/caseta_gym_terraza[_reel30]_{9x16,4x5,1x1,16x9}_{es,en}.mp4`.
- Clips de partida: `originales/caseta_gym/`.
  - Los de 720p y el recorrido final se mejoraron a 1080p con Topaz (Higgsfield).
- Mapa: `make_map.py` con `MAP_W/MAP_H/MAP_CITIES=benalmadena`. Usa los datos de Natural Earth, que van en `geo/`; esa carpeta no está en git.
