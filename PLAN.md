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

- Hecho (partes 8b a 8o; detalle en `CLAUDE.md`): piedra, madera, entramados y tejados, terreno y plantas, piezas de
  arboles, metal y vidrio, luces y fuego de siete colores, muebles, decoracion, agua propia, lo vivo y lo que se rompe,
  arcones con su pantalla, escaleras de mano, puertas de hierro, estatuas, arcos y cornisas; el terreno de cada region, los
  arboles nuevos (sauce, alamo, penumbra, petrificado, aureo, roble anciano, setas gigantes) y la construccion y los
  adornos.
- Hecho con el mapa (partes 9i y 9j): las plantas se mecen con el viento (26: texturas animadas, se ve con y sin
  shaders) y se tumban y suenan al pasar (25). Por hacer: los bloques que vaya pidiendo el mapa.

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
- **300 bloques mas** (decoracion y de todo): hechos, 327 en las partes 8m (el terreno de cada region), 8n (los arboles
  nuevos) y 8o (construccion y decoracion); ya son 437 materiales y 778 bloques.
- **Un cielo distinto en cada region** (como los de Elden Ring y otros nuestros), **que vaya bien con cualquier shader**: por
  investigar y hacer con el mapa.

## Los cielos de cada region (investigado el 28-11-2026)

Lo que pidio: "que en cada zona haya como un cielo distinto como los de Elden Ring y los otros creados por nosotros que
vayan bien con cualquier shader".

**Lo que se averiguo**: con un shader puesto (Oculus/Iris), el shader pinta su propio cielo y Oculus no usa los shaders
propios de los mods (el cielo de un mod dibujado con su shader sale negro o no sale; los "skybox" de paquetes de recursos y
de mods suelen no verse con Iris). Lo que SI llega a todos los shaders: la geometria de verdad (bloques, entidades, y con
Distant Horizons de lejos), las particulas, el tiempo (lluvia, nieve, rayos) y, en la mayoria, el color del cielo y de la
niebla del bioma (los uniformes `skyColor` / `fogColor`). Hay mods que arreglan casos concretos con un parche para el
shader (Iris Caves para Alex's Caves, Supplemental Patches para Complementary): es el camino si Complementary tapa algo.

**El plan (por capas, para que con cualquier shader se note la region)**:
1. Con todos los shaders: cada region su bioma con su color de cielo, de niebla y de agua (y transiciones suaves al
   cruzar), su tiempo (lluvia, nieve, tormentas secas con rayos, nunca llueve en el Corazon Aureo) y sus particulas en el
   aire (hojas de oro que caen del arbol, ceniza y brasas del volcan, esporas rojas del paramo, luciernagas de Vael,
   nieve y polvo de diamante, bruma). El arbol aureo se ve desde todo el mapa (geometria de verdad + Distant Horizons). En
   las Simas, un cielo falso de cristales y raices que relucen en el techo (bloques: se ve con cualquier shader).
2. Sin shader (y con los shaders que dejen pasar el cielo de los mods): nuestro cielo pintado por region (degradados de dia,
   atardecer y noche, nubes, el tamano y el color del sol y de la luna, estrellas, auroras en Escarcha, el remolino rojo del
   Paramo, el halo dorado del arbol, el anochecer eterno de Vael). Se probara en la CI con Complementary antes de darlo por
   bueno.
3. Si Complementary tapa algo importante: un parche pequeno para Complementary (su licencia permite versiones modificadas
   con condiciones) que lea el bioma (Iris lo da) y tina el cielo de cada region; lo bajaria el instalador.

**Los cielos** (Elden Ring y nuestros): Prados de Velmora, tarde dorada y el arbol brillando en el horizonte; Hondaraiz,
verde tamizado y niebla entre troncos; Valle de los Ecos, palido y sin sombras; Lago de Aurelia, bruma azul y una luna
grande y fria; Sauceluto, gris con llovizna; Agujas de Cefiro, blanco de espuma y nubes rapidas; Altiplano de Orvanne,
otono de oro alto y claro con hojas que vuelan; Corazon Aureo, todo dorado, nunca llueve, halo del arbol y luz de noche;
Lithar, frio y blanco con viento; Monte Fragua, cielo rojizo de humo, lluvia de ceniza y brasas; Yermo de Ceniza, gris y
con tormentas de polvo; Ferrogris, gris de hierro y nubes en los picos; Nevermar, ventiscas blancas y noches muy
estrelladas; Campos de Escarcha, azul con auroras y polvo de diamante; Paramo Carmesi, cielo de herida con nubes que giran
y lluvia roja; Gargantas de Hiel, luz dura y tormentas secas de rayos; Penumbra de Vael, siempre anocheciendo (violeta, las
primeras estrellas y luciernagas); Cienaga de Morvos, verdoso, niebla espesa y fuegos fatuos; Brezales de los Tumulos,
niebla malva y viento frio; Simas de Umbria, el cielo falso de cristales.

**Hecho** (partes 9e y 9g): la capa 1 (colores, lo que va por el aire, el tiempo de cada region: lluvia, llovizna, lluvia
roja, nieve, ventisca, polvo, ceniza y rayos secos) y la capa 2 (el cielo pintado, la niebla y la luz de cada region). Con
Complementary (el shader que pone el instalador) se ven las particulas, lo que cae y los rayos, pero el cielo es el suyo:
la capa 3 (el parche) queda por decidir con el usuario.

## Fase 2: el terreno en el juego (parte 9a, 28-11-2026)

El continente ya es el mundo por defecto (ver `CLAUDE.md`, "El generador del terreno"): el relieve del dibujo aprobado con
el detalle de cada region, los rios y lagos, la lava, la nieve, los estratos y los colores del cielo, la niebla y el agua de
cada region. Lo siguiente, por partes: la vegetacion de cada region (con las piezas de los arboles de la fase 1), el arbol
aureo, las Simas (cuevas y rios bajo tierra), los cielos (capas 2 y 3), las cascadas de verdad y la lejania (Distant
Horizons con un generador propio para ver de lejos).


## Antes de la fase 3: arreglar el mapa y los cielos propios (29-11-2026, 36 preguntas)

Lo que pidio: menos arboles en Hondaraiz y Vael ("no los elimines todos pero quita unos cuantos"); la cienaga sin agua, "como
un toque de charco que parece como que andas por el agua pero no es asi" (el rio, igual); y un motor de shaders propio (Oculus
cambiado y con otro nombre, del mod) con un shader propio (de base ComplementaryUnbound) y cielos como los de Elden Ring en
cada region, "lo mas parecido posible" a sus cuatro imagenes (cielo violeta de tormenta con luz dorada; dorado y verde con
rayos de luz del arbol; el remolino rojo de Caelid; noche azul nevada con estrellas).
**Complementary no se puede cambiar** (su licencia 1.8 no deja modificarlo dentro de un modpack ni contar codigo que no sea
escrito por personas): se le dijo y eligio **partir de Photon** (licencia que deja hacer versiones cambiadas, fuera de
Modrinth y CurseForge y sin cobrar). Oculus es LGPL-3.0: se puede cambiar si el codigo sigue publico.

