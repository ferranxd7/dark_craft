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
