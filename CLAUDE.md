# Dark Craft — notas permanentes para Claude

Mod de Forge 1.20.1 (Java 17, mappings oficiales; id `darkcraft`, paquete `com.darkcraft`). El usuario habla espanol,
juega en **TLauncher** e instala con `instalar_mods.bat` (baja la ultima release de GitHub). **Nunca compila**: todo se
compila y se prueba en la CI. El repositorio de GitHub es `ferranxd7/dark_craft` (nuevo desde el 28-11-2026; **no renombrarlo**: el
instalador baja de ahi).

## Empezamos de cero (28-11-2026)

El usuario pidio **borrarlo todo y empezar de nuevo, bien y por partes**: fuera el mapa y los mundos, la interfaz, los
personajes, las misiones, los jefes y enemigos, las voces, la musica, las cinematicas y los comandos (tambien de GitHub y
de estas notas). **Lo unico que se guarda son los bloques** (partes 8b a 8k, abajo) y lo hablado de ellos (`PLAN.md`); los
bloques se siguen haciendo.
- Lo que hay ahora en el mod: los bloques (`com.darkcraft.bloques`, `client/bloques`, `tools/bloques`) con su pestana del
  creativo, el mapa (fase 2), la primera obra (la Prision de Carcava con su isla y su puente, fase 3; publicada el
  30-11-2026) y la "sala de maquinas" para jugarlo: Distant Horizons, **Velo** (el motor de shaders del mod: Oculus cambiado,
  `velo/`) y **Saeta** (el motor de dibujo del mod: Embeddium cambiado, `saeta/`) dentro del jar (`ci/dentro`), **Luz Áurea** (el shader del mod, de Photon,
  `luz_aurea/`, dentro del jar y por defecto; desde la parte 9l), el shader Complementary Unbound que baja el instalador
  (`ci/instalador.py`, para quien lo quiera), lo que se pone por defecto la primera vez (`arranque/`, `client/Lejania.java`)
  y la CI; y, desde la parte 13a (4-12-2026), **el combate** (fase 5: la camara de tercera persona, fijar al enemigo, el
  apartado de Dark Craft en los ajustes, el cuerpo del caballero con sus animaciones y los golpes con la espada larga,
  `combate`, `cuerpo`, `client/combate`, `client/cuerpo`; ver "Fase 5" abajo) y, desde la parte 13b1, **los enemigos**
  (`enemigos`, `client/enemigos`; el primero, el soldado hueco, que pelea desde la 13b2 y recibe los golpes criticos desde la 13b3; el segundo, el caballero acorazado, desde la 13c1, que pelea desde la 13c2; el tercero, el aldeano enloquecido, desde la 13d1, que pelea desde la 13d2; y los tiradores, el ballestero y el arquero, desde la 13e1, el arquero dispara desde la 13e2a y el ballestero desde la 13e2b; y el verdugo y el carcelero, desde la 13f1, el verdugo pelea desde la 13f2a y el carcelero desde la 13f2b; y el perro de guerra, desde la 13g1, que muerde desde la 13g2; y el caballero gigante, desde la 13h1, que pelea desde la 13h2; y el primer minijefe, el Segador, desde la 13i1) y **las runas** (la moneda: `runas`,
  `client/runas`).
- El orden nuevo (lo marca el usuario; ver `PLAN.md` y el doc de las fases,
  https://claude.ai/artifact/S8adNGzEdoLzs57mZLNYyP): **fase 1, los bloques que faltan**; **fase 2, el mapa** (un continente
  de 24.000 x 24.000 hecho a mano, un solo mapa: nada de ir de un mundo a otro; 20 regiones; el arbol aureo; solo terreno
  hasta que lo apruebe, y primero un dibujo para aprobarlo); despues estructuras, caballero e interfaz, enemigos y
  combate, jefes, historia (nueva, al estilo Elden Ring), sonido, amigos y final. **Antes de cada fase, 70-80 preguntas**
  (formulario); **cada ~2 horas de trabajo, decirle el porcentaje** (de la fase y del total, con los pesos del doc). Cada
  parte, publicada.

## Reglas del usuario (forma de trabajar)

1. **Por partes y publicadas**: cada parte, cuando su CI pasa, va a `main` con `[publicar]` en el mensaje del commit.
2. Trabajar solo y **avisar en espanol** al publicar (mensaje y capturas reducidas, diciendo que estan reducidas).
3. **Borrar los ficheros temporales que cree Claude; preguntar antes de borrar otros.**
4. **Cero bloques de Minecraft** en lo que se haga: bloques del mod, texturas de **128 x 128** (el usuario lo cambio de 64 a
   128 el 28-11-2026), todas las formas de cada material.
5. Los nombres, en espanol con tildes (y en ingles).
6. **Las entradas, bien hechas** (3-12-2026: "no quiero que lo hagas mal las entradas, es como si fueras y haya un bache y te
   caes"): toda puerta, portada, paso de muralla o porton se cruza andando sin baches, sin huecos y sin caerse (el suelo de
   dentro y el de fuera al mismo nivel o con escalones de uno en uno, nada de agujeros delante ni detras, el hueco libre de
   alto). Se comprueba con una herramienta antes de publicar cada obra (`tools/estructuras/entradas.py`).
7. **Nada levitando** (3-12-2026: "en un juego a este nivel no puede ser asi"): ningun trozo de obra suelto en el aire
   (tejados, chimeneas, ruinas, adornos, casas al borde de un cantil); se comprueba tambien antes de publicar
   (`tools/estructuras/flotantes.py`: tiene que dar 0).
8. **Guardado para mas adelante**: el pasadizo del castillo de la Ciudad Portuaria que baja a las casas de la costa, que se
   abrira con una llave; y los animales, solo por la orilla y el bosque (nunca en el castillo ni en la ciudad).
9. **Los formularios, en `FORMULARIOS.md`** (4-12-2026: "todo lo que estamos hablando lo guardes en un documento de GitHub y
   asi preguntarmelo para cada region"): antes de cada region, su formulario interactivo con las preguntas de alli (lo que ya
   vale para todas no se vuelve a preguntar) y despues, sus respuestas apuntadas alli (una seccion por region y formulario).
   Lo que vale para todas las regiones esta en ese documento (el combate como Elden Ring en tercera persona, las armas muy
   realistas, todo propio del mod, los enemigos en Blender, las casas cerradas...).

## Los bloques (partes 8b a 8k)

Hoy: **560 materiales, 1074 bloques** (con las rampas de la parte 10a, el fondo del mundo, `roca_fondo`, las hojas de la copa del arbol aureo, el suelo encharcado de la cienaga, lo del Yermo de Arena de las partes 10h y 10i, las piedras talladas del Paramo, las hojas de luz de los arboles aureos pequenos, la caliza de los acantilados de la Ciudad Portuaria, los bloques de la ciudad de la parte 10p, los de las casas de la 10q, la piedra labrada y las tallas de la catedral de la 10t y la cuerda, el serrin, la lona y los tablones del astillero de la 10x; y la talla de las casas goticas de la 11c; y las paredes ilusorias y las puertas del atajo de la 12h4; y los muebles del castillo hechos en Blender de la 12h5), con texturas de **128 x 128** desde el 28-11-2026 (antes 64: los pintores se
disenaron a 64 y pintan a `P.N = 128` con la escala `P.E = 2` en lo que es tamano de diseno —hiladas, anchos, radios,
biseles, bandas—, mientras los detalles de un pixel —poros, granos, grietas, filos— se quedan en un pixel y el ruido lleva
una octava mas: el mismo dibujo con el doble de detalle; para volver a 64, `N = 64` en `pintor.py`; el agua del juego se
queda a 64). Todo lo escribe `python3 tools/bloques/bloques.py` (texturas, estados, modelos,
botin, etiquetas, nombres y `CatalogoBloques.java`; no tocar a mano nada de eso). Antes de subir: `python3
tools/bloques/validar.py` (tiene que dar 0 problemas) y, para verlos sin el juego, `tools/bloques/ver_modelo.py`
(`Escena().poner(pos, "darkcraft:<id>", props)` y `.dibujar(png, ...)`: isometrica de los modelos de verdad).
El 28-11-2026 el usuario pidio **300 bloques mas** ("de decoracion y de todo en general"): fueron 327 en tres partes, 8m
(el terreno de cada region, 114), 8n (los arboles nuevos, 91) y 8o (construccion y decoracion con modelo propio, 122);
luego, el mapa.

### Parte 8b: los bloques nuevos, primera tanda (la piedra)

Respuestas 38, 40 y 41 (ver `PLAN.md`: cero bloques de Minecraft, todas las formas, texturas de 64 x 64). Las tandas que vienen
(madera, tejados, tierra y roca del terreno, agua, metal, cristal, adornos...) siguen el mismo camino.
- **Todo sale de `tools/bloques/bloques.py`** (`python3 tools/bloques/bloques.py [--vista carpeta]`): el catalogo
  (`MATERIALES`: id, nombre en espanol e ingles, receta de la textura, formas, sonido —una constante de `SoundType`—,
  color del mapa —de `MapColor`—, dureza, variantes) y lo escribe todo: las texturas (`textures/block/<id>[_2|_3].png`),
  estados (los de escalera y muro iguales que los del juego: lo comprobe contra `stone_brick_stairs` y
  `cobblestone_wall`), modelos de bloque y de objeto, el botin (`loot_tables/blocks`: se suelta a si mismo, la losa doble
  dos), las etiquetas de Minecraft (`walls`, `stairs`, `slabs` de bloques y objetos y `mineable/pickaxe`: asi los muros se
  unen entre si), los nombres (`assets/darkcraft/lang/es_es.json` y `en_us.json`: desde que se empezo de cero solo hay bloques) y
  `bloques/CatalogoBloques.java`. **No tocar a mano nada de eso**: se cambia el script y se vuelve a pasar. `--vista`
  dibuja hojas para revisar sin abrir el juego (un muro de 4 x 4 con las variantes al azar y un cubo en isometrica).
- **Formas**: B bloque entero (`<id>`), E escalera (`<id>_escalera`), L losa (`<id>_losa`), M muro (`<id>_muro`), C columna
  (`RotatedPillarBlock`, textura `_lado` y `_tapa`). **Variantes**: el bloque entero tiene 3 texturas y el estado las
  elige al azar en cada sitio (lista de modelos); la losa doble igual. Para que casen entre si, cada receta recibe dos
  semillas: la de su variante y la comun (`borde`): el ruido y la piedra que cruza el borde de cada hilada (o las semillas
  de cantos cerca del borde) salen de la comun.
- **El pintor** (`tools/bloques/pintor.py`): todo es un campo de luz que al final pasa por una rampa de colores con
  tramado de Bayer (pixel art nitido). La luz siempre de arriba a la izquierda (`relieve` para relieves a escalones,
  `luz_de` para los suaves). Piezas: `sillares` (hiladas, llagas, bisel, desconchones, filos gastados, picado, grietas
  con su labio de luz y ramas, manchas), `ladrillos`, `cantos` (Voronoi sobre el toro), `losas`, `marmol` (vetas de grueso
  parejo con la distancia a la linea del cero), `columna_lado` / `columna_tapa`, `tallado` (arqueria ciega gotica) y las
  capas `musgo`, `escarcha`, `verdin` (en `bloques.py`: `capa` y `capa_bultos`, que pone bultitos, borde de luz y la
  sombra que echan sobre la piedra).
- **Primera tanda** (20 materiales, 68 bloques): sillar de granito, de caliza, de basalto, musgoso, agrietado, escarchado,
  con verdin y de arenisca roja; marmol blanco (vetas grises) y negro (vetas de oro); ladrillo viejo y oscuro; adoquin,
  enlosado, piedra tallada (arcos apuntados con trebol) y mamposteria, todos con escalera, losa y muro; y cuatro columnas
  estriadas (granito, caliza, marmol y basalto).
- **Java**: `bloques/Bloques` registra cada material del catalogo con sus formas (y su objeto) y la pestana del creativo
  "Dark Craft · Bloques"; `Bloques.de(id)`, `ids()`, `formas(material)`, `cuantos()`. Lo registra `DarkCraftMod`
  (`Bloques.registrar(modBus)`).
- Pruebas: servidor, linea `Bloques 8b: ...` (botin, etiquetas y lo que suelta cada uno con un pico); cliente, tramo
  `bloques8b()`: un muestrario en lo alto de un mundo plano (a 250), a mediodia (un modulo por material: muro de
  4 x 4, escaleras, losas, muros; las columnas de pie y tumbadas; suelo de enlosado), capturas `cliente_bq01..05` (de
  cuatro en cuatro) y `bq06..08` de cerca, y la linea `bloques 8b (cliente): ...` (estados y objetos sin modelo y
  texturas que no miden 128 x 128 —64 hasta el 28-11-2026—: tienen que ser 0).

### Parte 8c: los bloques nuevos, segunda tanda (madera, entramados y tejados)

- **Formas nuevas** (`tools/bloques/bloques.py`, estados comprobados contra los del juego: `oak_door`, `oak_trapdoor`,
  `oak_fence`, `oak_fence_gate`): V valla (`_valla`, `FenceBlock`), P cancela (`_cancela`, `FenceGateBlock` con el
  `WoodType` del material), D puerta (`_puerta`, `DoorBlock` + `DoubleHighBlockItem`; texturas `_puerta_abajo` y
  `_puerta_arriba` con ventanuco de rejas transparente —modelos con `render_type` cutout— y su dibujo de objeto en
  `textures/item/<id>_puerta.png`; solo suelta la mitad de abajo) y T trampilla (`_trampilla`, `TrapDoorBlock`). Puertas y
  trampillas suenan con el `BlockSetType` del material. Las vallas van en `fences` y `wooden_fences` (asi se unen), las
  cancelas en `fence_gates`, etc.; la madera se rompe con hacha (`mineable/axe`) y suelta sin herramienta; la piedra
  necesita pico (`Material.pico`).
- **El pintor de la madera** (`tools/bloques/madera.py`): `ruido_estirado` (vetas), `tablones` (tablas de 16 con vetas,
  juntas, testas con clavos, nudos; `agujeros` para la podrida, `cuarteado` para la carbonizada), `viga_lado` /
  `viga_tapa` (veta a lo largo, fendas, aristas; anillos y grietas en la testa), `enlucido` (cal con manchas, grietas,
  chorretones y a veces un desconchado con el ladrillo), `entramado` (vigas de 4 en cada borde —con el bloque de al lado
  hacen una de 8— y la figura: `marco`, `cruz`, `diagonal`, `contra`, `poste`, `travesano`), `pizarra` (hiladas con
  sombra; `escamas`: canto redondo), `barro` (teja arabe: canales y cobijas), `tejamanil`, `puerta` y `trampilla`
  (tablas en vertical con bandas de hierro remachadas, aldaba y ventanuco).
- **Variantes con peso** (`pesos` en el catalogo → `weight` en el estado): el enlucido y los entramados tienen la tercera
  variante (la del ladrillo a la vista) con peso 1 contra 4 y 4.
- **Segunda tanda** (23 materiales, 76 bloques; ya son 43 y 144): siete maderas —negra, roble viejo, gris, de ceniza,
  podrida, carbonizada (sin puerta ni trampilla) y caoba— con bloque, escalera, losa, valla, cancela, puerta y
  trampilla; cuatro vigas (negra, roble, gris, podrida); seis entramados; el enlucido (bloque, escalera, losa, muro); y
  cinco tejados (pizarra, escamas, barro, barro musgoso, tejamanil) con bloque, escalera y losa.
- Pruebas: servidor, la misma linea `Bloques 8b: ...` (ahora tambien vallas, cancelas, puertas y trampillas en sus
  etiquetas y el hacha); cliente, el muestrario lleva tambien la valla con su cancela delante, la puerta en el muro y
  una trampilla en el suelo y otra abierta como postigo; capturas `cliente_bq01..11` (de cuatro en cuatro) y
  `bq12..17` de cerca (musgo, marmol negro, tallada, la puerta de roble, el entramado en aspa y el tejado de escamas).

### Parte 8d: los bloques nuevos, tercera tanda (el terreno)

- **El pintor del terreno** (`tools/bloques/terreno.py`): en el terreno hay muchisimos bloques iguales seguidos, asi que
  nada de formas grandes dentro de un bloque (se veria la cuadricula): detalle de 4-16 pixeles. `tierra` (terrones,
  raices, piedrecitas que nunca cruzan el borde), `tierra_seca` (placas cuarteadas; las de cerca del borde, comunes),
  `barro` (charquitos que brillan), `turba` (fibras), `ceniza` (carbonillas y brasas apagadas), `grava`, `arena` (ondas del
  viento de la semilla comun: siguen de un bloque al otro), `nieve`, `hielo` (con transparencia), `musgo_suelo`,
  `hierba_arriba` (matas y claros, briznas con la punta clara) y `hierba_lado` (la tierra con el fleco de hierba que
  cuelga; el largo del fleco en cada columna es comun a las variantes: casa con el bloque de al lado), `roca` (bultos
  suaves con costuras apenas marcadas y algunas grietas, manchas grandes, estratos, poros), `pizarra_natural` (capas
  finas onduladas) y las plantas con transparencia (`hierba_alta`, `helecho`, `matorral`, `flores`, `hongos`, `juncos`).
- **Formas nuevas**: X planta (`bloques/Planta`, un `BushBlock`: cruz con `render_type` cutout, sin choque, se rompe al
  instante, se mueve un poco en cada sitio; se pone sobre tierra, arena o cualquier cara firme), N capas de nieve
  (`SnowLayerBlock`, ocho alturas con la textura de `nieve`; la de 8 es el bloque entero) y H hielo
  (`HalfTransparentBlock`, translucido y resbaladizo). Los bloques de hierba (`caras`) son `cube_bottom_top`: arriba
  `<variante>_arriba`, el lado `<variante>_lado` y abajo la tierra; sus losas tienen modelo propio (`losa_caras`: el lado
  coge la mitad de ARRIBA de la textura, asi se ve el fleco). **Variantes giradas** (`girar`): cada variante en cuatro
  giros al azar (`y` 0/90/180/270), salvo lo que tiene que seguir de un bloque a otro (arenas, tierra cuarteada, roca).
- **Etiquetas**: `minecraft:dirt` (tierras, turba, musgo y hierbas), `sand` (arenas y ceniza), `snow`, `ice`,
  `mineable/shovel` y `mineable/hoe` (plantas y musgo).
- **Tercera tanda** (37 materiales, 77 bloques; ya son 80 materiales y 221 bloques): tierra, tierra cuarteada, barro,
  turba, ceniza, grava, arena palida, gris y negra, nieve y manto de musgo (bloque y losa), la capa de nieve, el hielo,
  cinco hierbas (palida, verde, marchita, de pantano y nevada; bloque y losa), ocho rocas (gris, oscura, caliza, pizarra,
  arenisca, toba, musgosa y pedregal; bloque, escalera, losa y muro) y once plantas (hierba alta palida, verde y marchita,
  helecho, matorral seco, flores de ceniza, de sangre y de escarcha, hongos rojos y palidos, juncos).
- Pruebas: servidor, la linea `Bloques 8b: ...` (tambien pala y azada); cliente, en el muestrario las plantas en un
  parche de 4 x 3 sobre hierba, las ocho alturas de la nieve y los suelos tambien de suelo delante; capturas
  `cliente_bq01..20` (de cuatro en cuatro) y `bq21..30` de cerca (las de antes y la hierba, la roca, las flores y los hongos,
  mirando hacia abajo).

### Parte 8e: los bloques nuevos, cuarta tanda (los arboles)

Las piezas de los arboles de tres tamanos (8-15, 20-40 y 60-100 bloques, "hechos de piezas", respuestas 27 y 28: ramas de
2 a 14 pixeles, raices y racimos de hojas): los pequenos con troncos y ramas; los grandes con troncos gordos de corteza
redondeados con escaleras, losas y muros, raices de escaleras y ramas gruesas de troncos tumbados. Los arboles en si (sus
generadores) van con el clima y los efectos, despues de los bloques.
- **El pintor de los arboles** (`tools/bloques/arboles.py`). **Variantes que casan por todos los lados aunque lo de
  dentro cambie**: cada textura se pinta dos veces, con lo comun (semilla `borde`) y con lo suyo, y se mezclan con
  `_peso` (0 en los 2 pixeles de fuera, 1 desde 7 hacia dentro); lo que cae cerca de un borde se pinta en las dos y lo de
  la variante solo dentro. Asi `corteza()`: `surcos` (`_Red`: surcos que bajan de arriba abajo con su vaiven comun; los de
  dentro serpentean ademas a su manera en cada variante —un vaiven que vale 0 arriba y abajo— y llevan puentes en
  diagonal, la red de rombos del roble; `_cuerpo`: fondo del surco oscuro, laderas con luz y meseta con vetas), `musgosa`,
  `placas` (pino: celdas de Voronoi estiradas, las semillas de la banda de los bordes comunes), `seca` (madera muerta
  gris con grano y rajas) y `lisa` (fresno palido: lenticelas comunes en los bordes); `hojas()` (el ruido de los huecos
  comun en los bordes; las hojas cuyo centro cae cerca de un borde salen de la semilla comun y las de la variante nunca
  tocan los 2 pixeles de fuera; tres capas de hojas sobre la sombra de dentro, cada racimo con la luz de su ladera;
  `agujas`: ramitas de pino en espina de pez; `nieve`: nieve en las agujas de encima de cada ramita); `testa()` (anillos,
  medula, una grieta y el aro de corteza), `hojarasca()`, `colgante()` (el de en medio se repite de arriba abajo; la
  `punta`, acaba) y `liana()`. La prueba de que casan: los 2 pixeles de cada borde son iguales en todas las variantes.
- **Formas nuevas** (sin sufijo en el id, `SIN_SUFIJO`): R rama, Q ramita y U rama gruesa (`bloques/Rama`, un `PipeBlock`
  de 8, 4 y 12 pixeles como la planta de coro, `GRUESOS`: el nudo del centro y un brazo por cada cara unida —el brazo se
  escribe mirando al norte y se gira, x 270 arriba y x 90 abajo—; los lados del brazo llevan la corteza tumbada
  `rama_<sp>_h` (la escribe la rama de 8 y la usan las tres) para que la veta vaya a lo largo, y la punta del brazo,
  corteza: donde una gruesa se une a una mas fina queda un reborde de corteza; se une a ramas, `minecraft:logs`,
  `minecraft:leaves` y caras firmes; `unida(nivel, pos)` da el estado ya unido), O hojas (`bloques/Hojas`, un
  `LeavesBlock` que no se cae nunca: sin ticks ni cuenta de la distancia; `cube_all` con `cutout_mipped` y tres
  variantes), K racimo de hojas (`bloques/Racimo`: tres modelos de tres o cuatro bultos de hojas de distinto tamano
  —`RACIMOS`—, cada uno en cuatro giros, con la textura de sus hojas: para las puntas de las ramas y el borde de las copas,
  que asi no se ven cuadradas), G lo que cuelga (`bloques/Colgante`: cruz sin choque que se sostiene de lo de arriba —cara
  firme, hojas, troncos u otro igual— y se cae si se lo quitan; `punta` = el de abajo del todo, con su textura `_punta`),
  Y liana (`VineBlock` sin ticks al azar —no crece sola—, el modelo de la enredadera sin tinte) y A alfombra (hojarasca:
  `CarpetBlock` con `noOcclusion` —si no, tapaba la cara de arriba del suelo y por los huecos se veia el vacio—, cuatro
  giros). **Los troncos** son columnas (`C`) con `lado_de`: por los lados las variantes de su corteza (un modelo por
  variante, girados al azar de pie) y la testa `tronco_<sp>_tapa` arriba y abajo.
- **Cuarta tanda** (52 materiales, 70 bloques; ya son 132 materiales y 291 bloques): seis especies —roble, fresno palido
  (`ceniza`), madera muerta (`muerto`, sin hojas), cipres musgoso (`pantano`, con musgo en la corteza), sanguino (`sangre`)
  y pino negro (`pino`)— con su corteza (bloque, escalera, losa y muro), su tronco y sus ramas (ramita, rama y rama
  gruesa); hojas y racimos de roble, de roble otonal, de fresno, de cipres, de sanguino, de pino y de pino nevado; musgo
  colgante y barba de viejo; liana y liana seca; hojarasca de roble, de fresno, de sanguino y pinocha.
- **Etiquetas**: `minecraft:logs` (troncos, cortezas enteras y ramas), `leaves` (hojas y racimos), `climbable` (lianas;
  solo de bloques) y `mineable/axe` / `hoe`.
- **Ver bloques sin abrir el juego** (`tools/bloques/ver_modelo.py`): un dibujante por software de los modelos de bloque
  (lee los estados —`variants` y `multipart`—, los modelos con sus padres —los de Minecraft del `client-extra.jar`, solo
  para dibujar—, los giros x / y de los estados, el giro de los elementos y de las texturas en cada cara, transparencia
  y z-buffer): `Escena().poner(pos, "darkcraft:<id>", {propiedades})` y `dibujar(png)` en isometrica desde el sureste. Con
  el se revisaron las ramas (la veta, los rebordes entre gruesos) y los racimos.
- Pruebas: servidor, la linea `Bloques 8b: ...` de siempre; cliente, en el muestrario las ramas (de pie, un codo y brazos),
  un monton de hojas, racimos, lo que cuelga de una viga, la liana por un muro y la hojarasca sobre tierra, y despues
  **seis arboles de muestra** hechos a mano sobre un prado (`arbolesMuestra`: roble con liana y hojarasca, fresno, pino
  nevado arriba con racimos en las puntas y pinocha, cipres de tronco 2 x 2 con raices de escaleras, ramas, copa ancha y
  musgo y barba que cuelgan, sanguino y uno muerto de ramas de tres gruesos; los redondos con ramas gruesa-rama-ramita y
  racimos en el borde de la copa); capturas `cliente_bq01..33` (grupos), `bq34..49` de cerca (tambien el tronco, la corteza
  del cipres, la rama, las hojas, el musgo y la liana) y `bq50..53` los arboles (tres vistas y una desde abajo del cipres)
  (desde la 8f los numeros cambian: ver la 8f).

### Parte 8f: los bloques nuevos, quinta tanda (el metal y el vidrio)

- **El pintor del metal y del vidrio** (`tools/bloques/metal.py`): `planchas()` (cuadricula fija de planchas con la junta
  en la fila y la columna 0: todo borde de bloque es una junta, asi las variantes no tienen que casar; bisel, remaches en
  las esquinas y en medio de los lados largos, abolladuras de martillo, rayas y un brillo en diagonal), `oxido()` (la
  mascara del oxido o del verdin: manchas, las juntas y chorretones que bajan de los remaches), `labrado()` (oro labrado:
  marco, cuadrifolio con su boton, hojitas en las esquinas, fondo punteado), `barrotes()` (tres barras redondas en las
  columnas 8-15, 28-35 y 48-55 —las de los barrotes del juego escaladas— y dos travesanos con remaches; `forjada`:
  volutas; con oxido: comidos), `cadena()` (en el plano de las columnas 0-11 los eslabones de frente y en el de las 12-23
  los de canto, alternando: el modelo de la cadena del juego usa esas columnas) y `cadena_objeto()` (su dibujo para el
  inventario, `textures/item/<id>.png`), `vidrio()` (`viejo`: verdoso, ondas y burbujas; `sucio`: mugre y grietas;
  `emplomado`: rombos de plomo de 32 x 32) y `vidriera()` (un cuadrifolio de plomo por bloque, cuartos de circulo en las
  esquinas que con los bloques de al lado hacen otro circulo, media linea de plomo en cada borde, piezas de colores de
  tres rampas: principal, acento y claro).
- **Formas nuevas**: W vidrio (`GlassBlock`, `cube_all` translucido; entre dos iguales no se dibuja la cara de en medio),
  J su panel (`<id>_panel`, un `IronBarsBlock` con los modelos `template_glass_pane_*` del juego y el canto
  `<id>_borde`), I reja (`IronBarsBlock` con los modelos `iron_bars_*` del juego y nuestra textura en `bars` y `edge`) y Z
  cadena (`ChainBlock` con el modelo `chain` del juego). Los metales son bloque, escalera, losa y muro (con pico).
- **Quinta tanda** (20 materiales, 46 bloques; ya son 152 materiales y 337 bloques): planchas de hierro negro (id
  `planchas_hierro`: en la 8f `hierro_negro` chocaba con un bloque del mod de antes
  y el juego no arrancaba —"One of more entry values did not copy to the correct id"—; desde entonces `bloques.py` mira
  antes de escribir nada que ningun id del catalogo lo use otra cosa del mod, `choques()`), hierro remachado,
  hierro oxidado, oro gastado, oro labrado y bronce con verdin; barrotes de hierro negro, reja forjada y barrotes
  oxidados; cadenas de hierro negro, dorada y oxidada; vidrio viejo, sucio y emplomado y vidrieras roja, azul, ambar,
  verde y violeta (bloque y panel).
- Pruebas: servidor, la linea `Bloques 8b: ...` de siempre; cliente, en el muestrario el vidrio (muro de 4 x 3 y dos
  filas de paneles unidos delante), las rejas (4 x 2 unidas y un poste suelto) y las cadenas (dos colgando de una viga y
  una tendida entre dos postes); capturas `cliente_bq01..38` (grupos), `bq39..57` de cerca (tambien el oro labrado, los
  barrotes y la vidriera roja) y `bq58..61` los arboles (desde la 8g los numeros cambian: ver la 8g).

### Parte 8g: los bloques nuevos, sexta tanda (las luces y el fuego propio)

Respuestas 35 y 70 del plan: fuegos de seis colores (azul de almas, verde de veneno, morado arcano, rojo de sangre, dorado
sagrado, blanco de escarcha) mas el natural, "mas realista (llamas suaves con resplandor)"; la luz no tiene color: el color va
en la llama, las chispas y el resplandor; nunca las particulas de Minecraft.
- **El pintor del fuego** (`tools/bloques/fuego.py`): `llamas()` (32 fotogramas de `N` x `N` que se repiten sin salto: el
  ruido se repite de arriba abajo y sube un numero entero de vueltas en toda la animacion, cada lengua parpadea un numero
  entero de veces; un cuerpo de fuego abajo con su borde que ondea, tres lenguas grandes y tres pequenas que ondean,
  erosion con ruido y chispas que suben), `llamita()` (la llama sola de las velas, faroles y antorchas: una gota con la
  punta que oscila, 16 fotogramas), `brasas()` (carbones con grietas que brillan del color del fuego), `cera()`, `palo()`
  y `trapo()` (la antorcha), y los dibujos de las particulas (`sprite_llama`, `sprite_chispa`, `sprite_humo`, 16 x 16).
  **Texturas animadas**: `bloques.py` apunta en `ANIM` las que son tiras de fotogramas y escribe su `.png.mcmeta`
  (`frametime` 1 el fuego, 2 las llamitas); **texturas sueltas** (`sueltas()`: las que comparten varios bloques y las de
  `textures/particle`) y `particulas_json()` (los `particles/<nombre>.json`).
- **Las particulas propias** (`bloques/Fuegos`: el registro de `llama_<color>` y `chispa_<color>` de los siete colores y
  `humo`; `color(id)` saca el color del id —lo que va tras el ultimo "_"— y `avivar(...)` es lo que sale de un fuego en un
  tick: llamas, alguna chispa, humo y, de vez en cuando, el chisporroteo del fuego del juego, flojo) y en el cliente
  `client/bloques/ParticulasFuego` (la llama sube, se encoge y se apaga a plena luz; la chispa sube deprisa y parpadea; el
  humo crece y se deshace).
- **Formas nuevas** (letras minusculas, sin sufijo): f fuego (`bloques/Fuego`: en el suelo sobre una cara firme, no se
  extiende ni se apaga, quema 1,5 a quien lo pisa sin el fuego de Minecraft encima; el modelo `template_fire_floor` del juego
  con dos animaciones al azar), s brasero (`Brasero`: cuatro patas, el cuenco de hierro negro, las brasas y cuatro planos de
  fuego inclinados), v velas (`Vela`: de una a cuatro como las del juego, propiedad `velas`, 3 de luz cada una), c
  candelabro de pie (tres velas, los brazos de lado a lado de quien lo pone), p aplique de pared (`Candelabro.PARED`: mira
  hacia donde sale de la pared), a arana (`Arana`: ocho velas y sus cadenas; cuelga de un techo o de una cadena), l farol
  (`LanternBlock` con modelo propio: de pie y colgado) y t antorcha (`Antorcha` y `Antorcha.Pared`, con el objeto de las
  antorchas del juego, `StandingAndWallBlockItem`; la de pared, `<id>_pared`, no tiene objeto propio y suelta la antorcha).
  Las llamas de velas, candelabros, faroles y antorchas van en el modelo (dos planos con la `llamita` animada) y los
  modelos se escriben caja a caja (`_caja`, `_llama`, `_vela`, `VELAS`). La pestana del creativo no pone dos veces el
  mismo objeto.
- **Sexta tanda** (27 materiales, 29 bloques; ya son 179 materiales y 366 bloques): el fuego de los siete colores
  (`fuego`, `fuego_almas`, `_veneno`, `_arcano`, `_sangre`, `_sagrado`, `_escarcha`), sus braseros, velas blancas, negras y
  rojas, candelabro de hierro y dorado, aplique de hierro y dorado, arana de hierro y dorada, farol y farol de almas,
  antorcha y antorcha de almas.
- **Los nombres en espanol llevan sus tildes** (Mármol, Adoquín, Mampostería, ciprés, fresno pálido, otoñal, Araña...).
- Pruebas: servidor, la linea `Bloques 8b: ...` de siempre (la antorcha de pared tambien: su botin es la antorcha); cliente,
  en el muestrario `luces(...)` pone cada luz donde se ve (el fuego en el suelo, las velas de una a cuatro, los apliques y la
  antorcha de pared en un muro, las aranas y el farol colgados de una viga, una arana de una cadena); capturas
  `cliente_bq01..45` (grupos), `bq46..67` de cerca (tambien el brasero de almas, el candelabro y el farol), `bq68..72` las
  luces de noche y `bq73..76` los arboles (desde la 8h los numeros cambian: ver la 8h).

### Parte 8h: los bloques nuevos, septima tanda (los muebles)

Respuestas 40, 42 y 47 del plan: "muebles con modelo propio", "todo amueblado". Solo decorado (los contenedores, con su
pantalla, van aparte).
- **El pintor de los muebles** (`tools/bloques/muebles.py`): `libros()` (el lado de una estanteria: baldas y costados de
  madera y dos filas de lomos de colores apagados con bandas doradas y algun titulo, alguno inclinado; `vacia`: pocos libros,
  polvo y telaranas; `polvo`: todo polvoriento), `barril_lado()` / `barril_tapa()` (duelas y aros de hierro; la tapa en un
  circulo), `caja()` (marco, riostra en diagonal, esquinas de hierro), `paja()`, `lino()`, `alacena()` (marco, dos puertas
  de cuarterones, bisagras y tiradores) y `libro_tapa()` / `libro_hojas()`. `sueltas_muebles()`: las tres estanterias de
  cada madera, los frentes de las alacenas y lo demas.
- **Formas nuevas** (minusculas, sin sufijo; modelos caja a caja con las tablas de la parte 8c): m mesa, h silla, b banco,
  k taburete, o alacena (`orientable` con su frente), e estanteria (`cube_column` con tres variantes de libros), j jergon
  de paja, i pila de libros (`bloques/Pila`, de una a cuatro como las velas, propiedad `cuantos`) y r atril (con un libro
  abierto). `bloques/Mueble`: la forma de cada uno (`Mueble.forma`) y, si mira a un lado (silla, banco, alacena, jergon,
  atril), mira a quien lo pone; las formas se escriben mirando al norte y se giran como el modelo (`Mueble.girar`). Los
  barriles son columnas (`C`, tumbados tambien) y las cajas bloques.
- **Septima tanda** (27 materiales, 27 bloques; ya son 206 materiales y 393 bloques): mesa, silla, banco, taburete, alacena
  y estanteria de roble viejo, madera negra y caoba; estanteria medio vacia y polvorienta, barril y barril viejo, caja de
  madera y caja vieja, jergon de paja, pila de libros y atril.
- Pruebas: servidor, la linea `Bloques 8b: ...` de siempre; cliente, en el muestrario los muebles tres veces (dos mirando al
  norte y uno al este), las estanterias en un muro y las pilas de una a cuatro; capturas `cliente_bq01..52` (grupos),
  `bq53..77` de cerca (tambien la silla, la estanteria y los libros), `bq78..82` las luces de noche y `bq83..86` los arboles
  (desde la 8i los numeros cambian: ver la 8i).

### Parte 8i: los bloques nuevos, octava tanda (la decoracion)

Respuesta 40 del plan ("estandartes y tapices, estatuas, gargolas, ataudes, huesos y calaveras").
- **El pintor de la decoracion** (`tools/bloques/decoracion.py`): `estandarte()` (un pano de dos bloques de alto —devuelve la
  mitad de arriba y la de abajo—: campo con pliegues, cenefa, emblema —corona, ojo, llama, calavera— y cola de golondrina;
  `roto`: desgarrado), `tapiz()` (damasco que se repite), `alfombra()` (rombos con ribetes que se repiten), `hueso()`,
  `calavera_cara()`, `telarana()` y `lapida()` (cruz grabada, lineas de letras y liquen). `sueltas_decoracion()`.
- **Formas nuevas** (sin sufijo; `DECORACION`): d estandarte (cuelga de una barra en lo alto del bloque y el pano baja hasta
  el bloque de debajo —el modelo llega a y -16—; se cuelga de la pared contra la que se pone), g tapiz (un panel contra la
  pared que con los de al lado hace un tapiz grande), n calavera, q monton de huesos, u telarana (`WebBlock`: frena como la
  del juego), w lapida, x cruz de piedra, y ataud (de pie, dos bloques de alto de modelo), z gargola (agazapada, alas y ojos
  rojos), S busto de marmol y F jaula colgante (con una calavera dentro; cuelga como la arana). Las alfombras son la forma A
  de la hojarasca (con textura opaca). `Mueble` tiene ademas `pared` (estandartes y tapices: miran hacia fuera de la pared
  contra la que se ponen y se caen si se la quitan); `Arana` acepta otra forma (la jaula).
- **Octava tanda** (21 materiales, 21 bloques; ya son 227 materiales y 414 bloques): estandartes de Valdrenn, de la Sombra (nombres del mod de antes: cambiarlos si la historia nueva es otra),
  de las almas, del hueso y desgarrado; tapices carmesi, verde, azul y negro; alfombras roja, azul y raida; calavera, monton
  de huesos, telarana, lapida, cruz de piedra, ataud, gargola de piedra (`gargola_piedra`),
  busto de marmol y jaula colgante.
- **Revisar sin el juego** (`tools/bloques/validar.py`): cada estado con sus modelos, cada modelo con sus texturas (todas
  definidas, de `P.N` de ancho y fotogramas de `P.N`), elementos en rango y con angulos validos y el botin de cada bloque.
- Pruebas: servidor, la linea `Bloques 8b: ...` de siempre; cliente, en el muestrario los estandartes y tapices colgados de
  un muro, la jaula de una viga y lo demas dos veces; capturas `cliente_bq01..57` (grupos), `bq58..85` de cerca (tambien el
  estandarte de Valdrenn, la gargola y el ataud), `bq86..90` las luces de noche y `bq91..94` los arboles (y desde la 8j,
  `bq95` el estanque y `bq96` dentro del agua).

### Parte 8j: el agua propia

Respuesta 39 del plan ("agua propia: color por region, mas oscura, espuma"). **El agua sigue siendo el agua del juego** (asi
se puede anegar cualquier bloque —escaleras, losas, vallas: el `waterlogged` del juego solo vale con su agua—, nadar,
ahogarse siguen igual), **pero se ve la del mod**: `tools/bloques/agua.py` escribe en
`assets/minecraft/textures` sus texturas (`bloques.py` → `agua()`): `water_still` (32 fotogramas de 64 x 64: ondas que se
cruzan como causticas —lineas claras donde la suma de ondas vale lo mismo— y brillos de espuma que van y vienen; las ondas
avanzan un numero entero de vueltas en la animacion), `water_flow` (32 fotogramas de 128 x 128: vetas que bajan 4 pixeles
por fotograma y chorros de espuma; el juego usa la mitad, como su textura de 32 para la de 16), `water_overlay`,
`misc/underwater` (las manchas de luz bajo el agua) y los dibujos de las particulas del agua (`bubble`, `bubble_pop_0..4`,
`splash_0..3`, `drip_hang/fall/land`, 16 x 16). En gris y mas oscura que la del juego: **el bioma la tine** (cada bioma del mapa
nuevo tendra su color de agua; oscuros, como `0x2f4f6e` o `0x2a3f55`).
- Pruebas: cliente, un estanque de 3 de hondo con borde de sillar y una cascada que cae de una columna (junto a los
  arboles de muestra), capturas `cliente_bq95_agua` y `bq96_agua_dentro`.

### Parte 8k: los bloques nuevos, novena tanda (lo vivo y lo que se rompe)

Respuestas 26 y 31 del plan. Pinta `tools/bloques/vivos.py`; ya no quedan letras para las formas, asi que estas son cifras
(`VIVOS` en `bloques.py`, `escribir_vivo`, `sueltas_vivos`, `botin_rompibles`):
- `1` **raices vivas** (`raices_vivas`, cubo animado: raices como tubos con luz y sombra sobre tierra que se retuercen
  despacio, 16 fotogramas), `3` **carne viva** (`carne`, celdas que laten, 16 fotogramas) y, con la forma `G` de lo que
  cuelga, `raices_colgantes`.
- `2` **pared con ojos** (`pared_ojos`: sillar oscuro y encima, en otro elemento del mismo tamano con `forge_data` a plena
  luz, los ojos —miran a un lado, al centro, al otro y parpadean, 32 fotogramas—; luz 4), `5` **roca con vetas de cristal**
  (`roca_cristal`, roca oscura y vetas violetas que brillan; luz 6) y `6` **piedra sangrante** (`piedra_sangrante`: sillar
  gris con regueros de sangre solo en los lados; la clase `Sangrante` suelta gotas —particula `gota_sangre` de `Fuegos`, en
  el cliente `ParticulasFuego.Gota`: cuelga, engorda, cae y se deshace en el suelo— por el borde de abajo de sus caras
  libres y por debajo).
- `4` **racimos de cristal** `cristal_azul/violeta/rojo/blanco`: `AmethystClusterBlock` del juego (crecen hacia la cara en
  que se ponen: estado `facing` girado como el de la amatista; luz 10); el modelo son seis planos en cruz a plena luz que
  ensenan cada uno un trozo del dibujo sin estirarlo (todo el alto; de ancho, `ancho * 16 / alto`), y el dibujo son
  prismas con tres caras, punta, filo y borde oscuro (el objeto es el dibujo entero).
- `7` **charco de sangre** (`charco_sangre`: `CarpetBlock` sin choque, `cutout`, mancha irregular con gotas sueltas y un
  brillo que se mueve, 8 fotogramas).
- `8` **lo que se rompe**: `jarron`, `jarron_grande` (anfora con asas) y `urna_huesos`, clase `Rompible`: se rompen al
  instante, de un golpe de arma (`Rompible.golpe(sp)`: **el combate nuevo lo tiene que llamar** en cada golpe —en aventura no
  llega el clic de romper bloques—; el combate de antes se borro) o de cualquier proyectil (`onProjectileHit`), y sueltan su botin propio (`botin_rompibles`):
  60 nada, 25 de 1 a 4 flechas y 12 de 1 a 2 huesos (la urna, 40); nunca a si mismos. **Son objetos del juego
  de momento** (los del mod de antes se borraron): cuando el mod tenga los suyos, van ahi.
- Herramientas: `ver_modelo.py` ahora deja ganar, a igual hondura, lo que se dibuja despues (los dibujos de encima de un
  modelo, como en el juego).
- Pruebas: servidor, la linea `Bloques 8b` cuenta los rompibles (40 roturas de cada uno: ninguna los suelta a ellos
  mismos; `con botin` es al azar); cliente, el muestrario los pone (cristales en el suelo, en un muro y colgando; charcos
  en el suelo; jarrones en fila y sobre un pedestal) y hay cinco capturas de cerca mas (`raices_vivas`, `pared_ojos`,
  `cristal_violeta`, `piedra_sangrante`, `jarron_grande`).


### Parte 8l (fase 1): lo que faltaba

Los contenedores y lo que quedaba de la respuesta 40-41. Pinta `tools/bloques/obras.py`; formas con simbolos (`OBRAS` en
`bloques.py`, `escribir_obra`, `sueltas_obras`):
- `#` **arcones** (`arcon_roble`, `arcon_hierro`, `arcon_oro` = "del tesoro"): `Arcon` (un `BaseEntityBlock` que mira a
  quien lo pone, propiedades `abierto` y `brilla`) con `ArconEntidad` (`RandomizableContainerBlockEntity` de 27 casillas:
  las estructuras le pondran su tabla de botin; lleva la cuenta de quien lo tiene abierto como el barril del juego: con
  alguien dentro la tapa se levanta —modelo `<id>_abierto`, la tapa girada 45 en x sobre la bisagra de atras— y suena) y
  `Contenedores` (el tipo de entidad `darkcraft:arcon` y el menu `darkcraft:arcon`: un `ChestMenu` de tres filas con tipo
  propio). En el cliente, `client/bloques/PantallaArcon` (registrada en `ClienteBloques`): la pantalla del mod,
  `textures/gui/arcon.png` (piedra oscura, marco de hierro con filo de oro, casillas hundidas, una cenefa donde iria
  "Inventario", que no se escribe; el titulo en color pergamino). Los de `brilla` (botin sin abrir) sueltan chispas doradas
  (`chispa_sagrado`) hasta que alguien los abre. Al romperlos sueltan lo de dentro.
- `!` **escaleras de mano** (de roble, de hierro y de cuerda): `LadderBlock` del juego con el modelo `block/ladder`, en
  `climbable`.
- `+` **puertas especiales** (`puerta_reja`, la reja que se abre, y `porton_hierro`): `DoorBlock` con `Obras.HIERRO_A_MANO`
  (un `BlockSetType` propio: se abren a mano y suenan a hierro); texturas `<id>_abajo` y `<id>_arriba` y el dibujo de objeto.
- `&` **estatuas** (`estatua_caballero` de caliza, `estatua_orante` de marmol, `estatua_doliente` de basalto): `Mueble`
  con modelos caja a caja de dos bloques de alto (pedestal y figura; las cabezas inclinadas, giro de 22,5) y su piedra lisa
  (`estatua_caliza/_marmol/_basalto`).
- `^` **arco** apuntado y `=` **cornisa** (sufijos `_arco` y `_cornisa`) en seis piedras (`PIEDRAS_ARCO`: sillar gris,
  palido, oscuro y rojo, marmol blanco y negro): `Mueble` que mira a quien lo pone; el arco son 16 columnas de un pixel
  que bajan hasta dos arcos de radio 12 (hueco de todo el ancho, punta a 11,3) y la banda de arriba; la cornisa, siete
  escalones de 2 en curva de S (de 4 a 16 de vuelo) y el remate. Modelo y forma (`Obras.arco()`, `Obras.cornisa()`) salen
  de las mismas cuentas (`altura_arco` / `fondo_cornisa` en Python, `alturaArco` / `fondoCornisa` en Java).
- Pruebas: cliente, en el muestrario los arcones (cerrado, abierto y uno que brilla), las escaleras y puertas en un muro, la
  estatua delante, y en las piedras el arco en un hueco del muro y la cornisa delante de la hilada de arriba; capturas de
  cerca de cada cosa nueva. **La prueba del cliente vuela siempre** (`ClientCiTest.onTick`): en creativo, al tocar el
  suelo se deja de volar y en el siguiente salto al muestrario el jugador se caia (las capturas de los grupos salian
  vacias). Y **el plan se para mientras el servidor monta el muestrario** (`esperaServidor`: tarda unos segundos y las
  primeras capturas salian sin nada).
- **Las uv, siempre dentro de 0..16**: una cara sin `uv` coge la del juego (`uv_auto`, la de `BlockElement.uvsByFace`),
  que en lo que sale del bloque (las figuras de las estatuas, el respaldo de las sillas, el ataud, las mechas, las puntas de
  la barra de los estandartes) cae fuera del dibujo y coge trozos de otras texturas del atlas: las estatuas se veian rojas
  y negras. `j()` pasa cada modelo por `uv_dentro` (le pone una uv metida en 0..16 sin estirarla) y `validar.py` lo mira.

### Parte 8m: el terreno de cada region (300 bloques mas, 1 de 3)

Lo que pide el terreno de las 20 regiones del mapa (`tools/mapa/continente.py`). Pinta `tools/bloques/regiones.py`
(`_repartir`: los puntos de cerca del borde, de la semilla comun; los de dentro, de la variante):
- **Hierbas** (bloque y losa; `HIERBA(..., abajo=)` y `t_hierba(..., motas=)`: florecillas o liquen sueltos): dorada
  (altiplano), carmesi (paramo, sobre tierra roja), de penumbra (Vael, sobre tierra umbria), de brezal (con brezo), de la
  tundra (sobre tierra helada, con liquen) y salina (costa, sobre arena blanca).
- **Suelos** (bloque y losa): tierra roja, arcilla ocre, arena blanca (con trocitos de concha) y roja, lodo (con burbujas),
  ceniza volcanica, nieve dura (surcos del viento que siguen de un bloque al otro), tierra helada (cristalitos) y tierra
  umbria (hilos de hongo); y la **capa de ceniza** (forma N con la textura de la ceniza; sin ticks al azar: no se derrite).
- **Rocas** (bloque, escalera, losa y muro): roca marina (sal y bellotas de mar), tres **estratos** (rojo, ocre y crema:
  `estratos()`, capas de la semilla comun con su canto de luz, laminas y estratificacion cruzada que da una vuelta entera de
  lado a lado; el generador del terreno los apilara por alturas para las paredes de las gargantas), escoria volcanica,
  obsidiana (facetas, ondas de fractura, rayas de brillo), roca ferrosa (chorretones de oxido), helada, blanca (pedernal),
  carmesi, umbria (brillos de roca mojada), con liquenes (rosetas de tres colores) y hielo de glaciar (opaco).
- **Lava enfriada** (`roca_lava`, forma `5` como la roca de cristal, ahora con `base_tex` / `vetas_tex`: la costra de placas
  y, a plena luz, las grietas encendidas; luz 9). **Menas** (`t_mena(roca, tipo)`: se pinta la roca con el borde de esa
  roca, asi casan con ella): veta de hierro (en la ferrosa), de oro y de carbon (en la gris).
- **Plantas** (X): hierba alta dorada, carmesi y de penumbra, hierba de la costa, brezo, aulaga, espino en flor, arbusto de
  la tundra, trebol, flores de prado, doradas y de luna (relucen), espigas, cardo, eneas, helecho de penumbra y hongos
  luminosos (relucen), carmesi y de cienaga. **Lo que reluce**: `luz` en el catalogo (va a `CatalogoBloques.Material.luz`
  y a `Bloques.luz(...)`) y `brilla` (el modelo de cruz suyo, `cruz()`, con los planos a plena luz).
- **Forma nueva `~`, lo que flota en el agua**: nenufares, nenufares en flor y lenteja de agua (`WaterlilyBlock` del juego con
  `PlaceOnWaterBlockItem`; una lamina a 0,25 de alto, girada al azar).
- **Lo que cuelga** (G): carambanos y estalactitas (`conos()`: el de en medio y la punta con las mismas columnas) y raices
  luminosas. **Cristales**: ambar y verde.
- Pruebas: cliente, en el muestrario un estanque con lo que flota; capturas de cerca de lo nuevo y, de noche, la lava, los
  hongos, las flores y las raices que relucen. **Arreglado**: el muestrario escondia el GUI y `enPrimeraPersona` lo volvia a
  sacar (las capturas salian con la barra y la mano desde la 8l).

### Parte 8n: los arboles nuevos (300 bloques mas, 2 de 3)

Las piezas de seis especies mas (como las de la 8e) y las setas gigantes. Pinta `tools/bloques/especies.py`; `arboles.hojas`
tiene ahora `ancho` (hojas estrechas o redondas) y `chispas` (puntitos claros), y `t_corteza` / `CORTEZA` tienen `vena` (las
venas que relucen en trozos de los surcos, `especies.vena`) y `chispas` (cuarzo); `CORTEZA`, `TRONCO` y `RAMA` aceptan el
sonido, la herramienta y la dureza (las de piedra) y `TRONCO` una `tapa` propia.
- **Sauce** (Riberas de Sauceluto): corteza de surcos, tronco, ramita, rama y rama gruesa, hojas estrechas, racimo, **ramas
  lloronas** (`lloros_sauce`, forma G: `lloron()`, ramitas con hojas que cuelgan; las del de en medio siguen de arriba
  abajo), hojarasca y madera de sauce (con todas sus formas).
- **Alamo dorado** (Altiplano de Orvanne): corteza blanca lisa con ojos negros, hoja redonda de oro, hojarasca dorada y
  madera de alamo.
- **Penumbra** (Vael): corteza de placas negras con venas violetas, hojas de anochecer con chispas, hojarasca y madera de
  penumbra.
- **Petrificado** (Lithar): corteza de piedra con cuarzo, tronco con la testa de agata y un hueco con cristales
  (`testa_petrificada()`), ramas de piedra (con pico) y la **madera petrificada pulida** (`agata()`, con todas sus formas).
- **Aureo** (el arbol aureo): corteza clara con venas de oro, hojas y racimos de oro que dan luz 6, hojarasca aurea. Los
  ids de cada especie son `corteza_<sp>`, `tronco_<sp>`, `rama_<sp>`, `hojas_<sp>`... (asi `redondo()` de la prueba vale
  para todas): `sauce`, `alamo`, `penumbra`, `petrificado`, `aureo`, `anciano`.
- **Roble anciano** (Hondaraiz): corteza musgosa y honda, hojas grandes y oscuras.
- **Setas gigantes** (Simas): `sombrero_seta` y `laminas_seta` (forma 5, con lo que reluce encima: motas y el fondo de las
  laminas; luz 10 y 6) y `pie_seta` (columna).
- Pruebas: cliente, en `arbolesNuevos()` una fila de arboles de muestra (sauce con sus ramas lloronas, alamo, penumbra,
  aureo, roble anciano de 2 x 2 con raices, petrificado y una seta gigante) con tres capturas de dia y, de noche, el aureo y
  la seta.

### Parte 8o: la construccion y la decoracion (300 bloques mas, 3 de 3)

Pinta `tools/bloques/adornos.py` (texturas de los adornos y las recetas de lo nuevo; los modelos en `modelos()` y `dobles()`,
cajas de 0 a 16 mirando al norte, con las ayudas de `bloques.py` —`_Ayudas`: caja, vela, llama—).
- **Piedras de construccion**: sillar aureo (blanco con juntas de oro), de serpentina (verde con vetas), carmesi, de
  obsidiana (junta roja), de roca blanca (los cinco con arco y cornisa: `PIEDRAS_ARCO`) y umbrio; adobe (con paja), ladrillo
  cocido, piedra de rio y losas de pizarra (bloque, escalera, losa y muro); mosaicos rojo y azul y suelo ajedrezado (bloque
  y losa: teselas con su junta, `mosaico()`, y losas de marmol, `ajedrez()`); osario (una pared de calaveras, `osario()`).
- **Tejados** (bloque, escalera y losa): de cobre (escamas con verdin), de paja (`tejado_paja()`: hileras con su borde
  ondulado) y dorado.
- Lena apilada y fardo de paja (columnas), piedra runica (forma 5: las runas relucen; luz 5), piel de oso y alfombras verde y
  dorada (A), tapiz dorado y cortinas roja y verde (g: `tapiz_cortina_*`).
- **Forma nueva `%`, los adornos** (44, `ADORNO`, clase `Adorno` —un `Mueble`—): la forma sale del catalogo
  (`CatalogoBloques.Material.cajas`, seis numeros por caja; `Adorno.forma`) y las opciones tambien (`Material.opciones`: g
  mira a quien lo pone, p de pared, c cuelga del techo o de una cadena y se cae si se lo quitan, f da fuego con las
  particulas del brasero, n sin choque). Tronos de piedra y dorado, altares (con velas; luz 9), espadas cruzadas y escudo de
  armas (de pared; el arbol aureo en el escudo), armero, armadura, yunque, caldero (el liquido reluce; luz 6), mesa de
  alquimia y frascos (translucidos), sacos, cesta de manzanas, hoguera (fuego y luz 15), fuente y pila de agua bendita,
  campana e incensario (cuelgan), reloj de arena, cuadros de paisaje y bodegon y espejo (de pared), cojin, relicario,
  caliz, monedas, lingotes, corona, menhir, poste del camino, farola (luz 15), cepo, rueda de molino, ancla, pergaminos,
  tintero, trofeo de ciervo, calavera con vela (luz 7) y lo del campo de batalla: espada y lanza clavadas, yelmo caido,
  escudo roto y flechas clavadas (sin choque).
- **Forma nueva `$`, lo de dos bloques tumbado** (`DOBLE`, clase `Doble`, como la cama del juego sin dormir: `facing` hacia
  la cabecera y `part`; los pies donde se pone y la cabecera delante; si falta una mitad, la otra se va; solo sueltan los
  pies): camas de roble y de madera negra y el sarcofago (con su figura yacente). El objeto es el modelo de las dos mitades.
- Pruebas: cliente, en el muestrario los adornos de pared en un muro, los que cuelgan de una viga, los demas dos veces y lo
  de dos bloques de frente y de lado; capturas de cerca de lo nuevo y, de noche, la hoguera, la piedra runica y la farola.

### Parte 12h4: la pared ilusoria y la puerta del atajo

- `?` **la pared ilusoria** (`pared_ilusoria_<piedra>`: sillar de la ciudad, musgoso, labrado y gris, Carcava y Carcava
  ennegrecida; clase `bloques/ParedIlusoria`): sus estados y su objeto son copia de los de su piedra (`opciones`; los escribe
  `escribir_copia`), asi se ve igual; es solida, pero un golpe (`Rompible.golpe`, que llamara el combate; un proyectil; o, en
  supervivencia, empezar a picarla) la desvanece con todas las que tiene pegadas (hasta 64) en un polvo que reluce
  (`ParedIlusoria.desvanecer`). De lejos (DH), su piedra.
- `|` **la puerta del atajo** (`puerta_atajo_reja`, con los modelos de `puerta_reja`, y `puerta_atajo_negra`, con los de
  `puerta_herrada_negra`; clase `bloques/PuertaAtajo`): solo se abre desde el lado de detras de su `facing` (el de quien la pone)
  y, abierta, ya no se cierra; desde el otro lado dice "No se abre desde este lado" (`block.darkcraft.atajo.cerrado`) y suena el
  cerrojo; la redstone no la mueve; en creativo, como una puerta cualquiera.

### Parte 12h5: los muebles del castillo hechos en Blender

- `tools/blender/muebles3d.py` (como `objetos3d.py`: la geometria pura de `modelos3d.BASE`; `--guardar` escribe
  `tools/blender/objetos/<id>.json` y `--codigo <url_base>` los arma en el Blender del usuario, en la escena `DC_muebles`):
  **el trono real** (`trono_real`, dos bloques de alto: la peana de marmol negro, el asiento con el cojin de terciopelo, los
  brazos con sus bolas de oro, el respaldo alto con el panel de terciopelo, el remate apuntado con el medallon del arbol aureo
  y los pinaculos de los lados; mira a quien lo pone), **las aranas grandes** (`arana_grande` de hierro y `arana_grande_oro`,
  tres bloques de ancho: el eje torneado, dos aros —doce velas en el de fuera y seis en el de dentro— con sus radios y las
  cadenas del aro al eje; cuelgan de una cadena, luz 15), **los candelabros de pie** (`candelabro_pie` y `_oro`, dos de alto:
  el pie de tres patas con garras, el fuste torneado con sus nudos, cuatro brazos en curva y cinco velas; luz 13) y **la
  esfera armilar** (`esfera_armilar`: el pie torneado, el meridiano, el ecuador, la ecliptica inclinada y el globo). `rustico.py` les pone su forma para chocar (cajas) y las caras de
  Blender (`objetos_blender`); `bloques.py` (`_item_display` con `ancho`: lo que mide de ancho el modelo de Blender, para que
  quepa en la mano y en el inventario). **Las uv de las piezas, siempre dentro de 0..16** (`modelos3d._uv_dentro`, en
  `caras_de`: se corren de textura en textura enteras y, si pasan de 16, se encogen). **En el Blender del usuario nada se
  guarda en su ordenador**: `_imagen` baja la textura del repositorio y la lee en memoria (`_png`, un lector de PNG en Python
  puro: de las tiras animadas, el primer fotograma) y la mete en el `.blend` (`pack`).

### Parte 10a (fase 3): las rampas

Respuestas 46-50 del formulario de la prision (ver `PLAN.md`): "las dos cosas" (cuñas de verdad y escaleras y losas de
tierra), solo de 45 grados, con esquinas de dentro y de fuera, de las hierbas de cada region, las tierras, las arenas, la
nieve y las rocas (no el barro, la turba ni el lodo); se ponen a mano (no las pone el generador).
- **Forma `/`** (`_rampa`; `RAMPAS_DE` en `bloques.py`: 48 materiales, que ademas tienen escalera): `bloques/Rampa` (una
  `StairBlock`: los estados y como se juntan son los de la escalera del juego —`facing`, `half`, `shape`—) con su forma de 8
  capas de 2 pixeles (`Rampa.forma`) y el modelo hecho en el cliente: `client/bloques/ModeloRampa` (el cargador
  `darkcraft:rampa`): la cara de arriba inclinada (un cuadrado, o dos triangulos en las esquinas), la base y los lados en
  cuadrado o triangulo, girados como el estado de la escalera (`estado_rampa`: lo alto al este sin girar) y con las uv de
  donde queda cada punto (como `uvlock`). Las de hierba llevan en los lados en triangulo `<id>_rampa` (`rampa_lado`: el
  fleco de la hierba bajado columna a columna para que siga la cuesta) y sus escaleras, `escaleras_caras`.
- `ver_modelo.py` las dibuja (`_rampa`, la misma geometria) y `validar.py` las mira.

## Fase 2: el mapa (las Tierras Veladas)

- **El diseno, como datos**: `tools/mapa/continente.py` (la costa a mano, `REGIONES` —20, la 20 bajo tierra: `SIMAS`—,
  `RIOS`, `LAGOS`, `ISLAS`, `SUBIDAS`, `CAMINOS`, `LAVA`, `ARBOL`, `PRISION`, `DIENTES_Z`). `Continente(n)` lo calcula en
  una rejilla de n x n (2400 = 10 bloques por pixel): regiones (Voronoi con pesos y bordes con ruido), alturas por tipo de
  relieve (`_relieve`: colinas, valle, lago, meseta —los cantiles salen de mezclar aparte lo alto y lo bajo—, otero,
  volcan, dunas, gargantas, tundra, agujas, cienaga, montanas, brezal), la costa (playa, acantilado o marisma), los lagos,
  los rios (meandros; el agua solo baja: el nivel es el minimo de lo que ha pasado; las cascadas salen solas), las subidas
  y las agujas. Las cimas se aplastan suave hacia 1.880 (`tanh`): el arbol (~2.020) por encima de todo. `python3 tools/mapa/continente.py --dibujo mapa.png`
  dibuja el mapa en pergamino (sombreado, sombras, bosques, nombres con las fuentes IM Fell de `tools/mapa/fuentes`, OFL); con `--escala 2 --rejilla`, el grande —5.240 x 5.872: los nombres y simbolos dibujados a ese tamano, la rejilla de
  las coordenadas cada 2.000 y los pozos de las simas; unos 50 s y 4,7 GB de memoria; el fondo sigue siendo el del diseno, de 10
  bloques por pixel—;
  `python3 tools/mapa/vista.py --salida vistas.jpg` dibuja vistas en perspectiva (voxel space: relieve, niebla, cielo y
  el arbol como dibujo a su distancia). El dibujo se le enseno al usuario el 28-11-2026 para que lo apruebe (`PLAN.md`);
  el dibujo y las vistas estan en `docs/mapa/` (para darle el enlace de descarga: se vuelven a sacar con los scripts).
- **El generador del terreno (parte 9a)**: el mundo por defecto (`data/minecraft/worldgen/world_preset/normal.json`, el
  unico en la pantalla de crear un mundo: "Tierras Veladas") es el continente: el tipo de dimension del juego
  `minecraft:overworld` cambiado (de -64 a 2.031, con los efectos `darkcraft:tierras_veladas`, nubes a 600:
  `client/mapa/EfectosTierras`; **no uno nuevo**: con un tipo nuevo el juego tiene el mundo por "experimental" y pregunta
  antes de abrirlo —la prueba del cliente se quedaba ahi—), generador
  `darkcraft:continente` (`mapa/GeneradorContinente`) y biomas `darkcraft:regiones` (`mapa/FuenteRegiones`: uno por region,
  `mar` y `dientes`, con el color de su cielo, niebla y agua). `python3 tools/mapa/exportar.py` saca de `continente.py` (con
  `cauces=False`: el cauce lo talla el juego) los mapas (`src/main/resources/darkcraft/mapa/continente.bin`, 4 MB: la altura
  cada 10 bloques, banderas, costa, el desvio de los bordes y los rios y la lava como lineas), `mapa/DatosContinente.java`,
  los biomas (`CLIMA`), el tipo de dimension, el mundo y sus nombres (en los ficheros de idioma sin tocar los de los
  bloques; `bloques.py` tampoco toca los suyos). **No tocar a mano nada de eso.**
- **El terreno bloque a bloque** (`mapa/Terreno`, solo Java: se prueba fuera del juego): la altura del diseno (cubica) +
  el detalle de cada relieve (`RUGOSO`, `CRESTA` por la pendiente, dunas, la cienaga algo mas baja) + terrazas (las
  gargantas enteras, de 22; los cantiles de la meseta, de ~15) + el cauce de los rios (`Lineas`: el tramo mas cercano; con
  orillas que no dejan salir el agua) + la lava (el lago del crater y los rios de lava). Lo de cada columna: la hierba de la
  region (`paleta`) con manchas de la otra, la roca en lo empinado (pendiente > 1,25 o pared de mas de 6), playas, orillas
  de grava, la nieve por encima de la linea de cada region (glaciares en lo llano y alto), estratos en las paredes, debajo
  la roca de la region, la gris y la oscura, y el fondo (`roca_fondo`, que no se rompe). Las secciones todas de la misma
  roca se ponen de una vez. Agua: el mar hasta 63 en todo lo que queda por debajo (tambien las charcas), los lagos a su
  nivel y los rios al suyo. Sin estructuras ni cuevas de Minecraft. Al crear el mundo: aparicion al principio del primer
  camino (Prados de Velmora) y el borde a 24.000. La nieve y el hielo que pone el tiempo se cambian por los nuestros. **Sin
  los chunks de la aparicion cargados siempre** (`RegistroMapa.alArrancar` quita el ticket `START`): con 131 secciones por
  chunk eran cientos de megas para nada (el cliente de la prueba se quedaba sin memoria). **La temperatura de cada bioma
  sale de su linea de las nieves** (`exportar.py`, `LINEA_NIEVE`: el juego enfria con la altura y nieva por debajo de 0,15;
  asi nieva justo donde el suelo es de nieve y llueve por debajo; antes nevaba en el altiplano, a 400, y se helaban sus
  rios); no llueve nunca en el Corazon Aureo, Fragua, el Yermo ni las Gargantas.
- **La vegetacion (parte 9b)** (`mapa/Vegetacion`, en `applyBiomeDecoration`): los arboles de cada region hechos con las
  piezas de la fase 1 (`Lienzo`: solo escribe en los 3 x 3 chunks de alrededor y no pisa el terreno; las ramas se unen al
  final con `Rama.unida`): `redondo` (roble, fresno, alamo, roble otonal, sanguino, penumbra; los de 18 o mas con tronco
  de 2 x 2 y raices de escaleras), `pino` (pisos de agujas; nevado arriba), `sauce` (con sus ramas lloronas), `cipres`
  (cienaga: 2 x 2, raices, musgo y barba; tambien con los pies en el agua poco honda, `charca`, como en los pantanos de
  verdad: lo que se pone en el agua y puede estar anegado, anegado), `seco` (los muertos: tronco torcido y ramas que suben empinadas con
  horquillas: casi de lado hacian un laberinto de tubos), `petrificado` (Lithar, como los bosques petrificados de verdad:
  tocones, troncos caidos y troncos altos rotos sin ramas —con munones parecian cactus—, con cristales en las roturas), `gigante` (robles ancianos de 60-100 en Hondaraiz, uno cada 3 x 3 chunks, cerca del centro del
  suyo; copa de masas redondas a menos de 22 bloques del tronco: mas lejos el Lienzo la cortaba) y `seta`; cuantos por chunk segun el `bosque` de la region y claros con ruido; hojarasca alrededor; plantas y flores
  de cada region (`plantas`), juncos y eneas en las orillas y nenufares y lenteja en el agua quieta.
- **El arbol aureo (parte 9c)** (`mapa/ArbolAureo`, solo Java; lo pinta el generador despues del terreno en los chunks que
  toca): en (600, -1800), el tronco de siete hebras que se retuercen (hueco por dentro a mas de 9 de la corteza), siete
  raices que siguen las lomas del diseno, diez ramas enormes (capsulas, huecas las gordas) con ramas segundas y una copa de
  masas de hojas (cascaras de 5) hasta ~2.015; `hojas_aureo_copa` (nueva, `opciones` "c": `Hojas.Copa`, deja pasar la luz
  del cielo) y unas pocas `hojas_aureo` que dan luz; ~60 millones de bloques repartidos en ~6.600 chunks. En los dibujos desde
  arriba sale con `cimaEn`. Para verlo de lejos hara falta la lejania (Distant Horizons).
- **La lejania (parte 9d)**: sin un generador propio, Distant Horizons tiene que generar los chunks de verdad para verlos de
  lejos (su "superficie aproximada" sale del ruido de los generadores de Minecraft): lentisimo, y el arbol aureo no salia.
  `mapa/Lejanos` (solo Java) da cada columna de la lejania como tramos (`Tramos`: [y0, y1] de abajo arriba, `poner(a, b, m,
  pisa)`: la madera pisa, las hojas solo en el aire): `seccion(x0, z0, detalle, salida)` son 64 x 64 columnas de 2^detalle
  bloques; el terreno con `Terreno.rejilla` (como `chunk` pero con paso: la pendiente a la escala de la columna), los arboles
  de cerca uno a uno (celdas de 5, detalle 0 y 1, las mismas especies y tamanos que `Vegetacion`), de lejos la copa que
  cubriria el bosque en cada columna (`bosque`), los gigantes de Hondaraiz en el mismo sitio que los de verdad (la misma
  semilla y las mismas tiradas), setas gigantes y el arbol aureo (`ArbolAureo.tramos`: hebras, capsulas y masas). Unos 30-50
  ms por seccion. `mapa/dh/GeneradorLejano` lo pasa a DH (su API 7.2: `compileOnly 'maven.modrinth:distanthorizonsapi:7.2.0'`
  en `build.gradle`, del maven de Modrinth; DH va dentro del jar): `generateLod` con `API_DATA_SOURCES`, detalle 0 a 12, las
  Y relativas al fondo del mundo (y - minY), sin huecos (el aire tambien), y cada columna marcada como generada del todo
  (`EDhApiWorldGenerationStep.LIGHT`: con menos, y el plan CHUNKS_ONLY, DH la vuelve a pedir sin fin). `mapa/dh/LejaniaDH` lo
  pone en `DhApiLevelLoadEvent` a los mundos del servidor hechos con `GeneradorContinente`; solo se carga si esta DH
  (`RegistroMapa.alPreparar`). Probar sin el juego: `java -cp /tmp/pt ProbarTerreno lejos salida.bin x z detalle secciones`
  (con `python3 tools/mapa/arriba.py` se ve desde arriba) y `ProbarTerreno corte salida.png x z detalle secciones y0 y1`
  (un corte de oeste a este). Pruebas: servidor, `Lejania 9d: ...` (secciones sobre datos de mentira que miran lo mismo que DH:
  sin nulos, detalle 0, sin huecos, hasta abajo); cliente, con DH encendido al final, `cliente_lejania01_arbol_lejos` y
  `02_prados_lejos` (en la CI DH genera poco: el servidor va muy cargado; en la build 15 se probo quitarle el freno de
  servidor "enfermo" y de moverse deprisa —`Config$Common$WorldGenerator`— y recargar los chunks, y no genero nada:
  no tocarlo).
- **Los cielos (parte 9e; ver `PLAN.md`, "Los cielos de cada region")**. Capa 1 (con cualquier shader): el color de cielo,
  niebla y agua de cada bioma (9a) y **lo que va por el aire** (`mapa/Aire`: el registro de las particulas; dibujos de
  `python3 tools/mapa/aire.py` en `textures/particle/aire_*.png` y `particles/*.json`; en el cliente `client/mapa/
  ParticulasAire` las mueve —`Cae`: hojas de oro y de otono, ceniza y copos, se mecen con el viento y se quedan un rato en
  el suelo; `Flota`: brasas, esporas, luciernagas, fuegos fatuos y polvo de diamante, a plena luz— y `client/mapa/
  AireRegiones` las pone: 12 tiradas por tick en sitios de alrededor, cada una con lo de la region de ese sitio, la hora y
  la opcion de particulas; tambien el viento). Capa 2 (sin shaders): `client/mapa/Cielo` (desde `EfectosTierras.renderSky`;
  con un pack de shaders en uso devuelve false y pinta el juego): la boveda en degradado del horizonte (la niebla) al cenit
  (el cielo del bioma) con la bruma de cada region, el resplandor del ocaso, estrellas propias (2.400, cuantas segun la
  region), el sol y la luna de cada region (tamano y color; dibujos de `python3 tools/mapa/cielo.py` en
  `textures/environment`), auroras (Escarcha, cumbres, Dientes), el remolino rojo del Paramo, el anochecer eterno de Vael
  y el arbol aureo: su resplandor siempre y su silueta (`arbol_lejos.png`, de `ProbarTerreno silueta salida.png 512`: la
  geometria del arbol de lado con z-buffer) cuando queda mas lejos de lo que se ve (la vista o la lejania de DH), con
  bruma segun la distancia. Las regiones se mezclan en 9 puntos alrededor (a 120) y se cambia despacio. Si algo falla se
  queda con el cielo del juego (`roto`). Pruebas: en el recorrido las particulas de cada region; `cliente_cielo<NN>_...`
  (el arbol de lejos de dia y de noche, la aurora, el remolino de dia y de noche, Vael a mediodia, la luna de Aurelia y el
  humo de Fragua). **Memoria**: en la build 11 el cliente acabo sin memoria (5 GB) al final del recorrido (el servidor, lento,
  no soltaba los chunks de los miradores de antes); el recorrido va ahora a 12 de vista, cada captura dice la memoria y los
  chunks cargados, y `lanzar.sh` apunta cada 90 s lo que ocupa el monton (`memoria.txt`). En la build 17 (con el recorrido del tiempo, 9g)
  el cliente se quedo otra vez sin memoria (4,9 millones de secciones de chunk vivas: ~37.000 chunks de 131 secciones, y
  ~900 MB de `long[]`): el cliente de la prueba va ahora con 8 GB (`-Xmx8G`; el ordenador de la CI tiene 16); desde la parte 10c, con 9 GB (en la build 50
  se quedo sin memoria en las de Luz Áurea: la lejania con un solo hilo —el nivel `bajo` de los ajustes— guardaba los
  chunks que no daba abasto a procesar).
- **Las Simas de Umbria (parte 9f)**: la region de abajo (`SIMAS` en `continente.py`: el contorno, los `pozos` —las simas:
  x, z, radio— y el `rio` de abajo con sus niveles; `exportar.py` lo pasa a `DatosContinente.SIMAS_*` y escribe el bioma
  `darkcraft:simas`). `mapa/Simas` (solo Java) da para cada columna el hueco de la cueva (`hueco(x, z, superficie, h)`:
  suelo, techo y agua; 2,5 D): salas en cupula de 170 a 340 de ancho (una por casilla de 420, alguna sin sala) unidas por
  galerias (donde dos ruidos pasan por cero), pilares, el techo algo desigual, hasta 80 de alto y siempre a 22 o mas de
  la superficie (y por debajo de 28); el rio (escalones de 4, de -38 a -50) con su cauce y orillas, y bajo cada sima una
  sala; las simas son pozos abiertos al cielo (la superficie baja hasta su fondo, ~-57) con el borde hundido en embudo
  (`hundir`). `Terreno.alturaDe` lo apunta en la columna (`cuevaSuelo`, `cuevaTecho`, `cuevaAgua`, `pozo`) y `en` lo pinta:
  el techo de roca umbria con manchas de vetas de cristal que relucen (`roca_cristal`, material nuevo del terreno; pocas:
  con muchas el techo era una alfombra de rayas), el suelo de
  musgo, tierra umbria, grava o roca (grava y arena bajo el agua). `GeneradorContinente.uniforme` no da por igual una
  seccion con cueva. `Vegetacion.simas`: en el techo el cielo falso (raices que relucen, estalactitas, racimos de
  cristal y raices colgantes) y en el suelo hongos que relucen, helechos, cristales y alguna seta gigante.
  `FuenteRegiones`: dentro de la cueva el bioma es `darkcraft:simas` (en 3D); `AireRegiones`: brillos y esporas
  violetas. Pruebas: servidor, `Simas 9f: ...` (una sala: el aire, el agua, lo que reluce y que no haya bloques de
  Minecraft; el fondo de cada sima y el bioma); cliente, `cliente_simas01_sima_desde_el_borde`, `02_sala` y `03_rio`.
- **El tiempo de cada region (parte 9g)**: la temperatura de cada bioma sale de su linea de las nieves (ver 9a).
  `client/mapa/Tiempo` (desde `EfectosTierras.renderSnowAndRain`; como la lluvia del juego, columna a columna con el shader
  de las particulas, asi la ven tambien los shaders: Oculus le pone su programa de la lluvia): lo que cae en cada region
  —lluvia, llovizna (Sauceluto, Brezales, Cienaga), lluvia roja (Paramo), nieve, ventisca (Nevermar y los Dientes), polvo
  (el Yermo con lluvia o tormenta; las Gargantas, con tormenta) y ceniza (Fragua)—, tumbado con el viento de
  `AireRegiones`; texturas de `python3 tools/mapa/tiempo.py` (`textures/environment/<nombre>.png`, 128 x 512: un bloque de
  ancho y cuatro de alto); sin shaders, la niebla de cada region (`ViewportEvent.RenderFog`: mas espesa en la Cienaga, los
  Brezales, Hondaraiz, Vael y Sauceluto, y con la lluvia, la ventisca o el polvo) y el tinte de la luz del cielo
  (`EfectosTierras.adjustLightmapColors` → `Tiempo.luz`: violeta en Vael, roja en el Paramo y en Fragua, verdosa en la
  Cienaga, fria en la nieve y, de noche, la luz dorada del arbol en el Corazon Aureo). `mapa/Tormentas`: los rayos de las
  tormentas secas (Gargantas y Yermo; "de vista": se ven y se oyen, pero no queman ni hacen dano). Pruebas: servidor
  `Tiempo 9g: ...` (lluvia, nieve o nada en cada sitio y los rayos secos); cliente `cliente_tiempo<NN>_<sitio>` (la lluvia
  roja tambien con el shader). Con DH dibujando, DH quita la niebla del juego: `client/mapa/NieblaDH` le pasa la de cada
  region a la suya (`DhApiBeforeFogRenderEvent`: la niebla de lejos empieza y acaba antes; solo se carga si esta DH).
- **Las cascadas (parte 9h)**: el agua de los rios baja por la pared siguiendo el terreno (9a: cada columna a su nivel). En
  el cliente, `client/mapa/Cascadas`: cada tick 48 columnas al azar de alrededor; donde el agua queda dos o mas bloques por
  encima del agua de al lado (un salto), al pie sale bruma (`bruma`: crece, sube y se deshace) y salpica espuma (`espuma`),
  particulas de `Aire` con sus dibujos de `aire.py`. Pruebas: la linea de cada mirador dice cuantos saltos lleva vistos.
- **Las plantas al viento y pisadas (partes 9i y 9j; respuestas 26 y 25 del plan)**: las plantas en cruz (salvo los hongos)
  se mecen: `bloques.py` (`al_viento`, `se_mece`) escribe su textura como una tira de 16 fotogramas en la que cada fila se
  va de lado tanto mas cuanto mas alta esta (5 pixeles arriba; la base quieta; la fase sale de la semilla) y su `.mcmeta`
  (3 ticks por fotograma). Y se tumban al pasar: `Planta` tiene la propiedad `pisada` (un ser vivo que entra la tumba y
  suena el paso de su sonido, flojo; al rato, si ya no hay nadie, se levanta: `tick`), con el modelo `<id>_pisada`
  (`cruz_pisada`: los dos planos tumbados 45 grados desde la base) girado al azar. Prueba: servidor, `Plantas 9j: ...`.
- **Los bosques mas claros y la cienaga sin agua quieta (parte 9k; ver `PLAN.md`, "Antes de la fase 3"; desde la 10c, sin
  suelo encharcado ni lagunas: charcos de agua de verdad, ver abajo)**: Hondaraiz y Vael
  con la mitad de arboles (`bosque` 0,46 y 0,43 en `continente.py`), menos robles gigantes (`Lejanos.GIGANTES`, 0,45 de cada
  3 x 3 chunks; la misma tirada en `Vegetacion`) y claros pequenos con hierba y flores (`Terreno.claro`: los mismos de cerca y
  en la lejania; en la cienaga, lagunas de 40 a 90 bloques sin cipreses: con ellas se ve el suelo encharcado y el cielo —la
  mitad de la cienaga queda al aire; antes las copas la tapaban casi toda—). La cienaga: lo que quedaba por debajo del mar tierra adentro (las charcas, el 44 % de la region) sube a su
  nivel, llano (`Terreno.alturaDe`), y casi todo el suelo bajo y llano (el 80 %) es **suelo encharcado** (`Terreno.materiales`:
  `lodo_encharcado`, `barro_encharcado`, `turba_encharcada`, `hierba_pantano_encharcada`): la forma `@` de `bloques.py`
  (`ENCHARCADO`, `escribir_encharcado`): un multipart con los modelos del bloque de debajo y `lamina_agua` (un plano a un pixel
  por encima de la cara de arriba, translucido, con el tinte del agua del bioma mezclado con el de su niebla —`ClienteBloques`,
  tintindex 0: con el agua oliva sola no se veia— y la textura
  animada de `agua.lamina`). Parece agua y se anda como suelo (`bloques/Encharcado`: no frena; pasos con el nado del juego,
  flojo, y la caida con la salpicadura). El rio, la marisma de la costa y los lagos siguen con agua; los nenufares, solo en el
  rio (cerca de la orilla) y en los lagos; juncos y eneas en el suelo encharcado. En el cliente, `client/mapa/Charcos`: las
  ondas que hace la lluvia en el agua y en el suelo encharcado (particula `anillo`, tumbada), las gotas y las ondas de lo que
  anda por el (`espuma` y `anillo`) y, sin shaders, la niebla a ras de suelo de la cienaga (`niebla_baja`: bandas anchas y
  bajas, muy transparentes, que solo giran de lado hacia la camara —con la cara siempre a la camara parecian bolas grises— y
  se apagan al acercarse). Pruebas: servidor, `Cienaga 9k: ...` y `Bosques 9k: ...`; cliente, `cliente_cienaga<NN>_...` (en
  una laguna que busca `ClientCiTest.laguna` cerca de (7380, 6780): de cerca, desde arriba, con lluvia, al amanecer, de
  noche y con el shader; y Hondaraiz y Vael por dentro). `ProbarTerreno region <id> <paso>` dice lo que hay arriba en una region (agua, encharcado, materiales).
- **La cienaga, el mar, el cielo, los arboles y la tormenta de arena (parte 10c, 30-11-2026; el formulario de 20 preguntas,
  ver `PLAN.md`)**. La cienaga: **sin suelo encharcado** (el bloque y su lamina siguen en el mod, pero el terreno ya no los
  pone) y con **charcos de agua de verdad** (`Terreno.charco`: como mucho uno por casilla de 24 x 24, en cualquier sitio de
  ella, con una probabilidad que cambia despacio; elipses giradas de 2,5 a 8 de radio —casi todos pequenos—, a veces con un
  segundo lobulo, y el borde desigual): solo en lo bajo y llano (el suelo a la altura del mar, `yTop` 63: dos tercios de la
  cienaga), de 1 o 2 de hondo, el agua a ras del suelo de al lado (nunca mas alta: no se sale; la prueba `Cienaga 10c` cuenta
  las fugas) y lejos de la costa (45), del rio, de los lagos y de los caminos; `c.charco`. Alrededor, la orilla mojada de barro
  y lodo con juncos y eneas (es `orilla`). Los hoyos secos por debajo del mar tambien suben (si no, el agua se saldria por
  ellos). Unos 4 % de charcos ("pocos", el 2 de 5). **Muy pocos cipreses** (`bosque` 0,025 —con 0,06, en la build 50, todavia
  parecia un bosque: los cipreses son grandes—; sin las lagunas sin arboles de la 9k; setas gigantes de 0,12 a 0,02 por
  chunk), la luz **bastante mas clara** (Luz Áurea, estilo 6; sin shaders, el tinte
  y la niebla de `Tiempo`, el cielo de `Cielo` y el color del bioma) y la niebla baja **menos espesa**. Los arboles: en las
  regiones con muchos, **bastantes menos** (`bosque`: Prados 0,14, Hondaraiz 0,30, Aurelia 0,11, Sauceluto 0,32, Cefiro 0,11,
  Lithar 0,48, Paramo 0,10, Vael 0,28; los gigantes de Hondaraiz, 0,36), en la nieve, el volcan y el desierto igual, y en el
  Altiplano los mismos pero **un poco mas altos** (alamos de 14 a 22, los de otono 2 mas); y las tiradas de arboles de cada
  chunk, `floor(bosque * 7 + azar)` (de media, lo mismo que en la lejania: con pocos arboles el redondeo de antes ponia casi
  uno por chunk). **El mar**: niebla espesa siempre sobre el (Luz Áurea; sin shaders, `Tiempo` "mar" 0,6) y al fondo **el mar
  se pierde en la niebla, mas oscuro**, sin la raya del final (ver Velo y Luz Áurea). **El cielo de los Prados y de la isla de
  Carcava, bastante mas oscuro** (solo ahi: `CieloVelo.isla` y la region; `velo_datos_c.x`; sin shaders, el tinte de la luz y
  el color del cielo del bioma). **La tormenta de arena del Yermo de Ceniza** (`client/mapa/TormentaArena`: lo fuerte que es
  sale de lo del Yermo en el sitio de la camara y en ocho a 100 bloques, asi entra en unos 200 bloques, y cambia despacio con
  rachas; granos y rachas de polvo, la particula `arena` de `aire.py`, a ras de suelo y solo donde el sitio es del Yermo; en
  Luz Áurea por `velo_datos_c.y`; sin shaders, la niebla algo mas espesa). Pruebas: servidor, `Cienaga 10c: ...` (los
  charcos, las fugas —0—, nada de suelo encharcado ni de agua quieta fuera de los charcos, los troncos por chunk) y `Bosques
  10c: ...`; cliente, `cliente_cienaga<NN>_...` (en el cuadro de 48 x 48 con mas charcos que busca `ClientCiTest.laguna` cerca
  de (7380, 6780); y `yermo_arena`, con y sin el shader), `cliente_luz<NN>_yermo_arena` y `_mar_horizonte` y
  `cliente_prision<NN>_mar_sur`. Para ver los charcos desde arriba sin el juego hay herramientas de un rato en `/tmp` (no se
  guardan): con `Terreno.chunk` y `Columna.charco`.
- **Probarlo sin el juego** (`tools/mapa/java/ProbarTerreno.java`): `javac -d /tmp/pt
  src/main/java/com/darkcraft/mapa/{Ruido,Mapa,Lineas,Terreno,DatosContinente,DibujoMapa,ArbolAureo,Lejanos,Simas,ObrasDatos,Grieta,Huesos,Rocas,ArbolesAureos,Morvos,Puerto,Campos,MuroRegion,DatosMuro}.java
  src/main/java/com/darkcraft/bloques/Voxeles.java tools/mapa/java/ProbarTerreno.java` y `java -cp
  /tmp/pt:src/main/resources ProbarTerreno general|trozo|alturas|tiempo|lejos|corte|silueta|region ...` (desde la raiz; con
  los recursos en el classpath para las obras);
  las alturas se ven en perspectiva con `python3 tools/mapa/vista_juego.py`.
- Pruebas: servidor, `Mapa 9a: ...` (el generador, la aparicion, el borde, lo que tarda un chunk de cada region, que no
  haya ningun bloque de Minecraft salvo aire, agua y lava, lo de arriba de cada sitio comparado con el generador) y los
  dibujos `vanilla_mapa_terreno.png` y `vanilla_mapa_trozo_N.png`; cliente, el muestrario de los bloques ahora en el mar al
  sur de Hondaraiz (-1500, 250, 11800) y despues `cliente_mapaNN_<sitio>` desde 23 miradores (vista a 12 chunks) y dos con
  el shader.

- **La lluvia mas fina, las estrellas fugaces y los arboles mas altos (parte 10e, 30-11-2026; el formulario de 40 preguntas,
  ver `PLAN.md`, "Lo que pidio despues de la build 54")**. **La lluvia**: "menos gotas, mas fina" (llueve el mismo rato): las
  texturas de `tools/mapa/tiempo.py` (lluvia, llovizna y lluvia roja) con la mitad de gotas, todas de un pixel; las ondas de la
  lluvia en el agua (`Charcos`), la mitad; en Luz Áurea, `RAIN_OPACITY` 0,20. **Las estrellas fugaces** (`client/mapa/
  EstrellasFugaces`): muy de vez en cuando (una cada 1 a 3 minutos) en los Prados, la nieve (Cumbres, Escarcha, Dientes) y
  Vael, del color de cada sitio (doradas, azules, violetas); un arco de 25 a 45 grados hacia abajo en ~1 s; se lo pasa a Velo
  en cada fotograma (`CieloVelo.fugaz`: `velo_datos_c.zw` y `velo_datos_d`, acimut y altura de la cabeza y de la cola) y Luz
  Áurea las pinta (`velo_meteoro`; en los Prados, a traves de las nubes); sin shaders, `Cielo` (una tira y el resplandor de la
  cabeza). `EstrellasFugaces.prueba` deja una quieta delante de la camara (capturas `cliente_luz<NN>_*_fugaz` y
  `cliente_cielo<NN>_*_fugaz`). **Los arboles, 3 bloques mas altos** (`Lejanos.MAS_ALTO`, en `Vegetacion.arbol`, los gigantes
  y la lejania; las tiradas son las mismas: salen donde antes).

- **La Grieta de Nevermar (parte 10g, 30-11-2026; el formulario de 40 preguntas, 14 a 17: "una grieta con dos paredes", "unos
  100" de ancho, "que no se vea el fondo")**: en las Cumbres, de (1000, -9300) a (3700, -9330) (`GRIETA` en `continente.py`,
  que solo la dibuja; `exportar.py` la pasa a `DatosContinente.GRIETA`), unos 2.700 de largo. La talla `mapa/Grieta` (solo
  Java): el eje suave cada 4 bloques; para cada columna, a lo largo (`s`) y de lado (`d`); la referencia (el borde mas bajo,
  suavizado); el ancho (100 arriba, los 120 de arriba enteros y luego se estrecha hasta un 38 %), el centro que se tuerce a
  un lado y al otro al bajar (desde 150 de hondo: asi la luz no llega abajo y desde arriba no se ve el fondo: ninguna
  columna ve el suelo), las capas de roca de las paredes (gris, pizarra, oscura, cuarcita blanca y, arriba, roca helada y
  vetas de hielo; las duras salen y las blandas se meten), lo aspero, las puntas que se cierran y el suelo a -46. 3D: en la
  columna, los tramos de hueco (`Columna.grieta`), lo que esta junto a una pared (`paredMin`/`paredMax`: las capas) y, si la
  superficie cae dentro, baja (`grietaBaja`). `Terreno.en`: el hueco, carambanos (material `CARAMBANO`) debajo de lo que
  sale, repisas con nieve arriba y piedras abajo y las capas. `GeneradorContinente.uniforme` no da por igual lo que toca.
  La lejania la pinta bloque a bloque (sin lo aspero de lejos). Nada de vegetacion dentro ni en el borde. El camino 3 sigue por
  el valle hasta el borde sur (3070, -9345): alli ira el puente del castillo (`GRIETA_PUENTE_X/Z`). En Luz Áurea, la bruma
  honda (`include/velo/grieta.glsl`: el eje va escrito alli, de `ProbarTerreno grieta_eje`). Probar: `ProbarTerreno grieta
  carpeta [s]` (cortes de lado, desde arriba y lo que tarda) y `ProbarTerreno volumen salida.bin x0 z0 x1 z1 y0 y1` (los
  bloques de un trozo, con los huesos; para verlo con `tools/estructuras/vista.py`). Servidor: `Grieta 10g: ...` (el mundo
  igual que el terreno, sin agua).
- **El Yermo de Arena (parte 10h, 30-11-2026; 18 a 26: se llamaba Yermo de Ceniza)**: arena dorada pintada con color continuo
  (`tools/bloques/desierto.py`: `arena_dorada` con las ondas del viento arriba —siguen de un bloque al otro: no se gira— y la
  lisa por los lados; `arena_dorada_lisa` para lo empinado; `arenisca_dorada` debajo), dunas grandes (`Terreno.duna`:
  transversales, a 170, de 14 a 28 de alto, la cara de avalancha al este-nordeste; la onda fija: si cambia con el sitio, lejos
  del centro la fase corre y salen dunas de 30; en las dunas, casi sin el detalle de cerca), sin arboles ni plantas (solo en el
  oasis), lo empinado de arena y no de roca. El cielo: sin shaders (`Cielo`, `Tiempo`: luz calida y la calima de lejos, 0,78),
  el bioma (cielo azul blanquecino y niebla dorada) y en Luz Áurea **el estilo 8** (el del desierto: lo del humo, el 5, que es
  del Yermo va a el; lo pasa Dark Craft en `velo_datos_e.x`, Velo 2; con su dia y su noche) y **la calima** (de dia: la niebla
  del aire mas espesa y lo de lejos que tiembla, en `program/final.fsh`). **La tormenta de arena, solo a ratos**
  (`TormentaArena.rato`: cada 20 minutos del juego, tres de cada cuatro veces, de 3 a 6 minutos; sale de la hora del mundo;
  `prueba` la fuerza) y dorada. Velo 2 (`velo/`): `velo_datos_e` y `velo_datos_f` (24 datos).
- **Los huesos gigantes y el oasis (parte 10i)**: `mapa/Huesos` (solo Java): seis esqueletos (`SITIOS`) de 130 a 180 bloques,
  tumbados boca abajo: la columna en alto sobre el pecho, las costillas en arco hasta la arena (se pasa por debajo), el craneo
  hueco con las cuencas, la mandibula y dos cuernos, la cola enterrada; capsulas en el mundo (siguen las dunas). Los pinta
  `GeneradorContinente.huesos` (solo por encima de la arena; bloque `hueso`, con eje) y la lejania (`Huesos.tramos`). El oasis
  (`Terreno.OASIS_X/Z`, en (-9900, -7900)): un llano entre las dunas, la charca de unos 80 de 1 a 3 de hondo con el borde
  desigual (`bordeOasis`) a su nivel (`nivelOasis`: el diseno menos 3), fondo de barro y lodo, orilla de barro con juncos y un
  anillo de hierba; nenufares y lenteja de agua; doce palmeras datileras (`Terreno.palmeras`: su pie entre 4 y 11 del borde de
  su chunk, inclinadas hacia el agua; `Vegetacion.palmera`: el tronco curvo, las frondas en arco y racimos de datiles; en la
  lejania, `Lejanos.palmeras`). Bloques nuevos: `hueso` y `hueso_gigante`, `corteza_palmera`, `tronco_palmera`,
  `hojas_palmera` y `datiles`. Servidor: `Yermo 10h: ...` y `Yermo 10i: ...`; cliente, el plan `sitios` (capturas
  `cliente_sitio<NN>_<sitio>[_luz]`: la grieta y el desierto, sin shaders y con Luz Áurea; tambien va en el completo;
  `-f plan=sitios:<trozo>`, solo los sitios que llevan ese trozo en el nombre, p. ej. `sitios:aureo`: unos 15 minutos).

- **El Paramo Carmesi (partes 10j y 10k, 1-12-2026; respuestas 27 a 33: "muy roto, con canones", arboles como los de Caelid
  —"mezcla", "pocos"—, rocas "muchas y variadas", agua de sangre solo en "uno grande" que hace "un poco" de dano)**. El
  terreno (`Terreno.paramo`, solo donde el peso de la region pasa de 0,3; nada cerca de los rios —135—, de los caminos —110,
  `caminosLejos`—, de la costa, del pantano ni de la Herida): **montanitas** (lomas de 430, de -13 a +13), **montes cortados**
  (donde un ruido de 900 pasa de 0,24 la tierra sube de 40 a 80 con un cantil de ~14 bloques y un talud al pie: la distancia
  al borde sale de dividir por el gradiente del ruido; el borde, aspero) y **canones** (donde otro ruido de 1.250 pasa por
  cero: la distancia a esa linea, igual; suelo llano de 30 a 90 de ancho a la altura del diseno menos 30-60, paredes de 12 a
  26, en unas zonas si y en otras no —acaban en circos—; y dos o tres **canones grandes** de 70-120 de suelo, paredes de
  30-45 y 70-100 de hondo, nunca por debajo de 72). Las paredes en escalones de 8-10 (`terraza`) con los **estratos del
  Paramo** (`c.estratos = 3`: roca carmesi, estratos rojo y ocre, arenisca y algo de roca oscura); el suelo de los canones de
  tierra y arena rojas y grava (`c.canon`). **La Herida** (la grieta de decoracion, "como la de la nieve"): `Grieta` es ahora
  de varias (`Grieta.Def`: el eje, la mitad del ancho, lo que se cierra, lo que baja recta, lo que se tuerce, las capas y la
  semilla; `Grieta.todas()`: 0 Nevermar, 1 la Herida; `Columna.gI`), la Herida de (4300, 1900) a (6100, 450)
  (`GRIETA_PARAMO`), unos 70 de ancho, recta 70 y torcida despues hasta -46 (no se ve el fondo), capas rojas, repisas de
  tierra y arena rojas y piedras, sin carambanos; en Luz Áurea su bruma (`velo_herida`). **El pantano de sangre**
  (`DatosContinente.SANGRE`: centro (9350, 850), radios 340 x 220, giro 25; `Terreno.sangre(x, z)`: 1 en el borde del agua,
  con el borde desigual): el agua a 4 por debajo del diseno en el centro, de 1 a 3 de hondo, islotes, orilla de barro y lodo
  (con juncos, eneas y hongos carmesi: `Vegetacion`) y el terreno que baja hasta ella; su bioma `darkcraft:pantano_sangre`
  (`Terreno.BIOMA_SANGRE`, hasta 1,3: el agua roja, `0x7a0c0c`, con cualquier shader —Luz Áurea usa el color del agua del
  bioma— y la niebla de debajo del agua roja oscura; para el cielo, el aire y el tiempo es el Paramo: `AireRegiones`, `Cielo`,
  `Tiempo`) y **el dano**: `mapa/PantanoSangre` (medio corazon cada segundo a los jugadores en su agua, dano
  `darkcraft:sangre`, que no para la armadura; "se ha ahogado en sangre"). **Las piedras** (10k): la familia de tallas
  `talla_roca` (`tools/estructuras/rocas.py`: 254 piezas por ranura —roca carmesi y arenisca— que son lo que queda dentro de
  un bloque segun cuales de sus 8 esquinas estan dentro de la piedra, por la interpolacion trilineal, como los "marching
  cubes"; la pieza de (ranura, esquinas) es `(ranura - 1) * 254 + esquinas - 1`; 255, el bloque entero) y `mapa/Rocas` (una
  formacion o ninguna por casilla de 40, la mitad: monton, pena, aguja con sombrero de la otra roca, lajas o pedrisco;
  elipsoides girados y asperos; solo en el aire, medio enterradas; `GeneradorContinente.rocas`, la lejania de cerca y
  `ProbarTerreno volumen`, que las escribe aparte en `<salida>.rocas`). ~88.000 caras mas en el juego. **Los arboles**
  (10k; `bosque` 0,045): `Vegetacion.caelid` (con la tirada u: < 0,13 de paraguas —sanguino grande, brazos casi tumbados y
  la copa plana—, < 0,58 retorcido con hojas rojas a manchas —sanguino; `copaRala`—, si no muerto y podrido —madera muerta,
  la punta rota, hongos carmesi al pie y a veces carne viva en el tronco—; las mismas tiradas en `Lejanos.arbol`).
  Pruebas: servidor, `Paramo 10j: ...` (la Herida, el pantano —el agua a su nivel, fugas 0, el bioma, el dano— y los canones
  y el camino) y `Paramo 10k: ...` (formaciones, piezas, troncos); cliente, `cliente_sitio<NN>_paramo_*`.
- **El Paramo sin noche y menos rojo (parte 10m, 1-12-2026; respuestas 1 a 6 del formulario de 50, ver `PLAN.md`)**: siempre a
  mediodia (con Luz Áurea, Velo: `CieloVelo.HORAS[CARMESI]` = 0; sin shaders, `Cielo.MEDIODIA`: el cielo pintado con la hora
  mezclada —`horaDelCielo`—, `Tiempo.luz` con la luz del cielo de pleno dia —el quinto valor del tinte— y `Tiempo.colorNiebla`,
  el color de la niebla de pleno dia), la luz rojiza suave (estilo 2 de Luz Áurea; `Tiempo.luzDe`), el cielo rojo mas suave y
  un poco mas claro (estilo 2 y el bioma, en `exportar.py`), sin lluvia (`llueve=False` en el Paramo y en el pantano de sangre)
  y la niebla menos espesa (menos humedad en el estilo 2). Prueba: `cliente_sitio<NN>_paramo_medianoche` (a medianoche se ve
  como a mediodia).
- **La Cienaga de Morvos amurallada (parte 10n, 1-12-2026; respuestas 7 a 20 del formulario de 50, ver `PLAN.md`)**: `mapa/Morvos`
  (solo Java; lo llama `Terreno.alturaDe` donde pesa la cienaga, con `Terreno.margen`: lo lejos del borde de la region hacia
  dentro). **El muro**: una cordillera por todo el borde (tambien sobre el mar), de 220 a 360 de ancho (`ancho`); `montana`
  (sube desde el borde de la region —o a pico desde el mar— hasta la cresta con picos y collados, `crestas` y `lomas`; los
  picos hasta unos 330 sobre el suelo; hacia dentro baja la mitad, al borde de la pared, de 125 a 205 mas alto junto a los
  picos); por dentro, **la pared a pico** (`frente`: con entrantes y salientes grandes, estrias y barrancos estrechos) con
  pisos de 16 a 34 y repisas de 0 a 2 (`pared`) y un talud de piedras al pie (`talud`); sobre el mar, otra pared
  (`frenteMar`). Se abre donde pasan los rios (gargantas: de la orilla + 14 a + 115) y en los dos **pasos** (`PASOS`, al
  suroeste y al nordeste); la cruzan tres **tuneles** (`TUNELES`, al oeste y dos al norte: de 7 a 9 de ancho y de 7 a 10 de
  alto, el suelo de grava y piedras que baja de fuera a dentro; donde el techo quedaria fino, una zanja abierta; `Columna`
  `tunelSuelo` / `tunelTecho`). **Los pilares** (`PILARES`, 26 en siete grupos: x, z, radio de 12,5 a 25, alto de 119 a 242,
  el suelo y la semilla): contorno irregular con estrias (`contorno`), a pico con repisas, un poco mas estrechos arriba
  (`estrecha`) y la cima redondeada (`tope`). **Las cascadas** (`CASCADAS`, 34: 18 de la pared de dentro, 9 de pilares y 7
  del mar; x, z de la primera columna del agua, hacia la pared, la y de la fuente, la de la poza —`SIN_POZA`: cae al mar—,
  hacia que lado siguen y el ancho: 4 en los muros y 3 en los pilares; el canal del agua se talla recto en la pared y las
  columnas de detras se levantan hasta por encima de la fuente): el agua sale de agujeros de la pared (`Columna.fuente`) y cae
  a pico (`Columna.cae`, el material nuevo
  `AGUA_CAE`: el agua del juego que cae, nivel 8, en `GeneradorContinente.estados`) hasta una poza de 3,3 de radio alrededor
  de las columnas (el agua a
  ras del suelo; el borde, por lo menos a esa altura); alrededor de cada una, la pared lisa (sin repisas ni talud). El agua
  que cae se tine con el color del agua del bioma (con el de la cienaga, oscuro, no se veia en la build 83): alrededor de cada
  cascada, de la poza para arriba, el bioma es `darkcraft:cascada` (en 3D, `FuenteRegiones`; `Terreno.BIOMA_CASCADA`; como la
  cienaga —su cielo, niebla y lluvia: en el cliente cuenta como la cienaga— pero con el agua blanca de espuma). Los
  sitios (pilares, cascadas, tuneles, pasos) se buscaron fuera del juego con herramientas de un rato (con `Terreno.sinMorvos`:
  el terreno sin el muro). Los materiales: las paredes y las repisas con los estratos de la cienaga (`estratos = 4`,
  `ESTRATOS_CIENAGA`: caliza, crema, gris, liquen, musgosa, blanca), las repisas con musgo y hierba encima, lo alto verde
  (hierba verde y musgo), el talud de piedras y grava y el fondo de las pozas de grava (`Columna.morvos`: 1 el muro, 2 un
  pilar, 3 el talud; `repisa`, `cimaPilar`, `poza`). **La vegetacion** (`Vegetacion.morvos`): pinos en lo alto (un bosque) y en
  las repisas, lianas que cuelgan de lo alto de las paredes y de las repisas, helechos, hierba y alguna flor de luna arriba, y
  en los tuneles raices que relucen y hongos de luz; en el suelo de la cienaga, algun hongo de luz (respuesta 18: "un poco").
  **En el cliente** (`client/mapa/BrumaMorvos`): sin shaders, la bruma en lo alto (la particula `bruma_alta`: jirones enormes,
  muy transparentes, sobre las cimas de mas de 184); en las cascadas, bruma y espuma al pie, rocio por la caida y el ruido
  del agua (mas grave cuanto mas alta). **En Luz Áurea**, la bruma en lo alto (una banda de 250 a 330; ver
  `luz_aurea/LEEME.md`). Pruebas: servidor, `Cienaga 10n: ...` (los pilares, lo alto del muro en 8 direcciones, las cascadas
  —agua que cae, fuentes, pozas llenas, fugas 0— y los tuneles); cliente, `cliente_sitio<NN>_cienaga_*` (la pared con su
  cascada, los pilares de dia y de noche, la cascada de un pilar, desde lo alto, el tunel, la pared del mar y el paso;
  `-f plan=sitios:cienaga`).
- **Los arboles aureos pequenos (parte 10l, 1-12-2026; respuestas 34 a 36: "de 60 a 80", "unos pocos alrededor del grande y
  uno en cada region", "dan luz de noche, hojas de oro que caen, raices grandes al pie", "con su toque de transparencia")**:
  `mapa/ArbolesAureos` (solo Java; los sitios, buscados fuera del juego —llanos, en tierra, lejos de rios, caminos, obras,
  grieta, pantano, oasis, huesos y las raices del grande—: seis alrededor del arbol aureo y uno en cada region salvo el
  Corazon y las Simas): tronco de tres hebras que se retuercen (gordo abajo), de seis a ocho raices grandes arqueadas que
  siguen el suelo, cinco a siete ramas y la copa de masas de hojas: por fuera `hojas_aureo_velo` (nuevo: hojas de luz
  translucidas, un vidrio —forma W— con luz 9; en Luz Áurea relucen poco de dia y mucho de noche: su familia, la 10112, y
  su luz en `program/gbuffers_all_translucent.fsh`; con la 10035 de las luces, de dia la copa se quemaba de blanco), dentro
  las de la
  copa del grande y alguna aurea, racimos en el borde. Los
  pinta `GeneradorContinente.arbolitos` (solo en el aire; la corteza pisa las hojas), la lejania (`tramos`) y no crece nada
  dentro (`Vegetacion`, con `cerca`). Las hojas de oro que caen: `AireRegiones` (bajo cada copa a menos de 120). Pruebas:
  servidor `Aureos 10l: ...`; cliente `cliente_sitio<NN>_aureo_*` (la de debajo de la copa busca un sitio entre las raices con
  `ArbolesAureos.corteza`: en la build 65 la camara quedo dentro de una).
- **La Ciudad Portuaria: el terreno (parte 10o, 1-12-2026; respuestas 21 a 48 del formulario de 50, ver `PLAN.md`; en lugar de
  las Gargantas de Hiel, con las mismas semillas: la region `puerto`, relieve `puerto`, colinas suaves)**: `mapa/Puerto` (solo
  Java; lo llama `Terreno.alturaDe` donde pesa la region, despues de Morvos). Todo se mide desde **el frente** (`PUNTOS`: una
  linea a mano por toda la costa de la region, de norte a sur —el pie de los acantilados o el borde de los muelles; los del
  puerto, rectos—, una curva de Catmull-Rom centripeta con puntos cada 6; `frente(x, z, max, o)`: d —+ tierra adentro—, s, zf
  —la z del punto mas cercano: el frente va siempre hacia el sur, asi que zf dice el tramo—, xf y la normal). Los tramos (por
  zf): **los acantilados del norte y del sur** (de unos 190 a pico sobre el mar, `pared` con pisos y repisas; al pie, a ratos,
  unas rocas, `pie`; la pared con canales y espolones que bajan de arriba abajo, `canales`: de 0 a 12 hacia dentro, en la tira
  con su fondo a la altura de la tira y en el mar con rocas; nada en las gradas, junto a las cascadas ni junto al rio), **el astillero** (una tira llana de 100 al pie del acantilado), **el cabo** (un muelle de 18 alrededor) y
  **el puerto**: la tira de 110 a 140 (`TIRA`, 67: el muelle, el mercado y la ciudad baja) y, al norte del rio, **once gradas**
  (`GRADAS`, de 15 en 15; de 9 a 29 de fondo, a veces dos juntas: `borde`) hasta lo alto, con **el cerro del castillo**
  (`CASTILLO_X/Z/Y`, llano a 298, radio 100) sobre la garganta del rio; al sur del rio, el acantilado verde a pico (como la
  imagen). Lo alto (`alto`), a unos 253, mas bajo hacia el Paramo, y tierra adentro baja hasta el diseno (de 650 a 1.500 del
  frente). El mar de delante: la darsena honda (11) delante de las tiras y hondo enseguida delante de los acantilados. **El Rio
  de Hiel** (el ultimo de `RIOS`, sin meandros los ultimos 1.000: `recto`): en lo alto, una garganta honda (`P_GARGANTA`, el
  suelo a 2 del agua, 178) que rodea el cerro del castillo; a 14 del pie del acantilado, **la cascada** (el agua que cae,
  `Sitio.cae` → `Columna.cae`, de 177 a la poza; 112 de alto y 22 de ancho; `cascadaRio` la encuentra) en una alcoba
  (`P_MUESCA`) y el canal por la tira hasta el puerto (el nivel del rio lo pone Puerto: `Sitio.rioNivel`). **Las cascadas**
  (`CASCADAS`, 16, con el formato de las de Morvos; salen de `SITIOS_CASCADAS` al empezar —zf, ancho, lo que baja la fuente—):
  13 de los acantilados caen al mar y 3 del acantilado del puerto y 2 del astillero, en pozas al fondo de la tira; junto a
  cada una la pared recta (`alcoba`). `Terreno.cascadas(c, tabla, puerto)` hace las de las dos tablas. Lo que es cada columna:
  `Columna.puerto` (`P_TIRA`, `P_GRADA`, `P_PARED`, `P_ALTO`, `P_MUESCA`, `P_PIE`, `P_MAR`, `P_GARGANTA`), `grada` (0 la tira, 1
  a 11, 12 lo alto), `puertoD` y `puertoZf` (el tramo). Los materiales: los acantilados y las gradas de **la caliza del
  acantilado** (bloques nuevos, `tools/bloques/acantilado.py`, con color continuo: roca clara rota en facetas —celdas de Voronoi
  movidas por ruido, cada una un plano con su luz; las pequenas de cerca del borde, de la semilla comun y con poco relieve, y
  sin grietas que crucen el borde: si no, se veia la cuadricula—; `caliza_acantilado`, `_veta` —una fila de nodulos de
  pedernal—, `_verde` —matas de musgo por las grietas, con briznas que cuelgan— y `_gris` —las chorreras—; cada variante con
  los 2 pixeles de fuera iguales a los de la comun, `_casar`), repartida por `Terreno.acantilado` (filas de pedernal a trozos
  cada 9 a 16, chorreras grises altas de 2 a 5 de ancho y manchas de musgo de varios bloques: un 8 % y, en el acantilado verde
  del puerto, al sur del rio, un 40 %; el ruido a lo largo de la pared, `z + 0,4 x`), las repisas con hierba y musgo, el pie de
  rocas, la alcoba y la garganta de piedras y grava, la tira y las gradas de hierba (llanas: ahi iran las calles y las casas)
  y el mar de delante de arena blanca (el agua turquesa). El agua que cae de las cascadas, blanca: alrededor de cada una (y de
  la del rio) el bioma es `darkcraft:cascada_puerto` (en 3D, `FuenteRegiones`, como el de Morvos); en Luz Áurea toda el agua
  que cae es espuma blanca (la familia 10113: el agua con `level` de 8 a 15; ver `luz_aurea/LEEME.md`). **La
  vegetacion**: arboles solo en lo alto (`Vegetacion` y `Lejanos.bosqueDe`), hiedra y lianas por los acantilados y matas en
  las repisas (`Vegetacion.puerto`). **Los biomas del mar de delante** (`Terreno.mar`): `darkcraft:bahia` (hasta 230 de la
  costa, el agua turquesa) y `darkcraft:altamar` (azul); para el cielo y el tiempo son de la ciudad (`AireRegiones.deRegion`,
  que hace tambien los del pantano de sangre y las cascadas de Morvos). **El cielo**: nunca llueve (los biomas), sin shaders
  `Cielo` y `Tiempo` (la luz algo calida); con Luz Áurea, **el estilo 9, claro** (el azul de la imagen con cumulos blancos, con
  su dia y su noche y sin niebla: ver `luz_aurea/LEEME.md`): en los ocho pesos la ciudad es el humo (con la hora del reloj) y lo
  suyo lo pasa `CieloVelo` en `velo_datos_e.z`. **En el cliente**: las cascadas, con la bruma, la espuma y el ruido de
  `BrumaMorvos` (la del rio, por todo su ancho y mas fuerte) y **las gaviotas** (`ParticulasAire.Gaviota`, de `aire.py`: la
  silueta en "M", cuatro dibujos del aleteo; vuelan en circulos, aletean y planean; las pone `AireRegiones.gaviotas`, de dia,
  sobre el mar de delante, el puerto y los acantilados). El arbol aureo pequeno de la region, en la ciudad alta (respuesta 48:
  ahi ira una plaza). Pruebas: servidor, `Puerto 10o: ...` (la tira y las gradas a su altura, el castillo, los acantilados,
  las cascadas —que cae, fuentes, pozas llenas, fugas 0—, la del rio, los biomas del mar y que no haya bloques de Minecraft);
  cliente, `cliente_sitio<NN>_puerto_*` (`-f plan=sitios:puerto`). Para verlo sin el juego: `ProbarTerreno alturas` y
  `tools/mapa/vista_juego.py`, o `ProbarTerreno volumen` y `tools/estructuras/vista.py`. **Las obras de la ciudad van en partes
  que vienen** (los muelles y los barcos, la ciudad baja con sus casas, el mercado, la ciudad alta, la catedral, el castillo,
  las murallas y las puertas, el faro y el astillero).

## Fase 3: las obras (empezando por la Prision de Carcava)

Ver `PLAN.md`, "El cielo cubierto y la Prision de Carcava" (las 55 respuestas). Se hizo en la rama `catedral` (respuesta 27:
"primero las vistas") y **se publico el 30-11-2026 (build 54)**, cuando el usuario dijo que si y la quiso "todo junto en la
misma version con todo" (con lo de la build 53).
- **La piedra de Carcava** (`tools/bloques/gotico.py`, "lo mas realista posible"): pintada con color continuo, sin rampa ni
  tramado (cada sillar con su tono y su matiz, cantos gastados con su luz y su sombra, desconchones, juntas hundidas,
  chorretones comunes que siguen de un bloque al de debajo, liquenes, musgo): `carcava` (los muros), `carcava_lisa` (la
  labrada: la de las tallas), `carcava_musgosa`, `carcava_sucia`, `carcava_musgo` (cubierta de musgo), `estatua_carcava` y
  la `hiedra` (forma Y: un manto de hojas de hiedra con sus tallos). `carcava` y `carcava_lisa` con arco, cornisa y rampa.
- **Las tallas** (piedra tallada voxel a voxel, 16 por bloque: "de pixel en pixel"): la forma `*` de `bloques.py` (un
  material por familia: `talla_carcava`, con sus ranuras de textura en `ranuras`), el bloque `bloques/Talla` (propiedad
  `pieza`, de 0 a las que haya: `opciones` en el catalogo; su forma, de los voxeles a la mitad de resolucion), sus voxeles
  `bloques/Voxeles` (`darkcraft/tallas/<familia>.bin`: "DCT1" y cada pieza en tramos) y su modelo en el cliente
  `client/bloques/ModeloTalla` (el cargador `darkcraft:talla`: mallado voraz de las caras libres de cada material, con las uv
  de un bloque normal: casan con los bloques enteros de al lado; las caras del borde se quitan si el vecino tapa). **Cada
  pieza ya va girada** (cada giro que se usa es otra pieza: sale mas barato que una propiedad `facing`, que haria cuatro
  modelos de todas). La catedral usa unas 1.100 piezas (~110.000 caras, unos 20 MB en el juego): vigilar cuantas se anaden.
- **Las obras, sin el juego** (`tools/estructuras`): `obra.py` (una caja del mundo con su paleta; `guardar` escribe
  `darkcraft/estructuras/<nombre>.bin`: "DCE1", la caja, la paleta —0 "#nada": se deja lo que haya; 1 aire— y los tramos de
  cada columna), `talla.py` (el `Lienzo` de alta resolucion mirando al norte —x este, y arriba, z hacia dentro—, `cortar`,
  `girar`, `MundoVox`: donde se juntan las piezas —lo GUARDA de una deja lo que habia— y `volcar` pasa cada celda a su
  bloque o a su talla; las ayudas del plano: `sdf`, `arco_apuntado`, `lobulado`...), `elementos.py` (lo gotico: `ventana`
  —el hueco apuntado con su moldura por la distancia con signo al hueco, la traceria de luces y oculo lobulado y el
  guardapolvo—, `roseton`, `pinaculo`, `contrafuerte`, `cornisa_parapeto`, `imposta`, `zocalo`, `tejado`, `tejado_una_agua`,
  `hastial`, `musgo_encima`), `catedral.py` (la prision: medidas desde el eje `EJE`, la cara de la fachada `ZF` y el suelo
  `F`; `--guardar` escribe la obra y las piezas; despues, `bloques.py` para los modelos de las piezas) e `islas.txt` (la cima
  de cada columna del islote, de `ProbarTerreno`: la loma casa con el terreno de verdad). **Una ventana de un ancho tiene las
  mismas piezas a cualquier altura** (las filas del medio se repiten): usar pocos disenos. **Antes de subir una obra**,
  `python3 tools/estructuras/validar_obra.py src/main/resources/darkcraft/estructuras/<obra>.bin` (que cada estado de su paleta
  exista en los blockstates del mod: el bloque, sus propiedades y sus valores; tiene que dar 0).
- **Verlas sin el juego**: `tools/estructuras/vista.py` + `vista.c` (un dibujante en C: z-buffer, texturas, sombras del sol
  con un mapa de sombras, oclusion de pantalla, niebla; `gcc -O2`, lo compila solo en `/tmp/vista_dc`): `Vista(obra,
  {familia: Familia}).dibujar(png, cam=, mira=)`; `catedral.py --vistas carpeta` saca cinco. Unos 10 s por vista.
- **En el juego**: `mapa/ObrasDatos` lee las obras (`NOMBRES`; sin nada del juego) y `mapa/Estructuras` las pone en
  `GeneradorContinente.llenar` encima del terreno y del arbol aureo (directo en las secciones; si toca el chunk, las alturas
  otra vez); `Vegetacion.decorar` no pone nada en los chunks de las obras ni alrededor. **En la lejania** (DH): `Lejanos.obras`
  pone cada columna de la obra encima del terreno; lo de cada estado de la paleta sale de `Lejanos.lejano` (las tallas, el
  bloque entero de lo que mas hay en la pieza si esta medio llena —`Voxeles.mayoria` y `<familia>.ranuras`, que escribe
  `talla.py`—; escaleras, losas, muros... su material; plantas, luces, rejas y lo pequeno, aire). `Voxeles` no tiene nada del
  juego (la forma de cada pieza esta en `Talla`).
- **La Prision de Carcava** (`catedral.py`): en el islote de la prision (-8250, 8250), una loma natural de 24 sobre la isla
  (con rampas de hierba y peñascos) y encima la catedral (unos 100 de largo, 59 de ancho en el crucero): la fachada al norte
  con la portada central y dos de los lados (arquivoltas y gablete), una galeria de cinco estatuas, el roseton de 11 sin
  vidrio, el hastial con arquillos y su floron, torrecillas ochavadas con corona de pinaculos (sin agujas); la nave de ocho
  tramos con naves laterales, contrafuertes con pinaculos, arbotantes en uno de cada dos, ventanas de dos luces con oculo,
  cornisas con parapeto calado y tejados de pizarra de 2:1; el crucero con sus testeros y la torre del campanario de 17 x 17
  (hueca, una linterna) con pinaculos hasta ~70; el coro de tres tramos y el testero con tres ventanas altas. La escalinata
  de 3 de ancho baja por el norte siguiendo la ladera (tramos de 3 escalones y descansillos, con estatuas talladas a los
  dos lados de cada uno). Hiedra (mas en el lado del norte), cipreses en la isla y hierba seca. Dentro: bovedas de canon
  apuntado con arcos fajones y baquetones en los pilares, el altar mayor en su tarima, bancos, la alfombra raida, antorchas,
  braseros, aranas colgadas, las capillas de los brazos del crucero y lo de una prision (jaulas colgadas, cadenas, huesos);
  debajo de la nave, **la cripta, que es la prision**: una galeria abovedada con ocho celdas de rejas (jergon, cadenas,
  huesos), una capilla al fondo y una escalera que sube a la nave lateral del oeste. La **muralla** del islote (sigue el
  borde del farallon: adarve, almenas, 14 torres) con la puerta al norte (la misma portada) y el camino a la escalinata. La
  **escalera de caracol** en el rincon del sureste del crucero (un machon redondo y peldanos de losas, ocho por vuelta,
  sin barandilla) sube por la linterna hasta el campanario —dos **campanas de bronce** talladas (`campana_talla`, la
  ranura 8 de la familia, `bronce`) colgadas de un yugo de vigas— y hasta una azotea en lo alto de la torre; desde el
  campanario, puertas a los caballetes de los tejados de la nave y del coro. El **camino por el farallon** del este: una
  poterna en la muralla y una sola cuesta de escalones pegada a la pared (tallada donde la roca sobresale, sobre su muro
  donde se mete, con pretil) hasta un **embarcadero** con su noray. La caja de la obra baja hasta y = 58 (por el camino).
  Al pie de la escalinata, la **explanada** (respuesta 39): un llano enlosado de 21 x 13 con pretil, bancos, una cruz de
  piedra y en medio **la fuente** (30-11-2026: "una estatua que echa agua al pilon", 3 x 3): un pilon de 3 x 3 hundido en el
  enlosado (el agua a ras del suelo, de un bloque de hondo) con su borde y un bordillo de losas (5 x 5) y en medio, sobre un
  pedestal, la estatua tallada de una figura con un cantaro de bronce del que cae el chorro (`estatua_aguadora`: el chorro
  va tallado con la **ranura 9** de la familia, `chorro_agua`, la textura animada del agua que corre de `agua.chorro`; en la
  lejania esa ranura cuenta como piedra labrada: `FAMILIAS[...]["lejos"]`); al norte, dos escalones al camino de la
  puerta. **Sin farolas** (30-11-2026: las luces, solo en el puente).
- **El puente** (`puente.py`, obra `puente_carcava`, la hace `catedral.py` despues de la catedral con la **misma
  familia** de tallas: los dos pisos de arcos son las mismas piezas —por eso el musgo de sus lienzos lleva la misma
  semilla—): del islote a los Prados por el eje (x = -8250, de z 8096 a 7685) a la altura de la puerta de la muralla (se
  pisa a 128). Un acueducto de 22 vanos de 18 (pilas de 4, arcos apuntados de 14 de luz: `arco_vano`, con dos roscas, las
  dovelas con sus juntas, el trasdos y el guardapolvo; las jambas, `solo_jamba`, se repiten hacia abajo) en tres pisos: el
  1 (11 de ancho) con tajamares a los dos lados en las pilas que estan en el agua (`tajamar`: cuerpo y sombrerete; por
  debajo del agua, bloques enteros: una talla en el agua dejaria un hueco sin agua), el 2 (9) y la galeria de arquillos
  de 4 cada 6 (7); entre piso y piso, el retallo con su moldura (`retallo`, tres musgos). Encima el tablero de 7 con la
  cornisa y el parapeto calado de la catedral (roto en tres sitios), las luces (30-11-2026, sin farolas: cada dos vanos
  un **brasero de hierro sobre un pedestal** de piedra labrada a un lado y, un vano despues, una **hornacina con velas** en
  el pretil del otro —un templete pequeno con el hueco a la altura del pecho y la cabeza apuntada, el arco de piedra
  labrada, que sale un bloque por fuera sobre una mensula—; y hornacinas con velas en los muros de los pasos de la torre y
  de la puerta) y en medio la **torre de
  puerta** (11 x 12 sobre la pila 9, en el sitio de dos arquillos: mensulas, la portada de la catedral a cada lado, el
  rastrillo levantado, dos pisos con saeteras, una escala, matacanes, almenas y braseros) con los **restos de una
  batalla** alrededor (barricadas quemadas, armas clavadas, escudos, yelmos, huesos, sangre y trozos del parapeto). En
  tierra, la **puerta de los Prados** (dos torres y el adarve, la misma portada al sur y al norte) y, desde su portada del
  norte, **una escalera de piedra ancha con rellanos** que baja a los Prados (30-11-2026, el formulario; antes un terraplen
  de tierra con rampas: "muchas rampas"): 9 de ancho, tramos de seis escalones de piedra de Carcava y rellanos de tres (el
  de arriba y el de abajo, de cuatro), maciza desde el suelo, con un pretil de un bloque a cada lado (albardilla en talud en
  los tramos y de losas en los rellanos), un zocalo de piedra labrada y, en cada rellano, dos braseros sobre pedestales y
  por fuera dos contrafuertes rematados en talud (`escalera`, 38 filas de 127 a 106). Alrededor, hierba y flores en el
  suelo natural (`plantas`). El estribo de la isla, macizo desde la roca. Lo que queda por debajo del
  terreno o en el agua se deja (`enterrar`). Las alturas del terreno, de `puente_fondo.txt` (como `islas.txt`, de una
  prueba de `Terreno`: el suelo de cada columna, tambien bajo el agua, y una "a" si hay agua encima).
- **Las olas** (`client/mapa/Olas`): en toda la costa, donde el mar toca tierra o piedra mas alta, rompe una ola cada
  pocos segundos (cada trozo con su fase): el borbollon de espuma (`rompiente`, particula nueva de `aire.py`), gotas,
  bruma contra los farallones y anillos en el agua.
- **Las ruinas (parte 10f, 30-11-2026; el formulario de 40 preguntas, 1 a 10)**: la prision, la muralla y el puente
  abandonados, "medio en ruinas" y "todo igual de roto". `tools/estructuras/ruinas.py` (`Ruina`, sobre la obra ya hecha):
  `vaciar` / `boquete` / `derrumbe` (mascaras ruidosas), `escombros` (lomas de sillares con losas y rampas encima hacia el
  vecino mas alto: se sube andando; en el agua, anegadas), `rellenar` (un hoyo de escombros hasta una superficie), `apagar`
  (casi todas las luces fuera), `bordes` (**piezas rotas**: los sillares al borde de lo quitado pasan a una talla desconchada
  por la cara libre; seis dibujos por cara y piedra, que se repiten), `quitar_ranura` (la fuente sin el chorro),
  `descabezar`, `raices` y `hiedra_colgante`. En `catedral.py` (`RUINAS`, `Catedral.ruinas`): cuatro agujeros en el tejado y
  la boveda de la nave y el coro y tres en las naves laterales (escombros con pizarra y vigas debajo), la torre medio caida
  (alta al oeste; la campana del este en el suelo del crucero), tres brechas en los muros, bancos fuera o rotos, cinco tramos
  de muralla caidos y seis torres rotas, almenas sueltas, la fuente rota y seca (sin el chorro, la estatua sin cabeza),
  cuatro estatuas caidas (tumbadas boca arriba), raices y hiedra que cuelga. En `puente.py` (`Puente.ruinas`): el vano 13
  caido al mar con un paso de tablones (`madera_gris_losa` arriba) sobre dos vigas (`viga_gris`), la mitad del este del vano
  18 caida, un hundimiento del tablero en el vano 5 lleno de escombros (se baja y se sube), cuatro tajos de dos (saltos), el
  pretil caido en seis tramos mas, lo de arriba de la torre de puerta y de una torre de la puerta de los Prados roto, la
  escalera de los Prados con el pretil a trozos y una esquina hundida, y las luces casi todas apagadas. **Las ruinas se hacen
  despues de las dos obras** (`main`): asi las piezas nuevas (~100) van al final de la familia y las de antes no cambian de
  numero (si cambiaran, las tallas de los mundos ya hechos se verian con otra pieza; se comprueba comparando las piezas).
  Capturas `cliente_prision<NN>_ruina_*`. Para verlas en un mundo ya hecho hay que crear uno nuevo (las obras se ponen al
  generar los chunks).
- **Las piezas**: ~2.400 en la familia (la catedral ~1.740, el puente ~550, las ruinas ~100); cada una ~80 caras en el juego.
- **La Ciudad Portuaria: los bloques de la ciudad y el puerto (parte 10p, 1-12-2026; respuestas 25, 26, 29-32 y 45 del formulario
  de 50)**. **Los bloques** (`tools/bloques/ciudad.py`, con color continuo como `gotico.py`): el sillar claro de la ciudad
  (`sillar_puerto`, con arco y cornisa: `PIEDRAS_ARCO`) y el musgoso, las losas del muelle, el adoquinado (`adoquin`: adoquines
  de granito abombados con la luz de arriba a la izquierda, motas de mica y feldespato y juntas de arena con briznas), el tejado
  de pizarra azul (`pizarra_azul`: hiladas de piezas que tapan la de debajo, el canto con luz, su sombra, cada pieza con su tono,
  alguna esquina rota y liquen), el enlucido de cal y cinco entramados de cal y roble oscuro (`entramado`: vigas de 12 en cada
  borde —con el bloque de al lado, de 24— hundidas en la cal, con su veta, su bisel, su sombra y las clavijas; marco, cruz,
  diagonal, poste y travesano); el estandarte de la ciudad (forma `d`, `diseno="puerto"`: azul con la cenefa de oro y el arbol
  aureo, **ondea**: 16 fotogramas en los que los pliegues corren y la cola se mece, `estandarte()`) y lo del puerto (forma `%`,
  `ciudad.modelos()`, que `bloques.adornos()` junta con los de `adornos.py`; sus texturas, `ciudad.sueltas()`, con las animadas
  en `ANIM`): toldos de puesto (rojo, azul, verde y ocre: la lona a rayas abajo del todo del bloque —asi descansa en lo alto de
  los postes de debajo— y el faldon de ondas, que cuelga por debajo) y de pared (la lona inclinada 22,5 desde la pared, el
  faldon y dos varillas), el noray (con una vuelta de cuerda), el rollo de cuerda, la red colgada, la caja de pescado y el
  gallardete (una banda que **ondea**, 16 fotogramas, hasta bloque y medio del asta). **La obra** (`tools/estructuras/puerto.py`,
  `puerto_muelles`, que pone el generador: `ObrasDatos.NOMBRES`): encima del terreno del puerto, que lee de
  `puerto_terreno.npz` (de `ProbarTerreno puerto salida.bin.gz x0 x1 z0 z1` y `Terreno(...).guardar()`: **si cambia el terreno
  del puerto, sacarlo otra vez y volver a hacer la obra**): el muelle (el paramento de sillar desde el fondo de la darsena,
  musgoso hasta el agua; la albardilla de losas y el paseo de adoquines hasta 15 del frente; norays cada 9 y escaleras de
  hierro al agua cada 60, anegadas por debajo del agua), las orillas del canal del Rio de Hiel de piedra y dos puentes (pilas
  cada 6, el tablero a la altura de la tira, la cornisa y el pretil), ocho pantalanes de madera gris (5 de ancho, de 34 a 46 de
  largo, el tablero de bloques a la altura del muelle sobre pilotes de viga cada 4 con sus traviesas, norays, cajas, rollos de
  cuerda y una farola en la punta), puestos del pescado a los dos lados de la raiz de cada pantalan (mostrador, postes en las
  esquinas y toldo de 5 x 2), el rompeolas desde la punta del cabo (macizo, con pretil por el mar abierto, escollera de pedregal
  y norays) con el faro en la punta (una torre redonda que se estrecha al subir, impostas, la galeria sobre canecillos con su
  pretil, la linterna de 5 x 5 de vidrio con el fuego dorado —`brasero_sagrado`— y el tejado conico de pizarra azul con su
  gallardete) y farolas por el paseo cada 16. `Obra.unir()` (en `obra.py`) une los muros, las vallas (solo con vallas), los
  paneles de vidrio y las rejas con lo de al lado, como el juego al ponerlos (el generador los pone tal cual). El mercado grande
  y las casas iran con la ciudad baja. Pruebas: servidor, `Puerto 10p: ...` (la obra en el mundo igual que en su fichero en 160
  columnas al azar, bloque a bloque; el fuego del faro; lo que pone; sin bloques de Minecraft); cliente, `cliente_sitio<NN>_
  puerto_faro`, `_faro_noche`, `_pantalan` y `_puestos` (`-f plan=sitios:puerto`). Verlo sin el juego: el terreno con
  `ProbarTerreno volumen` y la obra encima, con `tools/estructuras/vista.py`.
- **La Ciudad Portuaria: la ciudad baja (parte 10q, 1-12-2026; respuestas 25, 27, 32 y 45 del formulario de 50)**. **Los bloques**
  (`tools/bloques/casas.py`, con color continuo): las maderas pintadas de azul, verde y rojo (`madera_azul/_verde/_roja`:
  bloque, escalera, losa, valla, puerta y trampilla: las puertas y los postigos), el entramado con la tornapunta al otro lado
  (`entramado_puerto_contra`, la figura `contra` de `ciudad.entramado`), **la ventana emplomada** (`ventana_puerto`: un adorno
  `%` con la opcion `v` —la clase `bloques/Ventana`, propiedad `encendida`—: el vidrio metido 3,5 en la pared, el marco de
  roble con su parteluz; de noche se enciende sola con los ticks al azar —el vidrio ambar a plena luz, `<id>_encendida`, y luz
  10—, unas no se encienden nunca y otras se apagan pasada la medianoche, `Ventana.toca`; sin avisar a los vecinos, asi lo
  colgado delante no se cae; su forma llega a la cara de fuera: si no, las jardineras no tenian donde agarrarse; en Luz Áurea,
  la luz naranja encendida y vidrio apagada), las jardineras de geranios y de petunias (de pared, colgadas bajo la ventana),
  **la glicinia** (`glicinia`, lo que cuelga, forma G; `hojas_glicinia`, forma O; `glicinia_pared`, la que trepa, forma Y), **el
  remate de las chimeneas** (`remate_chimenea`: la losa y dos cañones de barro; la opcion `h` de los adornos echa el humo de
  chimenea por lo alto de sus cajas altas: la particula `humo_chimenea` de `Fuegos`, en el cliente `ParticulasFuego.HumoChimenea`,
  grande y larga, sube y se la lleva el viento de `AireRegiones`), el farol de pared (luz 14) y los letreros de la taberna, la
  pescaderia, la panaderia y la herreria (colgados de un brazo de hierro, de lado a la pared). **Las casas**
  (`tools/estructuras/casas.py`, `Casa`): la planta baja de piedra clara (la puerta pintada, ventanas con postigos, el farol
  junto a la puerta; las tiendas con el escaparate, el mostrador, el toldo, el letrero y el genero en la calle), de 1 a 3 pisos
  de entramado (o de piedra con impostas, o enlucidos) con el voladizo de 1 sobre las cabezas de las vigas, ventanas de 2 de
  alto con postigos y jardineras, el tejado de pizarra azul empinado (el hastial a la calle, a 2 por 1, o el caballete a lo
  largo, a 1 por 1; aleros solo donde no hay vecino), la ventana del desvan y la viga de la polea, la chimenea con su hogar y
  su fuego, la escalera de mano por todos los pisos y los muebles (la mesa con sillas y velas, estanterias, alacenas,
  barriles, el farol del techo, la alfombra; arriba la cama con su arcon y la mesita, la mesa junto a las ventanas, un cuadro o
  un espejo; en el desvan, cajas, sacos y paja); la glicinia en algunas, estandartes de la ciudad entre las ventanas del piso de
  arriba (sin postigos en ese piso) y gallardetes en la punta de algunos hastiales. **La obra** (`tools/estructuras/ciudad_baja.py`,
  `puerto_ciudad`, la pone el generador despues de `puerto_muelles` y sin pisar nada de ella): todo medido desde el frente
  (`d`), seis filas de casas (la del muelle, de 16 a 26, con tiendas y tabernas que dan al paseo; y de dos en dos, espalda con
  espalda con un callejon, las de la calle mayor —27 a 33—, la del medio —56 a 62— y la de atras —82 a 88—), las calles que
  bajan al muelle frente a cada pantalan, **la plaza del mercado** (frente al pantalan del medio: la fuente, puestos con
  toldos, bancos y farolas), pozos y farolas en los cruces, los huertos de atras con frutales y setos; unas 660 casas. Los
  puentes del canal de la calle mayor y la del medio (en `puerto.py`). Pruebas: servidor, `Puerto 10q: ...` (la obra en el mundo
  en 10 chunks —`obraEnMundo`: **en pocos chunks**, en la build 92 la prueba de la 10p con 160 columnas al azar dejo al
  servidor sin memoria al guardar—, lo que hay en la obra, las ventanas encendidas de noche y apagadas de dia y sin bloques de
  Minecraft); cliente, `cliente_sitio<NN>_puerto_calle_mayor`, `_casas_muelle`, `_plaza`, `_ciudad_norte`, `_taberna`,
  `_dormitorio` y de noche `_calle_noche`, `_casas_noche` y `_tejados_noche` (en los sitios del puerto las ventanas se ponen
  como tocan con `Ventana.actualizarAlrededor`). Verla sin el juego: el terreno con `ProbarTerreno volumen` y las dos obras
  encima con `tools/estructuras/vista.py`.
- **La Ciudad Portuaria: las gradas (parte 10r, 2-12-2026; respuestas 25 y 27 del formulario de 50: "las casas que suben por
  la ladera, como en la imagen")**: `tools/estructuras/gradas.py` (obra `puerto_gradas`, despues de `puerto_ciudad`) sobre las
  once gradas de `mapa/Puerto` (de 82 a 237, de 15 en 15): en cada una la fila de casas al borde (`Casa` con `base` —la altura
  de su grada—, `cara` al oeste, a la calle de la grada, y `vista_atras`: la fachada de atras, la que se ve desde el mar, con
  todas sus ventanas, postigos y flores y sin puerta), la calle empedrada hasta el pie del muro de la grada de arriba, el pretil
  en el borde donde no hay casas, farolas y **escaleras de piedra** de grada en grada (y tres desde la tira, detras de la ciudad
  baja, a la primera): pegadas al muro, de 3 de ancho, subiendo hacia el sur con el relleno de piedra hasta el muro, el pretil
  por fuera y el rellano a la altura de la de arriba, cuyas casas dejan el paso libre. Unas 330 casas. El terreno, de
  `alto_terreno.npz` (de `ProbarTerreno puerto ... 10600 11300 -4700 -3200`, mas ancho: hasta lo alto; `Terreno` guarda ahora
  `g`, la grada de cada columna). `Casa` ya no tiene la altura del suelo fija (`base`; la planta baja empieza en `base + 1`)
  y nunca pone una ventana detras de la escalera de mano (iba agarrada a ella). Pruebas: servidor, `Puerto 10r: ...` (la obra
  en el mundo en 8 chunks, chimeneas, escalones, farolas, ventanas y estandartes en la obra, sin bloques de Minecraft);
  cliente, `cliente_sitio<NN>_puerto_gradas_casas`, `_gradas_calle`, `_gradas_escalera` y `_gradas_noche`.
- **La Ciudad Portuaria: la ciudad alta, al sur del rio (parte 10s, 2-12-2026; respuestas 25, 29 y 48 del formulario de 50:
  "la ciudad alta de piedra con muchas torres, tejados de pizarra azul en punta, banderas", "el arbol aureo en una plaza")**:
  `tools/estructuras/ciudad_alta.py` (obra `puerto_alta`) en lo alto, sobre el acantilado verde, de la garganta del rio hacia
  el sur, todo medido desde el borde del acantilado (`dB`): **el mirador** (el pretil en el borde, el paseo enlosado con bancos
  de cara al mar y farolas, y cuatro **atalayas**, torres redondas de 4 a 5 de radio y 26 a 34 de alto), las filas de casas
  (`Casa` de piedra la mayoria, con su `base` a lo mas alto del terreno debajo, los cimientos de piedra hasta el terreno y un
  escalon delante de la puerta si la calle queda mas baja; la del mirador da al mar y tiene `vista_atras`; las demas, de dos
  en dos espalda con espalda cada 33) y **muchas con una torre redonda en una esquina** (`tools/estructuras/torres.py`,
  `Torre`: el cilindro de sillar con su zocalo en talud, pisos de tablas cada 5 con la escalera de mano, ventanas emplomadas a
  los cuatro vientos, la imposta y el tejado conico de pizarra azul a 2 por 1 con el pinaculo y un gallardete, o un adarve con
  almenas), las calles de adoquines a la altura del terreno, las que cruzan de este a oeste y la avenida del arbol (del mirador
  a la plaza), el pretil de la garganta y **la plaza del arbol aureo** (el arbol pequeno de la region, en (10840, -3640): nada
  a menos de 40 de el —sus raices llegan a 38,5—; su jardin de hierba tal cual, el murete con cuatro entradas a 40, el anillo de
  losas hasta 53 con bancos de cara al arbol y farolas, y las casas alrededor). Unas 470 casas y unas 100 torres. Pruebas:
  servidor, `Puerto 10s: ...` (la obra en el mundo en 8 chunks, chimeneas, gallardetes, bancos, farolas, ventanas y
  estandartes en la obra, la corteza del arbol aureo en su chunk —que la obra no lo pise— y sin bloques de Minecraft); cliente,
  `cliente_sitio<NN>_puerto_alta_mirador`, `_alta_vista`, `_alta_plaza`, `_alta_avenida` y `_alta_noche`.
- **La Ciudad Portuaria: la catedral (parte 10t, 2-12-2026; respuestas 25 y 26 del formulario de 50: "la catedral", "con un
  nivel de detalle extremo")**: `tools/estructuras/catedral_puerto.py` (obra `puerto_catedral`, despues de `puerto_alta`) al
  oeste de la plaza del arbol aureo, con la fachada de cara a el (al este) en el eje de la avenida (z = -3640) y el suelo en
  252; las medidas como las de la Prision (`catedral.py`) pero girada un cuarto de vuelta (dx de lado a lado, + al sur; dz
  desde la cara de la fachada hacia dentro, + al oeste: `CatedralPuerto.W`, `girar_props`, `libre`, `en_muro`). La piedra
  tallada es la familia nueva **`talla_puerto`** (`talla.FAMILIAS`: 1 la piedra labrada de la ciudad —`sillar_puerto_liso`,
  nueva, `ciudad.t_sillar_puerto_liso`, con arco y cornisa—, 2 el sillar, 3 el musgoso, 4 la pizarra azul, 5 el hierro, 6 el
  oro, 7 el marmol de las estatuas, 8 el bronce y **de 10 a 14 las vidrieras**); las piezas de la Prision se reutilizan
  (portadas, torrecillas, coronas, arbotantes, hornacinas, estatuas, campanas: con otra familia salen con la piedra clara).
  **Las tallas con vidrio**: `elementos.ventana(..., vidrio={...})` y `roseton(..., vidrio=True)` ponen vidrieras en lo
  abierto (en el plano de la traceria: `colores_vidriera`, como las de Chartres: el fondo, la orla por dentro del borde y
  medallones cada dos bloques —asi las filas del medio se siguen repitiendo—); en el catalogo, `translucidas` (las ranuras de
  vidrio) va a cada modelo de la talla y `client/bloques/ModeloTalla` las pone en su propia capa translucida (un
  `CompositeModel` con la capa de la piedra y la del vidrio: la cara de la piedra que da al vidrio se pinta; la del vidrio que
  da a la piedra o a otro vidrio, no). Lo que hay: dos torres de 13 x 13 (portadas de los lados, ventanas altas con vidrieras,
  el campanario abierto con dos campanas, lancetas, la cornisa con su parapeto, torrecillas con coronas en las esquinas) con
  **agujas de pizarra azul talladas** (`aguja`: piramides que se cierran un bloque cada 8 filas —las piezas se repiten cada 8
  y la aguja mas pequena son las mismas piezas que lo de arriba de la grande—, aristas de piedra con cardinas, cuatro
  lucarnas y el remate de oro); la portada mayor con su parteluz y su estatua, la galeria de cinco estatuas, el roseton de
  vidrieras y el hastial; la nave de seis tramos (arcada, triforio ciego, claristorio, ventanas de dos luces con vidrieras,
  contrafuertes con pinaculos y un arbotante en cada uno, cornisas con parapeto, tejados de pizarra azul tallados); el crucero
  con sus testeros (portada, roseton y hastial) y la **linterna** (17 x 17, hueca: sus vidrieras, por encima de los
  caballetes de los tejados, alumbran el crucero) con su aguja; el coro de tres tramos y la cabecera plana con la gran ventana
  de tres luces (9 x 25); por dentro, bovedas con fajones y baquetones, el ajedrezado de marmol, el mosaico del crucero,
  bancos, la alfombra roja, aranas doradas, tapices, apliques, la pila del agua bendita, el pulpito (tallado), las capillas
  de los brazos y el presbiterio con sus gradas, el altar dorado, candelabros, el trono, el atril y el incensario; delante,
  el atrio con la escalinata a la plaza. Unas 2.500 piezas (~200.000 caras en el juego: vigilar cuantas se anaden; cada
  diseno en cada orientacion son piezas distintas). Pruebas: servidor, `Puerto 10t: ...` (la obra en el mundo en 6 chunks, lo
  que hay en ella, el suelo de la nave y sin bloques de Minecraft); cliente, `cliente_sitio<NN>_puerto_catedral`, `_lado`,
  `_nave`, `_roseton`, `_crucero` y `_noche` (`-f plan=sitios:catedral`). Verla sin el juego: `catedral_puerto.py --vistas
  carpeta [--solo 1,2]`.
- **La Ciudad Portuaria: el castillo (parte 10u, 2-12-2026)**: el de la 10u (en el cerro, con el alcazar, el palacio y la
  capilla) se rehizo entero en la parte 12h (ver abajo, "12h1"); `castillo.py` es el nuevo.
- **La Ciudad Portuaria: las murallas, las puertas y los puentes (parte 10v, 2-12-2026; respuestas 26 y 47 del formulario de 50:
  "las murallas y las puertas", "el rio cruza la ciudad con puentes")**: `tools/estructuras/murallas.py` (obra
  `puerto_murallas`, despues de `puerto_castillo`; **no pisa nada de las obras de antes**: `AJENAS`, las gradas, la ciudad
  alta, la catedral y el castillo, leidas de sus ficheros —`leer_obra`—: si cambian, volver a pasarla) en lo alto: **la
  muralla del norte** (`NORTE`: de la torre del noreste del castillo baja por la ladera del cerro y sigue por z = -4290 hasta
  el acantilado) y **la del sur** (`SUR`: del borde de la garganta al sur por x = 10668, al oeste de la catedral, y al este por
  z = -3382 hasta el acantilado del sur). La muralla (`Lienzo`: para cada columna, lo lejos a lo largo `s` y el desvio hacia
  fuera `o` del tramo mas cercano —fuera es lo contrario de `CENTRO`—; el adarve en cada s, lo mas alto del terreno de la
  seccion + 11, con escalones de 1 —escaleras en el adarve—): el cuerpo de 5 de sillar, el adarve de losas, la cornisa que sale
  por fuera (`_cornisa` mirando fuera: su vuelo esta arriba) con el pretil y las almenas encima (dos merlones con albardilla y
  un hueco), el murete de dentro, el talud de dos hiladas por fuera y musgo abajo; escaleras de subida por dentro
  (`escalera_subida`, con su pretil). **Torres** cada ~48 (`torres_de`; la mitad fuera, macizas hasta el adarve, que las cruza
  por un paso de 2: las celdas con -1,6 < o <= 0,4; dos pisos con ventanas, saeteras de barrotes, la escalera de mano, un farol
  colgado y el cono de pizarra azul con su gallardete o almenas; 33 en total). **Las puertas del oeste y del sur** (`puerta`:
  el cuerpo de 13 x 13 mas alto que el adarve con su cornisa y almenas, el paso abovedado de 5 x 8 con las caras de piedra
  labrada, las puertas abiertas, el rastrillo levantado, el escudo y dos estandartes por fuera, faroles por dentro, la sala de
  encima con su escalera al tejado y dos torres gordas por fuera, `torre_puerta`; la muralla deja su hueco: `huecos`). **Los
  puentes de la garganta** (`puente`, en x = 10802 —el del castillo— y 10958, de borde a borde: `bordes_garganta`): 9 de ancho,
  un arco de medio punto que nace en las paredes de la garganta (la clave 5 por debajo del tablero, a 251), la parte de abajo
  con losas donde la curva lo pide, la rosca de piedra labrada que sale un bloque de las caras, la cornisa, el tablero de
  adoquines con su pretil, farolas y estandartes. **Los caminos** (`camino`: enlosados sobre el terreno): de la cuesta del
  castillo al puente y del puente a las calles de la ciudad alta; **el paseo del borde de la garganta** del uno al otro (a 7
  del borde, con su pretil, bancos y farolas: `paseo`, `bancos_paseo`); de las puertas a la ciudad alta y hacia fuera. Unos
  155.000 bloques. Pruebas: servidor, `Puerto 10v: ...` (la obra en el mundo en 6 chunks, lo que hay en ella, el tablero de los
  dos puentes y el hueco de debajo del arco, sin bloques de Minecraft en el chunk de la puerta del oeste y en el del puente);
  cliente, `cliente_sitio<NN>_puerto_murallas_oeste`, `_oeste_dentro`, `_sur`, `_adarve`, `_puente`, `_puente_tablero`,
  `_garganta`, `_norte` y `_noche` (`-f plan=sitios:murallas`). Verlas sin el juego: `murallas.py --vistas carpeta`.
- **La Ciudad Portuaria: los barcos (parte 10w, 2-12-2026; respuestas 33 a 36 del formulario de 50: "unos 10 barcos, galeones y
  barcas", "que se mecen amarrados", "que se pueda subir")**: un barco son dos cosas. **Lo que se ve** lo dibuja el cliente
  meciendose: el **ancla** (`bloques/Barco`, el bloque `darkcraft:barco[diseno, facing]`: invisible, sin choque, con su
  entidad `BarcoEntidad`; la caja de dibujo es todo el barco) en la cubierta, y `client/bloques/RenderBarco` (un
  `BlockEntityRenderer`, asi lo ven los shaders y la sombra) dibuja el barco de su diseno (`Barcos.DISENOS`: galeon,
  carabela, barca, bote) girado hacia la proa y meciendose (balanceo, cabeceo y vaiven alrededor del pivote, la linea del
  agua; cada uno con su fase): los bloques del diseno pasados a caras una vez (las de sus modelos, sin las que tapa otro
  bloque del barco; capas solida, recortada y translucida con las hojas de entidades del atlas de bloques) con la luz de
  cada cara mirada cada segundo en el mundo (la de la celda de delante de la cara y la de encima), y lo del `.txt`: los
  **palos** (cajas largas con la textura de las vigas: masteleros, vergas, el baupres), las **cuerdas** (dos planos finos
  cruzados: obenques con sus flechates, estays, brazas, escotas) y las **velas** (una rejilla de bloque en bloque con el
  lino que se hincha por el medio y abajo y respira un poco). Las mallas se rehacen al recargar los modelos
  (`ModelEvent.BakingCompleted`). **Lo que se pisa**, quieto: el **casco invisible** (`bloques/Casco`: `casco` entero —tapa:
  asi el agua de al lado no pinta sus caras—, `casco_losa`, `casco_escalera` y `casco_luz`, la luz de los faroles) donde el
  diseno tiene algo con choque, y aire en lo hueco (la bodega no se llena de agua); el vaiven es de 1 a 3 grados: los pies casi
  no se separan de la cubierta que se ve. Sin objetos ni pestana (`Barcos`, su propio registro). **El generador crea la
  entidad del ancla** (`Estructuras.pintar`: si no, el cliente no la tendria y no dibujaria el barco; las de los arcones se
  siguen haciendo solas). Los disenos (`tools/estructuras/barcos.py`, `Diseno`: una obra pequena con el ancla en (0, 0, 0),
  la proa al norte y estribor al este; `Casco`: la forma —la proa afilada y lanzada, la popa con su espejo, la panza redonda
  con escaleras del reves en el pantoque y el recogimiento de arriba—, `hacer_casco`): **el galeon** (36 de largo, el castillo
  de proa y la toldilla de dos pisos con la galeria de ventanas, el estandarte y los faroles; azul con molduras de oro y las
  portas rojas; tres palos, cuatro velas cuadras, la latina de la mesana y la cebadera, el mascaron de oro y las anclas), **la
  carabela** (26, roja, tres latinas y una cuadra), **la barca** (11, verde, una latina, cajas de pescado y remos) y **el bote**
  (7, rojo, con sus remos); se guardan en `darkcraft/barcos/<nombre>.bin` y `.txt`. **Los amarres** (`AMARRES`, la obra
  `puerto_barcos`, despues de todas): once barcos junto a los pantalanes (de la obra del puerto, `raices`), con la proa al
  mar, el costado a dos del pantalan y una pasarela de tablas de la orilla del pantalan a la borda. En la lejania, el casco
  invisible es madera negra (`Lejanos.lejano`). Pruebas: servidor, `Puerto 10w: ...` (los disenos, las 11 anclas, la obra en
  el mundo, la entidad del ancla del primer galeon, el casco bajo su cubierta, la bodega seca y sin bloques de Minecraft);
  cliente, `cliente_sitio<NN>_puerto_barcos_galeon`, `_bahia`, `_cubierta`, `_galeon_sur`, `_barca`, `_carabela` y `_noche`
  (`-f plan=sitios:barcos`). Verlos sin el juego: `barcos.py --vistas carpeta` (los palos, cuerdas y velas, como bloques).
- **La Ciudad Portuaria: el astillero (parte 10x, 2-12-2026; respuestas 25 y 26 del formulario de 50: "el astillero", "con un
  nivel de detalle extremo")**: `tools/estructuras/astillero.py` (obra `puerto_astillero`, despues de `puerto_barcos`) en la tira
  de al pie de los acantilados del norte (el tramo del astillero de `mapa/Puerto`; el terreno, de `astillero_terreno.npz`: de
  `ProbarTerreno puerto ... 10500 11300 -5200 -4400`), que **no pisa nada de la obra del puerto** (10p: `Astillero.ajeno`, en
  `pon`; lo que pone bloques por su cuenta, como las torres, va por `_Mascara`). La costa, recta en diagonal, se hace **en dientes
  de sierra**: cinco bandas de 26 (`ZA`, `PASO`; la calle de 7 al norte y la nave de 19) y cada una tierra hasta `xe` (lo mas al
  este de la costa en su banda: lo que era mar se rellena de piedra desde el fondo, el paramento). **Las atarazanas**: cinco
  naves de piedra en bateria escalonada (80 de largo y 17 de ancho por dentro, muros de 67 a 81) con su zocalo, contrafuertes
  cada 8 con ventanas de barrotes entre ellos, la imposta, la cornisa, el tejado de pizarra azul a 1 por 1 con el entablado de
  madera por dentro (escaleras del reves) y las cerchas (tirante, pendolon y pares) con faroles; el hastial del mar con el arco
  apuntado de 15 de luz (sale el barco con sus castillos) y el escudo; el de tierra con el porton de dos hojas (bandas de
  hierro, el postigo), el oculo y el escudo. **Las gradas**: de cada nave una rampa de losas con las dos anguilas de madera
  que baja 1 cada 3 hasta 55, maciza hasta el fondo (lo de debajo del agua, anegado). **Los barcos en obra** (`ETAPAS`, con la
  forma del casco de `barcos.Casco`, la popa al mar): la quilla con la roda y el codaste y tres cuadernas; el esqueleto de
  cuadernas cada 2 con las vagras; el forro hasta la linea del agua; el casco forrado con los baos y parte de la cubierta; y
  el galeon acabado (los bloques del diseno, sin palos); con picaderos, anguilas, puntales y andamios (postes, tablones y la
  escala). Dentro, troncos, tablones y vigas contra los muros, un tronco en caballetes, la plantilla de una cuaderna trazada
  en el suelo, bancos, barriles, el caldero de la brea y serrin. **Las gruas de rueda** (`grua`: la plataforma, la rueda de pisar
  de lado al brazo, el caballete, el mastil, el brazo con su tornapunta y la cuerda con la carga) en la calle de cada banda, con
  el brazo sobre la darsena. **El dique de armamento** al sur de la ultima nave (68 de largo) con **el galeon que se apareja**
  (el diseno nuevo `galeon_armando` de `barcos.py`: `galeon(velas=False)`, los palos y la jarcia sin velas; el 4 de
  `Barcos.DISENOS`; lo dibuja el cliente meciendose) y la grua grande de arbolar. Y en el patio: **la cordeleria** (92 de
  largo, abierta por los lados, la rueda del cordelero, caballetes y las cuerdas tendidas), **la veleria** (arriba las velas
  extendidas), **el aserradero** en la poza de la cascada del norte (la rueda de agua con sus paletas en un canal que sale de
  la poza y dentro la sierra con su bastidor, el carro con el tronco y el serrin), **la herreria de las anclas** en la poza del
  sur (el martinete con su rueda, la fragua con la chimenea, yunques y anclas), dos **almacenes**, la **casa del maestro**, **el
  patio de la madera** (pilas de troncos, tablones y vigas y fosos de aserrar), **la puerta del astillero** (la muralla del
  acantilado al agua con el paso del muelle entre dos torres) y farolas. **El barrio de los pescadores** (`pescadores.py`, en la
  misma obra, en la punta del noroeste): la calle de canto rodado con dos filas de casas (`casas.Casa` enlucidas o de piedra, de
  una o dos plantas, amuebladas, con redes colgadas en las fachadas), la plazuela con el pozo y la cruz, la ermita con su
  espadana (la campana cuelga de una cadena bajo el arco), la ribera con tendederos de redes, bancos y genero, el varadero (la
  rampa que baja al agua desde 6 antes de la orilla, con muretes y el agua hasta el nivel del mar; una barca subida y un bote
  en caballetes: los bloques de sus disenos, quietos, `estampar`), el ahumadero con su chimenea y el embarcadero de madera con
  dos barcas y dos botes amarrados (los dibuja el cliente meciendose). **Bloques nuevos** (`tools/bloques/atarazana.py`): la
  cuerda tendida (forma Z, en el reparto de la cadena del juego), el serrin y la lona extendida (alfombras, forma A) y la pila
  de tablones (columna). Pruebas: servidor, `Puerto 10x: ...` (la obra en el mundo en 6 chunks, lo que hay en ella, el ancla
  del galeon del dique —el diseno sin velas y su entidad—, el agua del canal del aserradero y sin bloques de Minecraft en el
  chunk de la nave del medio y en el de la rueda; las cinco anclas, la campana y las redes); cliente,
  `cliente_sitio<NN>_puerto_astillero_mar`, `_grada`, `_nave`, `_esqueleto`, `_galeon`, `_grua`, `_serreria`, `_cordeleria`,
  `_veleria`, `_puerta`, `_noche` y `_pescadores` (y `_calle`, `_ermita`, `_varadero`, `_embarcadero`, `_noche`)
  (`-f plan=sitios:astillero`).
  Verlo sin el juego: `astillero.py --vistas carpeta [--solo 1,2]` (sin los barcos que dibuja el cliente).
- **La Ciudad Portuaria: los campos y las aldeas (parte 10y, 2-12-2026; respuesta 23 del formulario de 50: "el resto de la
  region: campos y aldeas")**: `tools/estructuras/campos.py`, tres obras en lo alto detras de la ciudad (despues de todas; el
  terreno, de `campos_terreno.npz`: de `ProbarTerreno puerto ... 9700 10700 -5600 -2700`): `puerto_campos_oeste` (el arrabal de
  la puerta del oeste: el camino real con farolas desde donde acaba el de la muralla, la calle de casas —`casas.Casa` de cara
  al este o al oeste, con sus huertos detras—, la plaza allanada con el pozo, el crucero, bancos y farolas, el meson, la
  iglesia —la nave con contrafuertes y ventanas con su arco, la portada de parteluz con el guardapolvo, el escudo y el oculo;
  dentro el presbiterio con el altar, las velas, el tapiz y el atril, los bancos, la alfombra, las pilas y las aranas—, el
  campanario con el chapitel y la campana y el cementerio con lapidas y cipreses; y la granja: la casa, el pajar, el corral
  con el abrevadero, almiares, la lena y el pozo), `puerto_campos_molinos` (cuatro molinos de viento sobre la garganta del
  rio —`Torre` de cal sobre su zocalo, la caperuza de pizarra, la puerta, las aspas de varas girando y el palo de gobierno;
  dentro la piedra del molino— y la aldea del molino con la plazuela de la fuente, la panaderia, la herreria y el meson) y
  `puerto_campos_norte` (el puente de la garganta en x 10150, un arco rebajado de borde a borde con la rosca, la cornisa, el
  pretil, la cruz y farolas, y la aldea del norte con la ermita de espadana). Los campos (`Area.campo`): cercados por un muro
  de piedra seca, un seto o una valla que siguen tambien los caminos y lo de alrededor (los de al lado comparten la cerca) con
  la cancela hacia la aldea; de trigo con amapolas, cebada, barbecho, arados, huertas, vinas en espaldera, olivares (el
  tronco de fresno y las hojas de sauce), frutales, lino en flor, flores doradas y prados con almiares y chozos; robles sueltos, y las plantas del prado en lo demas. `Area.Y` es la cima de cada
  columna (las plazas la allanan y lo de despues la ve allanada). **La vegetacion del mundo, cerca de los campos**: su margen
  es 4 y no 24 (`ObrasDatos.Obra.margen`): ponen sus propias plantas y arboles hasta el borde de su caja y con 24 quedaba
  alrededor una franja pelada. Pruebas: servidor, `Puerto 10y: ...` (las tres obras en el mundo en 3 chunks cada una, lo que
  hay en ellas, la piedra de un molino, la campana, el tablero y el hueco del puente, sin bloques de Minecraft en el chunk de
  la plaza y en el de un molino); cliente, `cliente_sitio<NN>_puerto_campos_*` (`-f plan=sitios:campos`). Verlo sin el juego:
  `campos.py --vistas carpeta [--solo 1,2]`.
- **La Ciudad Portuaria: los campos de toda la region (parte 10z, 2-12-2026; respuesta 23: "el resto de la region: campos y
  aldeas"; la region tiene unos 21 km2, de x 5.475 a 11.275)**: `mapa/Campos` (solo Java): tierra adentro, un mosaico de
  parcelas —las celdas de Voronoi de unas semillas sobre una rejilla de 60 movidas al azar—, cada una con su cultivo
  (`REPARTO`: trigo, cebada, barbecho, arado, prado, olivar, vina, lino, flores, huerta, frutales y bosquete) y cada lindero
  con su cerca (muro de piedra seca, seto o valla: la sale del par de parcelas, asi es la misma de los dos lados; el lindero
  son las columnas de la parcela de clave mas baja que tocan otra, tambien en diagonal: una linea que siempre se toca por los
  lados) con una cancela donde pasa por el punto medio de las dos semillas; y las sendas, las lineas del cero de dos ruidos de
  720 (`senda`: lo lejos de la linea, el ruido entre su gradiente). `Terreno.materiales` lo mira en cada columna de la region
  (no en la ciudad, los acantilados, los caminos, las orillas, lo empinado —pendiente 0,55—, cerca de los rios, en las cajas de
  las obras —`ObrasDatos.enCaja`, con 6 de margen— ni junto a los arboles aureos pequenos) y lo apunta en la columna
  (`campo`, `lindero`, `cerca`, `filasX`, `muroEnZ`, `campoBorde`, `campoEsquina`, `campoSx/Sz`); lo labrado lleva la tierra
  (hileras de tierra y tierra cuarteada en el arado, la huerta y la vina; manchas en el barbecho), asi el mosaico se ve tambien
  de lejos; las sendas, tierra con grava. `Vegetacion.campos` pone las cercas (y en algunas esquinas un roble), lo que crece
  (espigas con amapolas, hierba dorada, lino, flores doradas, las hileras de la huerta, las vinas en espaldera, malas
  hierbas), los olivos y frutales en marco real (`olivo`, `frutal`), los bosquetes de robles y fresnos y un almiar en medio de
  los prados; despues une los muros, las vallas y las cancelas con lo de al lado (`Block.updateFromNeighbourShapes`, tambien
  los de los chunks de al lado). En los campos no salen los arboles de la region (salvo en los prados), tampoco en la lejania
  (`Lejanos.bosqueDe`; en los bosquetes, 0,5). **Las aldeas de tierra adentro** (`campos.py`, `Aldea` y `ALDEAS`: cuatro obras
  `puerto_campos_aldea_*` de 340 x 340 —el vado, junto al Rio de Morvos, la del oeste, la del sur y la alta, al norte—; el
  terreno de las cuatro, de `aldeas_terreno.npz`, que junta `guardar_terrenos_aldeas` de `ProbarTerreno puerto` en sus cajas;
  tierra adentro `p` es 0 y `Area.alto` lo acepta, salvo el cauce y la orilla): la calle mayor de norte a sur que sigue como
  camino hasta el borde de la caja, la plaza allanada con la fuente o el pozo, el crucero, bancos y farolas, la iglesia de cara
  a la plaza con su campanario (o la espadana) y el cementerio, unas 66 casas con sus huertos (el meson, la herreria y la
  panaderia), dos granjas y los campos de alrededor como un mosaico de parcelas (`Area.parcelas`: Voronoi como los de fuera,
  con `cultivar`, lo de `campo` en unas celdas cualesquiera). Pruebas: servidor, `Campos 10z: ...` (en 6 x 6 chunks junto a
  8000, -4200: las columnas de cada cultivo, los muros donde tocan y unidos, las cancelas, lo que crece, olivos, fardos y sin
  bloques de Minecraft; y las cuatro aldeas en el mundo, lo que hay en ellas y la campana de cada una); cliente,
  `cliente_sitio<NN>_puerto_campos_mosaico`, `_trigo`, `_olivar`, `_vina`, `_bosquete`, `_tarde` y `_aldea_vado`,
  `_aldea_*_plaza`. Desde arriba sin el juego: `ProbarTerreno trozo salida.png x z lado` (con `Campos` en el `javac`).
- **La Ciudad Portuaria, rehecha (desde el 2-12-2026 por la tarde; el formulario de 40, ver `PLAN.md`)**. **Parte 11a, los
  barcos nuevos** ("hechos en Blender pero estilo Minecraft", "nada de ventanas levitando ni vallas sin sentido", "meciendose
  y alguno navegando", "solo la cubierta", "unos 11", "maximo detalle"): `tools/blender/barcos3d.py` hace cada barco como un
  **modelo de voxeles de 1/8 de bloque** (`Modelo`: la rejilla con la paleta `MAT` —textura, capa, si reluce y la veta: el eje
  que sigue la veta de la madera—; el casco con `Forma`, a 1/4 de bloque y a 1/2 bajo el agua, con su piel pintada en franjas,
  las cintas que sobresalen por todo el contorno, la borda roja por dentro y la cubierta de tablas; las piezas: portas —la
  mitad abiertas con su canon—, puertas y ventanucos metidos en los mamparos, ventanas de la galeria con su arco, balaustradas
  torneadas, el escudo de popa, faroles, garitas, el espolon con su enjaretado, el mascaron pixel a pixel —`LEON`—, mesas de
  guarnicion con vigotas, cofas, vergas, anclas, el bote, cabrestante, campana, rueda...) y lo de aparte como en la 10w (palos
  inclinados, cuerdas con su detalle —0 siempre, 1 a media distancia, 2 de cerca: los flechates—, velas y banderas; las velas
  pueden llevar un emblema encima: `textures/barco/vela_*.png`). Las texturas propias en `textures/barco/` (`texturas()`: las
  tablas largas de los cascos —negras, cinta, cubierta, azules, rojas y verdes con la pintura gastada—, el oro viejo y los
  emblemas). `python3 tools/blender/barcos3d.py --guardar [--texturas] [--solo galeon,...]` escribe en
  `darkcraft/barcos/`: `<nombre>.barco` (gzip, "DCB2": la caja, la paleta y las caras ya juntadas en tres detalles —1/8, 1/4 y
  1/2 de bloque; rectangulos del mismo material de hasta 4 bloques, `caras()`—), `.txt` y `.casco` (el casco invisible, celda
  a celda: `casco`, `losa`, `escalera` con hacia donde sube, `luz` y `aire`). Los disenos: `galeon`, `carabela`, `barca`,
  `bote`, `galeon_armando` (sin velas) y `galeon_obra` (sin palos, en la grada del astillero) —el orden de `Barcos.DISENOS`—.
  **En Blender**: `a_blender(M, base_url)` arma el barco con sus texturas (bajadas de GitHub, de un commit: asi no hay cache) y
  sirve para revisarlo con vistas. **En el juego**: `client/bloques/RenderBarco` lee el `.barco` y dibuja cada material con su
  **textura suelta que se repite** (`client/bloques/TexturaBarco`: fuera del atlas, con mipmaps; las uv son las del mundo) con
  el detalle segun la distancia (56 y 140; uno menos en la sombra de los shaders) y la luz de cada vertice de la celda de
  delante de su cara (si esta dentro del casco invisible, la de al lado: lee el `.casco`), mirada cada segundo; las banderas,
  del atlas (animadas). El ancla (`Barco`) tiene ahora `quieto` (no se mece: en tierra) y `ruta` (1 a 3: navega por
  `Barcos.RUTAS`, elipses en el mar hondo de delante del puerto; el ancla, enterrada en el fondo a x 11400,
  `Barcos.ANCLAS_NAVEGAN`; se tumba un poco con el viento; `Barcos.pruebaSegundos` para las pruebas). **Los que navegan los
  dibuja una entidad solo del cliente** (`bloques/BarcoNavegante`, la pone `client/bloques/ClienteBarcos` cada segundo por cada
  ancla cargada, quieta en el centro de la ruta con una caja de dibujo de toda la ruta; `RenderBarco.dibujarNavegante` calcula
  donde va el barco): dibujados por el ancla (build 114), no se veian cuando el trozo del ancla, bajo el fondo, no habia estado
  a la vista (el juego solo dibuja lo de las entidades de bloque de los trozos que ha montado). **El costado, recto entre cintas**
  (`Forma(escalones=)`: el recogimiento seguido a 1/4 de bloque hacia escalones en cada fila y el costado se veia roto; ahora se
  mete 1/4 justo encima de cada cinta o moldura, que tapa el escalon). `casco_seco`: el casco de los barcos en tierra (no tapa lo de al lado). `tools/estructuras/barcos.py` ya solo pone
  los barcos (`poner_barco(o, nombre, ax, ay, az, proa, quieto=, ruta=, en_tierra=)`, del `.casco`), los 9 amarrados con su
  pasarela (por las filas `PASARELA` del barco, sin mesas de guarnicion) y las 3 anclas de los que navegan (`NAVEGAN`): la obra
  `puerto_barcos`; el astillero pone el `galeon_obra` en la grada y los pescadores la barca y el bote en tierra, quietos.
  Pruebas: servidor, `Puerto 10w: ...` (los `.barco` con sus tres detalles, las rutas por agua honda, 12 anclas —3 navegan—,
  el casco del primer galeon) y `Puerto 10x` (8 anclas en el astillero); cliente, `cliente_sitio<NN>_puerto_barcos_*`
  (`-f plan=sitios:barcos`: tambien los que navegan, el de la grada, el del varadero, la proa y la popa).
  **Parte 11b, los bloques de las casas nuevas** (`tools/bloques/rustico.py` y `tejados.py`): las vallas de troncos torcidos
  (forma `(`: `FenceBlock` con tres postes y tres lados al azar: varas atadas con cuerda, tablas clavadas y rotas), las puertas
  herradas de roble, negra y verde y la de iglesia tallada (forma `)`: `DoorBlock` con sus modelos: pernios, clavos, cerradura y
  aldaba por fuera; travesanos y tornapuntas por dentro), las ventanas emplomadas con postigos (`ventana_rombos[_verde/_azul/
  _roja]`) y la alta con parteluz y arco (`ventana_alta_abajo/_arriba`; las dos se encienden de noche), muebles (silla alta,
  escritorio, velas derretidas, candelabro de mesa, libros, mapa, pan y queso, jarra y copas, estante, vasijas, barril en su
  burro, armas), camas con dosel, telaranas de rincon y colgantes, el polvo (una capa translucida a ras del suelo) y el carro.
  **Los tejados lisos** (respuesta 17: "lisos, sin escalones"): forma `<` (`<id>_tejado`) de las pizarras azul, negra y con
  musgo: una placa de pizarra a 2 por 1 de medio bloque de grueso en vertical, con el envigado de madera debajo
  (`tejado_envigado`); cada columna ocupa tres celdas (`nivel` 0, 1, 2 = k -1, 0, 1 desde el pie de la columna); `facing` hacia
  donde sube; `forma` recta, interior (limahoya: max) o exterior (limatesa: min); `relleno` no, macizo o el muro de debajo
  (carcava, sillar, cal, madera: en el hastial y el alero el muro llega justo a la placa). La forma `>` (`<id>_chapitel`, azul y
  negra): el chapitel macizo a 4 por 1 (nivel 0 a 3). Todo sale de `tejados.py` (regiones convexas recortadas por bandas de w:
  la pizarra, el envigado, los cantos y las juntas entre celdas, con su cara de corte; las uv de la cuesta, m veces la textura
  por columna) como **modelos del cargador `darkcraft:poligonos`** (`client/bloques/ModeloPoligonos`: caras sueltas de 3 o 4
  puntos con sus uv, su normal y su cara de corte; sirve para cualquier cosa: tambien la telarana del rincon), cada estado su
  modelo ya girado; la forma para chocar la calcula `bloques/Tejado` con las mismas cuentas. Para un tejado, la altura en las
  esquinas de cada columna (el maximo de los volumenes: dos aguas o cuatro; las buhardillas son otro dos aguas que cruza: las
  limahoyas salen solas) y de las cuatro alturas, la pieza (2 esquinas altas: recta; 1: exterior; 3: interior). `ver_modelo.py`
  los dibuja y `validar.py` los mira (textura, rango, uv, cara del reves). **El plan `bloques:<id>`** de la prueba del cliente
  (`gh workflow run build.yml -R ferranxd7/dark_craft --ref RAMA -f plan=bloques:valla_troncos`): el muestrario entero y las
  capturas solo de los materiales desde ese (de cuatro en cuatro, cada uno de cerca y, de noche, los que dan luz),
  `cliente_bn<NN>_...`. (`shapely` no hace falta.)
  **Parte 11c, las casas goticas** (`tools/estructuras/gotica.py`, `Casa`: respuestas 12 a 23; coordenadas `a` a lo largo de
  la fachada, `v` hacia dentro, `Marco`): de 2 o 3 plantas (la baja de 6, las demas de 5) y el desvan; la planta baja de piedra
  (tres piedras a manchas: `PIEDRAS` gris/clara/oscura, con su labrada para esquinas, impostas a ras y jambas) y arriba piedra,
  entramado (que vuela 1 sobre la calle, con las cabezas de las vigas) o cal; la puerta herrada (doble en las grandes) con su
  **arco tallado** (`arco_puerta`, la familia `talla_casas`: jambas con baqueton, el arco apuntado con su moldura y el timpano);
  ventanas altas abajo y en el primer piso y emplomadas arriba (con postigos solo si estan sueltas), nunca junto a la puerta;
  **el tejado liso** (`Tejado`: volumenes de dos aguas, la pieza de cada columna de las alturas de sus esquinas en el mundo;
  hastiales escalonados de piedra o alero; las buhardillas, otro dos aguas que cruza; los lados pegados a otra casa, sin alero),
  la chimenea (el hogar en cada planta con sus jambas de labrada y la campana, el canon por encima del tejado), canecillos bajo
  los aleros, gargolas al pie de los hastiales escalonados y **la torrecilla** volada en una esquina (2 x 2 desde el primer
  piso sobre mensulas, ventanas y su chapitel); por dentro **la escalera de tramos de ida y vuelta** en su caja (los huecos de
  los forjados por donde daria la cabeza), el tabique con su paso y su puerta, la bajada a **la bodega** (cuatro peldanos de
  piedra bajo el tramo de vuelta) y **los cuartos** de cada tipo de casa (`CUARTOS`: sala, cocina, dormitorio, estudio,
  biblioteca, taberna, forja, tienda, salon, armeria, almacen...): los muebles contra las paredes (lo alto, nunca delante de
  una ventana), la mesa con sus sillas en medio, **lo pequeno siempre encima de algo** (respuesta 21), lo colgado (tapices,
  cuadros, apliques, estantes, armas) y las aranas; sin encerrar nada (`_conexo`: todo el suelo libre se comunica) y como mucho
  el 42 % del suelo con muebles; telaranas en los rincones y polvo a manchas; el desvan con trastos. Lo de fuera (`fachada`):
  el farol junto a la puerta, el letrero, los toldos y el genero de las tiendas, posadas y herrerias, jardineras, glicinia y
  los estandartes de las mansiones. **Las ruinas** (`arruinar`, con `ruinas.Ruina` y las piedras de `PIEDRAS_ROTAS`): `ruina`
  1 hiedra, 2 agujeros en el tejado y en el suelo del desvan con lo caido debajo, 3 sin tejado ni la planta de arriba (una
  linea rota), el suelo roto, montones y hierba; los bordes, piezas rotas.
  **Parte 11d, la ciudad nueva** (`tools/estructuras/urbe.py`, el motor, y `ciudad_gotica.py`, los barrios; respuestas 10, 11,
  14 y 18): **calles en curva** (`Urbe.calle`: Catmull-Rom y su ancho; a una altura fija o siguiendo el terreno suavizado),
  **plazas**, **parcelas** a los dos lados de cada calle (cada casa mira a la calle, a la direccion de las cuatro mas cercana,
  y se mete lo que haga falta: en las curvas las fachadas quedan en escalones), **pasadizos** (entre dos casas seguidas con un
  hueco de 1 a 3: la boveda apuntada tallada, `arco_paso`, y un cuerpo de piedra encima), **patios y jardines** con arboles,
  pozos y **vallas de troncos** (`cercas`), **lo de las calles** (`mobiliario`: farolas, barriles, bancos, carros, fardos, la
  fuente y los puestos del mercado, pozos, cruces, estatuas y arboles en las plazuelas, sin simetria) y lo roto (el 58 % de
  las casas algo roto). Tres obras con la misma familia (se generan juntas: `python3 tools/estructuras/ciudad_gotica.py
  --guardar`, y despues `bloques.py` para los modelos de las piezas): **la ciudad baja** (`puerto_ciudad`, la tira: la calle
  mayor, la del medio y la de atras —cruzan el canal por los puentes de `puerto.py`, d 27-33, 56-62 y 82-88—, las bajadas al
  muelle frente a los pantalanes, la plaza del mercado y plazuelas; ~290 casas), **las gradas** (`puerto_gradas`: en cada grada
  la calle al pie del muro y las casas al borde, las escaleras de `gradas.py`; ~130) y **la ciudad alta** (`puerto_alta`: el
  mirador con su pretil y atalayas, la avenida del arbol, la calle real del puente nuevo a la puerta del sur, la del puente
  viejo, la del oeste y otras, la plaza del arbol aureo —el anillo de losas con el murete del jardin, bancos y farolas; nada a
  menos de 41 del arbol—; ~260). En total ~680 casas (antes ~1.460: "la mitad"). Pruebas: servidor, `Ciudad 11d (baja)`,
  `(gradas)` y `(alta)` (`CiTest.ciudadGotica`); cliente, `cliente_sitio<NN>_puerto_ciudad_*` (`-f plan=sitios:puerto_ciudad`).
  **Parte 11e, las murallas de la ciudad mas guapas** (`murallas.py`; respuestas 27 y 28: "muy lisas, las torres pequenas, las
  puertas"; "contrafuertes y talud, estandartes y braseros, hiedra y piedra de varios tonos"): la piedra de varios tonos (`tono`:
  cada sillar uno de los de una mancha —el claro, el musgoso, el de Carcava, el sucio, el gris—), el talud de tres escalones
  (hasta 5 de alto), contrafuertes cada 9 que acaban en talud, estandartes de la ciudad cada 27 en la cara de fuera y en cada
  torre, hiedra que cuelga, braseros en el adarve cada 22 y a los lados de las puertas, las torres mas grandes (radio 6 y 15 de
  alto; las de las puntas 7 y 19) con matacanes (la cornisa que sale bajo la losa de arriba) y las de las puertas (radio 6) a
  los lados del cuerpo, que ya no lo tapan.
  **Parte 11f, la muralla de la region** (respuestas 29 a 35: "por todo el borde de tierra", "de 25 a 35 de alto", "torres
  redondas y cuadradas mezcladas, cada 200, mas grandes en las esquinas", "pocas puertas y enormes", "vieja, con algun tramo
  roto"): la linea, las torres, las puertas, los tramos rotos y donde la cruza el rio salen de `tools/mapa/muro.py`
  (`DatosMuro.java`, no tocar a mano: el borde de la region con las de tierra 55 hacia dentro, simplificado en 16 tramos rectos
  de la costa del sur a la del norte, 13.639 de largo; las puertas, `PUERTAS`, y el cruce del rio, `CRUCES_RIOS`, son puntos
  buscados con el terreno de verdad —llano y a la misma altura a los dos lados; el agua de verdad, con sus meandros—). La pinta
  `mapa/MuroRegion` (solo Java; desde el tramo recto mas cercano: `s` a lo largo y `o` de lado, + fuera): el adarve a
  `ya(s)` (lo mas alto del terreno a +-8 mas 25 a 35, llano sobre las torres, las puertas y el rio, y que no cambie mas de 2 por
  bloque: por el monte sube y baja en escalones de 1 y de 2, como la Gran Muralla), el cuerpo de 8 de grueso, almenas,
  cornisa, pretil, braseros, el talud de tres escalones, contrafuertes cada 15, estandartes y hiedra; la piedra a manchas
  (Carcava, sucia, sillar gris, oscuro y algo del claro) y musgosa abajo; 64 torres (redondas de radio 8 con cono de pizarra
  azul o almenas, cuadradas de 15 con garitas; las de las esquinas, de 11 y 21), huecas por encima del adarve, que las cruza,
  con pisos cada 7, su escala de mano, saeteras y matacanes; tres puertas (el cuerpo de 31 x 24, el paso de 11 x 17 con el
  arco apuntado y su rosca de piedra labrada, las hojas abiertas, el rastrillo levantado, la sala de encima, dos torres
  conicas grandes a los lados y las rampas de adoquines a 1 por bloque hasta el suelo); 16 subidas al adarve por dentro
  (escaleras pegadas a la cara con su pretil y el hueco del pretil del adarve); cinco tramos rotos (la muralla casi hasta el
  suelo y los escombros a los dos lados, por los que se pasa); el rio pasa por debajo de un arco con su reja (anegada en el
  agua). La pone `GeneradorContinente.muro` (con sus estados, `muroEstados`); `Vegetacion.muro` une sus escaleras y barrotes
  con lo de al lado y no hay arboles a menos de 22 ni plantas en el aire; `Terreno.materiales`, sin campos a menos de 18; la
  lejania, `MuroRegion.tramos` (de cerca bloque a bloque; hasta 16 por columna, mas gorda; mas lejos, nada). Probar sin el
  juego: `ProbarTerreno muro` (el adarve, las puertas, las torres y lo que tarda: ~0,5 ms por chunk) y `ProbarTerreno volumen`
  (escribe la muralla aparte en `<salida>.muro`: x y z material direccion). Pruebas: servidor, `Muro 11f: ...` (en la puerta
  del Paramo el paso libre, su suelo y lo que hay, el adarve en s 1500, la escala de una torre, el tramo roto y el rio);
  cliente, `cliente_sitio<NN>_puerto_muro_*` (`-f plan=sitios:muro`; los numeros de las camaras salen de MuroRegion: si cambia
  la muralla, sacarlos otra vez).
  **Parte 11g, los caminos** ("de tierra con grava", de las puertas a la ciudad): en `CAMINOS` de `continente.py` (despues
  `exportar.py`): el del Paramo sigue hasta la puerta del sur de la muralla y la aldea del sur; de la puerta del sur de la
  ciudad (10950, -3364) a la aldea del sur, de ahi a la del oeste, de esta a la puerta de Vael y fuera, al vado, a la aldea alta
  y a la puerta del norte y fuera; cada uno llega a la punta de la calle de cada aldea (su obra sigue con la suya). **Sin vaiven
  en las puertas ni en los cruces** (`Terreno.caminosFijos`: a menos de 40 de ellos el camino va recto por su linea).
  **Parte 11h, los animales** (respuestas 36 a 39 y "algo mas": "gaviotas, jabalies y aguilas", "de verdad y que se puedan
  cazar", "solo en esa region", "en Blender pero basandose en el Minecraft, no ultra realista"; "sonidos realistas"). **Los
  modelos** (`tools/blender/animales3d.py`): cubos al estilo de Minecraft colgados de un esqueleto (`Hueso` con su pivote,
  `Cubo` con su sitio en la textura desplegada en caja como los del juego, `texOffs`, a 2 pixeles de textura por pixel del
  modelo) y sus animaciones (`Anim`: claves de giro —grados, modo XZY— y de posicion por hueso): la gaviota (vuelo, planeo,
  posado, andar, graznido, picoteo), el aguila (vuelo, planeo, picado, posado, grito, garras) y el jabali (andar, correr,
  olfatear, hozar, embestida; los colmillos son huesos aparte). `--texturas` pinta `textures/entity/gaviota, aguila, jabali,
  jabali_viejo y jabali_rayon`. **En Blender** (el del usuario, por el MCP): `codigo_blender(nombre, url)` arma el animal (un
  Armature con un hueso por pieza, todos hacia +y sin roll —asi el giro de cada hueso es el de la pieza—, los cubos colgados de
  sus huesos con sus uv, la textura bajada de GitHub de un commit y una accion por animacion con curvas Bezier; Blender 5 va
  por capas: `action_slot`) y se revisa con vistas; `codigo_exportar(nombre)` muestrea las curvas a 20 por segundo e imprime el
  JSON (comprimido con zlib y en base64 para pasarlo), y `--importar animal fichero.json` lo pasa a los ejes del juego (x = x,
  y = 24 - z, z = y; los giros (ex, -ez, ey); comprueba que los pivotes de Blender son los del modelo) en
  `assets/darkcraft/animales/<animal>.json` (no tocar a mano). **En el juego** (`com.darkcraft.fauna`; `Fauna` los registra con
  sus sonidos y atributos): `Ave` (la gaviota y el aguila: vuela en circulos —cada tick, la velocidad hacia un punto del circulo
  un poco por delante, con un giro maximo—, aletea al subir y a ratos y planea el resto, se posa en lo que mas vale de unos
  sitios al azar —la gaviota, lo alto y el agua, donde flota; el aguila, lo mas alto—, anda un poco, se va si se asusta o le
  hacen dano; el estado va al cliente y las animaciones sueltas con eventos), `Gaviota`, `Aguila` (caza gaviotas en picado y
  ataca tres veces al jugador que le hace dano; muy herida, huye) y `Jabali` (un `Animal`: hembra, macho o viejo —`ponerTipo`:
  vida, golpe, empujon— y los rayones; huye de la gente, hoza, embiste si le atacan —los machos y las hembras con crias; el
  grupo acude— dos o tres veces y se va; el viejo, siempre); `Poblador` los pone cada 2 s alrededor de cada jugador que esta en
  la region o cerca (solo en los biomas de la Ciudad Portuaria: `Fauna.enLaRegion`), las gaviotas sobre todo junto al frente,
  el aguila tierra adentro y los jabalies sobre tierra o hierba fuera de las obras; se van solos a mas de 96. En el cliente
  (`client/fauna`): `DatosAnimal` lee el JSON (la capa del modelo y las animaciones), `ModeloAnimal` suma las animaciones con
  un peso (cada tick de Blender, un valor; entre uno y otro, la recta) y `ModelosFauna` mezcla las de cada animal segun lo que
  hace (los pesos los pone el animal cada tick en el cliente; las aves se ladean en los giros y suben o bajan el pico:
  `ClienteFauna.DibujoAve`). Las gaviotas de particulas de la 10o, solo de lejos (de 75 a 155). **Los sonidos, los nombres y lo
  que sueltan** (`python3 tools/fauna/fauna.py [--vista carpeta]`: sintetizados —una nota con su temblor y subarmonicos por
  un filtro de formantes que cambian, mas el aire—, en OGG con ffmpeg; `sounds.json`, los nombres y subtitulos en los idiomas
  y el botin de `loot_tables/entities`: plumas, carne y cuero del juego de momento). Pruebas: servidor, `Fauna 11h: ...` (una
  gaviota que vuela y se posa, un aguila que caza una gaviota, un jabali que embiste a un zombi quieto, el poblador en la bahia,
  en los campos y en los Prados —ninguno— y lo que suelta un viejo); cliente, `cliente_sitio<NN>_puerto_fauna_*` (el jugador
  como espectador y los animales puestos poco antes: `ClientCiTest.faunaSitio`; `-f plan=sitios:fauna`).
  **Parte 11i, las puertas de las iglesias** (respuesta 26: "de madera oscura tallada"): `puerta_iglesia` (de la 11b) en la
  catedral (las 16 hojas de sus portadas), la capilla del castillo, las iglesias y ermitas de los campos y de las aldeas
  (`campos.py`, `iglesia`) y la ermita de los pescadores; al volver a sacar esas obras solo cambiaron las celdas de las puertas
  (y la campana y los lingotes del castillo, que ya tienen su `facing`); la familia `talla_puerto`, igual. Su madera, de nogal
  oscuro con el relieve marcado (`rustico.tallada`: con la madera negra y el relieve flojo, en la build 125 se veian como
  agujeros negros a la sombra de las portadas). Y dos huecos tapados: encima de las puertas de la capilla del castillo (el
  timpano: se veia la capilla por dentro) y detras del arco de la puerta de la ermita de los pescadores; y el parteluz de la
  capilla y de las iglesias de los campos, de piedra entera (era un muro, mas estrecho: a sus lados quedaban rendijas). Pruebas: servidor,
  `Puerto 10t` (16 o mas) y `10u` (4 o mas); cliente, `cliente_sitio<NN>_puerto_puertas_catedral`, `_capilla`, `_iglesia` y
  `_ermita`.
  El plan `sitios:` acepta varios trozos con "+" (`-f plan=sitios:puertas+fauna_viejo`; con comas no: portablemc parte por
  ellas los argumentos de Java).
- **Arreglar lo roto (partes 12a a 12f, 3-12-2026; el formulario de 60, ver `PLAN.md`)**. **12a, el agua de los barcos**: el
  casco invisible bajo el agua va anegado (`Casco` con `waterlogged`) y sin tapar (`noOcclusion`: si no, el agua de al lado no
  pintaba sus caras y se veia "un rectangulo raro" alrededor del barco); la linea de flotacion en la superficie del mar
  (`Barcos.AGUA` 63,9; el ancla, `barcos.altura_ancla`); las pasarelas sin escalones de un bloque (`barcos.pasarela`: losa o
  peldano segun la borda; si va por encima del tablero, empieza encima de su orilla). **12b, nada flotando**:
  `tools/estructuras/flotantes.py` junta las obras en el orden del generador (`ORDEN`, `CARCAVA`) sobre el terreno de los
  `*_terreno.npz` (y `islas.txt`, `puente_fondo.txt`) y busca los trozos que no tocan nada que llegue al suelo (6 vecinos; lo
  vegetal tambien por las aristas; los barcos no cuentan), los tejados lisos con alguna de las tres celdas de su columna sin
  poner (ni tapada por un bloque entero), lo que va de pie sin nada debajo (`DE_PIE`) y lo de dos bloques partido (puertas,
  ventanas altas, camas): `python3 tools/estructuras/flotantes.py [obra ...] [--todo] [--ruta=obra=fichero]`, **tiene que dar
  0 antes de publicar**. Y `flotantes.asentar(obra, cimas, apoyos)` en cada generador (al final): lo partido o sin apoyo se
  cae (se quita) y lo que cuelga de una cadena sin techo sube con su cadena hasta lo primero de encima
  (`cimas_de`, `cimas_rejilla`, `obra_de_bin`; `ASENTAR_VER=1` dice que quita). Lo arreglado en los generadores: en las casas
  goticas el alero no vuela sobre la casa de al lado ni donde ya vuela el de otra (`Casa(ajeno=, reclamar=)`, `Urbe.techo`), los
  pasadizos no pisan el alero, con el voladizo el suelo de la fila de la fachada de abajo y el muro bajo el tejado, las
  buhardillas y los hastiales en la fachada volada (`Casa.vf`), las telaranas colgadas solo bajo techo, sin islas de hojas en
  los arboles; el chapitel de los campanarios macizo, el chozo unido por las caras, los almiares hasta el suelo, el palo de los
  molinos en escalera de dos; las puertas de las murallas con los lados del paso macizos bajo la boveda; el astillero con las
  cuadernas, el forro, las llantas (`anillo`) y las tornapuntas unidas por las caras; el escudo de la puerta del castillo.
  **12c, las entradas** (regla 6): `tools/estructuras/entradas.py` mira cada puerta (la mitad de abajo) a lo largo de su
  `facing`, por los dos lados: el umbral, el rellano (llano a la altura del umbral, sin nada que estorbe —`COSA`—, con dos de
  alto libres), y por fuera hasta 3 celdas que se siga andando sin saltar (como mucho medio bloque; un desnivel de uno, solo
  con un peldano de escalera bien puesto: bajando, la celda de antes es el peldano con lo alto hacia la puerta) y sin
  agujeros; por dentro, el rellano y que no haya un agujero justo detras; y los pasos de las puertas grandes (dos hojas
  abiertas a los lados) por el medio, 14 por cada lado: `python3 tools/estructuras/entradas.py [obra ...] [--todo]`. Y en los
  generadores, antes de `asentar`: `entradas.suavizar` (en las calles y caminos de pavimento —`SUAVIZABLE`—, encima de la
  celda que queda un bloque por debajo de otra, un peldano de su material hacia la de arriba o una losa) y `entradas.arreglar`
  (el rellano a la altura del umbral, quitando lo que estorba —muebles, vallas, escombros, lo colgado a la altura de la cabeza,
  ramas—, con su relleno debajo, y por fuera peldanos de uno en uno hasta el suelo: un tramo solo se empieza en las 3 celdas
  que mira la herramienta, pero el que se empieza se acaba —hasta 8—, en lugar de plantas, vallas y cosas, con el relleno
  hasta el suelo). En los campos, delante de la fachada de cada casa no puede caer un huerto (`Area.huertos`), la puerta de
  atras de las casas (`casas.Casa(puerta_atras=)`) solo si detras el suelo queda a la altura del de la casa (tres de fondo),
  con la franja de detras libre y la cancela del huerto delante, y la escalinata de las iglesias empieza con un rellano; la
  escalinata de la catedral, con el primer peldano a la altura del atrio; el talud del faro se abre delante de su puerta; los
  escombros de la calle, nunca delante de una puerta.
  **12d, los animales donde tocan** (respuestas 52 a 54 y regla 8): cada ave vuela en su sitio (`Ave.ajustarCentro`: el centro
  de cada circulo nuevo se mueve hasta alli) y se posa donde dice `valorPosadero` (ahora con el sitio). **Las gaviotas**
  (`Gaviota.zona`, `tope`): sobre el mar de delante de la costa (hasta 140 del frente) y, en el puerto, el cabo y el astillero,
  hasta el paseo del muelle (12 del frente: las casas empiezan a 16); delante de los acantilados, solo el mar; se posan solo en
  los barcos (`casco*`, lo que mas les gusta), los norays y lo del muelle (`MUELLE`: el borde y el paseo, los pantalanes, cajas,
  barriles, redes y los toldos de los puestos), nunca en el agua, los tejados ni los arboles (48 sitios al azar). **Las
  aguilas** (`Aguila.acantilado`: los tramos del frente de los acantilados del norte, hasta el astillero, y del sur, desde el
  puerto): sobre el mar de delante de la pared (de 6 a 100 del pie), de 50 a 190 por encima del agua, y no se posan nunca;
  cazan gaviotas hasta 200 mas abajo. **Los jabalies**, solo en un bosque (`Poblador.bosque`: de 32 columnas a menos de 10, un
  cuarto con hojas arriba del todo: los bosquetes de los campos), sobre el suelo de debajo de las copas (`bajoLasCopas`).
  `Poblador`: las gaviotas solo en su zona, el aguila sobre el mar a 20-70 del pie de un acantilado. Las gaviotas de
  particulas de lejos (`AireRegiones.gaviotas`), solo sobre el mar a 80 o mas del frente. Pruebas: servidor, `Fauna 12d: ...`
  (las zonas, gaviotas que se posan —en un barco o un muelle—, el poblador en la bahia, delante del acantilado del norte, en un
  bosquete de los campos —el de (8030, -4159), buscado fuera del juego con `Campos` y `Terreno`— y en la ciudad alta y el
  castillo: ninguno); cliente, `cliente_sitio<NN>_puerto_fauna_*` (las gaviotas posadas en lo del muelle mas cercano, los
  jabalies en el bosquete y las aguilas delante del acantilado del norte, desde lo alto y desde el mar).
  **12e, el tiempo de la Ciudad Portuaria** (respuestas 15 a 18: "nubes gris oscuro de tormenta", "llueve el 50 %", "llovizna
  fina", "sin niebla"; lo de la 10o, despejado y sin lluvia, ya no vale): **la llovizna**, con su hora propia
  (`Tormentas.llovizna(t)`: ratos de 8 minutos —`RATO`—, en la mitad al azar llovizna con su fuerza de 0,65 a 1, entra y se va
  en un minuto —`ENTRA`— y sigue sin parar si el rato de al lado tambien; sale de la hora del mundo: la misma en el servidor y
  en los clientes; `pruebaLlovizna` la fija); el juego no llueve alli nunca (los biomas sin lluvia): la pinta `Tiempo` (la
  `LLOVIZNA` en las columnas del puerto con su fuerza, `delPuerto`), sin espesar la niebla, y `Charcos` pone sus ondas en el
  agua. **El cielo**: los biomas del puerto, la bahia, su mar y las cascadas con el cielo gris oscuro (`0x5a616a`) y la
  niebla gris (`exportar.py`; solo `escribir_datos()`), sin shaders sin sol, luna ni estrellas (`Cielo`) y la luz apagada y
  fria (`Tiempo.luzDe`); con Luz Áurea, el estilo 9 cubierto del todo (`CieloVelo` suma lo de la ciudad a lo cubierto,
  `velo_datos_b.w`) con las nubes gris oscuro de tormenta, con su dia y su noche (ver `luz_aurea/LEEME.md`). Sin truenos.
  Pruebas: servidor, `Tiempo 12e: ...` (lo que llovizna en 400 ratos, cerca de la mitad, los tramos y el bioma); cliente,
  `cliente_sitio<NN>_puerto_tiempo_*` (con la llovizna puesta: desde el muelle, hacia la bahia y de noche; y el cielo desde el
  mirador; en las demas capturas del puerto, sin llovizna).
  **12f, el cielo de cada region** (respuestas 1 a 14: "los cielos no cuadran en las zonas", "en los Prados un cielo verde con
  niebla", "mal en todas", los Prados "tarde dorada", el resto "miralo tu", el paso "suave en unos 200 bloques"): hasta la 12f
  once regiones tenian la tormenta violeta de Luz Áurea; ahora **cada region su cielo** en `client/mapa/CielosRegion` (los
  colores del cielo de dia y de noche, el halo, la luz del sol y de la luna, las nubes y su color, lo cubierto, las estrellas,
  la luna de dia, el tiempo de las nubes, la niebla de la manana y **la hora del cielo**: los Prados, la tarde dorada con el sol
  bajo al oeste, 0,20; Hondaraiz, verde tamizado y niebla por la manana; los Ecos, palido y cubierto a mediodia; Aurelia, bruma
  azul y la luna de dia; Sauceluto, gris y cubierto; Cefiro, blanco y ventoso; el Altiplano, otono de oro; Lithar, frio y
  blanco; Ferrogris, gris de hierro casi cubierto; los Brezales, niebla malva; y lo de siempre del Corazon, el Paramo, la noche
  azul de la nieve, Vael, Fragua, la Cienaga, el Yermo, la Ciudad Portuaria y el mar; NaN, la del reloj). **Con Luz Áurea**
  (Velo 3: `Velo.ESTILO`, 48 numeros, y `HORA_FIJA` / `PESO_HORA`): `CieloVelo` mezcla las regiones de alrededor (la camara
  doble y ocho a 100; lo de un chunk que el cliente no tiene no cuenta; sin nada, la tormenta) con `CielosRegion.mezclar` y
  `hora` (la media en el circulo, por el camino corto) y Velo se lo pasa al shader (`velo_estilo_0..11`; ver
  `luz_aurea/LEEME.md`); los relampagos, segun `rayos` (el mar, algo en Sauceluto y Ferrogris); lo oscuro, solo en la isla de
  Carcava (los sitios del mar junto a ella). **Sin shaders**, la misma hora: `Tiempo` la mezcla (nueve sitios a 120, cada 10
  ticks) y la usan el cielo pintado (`Tiempo.horaCielo`, el color del cielo del bioma a esa hora), la luz (el `getSkyDarken`
  de esa hora con la lluvia; las de siempre de noche o al anochecer, con una luz minima de noche de luna: `luzMinima` 0,6) y
  el color de la niebla (`colorNieblaEnHora`); el `MEDIODIA` del Paramo de la 10m va con esto. **Los colores del bioma** (los
  que ven los demas shaders): los Prados, el cielo azul calido y la niebla dorada (`exportar.py`, `escribir_datos()`).
  Pruebas: servidor, `Cielos 12f: ...` (cada region con su cielo, mezclas sin nada roto, la hora de dos a medias, la region y
  su hora en catorce sitios del mundo y el bioma de los Prados); cliente, `cliente_sitio<NN>_cielo_<region>[_luz]` (las 20
  regiones y el mar, sin shaders y con Luz Áurea; `-f plan=sitios:cielo_`) y en el plan del shader la tarde de los Prados
  hacia el sol, la luna de dia de Aurelia y los relampagos en la isla.
  **12g, las vallas hechas en Blender** (respuesta 60: "gasta Blender para hacer las vallas y demas cosas"; las de la 11b, 24 y
  25: "de troncos torcidos", "con cuerdas, clavos y tablas rotas"; el estilo: "basandose en el Minecraft, no ultra realista"):
  `tools/blender/vallas3d.py`. La geometria es pura (`CODIGO_GEOMETRIA`: math, random y Vector / Matrix; caras de 3 o 4 puntos
  —y algun poligono convexo— con sus uv 1:1 con las texturas, en pixeles del juego, x este, y arriba, z sur): en el Blender del
  usuario se arma con `mathutils` (`--codigo <url_base>`: la escena `DC_vallas`, un objeto `dc_<modelo>` por modelo y un
  material por hueco de textura, con las texturas del repositorio de un commit; para revisarlo con vistas) y aqui con
  `_Vector` / `_Matrix` (`--guardar [--solo ...]` escribe `tools/blender/vallas/<modelo>.json` sin Blender: las mismas caras
  que se ven alli —se comprobo contra lo exportado—; lo de mas de 4 puntos, en triangulos; la cara de corte, `c`, si esta en una
  cara del bloque). Los modelos: la de troncos (`troncos_poste_0..2`: el tronco de ocho caras torcido, mas gordo abajo, con
  nudo, munon y la testa en bisel; `troncos_lado_0..2`: varas redondas que se tuercen —en el borde del bloque, siempre en el
  mismo sitio— atadas con cuerda, con una tabla clavada o una tabla rota), la de tablas de cada madera (`tablas_poste_0..1`:
  cuadrado de 4 con los cantos matados y **la cabeza plana**: uno encima de otro hacen un palo seguido —las espalderas, el pozo,
  el enrejado de los molinos—; `tablas_lado_0..1`: dos largueros con los cantos matados y la clavija; el 1, combado) y la
  cancela (`cancela`, `_abierta`, `_muro`, `_muro_abierta`: la de finca, montantes, tres largueros, la tornapunta, pernios y el
  pasador; abierta hacia el sur como la del juego). `bloques.py` los pone en modelos del cargador `darkcraft:poligonos`
  (`valla_caras`, `media_vuelta`, `modelo_poligonos`, `estado_valla_blender`: el poste y cada lado al azar, el lado escrito al
  norte y girado como en el juego; **las puntas de los lados sin cara de corte**: con una valla de otra forma al lado quedaria un
  agujero; el objeto, el poste con dos lados, y como se ve en la mano, como las del juego): `valla_troncos[_muerta]` (la tabla,
  `madera_gris_poste` / `madera_podrida_poste`) y la valla y la cancela de las 13 maderas (`madera`: `<id>_poste`, la veta a lo
  largo sin aristas ni marcas de azuela —`madera.viga_lado(aristas=False, azuela=False)`, la podrida con agujeros y la quemada
  con escamas estiradas—; `madera_tapa`: `<id>_poste_tapa`; los herrajes, `hierro_forjado`). Los estados de la cancela, sin
  uvlock. `ver_modelo.py` gira los de `poligonos` con el estado y dibuja sus triangulos. **Lo comun** de lo hecho en Blender,
  en `tools/blender/modelos3d.py` (`BASE`: `Pieza`, `cara_hacia`, `tubo` —con `transporte`, el marco que menos gira, para lo
  que se dobla de tumbado a vertical: si no, las caras se cruzan—, `caja`, `torno` —lo redondo: un perfil que da la vuelta,
  entero o con un trozo cortado; la u repartida en las veces de la textura que mas se acercan a lo que mide—, `esfera`,
  `llama` —el hueco `llama` va sin sombra: `"s": 0` en el JSON, `ModeloPoligonos` lo pinta sin sombra como las llamas de caja—
  y `prisma`; `_Vector` / `_Matrix`, `caras_de`, `guardar` y `BLENDER` / `codigo_blender`, lo que arma los modelos en el
  Blender del usuario). **Los objetos redondos de las casas** (`tools/blender/objetos3d.py`, `--guardar` → `objetos/*.json`,
  `--codigo` para Blender, la escena `DC_objetos`): las velas derretidas (el plato, el charco, tres velas con la boca hundida,
  chorretones, mecha y llama), el candelabro de mesa (pie abombado, tallo torneado, brazos en curva, platillos y velas), la
  jarra con dos copas (la jarra de barro con el vino dentro, el pico y el asa; las copas de oro con su nudo y el vino), las
  vasijas (anfora con asas, tinaja y cantaro con tapon de corcho), el barril tumbado (duelas abombadas, aros, tapas en el
  jable, tapon y espita, en su burro con la cuna redonda) y la comida (la tabla, la hogaza, el queso con su cuna cortada, el
  cuchillo y dos manzanas): `rustico.modelos` les pone esas caras (`objetos_blender`) en lugar de las cajas (la forma de
  chocar es la de siempre). **Pocas caras** (de 150 a 260 cada uno: hay unos 8.000 en las casas de la ciudad). Pruebas: cliente,
  `cliente_sitio<NN>_blender_*` (`-f plan=sitios:blender`): el muestrario en el aire sobre el mar al sur de Hondaraiz
  (`ClientCiTest.muestraBlender`, en (-1700, 200, 11950): las vallas de troncos, la de roble con una cancela cerrada y otra
  abierta, cuatro maderas, tres postes uno encima de otro y una cancela entre dos muros; los objetos en cuatro mesas y en el
  suelo), de cerca y de noche, las vallas de verdad en la aldea del vado y en un jardin de la ciudad alta y dos cuartos de casas
  de la ciudad alta.
  **Parte 12h1, el castillo nuevo por fuera** (respuestas 29 a 51 del formulario de 60 y el plano de `PLAN.md`, "El castillo
  nuevo: el plano": "gigante, a los dos lados de la garganta, con puentes", "mezcla de Stormveil, Leyndell y Anor Londo",
  "azoteas con almenas", "muchos estandartes", "dos murallas, foso seco y foso con agua"): `tools/estructuras/castillo.py`
  (obra `puerto_castillo`, sin tallas: la familia `talla_puerto` no cambia; el terreno, de `castillo_terreno.npz`, recortado de
  `ProbarTerreno puerto ... 10200 11300 -4700 -3700`; tambien lo lee `flotantes.py`). `Linea` (una muralla a lo largo de una
  linea quebrada, cerrada o no: s, o —+ fuera, lejos de un punto de dentro— y el adarve fijo o siguiendo el terreno en escalones
  de 1; la seccion centrada en la linea, asi las torres de las esquinas casan con el adarve). **El cerro**: la muralla de dentro
  (`DENTRO`, 16 tramos por el borde de lo alto, el adarve a 322 —desde la 12h2; antes 318—; una torre en cada esquina, redondas de 7 y cuadradas de 13 con
  garitas una si y otra no, con pasos del adarve hacia los dos tramos; la puerta del oeste en un entrante, entre dos torres de 50
  de alto, y la del sur), el cuerpo principal (`CUERPO`, 61 x 81, nueve pisos de 8 alrededor del claustro, hasta la azotea a 369:
  contrafuertes cada 8, ventanas de tres luces —dos lancetas de vidrio emplomado con su `_arco` y el parteluz— en cada piso, una
  imposta en cada suelo, los matacanes y el pretil almenado, estandartes y una torre redonda en cada esquina hasta 397) y la
  gran torre (`TORRE`, 21 x 21 delante de la fachada del oeste: cuatro cuerpos de 21, 19, 17 y 13 hasta 505, cada uno con su
  azotea almenada, garitas en las esquinas, gargolas y contrafuertes abajo, la portada grande del oeste con su puerta de madera
  y el postigo —`puerta_iglesia`—, la linterna y el asta: el gallardete a 517, 220 sobre el cerro). **La muralla de fuera**
  (`FUERA`, de la torre del nordeste de la de dentro por el norte, el borde de la garganta y el sur hasta la del sureste; el
  adarve a 13 del terreno; siete torres) con **el foso seco** delante por el norte (`fosos`: 10 de ancho y 8 de hondo, la
  escarpa y la contraescarpa de piedra; lo que se excava cambia la cima de la columna, `mod`) y sus puertas: la del oeste (la
  del Puente Mayor) y la del sur (en el puente de la ciudad de murallas.py: su cara del sur a zn - 1 y el suelo al del tablero,
  `puente_garganta`). **El anejo** (`ANEJO`, en la otra orilla): su muralla con diez torres, la Gran Puerta al oeste (con su
  puente sobre el foso y el tramo levadizo de madera; el camino sigue a la aldea del molino entre la vina y el arado, en
  `campos.py`) y la del este, y **el foso con agua** al oeste, al norte y al sur (a 9 de la garganta como poco, cerrado de piedra).
  **El Puente Mayor** (a 256, tres arcos apuntados con la clave a 251 sobre dos pilas desde el fondo de la garganta con
  tajamares, otros tres arcos abajo que las atan, la rosca de piedra labrada, el pretil con braseros y estandartes), **la
  escalinata del oeste** (`escalinata`: tramos de 7 y rellanos de 3, de 15 de ancho, cortada en la ladera con sus muros de
  contencion; en cada rellano dos estatuas de caballero y braseros) y la del sur (de 11, con el camino desde la puerta de
  fuera), y **el Puente Cubierto** (de la torre del anejo a la del noroeste de dentro, a 306: la galeria con ventanas altas, la
  azotea almenada, estandartes, sobre cuatro arcos y tres pilas, la de la garganta atada a sus paredes con otro arco). Lo de
  dentro va en las partes que vienen (12h2 el cuerpo por dentro, 12h3 el coliseo, el anejo y el patio de armas, 12h4 los
  sotanos y 12h5 lo de cada sala). Con el castillo nuevo: los molinos de `campos.py` van al sur del anejo (y `campos.py --obras
  molinos` saca solo esa obra) y la muralla del norte de la ciudad (`murallas.py`, `NORTE`) sale de la torre del nordeste de la
  de fuera; el camino del puente al castillo ya no esta y el paseo de la garganta empieza en la esquina del sureste. Pruebas:
  servidor, `Castillo 12h1: ...` (la obra en el mundo, lo que hay en ella, el asta de la gran torre a 517, el tablero del Puente
  Mayor, el agua del foso, el foso seco y sin bloques de Minecraft en el chunk de la gran torre y en el del Puente Mayor);
  cliente, `cliente_sitio<NN>_puerto_castillo_*` (`-f plan=sitios:castillo`). Verlo sin el juego: `castillo.py --vistas carpeta
  [--solo 1,2]` (unos 4 minutos).
  **Parte 12h2, el cuerpo principal por dentro** (el plano en `PLAN.md`, "La parte 12h2"): `tools/estructuras/castillo_dentro.py`
  (`dentro(c)`, lo llama `Castillo.hacer` despues de la gran torre). **La sala del trono** (jefe 2) en la mitad norte del
  claustro (31 x 23, de la planta 1 a 344: el suelo ajedrezado, dos filas de pilares de marmol, la galeria del norte a 321 —se
  entra desde el pasillo del ala del norte en la planta 3— con su baranda, las ventanas de tres luces al claustro, el estrado de
  tres gradas con el trono dorado al este, braseros y estandartes, la alfombra roja, aranas colgadas de cadenas y la entrada
  grande del oeste desde el pasillo de la planta 1; encima, el desvan y la azotea; debajo, la cripta de pilares abierta al
  claustro, que queda en la mitad sur). **Las alas**, piso a piso: el pasillo de 3 del lado del claustro con antorchas y los
  cuartos de 5 del lado de fuera con sus puertas herradas (de 8 en las del norte y del sur, de 7 en las del oeste y del este);
  los vestibulos de las esquinas, abiertos. Las salas grandes: **el gran salon** (ala del norte, plantas 1 y 2) y **la
  biblioteca** (ala del sur, plantas 3 y 4, con la galeria del lado de fuera y su escalera), con aranas; **la tesoreria** (ala
  del este, planta 1, con la puerta de reja) y **la sala de guardia** (ala del oeste, planta baja, dos cuartos juntos). **Las
  escaleras de caracol** (`caracol`: el machon y ocho peldanos por vuelta, una vuelta por piso, el rellano de cada piso en el
  mismo lado) en las cuatro torres de las esquinas (hasta 385; de cada rellano un paso de 3 al vestibulo de la esquina) y en
  la gran torre (de la planta baja a la azotea de 505); **la escalera grande** del vestibulo de la gran torre a la planta 1 (4
  de ancho junto al pasillo, con su baranda y antorchas). **Tres puentes cubiertos entre torres** (`puente_cubierto`): de la
  torre del nordeste del cuerpo a la del nordeste de la muralla de dentro (a 337) y de la gran torre a las del noroeste y del
  suroeste del cuerpo (a 385, sobre la azotea). Para que los pisos casen, el adarve de la muralla de dentro esta a 322 y el
  Puente Cubierto a 306 (los suelos cada 8 desde 297). Muebles, decoracion y luz de cada sala, en la 12h5. Pruebas: servidor,
  la misma linea `Castillo 12h: ...` (tambien las puertas, el trono y el suelo de la sala); cliente,
  `cliente_sitio<NN>_puerto_castillo_trono`, `_trono_estrado`, `_salon`, `_pasillo`, `_biblioteca`, `_escalera`, `_caracol` y
  `_puentes`.
  **Parte 12h3, el patio de armas, la capilla y el anejo por dentro**: `tools/estructuras/castillo_patio.py` (`patio(c)`,
  despues de `dentro`). **El patio de armas** (jefe 1) delante de la gran torre: adoquines con bandas de losas, la estatua del
  caballero en medio sobre su pedestal de tres gradas con braseros, braseros sobre pedestales alrededor y el camino de losas
  de la puerta del oeste a la portada. **La capilla** (al sur del patio: la nave de 13 x 38 por dentro, contrafuertes,
  ventanas altas de vidrieras roja y azul, el abside de tres lados con la vidriera ambar, la portada del oeste con la puerta
  tallada doble, el escudo y estandartes, la azotea almenada con la espadana; dentro el suelo ajedrezado, bancos, la alfombra,
  el presbiterio con el altar, candelabros, el atril, el tapiz dorado y aranas). **El coliseo** (jefe 3) en el anejo (`coliseo`:
  elipses de 24 x 16 —la arena de arena dorada a 254— y 42 x 28 —el muro de fuera—; el podio de 5 con su pretil, estandartes y
  braseros, las gradas que suben hacia fuera hasta 19, la galeria de debajo de las gradas, el anillo de fuera de tres pisos con
  los arcos abajo, el atico con canecillos y almenas, las cuatro entradas en los ejes, el palco del norte con columnas, dosel, el
  trono de piedra y estandartes, y el anillo enlosado de alrededor). **El anejo**: los cuarteles (dos naves de dos plantas
  contra la muralla del sur, `nave`: muros, pisos de madera, ventanas de barrotes, la azotea almenada, puertas herradas, la
  escalera de mano, jergones, mesas y armeros), las cuadras (con fardos), la sala de guardia de la puerta del este, el patio de
  practicas (armaduras y dianas) y los caminos de adoquines. Pruebas: servidor, la linea `Castillo 12h: ...` (tambien la arena
  del coliseo, el altar, los jergones); cliente, `cliente_sitio<NN>_puerto_castillo_patio_armas`, `_capilla`,
  `_capilla_dentro`, `_coliseo`, `_coliseo_arena`, `_coliseo_fuera` y `_cuarteles`.
  **Parte 12h4, por debajo**: `tools/estructuras/castillo_sotanos.py` (`sotanos(c)`, despues del patio; `Excavado`: lo que se
  excava se apunta y al final `forrar` pone piedra vieja —sillar, Carcava, sucia, musgosa— en todo lo de alrededor que era roca
  del cerro). **El primer sotano** (el suelo a 289): el anillo bajo las alas con pilares cada 6, las bodegas (barriles) al norte,
  los almacenes (sacos y cajas) al sur, la camara del tesoro (tres arcones del tesoro que brillan) al este y **el aljibe** bajo
  la mitad sur del claustro (el agua a 288-289, columnas, el andador de losas y antorchas). **El segundo sotano** (a 281): el
  anillo de pasillos de 3 (antorchas), **las mazmorras** a los dos lados del pasillo del norte (celdas de 4 x 4 con la puerta de
  reja entre barrotes, el jergon, cadenas, huesos y calaveras) y **la sala del verdugo** (la picota, el yunque, el brasero y
  cadenas). **Los caracoles** de las cuatro torres de las esquinas bajan al segundo sotano (con su paso a cada sotano). **La
  cripta** bajo la capilla (a 289: pilares, ocho sarcofagos y velas; se baja por una escalera desde la nave) y **las
  catacumbas** (a 273: galerias de 3 con las paredes de osario a trechos, velas y calaveras, salas de cruce y ramales) que van
  de la cripta al segundo sotano, adonde se sube por una escalera. **Los pasadizos secretos** (como en Elden Ring: **paredes
  ilusorias**, que se ven como la piedra de al lado —con la misma piedra que les pondria el forro: `Excavado.ilusoria`,
  `Castillo.ilusoria`— y se desvanecen de un golpe): un trozo de la pared del norte del aljibe da a **la camara del tesoro**
  (bajo el extremo del este de la sala del trono: tres arcones del tesoro, monedas, lingotes, la corona y el caliz), el fondo de
  la ultima celda del norte de las mazmorras al tunel de un preso y **la celda olvidada** (sus huesos, la cadena, velas y un
  arcon de hierro) y la pared del oeste de la cripta a **la tumba escondida** (paredes de osario, el sarcofago, velas, la
  lapida y un arcon). **Los atajos** (**puertas del atajo**, que solo se abren desde un lado y despues se quedan abiertas): la
  reja de la camara del tesoro (al ala del este del primer sotano), la reja de la subida de las catacumbas (al pasillo del oeste
  del segundo sotano: solo desde las catacumbas), la puerta del Puente Cubierto en la torre del noroeste de la muralla de dentro
  (solo desde la torre: quien llega desde el anejo se la encuentra cerrada) y el postigo de la sala de guardia (en el muro del
  oeste del cuerpo, al patio: solo desde dentro). Pruebas: servidor, la linea `Castillo 12h: ...` (las rejas, los sarcofagos,
  los osarios, los arcones, el agua del aljibe, el pasillo de las mazmorras, las paredes ilusorias y las puertas del atajo de la
  obra; y, en el aire, una puerta del atajo que no se abre por delante y si por detras —con un jugador de mentira— y una pared
  ilusoria de 2 x 2 que se desvanece entera); cliente, `cliente_sitio<NN>_puerto_castillo_aljibe`, `_mazmorras`, `_verdugo`,
  `_cripta`, `_catacumbas`, `_tesoro`, `_celda_olvidada`, `_tumba`, `_atajo_cubierto` y `_postigo`. Arreglado de la 12h2: la
  escalera de mano de las torres redondas va pegada a la pared por dentro (`torre_redonda`, al sureste: antes quedaba a uno de la
  pared) y las torres de las esquinas del cuerpo ya no tienen escalera de mano entera (el caracol sube hasta el ultimo piso, 393,
  y de ahi una corta a la azotea: `escala`).
  **Parte 12h5, lo de cada sala** (el plan: "decoracion, luz y abandonado: polvo, telaranas y lo roto"):
  `tools/estructuras/castillo_salas.py` (`salas(c)`, lo ultimo de `Castillo.hacer`). Cada cuarto se amuebla con lo de las casas
  goticas (`Sala`, un `gotica.Casa` con sus ayudas —`_contra`, `_mesa`, `_en_pared`, `_colgar`, `_abandono`— y sus tipos de
  cuarto, mas los del castillo: `_c_guardia`, `_c_cuartel`, `_c_consejo`, `_c_capilla`, `_c_tesoreria`, `_c_cocina_castillo` y
  `_c_torre`; las coordenadas, un marco que mira al sur). **Los cuartos de las alas** (`cuartos`: detras de cada puerta, lo que
  se llega andando sin pasar por otra; `tipo_de`, segun el piso y el ala: abajo las cocinas, almacenes, armerias, la guardia y
  los cuarteles; en las plantas 1 y 2 salas, estudios, el consejo, capillas y armerias; en la 3 y la 4 estudios, bibliotecas y
  salas; de la 5 a la 7 los dormitorios de los nobles —camas con dosel, el arcon a los pies, alacenas—; en la 8 los de los
  criados; los de detras de una reja, tesorerias): ~140 cuartos, cada uno con lo de su tipo, abandonado (polvo a manchas,
  telaranas en los rincones) y, en tres de cada diez, restos de la ultima pelea (`restos`: huesos, calaveras, escudos rotos,
  espadas y lanzas clavadas, yelmos, flechas y sangre; sin choque); los dos pasos de delante de cada puerta, libres. **Las
  salas grandes**: la del trono (el trono real, tres aranas grandes doradas colgadas de cadenas, candelabros de pie dorados a
  los lados del trono y a lo largo de las columnas, tapices, el estandarte desgarrado y 22 restos), el gran salon (la mesa
  larga de caoba con sillas de respaldo alto, lo de encima, el trono de piedra en la cabecera, tres aranas grandes doradas,
  tapices, estandartes, escudos, armaduras y los hogares), la biblioteca (tres aranas grandes de hierro, mesas de lectura,
  16 estanterias de tres de alto, atriles, el escritorio, la esfera armilar, candelabros de pie de hierro, libros por el suelo
  y 10 estanterias en la galeria) y la capilla (candelabros de pie y la arana grande dorada). **Los hogares** (`hogar`: de
  ladrillo cocido con su fuego, las jambas, la repisa con velas y la jarra y la campana) en las cocinas y en el salon. **El
  claustro** (la mitad del sur): andadores de losas alrededor y en cruz, el jardin de hierba, la fuente (el pilon de 5 x 5 con
  agua y lenteja y la estatua de la orante sobre su pedestal), cuatro arboles (`arbolito`: robles y fresnos), setos, bancos de
  cara a la fuente, hierba alta, helechos, flores, hiedra por los muros y tres puertas desde los pasillos. **Los pasillos**
  (`pasillos`): la alfombra roja en los pisos de los nobles y gastada a trozos en los demas, bancos, bustos, armaduras,
  jarrones, tapices, escudos y cuadros, y polvo. **Las torres** (`torres`: cada piso con techo de cada torre, sin las de los
  caracoles): lo de los centinelas (`_c_torre`), la escalera de mano y los pasos, libres. **La gran torre** (`gran_torre`,
  `PISOS_TORRE`): cada piso, un cuarto alrededor de su caracol (la guardia, la armeria y el consejo de guerra abajo, los
  aposentos del senor en medio, cuarteles y almacenes arriba y los centinelas en lo mas alto); el hueco de la escalera y lo de
  su alrededor (6,3), libres, y lo de delante de las puertas de los puentes. **Los hogares**, sin nada en la boca y con lo de
  delante libre (`c.hogar_boca`, `c.hogar_delante`). **Los caracoles de las esquinas**, con dos antorchas por vuelta en el muro
  de la torre (`castillo_dentro.antorcha_muro`). **El patio de armas** (`patio`):
  barriles, cajas, fardos, armeros y armaduras contra los muros, 18 restos, y libres el centro de la estatua y los ejes de las
  puertas (es el sitio del jefe 1). Arreglado: las puertas de los puentes de las torres del cuerpo que cortaban una ventana alta
  ponen piedra en la mitad de arriba (`puentes_torres`, `puerta`: quedaba un hueco encima de la puerta); y `flotantes.asentar`
  dice donde quita cada mitad sola (con `ASENTAR_VER=1`). Pruebas: servidor, la linea `Castillo 12h: ...` (tambien el trono
  real, las aranas grandes, los candelabros de pie, la esfera armilar, las mesas, sillas, camas con dosel, estanterias, el
  polvo, las telaranas, el claustro, y en el mundo una arana del trono, la mesa del salon, la fuente y un arbol del claustro);
  cliente, `cliente_sitio<NN>_puerto_castillo_cocina`, `_cuartel`, `_consejo`, `_capilla_privada`, `_estudio`, `_dormitorio`,
  `_claustro`, `_pasillo_noble`, `_torre_cuarto`, `_gran_torre_aposentos` y `_patio_restos`. Verlo sin el juego: `castillo.py --vistas carpeta --solo
  13,14,16,32,33,...` (de la 35 en adelante salen de los `sitios` de cada tipo de cuarto: desde su puerta, mirando dentro).
- Vistas sin el juego: `catedral.py --vistas carpeta [--solo 8,9,...] [--terreno]` (las 8-12 son del puente: solo calcula
  las caras de lo que hace falta —las dos obras a la vez no caben en la memoria—; `--terreno` pone la capa de arriba del
  terreno alrededor del puente).
- Pruebas: el plan `prision` (`gh workflow run build.yml -R ferranxd7/dark_craft --ref RAMA -f plan=prision`, unos 20
  minutos; tambien va en el completo): capturas `cliente_prision<NN>_<sitio>` con Luz Áurea y la linea de lo que hay en unos
  sitios de la obra (para ver que el generador la ha puesto).

## Fase 5: el combate y los enemigos (desde el 4-12-2026)

El formulario de 60 preguntas de los enemigos de la Ciudad Portuaria esta en `FORMULARIOS.md` (todas las respuestas; lo que
vale para todas las regiones, tambien): el combate como Elden Ring y en tercera persona, armas muy realistas (unas 50, con
efectos), enemigos propios hechos en Blender con animaciones "que flipas", cuatro jefes en el castillo... El orden: 13a el
combate (13a1 la camara, 13a2 el cuerpo del caballero con sus animaciones, 13a3 los golpes con la espada larga, 13a4 rodar,
bloquear y parar, la postura y el aguante, 13a5 las primeras armas: 13a5a la katana, la daga y los efectos, 13a5b el mandoble y
la lanza, a dos manos, y 13a5c el hacha, la maza y el escudo), 13b el primer enemigo (13b1 el soldado hueco: su cuerpo, su
armadura, como se mueve y su muerte en ceniza; 13b2 la pelea: sus golpes, la guardia, el tambaleo, rodear y avisar, las runas y
lo que suelta; 13b2c sus voces de ElevenLabs, cuando el usuario adjunte el archivo; 13b3 los golpes criticos), 13c el segundo,
el caballero acorazado (13c1 su cuerpo, su armadura, como se mueve, la capa y su muerte en ceniza; 13c2 su pelea), 13d el
tercero, el aldeano enloquecido (13d1 su cuerpo, sus armas —las del pueblo— y como se mueve; 13d2 su pelea), 13e los tiradores,
el ballestero y el arquero (13e1 su cuerpo, la ballesta y el arco y como se mueven; 13e2 sus disparos y su pelea: 13e2a lo que
tiran y el arquero, 13e2b el ballestero), 13f los verdugos y los carceleros (13f1 sus cuerpos, sus armas y como se mueven; 13f2
su pelea), 13g los perros de guerra (13g1 su cuerpo de cuatro patas, como se mueven y sus ruidos; 13g2 su pelea: los mordiscos que
envenenan y el salto), 13h el caballero gigante (13h1 su cuerpo al doble, la alabarda, como se mueve y sus pasos que hacen
temblar el suelo; 13h2 su pelea), los minijefes (`PLAN.md`, "Los minijefes de la Ciudad Portuaria": 13i el Segador —13i1
su cuerpo, la guadana y como se mueve; 13i2 su pelea y la barra de vida de los jefes—, 13j el Contramaestre, 13k el Asesino de las
Catacumbas y 13l el Obispo Hueco) y despues los cuatro jefes del castillo.

### Parte 13a1: la camara en tercera persona, fijar al enemigo y los ajustes

- **Los mixins de verdad** (los primeros que tocan clases de Minecraft): `darkcraft.combate.mixins.json` (paquete
  `client/combate/mixin`, solo del cliente, `defaultRequire` 1: si uno no encaja, el juego no arranca y la CI lo ve) con su
  **refmap** (`darkcraft.refmap.json`, lo escribe el procesador de Mixin: el plugin MixinGradle 0.7 en `build.gradle` y
  `settings.gradle`, del repositorio de Sponge, y `annotationProcessor 'org.spongepowered:mixin:0.8.5:processor'`; el jar
  del juego va con los nombres SRG y el refmap los traduce). En el manifiesto, `MixinConfigs` con las dos configuraciones.
  `CamaraMixin` (al final de `Camera.setup`: la camara de Dark Craft), `GiroMixin` (al principio de `Entity.turn`, el raton:
  gira la camara o pasa de enemigo fijado) y `ApuntarMixin` (al final de `GameRenderer.pick`: lo que se mira, desde la camara).
- **La camara** (`client/combate/Camara`): suelta del jugador (su `yaw` y `pitch` los mueve el raton), detras del hombro
  (`Ajustes.hombro`: 0,72 a un lado y 0,22 por encima de los ojos) a la distancia de los ajustes; el punto de giro con la
  altura suavizada; las paredes la acercan de golpe y se aleja despacio (como `Camera.getMaxZoom`, ocho rayos, pero con
  **`ClipContext.Block.COLLIDER`**: con la forma que se ve, como el juego, el vidrio no la paraba y en la build 146 se metio por
  una ventana); con la camara pegada (< 0,85 de los ojos) el jugador no se dibuja. Andar: lo que se pulsa contado desde la
  camara (`mover`, en `MovementInputUpdateEvent`): el jugador se vuelve 45 grados por tick hacia alli y va ya en esa direccion
  (lo pulsado pasado a los ejes del jugador). Fijado (sin correr) o apuntando (golpear, usar, un arco), mira hacia el enemigo
  o el punto de mira y anda de lado. Con las alas o nadando deprisa, el jugador mira donde la camara. Al golpear o usar
  (`InputEvent.InteractionKeyMappingTriggered`), el jugador mira al punto de mira y, si es usar, se manda el giro al servidor
  antes (el bloque o la flecha van alli). Montado, dormido o de espectador, la camara del juego. `activa()`: tercera persona
  de detras (`THIRD_PERSON_BACK`) y los ajustes; en la CI solo con `pruebaCI`.
- **Lo que se mira** (`apuntar`): el rayo del centro de la pantalla desde la altura del jugador (lo de entre la camara y el no
  cuenta), con el alcance del jugador (`getBlockReach`, `getEntityReach`) medido desde sus ojos; fijado a un enemigo al alcance,
  el enemigo.
- **Fijar** (`client/combate/Fijar`; la tecla `key.darkcraft.fijar`, el boton central del raton, en Controles, apartado
  "Dark Craft"; `InputEvent.MouseButton.Pre` la coge y la cancela: el juego no coge el bloque con el central): el mejor a menos
  de 24 (el angulo desde la camara mas 1,2 por bloque, hasta 55 grados, a la vista); se suelta con la tecla, si muere, a mas de
  34 o 2 s sin verlo; un golpe de raton de lado (150, que se olvida en 0,12 s) pasa al siguiente por ese lado. Sin nadie, la
  camara vuelve detras (`recentrar`). En primera persona tambien: el jugador lo sigue con la mirada en cada fotograma
  (`primeraPersona`, desde `CamaraMixin`).
- **Lo que se dibuja** (`client/combate/Hud`): el punto de mira de Dark Craft en lugar del del juego (en las dos vistas; con F3,
  el del juego) y la marca del fijado en su pecho (la proyeccion con el campo de vision de `ViewportEvent.ComputeFov`); a un
  tamano fijo de la pantalla (3 % del alto), con los dibujos de 64 x 64 suavizados (`textures/gui/mira.png` y `fijar.png` con su
  `.png.mcmeta` "blur"; los pinta `python3 tools/combate/combate.py`, que escribe tambien los textos de los ajustes y de la
  tecla en los idiomas: solo las claves `darkcraft.ajustes.*`, `key.darkcraft.*` y `key.categories.darkcraft`).
- **Los ajustes** (`client/combate/Ajustes`, en `config/darkcraft-cliente.properties`; `PantallaDarkCraft`, el boton "Dark
  Craft..." arriba a la izquierda de Opciones y "Configurar" en la lista de mods): la vista (tercera o primera; F5 cambia de una
  a otra y la de frente no esta: `ClienteCombate.Juego.vista`), el hombro, la distancia (2,5 a 7) y el punto de mira (siempre,
  al apuntar, nunca). En la CI, primera persona y no se guarda nada.
- Pruebas: el plan `combate` (`gh workflow run build.yml -R ferranxd7/dark_craft --ref RAMA -f plan=combate`, unos 15 minutos;
  en el patio de armas del castillo) y, corto, al principio del plan completo (donde aparece el jugador, sin la pared): la
  camara detras, girada (el jugador quieto), el otro hombro, andar hacia donde mira la camara, fijar un jabali (la marca, la
  camara y el jugador hacia el), de lado a su alrededor, soltar, F5 dos veces, contra la pared y las dos pantallas; capturas
  `cliente_combate<NN>_<que>` y la linea `combate 13a: mal N` (tiene que ser 0).

### Parte 13a2: el cuerpo del caballero (con codos y rodillas) y sus animaciones

- **El cuerpo** (`tools/combate/cuerpo.py` -> `assets/darkcraft/cuerpos/jugador.json`, variantes "ancho" y "fino": la piel de
  Steve y de Alex): el esqueleto (raiz, cadera, cintura, pecho, cabeza, brazo, antebrazo y mano de cada lado, muslo y pierna;
  ejes x a la izquierda del personaje, y arriba desde los pies, z delante, en pixeles; cada hueso gira en su pivote como los
  ModelPart: `W_padre . T(pivote + desplazamiento) . R(giro) . T(-pivote)`) y la malla: las cajas de la plantilla de 64 x 64 de la
  piel (y su capa de fuera, un poco mas grande) cortadas en anillos alrededor de cada articulacion, cada punto con dos huesos y el
  peso del primero (el codo y la cintura en 4 pixeles, la rodilla en 4, la muneca en 1,5): se doblan sin agujeros. La mano gira
  en la muneca (3 por encima de la punta del brazo); el agarre de las armas, 1,5 por debajo (`agarres`); donde pone el juego lo
  que se lleva, la punta del brazo (`manos`).
- **Las animaciones** (`tools/combate/movimientos.py` -> `assets/darkcraft/animaciones/jugador.json`, muestreadas a 30 por
  segundo: por hueso el cuaternion y el desplazamiento; `animar.py`: curvas como las de Blender —Hermite con la pendiente
  automatica y plana en los maximos— e IK de dos huesos): quieto, `trotar` en ocho direcciones (sufijos `_di`, `_i`, `_ai`, `_a`,
  `_ad`, `_d`, `_dd`; lo de siempre al andar: el juego anda a 4,3 bloques por segundo, lo que corre un caballero de Elden Ring),
  `correr`, `agachado` y `agachado_andar` (ocho), `saltar`, `aire`, `caer`, `aterrizar`, `sentado`, `sostener_d/i`, `golpe`,
  `arco`, `escudo` y `comer`. Las de andar salen de `zancadas` (el camino de cada pie con IK: apoyado va hacia atras lo que avanza
  el cuerpo; la cadera que baja para que la pierna llegue; de lado, la cadera se vuelve hacia donde va y el pecho no) y su fase
  va con lo andado en el juego (`zancada`, bloques por vuelta). Sin el juego: `python3 tools/combate/movimientos.py --vistas DIR`
  (`vista_cuerpo.py`: tiras de fotogramas de lado y de tres cuartos con una piel de prueba).
- **En el juego**: `client/cuerpo/Animador` (por jugador: lo que se mueve y hacia donde contado desde el cuerpo, en el suelo,
  agachado, corriendo, en el aire, montado, lo que lleva y usa; mezcla las animaciones —las dos direcciones de al lado— y encima
  los brazos, la cabeza hacia donde mira y el ladeo en las curvas; su propio yaw del cuerpo: andando, el de la cabeza —el del
  juego se volvia hacia donde se anda y fijado a un enemigo no le miraba—, quieto se queda hasta que la cabeza pasa de 50 grados;
  el tiempo, el del jugador: la sombra de los shaders no lo adelanta dos veces), `DibujoCuerpo` (la malla con los pesos, la luz,
  rojo al recibir un golpe, invisible, espectador; lo de las manos —con translate y mulPose, que mulPoseMatrix no gira las
  normales—; el nombre con el evento de Forge y el mixin `NombreEntidad`, un @Invoker de `shouldShowName` y `renderNameTag`) y
  `ClienteCuerpo` (`RenderPlayerEvent.Pre`: lo cancela y dibuja el suyo; dormido, nadando, con alas o el tridente, el del juego;
  si falla, el del juego para siempre: `roto`). Los datos (`DatosCuerpo`, `Animaciones`, `Pose`, `Huesos`) son comunes
  (`com.darkcraft.cuerpo`): el servidor los usara para la hoja de las armas. La armadura del juego no se ve en este cuerpo (la
  del mod vendra con el caballero).
- Pruebas: en el plan `combate`, `cliente_cuerpo<NN>_<que>` (quieto de frente, trotar, correr, saltar, agachado, con un farol,
  el golpe y fijado de lado) con lo que hace el animador en el informe (`cuerpo: vel ... dir ...`).
- Arreglado de paso: el objeto de las camas con dosel no se cargaba (sus cortinas se salian de -16; `escribir_doble` lo recorta
  y `validar.py` mira ahora los elementos de los objetos).

### Parte 13a3: los golpes con la espada larga

- **Las armas** (`combate/Arma`, un `Item` con `tipo` —el nombre de sus animaciones: "espada"—, `dano` y donde corta la hoja,
  `hojaDesde` / `hojaHasta`, en pixeles desde el agarre a lo largo de su +z; `Arma.de(jugador)`) y su registro `combate/Armas`
  (objetos, sonidos, la pestana "Dark Craft · Armas" despues de la de los bloques, el maniqui; lo llama `DarkCraftMod`). La
  primera, **la espada larga** (`espada_larga`: 7 de dano, corta de 1,9 a 18,4). Su modelo, hecho como lo de Blender
  (`tools/combate/armas3d.py`: la geometria pura —`seccion_hoja`, `hoja` con su vaceo, `guarda_cruz`, `puno`, `pomo_rueda`—,
  `--codigo <url>` la arma en el Blender del usuario y sin el escribe `tools/combate/armas/<arma>.json` y
  `models/item/<arma>.json`, del cargador `darkcraft:poligonos`, con sus texturas `arma_*` de 128): el agarre en (8, 8, 8) y la
  hoja hacia +z; como se ve en cada sitio (`display`: en el inventario de rincon a rincon y centrada, en primera persona hacia
  delante y arriba, en el suelo tumbada de plano). En el cuerpo nuevo se dibuja en el agarre de la mano derecha
  (`DibujoCuerpo.mano`, `ItemDisplayContext.NONE`).
- **El agarre**: la mano gira ahora en la muneca (`cuerpo.py`: el pivote de la mano 7 por debajo del hombro; el agarre, 1,5
  por debajo de la muneca, `agarres` en el JSON del cuerpo; la union del codo y la de la muneca con su ancho) y las animaciones
  de las armas ponen la mano con `Mov.arma` (donde va el agarre, hacia donde la hoja, el filo y el codo: el brazo sale con IK y
  la muneca con `marco_mano`).
- **Las animaciones de la espada** (`tools/combate/espada.py`, en `animaciones/jugador.json` con las demas): la guardia
  (quieto, en bucle), llevarla (al andar: el brazo derecho encima de trotar y correr), los tres ligeros (el tajo en diagonal, el
  reves y la estocada), la carga del fuerte (en bucle) y el fuerte (el tajo vertical) y el de correr; con el cuerpo que se
  tuerce, el paso de los pies (IK) y la preparacion, el golpe, el seguir y la vuelta. Lo que usa el juego de cada golpe
  (`COMBATE`, en el JSON `combate`): `corta` (de cuando a cuando corta), `avance` (de cuando a cuando se echa adelante y cuanto)
  y `combo` (desde cuando se puede pedir el siguiente —se guarda— y desde cuando empieza). Verlas sin el juego: `python3 -c
  "import vista_cuerpo, espada; vista_cuerpo.vistas('carpeta', espada.todas())"` desde `tools/combate`.
- **Los golpes** (`combate/Combate`): el boton de golpear con un arma de Dark Craft (`ClienteCombate.alGolpearOUsar` lo coge
  y lo cancela; `client/combate/EntradaCombate`): soltado antes de 0,22 s, **ligero** (los tres en cadena; corriendo, el de
  correr); si no, se **carga el fuerte** y se suelta al soltar (o solo a los 1,1 s); el dano del fuerte va de 1,5 a 2 veces
  segun lo cargado. Lo decide `Combate.decidir` igual en el cliente (para verlo al momento: `pedir`) y en el servidor
  (`CombateServidor.pide`, el que manda: lo cuenta a todos con `RedCombate.Empieza`, que corrige al cliente); los tiempos con la
  hora del mundo. **El estado de cada jugador, aparte en el cliente y en el servidor** (`Combate.de`): las entidades del juego son
  iguales si tienen el mismo numero, y en un mundo de un jugador el del cliente y el del servidor lo tienen (con un solo mapa
  compartian el estado y el servidor no empezaba nada: build 153). Al empezar se vuelve hacia el enemigo fijado, hacia donde se pulsa para andar o hacia donde mira la camara;
  mientras golpea no anda (`EntradaCombate.parado`) salvo el paso del golpe, que se para al topar con alguien (`topa`).
- **A quien da** (en el servidor, `Combate.barrer`, cada tick de la ventana en que corta): la hoja de las animaciones
  (`Combate.hoja`: la pose del clip, `Huesos.calcular` y el agarre, en el sitio del jugador y girada hacia el golpe) en cinco
  pasos por tick, con lo barrido entre uno y otro; a cada uno una vez por golpe (`dar`: sin la espera entre golpes del juego,
  el empujon al 30 % —`Efectos`—, el sonido de carne o de madera y la sangre: `Particulas.SANGRE`, gotas que saltan hacia donde
  iba la hoja y caen; una de cada tres deja una mancha en el suelo, `MANCHA`, que se seca y se va en unos 25 s;
  `client/combate/ParticulasCombate`). Los sonidos (el tajo, el fuerte, carne y madera) y los dibujos de la sangre, de
  `python3 tools/combate/combate.py` (sintetizados con numpy y ffmpeg).
- **El maniqui de practicas** (`combate/Maniqui`, su objeto `ObjetoManiqui`): un poste con el cuerpo de paja, la diana pintada
  (`maniqui_diana`), los brazos y la cabeza de saco (el modelo, `models/entity/maniqui.json`, de `combate.py`; lo dibuja
  `client/combate/DibujoManiqui`, que lo sacude al recibir un golpe); no se mueve ni se rompe (se cura despues de cada golpe:
  cuenta lo recibido) y se quita con la mano vacia (en el creativo, de un golpe; si no, agachado, y se recoge).
- En primera persona los golpes son los mismos (el brazo del juego se mueve al empezar cada uno).
- Pruebas: en el plan `combate` (y en el completo, al principio), `espada13a3`: la espada contra un maniqui a 1,9 (la guardia,
  los tres ligeros y el fuerte cargado: el servidor tiene que empezar 3 o mas y el maniqui recibir 3 golpes y, del fuerte, 10,5
  o mas), un golpe a un jabali viejo (la sangre y las manchas), la primera persona y el inventario; capturas
  `cliente_espada<NN>_<que>` (para la prueba, `EntradaCombate.pruebaTicks` —el boton pulsado tantos ticks— y `pruebaHacia`).
  En el completo (sin el castillo, donde aparece el jugador) se pone antes un suelo llano de losas sin nada encima
  (`ClientCiTest.sueloLlano`): en la build 183 aparecio en un bosque y el mandoble y la lanza no le dieron al jabali.

### Parte 13a4: la defensa (rodar, la guardia, desviar, la guardia rota, el tambaleo y el aguante)

- **Las animaciones** (`tools/combate/defensa.py`, en `animaciones/jugador.json` con las demas; `COMBATE`, como los de la
  espada): `rodar` (la voltereta: se agacha, se lanza con la barbilla recogida, la vuelta entera hecho una bola y se levanta),
  `paso_atras`, `espada_bloquear` (en bucle: la hoja cruzada delante; el juego la pone en el cuerpo de arriba encima de quieto o
  andando), `espada_bloquear_golpe`, `espada_desvio`, `guardia_rota`, `tambaleo` y `tambaleo_fuerte`. Lo que usa el juego de
  cada clip, ademas de `corta`, `avance` y `combo`: `rodar` (desde cuando se puede rodar cortando lo que queda), `inmune` (cuando
  no le hace nada un golpe) e `hiper` (cuando un golpe no le tambalea: el fuerte desde que se carga hasta que corta);
  `Animaciones.Clip.rodar/inmune/hiper`. El `avance` negativo es hacia atras.
- **Rodar** (la tecla `key.darkcraft.rodar`, Alt izquierdo, en el apartado "Dark Craft" de los Controles; `EntradaCombate.rodar`):
  hacia donde se pulsa para andar (desde la camara; en primera persona, desde el jugador) y, sin nada, el paso atras (mirando al
  fijado o hacia donde mira). Solo en el suelo; corta lo de antes desde su `rodar` (los golpes, cuando acaban de cortar; la
  carga del fuerte, siempre). El cuerpo se vuelve hacia donde rueda (`Animador`: el yaw del clip) y la cabeza no sigue a la
  camara mientras rueda o se tambalea. Lo que pide se guarda como los golpes (`Estado.guardada` y `guardadaYaw`; se mira cada
  tick).
- **La guardia** (`Arma.use`: el boton derecho, dejandolo pulsado; si se mira una puerta o un arcon, lo del juego): no mientras
  golpea, rueda o se tambalea; anda al 45 % (`EntradaCombate.enGuardia`: el juego frena a un 20 % al usar algo). En el servidor
  (`combate/Defensa`, con los golpes de alguien —con la mano, un proyectil o lo que lance; no el fuego ni las caidas— que le
  llegan de delante, a menos de 100 grados de hacia donde mira): al principio de la guardia (`PARAR_TICKS`, 5; solo si la de
  antes empezo hace 12 o mas: `Estado.puedeParar`, asi no vale pulsar sin parar) y no un proyectil, **lo desvia**
  (`LivingAttackEvent` cancelado: no le hace nada; el que ataco, aturdido 2 s —`combate/Postura`: lentitud y debilidad
  escondidas; los enemigos de la 13b tendran su animacion y el critico— y echado atras; la animacion `espada_desvio`, el sonido y
  chispas); si no, **lo para** (`LivingHurtEvent`: recibe lo que no para el arma, `Arma.guardia`, el 60 % con la espada; gasta `10
  + dano x 3 x (1 - estabilidad)` de aguante; empuja la mitad; `espada_bloquear_golpe`); sin bastante aguante, **la guardia se
  rompe** (deja la guardia, `guardia_rota`). Las chispas del metal, `Particulas.CHISPA` (`chispa_metal`, a plena luz; en el
  cliente `ParticulasCombate.Chispa`).
- **El tambaleo**: un golpe que no para la guardia corta lo que hacia (y la guardia): `tambaleo` y, con 7 o mas de dano,
  `tambaleo_fuerte`; no en lo que no se tambalea (`hiper`). Rodando, en su `inmune`, no le hace nada (`Combate.inmune`).
- **El aguante** (`Estado.aguante`, 100; se recupera 34 por segundo desde 0,6 s despues de gastarlo, con la guardia al 40 %):
  cuestan los ligeros 12, el de correr 14, el fuerte 22, rodar 15 y el paso atras 9 (`Combate.coste`, `gastar`; puede quedar
  por debajo de 0). De momento solo manda en la guardia (`Combate.AGUANTE_MANDA`, false: sin la barra no se ve; las barras van
  "mas adelante").
- Los sonidos (de `combate.py`): `combate.bloquear`, `desvio`, `guardia_rota`, `rodar` y `paso_atras`; el ffmpeg con `bitexact`
  (el mismo sonido sale siempre en el mismo fichero).
- Pruebas: en el plan `combate`, `defensa13a4` (los golpes se los da un jabali viejo quieto delante, `golpeDelJabali`, con la
  dificultad en normal): rodar de lado (y un golpe en medio, que no le quita nada), el paso atras, un golpe parado (le quita el
  40 %), la guardia rota (con el aguante a 5), el desvio (el golpe en cuanto empieza la guardia nueva: nada y el jabali
  aturdido) y los tambaleos; capturas `cliente_defensa<NN>_<que>`.

### Parte 13a5a: la katana, la daga y los efectos de las armas

- **Las armas** (`combate/Armas`): **la katana** (`katana`: 6,5 de dano, corta de 1,7 a 14,4; en guardia para el 55 %, estabilidad
  0,3; sangra, 34 por golpe) y **la daga** (`daga`: 4, de 1,5 a 6,7; 40 % y 0,2; envenena, 38 por golpe). Sus modelos, en
  `armas3d.py` como la espada: la katana (`hoja_katana`: la seccion shinogi-zukuri de ocho puntos, curvada hacia el lomo, el
  kissaki; el habaki dorado, la `tsuba` ovalada con su seppa, el fuchi, la tsuka forrada de ito y el kashira; texturas
  `arma_katana_hoja` —el acero azulado con su grano, el shinogi-ji brunido y el hamon ondulado con su nioi y su nie— y
  `arma_tsuka_ito` —la seda cruzada en rombos sobre la piel de raya—) y la daga (la hoja en rombo, la guarda corta, el puno de
  cuero y el pomo).
- **Sus animaciones** (`tools/combate/katana.py` y `daga.py`, las mismas que la espada: guardia, llevar, los tres ligeros, la carga,
  el fuerte y el de correr, cada una con su `COMBATE`): la katana en seigan, el tajo horizontal, el reves que sube y el corte
  vertical con un paso, la carga en jodan y el kesa giri; la daga, muy deprisa y de cerca (la punalada recta, el tajo corto y la
  punalada larga echandose encima; la carga junto al hombro). Las de la guardia, de cada tipo (`defensa.Guardia`: la mano, la
  hoja, el filo y el codo bloqueando y en la guardia de siempre, el brazo izquierdo y lo que se aparta al parar y al desviar;
  `defensa.TIPOS` y `guardias()`, que junta las de cada modulo): `<tipo>_bloquear`, `_bloquear_golpe` y `_desvio`. El tajo
  suena mas agudo con la katana y, con la daga, mas agudo aun y mas flojo (`Combate.tajo`).
- **Los efectos** (`combate/Estados`, en el servidor; `Arma.efecto` y `acumula`, con `Arma.con`): **sangre, veneno, escarcha y
  aturdir se acumulan** golpe a golpe (`acumula` por golpe; cuando llega a la resistencia, 100, salta y se vacia; si en 3 s no
  se acumula mas, baja 12 por segundo): la hemorragia (el 10 % de la vida que puede tener mas 6, de golpe, con un chorro de
  sangre y su sonido), el veneno (medio corazon por segundo 12 s), la congelacion (el 8 % mas 4 y, 10 s, mas despacio y un 20 %
  mas de dano) y el aturdimiento (1,5 s, `Postura`); **fuego, sagrado, almas y la magia arcana dan dano de mas** en cada golpe
  (`acumula` es la fraccion; el fuego, una de cada cuatro veces, quema 4 s). Las particulas, las de los fuegos de cada color
  (`Fuegos`: la sangre roja, el veneno verde, la escarcha blanca, lo sagrado dorado, las almas azules, lo arcano morado). Los
  danos propios `darkcraft:hemorragia`, `veneno`, `congelacion` y `quemadura` (`data/darkcraft/damage_type`; no los para la
  armadura ni empujan: las etiquetas `bypasses_armor` y `no_impact`) con su mensaje de muerte, que dice quien fue (`combate.py`,
  `DANOS`, en los idiomas). Los sonidos `combate.sangrado` y `combate.veneno`. `Estados.SALTOS` cuenta lo que ha saltado (para
  las pruebas); `Estados.activo(ser, efecto)`.
- **La cadena de los ligeros** sigue si el siguiente se pide hasta 0,35 s despues de acabar el de antes (`Combate.CADENA`, 7
  ticks; `Estado.finCadena`): con la daga, que acaba muy deprisa, el tercero volvia al primero.
- Pruebas: en el plan `combate`, `armas13a5`: la katana contra un jabali viejo (la guardia, los tres ligeros —el sangrado tiene
  que saltar—, el fuerte) y la daga (los tres ligeros —el tercero tiene que ser el tercero— y el veneno); capturas
  `cliente_armas<NN>_<que>`.

### Parte 13a5b: el mandoble y la lanza, a dos manos

- **Las armas** (`Armas`; `Arma.dosManos` y `Arma.peso`, con `aDosManos(peso)`): **el mandoble** (`mandoble`: 11 de dano, corta de
  3,4 a 22,4; para el 70 %, estabilidad 0,55; sus golpes cuestan 1,6 veces el aguante —`Combate.coste(p, clip)`— y mientras golpea
  no le tambalean: `hiper` en los ligeros) y **la lanza** (`lanza`: 6,5, de 13 a 25,6 —la hoja y el asta de delante—; 45 % y 0,3;
  1,1). Sus modelos (`armas3d.py`): el mandoble (la hoja de 15 con la acanaladura en la primera mitad, los ganchos de parar, el
  ricasso forrado de cuero, la guarda en cruz grande con los gavilanes curvados y los dos aros —`anillo`—, el puno de 9 para las
  dos manos y el pomo de pera —`torno_z`: lo redondo a lo largo de z—) y la lanza (el asta de fresno —la textura nueva
  `arma_asta_fresno`—, el regaton, la atadura de cuero, el cubo con sus anillos y el clavo y la hoja de laurel con su nervio,
  `hoja_lanza`). En primera persona las largas se ven mas pequenas (`display`: `min(0,68, 17 / largo)`).
- **Las dos manos** (`tools/combate/dosmanos.py` y `Mov.dos_manos`): la izquierda coge el puno `dist` pixeles por debajo de la
  derecha (negativo: por encima, hacia la punta, la lanza; `dist` puede cambiar con el tiempo: en las estocadas el asta corre por
  la mano de delante) con la hoja de la derecha; los dos hombros se meten un poco hacia dentro y hacia delante (`hombros`: el
  desplazamiento de los huesos `brazo_d` / `brazo_i`, que el juego mezcla con los giros; los brazos del juego son cortos para lo
  anchos que son los hombros). **Las manos van en los ejes del pecho** (`Mov.arma(..., marco="pecho")`: como si el cuerpo
  estuviera derecho; el golpe sale de lo que se tuercen la cadera, la cintura y el pecho) y **cada agarre se ajusta para que
  lleguen las dos** (`dosmanos.cabe`: las munecas a menos de 6,8 de sus hombros —el brazo del juego llega a 7,12— y los punos
  fuera del pecho; `ajustar_claves` pone otra clave en medio donde a medio camino no llegarian). Las direcciones que tienen que ir
  hacia un sitio del mundo (la lanza hacia delante aunque el cuerpo este de lado) se pasan al pecho con `al_pecho`. Para revisar:
  `movimientos.alcance(m, esq)` (lo que le falta a cada mano para llegar; en las de dos manos, como mucho medio pixel) y las vistas
  (`vista_cuerpo`: la caja de cada arma, `m.vista`).
- **Sus animaciones** (`mandoble.py` y `lanza.py`, cada una con su `COMBATE`): el mandoble (la guardia en diagonal, llevarlo en el
  hombro derecho, el tajo en diagonal desde el hombro hasta abajo a la izquierda, el reves que sube, el golpe de arriba abajo
  hasta el suelo con un paso, la carga en alto detras de la cabeza, el fuerte y el salto corriendo; la punta nunca se mete en el
  suelo) y la lanza (la guardia de lado con la lanza al frente, llevarla cruzada, la estocada recta y la alta con el asta que
  corre por la mano de delante, el barrido de derecha a izquierda, la carga como un arpon por encima del hombro, la estocada
  fuerte hacia abajo con un paso largo y la de correr). Sus guardias (`defensa.Guardia` con `dos`, `vista`, `ajustar` y
  `desvio_giro`: lo que se vuelve el cuerpo al desviar; la lanza bloquea con el asta atravesada como un baston y al desviar la
  sube).
- **En el juego**: el animador pone `<tipo>_llevar` de las de dos manos en los dos brazos y del todo (`Animador`, `mBrazos`) y no
  pone lo de la otra mano (`wSostI`); lo de la otra mano no se dibuja (`DibujoCuerpo`). El tajo suena mas grave con el mandoble y
  mas agudo con la lanza. **El aguante se recupera tambien en el cliente** (`Combate.recuperar`, desde `CombateServidor.alTick` y
  `EntradaCombate.tick`: antes en el cliente solo bajaba).
- Pruebas: en el plan `combate`, `armas13a5b`: el mandoble contra un jabali (la guardia, los tres ligeros —el primero cuesta 19,2
  de aguante en el cliente y en el servidor y un golpe en medio no le tambalea—, la carga, el fuerte y andando con el en el
  hombro) y la lanza (la guardia, las estocadas, el barrido, la carga y el fuerte); capturas `cliente_armas08..19`.

### Parte 13a5c: el hacha, la maza y el escudo

- **Las armas** (`Armas`): **el hacha de guerra** (`hacha`: 8,5, corta de 8 a 15,8; 50 % y 0,3; pesa 1,25 —`Arma.pesa`—) y **la
  maza de pestanas** (`maza`: 8, de 8,6 a 15,6; 50 % y 0,35; pesa 1,3; aturde, 34 por golpe: al tercero), de una mano y con los
  mismos golpes (`tools/combate/hacha.py`, `todas(tipo)` y `combate(tipo)`: el hachazo en diagonal desde encima del hombro
  derecho, el reves que sube con el filo por delante, el golpe de arriba abajo con un paso, la carga detras de la cabeza con el
  brazo izquierdo delante, el fuerte hasta casi el suelo y el salto corriendo; la mano en los ejes del pecho y ajustada para que
  llegue: `dosmanos.cabe1` y `golpe1`; sus guardias, `guardia_de(tipo)`). Sus modelos (`armas3d.py`): el hacha barbuda (el mango
  de fresno con el puno y el remate, el ojo con su cuna, la hoja —`hoja_hacha`: una rejilla de hondura y alto, la barba que baja
  junto al filo y el filo curvo, en bisel— y el pico de atras) y la maza (el mango de hierro, el collar, las seis pestanas en
  punta —un perfil de grueso 0,36 girado— y el remate).
- **El escudo de caballero** (`escudo`; la clase `combate/Escudo`: para el 100 % de lo de delante, estabilidad 0,72): en la mano
  izquierda, con un arma de una mano (con una de dos manos no cuenta: `Escudo.de`). **El boton derecho con un escudo en la otra
  mano es su guardia** (`Arma.use` lo deja pasar —`PASS`— y el juego prueba con la otra mano: `Escudo.use`); `Arma.enGuardia`
  cuenta tambien el escudo y `Defensa.guardia(p)` da con que se para (el tipo de sus animaciones —"escudo"—, lo que para y la
  estabilidad: el golpe parado, `escudo_bloquear_golpe`, y el desvio, `escudo_desvio`). El modelo (`armas3d.escudo`, en los ejes de
  la mano: la cara hacia su +x, lo de arriba hacia su +z, a lo largo del antebrazo su y): las tablas abombadas con la cara
  pintada (`arma_escudo`: el campo azul, la bordura de oro siguiendo el contorno y el arbol aureo —`ciudad._arbol_emblema`—, con
  la pintura gastada) y el dorso (`arma_escudo_dorso`: las tablas y los clavos), el canto, el reborde de hierro y las dos
  correas; como se ve en el inventario y en primera persona, `display_escudo`. Se dibuja en el antebrazo como las armas
  (`DibujoCuerpo`). **Sus animaciones** (`tools/combate/escudo.py`, el brazo izquierdo con `Mov.arma("i", ...)` en los ejes del
  pecho): `escudo_llevar` (el antebrazo delante y el escudo a la izquierda), `escudo_bloquear` (delante del pecho, el cuerpo un
  poco vuelto), `escudo_bloquear_golpe` y `escudo_desvio` (sale hacia fuera apartando el golpe). En el animador: llevandolo, el
  brazo izquierdo (`wLlevaEscudo`, `mBrazoI`; golpeando con el arma, el escudo sigue delante); en guardia, el brazo y el pecho
  (`mEscudo`); lo del combate con el escudo, todo menos el brazo derecho (`mSinBrazoD`).
- Pruebas: en el plan `combate`, `armas13a5c`: el hacha contra un jabali (la guardia, los tres ligeros y el fuerte), la maza (cinco
  ligeros: el aturdir tiene que saltar) y la espada con el escudo (llevandolo; fijado al jabali —en guardia el jugador mira adonde
  mira la camara—, en guardia con el escudo un golpe de 6 no le quita nada; el desvio con el escudo; un golpe de la espada con el
  escudo delante); capturas `cliente_armas20..29`.

### Parte 13b1: el soldado hueco (su cuerpo, su armadura, como se mueve y su muerte en ceniza)

- **El cuerpo y la armadura** (`tools/enemigos/hueco.py`, con lo comun de `malla3d.py` y `pintura.py`): una malla de verdad, con
  proporciones de verdad (unos 31,6 pixeles: 1,97 bloques; la cabeza, una septima parte), hecha como en Blender: piezas de secciones
  a lo largo de un camino (`malla3d.tubo`: el tronco, los brazos, las piernas, la cofia, el casco —un perfil que da la vuelta—, la
  bota y el pie) y laminas (`lamina`: la cara, la sobreveste, los faldones —con sus dos caras—, la falda de la cota en dos
  mitades), cada punto con sus dos huesos y el peso del primero (como el caballero) y su normal (la luz suave). El esqueleto
  (`esqueleto()`: los nombres del caballero mas `cuello`, `pie_d`/`pie_i` y los faldones `faldon_d1..3` y `faldon_a1..3`; el agarre,
  1,35 por debajo de la muneca): la cota de malla hasta medio muslo (abierta delante y detras: cada mitad de la falda sigue a su
  muslo), las mangas de malla hasta el codo, el gambeson acolchado y un brazal de cuero en el antebrazo, el puno cerrado con su
  pulgar, las calzas de lana, las botas con la vuelta y el pie con su suela, la sobreveste azul con la cenefa de oro y el arbol
  aureo (`ciudad._arbol_emblema`) y sus faldones rotos por abajo, el cinturon con la hebilla y la bolsa, la cofia de malla con la
  esclavina (el borde de anillos de laton) y el hueco de la cara (transparente en la textura), la cara seca y hundida (`cara_z`:
  las cuencas, los pomulos, las mejillas hundidas, la nariz pegada, los labios retirados) con los ojos en el fondo de las
  cuencas (modo "brilla") y su halo (modo "suma"), y dos cascos (grupos: `capacete`, el de ala ancha, y `nasal`). **La textura**
  (512 x 512, 8 texeles por pixel como los bloques): cada pieza tiene su rectangulo (`empaquetar`) y su pintor, que pinta texel a
  texel sabiendo donde cae cada uno en el cuerpo (`Pieza.mapa`: el ruido en 3D sigue de una pieza a otra): la malla anillo a
  anillo (`pintura.malla_anillos`), la tela con su trama, la suciedad y los bordes rotos (`tela`, `borde_roto`), el cuero, el
  acero con su oxido, la piel seca (`piel`) y la cara pintada desde su forma (lo hundido, oscuro; los dientes, las arrugas).
  `python3 tools/enemigos/enemigos.py` lo escribe todo (`cuerpos/soldado_hueco.json`, formato 2: con normales, triangulos, grupos
  y modos; `textures/entity/soldado_hueco.png`; las animaciones; los textos, el objeto de invocar, las particulas y el sonido).
  **Verlo sin el juego**: `vista_malla.c` (un dibujante en C para mallas: normales suaves, recortes, caras de atras quitadas, lo que
  brilla con su halo, sombra del sol, de dia o de noche; `vista_malla.py`) y `hueco.vistas(carpeta)`; `hueco_mov.py --vistas DIR`
  (tiras de fotogramas de cada animacion, con la espada y el escudo como cajas). **En Blender** (`tools/enemigos/blender_hueco.py`;
  `codigo(commit)` arma en el Blender del usuario, por el MCP, la escena `DC_enemigos`: cada parte con su textura —bajada del
  repositorio y metida en el .blend—, el esqueleto con todos los huesos hacia +Y y sin roll —asi su giro es el del juego—, los
  grupos de vertices y el modificador, la espada y el escudo —los modelos de los objetos— colgados de las manos, y una accion por
  animacion, con los faldones donde los deja la tela; con suelo, luces y camara; deja la escena de antes del usuario en la
  ventana —`esc["anterior"]`—). Ejes de Blender: X = x / 16, Y = -z / 16, Z = y / 16.
- **Las animaciones** (`tools/enemigos/hueco_mov.py`; `movimientos.Mov` sirve: con pie, la IK de la pierna llega al tobillo y el
  pie se pone como pide `Mov.pie` o plano; el agarre, `esq.agarre`): `quieto` (encorvado, el arma baja, el escudo colgando, respira
  mal y la cabeza da tirones), `andar` (la ronda a 1,15 bloques por segundo; `marcha`: los pies ruedan —el talon al pisar y la
  bola al despegar— sin resbalar, las rodillas dobladas y un pie que arrastra), `correr`, `guardia`, `alerta` (el respingo; acaba
  en la guardia) y `muerte` (se dobla, cae de rodillas y se derrumba de cara al suelo). Las espadas no se meten en el suelo.
- **En el juego**: `enemigos/Enemigos` (el tipo `darkcraft:soldado_hueco`, 0,62 x 1,95; el objeto `invocar_soldado_hueco` —donde
  se pulsa aparece uno— en la pestana "Dark Craft · Enemigos"; el sonido `enemigos.ceniza`) y `enemigos/SoldadoHueco` (26 de vida;
  la variante —0 espada y escudo con capacete, 1 lanza y escudo con nasal, 2 hacha con capacete, 3 maza y escudo con nasal— con
  las armas de Dark Craft; la ronda despacio alrededor de donde aparecio —`Ronda`, a `ANDAR` 0,56 de la velocidad: ~1,15 bloques
  por segundo—; `Vigilar`: al ver a un jugador —no en creativo— a 14 se pone alerta y le mira en guardia hasta que se va; de
  momento no ataca; lo que hace de una vez va al cliente con `ACCION` y `ACCION_T`). **Al morir** (`tickDeath`): cae (`CAE`, 34
  ticks), se deshace en ceniza (`CENIZA`, 42: particulas `ceniza_hueco` y `brasa_hueco` por donde esta tendido) y se va del mundo.
  En el cliente, `client/enemigos/DibujoHueco` (la malla con `client/cuerpo/DibujoMalla` —cada punto se calcula una vez, las
  normales giradas, triangulos; y la ceniza: cara a cara, de la cabeza a los pies, al rojo por el borde, gris, se encoge y se la
  lleva el aire— con `entityCutout`, o `entityTranslucentCull` mientras se deshace; los ojos y su halo con `RenderType.eyes`; las
  armas en el agarre como las del caballero) y `client/enemigos/AnimadorHueco` (quieto o en guardia, andar y correr con la fase
  por lo andado, en guardia de cintura para arriba, la alerta, la muerte, la cabeza y el cuello hacia donde mira; **los faldones**,
  un pendulo con muelle que cuelga a plomo, se va atras al andar y no deja que los muslos lo atraviesen). La textura es suelta y
  con mipmaps (`TexturaBarco.de("darkcraft:entity/soldado_hueco")`). Unos 6.400 puntos por soldado.
- Pruebas: el plan `enemigos` (`gh workflow run build.yml -R ferranxd7/dark_craft --ref RAMA -f plan=enemigos`, unos 20 minutos; y
  corto en el completo, despues del combate): cuatro soldados en el patio de armas (de frente, de lado, de espaldas, la cara y de
  noche), uno que anda (su IA unos ticks antes: sin estar en el suelo no hace el camino), otro que se pone alerta y otro que muere
  (cae, se deshace y se va del mundo); capturas `cliente_hueco<NN>_<que>` y la linea `enemigos 13b1: mal N`.

### Parte 13b2: la pelea del soldado hueco (sus golpes, el escudo, el tambaleo, la guardia rota, desviado, rodear y avisar), las runas y lo que suelta

- **Las animaciones de la pelea** (`tools/enemigos/hueco_pelea.py`; `hueco_mov.guardar` las junta con las de la 13b1 en
  `animaciones/soldado_hueco.json`, con lo de `COMBATE` en cada clip): `tajo` (en diagonal del hombro derecho a la cadera izquierda,
  la preparacion lenta —se ve venir—), `reves` (el segundo de la tanda: empieza donde acaba el tajo, el `combo`), `estocada` (con un
  paso largo), `escudo` (el golpe de escudo), `bloquear` (cubierto, en bucle), `bloqueo`, `tambaleo`, `tambaleo_fuerte`,
  `guardia_rota` y `desviado` (con `abierto`: cuando entra el critico de la 13b3), `paso_atras` y `guardia_andar` (y `_i`, `_d`,
  `_a`: en guardia hacia los cuatro lados, los pies uno delante del otro). Las manos por claves (t, agarre, hoja, filo, codo): el
  agarre y el codo en los ejes del pecho y **la hoja y el filo en los del cuerpo** (`_mano` los pasa con lo torcido del cuerpo en
  cada clave: asi la estocada va recta al frente aunque el cuerpo se incline); un tajo es un giro de la hoja en su plano
  (`tajo(fi, arriba)`). Revisar: `python3 tools/enemigos/hueco_pelea.py --vistas DIR [--solo tajo,...]` (las tiras y lo que le falta
  a cada mano —`alcance`: tiene que ser 0— y lo mas bajo de la punta: no se mete en el suelo). `Animaciones.Clip.abierto` (nuevo).
- **La pelea** (`enemigos/SoldadoHueco`; el formulario: "rodean, esquivan, bloquean, se cubren y cambian de ataque", "que avisen a
  los de cerca"): el objetivo `Pelear` (lejos, corre —`CORRER`—; cerca, se acerca en guardia —`GUARDIA`—; a tiro, ataca —lo que
  elige segun lo que lleva y lo cerca que esta, y a veces el segundo golpe: `siguiente`—; si no, le rodea de lado —`strafe`— a
  veces cubierto con el escudo y se aparta si esta demasiado cerca; **listo para atacar y casi a tiro, va derecho a por el**
  —`listo`: rodeando a la distancia justa no llegaba nunca, en la build 172 estuvo 14 s a 2,5-2,6 sin atacar—; cuando el jugador
  empieza un golpe, se cubre (con escudo) o da un paso atras (el del hacha)). Lo que hace de una vez es una **accion** (`hacer`: `ACCION`, `ACCION_T` y `ACCION_YAW`, que
  van al cliente): en el servidor (`tickPelea`, desde `aiStep`, tambien sin IA) sigue al enemigo mientras se prepara, se echa
  adelante lo del `avance` (sin pasar a traves de el), suena el tajo y **barre lo que toca su arma** (`HojaHueco`: la hoja de sus
  animaciones en el mundo, como la del caballero; en el golpe de escudo, el escudo) y le da una vez por golpe (el dano `TAJO`,
  `REVES`, `ESTOCADA`, `ESCUDO` por `fuerza()`, con el tipo de dano `darkcraft:golpe_enemigo`: escala con la dificultad y su mensaje
  de muerte es "X cayo ante Soldado hueco"; pasa por la defensa del jugador: rodar, parar y desviar de `Defensa`; sangre si le
  dio y no lo paro). **Cubierto** (`CUBIERTO`) para lo de delante (`deDelante`, 80 grados) a costa del aguante de su escudo
  (`AGUANTE_ESCUDO` 70; cada golpe `12 + dano x 1,4`; se recupera): `bloqueo`, chispas y el sonido; sin aguante, **la guardia se
  rompe** (`guardia_rota`, abierto). Un golpe le **tambalea** (corta lo que hacia; `tambaleo_fuerte` desde 9), salvo en lo fuerte
  de su ataque si aguanta su postura (`POSTURA` 14). **Desviado**: el `Postura.aturdir` del desvio del jugador (o una maza) le pone
  `desviado` si atacaba (abierto). **Avisa** (`alertar`: los de cerca —`AVISA` 16— que estan en calma van a por el mismo poco
  despues). Sin la bola de experiencia ni el rojo del juego al recibir un golpe.
- **En el cliente** (`client/enemigos/AnimadorHueco`): andar en guardia hacia donde va (las dos de al lado de la direccion en los
  ejes del cuerpo), cubierto (`bloquear`, de cintura para arriba si anda), lo que hace de una vez (entra en 0,08 s; si empieza
  otra cosa, lo de antes se queda un momento —`antes`— y se va en 0,12 s) y **hacia donde mira el cuerpo** (`yaw`: en una accion el
  suyo; alerta, hacia el enemigo; lo usa `DibujoHueco`).
- **Las runas** (`runas/Runas`; "runas (la moneda)"): las que lleva cada jugador (en sus datos que no se pierden al morir), las que
  da el soldado al morir (`RUNAS` 36 a 52, mas el de la lanza o el hacha; del cuerpo salen hacia el las chispas doradas) y su canal
  (`darkcraft:runas`: la cuenta y lo ganado). En el cliente, `client/runas/HudRunas`: abajo a la derecha, la runa
  (`textures/gui/runa.png`, de `enemigos.py`) y la cuenta; al ganar, "+N" en dorado y la cuenta sube. De momento no se pierden al
  morir (recuperarlas donde se murio va con los puntos de descanso). **En la interfaz, la mezcla otra vez antes de cada dibujo con
  transparencia**: `GuiGraphics.fill` la quita al acabar (en la build 172 la runa salia como un cuadrado dorado).
- **Lo que suelta** ("a veces objetos: armas y escudos"): su arma (8 %) y su escudo (6 %), al deshacerse en ceniza
  (`dropAllDeathLoot` se guarda hasta `CAE`). **Los pasos** con la cota de malla (`enemigos.pasos_malla`, sintetizados en
  `enemigos.py`).
- **Las voces** (ElevenLabs, el flujo "Dark Craft 13b - el soldado hueco (voces)": 20 sonidos de `eleven_text_to_sound_v3` —al verte,
  al atacar, al recibir, al morir y los gemidos de guardia—, juntados en `soldado_hueco_voces_todas.wav`, 20 huecos de 6 s en ese
  orden): desde aqui no se pueden bajar (el proxy no deja llegar a `elevenlabsusercontent.com`); el usuario lo baja y lo adjunta.
- Pruebas: el plan `enemigos` tambien hace la pelea (`pelea13b2`, y en el completo despues de la 13b1): uno de espada y escudo con su
  IA contra el jugador quieto (con resistencia: sin dano), que le golpea de vez en cuando (la primera vez de cada cosa, una
  captura); a mano (sin IA, que la accion sigue): cubierto hasta que se le rompe la guardia (abierto y sin dano), el tambaleo, su
  tajo desviado (la guardia del jugador en el servidor justo antes), su estocada parada (la tecla de usar de verdad), uno que avisa a
  otro que no ve al jugador, y la muerte del de la lanza (las runas en el servidor y en el cliente, la interfaz y lo que suelta);
  capturas `cliente_pelea<NN>_<que>` y la linea `pelea 13b2: mal N`. **En guardia el jugador mira hacia el punto de mira** (lo
  que mira la camara): con la camara de lado, para la prueba, `EntradaCombate.pruebaHacia` vale tambien para la guardia
  (`Camara.apuntado`). **Los pasos de la prueba van por el orden en que se ponen**
  (`steps` no se ordena: uno puesto antes con una hora mas tarde hace esperar a los de despues); `pelea13b2` ordena los suyos. Los
  pasos cuyo nombre empieza por "·" no se apuntan en el informe (los que miran algo cada tick).

### Parte 13b3: los golpes criticos (por la espalda y de frente, con la guardia rota o desviado)

- **Las animaciones, por parejas** (el caballero y el soldado a la vez, con los mismos tiempos: los dos golpes a los 0,38 y a los
  1,05). Del caballero, `tools/combate/criticos.py` (en `movimientos.todas()`): `critico_espalda` y `critico_frente` (la espada,
  la katana, la daga: la estocada que le atraviesa, la mano en su hombro, la empuja y la saca; de frente, le levanta con la hoja y
  la patada), `critico_espalda_golpe` y `critico_frente_golpe` (el hacha y la maza: con el soldado de pie no se alcanza lo alto de
  su espalda —es mas alto que el caballero—, asi que por la espalda una patada en la corva le hinca de rodilla y van dos golpes de
  arriba abajo; de frente se le van las piernas y el golpe se queda clavado: al arrancarlo, con un paso atras, se le cae de cara
  a los pies) y `mandoble_critico_*` y `lanza_critico_*` (a dos manos y mas lejos: un paso atras para recogerla sin que la punta
  le toque y la estocada con un paso adelante; el `avance` del caballero puede tener varios tramos: `Clip.avanceAhora`). Las
  manos de las de una mano en los ejes del cuerpo; las de dos, pasadas a los del pecho (`_AlPecho`) y ajustadas (`dosmanos.golpe`).
  Del soldado, `tools/enemigos/hueco_critico.py` (en `hueco_mov.guardar`): `critico_espalda_recibe` y `critico_frente_recibe`
  (tambien para el mandoble y la lanza) y `critico_espalda_golpe_recibe` y `critico_frente_golpe_recibe` (de rodillas); lo de
  despues de caer de cara al suelo y levantarse es comun (`_cola_cara`); de rodillas la espada le cuelga con la punta sobre el
  suelo (`_Quieta.colgando`). Lo que usa el juego: del caballero `critico` (t1, parte1, t2, parte2), `distancia` (a cuanto se
  pone el soldado, de centro a centro: 0,80 por la espalda, 0,85 de frente, 1,30 el hacha de frente y el mandoble, 1,45 la
  lanza), `inmune`, `hiper` y `rodar`; del soldado `tendido` y `avance`. **Revisar sin el juego** las dos figuras juntas:
  `python3 tools/combate/criticos.py --vistas DIR [--solo critico_espalda] [--t 0.3,0.38] [--maza]` (`tools/enemigos/vista_par.py`:
  el caballero con la piel de prueba y su arma como cajas y el soldado con su textura, cada uno en su sitio; con el avance de
  los dos). Lo que se mira: que la hoja no le toque antes de tiempo, que entre y salga por donde toca, que los cuerpos no se
  metan uno en otro y que el arma del soldado no se meta en el suelo ni en el caballero.
- **En el juego** (`combate/Critico`, `combate/Criticable`): al pedir un golpe ligero (no corriendo) `Critico.buscar` mira, igual
  en el cliente (para verlo al momento) que en el servidor, el enemigo `Criticable` mas cercano al que mira el caballero (70
  grados): detras de el (en el cono de su espalda, 62 grados, a menos de 1,75) o, si esta `abierto` (la guardia rota, desviado),
  delante (a menos de 2,7), que quepa en el sitio de la animacion (sin bloques y con suelo: `cabe`). El servidor (`Critico.empezar`,
  desde `CombateServidor.empezar`) le pone alli de espaldas o de cara (`recibirCritico`: deja lo que hacia, su animacion, va a
  por el y avisa) y, cada tick, `Critico.tick` da los dos golpes a sus tiempos: el dano del arma por `Arma.critico` (4; la daga 5,
  el mandoble, el hacha y la maza 3,5), sin empujon (`Efectos.sinEmpujon`), con su sonido (`combate.critico`; el segundo de las
  de hoja, `combate.desclavar`, de `combate.py`), mucha sangre y lo de sus efectos. El soldado recibiendo un critico ni para, ni se
  tambalea, ni se aturde, ni le empujan (`isPushable`); si muere en el, sigue con su animacion hasta quedar tendido (lo que le
  empujan tambien) y se deshace en ceniza desde ahi (`tCriticoAlMorir`, `caeTicks`; en el cliente `AnimadorHueco` y
  `DibujoHueco.ceniza`). El `decidir` de `Combate` lleva ahora hacia donde se golpea.
- Pruebas: el plan `enemigos` (y el completo, despues de la pelea): `critico13b3`, cinco casos con un soldado sin IA puesto a mano
  y el golpe ligero de siempre (`pulsa(1)`): por la espalda con la espada (con vida de mas: se levanta), de frente con la guardia
  rota, de frente desviado con el hacha (con su vida: muere en el critico y se va del mundo), por la espalda con el hacha y con el
  mandoble; capturas `cliente_critico<NN>_<que>` y la linea `critico 13b3: mal N` (con las horas de empezar del jugador y del
  soldado en el cliente y en el servidor: tienen que ser la misma). **Las capturas de un momento justo, al acabar de dibujar el
  fotograma** (`ClientCiTest.capturaCuando` / `capturaHecha`, en `RenderTickEvent` END con su fraccion del tick): `shot` desde
  un tick coge el ultimo fotograma dibujado, que con pocos fotogramas por segundo es de hasta 3 ticks antes (en la build 177 el
  hacha de un critico salia todavia en alto y parecia que el jugador iba por detras del soldado; no: los dos empiezan a la vez).

### Parte 13c1: el caballero acorazado (su cuerpo, su armadura, como se mueve, la capa y su muerte en ceniza)

- **El cuerpo y la armadura** (`tools/enemigos/caballero.py`, con `malla3d.py` —`placa`: una lamina con grueso, su cara de
  fuera, la de dentro y los cantos— y `pintura.py`): el esqueleto del soldado (`H.esqueleto()`) mas la capa (`capa_1..4`, que
  cuelgan del pecho) y el penacho (`penacho_1..2`, de la cabeza): el orden de los huesos del cuerpo y de las animaciones es el
  mismo (salen de `K.esqueleto()`). Debajo, lo del soldado (el tronco, la falda de malla, las calzas; el gambeson pintado de
  malla) y encima la armadura de placas entera: la coraza con su arista y el peto, el faldar de tres launas y el culete, las
  escarcelas, el gorjal, las hombreras con sus launas y la bufa, los brazales, los codales y las rodilleras con sus aletas, los
  guanteletes, los quijotes, las grebas y los escarpes; dos yelmos (grupos `almete`, con la vista en rendijas, los agujeros de
  respirar y su cresta baja, y `cimera`, la celada con su nervio, la vista de dos rendijas, las cruces de respirar y el ribete
  de laton), los ojos que brillan detras de la vista, la capa (grupo `capa`: azul con el forro rojo por dentro, de dos caras,
  con pliegues; por debajo de los omoplatos cae por encima del culete, que sale hasta -3,15) y el penacho de crines rojas
  (grupo `penacho`). La textura, de 1024 x 512 (8 texeles por pixel): el acero pulido con su reflejo falso (`reflejo`), el filo
  de luz por el canto de cada placa, rayas finas, abolladuras, oxido y barro, remaches abombados, las estrias de las aletas; la
  del capitan (`caballero_acorazado_capitan.png`) con los filos dorados (solo en las piezas `dorado`) y el arbol aureo en la
  capa. Verlo sin el juego: `python3 tools/enemigos/caballero.py --vistas DIR`.
- **Las animaciones** (`tools/enemigos/caballero_mov.py`): derecho y pesado. Con el escudo (sin prefijo): `quieto` (la espada
  baja a un lado con la punta atras, el escudo colgado), `andar` (0,95 bloques por segundo), `correr` (3,6) y `alerta` (la
  espada sube por fuera: de la punta atras a la punta delante sin pasar por el suelo); con el mandoble (prefijo `dos_`):
  `dos_quieto` y `dos_andar` (al hombro: la hoja apoyada de plano en la hombrera derecha, su linea por `HOMBRO_APOYO`, fuera del
  yelmo y de la bufa; el puno cruzado delante del pecho con el filo hacia dentro: la muneca por fuera), `dos_correr` (cruzado
  delante con las dos manos), `dos_guardia`, `dos_alerta` (del hombro a la guardia: la izquierda coge el puno a medio camino) y
  `dos_guardia_andar[_i, _d, _a]`; y lo del soldado tal cual (su guardia, andar en guardia y cubierto con el escudo, lo que le
  pasa, la muerte y los criticos que recibe). Revisar: `python3 tools/enemigos/caballero_mov.py --vistas DIR [--solo ...]
  [--camaras lado,tres_cuartos,frente,detras,arriba]` (y lo que le falta a cada mano: (distancia, momento)); con la capa y el
  penacho como los mueve el juego, `tira(m, carpeta, vel=bloques_por_segundo)` (`FisicaCapa`, las mismas cuentas que el
  animador).
- **En el juego**: `enemigos/CaballeroAcorazado` sale de `SoldadoHueco`, que tiene ahora los ganchos de lo que cambia
  (`cuerpo`, `textura`, `lleva` —los grupos de la malla—, `estilo` y `clipDe` —"dos_alerta" si lo tiene—, `velAndar`,
  `velGuardia`, `velCorrer`, `ataca`, `posturaFirme`, `elegirVariante`, `armar`, `runas`, `alcance`; `HojaHueco` y
  `DibujoHueco` van con el cuerpo de cada uno). Tres variantes (`MANDOBLE` con el almete y la capa; `ESPADA_ESCUDO`, la celada
  sin capa; `MAZA_ESCUDO`, la celada y la capa) y uno de cada diez es capitan (`CAPITAN`, guardado: el almete con el penacho, la
  capa con el arbol aureo y los filos dorados, 84 de vida —los demas, 54—, 2,4 veces las runas —de 120 a 160— y su nombre,
  "Capitan de los caballeros", el de su mensaje de muerte: `getTypeName`). Armadura 10 y dureza 4, casi no le empujan; aguanta
  18 de golpes seguidos sin tambalearse (el capitan, 26; se olvidan a los 3 s); mas despacio (`ANDAR_K`, `GUARDIA_K`,
  `CORRER_K`: los seres del juego van a unos 44 v² bloques por segundo, con v la velocidad del atributo por eso); los pasos con
  placas (`enemigos.pasos_placas`, de `enemigos.py`). Su pelea, en la 13c2.
  `Enemigos.CABALLERO_ACORAZADO` (0,68 x 2,0) y el objeto `invocar_caballero_acorazado`. En el cliente, el mismo `DibujoHueco`
  y el mismo `AnimadorHueco` (sus animaciones, las de su estilo, y **la capa y el penacho**: la capa son cuatro trozos que
  cuelgan a plomo —o pegados a la espalda si el pecho se inclina hacia delante—, se van hacia atras con lo que anda hacia
  delante (mas los de abajo) y al acelerar, se mecen, se van un poco de lado con los giros y no se meten en el cuerpo: el culete,
  los muslos y las pantorrillas, circulos en el plano y-z en la pose de ahora (`obstaculos`), echan atras cada trozo lo que haga
  falta (`minimo`) y el de encima sigue al de abajo (sin doblarse mas de 20 grados); el penacho, dos trozos que se quedan algo
  atras, se van atras al andar y se mecen; muerto, pegados al cuerpo).
- **En Blender** (`python3 tools/enemigos/blender_hueco.py <commit> soldado|caballero|capitan`, en la escena "DC_enemigos"): el
  caballero (el mandoble, el almete y la capa) a un lado del soldado y el capitan al otro, con sus acciones (43 desde la 13c2:
  tambien las de su pelea).
- Pruebas: el plan `caballeros` (`-f plan=caballeros`, unos 15 minutos; tambien en el `enemigos` y, corto, en el completo):
  como salen en el mundo (de 60: las tres variantes y algun capitan; la vida, el nombre y la armadura del capitan), cuatro
  caballeros en el patio de armas (de frente, de lado, de espaldas —la capa—, la cara, el capitan de frente y de espaldas; de
  noche, los ojos), uno que anda y corre (la capa al correr se tiene que ir atras: mas de 12 grados abajo), las alertas con el
  mandoble y con el escudo y el capitan que muere (se tiene que ir del mundo); capturas `cliente_caballero<NN>_<que>` y la linea
  `caballero 13c1: mal N`.

### Parte 13c2: la pelea del caballero acorazado

- **Las animaciones** (`tools/enemigos/caballero_pelea.py`; `caballero_mov.todas()` y `guardar` las juntan con las demas, 43
  clips, con lo de `COMBATE`): con el mandoble (a dos manos, como `caballero_mov._dos`: el cuerpo por claves desde la guardia a
  dos manos —`_torso`, el cuello y la cabeza deshacen lo que se tuerce: miran al enemigo— y la mano derecha por claves con la hoja
  y el filo en los ejes del cuerpo, pasados a los del pecho con lo torcido de cada momento —`_claves_pecho`—; la izquierda en el
  puno) `dos_tajo` (del hombro derecho en diagonal hasta abajo a la izquierda con un paso; se ve venir: 0,58 s), `dos_reves` (el
  segundo de la tanda: de donde acaba el tajo barre de lado a lado con un paso adelante), `dos_golpe` (por encima de la cabeza y de arriba abajo hasta
  el suelo: se queda clavado de 0,95 a 1,37, el hueco para castigarle), `dos_estocada` (lo recoge junto a la cadera y se lanza
  con un paso largo: se echa adelante 1,6), `dos_tambaleo[_fuerte]`, `dos_desviado` (el mandoble despedido por encima del hombro,
  abierto) y `dos_paso_atras`; con el escudo, `salto` (se agacha, salta 2,8 hacia delante y cae con un tajo de arriba abajo). Lo
  nuevo de `COMBATE`: `hiper` (en lo fuerte de sus golpes) y `suelo` (cuando el arma da contra el suelo y, si se queda clavada,
  cuando la saca: `Animaciones.Clip.suelo`). Revisar: `python3 tools/enemigos/caballero_pelea.py --vistas DIR [--solo ...]
  [--camaras lado,tres_cuartos,frente,arriba]` (y lo que le falta a cada mano) y `--alcance` (**hasta donde llega cada golpe** de
  centro a centro si el otro no se mueve, con lo que se echa adelante: con el mandoble el tajo 3,0, el reves 3,1, el de arriba
  abajo 3,2 y la estocada 4,3; el salto 5,0 con la espada y 4,9 con la maza; con la espada el tajo 2,65 y la estocada 3,7; con la
  maza el tajo 2,5). Lo mas bajo de la hoja (que no se meta en el suelo), `puntas(m)`.
- **En el juego**: `SoldadoHueco` tiene los ganchos de la pelea (`atacar(obj, d)` —el golpe y el siguiente de la tanda, con
  `golpear`—, `deLejos(d)` —un golpe desde mas lejos de lo que alcanza, mirado cada tick mientras esta listo y no esta a tiro—,
  `danoDe(a)`, `empujon(a)`, `tonoGolpe`, `aguanteEscudoMax`, `posturaHiper` —su postura en lo fuerte de su ataque: el `hiper` del
  clip o, si no tiene, desde poco antes de cortar—, `apartarse`) y `esGolpe` cuenta tambien "golpe" y "salto" (el silbido
  fuerte). `CaballeroAcorazado`: con el mandoble (alcance 2,9) el tajo (y el reves, 55 %), el golpe de arriba abajo y, algo
  lejos, la estocada; desde lejos (de 2,9 a 4,0) la estocada con una tirada cada 1,5 s (30 %); con el escudo, los golpes del
  soldado (la espada alcanza 2,5; la maza 2,3) y desde 3,4 a 4,7 el salto (25 % cada 1,5 s). El dano (antes de la dificultad):
  con el mandoble 8 el tajo, 7 el reves, 11 el de arriba abajo y 9 la estocada; con la espada 6, 5, 7 la estocada, 3 el escudo y
  8 el salto; con la maza 6,5, 5,5, 3 y 9; el capitan, 1,25 veces. Empuja el de escudo (1), el de arriba abajo (0,6), el salto
  (0,7) y la estocada con el mandoble (0,35); el tajo no (el tambaleo ya echa atras al que lo recibe: con el empujon el reves de
  la tanda no le llegaba, build 184; el reves, ademas, con un paso adelante del pie derecho: se echa adelante 0,85). En lo fuerte de sus golpes aguanta 1,8 veces su postura (32 de golpes seguidos; el capitan,
  47); su escudo aguanta 100 (el capitan, 130); casi nunca se aparta (20 %). **El arma contra el suelo** (`contraElSuelo`, con el
  `suelo` del clip): el ruido del bloque que golpea, grave, un choque de metal y el polvo de ese bloque; al sacarla,
  `combate.desclavar`. Desviado con el mandoble, `dos_desviado` (abierto: el critico de frente, el de recibir del soldado).
- Pruebas: en el plan `caballeros` (y en el `enemigos` y en el completo), `caballero13c2`: el del mandoble con su IA contra el
  jugador quieto (sin dano), 20 s (que empiece dos golpes o mas y de alguno; la primera vez que corta cada golpe, una captura); a
  mano: su golpe de arriba abajo al jugador sin la resistencia y con hambre (asi no se cura: le tiene que quitar 11), un golpe de
  20 le tambalea quieto y no en lo fuerte de su golpe, su tajo desviado con el escudo del jugador (dos_desviado, abierto) y el
  critico de frente, la estocada desde 3,8 (le llega) y la tanda del tajo y el reves (dos golpes dados); el de la espada y el
  escudo, el salto desde 4,2 (se echa adelante 2 o mas y da), el aguante de su escudo (100) y 12 s con su IA (que ataque);
  capturas `cliente_cabpelea<NN>_<que>` y la linea `caballero 13c2: mal N`.

### Parte 13d1: el aldeano enloquecido (su cuerpo, las armas del pueblo y como se mueve)

- **El cuerpo** (`tools/enemigos/aldeano.py`, con el esqueleto del soldado: valen sus herramientas, sus reacciones, su muerte en
  ceniza y los criticos que recibe; el mandil cuelga de los huesos de sus faldones): la gente del pueblo que ha perdido la cabeza
  ("gente del pueblo enloquecida", "los del pueblo queman"), viva pero consumida y sin armadura: el sayo de lana hasta debajo de la
  rodilla (remendado, chamuscado, con manchas y agujeros, el bajo deshilachado; abierto delante y detras: cada mitad de la falda
  sigue a su muslo), las mangas hasta la muneca, la cuerda de esparto con su bolsa, los calzones con las espinillas vendadas con
  trapos, los zapatos de cuero, la capucha con su esclavina rota y la cara (palida y hundida, ojeras, las venas negras, las cejas
  levantadas, la boca abierta gritando con los dientes, barba de dias, una quemadura y sangre; los ojos, amarillos como una llama,
  que brillan con su halo); y los grupos `sombrero` (de fieltro, de ala ancha) y `mandil` (el de cuero del carnicero, con sangre).
  Tres texturas de 512 x 512 (`aldeano_enloquecido`, `_gris`, `_rojo`: la ropa parda, gris o roja; el mismo reparto). Verlo sin el
  juego: `python3 tools/enemigos/aldeano.py --vistas DIR`.
- **Las armas del pueblo** (`tools/combate/armas3d.py`, como las de la 13a; tambien para el jugador, en la pestana de las armas):
  **la cuchilla de carnicero** (`cuchilla`: la hoja ancha y rectangular, `hoja_plana`, con el lomo gordo y el filo en bisel, y el
  mango con tres remaches; tipo "hacha", 6 de dano, sangra 30), **la hoz** (`hoz`: la media luna con el filo por dentro; "hacha",
  5,5, sangra 40), **el garrote claveteado** (`garrote`: el palo nudoso que engorda con nudos y clavos; "maza", 7, pesa 1,2, aturde
  26), **la antorcha de brea** (`antorcha_brea`: el palo, la cabeza de trapos y la llama —tres planos cruzados por las dos caras con
  la textura animada `arma_llamarada`, 32 fotogramas pintados en `tex_llamarada`: sale apretada de los trapos, se hincha y sube en
  lenguas—; "maza", 4, quema: un 60 % de fuego) y **la horca** (`horca`: el palo largo y tres dientes de lado a lado en la x del
  objeto: con las manos de la lanza quedan tumbados; "lanza", a dos manos). Las texturas nuevas: `arma_acero_viejo` (el acero sin
  pulir con la patina, el oxido que se come el lomo, picaduras, regueros de sangre seca y el filo afinado con mellas, de la v 104 en
  adelante), `arma_madera_vieja` y `arma_garrote`. **Las caras a plena luz** (`"l": 1` en las caras del cargador
  `darkcraft:poligonos`; `modelos3d.A_PLENA_LUZ`, el hueco `llama`): `ModeloPoligonos` les pone la luz entera (`uv2` 240, 240: el
  juego coge lo mas alto entre eso y la luz del sitio) y sin oclusion; los modelos con `RECORTADAS`, `cutout`. **El fuego de la
  antorcha en la mano** (`client/combate/FuegoAntorcha`, lo llaman `DibujoHueco` y `DibujoCuerpo`): de la punta de la llama (14,5
  pixeles desde el agarre por la antorcha) salen chispas que suben, algo de humo y el chisporroteo (las llamas de las particulas de
  los fuegos, no: para una antorcha son grandes y en la build 187 parecian bolas de fuego delante de la cara); el sitio sale de las
  cuentas con el agarre y el giro de la mano, no de la matriz de dibujar (la de la sombra de los shaders es otra). La llama del
  modelo, de colores vivos (con los bordes rojo oscuro, de dia parecia una hoja roja).
- **Las animaciones** (`tools/enemigos/aldeano_mov.py`; el esqueleto del soldado: los hombros en (+-3,05, 25, -0,3)): con una mano
  y la antorcha en la izquierda, `quieto` (encorvado, jadea deprisa, la cabeza ladeada que da tirones, el arma que tiembla y la
  antorcha en alto), `andar` (la ronda a 1,2 bloques por segundo, cojeando), `correr` (4,8, echado hacia delante con el arma en alto
  y la antorcha delante), `alerta` (1,2 s: se endereza, echa la cabeza atras y grita con los brazos abiertos —la antorcha y el arma
  arriba— y se agacha), `guardia` (agachado, la antorcha echada hacia el enemigo y el arma en alto junto al hombro) y
  `guardia_andar[_i, _d, _a]`; con la horca (prefijo `dos_`: la derecha detras y la izquierda 7 mas adelante en el palo,
  `DIST_HORCA`), `dos_quieto` y `dos_andar` (cruzada delante con los dientes arriba), `dos_correr` (por delante, los dientes al
  frente), `dos_guardia` (de lado, los dientes a la altura del pecho del otro), `dos_alerta` y `dos_guardia_andar[...]`. **La
  antorcha, derecha aunque el pecho se eche hacia delante**: las posturas con `_pb` (la hoja y el filo en los ejes del cuerpo,
  pasados a los del pecho con lo que se inclina cada clip: `INC_*`). Y lo que vale tal cual (`prestadas`): del soldado `bloquear`,
  `bloqueo`, los tambaleos, `guardia_rota`, `desviado`, `paso_atras`, la muerte y los criticos que recibe; del caballero con el
  mandoble, `dos_tambaleo[_fuerte]`, `dos_desviado` y `dos_paso_atras`. 34 clips. Revisar: `python3 tools/enemigos/aldeano_mov.py
  --vistas DIR [--solo ...] [--camaras ...]` (las armas como cajas) y `--alcance` (lo que le falta a cada mano: tiene que ser 0).
- **En el juego**: `enemigos/AldeanoEnloquecido` (sale de `SoldadoHueco`; `Enemigos.ALDEANO_ENLOQUECIDO`, 0,6 x 1,9, y el objeto
  `invocar_aldeano_enloquecido`): cuatro variantes (`CUCHILLA`, `HORCA`, `HOZ` y `GARROTE`; las de una mano con la antorcha en la
  otra), la ropa (`ROPA`: el color y si lleva el sombrero —45 %— y el mandil —el de la cuchilla, 85 %; los demas, 15 %—), 20 de vida,
  sin armadura y sin aguante al empujon, mas deprisa que el soldado (`ANDAR_K` 0,66, `GUARDIA_K` 0,59, `CORRER_K` 1,32), de 22 a 34
  runas, a veces suelta la antorcha (10 %) y los pasos, solo los del suelo. Su pelea, desde la 13d2 (abajo).
  `SoldadoHueco.tieneEscudo()` mira ahora que sea un `Escudo` (la antorcha no cubre).
- En Blender (`blender_hueco.py <commit> aldeano|aldeano_horca`): el de la cuchilla y la antorcha con el sombrero y el mandil y el
  de la horca, al lado de los otros.
- Pruebas: el plan `aldeanos` (`-f plan=aldeanos`, unos 15 minutos; tambien en el `enemigos` y, corto, en el completo),
  `aldeano13d1`: como salen en el mundo (de 60: las cuatro cosas, los tres colores, sombreros, mandiles y antorchas), cuatro en el
  patio de armas (de cerca, el de la horca de lado, de espaldas, el sombrero y la cara), de noche (el fuego de las antorchas: tiene
  que salir 20 veces o mas), uno que anda y corre (3 bloques en 1 s o mas), las alertas (`dos_alerta` con la horca; el grito con la
  cuchilla), uno con su IA que se acerca (a menos de 4,5; desde la 13d2 tambien ataca), un golpe que le tambalea y uno que muere y se
  va; capturas `cliente_aldeano<NN>_<que>` y la linea `aldeano 13d1: mal N`.

### Parte 13d2: la pelea del aldeano enloquecido

- **Las animaciones** (`tools/enemigos/aldeano_pelea.py`; `aldeano_mov.guardar` las junta con las demas: 43 clips), a lo loco (los
  cazadores de Yharnam, los aldeanos de Elden Ring): con una mano y la antorcha, `tajo` (el hachazo: el arma por detras de la cabeza
  gritando y abajo en diagonal echandose encima con un paso; el derecho le sigue), `reves` (el segundo de la tanda), `frenesi` (tres
  hachazos seguidos, un paso con cada uno —el derecho, el izquierdo y el derecho— y el arma que sube por fuera del hombro entre uno y
  otro; `corta` con tres tramos), `antorcha` (el antorchazo: atras a la izquierda y de lado a lado a la altura de la cara) y
  `abalanza` (se agacha, salta 2,6 bloques con las piernas recogidas y el arma en alto y cae con el hachazo: `suelo`); con la horca,
  `dos_estocada` (el pinchazo: la mano de atras empuja y el palo corre por la de delante; a veces dos: `combo`), `dos_clavar` (por
  encima del hombro y de arriba abajo), `dos_barrido` (de lado a lado con las manos juntas: aparta) y `dos_embestida` (corre tres
  pasos y la mete). El cuerpo por claves desde la guardia de cada uno (`_torso`, con tirones y el grito: la cabeza que tiembla) y las
  manos por claves (`_arma`, `_antorcha`, `_horca`: el agarre en los ejes del pecho, la hoja y el filo en los del cuerpo, o un golpe
  en su plano: `("tajo", fi, arriba, codo)`); **los pies, por claves en el mundo** (`_pies`, `paso`, `quieto`: con el `avance` del
  clip restado, asi el pie apoyado no resbala aunque el cuerpo se eche adelante). Revisar: `python3 tools/enemigos/aldeano_pelea.py
  --vistas DIR [--solo ...] [--n 10] [--camaras ...]` y `--alcance` (lo que le falta a cada mano y a cada pie —la pierna no llega—,
  hasta donde llega cada golpe con cada arma, tramo a tramo, y lo mas bajo de lo que lleva: que no se meta en el suelo).
- **En el juego**: `SoldadoHueco` sabe ahora de **golpes de varios tramos** (`corta` = t0, t1, t2, t3...: a cada uno, una vez por
  tramo, con su silbido; entre un tramo y otro sigue al enemigo, `giroEntreGolpes`), de **lo que golpea** (`golpea`: el arma, el
  escudo o lo de la otra mano —`HojaHueco.otra`—, con su `grosor`), de **lo de despues de dar** (`alDar`), de si sangra (`sangra`),
  del sonido de cada golpe (`sonidoDe`) y de lo que espera tras atacar (`esperaTras`); `esGolpe` cuenta los nuevos (`frenesi`,
  `antorcha`, `abalanza`, `clavar`, `barrido`, `embestida`; con la horca, la accion es la misma y el clip el `dos_` de su estilo).
  `AldeanoEnloquecido`: lo que alcanza (cuchilla 2,2, hoz 2,0, garrote 2,35, horca 2,9: lo que llegan con `--alcance`), lo que elige
  (`atacar`: con una mano, el antorchazo de cerca, el frenesi o el hachazo —a veces con el reves—; con la horca, el barrido o la clava
  de cerca y si no el pinchazo, a veces doble), desde lejos (`deLejos`, una tirada cada 1,5 s: se abalanza de 3,0 a 4,2; la
  embestida de 3,4 a 4,9), el dano (el hachazo 4,5, el reves 4, cada hachazo del frenesi 3, el antorchazo 3, abalanzarse 6, el
  pinchazo 5, la clava 7, el barrido 4, la embestida 7; con el garrote 1,1 veces, con la hoz 0,95), lo que empuja (el barrido 0,9, la
  embestida 0,6, abalanzarse 0,5, la clava 0,3), **la antorcha quema** (`Estados.quemar`: 3 s, medio corazon cada 0,5 s con sus
  llamas y el sonido al prender; el agua y la lluvia lo apagan; sin sangre) y **sus armas hacen lo suyo al jugador** (`Estados.golpe`
  con `Entity quien`: la cuchilla y la hoz, sangre; el garrote, aturdir: el jugador aturdido se tambalea fuerte), casi sin esperar
  entre un ataque y otro (12 a 37 ticks) y le tambalea un golpe de 8 aun en lo fuerte del suyo (`posturaHiper`).
- **Lo de los efectos no es un golpe**: lo que hacen los efectos de las armas (la hemorragia, el veneno, la quemadura...: estan en
  `minecraft:no_impact`) ya no tambalea al jugador ni se puede parar o desviar (`Defensa.golpe`; si no, cada vez que quemaba se
  tambaleaba), ni lo para el escudo de los enemigos ni les tambalea (`SoldadoHueco.hurt`).
- Los sonidos nuevos (`combate.py`, al final de `SONIDOS`: asi los de antes salen con las mismas semillas): `combate.llamarada` (el
  antorchazo: la llama que corta el aire) y `combate.quemadura` (prender fuego).
- En Blender (`blender_hueco.py <commit> aldeano|aldeano_horca`): las 43 acciones de cada uno.
- Pruebas: el plan `aldeanos` (y el `enemigos` y, corto, el completo), `aldeano13d2`: el de la cuchilla y la antorcha con su IA
  contra el jugador quieto (sin dano), 20 s (3 golpes empezados o mas, alguno dado; la primera vez que corta cada golpe, una
  captura); a mano y al jugador sin la resistencia: el frenesi (tres golpes en un ataque, le quita 6 o mas y la sangre se le acumula
  o salta), el antorchazo (arde; la quemadura le quita 2 o mas en 1,5 s sin tambalearle), se abalanza desde 3,8 (2 bloques o mas y
  da); con la horca, el pinchazo doble (dos golpes), la clava, el barrido (le aparta 0,3 o mas) y la embestida desde 4,4; el del
  garrote, dos tandas (aturde con el cuarto golpe); y 12 s el de la horca con su IA; capturas `cliente_aldpelea<NN>_<que>` y la linea
  `aldeano 13d2: mal N`.

### Parte 13e1: los tiradores huecos, el ballestero y el arquero (su cuerpo, la ballesta y el arco y como se mueven)

- **El cuerpo** (`tools/enemigos/tirador.py`, con el esqueleto del soldado: valen sus herramientas, sus reacciones, su muerte en
  ceniza y los criticos que recibe; un solo cuerpo, `tirador_hueco`, con lo de cada uno en grupos): la cara del soldado (seca, los
  ojos que brillan), el gambeson acolchado de lino hasta medio muslo (`pintar_gambeson`: los canales del acolchado con sus costuras
  y puntadas, las de traves, el lino gastado, sucio de barro y de sangre, rotos con la estopa asomando, el bajo ribeteado), las
  mangas acolchadas, los brazales, las calzas y las botas; **el ballestero** (grupos `cofia`, `bacinete`, `brigantina`,
  `aljaba_virotes`): la brigantina (el pano azul de la guarnicion con las filas de placas y sus remaches de laton —a lo largo de x
  delante y detras y de z en los costados—, tres correas con hebilla, la cenefa de oro del cuello), la cofia de malla del soldado,
  el bacinete en punta (la punta un poco atras; por fuera de la cofia en todas partes) y la aljaba de los virotes colgada detras de
  la cadera derecha (los virotes echados hacia atras: si siguen la aljaba se meten en la espalda); **el arquero** (`capucha`,
  `aljaba_flechas`): la capucha de lana verde con la esclavina cortada a picos y la aljaba de las flechas a la espalda (de la cadera
  izquierda al hombro derecho; asoman las flechas con sus plumas) con su correa por el pecho. Dos texturas de 512 (`PALETAS`:
  `tirador_hueco_ballestero` y `_arquero`, el gambeson pardo o rojizo). Verlo sin el juego: `python3 tools/enemigos/tirador.py
  --vistas DIR`.
- **Arreglado de paso en las caras** (`hueco.py`): las esquinas de abajo de la cara (lo de fuera del hueco se mete hacia atras)
  salian por los lados de la nuca (una punta negra detras del cuello del soldado y del aldeano): `dentro_cofia` mete la cara dentro
  de la cofia; y mirando de lado por el hueco de la cara se veia el cielo a traves de la cabeza (la cofia solo tiene la cara de
  fuera): `pieza_forro` (el forro oscuro de la cofia alrededor de la cara, mirando hacia dentro; desde delante no se ve). En los
  tres cuerpos (el soldado, el aldeano —`mas` 0,04, la capucha— y los tiradores).
- **Las armas** (`tools/combate/armas3d.py`, como las demas): **la ballesta** (`ballesta`: el agarre en la llave, hacia delante +z,
  arriba +y; la cureña de nogal —el codillo de atras mas hondo, la cabeza donde entra la verga—, la nuez de hueso y las cachas y la
  tira del tablero de hueso, la llave de hierro colgando, la verga de acero —`cinta`: una tira de seccion rectangular de cantos
  matados a lo largo de una curva— con las gazas y su atadura de cuerda, el estribo y la cuerda recta de punta a punta) y
  `ballesta_armada` (la verga mas doblada, la cuerda de las puntas a la nuez y el virote encima: el astil de fresno, el cuadrillo y
  dos aletas de cuero; el dibujo de la override `darkcraft:armada` del modelo de la ballesta: `OVERRIDES`; en el inventario, desde
  arriba: `display_ballesta`), y **el arco largo** (`arco_largo`: 28 de alto, casi tan alto como el arquero; el agarre en el puno,
  la pala de arriba +z, la cuerda hacia -y; las palas de tejo —`arco_palas(tension)`: dobladas hacia la cuerda, mas en las puntas—,
  el puno de cuero con la repisa de la flecha, las culatas de hueso y la cuerda). Texturas nuevas `arma_tejo` y `arma_nogal`; las
  de la cuerda y el hueso, las de los bloques (`cuerda_trenzada`, `hueso`). En Java, `combate/ArmaDistancia` (el tipo y el dano de
  lo que tira); `Armas.BALLESTA` y `ARCO_LARGO` **no salen en la pestana** (el jugador las podra usar mas adelante) y los tiradores no
  las sueltan. La propiedad `darkcraft:armada` la pone el cliente (`ClienteEnemigos.alPreparar`): la del ballestero que la lleva
  (`cargada`) o, si no, la etiqueta `Armada` del objeto.
- **Las animaciones** (`tools/enemigos/tirador_mov.py`; 28 clips en `animaciones/tirador_hueco.json`): el ballestero, sin prefijo
  (la ballesta en la derecha y la izquierda debajo del tablero, `dos_manos` a 2,7 por delante): `quieto` (encorvado, la ballesta
  baja delante), `andar`, `correr` (cruzada delante del pecho), `alerta` (se la echa a la cara) y `guardia` (apuntando: **la culata
  en la mejilla**, `_apuntando`: la mejilla en los ejes de la cabeza —`MEJILLA`— pasada a los del pecho con la pose de cada momento,
  `en_pecho`, y el virote hacia delante en los ejes del cuerpo; la cadera vuelta, la cabeza caida hacia la culata) y
  `guardia_andar[_i, _d, _a]`; el arquero, `arco_` (el arco en la izquierda): `arco_quieto` y `arco_andar` (el arco bajo en
  diagonal, la pala de arriba hacia delante; la derecha colgando), `arco_correr`, `arco_alerta` y `arco_guardia` (de lado, el arco
  delante a media altura y la derecha en la cuerda: `_arco_listo`, la cuerda en los ejes del arco —`CUERDA_EN`—) y
  `arco_guardia_andar[...]`; y lo del soldado que vale (`bloquear` —el animador la busca siempre—, los tambaleos, desviado, el paso
  atras, la muerte y los criticos que recibe). Revisar con las armas de verdad (`escena`: el modelo de cada arma en su mano, con
  sus texturas en un atlas junto a la del cuerpo): `python3 tools/enemigos/tirador_mov.py --vistas DIR [--solo ...] [--camaras
  lado,tres_cuartos,frente,detras,arriba,cara,izquierda] [--n 8]` y `--alcance`.
- **En el juego**: `enemigos/TiradorHueco` (sale de `SoldadoHueco`: 22 de vida, de 30 a 44 runas, los pasos sin la malla, no suelta
  nada; `ataca` false: sus disparos, en la 13e2) con su pelea, **`Tirar`**: ve mas lejos que el soldado (`VE_T` 22; le sigue hasta
  `ESCAPA_T` 34) y busca la distancia de tirar: mas lejos de `CORRE` (24) corre, de `LEJOS` (16) se acerca en guardia, mas cerca de
  `CERCA` (7) se aparta de cara a el y entre medias se mueve de lado, cambiando de lado de vez en cuando (y si topa con algo: otro,
  una pared). `BallesteroHueco` (la
  armadura 4; `cargada`, sincronizado y guardado) y `ArqueroHueco` (1; el arco en la otra mano y la derecha libre; `estilo`
  "arco_"). `Enemigos.BALLESTERO_HUECO` y `ARQUERO_HUECO` (0,62 x 1,95) y sus objetos de invocar (los dibujos, de `enemigos.py`:
  `icono_ballestero`, `icono_arquero`). `SoldadoHueco` deja a los que salen de el `distanciaA`, `valido`, `loVe`, `tomarAviso` (el
  aviso de otro, si ya toca) y `yawAccion`.
- En Blender (`blender_hueco.py <commit> ballestero|arquero`): con la ballesta armada y el arco y las 28 acciones de cada uno.
- Pruebas: el plan `tiradores` (`-f plan=tiradores`, unos 15 minutos; tambien en el `enemigos` y, corto, en el completo),
  `tirador13e1`: como salen (el ballestero con la ballesta en la derecha y armada, el arquero con el arco en la izquierda, sus
  texturas, grupos y estilo, sus nombres), dos ballesteros y dos arqueros en el patio de armas (de cerca, de lado, de espaldas —las
  aljabas—, las caras y de noche), uno que anda y corre, las alertas (el ballestero se la echa a la cara; el arquero `arco_alerta`),
  la ballesta sin armar y armada otra vez (la propiedad en el cliente: 0 y 1), uno con su IA contra el jugador (nunca a menos de 6,
  se mueve de lado —1 bloque o mas en 5 s— y, si el jugador se le pone a 3,5, se aparta: 1 bloque o mas en 3 s), un golpe que le
  tambalea y uno que muere y se va; capturas `cliente_tirador<NN>_<que>` y la linea `tirador 13e1: mal N`.

### Parte 13e2a: lo que tiran los tiradores y los disparos del arquero

- **Lo que tiran** (`combate/Proyectil`, un `AbstractArrow`; el tipo `darkcraft:proyectil`, 0,25, en `Armas.SERES`): la flecha y el
  virote (`tipo`, sincronizado; `Proyectil.de(nivel, tirador, tipo, dano, donde, dir)`), a 2,2 y 2,9 bloques por tick (`VEL_FLECHA`,
  `VEL_VIROTE`) con el aire del juego (cada tick se mueve, frena 0,99 y cae 0,05: `alcanza`, `apuntar` —la direccion para dar en un
  punto contando lo que cae, cuatro pasadas— y `ticksHasta`, las mismas cuentas). Al que da, su dano con el tipo `darkcraft:disparo`
  (escala con la dificultad, en `minecraft:is_projectile`; "X fue abatido por Y": `combate.py`, `danos`) y la sangre
  (`Efectos.sangre`), con lo del jugador (`Defensa`): en guardia de delante lo para (con el escudo, todo) y la flecha **rebota**
  (`Combate.de(p).bloqueadoEn` de ese tick; ya no da a nadie) y, si no, se tambalea; **rodando, en su `inmune`, le atraviesa**
  (`canHitEntity`: sigue su camino). A los suyos (`Criticable` los dos) no les hace nada: rebota. Se clava (el sonido segun el
  bloque: madera y lo blando o piedra; los jarrones se rompen y las paredes ilusorias se desvanecen, como con cualquier proyectil),
  se queda 30 s (`CLAVADA`) y no se puede coger. En el cliente, `client/combate/DibujoProyectil` (el dibujo de su objeto,
  `Armas.FLECHA` o `VIROTE` —`combate/Municion`, sin pestana—, girado como las flechas del juego: YP(yaw - 90), ZP(pitch) y YP(90),
  porque la punta va hacia su +z; clavada tiembla y solo se mete la punta) y el silbido al pasar a menos de 4,5 de la camara
  (`Proyectil.alVolarCliente`, que pone `ClienteEnemigos`; una vez cada una). Sus modelos (`armas3d.py`): `flecha` (12,5 de largo: el
  astil de fresno, la culata de hueso con su muesca, tres plumas —`arma_plumas`, gris y blanca a trozos— y la punta de lengueta con su
  cubo) y `virote`; y los del arco y la ballesta segun lo que hacen: `arco_largo_0..3` (sin cuerda: la pone el juego; tensados 0,
  0,33, 0,66 y 1) y `ballesta_tensando` y `_cebada` (para la 13e2b).
- **Los disparos del arquero** (`tools/enemigos/arquero_tiro.py`, en `tirador_hueco.json` con las demas: 31 clips): `arco_cargar`
  (1,2 s: la derecha va por encima del hombro a la aljaba, coge una flecha por la culata a 0,38, la saca hacia arriba y afuera, la
  trae por delante y la encoca a 0,92; el arco se acerca al cuerpo mientras, si no la mano no llega), `arco_tensar` (3,2 s: sube el
  arco hasta apuntar, se pone del todo de lado y tira de la cuerda hasta el ancla —`ANCLA`, junto a la comisura derecha, en los ejes
  de la cabeza—, a 10,5 del agarre —`TENSA`: con estos brazos no llega mas; el hombro izquierdo se adelanta 0,7, `_adelanta`—; la
  flecha de la cuerda a la repisa va hacia el blanco; aguanta tenso y tiembla cada vez mas; puede soltar desde 0,8) y `arco_soltar`
  (0,7 s: la mano sale hacia atras por la cara, el arco se va hacia delante y vuelve a estar listo). Lo que usa el juego (`TIRO`, en
  `combate`): `cuerda` (tramos en que la mano tiene la cuerda; tambien en la guardia, andar en guardia y la alerta), `flecha` (cuando
  la coge y cuando la encoca) y `suelta` (`Animaciones.Clip.cuerda/flecha/suelta`, `enCuerda`). Verlas sin el juego, con la cuerda y
  la flecha como en el juego (`escena`): `python3 tools/enemigos/arquero_tiro.py --vistas DIR [--solo arco_tensar] [--t 0,0.4,1.0]
  [--camaras ...]` y `--alcance`.
- **En el juego**: `TiradorHueco.tirar` (lo llama `Tirar` cuando no esta haciendo nada; si empieza algo, no se mueve), donde estara
  su enemigo (`dondeEstara`: lo que ha andado los ultimos 6 ticks, `velocidadDe`, por lo que tarda la flecha), `aliadoEnMedio` y
  `desviar`. `ArqueroHueco`: sin flecha (`cargado`, sincronizado) encoca; con ella, si le ve a entre 2,5 y 26, tensa (sonido), le
  sigue con el arco (hacia donde estara, algo por encima: `yawAccion` y el pitch, `setXRot`) y suelta al cabo de un rato al azar
  (de 0,9 a 2 s desde que empezo; `sueltaEnseguida` para las pruebas) si le ve y no hay uno de los suyos en medio: la flecha sale de
  donde estaba encocada (`salida`: `SALIDA` en los ejes del cuerpo, girada con el pitch alrededor de la cintura y con el yaw), algo
  desviada (`FALLA`, 0,011 rad) y le adelanta de 0,55 a 1 de lo que anda; el siguiente, de 1,1 a 2,5 s despues. En el cliente,
  `AnimadorHueco` inclina de la cintura para arriba con el pitch tensando y al soltar (`inclinarArriba`: alrededor del eje x del
  cuerpo; la cabeza ya no se inclina aparte) y dice si la mano tiene la cuerda segun las animaciones (`cuerdaDatos`); `ArcoArquero`
  (desde `DibujoHueco`): si la tiene y la mano esta donde podria (detras del arco, en su plano), lo tensado (la distancia al agarre:
  la propiedad `darkcraft:tension` del arco, que registra `ClienteEnemigos`: 0 sin la cuerda en la mano —el dibujo con su cuerda—, y
  si no de 0,05 a 1 —`arco_largo_0..3`—), la cuerda de culata a culata por donde la pellizca la mano (un tubo fino con la textura de
  `cuerda_trenzada`) y la flecha: encocada (de la cuerda a la repisa) o en la mano (cogida a 1,5 de la culata). Los sonidos (de
  `combate.py`, al final): `combate.encocar`, `arco_tensar`, `arco_soltar`, `flecha_vuelo`, `flecha_carne`, `flecha_madera`,
  `flecha_piedra` y `flecha_escudo`.
- Pruebas: en el plan `tiradores` (y en el `enemigos` y el completo), `tirador13e2`: el arquero con su IA contra el jugador (sin
  dano, 25 s: tiene que soltar 2 o mas y dar alguna; capturas en su momento —encocando, tensado del todo con la tension del arco en
  el cliente de 0,8 o mas, al soltar y la flecha en el aire—), a mano una flecha que le da (le quita 6,5 y le tambalea), otra rodando
  (le atraviesa y no le quita nada), otra contra el escudo (la para y rebota) y otra que se clava en el suelo; y de cerca, de lado,
  encoca, tensa y suelta contra un maniqui (que la recibe); capturas `cliente_flecha<NN>_<que>` y la linea `arquero 13e2: mal N`.

### Parte 13e2b: los disparos del ballestero

- **Las animaciones** (`tools/enemigos/ballestero_tiro.py`, en `tirador_hueco.json` con las demas: 34 clips): `apuntar` (3 s: la
  culata en la mejilla, quieto, respira y tiembla cada vez mas; puede disparar desde 0,3), `disparo` (0,55 s: la verga suelta da un
  golpe, la punta sube 7 grados y se va 0,6 atras, la cabeza con ella, y vuelve) y `armar` (2,8 s: la baja y la pone de punta en
  el suelo con el estribo delante del pie derecho —`SUELO`, el tablero hacia el y la culata algo hacia delante, `INCLINA` 22—,
  mete el pie en el estribo, se agacha, coge la cuerda con las dos manos a los lados del tablero —0,85— y tira de ella hasta la
  nuez —1,55: queda armada—, saca el pie, la sube delante de la tripa, coge un virote de la aljaba de la cadera —2,1—, lo pone en
  el tablero —2,35— y vuelve a apuntar; la izquierda la suelta al bajarla y pasa por delante de la rodilla —`_PASO_I`— hasta la
  cuerda). **El arma suelta de las manos** (`Mov.libre(agarre, hoja, filo)`: en los ejes del pecho, como las manos; `Mov.arma_en`
  da su agarre y su giro en los ejes del cuerpo): en `armar` la ballesta va por su cuenta y las manos tambien (la derecha,
  `HM._espada`, y la izquierda, `TM._arco`); `tirador_mov.guardar` escribe por fotograma `arma` (x, y, z, w, x, y, z) en el JSON y
  al principio y al final coincide con la mano. **Los hombros metidos sin el arma a dos manos** (`Mov.hombros(claves)`: como los de
  `dos_manos`, para que la izquierda llegue a la ballesta apuntando). Lo que usa el juego (`TIRO`): `cuerda` (las manos tiran de
  ella), `cebada` (la cuerda en la nuez), `flecha` (coge el virote y lo pone) y `suelta`. Verlas sin el juego, con la cuerda y el
  virote como en el juego: `python3 tools/enemigos/ballestero_tiro.py --vistas DIR [--solo armar] [--t 0.6,1.2] [--camaras
  lado,bajo_lado,bajo_frente,bajo_dcha]` (las `bajo_*`, de cerca) y `--alcance`.
- **En el juego**: `Animaciones.Clip` lee `cebada` y la pista del arma suelta (`armaSuelta()`, `armaEn(t, out)`);
  `AnimadorHueco` la sigue (`arma`, `armaPeso`: el peso de lo que hace; si empieza otra cosa, la de antes se va como la pose de
  antes; muerto se queda donde estaba) y `armaSuelta(ag, giro)` lleva lo de la mano derecha hacia ella (`DibujoHueco.mano`); al
  apuntar y al disparar se inclina con el pitch como el arquero al tensar. `client/enemigos/BallestaBallestero` (desde
  `DibujoHueco`): el dibujo de la ballesta (`AnimadorHueco.armada`, la propiedad `darkcraft:armada`: recien disparada y al bajarla,
  0; mientras las manos tiran, 0,25 —`ballesta_tensando`, sin cuerda: la pone esto de las puntas de la verga a las dos manos, con
  `ArcoArquero.tubo`—; en la nuez, 0,5; armada, 1), y el virote en la mano derecha de que lo coge a que lo pone. `BallesteroHueco`
  (`tirar`): sin armar, `armar` (quieto; al bajarla y al subirla se vuelve despacio hacia su enemigo; los sonidos
  `combate.ballesta_tensar` al coger la cuerda y `combate.ballesta_nuez` en la nuez y, mas flojo, al poner el virote; armada,
  `cargar(true)` a los 2,35); armada, si le ve a entre 2,5 y 28, `apuntar` (le sigue con la ballesta hacia donde estara y algo por
  encima) y al cabo de un rato al azar (de 0,5 a 1,7 s; `disparaEnseguida` para las pruebas) `disparo`: el virote
  (`Proyectil.VIROTE`, 2,9 por tick, 9 de dano, `FALLA` 0,007) sale del centro del virote en el tablero (`SALIDA`, girado con el
  pitch alrededor de la cintura y con el yaw, como el arquero) con `combate.ballesta_disparo`. Si le cortan al armarla (un golpe
  que le tambalea), vuelve a empezar. Los tres sonidos, de `combate.py` (al final). **Lo de andar de lado se quita a mano**
  (`setXxa(0)` y `setZza(0)` en `SoldadoHueco.hacer` y en `Tirar` cuando no se mueve: el `MoveControl` del juego solo lo pone al
  pedir `strafe` y no lo quita; en la build 201 el ballestero seguia resbalando de lado mientras armaba la ballesta, y sin IA mas).
- Pruebas: en el plan `tiradores` (y en el `enemigos` y el completo), `ballestero13e2b`: el ballestero con su IA contra el jugador
  (sin dano, 30 s: tiene que disparar 2 o mas y dar alguno; capturas en su momento —apuntando, al disparar, la ballesta en el suelo,
  tirando de la cuerda con la ballesta en 0,25 en el cliente y suelta de las manos, el virote en la mano y armada—), a mano un
  virote que le da (9 y le tambalea fuerte) y de cerca, de tres cuartos por delante, apuntando, disparando a un maniqui (que lo
  recibe) y armandola paso a paso; capturas `cliente_ballesta<NN>_<que>` y la linea `ballestero 13e2b: mal N`.

### Parte 13f1: el verdugo y el carcelero (sus cuerpos, sus armas y como se mueven)

- **Los cuerpos** (con el esqueleto del soldado: valen sus herramientas, sus reacciones, su muerte en ceniza y los criticos que
  recibe). **El verdugo** (`tools/enemigos/verdugo.py`; "los verdugos hacen sangrar"; el de las mazmorras, la sala del verdugo con
  su picota): grande y pesado, el pecho y los brazos desnudos (fuertes y con tripa: `anatomia`; la piel muerta y gris con
  cicatrices, heridas cosidas y sangre, su propio pintor: `pintar_piel`, `_cicatrices`), la capucha de verdugo en punta que le tapa
  la cabeza (`pieza_capucha`, con su forro) con los dos agujeros de los ojos (`OJO_X`, `OJO_Y`), por donde se ven arder (`ojo`,
  `pieza_ojos`: "brilla" y el halo "suma", pequeno y que se apaga hacia el borde), y su esclavina rota sobre los hombros, las
  correas de cuero cruzadas en aspa por el pecho y la espalda con su argolla (`piezas_correas`), el cinturon ancho con la hebilla,
  las argollas y la soga enrollada a la espalda (`pieza_cinturon`), el mandil de cuero lleno de sangre hasta debajo de la rodilla
  (`MANDIL_ARRIBA` / `MANDIL_ABAJO`; lo mueve el juego con los huesos de los faldones), los brazales tachonados, los calzones y las
  botas; dos texturas (`verdugo`, la capucha negra, y `verdugo_rojo`). **El carcelero** (`tools/enemigos/carcelero.py`; el que
  guarda las mazmorras): hueco (la cara seca del soldado con los ojos en el fondo de las cuencas) y gordo, el jubon de cuero
  tachonado sin mangas (la tripa, las filas de tachones, el cordon de delante y la falda hasta medio muslo cortada en lengüetas),
  la camisa de lino remangada, los antebrazos desnudos (la piel del verdugo) con las muñequeras, la cofia de cuero con su
  esclavina, el cinturon bajo la tripa con el aro de las llaves (delante a la derecha: seis llaves con su ojo, su caña y su
  paleton), los grilletes colgados detras a la izquierda y la bolsa, los calzones y las botas; dos texturas (`carcelero`, el cuero
  pardo, de 512 x 256, y `carcelero_negro`). Verlos sin el juego: `python3 tools/enemigos/verdugo.py --vistas DIR` (y
  `carcelero.py`).
- **Las armas** (`tools/combate/armas3d.py`, como las de la 13a; tambien para el jugador, en la pestana de las armas): **el hacha
  de verdugo** (`hacha_verdugo`: el mango de fresno con el regaton y el puno de cuero para las dos manos, las dos tiras de hierro
  que bajan de la cabeza por el mango, el ojo y la hoja grande en media luna con la barba; tipo "mandoble", a dos manos, 12,5 de
  dano, corta de 7,4 a 16, pesa 1,75, sangra 40), **la espada de verdugo** (`espada_verdugo`: la hoja ancha de filos paralelos y
  punta roma —`hoja_roma`— con la acanaladura grabada con la leyenda y la horca —`arma_hoja_verdugo`—, la guarda corta, el puno
  largo y el pomo de pera; "mandoble", 11,5, de 2,2 a 16, pesa 1,6, sangra 36), **la porra herrada** (`porra`: el puno con su tira,
  el palo de roble que engorda, tres zunchos de hierro con puntas y el casquete con su pincho; "maza", 7,5, de 4 a 15, pesa 1,2,
  aturde 30), **el bracamarte** (`bracamarte`: la hoja de un filo que se ensancha con la punta recortada en curva, la guarda de
  gavilanes caidos, el puno y el pomo de rueda; "espada", 7, de 1,8 a 13,8, sangra 28) y **el farol del carcelero**
  (`farol_carcelero`, que no sale en la pestana ni lo suelta: el aro, el tejadillo con su chimenea, el marco de hierro y las
  cuatro ventanas de cuerno con su reja, que relucen: `arma_cuerno`, el hueco `cuerno`, a plena luz y sin sombra en
  `modelos3d.A_PLENA_LUZ` / `SIN_SOMBRA`). Las dos del verdugo miden 16 de la mano a la punta y las dos del carcelero lo mismo
  entre ellas: valen las mismas animaciones. (El del farol no se llama `farol`: `models/item/farol.json` es el del bloque.)
- **Las animaciones** (`tools/enemigos/verdugo_mov.py`, con el estilo "dos_": valen las reacciones del caballero con el mandoble;
  `carcelero_mov.py`, sin estilo; los dos los escribe `verdugo_mov.guardar`): el verdugo `dos_quieto` (apoyado en el arma de punta
  en el suelo con las dos manos en el puno; respira hondo y a ratos levanta la cabeza y la ladea), `dos_andar` (la ronda, 0,9
  bloques por segundo, pesado, arrastrando el arma por el suelo a su derecha), `dos_correr` (3,4: cruzada delante), `dos_alerta`
  (1,2 s: levanta la cabeza, la ladea de un lado y del otro y sube el arma del suelo a la guardia) y `dos_guardia` (el arma alzada
  en diagonal, la cabeza del hacha arriba a la derecha y las manos a la cintura) con `dos_guardia_andar[_i, _d, _a]`; el carcelero
  `quieto` (la porra apoyada en el hombro y el farol colgando a un lado; respira con la tripa y mira por aqui y por alla), `andar`
  (1,0, abierto de piernas: se bambolea; el farol se mece por delante), `correr` (3,8: la porra en alto y el farol delante),
  `alerta` (1,0 s: adelanta el farol y lo levanta para ver y sube la porra), `guardia` (el farol delante a la altura del hombro y
  la porra lista) y `guardia_andar[...]`; y lo del soldado (y del caballero) que vale tal cual. Revisar: `python3
  tools/enemigos/verdugo_mov.py --vistas DIR [--solo ...] [--camaras ...] [--espada]` (y `carcelero_mov.py ... [--bracamarte]`: el
  farol, colgado como en el juego) y `--alcance` (lo que le falta a cada mano: tiene que ser 0).
- **En el juego**: `enemigos/Verdugo` (60 de vida, armadura 2, 0,6 de aguante al empujon, aguanta 12 de golpes seguidos sin
  tambalearse —`POSTURA_K`—, de 90 a 120 runas; el hacha el 60 % y la espada el resto, la capucha roja el 35 %; los pasos pesados,
  `enemigos.pasos_pesados`) y `enemigos/Carcelero` (34, armadura 4, 0,4; de 44 a 60 runas; la porra o el bracamarte y el farol en la
  otra mano —`llevaFarol`—; el cuero negro el 40 %; los pasos con las llaves que tintinean, `enemigos.llaves`), de `SoldadoHueco`
  (`Enemigos.VERDUGO`, 0,72 x 1,98, y `CARCELERO`, 0,72 x 1,95, con sus objetos de invocar; los dibujos y los sonidos, de
  `enemigos.py`). De momento no atacan (`ataca` false: se acercan y se ponen en guardia; su pelea, en la 13f2). En el cliente,
  **el farol cuelga del puno** (`client/enemigos/FarolCarcelero`, desde `DibujoHueco.mano`: el giro de colgado en lugar del de la
  mano): un pendulo (la gravedad de verdad, a pasitos de 1/120 s, amortiguado) que se mece con la aceleracion de la mano en el mundo
  (las animaciones, andar, girarse; `vaiven(id)`, para la prueba), y **su resplandor** (`textures/entity/resplandor_farol.png`: un
  brillo calido que se suma, de cara a la camara, y parpadea como una vela).
- En Blender (`blender_hueco.py <commit> verdugo|verdugo_espada|carcelero|carcelero_bracamarte`): el farol, colgado a plomo del
  agarre (`COLGADOS`: un vacio colgado de la mano y el farol que va donde el, sin girar).
- Pruebas: el plan `verdugos` (`-f plan=verdugos`, unos 15 minutos; tambien en el `enemigos` y, corto, en el completo),
  `verdugo13f1`: como salen (el arma, el farol, el estilo, la alerta de cada uno, la vida y los nombres), dos verdugos (el hacha con
  la capucha negra y la espada con la roja) y dos carceleros (la porra con el cuero pardo y el bracamarte con el negro) en el patio
  de armas (de frente, de lado, de espaldas, las caras, las llaves y el farol), de noche (los ojos y el resplandor), el verdugo que
  anda arrastrando la espada y corre (2,3 bloques por segundo o mas, por los ticks del servidor), el carcelero que anda (el farol
  se tiene que ir 0,01 o mas), las alertas (`dos_alerta` y `alerta`), uno con su IA que se acerca (a menos de 4,5, sin atacar),
  los golpes (al verdugo uno de 4 no le tambalea y el de 10 de despues si; al carcelero, el primero) y uno que muere y se va;
  capturas `cliente_verdugo<NN>_<que>` y la linea `verdugo 13f1: mal N`.

### Parte 13f2a: la pelea del verdugo

- **Las animaciones** (`tools/enemigos/verdugo_pelea.py`; `verdugo_mov.todas()` y `combate()` las juntan con las demas: 26 clips),
  lentas y pesadisimas, con el estilo "dos_": `dos_tajo` (el hachazo: del hombro derecho, torciendo el cuerpo hasta que la cabeza
  del hacha queda detras —se ve venir: 0,62 s—, en diagonal hasta abajo a la izquierda con un paso largo; el pie derecho se
  arrastra detras), `dos_reves` (el segundo de la tanda, el `combo`), `dos_ejecucion` (el golpe del verdugo: sube el arma por
  encima de la cabeza, la aguanta arriba hasta 0,95 y la baja de arriba abajo con todo el cuerpo; se queda clavada en el suelo de
  1,09 a 1,78 —`suelo`—, tira de ella dos veces y la arranca), `dos_barrido` (agachado, el arma atras a la derecha y de lado a lado
  a la altura de las rodillas: el plano del barrido, `BARRE_A` / `BARRE_ADELANTE`) y `dos_arrastre` (desde lejos: baja el arma
  al suelo y corre hacia el arrastrandola —de 0,34 a 1,12, `arrastra`— y la sube de abajo arriba; se echa adelante 3,35). Las
  manos en el mango (`_dos`; `_dos_cuerpo_y_pecho`: claves en los ejes del cuerpo para lo que tiene que quedar en su sitio —la
  clavada, el barrido, el arrastre— pasadas a los del pecho con la pose de cada momento), los pies por claves en el mundo con el
  `avance` restado (`_pies`, como en `aldeano_pelea.py`). La clavada (`CLAVADA`): el mango hacia delante y abajo 55 grados con el
  filo abajo: el hacha muerde el suelo (-1,5) y la espada se queda a un pixel. Revisar: `python3 tools/enemigos/verdugo_pelea.py
  --vistas DIR [--solo ...] [--camaras ...] [--espada]` y `--alcance [--solo ...]` (lo que le falta a cada mano y pie, hasta donde
  llega cada golpe —el hachazo 2,57, el reves 2,7, el golpe del verdugo 2,62, el barrido 2,32 y el arrastre 5,34— y lo mas bajo
  del arma, con el modelo de verdad).
- **En el juego**: `Verdugo` ataca (`atacar`: de cerca el barrido —hasta 2,2—, el golpe del verdugo o el hachazo, a veces con el
  reves; `deLejos`: el arrastre de 3,4 a 5,6, una tirada cada 1,5 s), el dano (el hachazo 10, el reves 8, el golpe del verdugo
  14, el barrido 8,5, el arrastre 11; con la espada, 0,92 veces), lo que empuja (el barrido 0,95, el arrastre 0,75, el golpe del
  verdugo 0,5), en lo fuerte de sus golpes aguanta 2,2 veces su postura (26,4), sus armas hacen sangrar al jugador
  (`alDar` → `Estados.golpe`) y espera de 1,2 a 2,4 s entre ataques. **El arma arrastrando por el suelo** (`SoldadoHueco.arrastrar`,
  con el `arrastra` del clip: `Animaciones.Clip.arrastra`): cada tick, chispas de metal donde la punta toca el suelo, algo del
  polvo de ese bloque y, cada cuarto de segundo, el ruido (`combate.arrastre`, de `combate.py`: el hierro que rasca la piedra a
  tirones); `SoldadoHueco.arrastres` lo cuenta para la prueba. `Estados.olvidar(ser)`: quita lo acumulado (la prueba; despues, los
  puntos de descanso).
- Pruebas: en el plan `verdugos` (y en el `enemigos` y el completo), `verdugo13f2a`: el del hacha con su IA contra el jugador
  (sin dano, 24 s: que ataque dos veces o mas y de alguna; la primera vez que corta cada golpe, una captura); a mano: el golpe del
  verdugo al jugador sin la resistencia (le quita 14; la sangre se le acumula), tres hachazos (salta la hemorragia), un golpe de 20
  le tambalea quieto y no en el golpe del verdugo, el arrastre desde 4,6 (chispas, se echa adelante 2 o mas y da), el barrido (le
  aparta 0,3 o mas), la tanda del hachazo y el reves, su hachazo desviado con el escudo (dos_desviado, abierto) y el critico de
  frente; y 14 s el de la espada con su IA; capturas `cliente_verpelea<NN>_<que>` y la linea `verdugo 13f2a: mal N`.

### Parte 13f2b: la pelea del carcelero

- **Las animaciones** (`tools/enemigos/carcelero_pelea.py`; `carcelero_mov.todas()` y `combate()` las juntan con las demas: 26
  clips), las de un guardian gordo y bruto (sin estilo, la porra o el bracamarte en la derecha y el farol en la izquierda):
  `tajo` (el porrazo: la porra atras por encima del hombro derecho torciendo el cuerpo —se ve venir: 0,42 s— y abajo en diagonal
  con un paso del pie izquierdo; el primero de la tanda, `combo`), `reves` (de abajo a la izquierda sube cruzando hasta la
  derecha con un paso del derecho), `golpe` (la porra por encima de la cabeza y abajo de golpe hasta el suelo con un paso; da en
  el suelo a los 0,79 —`suelo`— y se queda un momento abajo), `farolazo` (el farol atras a la izquierda y de lado a lado por
  delante a la altura de la cara; quema) y `barrigazo` (se encoge, echa los brazos atras y se echa encima con la tripa por
  delante, dos pasos cortos; se echa adelante 1,5). Como `aldeano_pelea.py`: el cuerpo por claves desde su guardia (`_torso`), las
  manos por claves (la porra con `_porra`, el farol con `_farol`: solo el puno; en el juego cuelga y se mece) y los pies por
  claves en el mundo con el `avance` restado (`_pies`). Revisar: `python3 tools/enemigos/carcelero_pelea.py --vistas DIR [--solo
  ...] [--camaras ...] [--bracamarte]` y `--alcance` (lo que le falta a cada mano y pie —tiene que ser 0—, hasta donde llega cada
  golpe —con la porra el porrazo 2,39, el reves 2,33 y el golpe 2,44; el farolazo 1,76 y el barrigazo, echandose encima, 2,46— y
  lo mas bajo del arma).
- **En el juego**: `Carcelero` ataca (`atacar`: de cerca —hasta 1,7— a veces el farolazo; si no, el golpe de arriba abajo, el
  barrigazo o el porrazo, a veces con el reves; `deLejos`: el barrigazo hasta 2,8, una tirada cada 1,5 s), el dano (el porrazo
  6,5, el reves 5,5, el golpe 9, el farolazo 3 y el barrigazo 3; con el bracamarte, 0,95 veces los de la porra), lo que empuja
  (el barrigazo 1,3, el golpe 0,4), **lo que golpea** (`golpea`: el farolazo, lo que cuelga de la mano izquierda —`HojaHueco.colgado`:
  de 2 a 9 pixeles por debajo del puno, a plomo, como lo dibuja el cliente—; el barrigazo, la tripa —`HojaHueco.tripa`: de lado a
  lado por delante de la cintura, siguiendo al hueso—; con su `grosor`), **el farol quema** (`Estados.quemar`, 3 s) y no hace
  sangrar, el barrigazo tampoco, y lo demas, lo de su arma (`Estados.golpe`: la porra aturde, el bracamarte sangra); en lo fuerte
  de sus golpes aguanta 1,6 veces su postura y espera de 1 a 2,3 s entre ataques. `SoldadoHueco.esGolpe` cuenta el farolazo y el
  barrigazo.
- Pruebas: en el plan `verdugos` (y en el `enemigos` y el completo), `carcelero13f2b`: el de la porra con su IA contra el jugador
  (sin dano, 20 s: que empiece dos golpes o mas y de alguno; la primera vez que corta cada golpe, una captura); a mano: el golpe
  de arriba abajo al jugador sin la resistencia (le quita 9), el farolazo de cerca (le prende fuego), el barrigazo desde 2,4 (se
  echa adelante 0,8 o mas, da y le aparta 0,4 o mas), cuatro porrazos (salta el aturdir), la tanda del porrazo y el reves y lo
  fuerte de su porrazo (un golpe de 10 le tambalea quieto y no mientras ataca); y 12 s el del bracamarte con su IA; capturas
  `cliente_carpelea<NN>_<que>` y la linea `carcelero 13f2b: mal N`.

### Parte 13g1: el perro de guerra (su cuerpo de cuatro patas, el jaco y la cadena, como se mueve y sus ruidos)

- **El cuerpo** (`tools/enemigos/perro.py`; el formulario: "bestias: perros de guerra"): un mastin hueco, grande (0,85 x 0,95),
  con su propio esqueleto de cuatro patas (`esqueleto()`: raiz, cadera, lomo, pecho, cuello, cabeza, mandibula y las orejas;
  delante escapula, hombro, codo, carpo y mano; detras muslo, pierna, corvejon y pie; la cola en cuatro): el tronco de pecho hondo
  y tripa recogida, el cuello gordo, la cabeza de mastin (el craneo con las cejas y el entrecejo, el morro con los belfos, la
  mandibula que se abre, la boca por dentro —el paladar y la lengua— y los colmillos), las orejas, las patas cerradas hasta las
  manos y los pies, la cola, el collar de cuero con pinchos y los grupos `jaco` (la cota de cuero con placas de hierro sobre el
  lomo) y `cadena` (un trozo colgando del collar); los ojos amarillo verdoso que brillan con su halo. La textura (512 x 512): el
  pelo atigrado y sarnoso, las costillas que se marcan, cicatrices, sangre, barro y la baba (`pelaje`); tres pelos (`PALETAS`:
  `perro_guerra`, el pardo atigrado, `_gris` y `_negro`). Verlo sin el juego: `python3 tools/enemigos/perro.py --vistas DIR`.
- **Las animaciones** (`tools/enemigos/perro_mov.py`; `MovPerro`: cada pata con IK de dos huesos hasta el carpo o el corvejon, el
  ultimo tramo al angulo que se pide —`pata(cual, donde, th, dedo)`— y la escapula que gira con lo adelantada que va la mano):
  `quieto` (jadea, mira por aqui y por alla, mece la cola), las marchas de verdad (`marcha`: cada pata con su fase —`paso`:
  apoyada va hacia atras y despega por las unas; en el aire sube y se recoge—): `andar` al paso (la secuencia lateral, 1,25
  bloques por segundo), `trotar` (las diagonales, 3,2) y `correr` al galope (el rotatorio, con la columna que se dobla y se
  estira, 7); `alerta` (levanta la cabeza, gruñe y se agacha), `guardia` (agachado, la cabeza baja, la boca abierta) y
  `guardia_andar[_i, _a, _d]`; `tambaleo`, `tambaleo_fuerte`, `desviado`, `paso_atras` y `muerte` (se sienta, cae de pecho y rueda
  sobre la derecha; **el giro de la raiz es alrededor del suelo de debajo del perro**: al rodar, la raiz se mueve para que quede
  tendido en el suelo —en la build 212 se hundia entero y no se veia—). Revisar: `python3 tools/enemigos/perro_mov.py --vistas DIR
  [--solo ...] [--camaras ...]` y `--alcance`.
- **En el juego**: `enemigos/PerroGuerra` (sale de `SoldadoHueco`: la ronda, ver y avisar, la pelea, el tambaleo y la muerte en
  ceniza; `Enemigos.PERRO_GUERRA` y el objeto `invocar_perro_guerra`): el pelo (`PELO`) y lo que lleva (`LLEVA`: el jaco el 40 %,
  la cadena el 30 %), 24 de vida, armadura 1, sin armas ni criticos (`criticable` false: es una bestia), rapido (`ANDAR_K` 0,47,
  `GUARDIA_K` 0,53, `CORRER_K` 1,11 con `VELOCIDAD` 0,36: unos 1,25, 1,6 y 7 bloques por segundo; corre mas que el jugador), de 24
  a 36 runas; gruñe al ponerse alerta y, alerta, gruñe y ladra de vez en cuando; sus ruidos (`enemigos.perro_grunido`,
  `_ladrido`, `_ganido`, `_muerte` y `_pasos`, sintetizados en `enemigos.py`). En el cliente, `client/enemigos/AnimadorPerro` (las
  marchas por lo que anda: al paso hasta 1,9, al trote hasta 4 y al galope, cada una con su fase por lo andado; alerta, la
  guardia y andar en guardia hacia los cuatro lados; lo que hace de una vez; la muerte; la cabeza hacia donde mira; la cola, un
  muelle que se va al lado contrario al girar) y `DibujoPerro` (la malla, los ojos y la ceniza).
- En Blender (`blender_hueco.py <commit> perro|perro_gris|perro_negro`; sin faldones: `CON_FALDONES`).
- Pruebas: el plan `perros` (`-f plan=perros`, unos 15 minutos; tambien en el `enemigos` y, corto, en el completo), `perro13g1`:
  como salen (de 40: los tres pelos, el jaco y la cadena; sin armas ni criticos; la vida y el nombre), tres en el patio de armas
  (de cerca, de lado, de espaldas, la cara, el gris y el negro; de noche, los ojos), uno que anda, trota y corre (los otros dos, a
  un lado: si no, tapaban; cada marcha tiene que salir y al galope 4,5 bloques por segundo o mas, por los ticks del servidor), la
  alerta (gruñe) y la guardia, uno con su IA que se acerca (a menos de 4) y le rodea, los golpes (el tambaleo y el fuerte) y uno
  que muere (tendido de lado) y se va; capturas `cliente_perro<NN>_<que>` y la linea `perro 13g1: mal N`. Sin el castillo, en un
  suelo llano grande (`sueloLlano(lvl, x, z, oeste, este, lado)`).

### Parte 13g2: la pelea del perro de guerra

- **Las animaciones** (`tools/enemigos/perro_pelea.py`; `perro_mov.todas()` y `combate()` las juntan con las demas: 19 clips),
  como las de un perro de presa de verdad: `mordisco` (0,75 s: se encoge, se lanza largo y bajo con las de delante y el cuello
  estirado, abre la boca del todo y muerde con la cabeza algo ladeada a los 0,31, da un tiron y se rehace; el primero de la tanda,
  `combo`), `dentellada` (el segundo: vuelve a lanzarse con la izquierda y muerde por el otro lado), `sacudida` (1,3 s: muerde, se
  aferra y sacude la cabeza de lado a lado tirando hacia atras con las de detras; dos tramos de `corta`, la mordida y el tiron;
  suelta y recula: `avance` negativo) y `salto` (1,35 s: se agacha con las de detras recogidas, salta de las de detras con las de
  delante por delante y la boca abierta, muerde en el aire a la altura del pecho y cae de las de delante y despues de las de
  detras; se echa adelante 3,4). Las patas, `Pata` (en el mundo: apoyadas no resbalan aunque el cuerpo se eche adelante —el
  `avance` del clip se resta—; `paso`, `quieta`, `apoya` y, en el aire, `aire` desde la articulacion de arriba de la pata, el
  hombro o la cadera: `articulacion`). Y el `paso_atras` de `perro_mov` recula de verdad (`avance` -1,2 en lo que va por el aire).
  Revisar: `python3 tools/enemigos/perro_pelea.py --vistas DIR [--solo ...] [--n 8] [--camaras ...]` y `--alcance` (hasta donde
  llega cada mordisco de centro a centro —el mordisco 2,44, la dentellada 2,28, la sacudida 2,42 y el salto 4,35—, lo alto de la
  boca, lo mas bajo de la cabeza y lo que le falta a cada pata).
- **En el juego**: `PerroGuerra` ataca (`atacar`: a tiro —1,7— el mordisco, la mitad de las veces seguido de la dentellada, o, de
  cerca —menos de 1,9—, la sacudida; `deLejos`: salta de 2,9 a 5, una tirada cada 1,5 s; viene corriendo hasta 4,5,
  `distanciaCorrer`, un gancho nuevo de `SoldadoHueco` —el de los demas, 8—), el dano (el mordisco 4,5, la dentellada 3,5, cada
  tramo de la sacudida 3, el salto 6), lo que empuja (el salto 0,7, la sacudida 0,25), **lo que muerde: la boca**
  (`HojaHueco.boca`: de la mejilla a la punta del morro, siguiendo a la cabeza; grosor 0,3), **el veneno** (`alDar` →
  `Estados.acumular`, nuevo: acumula un efecto sin arma; el mordisco 34, la sacudida 24 cada tramo y el salto 40: al tercer
  mordisco salta el veneno, medio corazon cada segundo 12 s; los mordiscos parados no envenenan), espera poco entre ataques (de
  0,6 a 2 s: con menos, cada mordisco tambaleaba al jugador sin dejarle hacer nada), se vuelve deprisa entre un mordisco y otro y
  aguanta la sacudida y el salto sin tambalearse (`hiper`); casi cualquier otro golpe le tambalea. Los ruidos: el chasquido de los
  dientes al morder (`enemigos.perro_mordisco`) y, al saltar, el rugido (`enemigos.perro_salto`), de `enemigos.py`; al morder, a
  veces gruñe. `SoldadoHueco.esGolpe` cuenta el mordisco, la dentellada y la sacudida (el salto ya estaba).
- En Blender (`blender_hueco.py <commit> perro|perro_gris|perro_negro`): las 19 acciones.
- Pruebas: en el plan `perros` (y en el `enemigos` y el completo), `perro13g2`: el pardo con su IA contra el jugador quieto (sin
  dano, 22 s: que empiece dos golpes o mas y de alguno; la primera vez que muerde cada golpe, una captura); a mano: el mordisco al
  jugador sin la resistencia (le quita 4,5 y el veneno se le acumula, 34), tres mordiscos (salta el veneno y le va quitando vida;
  sin curarse solo: la comida a 16), la tanda del mordisco y la dentellada, la sacudida (dos; un golpe de 8 en medio no le
  tambalea, quieto uno de 4 si), el salto desde 4 (se echa adelante 1,8 o mas, le da y le aparta), el salto atras (recula 0,8 o
  mas) y su mordisco desviado con el escudo; y 12 s el negro con su IA; capturas `cliente_perpelea<NN>_<que>` y la linea `perro
  13g2: mal N`.
- **El plan completo, los enemigos en la arena** (`arena`): sin el castillo, donde aparece el jugador, los de lejos quedaban en lo
  alto de un arbol o detras de una loma y no le veian (en la build 197 fallaban la pelea del soldado, la del caballero, la del
  aldeano y los tiradores); ahora, antes de la primera prueba de los enemigos, un suelo llano de 53 x 53 a la altura del suelo del
  medio (lo mas bajo de 5 x 5) con 30 de aire encima, y antes de cada prueba el jugador vuelve al medio (`ARENA`).

### Parte 13h1: el caballero gigante (su cuerpo, la alabarda, como se mueve y sus pasos)

- **El cuerpo** (`tools/enemigos/gigante.py`; el formulario: "enemigos grandes: un caballero gigante"): el esqueleto y las placas
  del caballero acorazado (`caballero.py`: valen sus herramientas, sus reacciones y su muerte), **al doble en el juego** (`escala`
  2/16 en el JSON del cuerpo: `DatosCuerpo.escala`; el dibujo, la hoja que corta en el servidor —`HojaHueco`— y lo que lleva en
  las manos van con ella), casi cuatro bloques. Lo suyo, al pintar (`caballero.GIGANTE`, que pone `gigante.hacer`; con el, el
  caballero sale igual: se comprobo con el md5 de sus texturas): el hierro ennegrecido (`ACERO_GIGANTE`), las bandas de bronce por
  los cantos de las placas grandes, la capa roja con la cenefa de bronce, **el gran yelmo** (`GRAN_YELMO`, de cubo: la tapa casi
  plana, dos rendijas de vista con los ojos que brillan detras, la cruz de refuerzo levantada —`_cruz`— y pintada con sus cantos y
  remaches, los respiraderos redondos y la banda de bronce de abajo: el `yelmo_gigante` de `pintar_yelmo`) y **la corona de puntas**
  (`pieza_corona`: el aro de bronce con la forma del yelmo por fuera —lo de dentro, el canto, lo de fuera y lo de abajo: cada tramo
  del tubo con sus caras hacia fuera— con dos lineas grabadas, remaches y verdin, y ocho puntas, las de delante, detras y los lados
  mas altas). Grupos `yelmo_gigante` y `capa` (los lleva siempre). Verlo sin el juego: `python3 tools/enemigos/gigante.py --vistas DIR`.
- **La alabarda** (`armas3d.alabarda`; tambien del jugador, en la pestana: tipo "lanza", a dos manos, 9,5, corta de 10 a 22,2,
  pesa 1,4): el asta de fresno con el regaton 15,2 por debajo del agarre (de pie, con la mano abajo, apoya en el suelo), dos punos de
  cuero (el de la derecha en el agarre y el de la izquierda, 7 mas arriba), el anillo, las tiras de hierro con sus clavos, el cubo,
  la hoja de hacha hacia su -y (`hoja_hacha`), el pico curvo del otro lado y la punta de arriba (`hoja_lanza`). En el gigante se ve
  al doble.
- **Las animaciones** (`tools/enemigos/gigante_mov.py`, estilo "dos_"; en los pixeles de su cuerpo: lo que va en bloques del
  mundo, la `zancada` y el `avance`, al doble —`gigante()`, `marcha(nombre, vel_mundo, ...)`—): `dos_quieto` (de centinela, la
  alabarda de pie a su derecha con el regaton en el suelo junto al pie: la mano en los ejes del cuerpo —`_mano_cuerpo`—, asi no se
  mueve con lo que respira el pecho; la hoja de hacha hacia delante y afuera y el pico hacia atras, lejos del yelmo), `dos_andar`
  (1,6 bloques por segundo, una vuelta en 1,7 s: pasos largos y lentos, la alabarda de pie en la mano), `dos_correr` (4,6: cruzada
  delante con las dos manos), `dos_alerta` (1,5 s: la levanta del suelo, la coge con la izquierda, la baja hacia el enemigo y se
  planta de un pisoton a los 1,08), `dos_guardia` (de lado y agachado, la alabarda al frente con la punta al pecho de un hombre) y
  `dos_guardia_andar[...]`; `muerte`, la del soldado estirada 1,35 veces (`_Estirada`: lo grande cae mas despacio); y lo prestado
  (`bloquear` del soldado y `dos_tambaleo[_fuerte]`, `dos_desviado` y `dos_paso_atras` del caballero, con el avance al doble). Lo
  nuevo de `combate` en el JSON (`Animaciones.Clip.pisadas` e `impactos`): `pisadas` (en las de andar: cuando pisa cada pie, en
  fraccion de la vuelta: 0 y 0,5 con las marchas del soldado) e `impactos` (en las de una vez: cuando da contra el suelo —las
  rodillas y el cuerpo al morir, el pisoton—). Revisar: `python3 tools/enemigos/gigante_mov.py --vistas DIR [--solo ...]
  [--camaras ...]` (con la alabarda de verdad: `tirador_mov.escena`) y `--alcance` (lo que le falta a cada mano y lo alto del
  regaton: en `dos_quieto`, 0,2).
- **En el juego**: `enemigos/CaballeroGigante` (de `SoldadoHueco`; `Enemigos.CABALLERO_GIGANTE`, 1,3 x 4,0, y el objeto
  `invocar_caballero_gigante`): 220 de vida, armadura 14 y dureza 6, no se le empuja, aguanta 34 de golpes seguidos sin tambalearse
  (`POSTURA_K`), no recibe criticos (sus animaciones van por parejas a la misma escala), de 620 a 780 runas, los ojos a 3,6
  (`getStandingEyeHeight`), cae en 48 ticks (`caeTicks`); la ronda a ~1,6 bloques por segundo, en guardia ~1,2 y corriendo ~4,6
  (`ANDAR_K`, `GUARDIA_K`, `CORRER_K`); su pelea, desde la 13h2 (abajo). **Sus pasos los pone el
  cliente** (`playStepSound` no hace nada): `AnimadorHueco` cuenta los pasos de la marcha que manda (`pisar`, con las `pisadas` de
  sus clips: `pasos`, `pasoPie`, `pasoFuerza`) y los golpes contra el suelo de lo que hace y de la muerte (`golpear`, con los
  `impactos`: `golpes`, `golpeFuerza`) y `client/enemigos/PasosGigante` (cada tick, los gigantes a menos de 64: los anima aunque no
  se vean —`actualizar(g, 0)`—, y por cada paso el sonido en el pie que pisa —`AnimadorHueco.punto`: donde esta un punto de un
  hueso con la pose de ahora—, el polvo del suelo de debajo —las particulas de su bloque— y **el temblor**: la camara de quien esta
  cerca se sacude, `ViewportEvent.ComputeCameraAngles`, mas cuanto mas cerca, hasta 26 bloques con un paso y 40 con un golpe; por
  cada golpe contra el suelo, el golpe —`enemigos.gigante_caida` al derrumbarse—, polvo a lo largo del cuerpo y la sacudida grande).
  Los sonidos (`enemigos.gigante_paso` y `gigante_caida`, de `enemigos.py`, que ahora acepta lo lejos que se oye cada uno: 40 y
  56). **Lo grande, en el animador** (`AnimadorHueco.tamano`, de la escala del cuerpo: 1 los demas, que siguen igual): la capa se
  mece mas despacio y lo que anda se le nota la mitad. `DibujoHueco` con su sombra (1,05).
- En Blender (`blender_hueco.py <commit> gigante`): al doble (el esqueleto con la escala del cuerpo) con la alabarda.
- Pruebas: el plan `gigantes` (`-f plan=gigantes`, unos 20 minutos; tambien en el `enemigos` y, corto, en el completo),
  `gigante13h1`: como sale (la alabarda, sin escudo ni criticos, la vida, lo alto, los ojos y el nombre), junto a un soldado hueco
  (lo grande que es), de cerca (de frente, de tres cuartos, de lado, de espaldas —la capa— y la cara), de noche (los ojos), anda
  12 bloques (4 pasos o mas, el temblor y el polvo) y corre (3,4 bloques por segundo o mas), la alerta (el pisoton: un golpe contra
  el suelo y el temblor) y la guardia, con su IA se acerca (a menos de 5,5, sin dano), cuatro golpes de 10 (los tres primeros no le
  tambalean; el cuarto, el tambaleo fuerte) y muere (dos golpes contra el suelo y la sacudida grande; se va del mundo); capturas
  `cliente_gigante<NN>_<que>` y la linea `gigante 13h1: mal N` (con los pasos, golpes, polvo y temblor de `PasosGigante`).

### Parte 13h2: la pelea del caballero gigante

- **Las animaciones** (`tools/enemigos/gigante_pelea.py`; `gigante_mov.todas()` y `combate()` las juntan con las demas: 20 clips),
  lentisimas de preparar y con todo el peso del cuerpo, en los pixeles de su cuerpo (el `avance`, en bloques del mundo; para los
  pies, `PX` = 8 pixeles por bloque): `dos_barrido` (2,2 s: levanta la alabarda de pie delante de la cara, la baja atras a la
  derecha torciendose y agachandose —se ve venir hasta 0,82— y la pasa de lado a lado a la altura del pecho de un hombre con un paso
  del pie izquierdo, de -95 a +58 grados; la vuelta, otra vez de pie delante de la cara; el primero de la tanda, `combo` 1,24-1,30),
  `dos_reves` (1,7 s: de donde acaba el barrido la vuelve a pasar hasta la derecha subiendo; por delante va el pico, sin girar las
  munecas), `dos_golpe` (2,5 s: la sube por encima del hombro derecho juntando las manos, la aguanta arriba hasta 0,95 y la baja de
  arriba abajo: la hoja de hacha se clava en el suelo de 1,19 a 2,02 —`suelo`—, tira dos veces y la arranca), `dos_estocada` (2,1 s:
  la recoge junto a la cadera derecha y se lanza con un paso larguisimo: se echa adelante 2,4 bloques; el asta corre por la mano de
  delante, `dist` de -9 a -2,4) y `dos_pisoton` (1,9 s: levanta la rodilla izquierda todo lo que puede y pisa con todo su peso a
  los 0,82). **El asta, por fuera del cuerpo**: el regaton sale 15 pixeles por detras de la mano derecha, asi que el asta va siempre
  tangente al cuerpo (las manos de lado respecto a hacia donde apunta: `_barre` y `_vuelve`, el agarre a `r` del eje a `th` grados y
  la alabarda a `fi`); para pasarla de un lado del cuerpo al otro, de pie delante de la cara con las manos altas (si no, el regaton
  atraviesa los muslos) o por el costado. Las claves de la mano: ("pecho", ...) —el agarre en los ejes del pecho y la hoja en los
  del cuerpo; con "tajo", el golpe en su plano y, opcional, su `adelante`—, ("pecho!", ...) —todo ya en los del pecho: las posturas
  de `gigante_mov`— o ("cuerpo", ...) —todo en los del cuerpo: el barrido y la clavada—. Lo nuevo de `combate`: `pisotones` (de tres
  en tres: cuando, que pie —0 el derecho, 1 el izquierdo— y lo fuerte; tambien la alerta, que antes era un `impactos`). Revisar:
  `python3 tools/enemigos/gigante_pelea.py --vistas DIR [--solo ...] [--camaras ...] [--n 10] [--t 0.8,1.3]` (`--t`: un trozo de cerca)
  y `--alcance` (lo que le falta a cada mano y pie, hasta donde llega cada golpe —el barrido 4,0, el reves 4,0, el golpe 5,1, la
  estocada 6,6 y el pisoton 3,1—, por donde barre, lo mas bajo de la alabarda y **lo que se mete el asta en el cuerpo**: `choques`,
  las cajas de cada hueso, `CAJAS`, con el modelo de la alabarda y su eje cada medio pixel; tiene que quedar en unas decimas). Al
  arreglarlo, en `gigante_mov` la hoja de hacha de pie mira mas hacia delante y la alabarda en alto de la alerta va derecha (el pico
  tocaba el yelmo).
- **En el juego**: `CaballeroGigante` ataca (`atacar`: muy cerca —menos de 2,6— a menudo el pisoton; si no, el barrido, la mitad
  de las veces con el reves, el golpe de arriba abajo o, algo lejos, la estocada; `deLejos`, una tirada cada 1,5 s: el golpe hasta
  4,6 y la estocada de 4,2 a 6,2), el dano (12 el barrido, 10 el reves, 17 el golpe, 13 la estocada y 9 el pisoton), lo que empuja
  (de 0,5 a 1,2), en lo fuerte de sus golpes aguanta 68 de golpes seguidos, espera de 1,5 a 3,3 s entre ataques y **se vuelve
  despacio** (rodearle sirve: los ganchos nuevos de `SoldadoHueco`, `giroPelea` —6 grados por tick; los demas, 15—, `giroPreparando`
  —4; 9— y `giroEntreGolpes` —3—). **El pisoton**: lo que golpea es la planta del pie izquierdo (`HojaHueco.pie`) y la caja de quien
  lo recibe se ensancha 2,3 de lado y 0,35 de alto (`cajaGolpe`, gancho nuevo: saltando o rodando se esquiva); no hace sangrar; su
  sonido lo pone el cliente (`sonidoDe` null: `SoldadoHueco` no suena). Otros ganchos nuevos: `lejosBarrido` (a quien mira para darle:
  7 bloques; los demas, 4,5) y `topa` (deja de echarse adelante a 1,8; los demas, 1,15). En el cliente, `AnimadorHueco` cuenta los
  `pisotones` (`pisotear`: `pisotones`, `pisotonPie`, `pisotonFuerza`) y los golpes del arma contra el suelo (`armazos`, con el
  `suelo` de lo que hace) y `PasosGigante` los pone: el pisoton (`enemigos.gigante_pisoton`, nuevo de `enemigos.py`: el golpe sordo
  que baja de tono, la tierra que se agrieta, las placas y las piedrecitas; dos anillos de polvo alrededor del pie y la sacudida
  grande) y la alabarda clavada (`AnimadorHueco.puntoArma`: el polvo donde muerde y la sacudida; el golpe y su polvo los pone el
  servidor, `contraElSuelo`).
- Pruebas: en el plan `gigantes` (y en el `enemigos` y el completo), `gigante13h2`: con su IA contra el jugador (sin dano, 26 s: que
  empiece dos golpes o mas y de alguno; la primera vez que corta cada golpe, una captura); a mano y al jugador sin la resistencia:
  el barrido desde 3 (le quita de 11 a 13 y le aparta), el reves, la tanda (empiezan los dos), el golpe de arriba abajo desde 3,6
  (le quita 15 o mas; en el cliente, la alabarda en el suelo y el temblor), la estocada desde 5,6 (se echa adelante 1,6 o mas y da),
  el pisoton desde 1,8 (le quita 7,5 o mas y le aparta; en el cliente, el pisoton y el temblor), su postura (quieto, uno de 40 le
  tambalea; preparando el golpe de arriba abajo, no) y su barrido desviado con el escudo; capturas `cliente_gigpelea<NN>_<que>` y la
  linea `gigante 13h2: mal N`.

### Parte 13i1: el Segador (el primer minijefe: su cuerpo, la guadana y como se mueve)

- **Los minijefes** (`PLAN.md`, "Los minijefes de la Ciudad Portuaria"; el formulario de los enemigos, respuesta 19: "los
  minijefes, hazlos tambien con Blender y animaciones perfectas"): el Segador (los campos y las aldeas), el Contramaestre (el
  puerto y el astillero), el Asesino de las Catacumbas y el Obispo Hueco (la catedral); cada uno en dos partes (el cuerpo y como se
  mueve; la pelea, con la barra de vida de los jefes).
- **El cuerpo** (`tools/enemigos/segador.py`; el esqueleto del caballero acorazado, `K.esqueleto()`: el del soldado con la capa
  —valen sus reacciones, la muerte en ceniza y los criticos que recibe— y la coroza la mueve el juego con los huesos de la capa):
  lo del aldeano (`aldeano.py`, sus piezas con la ropa oscura: `PAL`) y, encima, **el saco** (`pieza_saco`: la forma de la cofia del
  soldado algo holgada, `_holgura_saco`; la arpillera al doble de densidad, `_arpillera`; los agujeros de los ojos, la boca cosida
  en cruz y la sangre; hasta `SACO_ABAJO`, atado al cuello con una cuerda con su nudo y dos cabos, `pieza_cuerda_cuello`; el forro
  por dentro), los ojos de brasa al fondo de los agujeros (y su halo por fuera), **el sombrero de paja** (`SOMBRERO`: el ala
  levantada por delante —asi se le ven los ojos a la altura de los del jugador—, la copa y la cinta; la cara de abajo baja hasta
  dentro del saco: si no, se veia el cielo por dentro de la copa), **la coroza** (`pieza_esclavina`, el yugo de paja que envuelve
  los hombros, y tres hileras por la espalda, `HILERAS`, que nunca se meten en el cuerpo: `_cor_z`; la paja de dentro, mas
  oscura), la hoz en la cuerda y un munequito de paja colgado del faldon derecho (`faldon_d1`). La textura, de 1024 x 256
  (`textures/entity/segador.png`). Verlo sin el juego: `python3 tools/enemigos/segador.py --vistas DIR`.
- **La guadana** (`armas3d.guadana`; tambien del jugador, en la pestana: tipo "mandoble", a dos manos, 10,5, sangra 34;
  `Armas.GUADANA`): el astil de fresno con el regaton, dos punos de cuero (el de la derecha en el agarre y el de la izquierda 7 mas
  abajo), las abrazaderas, la espiga, la hoja con su lomo, el bisel y el filo (del talon, `GUADANA_TALON`, sale de lado hacia el -y
  del objeto 14,2 y cae 3,4 hacia las manos: el filo, por dentro) y la riostra. **Lo que corta va de lado**: del talon (0, -0,38,
  16,05) a la punta (0, -14,58, 12,65) en los ejes del objeto (+z, el astil; -y, hacia donde sale la hoja).
- **Las animaciones** (`tools/enemigos/segador_mov.py`, 21 clips: la derecha en el agarre y la izquierda `DIST` 7 mas abajo, `_dos`,
  con claves en los ejes del cuerpo o del pecho; **las dos manos de un clip, en los mismos ejes**: `Mov.marco` es uno por clip, el
  de la ultima mano que se pone): `quieto` (la guadana derecha a su derecha, la hoja por encima del sombrero), `andar` (1,1 bloques
  por segundo: al hombro con una mano, la hoja colgando a la espalda, la izquierda que va y viene), `correr` (4,6), `alerta` (1,4 s:
  la levanta por encima de la cabeza y echa la cabeza atras: llama a los suyos), `guardia` (agachado, alzada delante con la hoja
  por encima del enemigo, como el aguijon de un alacran) y `guardia_andar[_i, _d, _a]`; con la guadana a dos manos,
  `tambaleo[_fuerte]` (la izquierda corre por el astil), `desviado` (abierto) y `paso_atras`; y lo prestado del soldado. Revisar:
  `python3 tools/enemigos/segador_mov.py --vistas DIR [--solo ...] [--camaras ...]` y `--alcance` (lo que le falta a cada mano; si
  la guadana se mete en el cuerpo —`CAJAS`—, en el sombrero —`_en_sombrero`— o en el suelo).
- **En el juego**: `enemigos/Segador` (de `SoldadoHueco`; `Enemigos.SEGADOR`, 0,66 x 2,0, y el objeto `invocar_segador`): 150 de
  vida, armadura 3, 0,6 de aguante al empujon, aguanta 16 de golpes seguidos sin tambalearse (`POSTURA_K`), de 900 a 1.100 runas;
  la ronda a ~1,1, en guardia ~1,0 y corriendo ~4,6 bloques por segundo; los pasos con la paja que cruje (`enemigos.paja`, de
  `enemigos.py`). Su pelea, desde la 13i2. Lo dibuja `DibujoHueco` (sombra 0,48).
- En Blender (`blender_hueco.py <commit> segador`): con la guadana.
- Pruebas: el plan `minijefes` (`-f plan=minijefes`, unos 15 minutos; tambien en el `enemigos` y, corto, en el completo),
  `segador13i1`: como sale (la guadana, sin escudo, la vida, lo alto y el nombre), junto a un aldeano, de cerca (de frente, de tres
  cuartos, de lado, de espaldas —la coroza— y la cara), de noche (los ojos), anda (y de espaldas) y corre (3 bloques por segundo o
  mas y la coroza que se va atras), la alerta y la guardia, con su IA se acerca (a menos de 4,5, sin dano), dos golpes de 10 (el
  primero no le tambalea; el segundo, el tambaleo fuerte; antes, vuelve a donde estaba: en la build 222 el jugador quedo metido en
  un bloque y la captura salio negra) y muere y se va; capturas `cliente_segador<NN>_<que>` y la linea `segador 13i1: mal N`.

## Velo y Luz Áurea (parte 9l): el motor de shaders y el shader del mod

El usuario pidio (29-11-2026, ver `PLAN.md`, "Antes de la fase 3") un motor de shaders propio (Oculus cambiado "muchisimo" y
con otro nombre) y un shader propio con los cielos de Elden Ring en cada region. **Complementary no se puede cambiar** (su
licencia): se parte de **Photon** (licencia en `luz_aurea/LICENSE`: versiones cambiadas si, pero **nunca en Modrinth ni
CurseForge ni cobrando**; el fichero de licencia en todas las copias). Oculus es **LGPL-3.0**: Velo tiene que seguir con su
codigo publico (esta en `velo/`) y con los avisos de lo cambiado (`velo/LEEME.md`). **Cada cambio se apunta** en
`velo/LEEME.md` y `luz_aurea/LEEME.md`.
- **Velo** (`velo/`: Oculus 1.20.1, commit b3b2781 de Asek3/Oculus; se compila en la CI con su gradle —se guarda en cache por
  el hash de `velo/`— y va dentro del jar en lugar de Oculus: `ci/dentro/mods.json`, `local`, con Oculus 1.8.0 de respaldo
  si no compila). **Por dentro sigue siendo `oculus`** (el id, los paquetes y `config/oculus.properties`: Distant Horizons y
  Embeddium lo reconocen asi). Lo suyo (`net.irisshaders.iris.velo`): el nombre, textos y logo; la macro `VELO`; las
  uniforms `velo_activo`, `velo_cielo_a/b` (los pesos de los ocho estilos de cielo) y `velo_datos_a..d` (`Velo.DATOS`: x el
  fondo del valle, y el suelo, z si se esta en las Simas); y **la hora del cielo** (`Velo.HORA` y `Velo.anguloCielo`, en
  `CelestialUniforms` y `ShadowRenderer`): el sol, la luna y las sombras que ven los shaders van hacia la hora de cada estilo
  con su peso (la tormenta violeta y el mar **siempre por la manana**, 0,805: el usuario no quiere noche en esas zonas —ver
  `PLAN.md`, "El dia sin noche"—; la noche azul a 0,40, con la luna alta; el anochecer de Vael a 0,254, el sol recien
  puesto); el reloj del mundo no cambia (sin shaders, alli sigue habiendo noche). Lo rellena Dark Craft por reflexion: `client/mapa/CieloVelo` (cada 10 ticks, el estilo de la region del
  sitio —doble— y de ocho sitios a 100 bloques, mezclados despacio; `HORAS`; el valle y el suelo de `Terreno`).
- **Luz Áurea** (`luz_aurea/shaders`, Photon del 8-11-2026, commit 2a3d502): `ci/dentro/meter.py` la mete en el jar
  (`darkcraft/shaderpacks/luz_aurea.zip`) y `arranque/PorDefecto` la copia a `shaderpacks/Luz Áurea.zip` en cada arranque y la
  pone la primera vez (`SHADERS_VERSION` 2). Lo de Dark Craft: `include/velo/cielos.glsl` (los ocho estilos: 0 tormenta
  violeta con luz dorada —Prados, Hondaraiz, Aurelia, los Ecos y el resto—, 1 aureo —Corazon—, 2 carmesi —Paramo, con su
  **remolino** de nubes, `velo_remolino`—, 3 noche azul —Cumbres, Escarcha, Dientes—, 4 anochecer violeta —Vael—, 5 humo rojo
  y negro —Fragua, Yermo—, 6 verde turbio —Cienaga— y 7 el mar: el color del cielo de dia y de noche, `brillo_dia` /
  `brillo_noche`, la luz del sol y de la luna, las estrellas y el tiempo de las nubes; enganchado en `sky/atmosphere.glsl`,
  `lighting/colors/light_color.glsl`, `sky/sky.glsl`, `sky/stars.glsl` y `weather/core.glsl`); `include/velo/arbol.glsl` (**el
  arbol aureo desde todo el mapa**: su silueta en el cielo mas alla de lo que se dibuja —`image/velo/arbol_lejos.png`, copia de
  `textures/environment/arbol_lejos.png`: si cambia el arbol, copiarla—, el resplandor y los rayos de la copa en el cielo, y en
  `program/c1_blend_layers.fsh` los rayos que pasan entre lo que lo tapa); el arbol **sin sombra** (familias 10110 y 10111 de
  `block.properties`; si no, el Corazon quedaba a oscuras bajo la copa); **la niebla apoyada en el fondo del valle** (no en el
  mar: `fog/overworld/constants.glsl`), la de los valles **solo por la manana** y la de la **cienaga baja y espesa**
  (`weather/fog.glsl`); las nubes a su escala y **por encima de todo** (cumulos a 2.300: nunca se esta dentro); **tras un salto
  de mas de 32 bloques las nubes tiran lo de antes** (`camera_teleported`, en `shaders.properties`); los bloques de Dark Craft
  en `block.properties` (`python3 tools/luz_aurea/bloques_shader.py`, que se puede pasar las veces que haga falta: hojas y
  plantas que se mecen, luces de su color, vidrieras, la lamina de la cienaga como agua —familia 10031—). En la tormenta
  violeta y el mar (desde el 29-11-2026 por la noche; ver `PLAN.md`, "El cielo cubierto y la Prision de Carcava"): **un dia de
  tormenta, cubierto del todo** (`velo_cubierto`: en `weather/clouds.glsl` las nubes bajas lo tapan todo, mas espesas y sin
  rayos de sol), nubes grises oscuras con algo de morado (`velo_nubes`: `nubes_color`, `nubes_oscuro`), el sol tapado (solo se
  nota su luz), la luz del suelo mas apagada y fria, la luna y algunas estrellas a traves de las nubes y **relampagos** dentro
  de las nubes cuando llueve: los decide `client/mapa/Relampagos` (cada 6-21 s mientras llueve donde esta la camara, de uno a
  tres pulsos, y un trueno lejano por ese lado; `prueba` deja uno quieto para las capturas) y se los pasa a Luz Áurea por Velo
  (`velo_datos_a.w`, la fuerza; `velo_datos_b.xyz`, hacia donde; `velo_relampago`; y `velo_datos_b.w`, lo cubierto que esta, ya
  mezclado: calcularlo en cada pixel hacia caer a llvmpipe). **Mas lluvia** en todo el mapa
  (`mapa/Tormentas.masLluvia`: los ratos despejados duran la mitad y los de lluvia la mitad mas).
- **Probar**: `gh workflow run build.yml -R ferranxd7/dark_craft --ref RAMA -f plan=shader` (unos 20 minutos: solo Luz Áurea,
  capturas `cliente_luz<NN>_<sitio>`, cada una con los pesos de los estilos en `informe_cliente.txt`); el plan completo
  tambien las saca. Con llvmpipe (la CI) el shader va a 2-3 fotogramas por segundo; **la memoria compartida de los compute
  shaders no puede pasar de 32 KB** (con 36 KB Luz Áurea no cargaba).

## Los ajustes segun el ordenador (parte 10b, 30-11-2026)

El usuario: "que el mod detecte el pc y ponga los ajustes". `arranque/Ajustes` (lo llama `PorDefecto.aplicar` antes de que
arranque el juego, desde el plugin de Mixin `Arranque`): mira la memoria que le da TLauncher al juego (`-Xmx`), la del
ordenador y los procesadores y pone un nivel (`bajo`, `medio`, `alto`, `muy alto`) con la distancia de Distant Horizons, su
calidad y sus hilos (`config/DistantHorizons.toml`) y la distancia de vista y de simulacion (`options.txt`). Se pone una vez
(la firma `VERSION|memoria|ordenador|procesadores` en `config/darkcraft-arranque.properties`) o si cambia el ordenador; despues
se respeta lo que cambie el usuario (con `VERSION` nueva se vuelve a poner una vez: la 2, la lejania con dos hilos como
minimo). Siempre, el **tope de 512 chunks** de la lejania (en cada arranque). Y el cierre de la
cienaga (parte 10b): el tinte de la lamina del suelo encharcado se registra como `ColorResolver`
(`RegisterColorHandlersEvent.ColorResolvers`, en `ClienteBloques`): sin eso, las particulas del suelo al correr cerraban el
juego (`blocktintcache is null`). La prueba del cliente crea una al empezar ("Particula del suelo encharcado: ok").

## Saeta (parte 10d, 30-11-2026): el motor de dibujo del mod

El usuario pidio "un Embeddium propio" con otro nombre y su logo. **Saeta** es Embeddium 0.3.31 (1.20.1, Forge; commit
`dee0ebd` de embeddedt/embeddium) cambiado, en `saeta/`. Es **LGPL-3.0**: el codigo sigue publico y **cada cambio se apunta**
en `saeta/LEEME.md`. **Por dentro sigue siendo `embeddium`** (el id y los paquetes: Velo, Distant Horizons y los demas lo
reconocen). Se compila en la CI con su gradle (8.10, Java 17; se guarda en cache por el hash de `saeta/`) y va dentro del jar
en lugar de Embeddium (`ci/dentro/mods.json`, `local`, con Embeddium de Modrinth de respaldo si no compila); el jar es
`saeta-mc1.20.1-0.3.31-saeta.N.jar` (`saeta_version` en `saeta/gradle.properties`). El logo (un escudo de piedra con una
saeta de oro) lo dibuja `python3 tools/saeta/logo.py`. Los chunks de vista que van bien con cada ordenador los pone Dark
Craft al arrancar (`arranque/Ajustes`, parte 10b).

## Compilar, probar y publicar

- La CI (`.github/workflows/build.yml`) compila, mete Distant Horizons, Oculus y Embeddium en el jar, prueba un servidor
  real (`CiTest`: un mundo del continente desde la parte 9a —antes, plano—; lineas `Bloques 8b: ...` y `Mapa 9a: ...` y
  "OK" al final de `informe.txt`) y un cliente (`ClientCiTest`, el juego de verdad con portablemc: abre ese mundo, monta el
  muestrario en lo alto, en el mar, saca las capturas `cliente_bq..` y recorre los miradores, `cliente_mapa..`; informe
  `informe_cliente.txt`) y sube una release `build-N`. La prueba del cliente tarda mas con el terreno (con el juego por
  software, a pocos fotogramas por segundo, los ticks van mas despacio). **El servidor de la prueba va con 10 GB**
  (`-Xmx10G`, desde la parte 10z: con 8 iba justo —Distant Horizons tambien hace la lejania en el servidor— y en la build
  112 tardo 16 minutos en soltar los chunks del Paramo; cada linea `[CI] tras ...` de `server_vanilla.log` dice lo que
  tarda en soltarlos y la memoria). Con `[publicar]` en el mensaje del commit
  es la *latest* (la que instala el usuario); sin el es "en desarrollo". **En el plan completo el shader se enciende una sola
  vez** (al final: Luz Áurea, la prisión y los sitios con Luz Áurea; `ClientCiTest.SHADER_SUELTO`): cada recarga del pack hace
  que el juego por software (llvmpipe) lo compile todo otra vez y a la quinta se caía (SIGSEGV en libgallium, builds 56 y 59).
  **llvmpipe se cae a veces con Luz Áurea en los ordenadores de la CI con Intel** (Xeon 6975P-C, 6973P-C, Platinum 8573C:
  builds 56, 59, 68, 69 —dos veces— y 70, siempre en `libgallium+0x9bc685`; en los AMD EPYC, nunca): no es del shader (la
  70 se cayo sin el cambio que se sospechaba). Desde la build 72 llvmpipe va **sin AVX-512**
  (`GALLIUM_OVERRIDE_CPU_CAPS=avx` en `ci/cliente/lanzar.sh`; con eso la 73, en un Xeon 6975P-C, paso entera); si aun asi
  se cae, se repite (`gh run rerun ID`) o se mira lo que haya salido; la CPU de cada prueba sale en `cliente_latest.log`;
  `Lejania.shaders` no recarga si ya está como se pide. **En el plan completo los sitios se ven de uno en N** (y cada build
  otra ronda: `ClientCiTest.muestraSitios`, con el numero de la build de `-Ddarkcraft.ciRun`; N, lo que haga falta para que en
  cada pasada se vean como mucho 36, y por lo menos 3): con todos ya no cabia en el tiempo de la prueba (la build 99 se corto
  en el sitio 45 de la segunda pasada; con 142 sitios de tres en tres, la 113 acabo a los 140 minutos de los 144 de
  `ClientCiTest.LIMIT`); cada parte ve los suyos enteros con `-f plan=sitios:<trozo>`. **Los tiempos**: el juego de la
  prueba, 200 minutos como mucho
  (`ci/cliente/lanzar.sh`), el paso 228 y el trabajo 276 (desde la parte 10l, con margen: el plan completo de la build 63
  tardo 95 minutos y cada sitio nuevo, que se ve dos veces, sin shaders y con Luz Áurea, suma algo mas de un minuto).
  **La hoja, el plan y los formularios solos no lanzan una build** (`paths-ignore` en el workflow; y un commit con `[skip ci]`
  en el mensaje tampoco): se ponen al dia en `main` antes de cada
  tanda. Tambien se puede lanzar a mano en una rama:
  `gh workflow run build.yml -R ferranxd7/dark_craft --ref RAMA`. **Que una ejecucion salga "success" no basta**:
  mirar los informes (bajar la release y leer `vanilla_informe.txt`, `informe_cliente.txt` y las capturas).
- Compilar en local (solo para ver errores, ~4 s): bajar la release `classpath` (asset `classpath.tgz`) a
  `/tmp/cp/cpjars` y lanzar `javac` sobre `src/main/java` con esos jars (`[cp]` en un commit la vuelve a subir).
- Bajar assets de releases: `gh api -H "Accept: application/octet-stream" repos/ferranxd7/dark_craft/releases/assets/<id>`.
  Las capturas van en `capturas.zip`. GraphQL no va desde aqui (`gh release list` falla): usar la API REST.
- Commits: `git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit`.
- Si una build falla por la red (maven), `gh run rerun ID --failed` la repite con el mismo numero: el paso "Subir
  release" borra antes la release `build-N` que dejo el intento fallido (desde esta sesion no se pueden borrar
  releases a mano: da 403; desde un workflow con `contents: write`, si).
