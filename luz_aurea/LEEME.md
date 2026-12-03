# Luz Áurea

El shader de Dark Craft: los cielos de cada región de las Tierras Veladas (al estilo de Elden Ring), la luz del árbol
áureo, las nubes, la niebla y el agua del mod. Va dentro del jar de Dark Craft y se pone solo la primera vez
(`com.darkcraft.arranque.PorDefecto` lo copia a `shaderpacks/`); funciona con Velo (el motor de shaders de Dark Craft)
y con cualquier Iris u Oculus.

## De dónde sale

Luz Áurea parte de **Photon** (Photon Shaders, de Benjamin Stott, "SixthSurge"; https://github.com/sixthsurge/photon,
versión del 8-11-2026, commit `2a3d502`), cambiado para Dark Craft. Su licencia (`LICENSE`, sin tocar) deja hacer
versiones cambiadas y repartirlas dentro de un modpack, **siempre que no se suban a plataformas que pagan a los
creadores (Modrinth, CurseForge) sin su permiso por escrito ni se cobre por ellas**: Dark Craft se reparte gratis desde
GitHub. Este fichero de licencia tiene que ir en todas las copias.

Photon reconoce a su vez: Emin (Complementary, el método del sesgo de las sombras), DrDesten, Essentuan, Jessie, Sledgehammer
Games, momentsingraphics.de (ruido azul), la NASA SVS (la imagen de la galaxia) y los traductores de sus menús.

## Lo cambiado para Dark Craft

Se apunta aquí cada cambio (fase 2, partes 9l en adelante; ver `CLAUDE.md` y `PLAN.md`).

- 9l: el nombre (Luz Áurea) y el arranque: va dentro del jar y se pone por defecto.
- 9l: `program/d4a_generate_sky_sh.csh` con la mitad de memoria compartida (128 x 9): con 36 KB no cargaba en las tarjetas
  que solo dejan 32 KB.
- 9l: **los cielos de cada región** (`include/velo/cielos.glsl`, nuevo): con los pesos que pasa Velo (`velo_cielo_a/b`),
  ocho estilos (tormenta violeta con luz dorada, áureo, carmesí, noche azul siempre, anochecer violeta eterno, humo rojo y
  negro, verde turbio y el mar) con su color de cielo de día y de noche, su luz de sol y de luna, el sol escondido donde
  siempre es de noche o de ocaso, estrellas de día ahí y el tiempo de las nubes de cada región. Enganchado en
  `sky/atmosphere.glsl` (el color del cielo), `lighting/colors/light_color.glsl` (la luz), `sky/sky.glsl` (el sol),
  `sky/stars.glsl` y `weather/core.glsl`. Sin Velo, el cielo de Photon sin tocar.
- 9l: las nubes a escala de verdad y por encima de todo (`settings.glsl`: `CLOUDS_SCALE` 1, cúmulos a 2.300, altocúmulos a
  4.600, cirros a 9.000): las cimas llegan a ~1.880 y el árbol a ~2.020, así que nunca se está dentro de una nube (se veía
  mal por dentro). `SEA_LEVEL` 64 (el mar de las Tierras Veladas).
- 9l: los bloques de Dark Craft en `block.properties` (los pone `tools/luz_aurea/bloques_shader.py`): hojas y plantas que se
  mecen, fuegos y luces de su color, vidrieras que tiñen la luz, metales, madera, hielo... y la familia nueva 10031: el
  suelo encharcado de la ciénaga, cuya lámina es agua en el paso de lo translúcido (`gbuffers_all_translucent.fsh`) y su
  barro, mojado (`surface/material.glsl`).
- 9l: **la hora del cielo** (con Velo, `Velo.HORA`): la noche azul y el anochecer de Vael ya no se fingen en el color del
  cielo; Velo pone el sol y la luna a su hora (noche con la luna alta; el sol recién puesto) y las sombras con ellos, y aquí
  solo va el color de cada uno (`cielos.glsl`: `brillo_dia`, lo claro del cielo de día de cada estilo, más oscuro y con más
  color en el Páramo y en Fragua).
- 9l: **las nubes no guardan lo de otro sitio tras un salto** (`shaders.properties`: `camera_teleported`, si la cámara se
  mueve más de 32 bloques de un fotograma a otro; `program/d2_clouds_upscaling.fsh` tira entonces lo de antes): al viajar
  de golpe quedaban trozos del cielo del sitio de antes durante mucho rato.
