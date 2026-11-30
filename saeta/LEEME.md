# Saeta, el motor de dibujo de Dark Craft

Saeta es **Embeddium cambiado** para Dark Craft (como Velo es Oculus cambiado). Va dentro del jar de Dark Craft
(`ci/dentro/mods.json`, `local`); si en la CI no compila, va Embeddium de Modrinth en su lugar (el respaldo).

- **De donde sale**: Embeddium 0.3.31 para Minecraft 1.20.1 (Forge), rama `20.1/forge` de
  https://github.com/embeddedt/embeddium, commit `dee0ebde6aea8b158613cd3b8ea5cdf0c1f6a9bf` (29-9-2024). Embeddium es un fork
  de Rubidium, que a su vez es un fork de Sodium (CaffeineMC / JellySquid), con parches para Forge.
- **Licencia**: LGPL-3.0 (`COPYING.LESSER`, con la GPL-3.0 a la que se refiere en `COPYING`). El codigo entero de Saeta, con
  lo cambiado, esta aqui (carpeta `saeta/` del repositorio de Dark Craft, publico); los avisos de lo cambiado, en este
  fichero (cada cambio se apunta abajo, con su fecha).
- **Por dentro sigue siendo `embeddium`** (el id del mod y los paquetes): asi Velo (Oculus), Distant Horizons y los demas
  mods lo reconocen.
- **Se compila** en la CI con su gradle (`./gradlew build`, Java 17), solo si cambia `saeta/` (se guarda en cache por su
  hash); el jar: `build/libs/saeta-mc1.20.1-<version>.jar`.

## Lo cambiado (avisos de la LGPL)

- **30-11-2026 (parte 10d)**: el nombre y el logo. En `META-INF/mods.toml`, el nombre que se ve ("Saeta"), la descripcion
  (en espanol y en ingles, diciendo de donde sale), los autores y los creditos (los de Embeddium, Rubidium y Sodium siguen);
  `icon.png`, el logo nuevo (un escudo de piedra con una saeta de oro: lo dibuja `tools/saeta/logo.py`);
  `EmbeddiumConstants.MODNAME` ("Saeta") y el titulo de la pantalla de opciones de video (`EmbeddiumVideoOptionsScreen`);
  en los textos (`assets/embeddium/lang/*.json` y `assets/sodium/lang/en_us.json`), "Embeddium" por "Saeta" donde se lee
  (las claves no cambian). La version: `gradle.properties` (`archives_base_name = saeta-mc1.20.1`, `saeta_version`) y
  `buildSrc/.../ProjectVersioner.java` (con `saeta_version`, una version fija `0.3.31-saeta.N`, sin mirar git: la carpeta va
  dentro del repositorio de Dark Craft).
- **Los ajustes segun el ordenador** (la distancia de vista en chunks y la de simulacion, la lejania de Distant Horizons)
  los pone Dark Craft antes de arrancar el juego (`com.darkcraft.arranque.Ajustes`, parte 10b): se ven y se cambian en la
  pantalla de opciones de video de Saeta.
