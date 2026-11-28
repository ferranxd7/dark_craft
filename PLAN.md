# El plan (empezado de cero el 28-11-2026)

El usuario pidio borrar todo el mod de antes y empezar de nuevo, por partes y sin liarse: **primero el mapa** (uno solo,
coherente: nada de ir de un mundo a otro; se es un caballero), despues **las casas y estructuras**, despues **los
personajes, las misiones** y lo demas. Se guardan los bloques y lo que se hablo de ellos (abajo).

## Las respuestas para empezar (28-11-2026, 56 preguntas; en blanco = lo decido yo o se vera mas adelante)

- GitHub: el usuario borro el repositorio viejo (`ciudadela-gotica`) y creo uno vacio, **`ferranxd7/dark_craft`**; se
  sube con un historial nuevo (sin nada de antes).
- **Historia: una nueva al estilo Elden Ring** (inventada; nada de la de antes). Nombre: **Dark Craft**. Forge
  **1.20.1**. Distant Horizons y shaders: **los dos**.
- Orden: **primero los bloques que faltan**, despues el mapa. Publicar ya una version solo con los bloques: **si**.
- **El mapa**: **un continente** de **24.000 x 24.000**, **hecho a mano**, **todo en un solo mapa** (sin portales ni
  otros mundos); **20 regiones** con nombres inventados al estilo de Elden Ring, unas enormes y otras mas pequenas;
  montanas **hasta 2.000**; **libre desde el principio** (se puede ir a cualquier region); **un arbol aureo a la escala
  del de Elden Ring que se vea desde todas partes**; agua: **rios anchos, lagos, cascadas y rios subterraneos**; bajo
  tierra: (lo decido yo); **pocos caminos**; **algo que descubrir cada 100 bloques**; **caballo desde el principio**;
  **clima propio en cada region**; **cada region con su luz**; **primero un dibujo del mapa** para aprobarlo.
- **El caballero**: empieza **en una prision**; el nombre **lo elige el jugador**; al morir, **como Dark Souls**;
  dificultad **como Elden Ring**. Quien es, clases, camara, cinematica y descansos: mas adelante.
- Interfaz: **pantalla de inicio propia**. Lo demas (barras, inventario, mapa del juego, marcas): mas adelante.
- **Jugar con amigos: si**. Ver cada parte: **capturas**.
- Lo que pidio con sus palabras:
  - P14: "Inventa las regiones estilo nombres del elden ring, quiero 20 regiones diferentes algunas enormes otras mas
    pequeñas, quiero que cada cierto rato como 2 horas me digas el porcentaje que llevas hecho."
  - P18: "Quiero que hagas un arbol aureo escala como la del juego y que se vea por todas partes"
  - P55: "Solo elden ring, pero replicalo pero a lo grande 24000x24000 y haciendolo todo enorme cascadas y demas y quiero
    que ahora solo el mapa ni casas ni nada solo mapa cuando termines lo vere si esta todo bien continuaremos y me aras tu
    por ejemplo 70 o 80 preguntas sobre la interfaz o las estructuras o enemigos o lo que sea quiero ahora de que
    continuar con los bloques y empezar el mapa me pondras como lo estructuraremos todo en plan ahora mapa despues
    estructuras y eso me entiendes y asi con todo todo con ejfes interfaz todo."
  - P56: "Mas adelante lo veremos."
- Reglas que salen de aqui: **cada ~2 horas de trabajo, decirle el porcentaje que llevo**; el mapa **solo terreno** (ni
  casas ni nada) hasta que lo vea y diga que esta bien; antes de cada fase siguiente (estructuras, interfaz, enemigos,
  jefes...) **70 u 80 preguntas**. Estilo Elden Ring, pero con nombres y disenos nuestros.

## Lo hablado de los bloques (de las respuestas del 28-11-2026, con su numero)

25. La hierba -> **se dobla y se aplasta al pasar, y suena**.
26. Que se mueva con el viento -> **si** (sin shaders, texturas animadas).
27. Arboles -> **de los tres tamanos**: normales (8-15), grandes (20-40) y gigantes (60-100).
28. Arboles con piezas propias (ramas de 2 a 14 px que se curvan, raices, racimos de hojas) -> **asi vale**.
29. Texturas del mod -> **64 x 64**; el 28-11-2026 el usuario pidio **128 x 128** (hecho para todas).
35. Fuegos de colores -> **los seis**: azul (almas), verde (veneno), morado (magia), rojo (sangre), dorado (sagrado),
    blanco (escarcha). La luz no tiene color: el color va en la llama, las chispas y el resplandor.
38. Bloques de Minecraft -> **cero** (solo lo que no se puede quitar).
39. Agua -> **propia** (color por region, mas oscura, espuma).
40. Que no puede faltar -> **todo**: sillares y piedras, columnas y molduras, gargolas, tejas, vidrieras, maderas viejas,
    hierro negro y oro gastado, huesos y calaveras, velas y candelabros, cadenas, estandartes y tapices, estatuas,
    ataudes, libros y estanterias, muebles.
41. Formas de cada material (escaleras, losas, muros, columnas, arcos, cornisas) -> **si, todas**.
42. Muebles -> **con modelo propio**.
43. Cosas que se rompen en combate y sueltan objetos -> **si**.
44. Bloques "vivos" -> **todos**: raices que se mueven, ojos en las paredes, carne, cristales que brillan, sangre que gotea.
45. Instalador -> **solo Dark Craft y el shader** (fuera los mods de decoracion).
47. Interiores -> **todo amueblado**.
70. Fuego propio -> **mas realista** (llamas suaves con resplandor).