Las respuestas (en blanco = lo decido yo):
1. Hondaraiz: **la mitad** de arboles. 2. Robles gigantes: **quitar algunos**. 3. Vael: **la mitad**. 4. **Claros pequenos**.
5. Cienaga: **lamina de agua** (agua finisima sobre el barro: parece agua, se anda como suelo). 6. **Casi todo** el suelo.
7. **No frena**. 8. **Chapoteo y salpicaduras** al andar. 9. **La lluvia hace anillos** en los charcos. 10. Nenufares **solo en
el rio y los lagos**. 11. **Niebla baja espesa**. 12. **Charcos en todas las regiones cuando llueve**.
13. Shader: **partir de Photon**. 14. El motor se llama **Velo**. 15. El shader, **Luz Aurea**. 16. Cambiar Oculus
**muchisimo**. 17. **Se podran poner otros shaders** con Velo. 18. **Encendido por defecto**. 19. Su grafica: **RTX 5060 Ti de
16 GB**. 20. **60 FPS**.
21. Prados, Hondaraiz, Aurelia y los Ecos: **como su primera imagen** (violeta de tormenta con luz dorada). 22. Corazon Aureo:
**como la segunda** (dorado y verde, rayos de luz). 23. Paramo: **como la tercera** (rojo, nubes que giran). 24. Cumbres,
Escarcha y Dientes: **como la cuarta siempre** (noche azul y estrellas). 25. Vael: **anochecer violeta eterno con el shader
puesto, que se vea perfecto** ("ahora con shader no se ve nada bien"). 26. Fragua y Yermo: **humo rojo y negro con brasas**.
27. Cienaga: **verde turbio con niebla**. 28. El resto: **como la primera imagen**. 29. **Rayos de luz del arbol siempre,
desde todo el mapa**. 30. Nubes **grandes y con volumen**, pero "controlalo: por dentro de las nubes se ve como bugeado y no se
ve nada; y la niebla tambien". 31. Niebla en los valles **solo por la manana**. 32. **De noche cada region mantiene su color**
(el Paramo, rojo tambien de noche). 33. Al cruzar de region, el cielo cambia **poco a poco (unos 200 bloques)**. 34. Sin
shaders, **como esta ahora**. 35. **Primero arboles y cienaga (rapido) y luego el shader**.

**Hecho y publicado** (parte 9k, 29-11-2026): la mitad de arboles en Hondaraiz y Vael, menos robles gigantes, claros pequenos
con flores; la cienaga sin agua quieta (el suelo encharcado, con su lamina de agua, chapoteo, salpicaduras, ondas de la lluvia,
niebla baja sin shaders) y con lagunas sin cipreses (la mitad de la cienaga al aire: antes las copas la tapaban casi toda y no
se veia ni el suelo ni el cielo).
**Hecho y publicado** (parte 9l, 29-11-2026): **Velo**, el motor de shaders (Oculus cambiado: nombre, textos y logo, las
uniforms de cada region y la hora del cielo de cada region —Vael siempre al anochecer y las Cumbres, la Escarcha y los
Dientes siempre de noche, con sus sombras—) y **Luz Aurea**, el shader (de Photon), por defecto: el cielo de cada region
(tormenta violeta con luz dorada, aureo, carmesi con su remolino de nubes, noche azul, anochecer violeta, humo rojo y negro,
verde turbio), mezclados a unos 200 bloques; el arbol aureo desde todo el mapa (silueta, resplandor, rayos en el cielo y
rayos que pasan entre lo que lo tapa) y sin sombra (el Corazon no queda a oscuras); las nubes por encima de todo; la
niebla en el fondo de cada valle (la de los valles solo por la manana) y la de la cienaga, baja y espesa; la lamina de la
cienaga como agua; los charcos de la lluvia en todas las regiones (los de Photon). Sin shaders, todo como estaba.

## El dia sin noche en la tormenta violeta (29-11-2026, 10 preguntas)

Lo que pidio al verlo: "el cielo esta morado solo de noche, pero quiero que en esas zonas nunca se haga de noche; quiero el
morado pero de dia para que se vea todo bien" (de noche "si que se ve bien, pero muy oscuro").
Las respuestas: 1. **Solo en las zonas de la tormenta violeta** (Prados, Hondaraiz, Aurelia, los Ecos y el resto). 2. **Hora
fija, el sol quieto**. 3. **Por la manana** (sol bajo, dorado). 4. **Igual de morado que de noche, pero claro**. 5. Morado
**el cielo y las nubes** (no la niebla del horizonte ni la luz del suelo). 6. **Normal** de claro. 7. **Algunas estrellas y
la luna** aunque sea de dia. 8. Las Cumbres, la Escarcha, los Dientes y Vael **se quedan como estan**. 9. **Nunca** habra
noche ahi. 10. **Menos lluvia y tormentas**.

**Hecho y publicado** (build 35, 29-11-2026): siempre de manana en la tormenta violeta y en el mar, el cielo y las nubes
moradas y claras de dia, algunas estrellas y la luna de dia (las nubes se abrian a su alrededor) y menos lluvia.

**Hecho y publicado** (parte 9m y 10a, 30-11-2026): el cielo de la tormenta violeta (y del mar) **bastante mas oscuro y
cubierto del todo**: nubes grises oscuras con algo de morado, el sol tapado (solo se nota su luz), la luz del suelo mas
apagada y fria, la luna y algunas estrellas a traves de las nubes, **relampagos** dentro de las nubes cuando llueve (con su
trueno lejano), **mas lluvia** en todo el mapa, sin arcoiris y la bruma de lejos gris (no blanca). Y las **rampas** de 45
grados (con esquinas) y las escaleras de tierra de 48 materiales.

## El cielo cubierto y la Prision de Carcava (29-11-2026 por la noche, 55 preguntas)