- 9l: **el árbol áureo desde todo el mapa** (`include/velo/arbol.glsl`, nuevo): en el cielo (`sky/sky.glsl`, deferred4) su
  silueta cuando queda más lejos de lo que se dibuja (`image/velo/arbol_lejos.png`, la misma de Dark Craft sin shaders, de
  `ProbarTerreno silueta`; `customTexture.velo_arbol`), su resplandor dorado y los rayos que salen de la copa; y en
  `program/c1_blend_layers.fsh` los rayos de luz que pasan entre lo que lo tapa (de cada píxel hacia la copa: lo que queda
  más lejos que el árbol da luz y lo que queda más cerca hace sombra). Más fuerte de noche.
- 9l: **la niebla en el fondo de cada valle** (`fog/overworld/constants.glsl`: la base de la niebla, `air_fog_base`, es el
  fondo del valle de alrededor que pasa Velo —`velo_datos_a.x`— y no el nivel del mar; las Tierras Veladas van del mar a
  2.000 de alto; `analytic.glsl`, `raymarched.glsl` y `lpv_fog.glsl` la usan): la niebla de los valles **solo por la
  mañana** (`weather/fog.glsl`: por la tarde y de noche, la de mediodía) y la **niebla baja y espesa de la ciénaga** todo
  el día (con su peso, `velo_niebla_cienaga()`).
- 9l: **el remolino del Páramo** (`cielos.glsl`, `velo_remolino`; enganchado en `sky/clouds/coverage_map.glsl` para los
  cúmulos y en `sky/clouds/altocumulus.glsl`): las nubes giran alrededor de lo que hay sobre la cabeza, más cuanto más cerca
  del centro (brazos en espiral), y todo el remolino da vueltas despacio, con el peso del estilo carmesí.
- 9l: **el árbol áureo no da sombra** (`block.properties`: familias nuevas 10110, sus hojas, y 10111, su madera, que pone
  `tools/luz_aurea/bloques_shader.py`; `include/vertex/utility.glsl` las trata como hojas y madera y `program/shadow.vsh` las
  deja fuera del mapa de sombras): con su copa de 900 bloques de radio, el Corazón Áureo quedaba a oscuras a mediodía. Y los
  rayos del árbol, más flojos debajo de la copa.
- 9l: **la tormenta violeta, más fuerte** (el usuario: "no se nota casi nada, es como un cielo normal"): el cielo lavanda y
  violeta (el oro, solo alrededor del sol: `halo_fuerza`), la luz del sol dorada y **las nubes teñidas**
  (`velo_nubes`, en `sky/sky.glsl`: el cuerpo y las sombras de las nubes violeta oscuro y lo que les da el sol —lo que
  reluce más que el cielo de detrás y lo que queda cerca del sol—, dorado; de noche, violeta oscuro), más nubes.
- 9l: **la tormenta violeta, siempre de día** (29-11-2026, 10 preguntas al usuario: "quiero el morado pero de día"): Velo
  pone allí la hora del cielo fija por la mañana (el sol quieto, bajo y dorado al este; también en el mar); el cielo y las
  nubes, del morado que tenía de noche pero claros (`cielos.glsl`; en el mapa del cielo —la luz que da al suelo y los
  reflejos— mucho menos: la luz del suelo, sin morado); algunas estrellas y la luna aunque sea de día (`velo_estrellas_dia`,
  `velo_luna_de_dia`, en `sky/sky.glsl`); la niebla de la mañana, más floja allí (`weather/fog.glsl`); las nubes se
  abren alrededor de la luna de día, con el borde roto (`velo_claro_luna`: si no, casi siempre la tapaban).