## Los bloques: hecho y por hacer

- Hecho (partes 8b a 8l; detalle en `CLAUDE.md`): piedra, madera, entramados y tejados, terreno y plantas, piezas de
  arboles, metal y vidrio, luces y fuego de siete colores, muebles, decoracion, agua propia, lo vivo y lo que se rompe,
  arcones con su pantalla, escaleras de mano, puertas de hierro, estatuas, arcos y cornisas.
- Por hacer: los bloques que pida el mapa (los de cada region, el arbol aureo); la hierba que se dobla (25) y lo que se
  mueve con el viento (26) van con el mapa.

## Fase 2, el mapa: el dibujo para aprobar (28-11-2026)

El continente se llama **las Tierras Veladas** (24.000 x 24.000, centro en 0,0; el norte arriba = z negativa). Lo cierran
al norte **los Dientes del Mundo** (una muralla de montanas que no se puede pasar) y, por los otros lados, **el Mar de la
Bruma**. Esta todo como datos en `tools/mapa/continente.py` (la costa dibujada a mano, las 20 regiones con sus semillas,
relieve, luz, clima y color del agua, los rios, los lagos, las subidas a la meseta, los caminos, la lava, el arbol y la
prision); de ahi salen el dibujo (`--dibujo`) y las vistas en 3D (`tools/mapa/vista.py`), y saldran los mapas del
generador del terreno. La disposicion copia la idea de Elden Ring a lo grande: se empieza en el suroeste, el lago al
oeste, una meseta en el centro con el arbol, el volcan al noroeste, las montanas nevadas al noreste, la tierra roja al
este, una peninsula de bosque al sur y cuevas enormes debajo.

Las 20 regiones (km2 de tierra; alturas en bloques):
1. **Prados de Velmora** (43; 70-150): prados verdes, ruinas, arboledas; aqui se empieza.
2. **Bosque de Hondaraiz** (18; 70-190): la peninsula del sur, bosque viejo de arboles de 60-100 bloques.
3. **Valle de los Ecos** (7; 80-300): el valle de una batalla antigua; la puerta del lago y la subida a la meseta.
4. **Lago de Aurelia** (20 de orillas + el lago): un lago inmenso con islas (en la grande, una academia).
5. **Riberas de Sauceluto** (18; 70-320): el valle del rio, de sauces.
6. **Agujas de Cefiro** (2; hasta 700): torres de roca junto al mar, con cascadas.
7. **Altiplano de Orvanne** (44; 350-480): la meseta de otono dorado, cantiles de casi 300 bloques.
8. **Corazon Aureo** (5; 440-560): la loma del arbol aureo (la capital ira aqui).
9. **Bosque Petrificado de Lithar** (10; 410-500): arboles de piedra en lo alto de la meseta.
10. **Monte Fragua** (18; hasta 1.400): el volcan, con lava.
11. **Yermo de Ceniza** (15; 80-200): dunas de ceniza.
12. **Montes de Ferrogris** (17; 420-1.100): montes de minas, el paso de la meseta a las cumbres.
13. **Cumbres de Nevermar** (34; 700-1.880): las montanas mas altas, nieve y glaciares.
14. **Campos de Escarcha** (20; 220-330): la llanura helada escondida, con el Lago Helado.
15. **Paramo Carmesi** (38; 90-230): tierra roja y enferma.
16. **Gargantas de Hiel** (22; 90-300): meseta rota en canones.
17. **Penumbra de Vael** (18; 150-330): bosque donde siempre anochece.
18. **Cienaga de Morvos** (30; 56-70): barro y agua quieta.
19. **Brezales de los Tumulos** (26; 90-230): brezo, tumulos y circulos de piedra.
20. **Simas de Umbria** (bajo tierra, bajo el lago y los prados): cuevas inmensas con rios subterraneos.

El arbol aureo esta en (600, -1800): tronco de 240 de ancho, copa hasta ~2.020 (el techo del mundo de Minecraft es 2.031). **El usuario lo aprobo en el doc (28-11-2026): el arbol a unos 2.000, por encima de las montanas mas altas**; asi que las cimas se aplastan hacia 1.880.
La Prision de Carcava, en un farallon frente a la costa del suroeste (-8250, 8250). Rios: Aureo (de Ferrogris a la meseta y
cae al lago: Cascada de Orvanne), Sauceluto, Hondo (del lago al mar), de Hiel (por las gargantas a la cienaga), Lamento (cae de
la meseta: Salto del Lamento) y Helado. Tres subidas a la meseta: Subida de los Ecos, Escalera de Vael y Paso de Ferrogris.
**Pendiente de que el usuario lo apruebe** (o pida cambios).

## Lo que pidio despues del dibujo (28-11-2026)

"podrias crear 300 bloques mas de decoracion y de todo en general y que en vez de 64 que sean de 128x128 los bloques y
despues sigue con el mapa creado la idea me parece increible pero quiero tambien que pongas lo del cielo me refiero que en
cada zona haya como un cielo distinto como los de elden ring y los otros creados por nosotros que vayan bien con cualquier
shader eso tambien miralo."
- **El mapa, aprobado** ("la idea me parece increible"). El arbol a ~2.000, por encima de las montanas (aprobado en el doc).
- **Texturas a 128 x 128** (todas): hecho.
- **300 bloques mas** (decoracion y de todo): por hacer (los de cada region primero, que los pide el terreno).
- **Un cielo distinto en cada region** (como los de Elden Ring y otros nuestros), **que vaya bien con cualquier shader**: por
  investigar y hacer con el mapa.