Lo que pidio: acabar el cielo de la fase 2 ("el cielo morado ahora esta perfecto, pero quiero que sea todo bastante mas
oscuro y que este todo nublado") y empezar la fase 3 por la **Prision de Carcava**, con una imagen de como debe ser
(`zona-inicial.webp`: una catedral gotica vieja y entera sobre una loma, con su roseton, pinaculos, estatuas delante,
escalinata, hiedra y musgo, hierba alta seca y un cipres, bajo un cielo de tormenta): "lo mas realista y fotorrealista
posible, de pixel en pixel, con un detalle perfecto"; la iglesia en una montanita y se baja por escaleras; un puente
"currado" de la isla a la isla grande; **rampas** de bloques de tierra de los colores de cada region (para la salida de la
iglesia, el puente y las demas regiones); y el orden: **primero la isla pequena, despues la primera region, despues otra**...
Este formulario sustituye al de las 80 preguntas de la fase 3 de antes (no se contesto).

Las respuestas (en blanco = lo decido yo):
- **El cielo** (solo la tormenta violeta; el mar va con ella, que es la misma tormenta y la isla y el puente quedan en
  medio): 1. **Bastante mas oscuro: un dia de tormenta**. 2. **Cubierto del todo**. 3. Nubes **grises oscuras con tinte
  morado**. 4. El sol **tapado: solo se nota su luz**. 5. La luna y las estrellas **a traves de las nubes**. 6. **Solo en la
  tormenta violeta**. 7. Relampagos dentro de las nubes **solo cuando llueve**. 8. **Mas lluvia**. 9. La luz del suelo **mas
  apagada y fria**.
- **La isla**: 10. **Asi esta bien** (el farallon redondo de unos 330 de ancho y 80 sobre el mar). 11. **Muralla con
  puerta**. 12. Las plantas **como la imagen** (hierba alta seca, algun cipres). 13. **Olas rompiendo con espuma**. 14. **Un
  sendero por el acantilado** para bajar al mar.
- **La iglesia**: 15. **Una catedral convertida en prision**. 16. **Como la imagen a escala real** (unos 110 de largo y
  torres de 70). 17. **Entera pero vieja** (musgo y grietas). 18. El roseton **sin cristales, solo la piedra** (19, los
  colores, sin contestar). 20. Las torres **como la imagen: pinaculos y torres sin aguja**. 21. **Algunos** arbotantes y
  pinaculos. 22. **Estatuas por toda la escalera**. 23. **Piedra gris clara desgastada**. 24. **Sin gargolas**. 25. **Mucha
  hiedra y musgo**, como la imagen. 26. **Todos los bloques nuevos que hagan falta**. 27. **Primero unas vistas para
  aprobarla**.
- **Dentro**: 28. **Todo**: nave, bovedas, altar, capillas, cripta, campanario. 29. Donde se despierta: **mas adelante**. 30.
  **8 celdas**. 31. Ademas, **una capilla pequena**. 32. Luz de **antorchas y braseros**. 33. **Escaleras de caracol** al
  campanario y a los tejados. 34. Al crear un mundo, **se sigue apareciendo en los Prados** hasta la fase de la historia.
- **La montanita y las escaleras**: 35. **24 bloques** mas alta que la isla. 36. **Escalinata recta con descansillos**. 37.
  **3 de ancho**. 38. **Estatuas** a los lados. 39. Bajan **a una explanada, y de ahi al puente**.
- **El puente**: 40. **Arcos de piedra muy altos, como un acueducto**. 41. **Entero y viejo**. 42. **7 de ancho**. 43. **Una
  torre o puerta a la entrada** y **restos de batalla**. 44. **Alto, al nivel de la isla** (unos 80 sobre el mar). 45. Llega
  a tierra **con una puerta y rampas de tierra que bajan a los Prados**.
- **Las rampas**: 46. **Las dos cosas**: bloques inclinados de verdad (cunas) y escaleras y losas de tierra y hierba. 47.
  **Solo de 45 grados**. 48. **Con esquinas de dentro y de fuera**. 49. De **las hierbas de cada region, las tierras, las
  arenas, la nieve y las rocas**. 50. **Solo a mano** (iglesia, puente, pueblos).
- **El orden**: 51. Despues de la isla, **los Prados de Velmora**. 52. Luego, **la region que diga el usuario cada vez**. 53.
  **Un formulario corto antes de cada region**. 54. **Por partes**, cada una publicada.

### Hecho de la isla (30-11-2026, rama `catedral`; publicado el mismo dia, build 54)

- **Publicado antes** (build 43): el cielo cubierto de la tormenta violeta (1-9) y las rampas (46-50).
- **La catedral-prision** (15-28, 30-33): la catedral a escala real, vieja pero entera, tallada voxel a voxel; dentro, las
  bovedas, el altar, las capillas, la luz de antorchas y braseros; la cripta con las 8 celdas y la capilla; la escalera de
  caracol del crucero al campanario (dos campanas de bronce) y a la azotea de la torre, con puertas a los tejados.
- **La isla** (10-14): la muralla con su puerta, hierba seca y cipreses, las olas que rompen con espuma en toda la costa y
  el camino por el acantilado del este hasta un embarcadero.
- **La loma** (35-39): 24 sobre la isla, la escalinata de 3 con descansillos y estatuas y la explanada de su pie.
- **El puente** (40-45): el acueducto de tres pisos (~410 de largo, al nivel de la puerta de la muralla, 7 de ancho), la
  torre de puerta en medio con los restos de una batalla y la puerta de los Prados sobre un terraplen con rampas.
- Vistas mandadas: las de la build 46 (la catedral) y la 47 (el puente); la 48 lleva el campanario, el camino y la
  explanada. Despues, con las 20 preguntas de abajo, la escalera de piedra con rellanos en lugar del terraplen, los braseros
  y las hornacinas con velas en lugar de las farolas y la fuente grande (build 52). **Aprobado el 30-11-2026 a las 19:35**
  ("si quiero todo junto en la misma version con todo"): publicado junto con todo (build 54). Lo siguiente: el formulario
  corto de los Prados de Velmora (51-53).

## Despues de las vistas de la isla (30-11-2026, 20 preguntas)

El usuario: la Cienaga de Morvos va con mucho lag y le echa del juego (se cerraba al correr por los charcos), los charcos no le
gustan ("muy cutres"), quiere la luz de la cienaga mas alta y muy pocos arboles; niebla en el mar y al fondo, para que no se
vea la raya del final; quitar las rampas del final del puente, la fuente de la iglesia mas grande (3 x 3), el cielo de los
Prados y de la isla mas oscuro y quitar las farolas. Las respuestas:
- El fallo: se cierra el juego entero; le da 10 GB o mas; juega con Luz Áurea; la lejania: **tope de 512 chunks**.
- Charcos: **sueltos, de agua de verdad, poco hondos**; cuantos: **2** (de 5). Luz de la cienaga: **bastante mas clara**.
  Arboles de la cienaga: **muy pocos, sueltos**. Su niebla: **menos espesa**.
- El mar: **niebla espesa, siempre**; al fondo: **niebla y el mar mas oscuro hacia el fondo**.
- El final del puente: **una escalera de piedra ancha con rellanos**. Las luces: **braseros de hierro sobre pedestales de
  piedra** y **velas en hornacinas de piedra**, en **el puente**. La fuente: **una estatua que echa agua al pilon** (3 x 3).
- El cielo oscuro: **bastante**, **solo en los Prados y la isla**.
- Ademas: que el mod mire el ordenador y ponga los ajustes (la memoria, Distant Horizons "medium"...); un **Embeddium propio**
  con otro nombre y su logo, del mod, que tambien ponga los chunks que van bien; en las regiones con muchos arboles **quitar
  bastantes sin pasarse** (en la nieve, el volcan y el desierto no), en la zona dorada **los mismos pero un poco mas altos**;
  **una tormenta de arena no muy densa en el desierto** que cambie en 200 bloques como las demas regiones; y **una hoja**
  (`HOJA.md`, en GitHub) con todo lo hecho, que se actualiza antes de cada cambio.
- Hecho: el cierre y los ajustes (parte 10b, build 49); la cienaga, el mar, el cielo, los arboles y la arena (parte 10c); la
  isla y el puente (la escalera de piedra con rellanos, los braseros sobre pedestales y las hornacinas con velas, sin
  farolas, y la fuente con su estatua; publicado con todo en la build 54); el Embeddium propio, **Saeta** (parte 10d, carpeta
  `saeta/`). Las partes 10c y 10d, publicadas en la build 53.

## Lo que pidio despues de la build 54 (30-11-2026, 22:15; formulario de 40 preguntas)

El usuario, tal cual lo dijo (resumido): el puente **como si estuviera abandonado, mas al estilo de Elden Ring** ("esta todo
guapo y eso pero la isla debe ser mas uniforme"), **roto pero que se pueda pasar en survival**; la isla, **el muro y la
iglesia, todo reventado**, "dando una buena atmosfera". **Estrellas fugaces** de vez en cuando en el cielo de los Prados, en la
zona de la nieve y en la Penumbra de Vael. En la nieve, **un acantilado en linea** para hacer mas adelante **el puente del
futuro castillo**. **El desierto, desierto de verdad**: nada de esos arboles, esa arena ni esa tierra rara, **arena detallada
y realista**, nada de cactus; **el cielo como ahora pero con mucha luz sin pasarse** y **el calor a lo lejos**; y **una charca
grande estilo pantano pero no muy grande, con algunas palmeras**. El **Paramo Carmesi irregular**: montanitas, **montanas que
se cortan, precipicios** como el de la nieve pero de decoracion; **quitar los arboles** y poner **los de Elden Ring, como en
Caelid**, con rocas, **montones de piedras con detalle pixel a pixel**, y **aguas de sangre con pantanos de sangre**. En la zona
dorada, **arboles aureos pequenos en 3D** alrededor del grande y unos cuantos por el mapa, **como los de Elden Ring, con su
toque de transparencia**. **Todos los arboles del mapa, unos 3 bloques mas altos.** Y **que llueva menos** ("que caiga pero
menos").

Las respuestas (30-11-2026, 22:28):
- **La isla y el puente**: 1. **Medio en ruinas** (techos hundidos, muros caidos, brechas). 2. "Mas uniforme" = **todo igual de
  roto**. 3. Los tejados de la iglesia **hundidos en parte**. 4. La torre del campanario **medio caida**. 5. Por dentro,
  **escombros y bancos rotos** (el altar y trozos de boveda en pie). 6. La muralla: **tramos caidos y torres rotas**. 7. El
  puente se pasa en supervivencia por **saltos pequenos** (huecos de 1 o 2), **tablones y vigas** y **escombros que hacen
  rampa**. 8. **Varios** trozos del puente caidos al mar. 9. Las luces **casi todas apagadas**. 10. Ademas: **la fuente rota y
  seca**, **la escalera y la puerta de los Prados rotas**, **estatuas caidas** y **mas hiedra y raices**.
- **Estrellas fugaces**: 11. **Muy de vez en cuando**. 12. **Del color de cada sitio** (doradas en los Prados, azules en la nieve,
  violetas en Vael). 13. En los Prados (cielo cubierto y siempre por la manana con Luz Aurea): **a traves de las nubes**.
- **El acantilado de la nieve**: 14. En las **Cumbres de Nevermar**. 15. **Una grieta con dos paredes** frente a frente (el
  puente la cruzara). 16. **Unos 100** de ancho. 17. **Que no se vea el fondo**.
- **El desierto**: 18. La arena **dorada**. 19. Dunas **grandes**. 20. Ademas, **huesos gigantes**. 21. Se llamara **Yermo de
  Arena**. 22. La tormenta de arena **solo a ratos**. 23. **Con su dia y su noche**. 24. La calima, **que se note bien**. 25. La
  charca, de **unos 80 x 80**. 26. Palmeras **altas e inclinadas** (datileras).
- **El Paramo Carmesi**: 27. **Muy roto, con canones**. 28. Los arboles, **mezcla** de retorcidos y secos con hojas rojas (como
  Caelid) y podridos con hongos rojos. 29. **Pocos**. 30. Los montones de piedras tallados, **muchos y variados**. 31. El agua
  de sangre, **solo en los pantanos** (los rios, normales). 32. **Hacen un poco de dano**. 33. **Un pantano grande**.
- **Los arboles aureos pequenos**: 34. **De 60 a 80 bloques**. 35. **Unos pocos alrededor del grande y uno en cada region**. 36.
  **Dan luz de noche**, **hojas de oro que caen** y **raices grandes al pie**.
- 37. **Todos** los arboles, 3 bloques mas altos (tambien los gigantes). 38. La lluvia: **menos gotas, mas fina** (llueve el
  mismo rato).
- 39. **Lo rapido primero** (lluvia, estrellas, arboles mas altos). 40. **Sin vistas: publicado por partes**.


## Lo que pidio el 1-12-2026 por la tarde (formulario de 50 preguntas)

El usuario, tal cual lo dijo (resumido): en **la zona roja** (el Paramo Carmesi) **la luz roja mucho menos intensa** y **que no
se haga de noche** ("si no, no se ve nada"), pero **no muy claro: un poco mas claro y ya**. En la **Cienaga de Morvos**, **muros
como montanas altas de 200-300 bloques alrededor de toda la region** y dentro **pilares como los de Avatar**. Y **quitar las
Gargantas de Hiel** y hacer alli una zona llamada **Ciudad Portuaria** como la de la imagen que paso (una ciudad medieval
enorme que sube por un acantilado desde el puerto hasta un castillo de muchas torres, piedra clara y tejados de pizarra azul,
casas de entramado en el muelle, puestos y toldos, barriles y cajas de pescado, barcos de vela con el emblema en las velas,
cascadas por los acantilados, glicinias, gaviotas, el mar turquesa y azul, el cielo despejado con cumulos blancos y montes al
fondo): **cielos despejados, nada morado**, **con el maximo detalle posible, pixel a pixel**, **sin gente**, **los barcos con
movimiento**, **todo al estilo del mod**, **extremadamente grande**, con la misma base que la region de ahora pero con
acantilados; el cielo y los shaders como en la imagen; **las cascadas y el agua realistas**; **el mar por esa parte sin niebla
y sin nada en el horizonte**; "muy guapo". La imagen esta en la conversacion (`Ciudad_medieval_junto_al_mar_y_gran_gale_n_velero.png`).

Las respuestas (1-12-2026, 16:10):
- **El Paramo**: 1. Siempre **a mediodia**. 2. La luz **rojiza suave**. 3. El cielo **rojo mas suave** (con el remolino). 4. **Sin
  shaders, igual** (tambien sin noche). 5. **Que no llueva**. 6. La niebla **menos espesa**.
- **La Cienaga de Morvos**: 7. Los muros **de 200 a 300, variando**. 8. **Mezcla**: paredes por dentro y picos por arriba. 9. Por
  el lado del mar, **muro tambien** (acantilados altos sobre el mar). 10. Se entra por **pasos entre montanas** (donde van los
  caminos y los rios) y por **tuneles**. 11. Los muros llevan **cascadas**, **vegetacion y lianas** y **niebla en lo alto**.
  12. **Unos 20-30 pilares grandes**. 13. **De 100 a 250** de alto. 14. **Medios, de 25 a 50** de ancho. 15. **Todos en el suelo**
  (como los de Zhangjiajie). 16. Con **arboles arriba**, **lianas que cuelgan** y **cascadas que caen**. 17. **Niebla suave**.
  18. De noche, **un poco** de plantas que relucen (como Pandora). 19. El suelo **como ahora**. 20. La luz **como ahora**.
- **La Ciudad Portuaria** (en lugar de las Gargantas de Hiel): 21. Se llama **Ciudad Portuaria**. 22. Por **toda la costa de la
  region (unos 4 km)**. 23. El resto de la region, **campos y aldeas**. 24. Los acantilados, **de unos 200**. 25. **Puerto y
  mercado**, **casas de entramado**, **ciudad alta de piedra** y **castillo de muchas torres**; "pero quiero que lo hagas todo con
  un nivel de detalle extremo y que cuadre todo bien, que no haya bloques extranos y en el suelo y demas, que quede todo
  perfecto". 26. Ademas, **catedral**, **faro**, **astillero** y **murallas y puertas**. 27. Las casas, **se entra y estan
  amuebladas**. 28. El castillo, **enorme y con interiores**. 29. Los colores **como la imagen** (piedra clara y pizarra azul).
  30. El emblema, **el arbol aureo en azul**. 31. Banderas y gallardetes **que ondean**. 32. **Glicinias y flores**, **toldos y
  puestos**, **barriles, redes, cuerdas y cajas de pescado** y **chimeneas con humo**. 33. **Unos 10 barcos**. 34. **Galeones de
  velas** y **barcas y botes**. 35. **Se mecen en el puerto** (amarrados). 36. **Se puede subir a los amarrados**. 37. **Muchas
  cascadas**. 38. **Agua que cae animada** y **sonido de agua**. 39. El mar **como la imagen** (turquesa en la orilla, azul intenso
  lejos). 40. **Limpio hasta el horizonte**, sin niebla. 41. **Con su dia y su noche**. 42. **No llueve nunca**. 43. **Cumulos
  blancos**. 44. **Gaviotas**. 45. De noche, **faroles y ventanas encendidas**. 46. Al fondo, **colinas**. 47. El Rio de Hiel
  **cruza la ciudad**, con puentes. 48. El arbol aureo pequeno de la region, **en una plaza**.
- 49. **Lo rapido primero**: la luz del Paramo, luego la Cienaga y luego la ciudad. 50. **Publicado por partes** (sin vistas antes).

## Lo que pidio el 2-12-2026 por la tarde: rehacer la Ciudad Portuaria (formulario interactivo de 40 preguntas)

El usuario, tal cual lo dijo (resumido): **los barcos del puerto no le gustan** ("estan como bugeados"); **las casas no le
gustan nada**: las puertas a veces "muy cutres", con una ventana al lado que "deja como abierto" (lo enseno en una captura: la
contraventana abierta junto a la puerta parece otra hoja y el hueco de la ventana de al lado deja un agujero); **las vallas**,
"ultra mega realistas, lo maximo realista"; **las gaviotas en 3D**, con detalles y animaciones complejas, y que sirva tambien
para **jabalies y aguilas**; **las casas, mejores en diseno y en posicion** ("que lo hagas todo perfecto, que busques en
internet como se haria"); **las murallas mas guapas**, "que no sean tan cutres", **igual que las puertas de la iglesia**;
**ahora hay Blender** (con Poly Haven) para hacer modelos 3D y animaciones; **menos casas, algo mas grandes, con mas cosas
dentro y mejor decoradas**, al estilo de Dark Souls y Elden Ring; y **una muralla muy currada con torres curradas alrededor de
toda la region**, con **caminos desde sus puertas hasta la ciudad**. Pidio las preguntas "interactivas" (un formulario con
botones en el chat).

Las respuestas (2-12-2026, 20:18):
- **Lo general**: 1. **Empezar por los barcos**. 2. Lo de Blender, **con el estilo del mod** (pintado a 128 x 128, como los
  bloques): "quiero que lo hagas en Blender pero basandose en el Minecraft, no me lo hagas ultra realista, haz algo normal".
  3. **Maximo detalle** (aunque vaya algo mas lento). 4. **Blender abierto siempre** en su ordenador.
- **Los barcos**: 5. "Hay **ventanas levitando** y demas cosas, **vallas sin sentido** (no se por que gastas tantas vallas):
  hazlo mas todo del propio y **mas bloques para cada cosa**, y gasta **Blender para hacer los barcos pero estilo
  Minecraft**". 6. **Hechos en Blender**. 7. **Meciendose y alguno navegando**. 8. Se sube **solo a la cubierta**. 9. **Como
  ahora (unos 11)**.
- **Las casas**: 10. De su segunda captura (una calle de la ciudad alta), **todo**: "quiero que sea estilo mas juego, **con mas
  verde**, **mas cosas en las calles principales**, las cosas puestas en sitios diferentes, que **no este todo tan simetrico**
  sino con sentido, cosas diferentes puestas de diferentes formas, materiales y demas cosas, igual que las casas, y hacerlo mas
  realista". 11. **La mitad de casas**. 12. **De 2-3 plantas con varias habitaciones**. 13. Por fuera, **gotico y sombrio**
  (Leyndell, Stormveil). 14. La ciudad, **abandonada y en ruinas** (como Dark Souls). 15. Las puertas, **de madera gruesa con
  herrajes**, **con arco de piedra alrededor** y **dobles en las grandes**. 16. Las ventanas, **pequenas emplomadas**, **grandes
  con parteluz y arco** y **contraventanas bien puestas**. 17. Los tejados, **lisos, sin escalones**, **con buhardillas y
  chimeneas** y **torrecillas y chapiteles**. 18. Colocadas con **calles anchas y con curvas**, **plazas y rincones**, **patios
  y jardines** y **pasadizos y arcos**. 19. Casas **de familia**, **posadas y tabernas**, **herrerias y talleres**, **tiendas y
  almacenes**, **bibliotecas y estudios** y **mansiones de nobles**. 20. Por dentro, **abandonadas, con polvo y telaranas**.
  21. Dentro, **chimeneas y velas derretidas**, **libros, pergaminos y mapas**, **comida, vasijas y barriles**, **camas con
  dosel y tapices** y **armas y armaduras**: "pero que lo hagas bien, **nada por el suelo**, sino **espacioso todo**, y las
  velas y todo lo normal **apoyado en algun sitio**". 22. **Escaleras de peldanos** y **sotanos y bodegas**. 23. **Muebles 3D
  nuevos**.
- **Las vallas y las puertas**: 24. Vallas **de troncos torcidos**. 25. **Con cuerdas, clavos y tablas rotas**. 26. Las puertas
  de las iglesias y la catedral, **de madera oscura tallada**.
- **Las murallas**: 27. De las de la ciudad no le gusta **que son muy lisas**, **las torres pequenas**, **las puertas**:
  **todo**. 28. Ponerles **contrafuertes y talud**, **estandartes y braseros** e **hiedra y piedra de varios tonos**. 29. La
  muralla nueva, **por todo el borde de tierra de la region** (unos 12 km: toca con las Cumbres, Escarcha, Vael y el Paramo).
  30. **Enorme, de 25 a 35** de alto. 31. Torres **redondas y cuadradas mezcladas**. 32. **Cada 200, mas grandes en las
  esquinas**. 33. Puertas **pocas y enormes**. 34. **Vieja, con algun tramo roto**. 35. Los caminos de sus puertas a la ciudad,
  **de tierra con grava**.
- **Los animales**: 36. **De verdad y se pueden cazar**. 37. **Solo gaviotas, jabalies y aguilas**. 38. Las gaviotas **se posan y
  graznan**, los jabalies **huyen y, si los atacas, embisten** y tambien **atacan siempre** (los dos: los machos viejos
  atacan, los demas huyen), las aguilas **vuelan en circulos y cazan**. 39. **Hechos en Blender** (con esqueleto y
  animaciones). 40. **Sonidos realistas, ya**. "**Los animales, solo en esa region**, no en otras." Y "**cuando termines,
  pasame el link del mod**".
- **Los Prados de Velmora** (su formulario corto) quedan para despues de esto.

## Lo que pidio el 3-12-2026 por la tarde (despues de la build 127)

"Los shaders del cielo son distintos, no estan bien puestos por las zonas: eso quiero que lo mires." "Los barcos ahora me
gustan, pero el agua alrededor del barco se ve como si estuviera bug." "El cielo de la Ciudad Portuaria, **todo nublado y
lloviendo poco**: no todo el rato, pero muchas veces lloviendo poco." "**Mira mucho las entradas** de los castillos, las
iglesias y demas: **no quiero que las hagas mal**, es como si fueras y hubiera un bache y te caes." "**El castillo de la
ciudad, muy grande, con muchisimas salas, muy detallado, con muchas zonas** (en las fases siguientes habra jefes y demas),
**muy alto y enorme a los lados**, con las salas **bien decoradas** y **sin animales** (los animales, solo por la orilla o el
bosque)." "Para bajar a la zona de las casas de la costa, **un pasadizo del castillo que se abrira con una llave** (eso, mas
adelante)." "Los tejados de las casas estan muy mal: **hay cosas levitando**; en un juego a este nivel no puede ser asi." Y
**60 preguntas** (formulario interactivo).

**Para siempre** (tambien en `CLAUDE.md`):
- **Las entradas, bien hechas**: toda puerta, portada, paso de muralla o porton se puede cruzar andando sin baches, sin
  huecos y sin caerse: el suelo de dentro y el de fuera al mismo nivel o con escalones de uno en uno, sin agujeros delante ni
  detras y con el hueco libre de alto. Se comprueba con una herramienta antes de publicar cada obra.
- **Nada levitando**: ningun trozo de obra suelto en el aire (tejados, chimeneas, ruinas, adornos); se comprueba tambien.
- **El pasadizo del castillo a las casas de la costa, con una llave**: se hara mas adelante (la llave y lo que la abre).
- **Los animales, solo por la orilla y el bosque** (nunca en el castillo ni en la ciudad).

Lo que se vio en las capturas de la build 127: el agua alrededor de los barcos con un hueco (el casco invisible quieto no
tiene agua dentro y el barco que se mece no lo tapa siempre), trozos de tejados y lineas finas en el aire, casas al borde del
acantilado colgando sobre el vacio y once regiones con el mismo cielo con Luz Áurea (la tormenta morada de los Prados).

Las respuestas (3-12-2026, 15:56):
- **Los cielos**: 1. "Veo **cielos que no cuadran en las zonas** correctas: **en los Prados hay un cielo de color verde con
  niebla**." 2. Mal **en todas**. 3. Los Prados, **tarde dorada** (la del plan: la tarde dorada con el arbol brillando en el
  horizonte). 4-13. Hondaraiz, los Ecos, Aurelia, Cefiro, el Altiplano, Lithar, Ferrogris, los Brezales y el mar: "**miralo
  tu**" (Sauceluto, sin contestar). 14. El paso de una zona a otra, **suave en unos 200 bloques (como ahora)**.
- **El tiempo de la Ciudad Portuaria**: 15. Nubes **gris oscuro de tormenta**. 16. **Llueve el 50 %** del rato. 17. **Llovizna
  fina**. 18. **Sin niebla**. (19, los truenos, sin contestar.)
- **Los barcos**: 20. **Un hueco o rectangulo raro alrededor del casco**: "como los bloques alrededor del barco, como si fueran
  **bloques invisibles** o algo asi: es muy raro". 21. **El casco metido en el agua, tocandolo**. 22. Los que navegan, **como
  estan**.
- **Las entradas**: 23. Mal en **las iglesias de las aldeas, la catedral, el castillo, las puertas de las murallas de la
  ciudad y el astillero**. 24. **Todo** (un escalon de mas, un hueco delante o detras, la puerta mas alta o mas baja que la
  calle, te caes al entrar, no se puede entrar, no cuadra con el arco): "**quiero que lo mires y que veas tu el problema que
  hay**". 25. **Un rellano delante de cada puerta**. 26. Las puertas **cerradas, se abren al tocarlas**.
- **El castillo**: 29. **Gigante, a los dos lados de la garganta, con puentes**. 30. La torre mas alta, **220** sobre el
  cerro. 31. **Mezcla de Stormveil, Leyndell y Anor Londo**. 32. **Entero pero abandonado**. 33. **38 torres**. 34. Las salas:
  **sala del trono, gran salon de banquetes, capilla, biblioteca, dormitorios de nobles, mazmorras y calabozos, criptas y
  catacumbas, tesoreria, sala de guardia y cuarteles, claustro con jardin**. 35. **Unas 90 salas**. 36. **9 pisos** el cuerpo
  principal. 37. **2 sotanos**. 38. Las zonas de los jefes: **el patio de armas grande, la sala del trono y una arena o
  coliseo**; 39. **cuatro**. 40. Por dentro, **todo**: pasillos largos con antorchas, escaleras de caracol en las torres, puentes
  cubiertos entre torres, caminos por lo alto de las murallas, pasadizos secretos y atajos que se abren desde un lado. 41. La
  decoracion y 42. la luz, **segun la sala**. 43. Se entra **por los puentes de la garganta**. 44. **Dos murallas, una dentro
  de otra, foso seco y foso con agua**. 45. Los tejados, **azoteas con almenas**. 46. **Muchos** estandartes. 47. El pasadizo de
  la llave empieza **en lo mas hondo de las mazmorras**, 48. baja **por cuevas naturales con tramos de obra**, 49. sale **en
  una cueva junto al muelle**; 50. la puerta de la llave, **de madera herrada**; 51. dentro, **ruinas, huesos y antorchas**.
- **Los animales**: 52. Las gaviotas, **en la orilla y las playas y en los muelles y los barcos**. 53. **Los jabalies en los
  bosques y las aguilas en los acantilados**. 54. Solo **las gaviotas se posan, en los muelles y los barcos**.
- **Los tejados**: 55. Levitando: **trozos de tejado en el aire, lineas finas o bordes sueltos, chimeneas sueltas, buhardillas
  sin apoyo y trozos de ruina flotando**. 56. **Lisos como ahora, pero bien hechos**. 58. De **pizarra azul, negra y con musgo**.
- 59. **Empezar por arreglar lo roto: los tejados, las entradas y el agua de los barcos**.
- 60. "Quiero que lo hagas **todo, pero bien hecho y sin problemas**, y quiero que **gastes Blender para hacer las vallas y
  demas cosas**, y **fijate en todo muy bien: da igual lo que tardes, hazlo todo bien**. Tambien quiero que **de ahora en
  adelante lo hagamos region por region: una region y contendra estructuras, enemigos y ambientacion, y ya**. Y las demas
  cosas, cuando terminemos todo esto, mas adelante."

**El orden que sale** (por partes, cada una publicada): 12a el agua de los barcos (el casco invisible con agua dentro y sin
tapar la superficie), 12b los tejados y todo lo que flota (una herramienta que lo encuentra en todas las obras y lo arreglado
en los generadores), 12c las entradas (otra herramienta que mira cada puerta: el rellano delante, el suelo de dentro y de
fuera, los escalones de uno en uno, el hueco de alto; las puertas cerradas), 12d los animales donde tocan, 12e el tiempo de la
ciudad (gris oscuro de tormenta, llovizna fina la mitad del rato, sin niebla), 12f los cielos de cada region (cada una el suyo,
con Luz Áurea, sin shaders y con los colores del bioma que usan los demas shaders), 12g las vallas y demas cosas hechas en
Blender y 12h el castillo nuevo (en varias partes). Despues, **los enemigos de la Ciudad Portuaria** (con su formulario) y la
siguiente region, entera: estructuras, enemigos y ambientacion.

### El castillo nuevo: el plano (3-12-2026 por la noche, para la parte 12h)

Lo que pidio (respuestas 29 a 51): **gigante, a los dos lados de la garganta, con puentes**; la torre mas alta, **220 sobre el
cerro**; **mezcla de Stormveil, Leyndell y Anor Londo**; **entero pero abandonado**; **38 torres**; **unas 90 salas** (trono,
banquetes, capilla, biblioteca, dormitorios de nobles, mazmorras y calabozos, criptas y catacumbas, tesoreria, guardia y
cuarteles, claustro con jardin); **9 pisos** el cuerpo principal y **2 sotanos**; las zonas de los jefes (**cuatro**): el patio de
armas grande, la sala del trono, la arena o coliseo (y una cuarta); por dentro **todo** (pasillos largos con antorchas,
caracoles en las torres, puentes cubiertos entre torres, caminos por lo alto de las murallas, pasadizos secretos y atajos que se
abren desde un lado); la decoracion y la luz segun la sala; **se entra por los puentes de la garganta**; **dos murallas, una
dentro de otra, foso seco y foso con agua**; los tejados, **azoteas con almenas**; **muchos** estandartes; y el pasadizo de la
llave (mas adelante).

El sitio (el terreno de `ProbarTerreno puerto`): el cerro del castillo, llano a 297 (radio ~100, en (10800, -4180)); a su
alrededor lo alto, a 250-258; la garganta del Rio de Hiel (el agua a 178, unos 50 de ancho y 75 de hondo) lo rodea por el
oeste y el sur; al este, las gradas que bajan al mar; al norte, lo alto. Lo que hay: el castillo de la 10u (se rehace entero),
la muralla del norte de la ciudad (sale de su torre del noreste), los dos puentes de la garganta al sur (10v: la entrada desde
la ciudad alta) y, en la orilla del oeste, los cuatro molinos de los campos (se iran algo al sur).

El plano:
- **El cerro** (el castillo de dentro): **la muralla de dentro** por el borde de lo alto, con unas 14 torres; dentro, **el gran
  patio de armas** (jefe 1) tras la puerta del oeste; **el cuerpo principal** (al este, unos 80 x 60, nueve pisos de 8: hasta
  ~370, con contrafuertes, ventanas goticas y azoteas con almenas) alrededor del **claustro con su jardin**; **la gran torre**
  (21 x 21 que se va estrechando, hasta 517: 220 sobre el cerro) en su esquina; **la capilla** al sur del patio; los dos
  sotanos, las mazmorras y calabozos, y debajo, en la roca del cerro, las criptas y las catacumbas (y la puerta de la llave).
- **La muralla de fuera**, al pie del cerro: por el oeste y el sur va por el borde de la garganta (el foso con agua es el
  rio); por el norte, con **el foso seco** delante; con sus torres y la puerta del sur (la de los puentes de la ciudad).
- **La otra orilla, el anejo del oeste** (de x 10405 a 10545 y de z -4290 a -4060): su muralla con **la Gran Puerta** al oeste
  (la de los caminos de fuera), **el foso con agua** alrededor, **el coliseo** (jefe 3) con sus gradas, los cuarteles y la sala
  de guardia, y unas 8 torres.
- **Los puentes**: **el Puente Mayor**, de la puerta del este del anejo al pie del cerro (unos 85 de largo, a 256, con arcos de
  pilas desde el fondo de la garganta; jefe 4), y una **escalinata** a lo Leyndell que sube del pie del cerro a la puerta de la
  muralla de dentro; y **el Puente Cubierto**, arriba, de una torre del anejo a una de la muralla de dentro (a ~300, una galeria
  con su tejado y ventanas).
- Las 38 torres: unas 14 en la muralla de dentro, 6 en la de fuera, 8 en el anejo, 4 en las esquinas del cuerpo principal, la
  gran torre, 3 de las puertas y 2 de los puentes.

Por partes (cada una publicada): **12h1** el terreno (los fosos), las dos murallas con sus torres y puertas, los puentes, el
anejo por fuera y el cuerpo principal y la gran torre por fuera (con sus pisos: nada flotando); **12h2** el cuerpo principal por
dentro (las salas, los pasillos con antorchas, los caracoles, los puentes cubiertos entre torres); **12h3** el coliseo, el anejo
por dentro y el patio de armas; **12h4** los sotanos, las mazmorras, las criptas y catacumbas, los pasadizos secretos y los
atajos; **12h5** lo de cada sala (decoracion, luz, abandonado: polvo, telaranas y lo roto) y los muebles nuevos hechos en
Blender (tronos, aranas, candelabros...).

#### La parte 12h2: el cuerpo principal por dentro (el plano)

- **La sala del trono** (jefe 2): en la mitad norte del claustro (de x 10797 a 10827 y de z -4253 a -4231), de 31 x 23 y de la
  planta 1 (305) a 345: cuarenta de alto, con sus galerias a los lados, los pilares, las ventanas altas al claustro y al ala
  del norte, el estrado del trono al norte y las puertas grandes al sur (del claustro, que queda en la mitad sur con su jardin);
  por fuera, su tejado es la azotea.
- **Las alas** (9 de ancho por dentro): en cada piso, el pasillo de 3 por el lado del claustro (con antorchas en la pared) y
  los cuartos de 5 por el de fuera; las salas grandes ocupan el ancho entero y dos pisos de alto: **el gran salon de
  banquetes** (el ala del norte, plantas 1 y 2), **la biblioteca** (el ala del sur, plantas 3 y 4, con su galeria), **la
  tesoreria** (el ala del este, planta 1, detras de una reja), **la sala de guardia** (el ala del oeste, planta baja, junto a
  la portada), las cocinas (el ala del norte, planta baja), **los dormitorios de los nobles** (plantas 5 a 7) y los cuartos de
  la servidumbre (planta 8).
- **Las escaleras**: de caracol en las cuatro torres de las esquinas y en la gran torre (de la planta baja a lo alto), y la
  escalera grande de la portada a la planta 1 (en el ala del oeste).
- **Los puentes cubiertos entre torres**: de la torre del nordeste del cuerpo a la del nordeste de la muralla de dentro y de la
  del suroeste a la gran torre, arriba.
- Las puertas de los cuartos (de madera herrada), sin muebles todavia (van en la 12h5), y que todo se pueda andar (las
  entradas, con la herramienta).

## Lo que pidio el 4-12-2026: los enemigos de la Ciudad Portuaria (formulario de 60)

**Las 60 respuestas, en [`FORMULARIOS.md`](FORMULARIOS.md)** (el usuario pidio guardar ahi todo lo hablado, para volver a
preguntarlo en cada region: el documento tiene tambien las preguntas de cada region y lo que vale para todas). Lo principal:
el combate como Elden Ring en tercera persona (la camara detras y un poco a un lado) con un apartado de Dark Craft en los
ajustes para cambiar a primera persona; unas 50 armas muy realistas hechas en Blender (katanas, espadas, escudos, mandobles,
hachas, martillos, mazas, lanzas, alabardas, dagas, arcos y ballestas) con ocho efectos (sangre, fuego, escarcha, veneno,
sagrado, almas, aturdir y magia arcana), dos armas o a dos manos; las animaciones perfectas en Blender; seis tipos de
enemigos (soldados huecos, caballeros de armadura pesada, gente del pueblo enloquecida, ballesteros y arqueros, verdugos y
carceleros, perros de guerra), un caballero gigante y minijefes, todo propio del mod (tambien los mensajes de muerte), muy
realista y con proporciones de verdad, voces de ElevenLabs; los cuatro jefes del castillo ahora (un caballero gigante con hacha
en el patio, el rey caido en el trono y dos gladiadores en el coliseo —con imagenes del usuario— y un dragon en el Puente
Mayor), con dos fases y niebla en la entrada; **las casas, cerradas** en toda la region; mas adelante, las barras, los
descansos, mejorar las armas, la gente que no lucha y la musica.

**El orden**: 13a el combate (la camara, el apartado de los ajustes, fijar, rodar, golpes ligeros y fuertes, bloquear y parar,
la postura y el tambaleo, los criticos y las primeras armas); 13b el primer enemigo (el soldado hueco); despues los demas
enemigos, el caballero gigante, los minijefes, los cuatro jefes, el resto de las armas, ponerlos por la region, las casas
cerradas, los barriles, los mensajes y los sonidos de ambiente.


### Los minijefes de la Ciudad Portuaria (5-12-2026)

La respuesta 19 del formulario de los enemigos solo dice «si, hazlos tambien con Blender y animaciones perfectas, igual que
todo»; cuales y donde los decidio Claude (y se lo dijo al usuario: si quiere otros, se cambian). Cuatro, uno por zona de las
que dijo (respuestas 21 y 22), cada uno con su forma de pelear, todos humanos (respuesta 16: nada del mar ni de lo oscuro), de
proporciones de verdad y con el esqueleto del soldado (reciben los criticos):
- **El Segador** (los campos y las aldeas): el cabecilla de los aldeanos enloquecidos; alto y flaco, un saco de arpillera por
  cabeza (los ojos que arden por los agujeros, la boca cosida), un sombrero de paja enorme, la coroza (la capa de paja: se
  mueve como la del caballero) y la guadana; barre a las piernas y al pecho, gira, y engancha con la hoja y tira de ti; hace
  sangrar y llama a los aldeanos de alrededor.
- **El Contramaestre** (el puerto y el astillero): un estibador enorme con un ancla colgada de una cadena (la voltea, la
  estrella contra el suelo, la lanza y la recoge).
- **El Asesino de las Catacumbas** (las mazmorras y las catacumbas): encapuchado, con dos punales envenenados; esquiva, se
  desvanece en lo oscuro y aparece a la espalda.
- **El Obispo Hueco** (la catedral): la mitra, el baculo de oro y la luz sagrada (lanzas de luz, un anillo de luz a sus pies).

Y, como en Elden Ring, al pelear con uno sale abajo su nombre y su barra de vida (la misma de los jefes). Las partes: **13i** el
Segador (13i1 su cuerpo, la guadana y como se mueve; 13i2 su pelea y la barra), **13j** el Contramaestre, **13k** el Asesino y
**13l** el Obispo; despues, los cuatro jefes.