- **El cielo cubierto de la tormenta violeta** (29-11-2026 por la noche): la tormenta violeta y el mar, bastante mas oscuros
  y cubiertos del todo (`velo_cubierto`: en `weather/clouds.glsl` las nubes bajas tapan todo el cielo, mas espesas y sin rayos
  de sol entre ellas), las nubes grises oscuras con algo de morado (`nubes_color`, `nubes_oscuro` en `velo_nubes`), el sol
  tapado (solo se nota su luz: las nubes, algo mas claras hacia el), la luz del suelo mas apagada y fria (el sol, mas flojo y
  frio; en el mapa del cielo de `deferred0`, las nubes grises azuladas), la luna y las estrellas de dia **a traves de las
  nubes** (se suman despues de ellas, en `sky/sky.glsl`) y los **relampagos** dentro de las nubes cuando llueve
  (`velo_relampago`: lo decide Dark Craft y lo pasa Velo en `velo_datos_a.w` y `velo_datos_b.xyz`).
  Ajustado en las pruebas: la primera salio casi de noche (y llvmpipe se caia con las nubes tan espesas); el cielo de detras de
  las nubes, cerca del horizonte, mas oscuro y parejo; la niebla de la humedad mucho mas floja y mas gris bajo el cielo
  cubierto (`weather/fog.glsl`); sin arcoiris bajo el cielo cubierto (`weather/rainbow.glsl`); el sol ya no ilumina la niebla
  de lleno ni hace brillar la de su lado (`fog/overworld/analytic.glsl` y `raymarched.glsl`: con el cielo cubierto, la cuarta
  parte de su luz y repartida: la niebla de lejos y del mar salia casi blanca) y la luz del suelo un poco mas clara (`deferred0`).
  La bruma de lejos, ademas, algo mas oscura con el cielo cubierto (gris como el horizonte, no blanca).
  Lo cubierto que esta (`velo_cubierto`) lo pasa Dark Craft ya mezclado (`velo_datos_b.w`): calcularlo en cada pixel de la
  niebla y las nubes (la mezcla de los ocho estilos) hacia caer a llvmpipe en la prueba.
- **La cienaga, el mar, el cielo de los Prados y la tormenta de arena** (30-11-2026, el formulario de 20 preguntas):
  - La cienaga (estilo 6, `include/velo/cielos.glsl`) **bastante mas clara**: el sol con toda su luz (`brillo_sol` de 0,62 a 1)
    y menos verde, el cielo y la noche mas claros; su niebla baja **menos espesa** (`weather/fog.glsl`, de 0,011 a 0,005).
  - **Niebla espesa siempre sobre el mar** (`weather/fog.glsl`: `velo_mar`, el peso del estilo 7, suma niebla baja) y **el mar
    que acaba en la niebla**: lo bajo (el agua, el fondo del mar, las playas) se pierde en la niebla de 1 a 2,5 km
    (`velo_niebla_mar_lejos`, en la niebla del borde de `program/d4_deferred_shading.fsh`, `program/c1_blend_layers.fsh` y
    `program/dh_water.fsh`), asi no se ve la raya del final de la lejania o del mundo; y sobre el mar, **mas oscuro hacia el
    fondo**: el cielo junto al horizonte y por debajo y la niebla del borde con la misma cuenta (`velo_oscuro_horizonte`, en
    `d4_deferred_shading.fsh`), para que el mar perdido en la niebla y el cielo de detras casen.
  - **El cielo de los Prados y de la isla de Carcava, bastante mas oscuro** (solo ahi): lo pasa Dark Craft en `velo_datos_c.x`
    (`velo_oscuro_region`): el cielo un 40 % mas oscuro, las nubes un 38 % y la luz del sol y de la luna un 30 %.
  - **La tormenta de arena del Yermo de Ceniza** (no muy densa; entra poco a poco en unos 200 bloques y viene con rachas): lo
    fuerte que es lo pasa Dark Craft en `velo_datos_c.y` (`velo_arena`); en `weather/fog.glsl` suma niebla de ceniza gris
    parda, casi neutra (algo menos de la quinta parte de la tormenta de arena de Photon: con su color, mas la luz roja del
    Yermo, salia todo naranja) y la niebla se apoya en el suelo bajo la camara (`velo_base_niebla`: el polvo va a ras de las
    dunas, tambien en lo alto).
- **30-11-2026**: `block.properties` al dia con los bloques nuevos: la hiedra de la Prision de Carcava (con lo que cuelga, la
  luz que pasa a traves, familia 10014) y las escaleras y rampas de arena (con el brillo de la arena, 10007). Y
  `tools/luz_aurea/bloques_shader.py` ya no deja lineas en blanco de mas cada vez que se pasa.
- **30-11-2026 (parte 10e)**: **las estrellas fugaces** (`velo_meteoro` en `include/velo/cielos.glsl`: una estela que engorda y
  brilla hacia la cabeza y el resplandor de la cabeza, a la escala del cielo de esa direccion; las suma `include/sky/sky.glsl`
  detras de las nubes y, con el cielo cubierto de los Prados, tambien a traves de ellas): las decide Dark Craft y las pasa Velo
  (`velo_datos_c.zw` y `velo_datos_d`, que ahora se declara aqui). Y **menos lluvia**: `RAIN_OPACITY` de 0,25 a 0,20
  (`settings.glsl`; las texturas de la lluvia del mod, ademas, con la mitad de gotas).
