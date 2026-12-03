# Velo

El motor de shaders de Dark Craft: carga los shaders (los de OptiFine e Iris, y **Luz Áurea**, el de Dark Craft) y les
pasa lo de cada región de las Tierras Veladas. Va dentro del jar de Dark Craft (jar-in-jar de Forge), en lugar de Oculus.

## De dónde sale y su licencia

Velo es una **versión cambiada de Oculus** (https://github.com/Asek3/Oculus, rama `1.20.1-new`, commit `b3b2781` del
25-05-2025, de NanoLive, dima_dencep, Asek3 y colaboradores), que es a su vez la versión para Forge de **Iris**
(https://github.com/IrisShaders/Iris, de coderbot, IMS212, Justsnoopy30, FoundationGames y colaboradores). Como ellos,
Velo tiene la licencia **GNU LGPL-3.0** (`LICENSE`, que remite a la GNU GPL-3.0: `COPYING`). Su código entero está en
esta carpeta (`velo/` del repositorio de Dark Craft) y cualquiera puede cambiarlo y volver a compilarlo
(`./gradlew build`); el jar de Velo se puede cambiar por otro dentro del de Dark Craft (`META-INF/jarjar/`). El README
de Oculus está en `README_OCULUS.md`. Las librerías que lleva dentro tienen las suyas: glsl-transformer (douira),
ANTLR 4 y JCPP (anarres).

**Por dentro sigue llamándose `oculus`** (el id del mod, los paquetes `net.irisshaders.iris` y el fichero de configuración
`config/oculus.properties`): así Distant Horizons, Embeddium y los demás mods que miran si está Oculus lo reconocen igual.

## Lo cambiado (avisos de modificación, como pide la licencia)

- 29-11-2026, Dark Craft (fase 2, parte 9l):
  - El nombre que se ve: **Velo** (`Iris.MODNAME`, `mods.toml`, los textos de todos los idiomas —y el español
    completo—, el logo `velo-logo.png`; fuera el logo y el cartel de Oculus) y la versión `1.8.0-velo.1`.
  - **Las uniforms de Velo** (`net.irisshaders.iris.velo`: `Velo`, lo que el juego cuenta, y `VeloUniforms`, que lo
    pasa a los shaders; las registra `IrisExclusiveUniforms`): `velo_activo`, `velo_cielo_a` / `velo_cielo_b` (los pesos
    de los estilos de cielo alrededor de la cámara) y `velo_datos_a` a `velo_datos_d` (lo demás). Las rellena Dark Craft
    (`com.darkcraft.client.mapa.CieloVelo`).
  - **La macro `VELO`** (`StandardMacros`): los shaders saben que están en Velo (`#ifdef VELO`) y la versión de sus
    uniforms.
  - El aviso de `LaunchWarn` (si se abre el jar con doble clic) habla de Velo.
  - **La hora del cielo de cada región** (`Velo.HORA` y `Velo.anguloCielo`, que usan `CelestialUniforms` y
    `ShadowRenderer`): el sol, la luna y las sombras que ven los shaders pueden ir a otra hora que la del reloj del mundo
    (el anochecer eterno de Vael, la noche de las cumbres), mezclada con el peso de cada estilo de cielo. El reloj del
    mundo no cambia.
- 30-11-2026, Dark Craft (parte 10h, el Yermo de Arena): **dos uniforms más**, `velo_datos_e` y `velo_datos_f`
  (`Velo.DATOS` pasa de 16 a 24 números; `Velo.VERSION` 2): lo del desierto (cuánto Yermo hay alrededor, para su cielo
  y su calima).
- 3-12-2026, Dark Craft (parte 12f, los cielos de cada región): **Velo 3** (`Velo.VERSION` 3): **el estilo de cielo ya
  mezclado** (`Velo.ESTILO`, 48 números, y las uniforms `velo_estilo_0` a `velo_estilo_11`: cada región de Dark Craft tiene
  el suyo y Dark Craft los mezcla con sus pesos antes de pasarlos; así el shader no tiene que mezclar estilos en cada
  píxel) y **la hora del cielo ya mezclada** (`Velo.HORA_FIJA` y `Velo.PESO_HORA`): si Dark Craft la pone, `anguloCielo`
  va hacia ella por el camino más corto, con su peso, en lugar de mirar la hora de cada estilo (`Velo.HORA`).