- 30-11-2026 (parte 10g): **la Grieta de Nevermar** (`include/velo/grieta.glsl`, en `program/d4_deferred_shading.fsh`): lo
  que queda hondo dentro de la grieta de las Cumbres (de 150 a 600 bloques por debajo de su borde) se pierde en una bruma
  oscura y azulada, menos lo de cerca de la cámara; el eje de la grieta va escrito en el fichero (sale de
  `ProbarTerreno grieta_eje`).
- 30-11-2026 (parte 10h, el Yermo de Arena): **un estilo de cielo nuevo, el 8** (`include/velo/cielos.glsl`): el del
  desierto, "como el de antes pero con mucha luz, sin pasarse" (el horizonte naranja dorado, el cenit de un azul
  blanquecino, un sol grande que da mucha luz; con su día y su noche); lo que era del humo (el 5) y es del Yermo
  (`velo_datos_e.x`, Velo 2) va a él. **La calima**: de día, en el desierto, la niebla del aire más espesa (lo de lejos se
  pierde en una bruma dorada: `include/weather/fog.glsl`) y lo de lejos tiembla con el calor (`program/final.fsh`: el
  píxel que se lee se mueve uno o dos, más lejos y cerca del horizonte). La tormenta de arena, dorada.
- 1-12-2026 (parte 10j, el Páramo Carmesí): **la Herida**, la grieta de decoración del Páramo (`include/velo/grieta.glsl`):
  como la de Nevermar, lo hondo (de 70 a 240 bloques por debajo de su borde) se pierde en la bruma; su eje, también escrito
  en el fichero (`ProbarTerreno grieta_eje 1`). `velo_grieta` es ahora la de las dos.
- 1-12-2026 (parte 10l): las hojas de luz de los árboles áureos pequeños (`hojas_aureo_velo`, translúcidas) tienen su
  familia, la **10112** (`block.properties`), y relucen (`program/gbuffers_all_translucent.fsh`, después de
  `material_from`): un poco de día y mucho de noche (según la altura del sol). En la build 65 eran vidrio (la 10080) y de
  noche la copa se veía apagada; en la 67, con la luz dorada fuerte (la 10035), de día la copa se quemaba de blanco. En
  los colores de la luz (`lighting/lpv/voxelization.glsl`) dejan pasar la luz, como el vidrio.
- 1-12-2026 (parte 10m): el cielo carmesí del Páramo (`include/velo/cielos.glsl`, estilo 2) más suave y un poco más
  claro: el cielo rojo más apagado, la luz del sol rojiza suave (antes muy roja), sin estrellas y la niebla menos espesa
  (menos humedad). Velo lo deja siempre a mediodía (la hora del estilo 2, que pone Dark Craft).
- 1-12-2026 (parte 10n): **la bruma en lo alto de los muros y de los pilares de la Ciénaga de Morvos**
  (`include/fog/overworld/raymarched.glsl`, en `air_fog_density`): una banda de niebla de Mie de 250 a 330 de alto (la más
  espesa a 292), a jirones (el ruido `noisetex`, que se mueve despacio), con el peso del estilo de la ciénaga (el 6). El
  volumen de la niebla llega más arriba en la ciénaga (`include/fog/overworld/constants.glsl`: `air_fog_volume_top`, 90 más).
  Y con los muros y los pilares, la niebla de la ciénaga más suave (`include/velo/cielos.glsl`, estilo 6: la humedad de
  0,95 a 0,72; con la de antes, el muro a 150 bloques era una sombra).
- 1-12-2026 (parte 10o): **un estilo de cielo nuevo, el 9, "claro"** (`include/velo/cielos.glsl`): el de la Ciudad
  Portuaria y del mar de delante ("cielos despejados, sin nada morado", "como la imagen"): el azul hondo arriba y claro
  junto al mar, cúmulos blancos de buen tiempo (cálido, humedad media y poco viento), el sol blanco y cálido, con su día y su
  noche; el color del cielo, sobre todo el de Photon (`fuerza` 0,55). Lo que era del humo (el 5) y es de la ciudad
  (`velo_datos_e.z`, `velo_puerto()`) va a él. Y **sin niebla** en la ciudad ("limpio hasta el horizonte"): la niebla de Mie
  de la mañana y del día, un 70 % menos, y la de la humedad, un 90 % menos (`include/weather/fog.glsl`); la del mar (la del
  estilo 7) no llega: el mar de delante es de la ciudad.
- 1-12-2026 (parte 10o): **el agua que cae, espuma blanca** (las cascadas de la Ciudad Portuaria, las de la Ciénaga de
  Morvos y cualquier agua que cae): una familia nueva, la **10113** (`block.properties`: el agua del juego con `level` de 8 a
  15; la del agua, la 10001, se queda con la quieta y la que corre de lado, de 0 a 7), que en
  `program/gbuffers_all_translucent.fsh` no pasa por el agua de Photon (con ella cada cascada era una columna de cristal
  azul oscuro) sino por lo translúcido de siempre con su color cambiado: blanca, casi opaca, con hilos que bajan deprisa,
  cada uno a su paso, y alguna veta más gris y transparente (`MATERIAL_CASCADA` en `include/misc/material_masks.glsl`).

- **Parte 10q (1-12-2026)**: `block.properties` (con `tools/luz_aurea/bloques_shader.py`): la ventana de las casas de la ciudad
  baja encendida (`darkcraft:ventana_puerto:encendida=true`) en la familia de la luz naranja (10040) y apagada en la del vidrio
  transparente (10080); las farolas y los faroles de pared, en la de la luz dorada (10036). El script ya quita tambien las
  entradas con estado (`darkcraft:id:prop=valor`) antes de volver a ponerlas.

- **Parte 12e (3-12-2026; el formulario de 60: "nubes gris oscuro de tormenta", "llovizna fina la mitad del rato", "sin
  niebla")**: **el estilo 9, el de la Ciudad Portuaria, ya no es claro**: cubierto del todo (Dark Craft suma lo de la ciudad a
  lo cubierto que pasa en `velo_datos_b.w`), las nubes de un gris oscuro de tormenta sin nada morado (`nubes_color`
  0,40/0,42/0,45 y `nubes_oscuro` 0,78), el sol tapado y la luz del suelo apagada y fria, con su dia y su noche (de noche, casi
  negro, sin estrellas ni luna). La niebla, quitada como antes. La llovizna la pinta Dark Craft (`Tiempo`, con la hora propia
  de la ciudad: `Tormentas.llovizna`) y el programa de la lluvia la dibuja sin mirar `rainStrength`.

- **Parte 12f (3-12-2026; el formulario de 60: "los cielos no cuadran en las zonas", "mal en todas", "los Prados, tarde
  dorada", el resto "míralo tú")**: **cada región con su cielo**. Con Velo 3 (`#if VELO >= 3`, `VELO_3`), el estilo ya no se
  mezcla en el shader: lo pasa Dark Craft ya mezclado con los pesos de alrededor en doce uniforms, `velo_estilo_0` a
  `velo_estilo_11` (`velo_estilo_actual()` en `include/velo/cielos.glsl`; lo que es cada número está allí y en
  `CielosRegion` de Dark Craft; `velo_estilo_11.w` vale 1 si Dark Craft lo ha escrito: si no, el cielo de Photon sin
  cambios). La tabla de los diez estilos queda para un Velo de antes (`#ifndef VELO_3`). El estilo tiene cinco cosas más
  que antes salían de los pesos de los estilos: `tinte_suelo` (cuánto menos se tiñe la luz del suelo con el color del cielo),
  `niebla_manana` (cuánto menos niebla de la mañana: `velo_niebla_manana()`, en `include/weather/fog.glsl`), `remolino` (el
  del Páramo), `mar` (la niebla y el fondo oscuro del mar) y `cienaga` (su niebla baja). La hora del cielo también la mezcla
  Dark Craft (cada región la suya: la tarde dorada de los Prados a 0,20, la mañana de Hondaraíz, Aurelia, Lithar y los
  Brezales, el mediodía de los Ecos, Ferrogrís y el Páramo...; Velo, `HORA_FIJA`). Lo oscuro de `velo_datos_c.x`, ya solo
  en la isla de Cárcava (antes, también los Prados).
  Y de noche con el cielo cubierto (la Ciudad Portuaria, que tiene su día y su noche), lo espeso de las nubes casi tan claro
  como el cielo de detrás (`velo_nubes`): en la build 133 salían manchas negras por todo el cielo de la noche.
