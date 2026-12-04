package com.darkcraft.test;

import com.darkcraft.DarkCraftMod;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;

import java.io.File;
import java.io.PrintWriter;

/**
 * Prueba automatica del SERVIDOR (solo en la CI, con -Ddarkcraft.ciTest=true): comprueba los bloques (botin, etiquetas
 * y que cada uno se suelte a si mismo; lo que se rompe, que nunca) y apaga el servidor. El mundo que deja (plano) lo abre
 * despues la prueba del cliente. Informe en {@code ci-out/informe.txt}: la ultima linea es "OK" si ha llegado al final.
 */
public final class CiTest {
    private CiTest() {}

    public static void run(MinecraftServer server) {
        File out = new File("ci-out");
        out.mkdirs();
        long t0 = System.currentTimeMillis();
        try (PrintWriter log = new PrintWriter(new File(out, "informe.txt"))) {
            ServerLevel lvl = server.overworld();
            log.println("Dark Craft (empezado de cero: los bloques y el mapa). Altura del mundo: " + lvl.getMinBuildHeight() + " .. "
                    + lvl.getMaxBuildHeight());
            try {
                bloques8b(server, lvl, log);
            } catch (Throwable t) {
                log.println("Bloques 8b: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] bloques 8b", t);
            }
            try {
                mapa9a(lvl, log, out);
            } catch (Throwable t) {
                log.println("Mapa 9a: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] mapa 9a", t);
            }
            soltar(lvl, "mapa 9a");
            try {
                simas9f(lvl, log);
                tiempo9g(lvl, log);
                plantas9j(lvl, log);
            } catch (Throwable t) {
                log.println("Simas 9f: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] simas 9f", t);
            }
            try {
                tiempo12e(lvl, log);
            } catch (Throwable t) {
                log.println("Tiempo 12e: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] tiempo 12e", t);
            }
            try {
                cielos12f(lvl, log);
            } catch (Throwable t) {
                log.println("Cielos 12f: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] cielos 12f", t);
            }
            soltar(lvl, "simas 9f");
            try {
                cienaga9k(lvl, log);
            } catch (Throwable t) {
                log.println("Cienaga 10c: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] cienaga 10c", t);
            }
            soltar(lvl, "cienaga 10c");
            try {
                cienaga10n(lvl, log);
            } catch (Throwable t) {
                log.println("Cienaga 10n: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] cienaga 10n", t);
            }
            soltar(lvl, "cienaga 10n");
            try {
                puerto10o(lvl, log);
            } catch (Throwable t) {
                log.println("Puerto 10o: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] puerto 10o", t);
            }
            soltar(lvl, "puerto 10o");
            try {
                puerto10p(lvl, log);
            } catch (Throwable t) {
                log.println("Puerto 10p: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] puerto 10p", t);
            }
            soltar(lvl, "puerto 10p");
            try {
                puerto10q(lvl, log);
            } catch (Throwable t) {
                log.println("Puerto 10q: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] puerto 10q", t);
            }
            soltar(lvl, "puerto 10q");
            try {
                puerto10r(lvl, log);
            } catch (Throwable t) {
                log.println("Puerto 10r: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] puerto 10r", t);
            }
            soltar(lvl, "puerto 10r");
            try {
                puerto10s(lvl, log);
            } catch (Throwable t) {
                log.println("Puerto 10s: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] puerto 10s", t);
            }
            soltar(lvl, "puerto 10s");
            try {
                puerto10t(lvl, log);
            } catch (Throwable t) {
                log.println("Puerto 10t: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] puerto 10t", t);
            }
            soltar(lvl, "puerto 10t");
            try {
                puerto10u(lvl, log);
            } catch (Throwable t) {
                log.println("Castillo 12h: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] puerto 10u", t);
            }
            soltar(lvl, "puerto 10u");
            try {
                puerto10v(lvl, log);
            } catch (Throwable t) {
                log.println("Puerto 10v: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] puerto 10v", t);
            }
            soltar(lvl, "puerto 10v");
            try {
                puerto10w(lvl, log);
            } catch (Throwable t) {
                log.println("Puerto 10w: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] puerto 10w", t);
            }
            soltar(lvl, "puerto 10w");
            try {
                puerto10x(lvl, log);
            } catch (Throwable t) {
                log.println("Puerto 10x: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] puerto 10x", t);
            }
            soltar(lvl, "puerto 10x");
            try {
                puerto10y(lvl, log);
            } catch (Throwable t) {
                log.println("Puerto 10y: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] puerto 10y", t);
            }
            soltar(lvl, "puerto 10y");
            try {
                campos10z(lvl, log);
            } catch (Throwable t) {
                log.println("Campos 10z: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] campos 10z", t);
            }
            soltar(lvl, "campos 10z");
            try {
                muro11f(lvl, log);
            } catch (Throwable t) {
                log.println("Muro 11f: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] muro 11f", t);
            }
            soltar(lvl, "muro 11f");
            try {
                fauna11h(lvl, log);
            } catch (Throwable t) {
                log.println("Fauna 11h: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] fauna 11h", t);
            } finally {
                com.darkcraft.fauna.Poblador.prueba = false;
            }
            soltar(lvl, "fauna 11h");
            try {
                fauna12d(lvl, log);
            } catch (Throwable t) {
                log.println("Fauna 12d: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] fauna 12d", t);
            } finally {
                com.darkcraft.fauna.Poblador.prueba = false;
            }
            soltar(lvl, "fauna 12d");
            try {
                grieta10g(lvl, log);
            } catch (Throwable t) {
                log.println("Grieta 10g: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] grieta 10g", t);
            }
            soltar(lvl, "grieta 10g");
            try {
                yermo10h(lvl, log);
            } catch (Throwable t) {
                log.println("Yermo 10h: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] yermo 10h", t);
            }
            soltar(lvl, "yermo 10h");
            try {
                paramo10j(lvl, log);
            } catch (Throwable t) {
                log.println("Paramo 10j: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] paramo 10j", t);
            }
            soltar(lvl, "paramo 10j");
            try {
                lejania9d(log);
            } catch (Throwable t) {
                log.println("Lejania 9d: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] lejania 9d", t);
            }
            log.println("Tiempo total: " + (System.currentTimeMillis() - t0) / 1000 + " s");
            log.println("OK");
        } catch (Throwable t) {
            DarkCraftMod.LOGGER.error("[CI] fallo en la prueba", t);
        } finally {
            server.halt(false);
        }
    }

    /**
     * Suelta los chunks que han cargado las pruebas: sin jugadores ni tickets que los sujeten, en unas vueltas del
     * ServerChunkCache (quitar los tickets caducados, guardarlos y descargarlos) se van casi todos. Si no, se quedan todos en la
     * memoria hasta el final y el servidor se quedaba sin memoria al guardar el mundo (builds 92 y 97). Apunta en el registro
     * cuantos quedan y la memoria.
     */
    private static void soltar(ServerLevel lvl, String tras) {
        net.minecraft.server.level.ServerChunkCache cs = lvl.getChunkSource();
        int antes = cs.getLoadedChunksCount();
        long t0 = System.currentTimeMillis();
        for (int i = 0; i < 60; i++) {
            while (cs.pollTask()) {
                // las tareas pendientes del hilo del servidor (las de los chunks)
            }
            cs.tick(() -> true, false);
            if (i > 4 && cs.getLoadedChunksCount() == 0) break;
            try {
                Thread.sleep(20);
            } catch (InterruptedException e) {
                break;
            }
        }
        Runtime rt = Runtime.getRuntime();
        DarkCraftMod.LOGGER.info("[CI] tras {}: chunks {} -> {} en {} ms; memoria {} MB", tras, antes, cs.getLoadedChunksCount(),
                System.currentTimeMillis() - t0, (rt.totalMemory() - rt.freeMemory()) >> 20);
    }

    /**
     * El Paramo Carmesi (parte 10j): la Herida (en tres sitios de su eje, el mundo igual que el terreno, sin agua), el pantano de
     * sangre (5 x 5 chunks en medio: el agua a su nivel, el bioma, que no se salga —agua junto a aire a su altura— y que el
     * dano exista) y los canones y los montes cortados (en una franja de 6.000 bloques: lo empinado y lo hondo que se ve, y lo
     * mas empinado que queda junto al camino).
     */
    private static void paramo10j(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.Grieta H = com.darkcraft.mapa.Grieta.todas()[1];
        com.darkcraft.mapa.Terreno T = com.darkcraft.mapa.Terreno.get();
        StringBuilder sb = new StringBuilder("Paramo 10j: la Herida, largo " + Math.round(H.largo()) + ";");
        int distintos = 0, agua = 0, raros = 0;
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        for (double f : new double[]{0.3, 0.5, 0.7}) {
            double[] e = H.eje(H.largo() * f);
            int x = (int) Math.floor(e[0]), z = (int) Math.floor(e[1]);
            long t0 = System.nanoTime();
            net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(x >> 4, z >> 4);
            long ms = (System.nanoTime() - t0) / 1_000_000;
            com.darkcraft.mapa.Terreno.Columna c = T.columna(x, z);
            int aire = 0;
            for (int y = (int) e[2] + 40; y >= -64; y--) {
                q.set(x, y, z);
                net.minecraft.world.level.block.state.BlockState st = ch.getBlockState(q);
                if (st.is(net.minecraft.world.level.block.Blocks.WATER)) agua++;
                else if (!st.isAir() && !net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()).getNamespace()
                        .equals("darkcraft")) raros++;
                if (st.isAir()) aire++;
                boolean aireT = T.en(c, y) == com.darkcraft.mapa.Terreno.AIRE;
                if (aireT != st.isAir()) distintos++;
            }
            sb.append(" en ").append(x).append(",").append(z).append(" (borde ").append(Math.round(e[2])).append("): hueco ")
                    .append(aire).append(", suelo ").append(c.yTop).append(", chunk en ").append(ms).append(" ms;");
        }
        sb.append(" distinto del terreno ").append(distintos).append(", agua ").append(agua).append(", de Minecraft ").append(raros);
        log.println(sb);
        // el pantano de sangre
        int nivel = T.nivelSangre();
        int ax = (int) com.darkcraft.mapa.Terreno.SANGRE_X, az = (int) com.darkcraft.mapa.Terreno.SANGRE_Z;
        int columnas = 0, conAgua = 0, otraAltura = 0, fugas = 0, bioma = 0, hondo = 0;
        for (int cx = (ax >> 4) - 2; cx <= (ax >> 4) + 2; cx++)
            for (int cz = (az >> 4) - 2; cz <= (az >> 4) + 2; cz++) {
                net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(cx, cz);
                for (int x = 0; x < 16; x++)
                    for (int z = 0; z < 16; z++) {
                        int wx = cx * 16 + x, wz = cz * 16 + z;
                        columnas++;
                        int top = ch.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE_WG, x, z);
                        q.set(wx, top, wz);
                        if (com.darkcraft.mapa.PantanoSangre.enSangre(lvl, q)) bioma++;
                        q.set(wx, nivel, wz);
                        if (!ch.getBlockState(q).is(net.minecraft.world.level.block.Blocks.WATER)) {
                            // agua por encima del nivel: mal
                            for (int y = nivel + 1; y <= nivel + 6; y++) {
                                q.set(wx, y, wz);
                                if (ch.getBlockState(q).is(net.minecraft.world.level.block.Blocks.WATER)) otraAltura++;
                            }
                            continue;
                        }
                        conAgua++;
                        int prof = 0;
                        for (int y = nivel; y > nivel - 8; y--) {
                            q.set(wx, y, wz);
                            if (!ch.getBlockState(q).is(net.minecraft.world.level.block.Blocks.WATER)) break;
                            prof++;
                        }
                        if (prof >= 3) hondo++;
                        // que no se salga: los de al lado, a esa altura, no pueden ser aire
                        for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                            q.set(wx + d[0], nivel, wz + d[1]);
                            if (lvl.getBlockState(q).isAir()) fugas++;
                        }
                    }
            }
        boolean dano;
        try {
            dano = com.darkcraft.mapa.PantanoSangre.dano(lvl) != null;
        } catch (Throwable t) {
            dano = false;
        }
        log.println("Paramo 10j: el pantano de sangre (agua a " + nivel + "): " + columnas + " columnas, con agua " + conAgua
                + " (de 3 o mas de hondo " + hondo + "), agua a otra altura " + otraAltura + ", fugas " + fugas + ", con su bioma "
                + bioma + ", el dano " + (dano ? "si" : "NO"));
        // los canones y los montes cortados: una franja de oeste a este por el medio del paramo, cada 4 bloques
        int muestras = 0, empinado = 0, hondoCanon = 0, paredes = 0;
        double maxCamino = 0;
        for (int x = 3500; x <= 9500; x += 4) {
            com.darkcraft.mapa.Terreno.Columna c = T.columna(x, 1700), d = T.columna(x + 4, 1700);
            muestras++;
            if (Math.abs(d.yTop - c.yTop) >= 4) empinado++;
            if (c.canon > 0.6) hondoCanon++;
            if (c.paredParamo) paredes++;
        }
        // los caminos que cruzan el Paramo: lo mas empinado de un bloque al de al lado en el camino (cada 3 bloques, en lo del
        // Paramo entre x 3000 y 10000 y z -1500 y 4500)
        int enCamino = 0;
        for (int x = 3000; x <= 10000; x += 3)
            for (int z = -1500; z <= 4500; z += 3) {
                if (T.distanciaCamino(x, z) > 2) continue;
                com.darkcraft.mapa.Terreno.Columna c = T.columna(x, z);
                if (!com.darkcraft.mapa.DatosContinente.REGIONES[c.region].id().equals("paramo")) continue;
                enCamino++;
                maxCamino = Math.max(maxCamino, Math.max(Math.abs(T.columna(x + 1, z).yTop - c.yTop), Math.abs(T.columna(x, z + 1).yTop - c.yTop)));
            }
        // las piedras y los arboles (parte 10k): en 8 x 8 chunks al este del rio, cuantas piezas de piedra, bloques enteros de
        // piedra por encima del suelo, troncos de cada clase y lo que hay de Minecraft
        int piezas = 0, troncosV = 0, troncosM = 0, hongos = 0, carne = 0, mc = 0, formaciones = 0;
        java.util.Map<String, Integer> clases = new java.util.TreeMap<>();
        net.minecraft.world.level.block.Block talla = com.darkcraft.bloques.Bloques.de("talla_roca"),
                tv = com.darkcraft.bloques.Bloques.de("tronco_sangre"), tm = com.darkcraft.bloques.Bloques.de("tronco_muerto"),
                hc = com.darkcraft.bloques.Bloques.de("hongos_carmesi"), cv = com.darkcraft.bloques.Bloques.de("carne");
        int bx = 8000, bz = 900;
        for (int cx = (bx >> 4); cx < (bx >> 4) + 8; cx++)
            for (int cz = (bz >> 4); cz < (bz >> 4) + 8; cz++) {
                net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(cx, cz);
                for (int x = 0; x < 16; x++)
                    for (int z = 0; z < 16; z++) {
                        int top = ch.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE_WG, x, z);
                        for (int y = top; y > top - 40; y--) {
                            q.set(cx * 16 + x, y, cz * 16 + z);
                            net.minecraft.world.level.block.state.BlockState st = ch.getBlockState(q);
                            net.minecraft.world.level.block.Block b = st.getBlock();
                            if (b == talla) piezas++;
                            else if (b == tv) troncosV++;
                            else if (b == tm) troncosM++;
                            else if (b == hc) hongos++;
                            else if (b == cv) carne++;
                            else if (!st.isAir() && !st.is(net.minecraft.world.level.block.Blocks.WATER)
                                    && !net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(b).getNamespace().equals("darkcraft")) mc++;
                        }
                    }
            }
        com.darkcraft.mapa.Rocas R = com.darkcraft.mapa.Rocas.get();
        for (int ix = Math.floorDiv(bx, com.darkcraft.mapa.Rocas.CELDA); ix < Math.floorDiv(bx + 128, com.darkcraft.mapa.Rocas.CELDA); ix++)
            for (int iz = Math.floorDiv(bz, com.darkcraft.mapa.Rocas.CELDA); iz < Math.floorDiv(bz + 128, com.darkcraft.mapa.Rocas.CELDA); iz++) {
                com.darkcraft.mapa.Rocas.Formacion f = R.formacion(ix, iz);
                if (f == null) continue;
                formaciones++;
                clases.merge(f.clase(), 1, Integer::sum);
            }
        log.println("Paramo 10k: en 8 x 8 chunks, " + formaciones + " formaciones de piedras " + clases + " con " + piezas
                + " piezas talladas; troncos con hojas " + troncosV + ", muertos " + troncosM + "; hongos carmesi " + hongos
                + ", carne " + carne + "; de Minecraft " + mc);
        // los arboles aureos pequenos (parte 10l): de tres (uno de los de alrededor del grande, el de los Prados y el del Paramo),
        // lo que hay de cada cosa y si el tronco sale del suelo
        StringBuilder ap = new StringBuilder("Aureos 10l: " + com.darkcraft.mapa.ArbolesAureos.SITIOS.length + " arboles;");
        java.util.List<int[]> bases = com.darkcraft.mapa.ArbolesAureos.get().bases();
        net.minecraft.world.level.block.Block co = com.darkcraft.bloques.Bloques.de("corteza_aureo"),
                ve = com.darkcraft.bloques.Bloques.de("hojas_aureo_velo"), hcp = com.darkcraft.bloques.Bloques.de("hojas_aureo_copa"),
                hl = com.darkcraft.bloques.Bloques.de("hojas_aureo");
        for (int k : new int[]{0, 6, 19}) {
            int[] b = bases.get(k);
            int nCo = 0, nVe = 0, nHc = 0, nHl = 0, alto = Integer.MIN_VALUE;
            for (int cx = (b[0] - 40) >> 4; cx <= (b[0] + 40) >> 4; cx++)
                for (int cz = (b[2] - 40) >> 4; cz <= (b[2] + 40) >> 4; cz++) {
                    net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(cx, cz);
                    for (int x = 0; x < 16; x++)
                        for (int z = 0; z < 16; z++)
                            for (int y = b[1] - 6; y <= b[1] + b[3] + 12; y++) {
                                q.set(cx * 16 + x, y, cz * 16 + z);
                                net.minecraft.world.level.block.Block bl = ch.getBlockState(q).getBlock();
                                if (bl == co) nCo++;
                                else if (bl == ve) nVe++;
                                else if (bl == hcp) nHc++;
                                else if (bl == hl) nHl++;
                                else continue;
                                alto = Math.max(alto, y);
                            }
                }
            q.set(b[0], b[1] + 1, b[2]);
            boolean pie = false;
            for (int dx = -3; dx <= 3 && !pie; dx++)
                for (int dz = -3; dz <= 3 && !pie; dz++) {
                    q.set(b[0] + dx, b[1] + 1, b[2] + dz);
                    pie = lvl.getBlockState(q).getBlock() == co;
                }
            ap.append(" en ").append(b[0]).append(",").append(b[2]).append(" (suelo ").append(b[1]).append(", alto ").append(b[3])
                    .append("): corteza ").append(nCo).append(", hojas de luz ").append(nVe).append(", de la copa ").append(nHc)
                    .append(", aureas ").append(nHl).append(", lo mas alto ").append(alto).append(", tronco en el suelo ")
                    .append(pie ? "si" : "NO").append(";");
        }
        log.println(ap);
        log.println("Paramo 10j: canones y montes, " + muestras + " muestras: empinado " + empinado + ", fondo de canon " + hondoCanon
                + ", pared " + paredes + "; en el camino (" + enCamino + " sitios), el escalon mas alto " + Math.round(maxCamino));
    }

    /**
     * La muralla de la Ciudad Portuaria (parte 11f): en la puerta del Paramo (3 x 3 chunks) el paso libre, su suelo, lo que
     * hay de cada cosa y que no haya bloques de Minecraft; el adarve en un tramo, una torre (su escala), un tramo roto (mas
     * bajo) y donde la cruza el rio (el agua por debajo y la reja anegada).
     */
    /**
     * Los animales de la Ciudad Portuaria (parte 11h): que esten (tipos y sonidos), que la bahia sea de la region y los Prados
     * no; una gaviota que vuela 400 ticks sobre la bahia (lo bajo que va, lo lejos que se va, cuanto aletea y planea, lo que
     * gira: tiene que dar vueltas) y despues se posa; un aguila que caza una gaviota (cuantos ticks tarda y las plumas que suelta);
     * un jabali macho al que le hace dano un zombi quieto (que lo tome por objetivo, embista y le quite vida); el poblador (las
     * gaviotas y los jabalies que pone en la bahia y en los campos, y que en los Prados no ponga ninguno); y lo que suelta un
     * jabali viejo. Los ticks son a mano (el servidor no corre durante la prueba): los jabalies, con un numero de ser par (el
     * juego piensa los objetivos nuevos en los ticks pares del servidor mas el numero del ser).
     */
    private static void fauna11h(ServerLevel lvl, PrintWriter log) {
        StringBuilder sb = new StringBuilder("Fauna 11h:");
        long sonidos = com.darkcraft.fauna.Fauna.SONIDOS.getEntries().stream().filter(net.minecraftforge.registries.RegistryObject::isPresent).count();
        sb.append(" tipos ").append(com.darkcraft.fauna.Fauna.SERES.getEntries().size()).append(", sonidos ").append(sonidos).append(";");
        java.util.List<net.minecraft.world.entity.Entity> puestos = new java.util.ArrayList<>();
        net.minecraft.world.level.levelgen.Heightmap.Types MB = net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING;
        net.minecraft.util.RandomSource rng = net.minecraft.util.RandomSource.create(1111);
        // la bahia: 7 x 7 chunks alrededor
        int bx = 11230, bz = -3720;
        for (int cx = (bx >> 4) - 3; cx <= (bx >> 4) + 3; cx++)
            for (int cz = (bz >> 4) - 3; cz <= (bz >> 4) + 3; cz++) lvl.getChunk(cx, cz);
        int sup = lvl.getHeight(MB, bx, bz);
        net.minecraft.core.BlockPos spawn = lvl.getSharedSpawnPos();
        lvl.getChunk(spawn);
        sb.append(" la bahia (").append(bx).append(",").append(sup).append(",").append(bz).append(") es de la region: ")
                .append(com.darkcraft.fauna.Fauna.enLaRegion(lvl, new net.minecraft.core.BlockPos(bx, sup, bz)))
                .append(", la aparicion de los Prados: ").append(com.darkcraft.fauna.Fauna.enLaRegion(lvl, spawn)).append(";");
        try {
            // una gaviota que vuela
            com.darkcraft.fauna.Gaviota g = com.darkcraft.fauna.Fauna.GAVIOTA.get().create(lvl);
            g.nacer(new net.minecraft.world.phys.Vec3(bx + 0.5, sup + 12, bz + 0.5), false);
            lvl.addFreshEntity(g);
            puestos.add(g);
            double minSobre = 1e9, maxLejos = 0, giro = 0;
            int aletea = 0, planea = 0;
            float yaw0 = g.getYRot();
            for (int i = 0; i < 400; i++) {
                tic(g);
                int s = lvl.getHeight(MB, net.minecraft.util.Mth.floor(g.getX()), net.minecraft.util.Mth.floor(g.getZ()));
                minSobre = Math.min(minSobre, g.getY() - s);
                maxLejos = Math.max(maxLejos, Math.hypot(g.getX() - bx - 0.5, g.getZ() - bz - 0.5));
                if (g.estado() == com.darkcraft.fauna.Ave.VUELA) aletea++;
                else if (g.estado() == com.darkcraft.fauna.Ave.PLANEA) planea++;
                giro += Math.abs(net.minecraft.util.Mth.wrapDegrees(g.getYRot() - yaw0));
                yaw0 = g.getYRot();
            }
            sb.append(String.format(java.util.Locale.ROOT, " la gaviota en 400 ticks: lo mas bajo %.1f sobre lo de debajo, lo mas lejos %.1f, "
                    + "aleteando %d y planeando %d, gira %.0f grados;", minSobre, maxLejos, aletea, planea, giro));
            boolean busca = g.posarseCerca(26);
            int t = 0;
            while (t < 900 && g.volando()) {
                tic(g);
                t++;
            }
            net.minecraft.core.BlockPos debajo = g.blockPosition().below();
            sb.append(" se posa (busca ").append(busca).append("): ").append(g.volando() ? "no" : (g.estado() == com.darkcraft.fauna.Ave.NADA
                    ? "en el agua" : "sobre " + net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(lvl.getBlockState(debajo).getBlock())
                    .getPath())).append(" en ").append(t).append(" ticks;");
            // el aguila caza una gaviota
            com.darkcraft.fauna.Gaviota presa = com.darkcraft.fauna.Fauna.GAVIOTA.get().create(lvl);
            presa.nacer(new net.minecraft.world.phys.Vec3(bx + 12.5, sup + 10, bz + 6.5), false);
            lvl.addFreshEntity(presa);
            puestos.add(presa);
            com.darkcraft.fauna.Aguila a = com.darkcraft.fauna.Fauna.AGUILA.get().create(lvl);
            a.nacer(new net.minecraft.world.phys.Vec3(bx - 8.5, sup + 32, bz - 4.5), false);
            lvl.addFreshEntity(a);
            puestos.add(a);
            int capturas = com.darkcraft.fauna.Aguila.capturas;
            a.cazar(presa);
            int tc = 0;
            while (tc < 500 && presa.isAlive()) {
                tic(a);
                tic(presa);
                tc++;
            }
            int plumas = 0;
            for (net.minecraft.world.entity.item.ItemEntity it : lvl.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class,
                    presa.getBoundingBox().inflate(6))) {
                if (it.getItem().is(net.minecraft.world.item.Items.FEATHER)) plumas += it.getItem().getCount();
                puestos.add(it);
            }
            sb.append(" el aguila caza la gaviota: ").append(presa.isAlive() ? "no" : "si").append(" en ").append(tc).append(" ticks (capturas ")
                    .append(com.darkcraft.fauna.Aguila.capturas - capturas).append(", plumas ").append(plumas).append(");");
            // el poblador en la bahia y en los Prados
            com.darkcraft.fauna.Poblador.prueba = true;
            net.minecraft.world.phys.Vec3 centro = new net.minecraft.world.phys.Vec3(bx + 0.5, sup, bz + 0.5);
            int pg = 0;
            for (int i = 0; i < 40; i++) pg += com.darkcraft.fauna.Poblador.gaviotas(lvl, centro, rng);
            int prados = 0;
            net.minecraft.world.phys.Vec3 enPrados = net.minecraft.world.phys.Vec3.atBottomCenterOf(spawn);
            for (int i = 0; i < 20; i++) {
                prados += com.darkcraft.fauna.Poblador.gaviotas(lvl, enPrados, rng) + com.darkcraft.fauna.Poblador.jabalies(lvl, enPrados, rng)
                        + com.darkcraft.fauna.Poblador.aguila(lvl, enPrados, rng);
            }
            sb.append(" el poblador: gaviotas en la bahia ").append(pg).append(", animales en los Prados ").append(prados).append(";");
            for (com.darkcraft.fauna.Gaviota x : lvl.getEntitiesOfClass(com.darkcraft.fauna.Gaviota.class, new net.minecraft.world.phys.AABB(centro, centro).inflate(130, 200, 130)))
                puestos.add(x);
        } finally {
            for (net.minecraft.world.entity.Entity e : puestos) e.discard();
            puestos.clear();
        }
        soltar(lvl, "fauna 11h (la bahia)");
        // los campos: un jabali macho contra un zombi quieto, el poblador y lo que suelta un viejo
        int fx = 8003, fz = -4205;
        for (int cx = (fx >> 4) - 3; cx <= (fx >> 4) + 3; cx++)
            for (int cz = (fz >> 4) - 3; cz <= (fz >> 4) + 3; cz++) lvl.getChunk(cx, cz);
        try {
            int y = lvl.getHeight(MB, fx, fz);
            net.minecraft.core.BlockPos pie = new net.minecraft.core.BlockPos(fx, y, fz);
            sb.append(" los campos (").append(fx).append(",").append(y).append(",").append(fz).append("): suelo de jabali ")
                    .append(com.darkcraft.fauna.Poblador.sueloDeJabali(lvl, pie)).append(";");
            com.darkcraft.fauna.Jabali j = par(lvl, com.darkcraft.fauna.Fauna.JABALI.get());
            j.moveTo(fx + 0.5, y, fz + 0.5, 0, 0);
            j.ponerTipo(com.darkcraft.fauna.Jabali.MACHO);
            lvl.addFreshEntity(j);
            puestos.add(j);
            net.minecraft.world.entity.monster.Zombie zo = net.minecraft.world.entity.EntityType.ZOMBIE.create(lvl);
            int zy = lvl.getHeight(MB, fx + 7, fz);
            zo.moveTo(fx + 7.5, zy, fz + 0.5, 90, 0);
            zo.setNoAi(true);
            lvl.addFreshEntity(zo);
            puestos.add(zo);
            float vidaZ = zo.getHealth();
            // unos ticks antes del golpe (el juego apunta cuando le hacen dano con su tickCount: con 0, igual que lo que recuerda
            // la meta de responder al empezar, no lo ve; build 121) y el reloj del mundo, que avance (las metas de atacar miran
            // la hora para no pensar cada tick)
            for (int i = 0; i < 3; i++) {
                avanzar(lvl);
                tic(j);
            }
            double d0 = j.distanceTo(zo);
            int emb = com.darkcraft.fauna.Jabali.embestidas;
            j.hurt(lvl.damageSources().mobAttack(zo), 1F);
            boolean objetivo = false;
            double dMin = d0;
            for (int i = 0; i < 300 && zo.isAlive(); i++) {
                avanzar(lvl);
                tic(j);
                objetivo |= j.getTarget() == zo;
                dMin = Math.min(dMin, j.distanceTo(zo));
            }
            sb.append(String.format(java.util.Locale.ROOT, " el jabali macho herido por un zombi a %.1f: lo toma por objetivo %s, se le acerca a %.1f,"
                    + " embestidas %d, la vida del zombi %.0f -> %.0f;", d0, objetivo, dMin, com.darkcraft.fauna.Jabali.embestidas - emb, vidaZ,
                    zo.getHealth()));
            // el poblador en los campos (jabalies y aguilas)
            com.darkcraft.fauna.Poblador.prueba = true;
            net.minecraft.world.phys.Vec3 c = net.minecraft.world.phys.Vec3.atBottomCenterOf(pie);
            int pj = 0, pa = 0;
            for (int i = 0; i < 40; i++) {
                pj += com.darkcraft.fauna.Poblador.jabalies(lvl, c, rng);
                pa += com.darkcraft.fauna.Poblador.aguila(lvl, c, rng);
            }
            java.util.List<com.darkcraft.fauna.Jabali> js = lvl.getEntitiesOfClass(com.darkcraft.fauna.Jabali.class,
                    new net.minecraft.world.phys.AABB(c, c).inflate(130, 200, 130));
            int crias = 0, viejos = 0;
            for (com.darkcraft.fauna.Jabali x : js) {
                if (x.isBaby()) crias++;
                if (x.esViejo()) viejos++;
                puestos.add(x);
            }
            puestos.addAll(lvl.getEntitiesOfClass(com.darkcraft.fauna.Aguila.class, new net.minecraft.world.phys.AABB(c, c).inflate(160, 260, 160)));
            sb.append(" el poblador: jabalies ").append(pj).append(" (crias ").append(crias).append(", viejos ").append(viejos)
                    .append("), aguilas ").append(pa).append(";");
            // lo que suelta un viejo
            com.darkcraft.fauna.Jabali v = com.darkcraft.fauna.Fauna.JABALI.get().create(lvl);
            v.moveTo(fx + 0.5, y, fz - 6.5, 0, 0);
            v.ponerTipo(com.darkcraft.fauna.Jabali.VIEJO);
            lvl.addFreshEntity(v);
            puestos.add(v);
            float vidaV = v.getMaxHealth();
            v.kill();
            int carne = 0, cuero = 0;
            for (net.minecraft.world.entity.item.ItemEntity it : lvl.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class,
                    v.getBoundingBox().inflate(4))) {
                if (it.getItem().is(net.minecraft.world.item.Items.PORKCHOP)) carne += it.getItem().getCount();
                if (it.getItem().is(net.minecraft.world.item.Items.LEATHER)) cuero += it.getItem().getCount();
                puestos.add(it);
            }
            sb.append(" un viejo (vida ").append((int) vidaV).append(") suelta carne ").append(carne).append(" y cuero ").append(cuero);
        } finally {
            for (net.minecraft.world.entity.Entity e : puestos) e.discard();
        }
        log.println(sb);
    }

    /** Carga los (2r+1) x (2r+1) chunks de alrededor de (x, z). */
    private static void cargar(ServerLevel lvl, int x, int z, int r) {
        for (int cx = (x >> 4) - r; cx <= (x >> 4) + r; cx++)
            for (int cz = (z >> 4) - r; cz <= (z >> 4) + r; cz++) lvl.getChunk(cx, cz);
    }

    /**
     * (parte 12d) Los animales donde tocan (respuestas 52 a 54 del formulario de 60): las zonas (gaviotas sobre el mar de delante
     * y los muelles; aguilas delante de los acantilados), gaviotas que se posan (solo en un barco o en un muelle), el poblador
     * delante del acantilado del norte (aguilas sobre el mar), en un bosquete de los campos (jabalies en el bosque y ninguno en el
     * campo abierto) y en la ciudad alta y el castillo (ninguno).
     */
    private static void fauna12d(ServerLevel lvl, PrintWriter log) {
        StringBuilder sb = new StringBuilder("Fauna 12d:");
        net.minecraft.world.level.levelgen.Heightmap.Types MB = net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING;
        net.minecraft.util.RandomSource rng = net.minecraft.util.RandomSource.create(1212);
        java.util.List<net.minecraft.world.entity.Entity> puestos = new java.util.ArrayList<>();
        double[] o = new double[6];
        // las zonas: el puerto (desde su frente: el mar, el muelle y la ciudad baja), la plaza del arbol, el castillo, el mar del
        // acantilado del norte y los campos
        com.darkcraft.mapa.Puerto.frente(11165, -3720, 200, o);
        double[][] pts = {{o[3] - o[4] * 65, o[2] - o[5] * 65}, {o[3] + o[4] * 6, o[2] + o[5] * 6}, {o[3] + o[4] * 60, o[2] + o[5] * 60},
                {10840, -3640}, {10800, -4180}, {10330, -5400}, {8003, -4205}};
        String[] nom = {"la bahia", "el muelle", "la ciudad baja", "la plaza del arbol", "el castillo", "el mar del acantilado norte",
                "los campos"};
        sb.append(" zonas (gaviota/aguila):");
        for (int i = 0; i < pts.length; i++) {
            boolean ag = com.darkcraft.mapa.Puerto.frente(pts[i][0], pts[i][1], 900, o) && com.darkcraft.fauna.Aguila.acantilado(o[2])
                    && o[0] < 0;
            sb.append(" ").append(nom[i]).append(" ").append(com.darkcraft.fauna.Gaviota.zona(pts[i][0], pts[i][1]) ? "si" : "no")
                    .append("/").append(ag ? "si" : "no").append(",");
        }
        sb.setLength(sb.length() - 1);
        sb.append(";");
        java.util.regex.Pattern MUELLE = java.util.regex.Pattern.compile("casco.*|noray|losas_puerto.*|adoquin_puerto.*|madera_gris.*|"
                + "sillar_puerto(_musgoso)?|caja_pescado|rollo_cuerda|red_.*|barril.*|caja|caja_vieja|toldo_.*");
        try {
            // gaviotas que se posan, desde la bahia (los pantalanes y los barcos)
            int bx = (int) Math.floor(pts[0][0]), bz = (int) Math.floor(pts[0][1]);
            cargar(lvl, bx, bz, 4);
            int sup = lvl.getHeight(MB, bx, bz);
            java.util.Map<String, Integer> donde = new java.util.TreeMap<>();
            int bien = 0, posadas = 0;
            for (int k = 0; k < 4; k++) {
                com.darkcraft.fauna.Gaviota g = com.darkcraft.fauna.Fauna.GAVIOTA.get().create(lvl);
                g.nacer(new net.minecraft.world.phys.Vec3(bx + 0.5 - 10 * k, sup + 10, bz + 0.5 + 7 * k), false);
                lvl.addFreshEntity(g);
                puestos.add(g);
                for (int i = 0; i < 60; i++) tic(g);
                g.posarseCerca(48);
                for (int t = 0; t < 900 && g.volando(); t++) tic(g);
                if (g.volando()) continue;
                posadas++;
                String id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(lvl.getBlockState(g.blockPosition().below())
                        .getBlock()).getPath();
                if (g.estado() == com.darkcraft.fauna.Ave.NADA) id = "agua";
                donde.merge(id, 1, Integer::sum);
                if (MUELLE.matcher(id).matches()) bien++;
            }
            sb.append(" gaviotas que se posan ").append(posadas).append(" de 4, en un barco o un muelle ").append(bien).append(" ")
                    .append(donde).append(";");
            // el poblador en la bahia: todas en su zona
            com.darkcraft.fauna.Poblador.prueba = true;
            int pg = 0, fuera = 0;
            net.minecraft.world.phys.Vec3 cb = new net.minecraft.world.phys.Vec3(bx + 0.5, sup, bz + 0.5);
            for (int i = 0; i < 30; i++) pg += com.darkcraft.fauna.Poblador.gaviotas(lvl, cb, rng);
            for (com.darkcraft.fauna.Gaviota x : lvl.getEntitiesOfClass(com.darkcraft.fauna.Gaviota.class,
                    new net.minecraft.world.phys.AABB(cb, cb).inflate(130, 200, 130))) {
                if (!puestos.contains(x)) {
                    puestos.add(x);
                    if (!com.darkcraft.fauna.Gaviota.zona(x.getX(), x.getZ())) fuera++;
                }
            }
            sb.append(" el poblador en la bahia: gaviotas ").append(pg).append(" (fuera de su sitio ").append(fuera).append(");");
        } finally {
            for (net.minecraft.world.entity.Entity e : puestos) e.discard();
            puestos.clear();
        }
        soltar(lvl, "fauna 12d (la bahia)");
        try {
            // las aguilas, delante del acantilado del norte (desde el mar, a 25 del pie)
            com.darkcraft.mapa.Puerto.frente(10330, -5400, 300, o);
            int ax = (int) Math.floor(o[3] - o[4] * 25), az = (int) Math.floor(o[2] - o[5] * 25);
            cargar(lvl, ax, az, 4);
            int ay = lvl.getHeight(MB, ax, az);
            net.minecraft.world.phys.Vec3 ca = new net.minecraft.world.phys.Vec3(ax + 0.5, ay, az + 0.5);
            int pa = 0;
            for (int i = 0; i < 60; i++) pa += com.darkcraft.fauna.Poblador.aguila(lvl, ca, rng);
            int sobreMar = 0, delante = 0, total = 0;
            double minY = 1e9, maxY = -1e9;
            for (com.darkcraft.fauna.Aguila a : lvl.getEntitiesOfClass(com.darkcraft.fauna.Aguila.class,
                    new net.minecraft.world.phys.AABB(ca, ca).inflate(200, 300, 200))) {
                puestos.add(a);
                total++;
                int x = net.minecraft.util.Mth.floor(a.getX()), z = net.minecraft.util.Mth.floor(a.getZ());
                net.minecraft.core.BlockPos s0 = new net.minecraft.core.BlockPos(x, lvl.getHeight(MB, x, z), z);
                if (lvl.getFluidState(s0.below()).is(net.minecraft.tags.FluidTags.WATER)) sobreMar++;
                if (com.darkcraft.mapa.Puerto.frente(a.getX(), a.getZ(), 300, o) && com.darkcraft.fauna.Aguila.acantilado(o[2]) && o[0] < 0)
                    delante++;
                minY = Math.min(minY, a.getY());
                maxY = Math.max(maxY, a.getY());
            }
            // una de ellas, 600 ticks volando: sigue delante del acantilado y no se posa
            int siguen = 0, posa = 0;
            if (total > 0) {
                com.darkcraft.fauna.Aguila a = (com.darkcraft.fauna.Aguila) puestos.get(0);
                for (int t = 0; t < 600; t++) {
                    tic(a);
                    if (!a.volando()) posa++;
                    if (com.darkcraft.mapa.Puerto.frente(a.getX(), a.getZ(), 300, o) && com.darkcraft.fauna.Aguila.acantilado(o[2])
                            && o[0] < 0) siguen++;
                }
            }
            sb.append(String.format(java.util.Locale.ROOT, " el poblador delante del acantilado: aguilas %d (sobre el mar %d, delante del "
                    + "acantilado %d, de %.0f a %.0f de alto); una, 600 ticks: delante %d, posada %d;", pa, sobreMar, delante,
                    total > 0 ? minY : 0, total > 0 ? maxY : 0, siguen, posa));
        } finally {
            for (net.minecraft.world.entity.Entity e : puestos) e.discard();
            puestos.clear();
        }
        soltar(lvl, "fauna 12d (el acantilado)");
        try {
            // los jabalies: un bosquete de los campos (la parcela mas cercana a los campos de la prueba) y el campo abierto
            com.darkcraft.mapa.Campos.Parcela par = new com.darkcraft.mapa.Campos.Parcela();
            int gx = 0, gz = 0;
            boolean hay = false;
            double mejor = Double.MAX_VALUE;
            for (int dx = -480; dx <= 480 && !hay; dx += 24)
                for (int dz = -480; dz <= 480; dz += 24) {
                    int x = 8003 + dx, z = -4205 + dz;
                    com.darkcraft.mapa.Campos.en(x, z, par);
                    double d = (double) dx * dx + (double) dz * dz;
                    if (par.tipo == com.darkcraft.mapa.Campos.BOSQUE && par.borde > 14 && d < mejor
                            && !com.darkcraft.mapa.ObrasDatos.enCaja(x, z, 30)) {
                        mejor = d;
                        gx = (int) Math.floor(par.sx);
                        gz = (int) Math.floor(par.sz);
                    }
                }
            int pj = 0, enBosque = 0, total = 0;
            boolean bosque = false;
            if (mejor < Double.MAX_VALUE) {
                cargar(lvl, gx, gz, 5);
                net.minecraft.core.BlockPos g0 = com.darkcraft.fauna.Poblador.bajoLasCopas(lvl, gx, gz);
                bosque = g0 != null && com.darkcraft.fauna.Poblador.bosque(lvl, g0, rng);
                com.darkcraft.fauna.Poblador.prueba = true;
                for (int k = 0; k < 4; k++) {
                    double a = k * Math.PI / 2;
                    net.minecraft.world.phys.Vec3 junto = new net.minecraft.world.phys.Vec3(gx + Math.cos(a) * 40, g0 == null ? 80 : g0.getY(),
                            gz + Math.sin(a) * 40);
                    for (int i = 0; i < 25; i++) pj += com.darkcraft.fauna.Poblador.jabalies(lvl, junto, rng);
                }
                net.minecraft.world.phys.Vec3 cg = new net.minecraft.world.phys.Vec3(gx, g0 == null ? 80 : g0.getY(), gz);
                for (com.darkcraft.fauna.Jabali j : lvl.getEntitiesOfClass(com.darkcraft.fauna.Jabali.class,
                        new net.minecraft.world.phys.AABB(cg, cg).inflate(140, 120, 140))) {
                    puestos.add(j);
                    total++;
                    if (com.darkcraft.fauna.Poblador.bosque(lvl, j.blockPosition(), rng)) enBosque++;
                }
            }
            sb.append(" el bosquete de (").append(gx).append(",").append(gz).append(") es bosque: ").append(bosque).append(", jabalies ")
                    .append(pj).append(" (en el bosque ").append(enBosque).append(" de ").append(total).append(");");
            // el campo abierto de la prueba de la 11h
            int fx = 8003, fz = -4205;
            cargar(lvl, fx, fz, 3);
            net.minecraft.core.BlockPos f0 = com.darkcraft.fauna.Poblador.bajoLasCopas(lvl, fx, fz);
            int pc = 0, pac = 0;
            net.minecraft.world.phys.Vec3 cf = net.minecraft.world.phys.Vec3.atBottomCenterOf(f0);
            for (int i = 0; i < 40; i++) {
                pc += com.darkcraft.fauna.Poblador.jabalies(lvl, cf, rng);
                pac += com.darkcraft.fauna.Poblador.aguila(lvl, cf, rng) + com.darkcraft.fauna.Poblador.gaviotas(lvl, cf, rng);
            }
            puestos.addAll(lvl.getEntitiesOfClass(com.darkcraft.fauna.Jabali.class, new net.minecraft.world.phys.AABB(cf, cf).inflate(130, 120, 130)));
            sb.append(" los campos de (").append(fx).append(",").append(fz).append("): es bosque ")
                    .append(com.darkcraft.fauna.Poblador.bosque(lvl, f0, rng)).append(", jabalies ").append(pc).append(", aves ").append(pac)
                    .append(";");
        } finally {
            for (net.minecraft.world.entity.Entity e : puestos) e.discard();
            puestos.clear();
        }
        soltar(lvl, "fauna 12d (los campos)");
        try {
            // la ciudad alta (la plaza del arbol) y el castillo: ninguno
            int pciudad = 0;
            int[][] cs = {{10840, -3600}, {10800, -4180}};
            for (int[] c : cs) {
                cargar(lvl, c[0], c[1], 3);
                net.minecraft.world.phys.Vec3 v = new net.minecraft.world.phys.Vec3(c[0] + 0.5, lvl.getHeight(MB, c[0], c[1]), c[1] + 0.5);
                for (int i = 0; i < 30; i++)
                    pciudad += com.darkcraft.fauna.Poblador.gaviotas(lvl, v, rng) + com.darkcraft.fauna.Poblador.aguila(lvl, v, rng)
                            + com.darkcraft.fauna.Poblador.jabalies(lvl, v, rng);
                for (net.minecraft.world.entity.Entity e : lvl.getEntitiesOfClass(net.minecraft.world.entity.Mob.class,
                        new net.minecraft.world.phys.AABB(v, v).inflate(130, 200, 130)))
                    if (e instanceof com.darkcraft.fauna.Ave || e instanceof com.darkcraft.fauna.Jabali) puestos.add(e);
            }
            sb.append(" en la ciudad alta y el castillo: ").append(pciudad).append(" animales");
        } finally {
            for (net.minecraft.world.entity.Entity e : puestos) e.discard();
            com.darkcraft.fauna.Poblador.prueba = false;
        }
        log.println(sb);
    }

    /**
     * Un tick de un ser, a mano, como lo da el nivel ({@code ServerLevel.tickNonPassenger}: lo de antes, la cuenta de sus ticks y
     * el tick): sin la cuenta, el jabali apuntaba el golpe en el tick 0, igual que lo que recuerda la meta de responder al
     * empezar, y no respondia (builds 121 y 122).
     */
    private static void tic(net.minecraft.world.entity.Entity e) {
        e.setOldPosAndRot();
        e.tickCount++;
        e.tick();
    }

    /** El reloj del mundo, un tick mas (en la prueba el servidor no corre). */
    private static void avanzar(ServerLevel lvl) {
        ((net.minecraft.world.level.storage.ServerLevelData) lvl.getLevelData()).setGameTime(lvl.getGameTime() + 1);
    }

    /** Un ser nuevo con un numero que, sumado al tick del servidor, es par (asi piensa sus objetivos en cada tick a mano). */
    private static <T extends net.minecraft.world.entity.Entity> T par(ServerLevel lvl, net.minecraft.world.entity.EntityType<T> tipo) {
        T e = tipo.create(lvl);
        if ((lvl.getServer().getTickCount() + e.getId()) % 2 != 0) e = tipo.create(lvl);
        return e;
    }

    private static void muro11f(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.MuroRegion M = com.darkcraft.mapa.MuroRegion.get();
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        StringBuilder sb = new StringBuilder("Muro 11f: largo " + Math.round(M.largo()) + ", " + M.torres().length + " torres, "
                + M.puertas().length + " puertas;");
        // la puerta del Paramo
        double sg = M.puertas()[0];
        double[] g = M.punto(sg);
        int gx = (int) Math.floor(g[0]), gz = (int) Math.floor(g[1]), gY = M.sueloPuerta(0), Y = M.ya(sg);
        java.util.Map<String, Integer> cuenta = new java.util.TreeMap<>();
        int mc = 0;
        for (int cx = (gx >> 4) - 1; cx <= (gx >> 4) + 1; cx++)
            for (int cz = (gz >> 4) - 1; cz <= (gz >> 4) + 1; cz++) {
                net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(cx, cz);
                for (int x = 0; x < 16; x++)
                    for (int z = 0; z < 16; z++)
                        for (int y = gY - 6; y <= Y + 60; y++) {
                            q.set(cx * 16 + x, y, cz * 16 + z);
                            net.minecraft.world.level.block.state.BlockState st = ch.getBlockState(q);
                            if (st.isAir()) continue;
                            net.minecraft.resources.ResourceLocation id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock());
                            if (!id.getNamespace().equals("darkcraft")) {
                                if (st.getBlock() != net.minecraft.world.level.block.Blocks.WATER) mc++;
                                continue;
                            }
                            String k = id.getPath();
                            if (k.startsWith("carcava") || k.startsWith("sillar") || k.startsWith("losas_puerto") || k.startsWith("pizarra_azul")
                                    || k.equals("barrotes") || k.equals("estandarte_puerto") || k.equals("brasero") || k.equals("hiedra")
                                    || k.startsWith("adoquin_puerto") || k.equals("escalera_mano_roble") || k.equals("madera_negra"))
                                cuenta.merge(k, 1, Integer::sum);
                        }
            }
        int noAire = 0;
        for (int y = gY + 1; y <= gY + 15; y++) if (!lvl.getBlockState(q.set(gx, y, gz)).isAir()) noAire++;
        String suelo = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(lvl.getBlockState(q.set(gx, gY, gz)).getBlock()).getPath();
        sb.append(" la puerta del Paramo en ").append(gx).append(",").append(gz).append(" (suelo del paso ").append(gY).append(", adarve ")
                .append(Y).append("): el paso, ").append(noAire).append(" bloques que no son aire; su suelo, ").append(suelo).append("; ")
                .append(cuenta).append("; de Minecraft ").append(mc).append(";");
        // el adarve en un tramo (s 1500): las losas a su altura
        double[] a = M.punto(1500);
        int ya = M.ya(1500);
        String ad = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(
                lvl.getBlockState(q.set((int) Math.floor(a[0] - a[2]), ya, (int) Math.floor(a[1] - a[3]))).getBlock()).getPath();
        int alto = lvl.getChunk(q).getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE,
                q.getX() & 15, q.getZ() & 15);
        sb.append(" el adarve en s 1500: ").append(ad).append(" a ").append(ya).append(" (lo mas alto de la columna ").append(alto).append(");");
        // una torre: su escala y lo alto
        double[] w = M.torre(14);
        int escalas = 0;
        for (int dx = -12; dx <= 12; dx++)
            for (int dz = -12; dz <= 12; dz++)
                for (int y = (int) w[3] - 22; y <= (int) w[3]; y++)
                    if (lvl.getBlockState(q.set((int) Math.floor(w[0]) + dx, y, (int) Math.floor(w[1]) + dz)).getBlock()
                            == com.darkcraft.bloques.Bloques.de("escalera_mano_roble")) escalas++;
        sb.append(" la torre 14: escala de ").append(escalas).append(", lo alto a ").append((int) w[3]).append(";");
        // un tramo roto: lo mas alto de la muralla en medio, contra el adarve que tendria
        double[] r = M.punto(3874);
        int altoRoto = lvl.getChunk(q.set((int) Math.floor(r[0]), 0, (int) Math.floor(r[1]))).getHeight(
                net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, q.getX() & 15, q.getZ() & 15);
        sb.append(" el tramo roto (s 3874): lo mas alto ").append(altoRoto).append(" (el adarve, ").append(M.ya(3874)).append(");");
        // el rio: el agua bajo el arco y la reja anegada
        int agua = 0, reja = 0, sobre = 0;
        for (int dx = -14; dx <= 14; dx++)
            for (int dz = -14; dz <= 14; dz++)
                for (int y = 150; y <= 175; y++) {
                    net.minecraft.world.level.block.state.BlockState st = lvl.getBlockState(q.set(7000 + dx, y, -932 + dz));
                    if (st.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) {
                        agua++;
                        if (st.getBlock() instanceof net.minecraft.world.level.block.IronBarsBlock) reja++;
                        else if (M.cerca(7000 + dx + 0.5, -932 + dz + 0.5, 4)) sobre++;
                    }
                }
        sb.append(" el rio: agua ").append(agua).append(" (bajo la muralla ").append(sobre).append("), reja anegada ").append(reja);
        log.println(sb);
    }

    /**
     * El Yermo de Arena (parte 10h): en 5 x 5 chunks en medio del desierto, lo de arriba de cada columna (casi todo arena
     * dorada), lo alto de las dunas (de lo mas bajo a lo mas alto) y que no haya arboles ni plantas (ni bloques de Minecraft).
     */
    private static void yermo10h(ServerLevel lvl, PrintWriter log) {
        java.util.Map<String, Integer> arriba = new java.util.TreeMap<>();
        int bajo = Integer.MAX_VALUE, alto = Integer.MIN_VALUE, arboles = 0, plantas = 0, raros = 0, total = 0;
        int cx0 = -10000 >> 4, cz0 = -8200 >> 4;
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        for (int cx = cx0 - 2; cx <= cx0 + 2; cx++)
            for (int cz = cz0 - 2; cz <= cz0 + 2; cz++) {
                net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(cx, cz);
                for (int x = 0; x < 16; x++)
                    for (int z = 0; z < 16; z++) {
                        int y = ch.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, x, z);
                        q.set(cx * 16 + x, y, cz * 16 + z);
                        net.minecraft.world.level.block.state.BlockState st = ch.getBlockState(q);
                        String id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()).getPath();
                        arriba.merge(id, 1, Integer::sum);
                        total++;
                        bajo = Math.min(bajo, y);
                        alto = Math.max(alto, y);
                        if (id.contains("tronco") || id.contains("rama") || id.contains("hojas")) arboles++;
                        if (st.getBlock() instanceof com.darkcraft.bloques.Planta) plantas++;
                        if (!net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()).getNamespace().equals("darkcraft")) raros++;
                    }
            }
        final int n = total;
        StringBuilder sb = new StringBuilder("Yermo 10h: arriba (" + n + " columnas):");
        arriba.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(6)
                .forEach(e -> sb.append(' ').append(e.getKey()).append(' ').append(100 * e.getValue() / n).append('%'));
        sb.append("; dunas de ").append(bajo).append(" a ").append(alto).append("; arboles ").append(arboles).append(", plantas ")
                .append(plantas).append(", de Minecraft ").append(raros);
        log.println(sb);
        // los huesos gigantes (parte 10i): los bloques de hueso de los chunks de cada esqueleto (el centro y los de alrededor)
        StringBuilder sh = new StringBuilder("Yermo 10i: huesos");
        net.minecraft.world.level.block.Block hueso = com.darkcraft.bloques.Bloques.de("hueso");
        for (double[] h : com.darkcraft.mapa.Huesos.get().sitios()) {
            int nh = 0;
            int hx = (int) Math.floor(h[0]) >> 4, hz = (int) Math.floor(h[1]) >> 4;
            for (int cx = hx - 1; cx <= hx + 1; cx++)
                for (int cz = hz - 1; cz <= hz + 1; cz++) {
                    net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(cx, cz);
                    for (int x = 0; x < 16; x++)
                        for (int z = 0; z < 16; z++)
                            for (int y = (int) h[2] - 70; y <= (int) h[2] + 2; y++) {
                                q.set(cx * 16 + x, y, cz * 16 + z);
                                if (ch.getBlockState(q).is(hueso)) nh++;
                            }
                }
            sh.append(' ').append((int) h[0]).append(',').append((int) h[1]).append('=').append(nh);
        }
        // el oasis: el agua y las palmeras
        int agua = 0, troncos = 0, hojas = 0, datiles = 0;
        int ox = com.darkcraft.mapa.Terreno.OASIS_X >> 4, oz = com.darkcraft.mapa.Terreno.OASIS_Z >> 4;
        net.minecraft.world.level.block.Block tp = com.darkcraft.bloques.Bloques.de("tronco_palmera"),
                hp = com.darkcraft.bloques.Bloques.de("hojas_palmera"), dt = com.darkcraft.bloques.Bloques.de("datiles");
        int nivel = com.darkcraft.mapa.Terreno.get().nivelOasis();
        for (int cx = ox - 4; cx <= ox + 4; cx++)
            for (int cz = oz - 4; cz <= oz + 4; cz++) {
                net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(cx, cz);
                for (int x = 0; x < 16; x++)
                    for (int z = 0; z < 16; z++) {
                        q.set(cx * 16 + x, nivel, cz * 16 + z);
                        if (ch.getBlockState(q).is(net.minecraft.world.level.block.Blocks.WATER)) agua++;
                        for (int y = nivel - 2; y <= nivel + 45; y++) {
                            q.set(cx * 16 + x, y, cz * 16 + z);
                            net.minecraft.world.level.block.state.BlockState st = ch.getBlockState(q);
                            if (st.is(tp)) troncos++;
                            else if (st.is(hp)) hojas++;
                            else if (st.is(dt)) datiles++;
                        }
                    }
            }
        sh.append("; oasis (nivel ").append(nivel).append("): agua ").append(agua).append(", palmeras: tronco ").append(troncos)
                .append(", hojas ").append(hojas).append(", datiles ").append(datiles);
        log.println(sh);
    }

    /**
     * La Grieta de Nevermar (parte 10g): en la columna del eje donde llega el camino (y en otras dos), el hueco del mundo de
     * verdad comparado con lo que dice el terreno, el suelo, que no haya agua ni nada de Minecraft y lo que tarda un chunk.
     */
    private static void grieta10g(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.Grieta G = com.darkcraft.mapa.Grieta.get();
        com.darkcraft.mapa.Terreno T = com.darkcraft.mapa.Terreno.get();
        StringBuilder sb = new StringBuilder("Grieta 10g: largo " + Math.round(G.largo()) + ";");
        int distintos = 0, agua = 0, raros = 0;
        for (double f : new double[]{0.25, 0.5, 0.71}) {
            double[] e = G.eje(G.largo() * f);
            int x = (int) Math.floor(e[0]), z = (int) Math.floor(e[1]);
            long t0 = System.nanoTime();
            net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(x >> 4, z >> 4);
            long ms = (System.nanoTime() - t0) / 1_000_000;
            com.darkcraft.mapa.Terreno.Columna c = T.columna(x, z);
            net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
            int aire = 0, suelo = Integer.MIN_VALUE;
            for (int y = (int) e[2] + 40; y >= -64; y--) {
                q.set(x, y, z);
                net.minecraft.world.level.block.state.BlockState st = ch.getBlockState(q);
                boolean esAire = st.isAir() || st.getBlock() == com.darkcraft.bloques.Bloques.de("carambanos");
                if (st.is(net.minecraft.world.level.block.Blocks.WATER)) agua++;
                else if (!st.isAir() && !net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()).getNamespace()
                        .equals("darkcraft")) raros++;
                if (esAire) aire++;
                else if (suelo == Integer.MIN_VALUE && y < c.gRef - 100) suelo = y;
                int m = T.en(c, y);
                boolean aireT = m == com.darkcraft.mapa.Terreno.AIRE || m == com.darkcraft.mapa.Terreno.CARAMBANO;
                if (aireT != esAire) distintos++;
            }
            sb.append(" en ").append(x).append(",").append(z).append(" (borde ").append(Math.round(e[2])).append("): hueco ")
                    .append(aire).append(", lo primero macizo de abajo ").append(suelo == Integer.MIN_VALUE ? "-" : String.valueOf(suelo))
                    .append(", chunk en ").append(ms).append(" ms;");
        }
        sb.append(" distinto del terreno ").append(distintos).append(", agua ").append(agua).append(", de Minecraft ").append(raros);
        log.println(sb);
    }

    /**
     * Las Simas de Umbria (parte 9f): una sala de las cuevas (el hueco que dice {@code Simas} y lo que hay de verdad en el
     * mundo: aire, agua, lo que reluce del techo y del suelo) y las simas (su fondo, abierto al cielo).
     */
    private static void simas9f(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.Simas S = com.darkcraft.mapa.Simas.get();
        com.darkcraft.mapa.Simas.Hueco h = new com.darkcraft.mapa.Simas.Hueco();
        // una sala alta cerca de la primera sima
        int[] p0 = com.darkcraft.mapa.DatosContinente.SIMAS_POZOS[0];
        int sx = 0, sz = 0, mejor = 0;
        for (int dx = -300; dx <= 300; dx += 12)
            for (int dz = -300; dz <= 300; dz += 12) {
                S.hueco(p0[0] + dx, p0[1] + dz, 100, h);
                if (h.hay() && !h.pozo && h.techo - h.suelo > mejor) {
                    mejor = h.techo - h.suelo;
                    sx = p0[0] + dx;
                    sz = p0[1] + dz;
                }
            }
        StringBuilder sb = new StringBuilder("Simas 9f: ");
        if (mejor == 0) sb.append("ninguna sala cerca de la sima 0; ");
        else {
            com.darkcraft.mapa.Terreno.Columna c = com.darkcraft.mapa.Terreno.get().columna(sx, sz);
            int aire = 0, agua = 0, luz = 0, raros = 0, total = 0;
            for (int cx = (sx >> 4) - 1; cx <= (sx >> 4) + 1; cx++)
                for (int cz = (sz >> 4) - 1; cz <= (sz >> 4) + 1; cz++) {
                    net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(cx, cz);
                    net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
                    for (int x = 0; x < 16; x++)
                        for (int z = 0; z < 16; z++)
                            for (int y = -60; y <= 30; y++) {
                                q.set(cx * 16 + x, y, cz * 16 + z);
                                net.minecraft.world.level.block.state.BlockState st = ch.getBlockState(q);
                                total++;
                                if (st.isAir()) aire++;
                                else if (st.is(net.minecraft.world.level.block.Blocks.WATER)) agua++;
                                else {
                                    if (st.getLightEmission() > 0) luz++;
                                    if (!net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()).getNamespace().equals("darkcraft")) raros++;
                                }
                            }
                }
            sb.append("sala en ").append(sx).append(",").append(sz).append(" de ").append(c.cuevaSuelo).append(" a ")
                    .append(c.cuevaTecho).append(" (alto ").append(mejor).append("); en sus 3 x 3 chunks de -60 a 30: aire ")
                    .append(100 * aire / total).append("%, agua ").append(agua).append(", relucen ").append(luz)
                    .append(", de Minecraft ").append(raros).append("; ");
        }
        // las simas: el fondo de cada una (lo mas alto de la columna del centro)
        sb.append("simas (fondo / alrededor):");
        for (int[] p : com.darkcraft.mapa.DatosContinente.SIMAS_POZOS) {
            // (con el chunk cargado: si no, el juego da el fondo del mundo)
            int fondo = lvl.getChunk(p[0] >> 4, p[1] >> 4)
                    .getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, p[0], p[1]);
            int fuera = lvl.getChunk((p[0] + p[2] * 2) >> 4, p[1] >> 4)
                    .getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, p[0] + p[2] * 2, p[1]);
            sb.append(" ").append(fondo).append("/").append(fuera);
        }
        if (mejor > 0) {
            com.darkcraft.mapa.Terreno.Columna c = com.darkcraft.mapa.Terreno.get().columna(sx, sz);
            int ym = (c.cuevaSuelo + Math.min(c.cuevaTecho, 30)) / 2;
            sb.append("; bioma en medio de la sala (a ").append(ym).append("): ").append(lvl.getBiome(new net.minecraft.core.BlockPos(sx, ym, sz))
                    .unwrapKey().map(k -> k.location().toString()).orElse("?"));
        }
        log.println(sb);
    }

    /**
     * El tiempo de cada region (parte 9g): lo que hace el tiempo en cada sitio (lluvia, nieve o nada: la temperatura de cada
     * bioma sale de su linea de las nieves) y los rayos de las tormentas secas (en el Yermo si; en los Prados y en la Ciudad
     * Portuaria no).
     */
    /**
     * (parte 12e) La llovizna de la Ciudad Portuaria: con su hora propia (Tormentas.llovizna), en 400 ratos de 8 minutos, lo que
     * llovizna (tiene que ser cerca de la mitad), la fuerza media, los tramos seguidos mas largos con y sin llovizna y que cambia
     * despacio (lo mas que cambia de un tick al siguiente); y el bioma del puerto, sin la lluvia del juego.
     */
    private static void tiempo12e(ServerLevel lvl, PrintWriter log) {
        StringBuilder sb = new StringBuilder("Tiempo 12e:");
        long total = 0, con = 0, tramo = 0, maxCon = 0, maxSin = 0;
        double suma = 0, salto = 0, antes = com.darkcraft.mapa.Tormentas.llovizna(0);
        boolean llovia = antes > 0;
        for (long t = 0; t < 400L * com.darkcraft.mapa.Tormentas.RATO; t += 20) {
            float f = com.darkcraft.mapa.Tormentas.llovizna(t);
            total++;
            boolean llueve = f > 0;
            if (llueve) {
                con++;
                suma += f;
            }
            if (llueve == llovia) tramo += 20;
            else {
                if (llovia) maxCon = Math.max(maxCon, tramo);
                else maxSin = Math.max(maxSin, tramo);
                tramo = 20;
                llovia = llueve;
            }
            salto = Math.max(salto, Math.abs(f - antes) / 20.0);
            antes = f;
        }
        sb.append(String.format(java.util.Locale.ROOT, " llovizna el %.0f %% del rato (fuerza media %.2f), lo mas largo seguido: con %.0f "
                + "min y sin %.0f min, lo mas que cambia en un tick %.4f;", 100.0 * con / total, con > 0 ? suma / con : 0, maxCon / 1200.0,
                maxSin / 1200.0, salto));
        net.minecraft.core.BlockPos p = new net.minecraft.core.BlockPos(11150, 70, -3700);
        lvl.getChunk(p);
        net.minecraft.world.level.biome.Biome b = lvl.getBiome(p).value();
        sb.append(" el bioma del puerto: ").append(lvl.getBiome(p).unwrapKey().map(k -> k.location().toString()).orElse("?"))
                .append(", lluvia del juego ").append(b.hasPrecipitation()).append(String.format(java.util.Locale.ROOT, ", cielo %06x, niebla %06x",
                        b.getSkyColor(), b.getFogColor()));
        log.println(sb);
    }

    /**
     * Los cielos de cada region (parte 12f): que cada region tenga el suyo, que las mezclas no den nada roto (ni NaN ni un cielo
     * a 0; sin nada alrededor, la tormenta), la hora de la mezcla de dos (por el camino corto) y, en el mundo, el bioma y su
     * cielo en unos sitios (la region que sale y su hora).
     */
    private static void cielos12f(ServerLevel lvl, PrintWriter log) {
        StringBuilder sb = new StringBuilder("Cielos 12f:");
        java.util.List<String> ids = new java.util.ArrayList<>();
        for (com.darkcraft.mapa.DatosContinente.Region r : com.darkcraft.mapa.DatosContinente.REGIONES) ids.add(r.id());
        ids.add("mar");
        ids.add("dientes");
        int conocidas = 0, rotas = 0;
        StringBuilder sin = new StringBuilder();
        float[] o = new float[48], h = new float[2];
        for (String id : ids) {
            if (com.darkcraft.client.mapa.CielosRegion.conocida(id)) conocidas++;
            else sin.append(' ').append(id);
            com.darkcraft.client.mapa.CielosRegion.mezclar(java.util.Map.of(id, 1F), o);
            boolean mal = o[47] != 1 || !(o[3] > 0.2F) || !(o[23] > 0.5F);
            for (float v : o) if (Float.isNaN(v) || Float.isInfinite(v)) mal = true;
            if (mal) rotas++;
        }
        sb.append(String.format(java.util.Locale.ROOT, " %d de %d regiones con su cielo%s, rotas %d;", conocidas, ids.size(),
                sin.length() > 0 ? " (sin el suyo:" + sin + ")" : "", rotas));
        com.darkcraft.client.mapa.CielosRegion.mezclar(java.util.Map.of(), o);
        sb.append(String.format(java.util.Locale.ROOT, " sin nada alrededor: sol %.2f, cubierto %.2f;", o[3], o[38]));
        java.util.Map<String, Float> dos = java.util.Map.of("prados", 0.5F, "hondaraiz", 0.5F);
        com.darkcraft.client.mapa.CielosRegion.hora(dos, h);
        sb.append(String.format(java.util.Locale.ROOT, " la hora de los Prados (%.3f) y Hondaraiz (%.3f) a medias: %.3f (peso %.2f);",
                com.darkcraft.client.mapa.CielosRegion.horaDe("prados"), com.darkcraft.client.mapa.CielosRegion.horaDe("hondaraiz"), h[0], h[1]));
        com.darkcraft.client.mapa.CielosRegion.hora(java.util.Map.of("corazon", 1F), h);
        sb.append(String.format(java.util.Locale.ROOT, " la del Corazon: %s (peso %.2f);", Float.isNaN(h[0]) ? "la del reloj" : String.format(
                java.util.Locale.ROOT, "%.3f", h[0]), h[1]));
        int[][] sitios = {{-6500, 6300}, {300, 9500}, {-4700, 2300}, {-7200, 60}, {-8610, -4300}, {-9400, 3000}, {-1800, -2000},
                {-3500, -4000}, {-1200, -5600}, {1500, 5000}, {6600, 1800}, {3800, -1400}, {7700, -8120}, {-1500, 11800}};
        sb.append(" en el mundo:");
        for (int[] q : sitios) {
            int y = Math.max(64, com.darkcraft.mapa.Terreno.cima(com.darkcraft.mapa.Terreno.get().columna(q[0], q[1])) + 2);
            net.minecraft.core.BlockPos p = new net.minecraft.core.BlockPos(q[0], y, q[1]);
            String b = lvl.getBiome(p).unwrapKey().map(k -> k.location().getPath()).orElse("?");
            // (lo de AireRegiones.deRegion, que es del cliente)
            String reg = switch (b) {
                case "pantano_sangre" -> "paramo";
                case "cascada" -> "cienaga";
                case "bahia", "altamar", "cascada_puerto" -> "puerto";
                default -> b;
            };
            float hr = com.darkcraft.client.mapa.CielosRegion.horaDe(reg);
            sb.append(' ').append(reg).append(com.darkcraft.client.mapa.CielosRegion.conocida(reg) ? "" : "(?)")
                    .append(Float.isNaN(hr) ? "/reloj" : String.format(java.util.Locale.ROOT, "/%.3f", hr));
        }
        net.minecraft.world.level.biome.Biome pr = lvl.getBiome(new net.minecraft.core.BlockPos(-6500, 90, 6300)).value();
        sb.append(String.format(java.util.Locale.ROOT, "; el bioma de los Prados: cielo %06x, niebla %06x", pr.getSkyColor(), pr.getFogColor()));
        log.println(sb);
    }

    private static void tiempo9g(ServerLevel lvl, PrintWriter log) {
        Object[][] sitios = {
                {"prados", -4200, 5000, 120, "RAIN"}, {"altiplano", -1400, -2600, 450, "RAIN"},
                {"lithar", -3900, -4400, 480, "RAIN"}, {"ferrogris", -1000, -6000, 700, "RAIN"},
                {"cumbres", 2600, -7400, 900, "RAIN"}, {"cumbres", 3440, -6960, 1450, "SNOW"},
                {"escarcha", 8220, -9220, 290, "SNOW"}, {"corazon", 600, -1800, 560, "NONE"},
                {"fragua", -6060, -8260, 900, "NONE"}, {"yermo", -9380, -7820, 130, "NONE"},
                {"puerto", 7620, -3580, 115, "NONE"}, {"paramo", 6560, 1800, 130, "NONE"},
        };
        StringBuilder sb = new StringBuilder("Tiempo 9g:");
        int mal = 0;
        for (Object[] s : sitios) {
            net.minecraft.core.BlockPos p = new net.minecraft.core.BlockPos((int) s[1], (int) s[3], (int) s[2]);
            net.minecraft.core.Holder<net.minecraft.world.level.biome.Biome> b = lvl.getBiome(p);
            String bioma = b.unwrapKey().map(k -> k.location().getPath()).orElse("?");
            String pr = b.value().getPrecipitationAt(p).name();
            boolean bien = pr.equals(s[4]) && bioma.equals(s[0]);
            if (!bien) mal++;
            sb.append(" ").append(s[0]).append("@").append(s[3]).append("=").append(pr).append(bien ? "" : " (MAL: " + bioma + ")");
        }
        // (parte 10o: las tormentas secas, solo en el Yermo de Arena: en la Ciudad Portuaria nunca llueve ni hay tormentas)
        lvl.getChunk(-9380 >> 4, -7820 >> 4);
        lvl.getChunk(-4200 >> 4, 5000 >> 4);
        lvl.getChunk(7620 >> 4, -3580 >> 4);
        boolean enYermo = com.darkcraft.mapa.Tormentas.rayo(lvl, -9380, -7820);
        boolean enPrados = com.darkcraft.mapa.Tormentas.rayo(lvl, -4200, 5000);
        boolean enPuerto = com.darkcraft.mapa.Tormentas.rayo(lvl, 7620, -3580);
        if (!enYermo || enPrados || enPuerto) mal++;
        sb.append("; rayo seco en el Yermo ").append(enYermo ? "si" : "NO").append(", en los Prados ")
                .append(enPrados ? "SI (mal)" : "no").append(", en la Ciudad Portuaria ").append(enPuerto ? "SI (mal)" : "no")
                .append("; mal ").append(mal);
        log.println(sb);
    }

    /**
     * Las plantas que se tumban al pasar (parte 9j, respuesta 25): una hierba alta junto a la aparicion; un soporte de
     * armadura (un ser vivo) entra en ella: se tiene que tumbar.
     */
    private static void plantas9j(ServerLevel lvl, PrintWriter log) {
        net.minecraft.core.BlockPos s = lvl.getSharedSpawnPos();
        int x = s.getX() + 3, z = s.getZ();
        lvl.getChunk(x >> 4, z >> 4);
        int y = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        net.minecraft.core.BlockPos p = new net.minecraft.core.BlockPos(x, y, z);
        net.minecraft.world.level.block.state.BlockState antes = lvl.getBlockState(p), debajo = lvl.getBlockState(p.below());
        lvl.setBlock(p.below(), com.darkcraft.bloques.Bloques.de("hierba_verde").defaultBlockState(), 2);
        lvl.setBlock(p, com.darkcraft.bloques.Bloques.de("hierba_alta_verde").defaultBlockState(), 2);
        net.minecraft.world.entity.decoration.ArmorStand e = net.minecraft.world.entity.EntityType.ARMOR_STAND.create(lvl);
        String r;
        if (e == null) r = "sin soporte de armadura";
        else {
            e.moveTo(x + 0.5, y, z + 0.5);
            boolean antesDe = lvl.getBlockState(p).getValue(com.darkcraft.bloques.Planta.PISADA);
            lvl.getBlockState(p).entityInside(lvl, p, e);
            boolean despues = lvl.getBlockState(p).getValue(com.darkcraft.bloques.Planta.PISADA);
            r = "hierba alta: de pie " + (!antesDe ? "si" : "NO") + ", al pasar se tumba " + (despues ? "si" : "NO");
        }
        lvl.setBlock(p, antes, 2);
        lvl.setBlock(p.below(), debajo, 2);
        log.println("Plantas 9j: " + r);
    }

    /**
     * La cienaga con charcos de agua de verdad (parte 10c; antes, 9k, el suelo encharcado con su lamina): en 10 x 10 chunks de
     * la cienaga, cuantos charcos hay (y que en el mundo esten: agua a la altura del mar), que no se salgan (cada columna de
     * al lado de un charco tiene, a la altura del agua, agua o un bloque entero), que no quede suelo encharcado ni agua quieta
     * tierra adentro fuera de los charcos (el rio y la marisma de la costa si) y cuantos troncos hay por chunk (muy pocos); y
     * el bloque encharcado, que sigue en el mod (entero, que no frena, con su sonido de chapoteo). Despues, los troncos por
     * chunk de los bosques (bastantes menos que antes).
     */
    private static void cienaga9k(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.Terreno T = com.darkcraft.mapa.Terreno.get();
        int total = 0, charco = 0, enMundo = 0, encharcado = 0, agua = 0, quieta = 0, plantas = 0, fugas = 0, troncosC = 0;
        int nivel = com.darkcraft.mapa.Terreno.MAR - 1;
        com.darkcraft.mapa.Terreno.Columna[] buf = new com.darkcraft.mapa.Terreno.Columna[256];
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        int cx0 = 7200 >> 4, cz0 = 6600 >> 4, lado = 10;
        for (int cx = cx0; cx < cx0 + lado; cx++)
            for (int cz = cz0; cz < cz0 + lado; cz++) {
                net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(cx, cz);
                T.chunk(cx, cz, buf);
                for (int k = 0; k < 256; k++) {
                    com.darkcraft.mapa.Terreno.Columna c = buf[k];
                    int x = cx * 16 + (k & 15), z = cz * 16 + (k >> 4);
                    if (!com.darkcraft.mapa.DatosContinente.REGIONES[c.region].id().equals("cienaga")) continue;
                    total++;
                    q.set(x, c.yTop, z);
                    if (ch.getBlockState(q).getBlock() instanceof com.darkcraft.bloques.Encharcado) encharcado++;
                    q.setY(c.yTop + 1);
                    net.minecraft.world.level.block.state.BlockState encima = ch.getBlockState(q);
                    if (encima.is(net.minecraft.tags.BlockTags.LOGS) && !(encima.getBlock() instanceof com.darkcraft.bloques.Rama))
                        troncosC++;
                    if (c.charco) {
                        charco++;
                        q.setY(nivel);
                        if (lvl.getFluidState(q).is(net.minecraft.tags.FluidTags.WATER)) enMundo++;
                        // las cuatro de al lado, a la altura del agua: agua o un bloque entero (si no, el agua se saldria)
                        int[][] lados = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
                        for (int[] d : lados) {
                            q.set(x + d[0], nivel, z + d[1]);
                            net.minecraft.world.level.block.state.BlockState v = lvl.getBlockState(q);
                            if (!v.getFluidState().is(net.minecraft.tags.FluidTags.WATER) && !v.isCollisionShapeFullBlock(lvl, q)) fugas++;
                        }
                    } else if (encima.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) {
                        agua++;
                        if (!c.cauce && c.nivelAgua0 == com.darkcraft.mapa.Terreno.MAR && c.costa > 40) quieta++;
                    } else if (encima.getBlock() instanceof com.darkcraft.bloques.Planta) plantas++;
                }
            }
        net.minecraft.world.level.block.state.BlockState st = com.darkcraft.bloques.Bloques.de("lodo_encharcado").defaultBlockState();
        boolean lleno = st.isCollisionShapeFullBlock(lvl, net.minecraft.core.BlockPos.ZERO);
        String paso = net.minecraft.core.registries.BuiltInRegistries.SOUND_EVENT.getKey(st.getSoundType().getStepSound()).getPath();
        log.println("Cienaga 10c: " + total + " columnas de la cienaga en " + lado + " x " + lado + " chunks; charcos "
                + String.format(java.util.Locale.ROOT, "%.1f", 100.0 * charco / Math.max(1, total)) + "% (" + charco
                + " columnas, con agua en el mundo " + enMundo + "; fugas " + fugas + ", tiene que ser 0); suelo encharcado "
                + encharcado + " (tiene que ser 0); otra agua " + agua + " (quieta tierra adentro: " + quieta
                + ", tiene que ser 0); con plantas " + plantas + "; troncos por chunk "
                + String.format(java.util.Locale.ROOT, "%.2f", troncosC / (double) (lado * lado))
                + " (muy pocos); el bloque encharcado: entero " + (lleno ? "si" : "NO") + ", frena "
                + (st.getBlock().getSpeedFactor() < 1 ? "SI" : "no") + ", pasos '" + paso + "'");
        // los arboles: los troncos que salen del suelo (un tronco con algo que no es tronco debajo), por chunk
        StringBuilder sb = new StringBuilder("Bosques 10c (columnas de tronco a ras de suelo por chunk, en 6 x 6 chunks):");
        Object[][] bosques = {{"hondaraiz", 200, 9400}, {"vael", 3700, -1500}, {"prados", -4200, 5000}, {"sauceluto", -8900, -4600},
                {"altiplano", -1400, -2600}};
        for (Object[] b : bosques) {
            int x0 = (Integer) b[1], z0 = (Integer) b[2], troncos = 0, chunks = 0;
            for (int cx = (x0 >> 4); cx < (x0 >> 4) + 6; cx++)
                for (int cz = (z0 >> 4); cz < (z0 >> 4) + 6; cz++) {
                    net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk(cx, cz);
                    T.chunk(cx, cz, buf);
                    chunks++;
                    for (int k = 0; k < 256; k++) {
                        q.set(cx * 16 + (k & 15), buf[k].yTop + 1, cz * 16 + (k >> 4));
                        net.minecraft.world.level.block.state.BlockState t = ch.getBlockState(q);
                        if (t.is(net.minecraft.tags.BlockTags.LOGS) && !(t.getBlock() instanceof com.darkcraft.bloques.Rama)) troncos++;
                    }
                }
            sb.append(" ").append(b[0]).append(" ").append(String.format(java.util.Locale.ROOT, "%.1f", troncos / (double) chunks));
        }
        sb.append(" (los troncos de 2 x 2 cuentan 4 y los gigantes, todo lo ancho de su tronco)");
        log.println(sb);
    }

    /**
     * La Cienaga de Morvos amurallada (parte 10n): los pilares en el mundo (lo alto, macizos y del alto que toca), el muro (lo
     * alto que llega en ocho direcciones desde el centro de la cienaga), las cascadas (el agua que cae, nivel 8; arriba, la
     * fuente; el agujero de la pared; la poza y que el agua no se salga) y los tuneles (el hueco, el suelo y el techo).
     */
    private static void cienaga10n(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.Terreno T = com.darkcraft.mapa.Terreno.get();
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        // los pilares
        int bien = 0, minAlto = 9999, maxAlto = 0;
        for (double[] p : com.darkcraft.mapa.Morvos.PILARES) {
            int x = (int) Math.floor(p[0]), z = (int) Math.floor(p[1]);
            lvl.getChunk(x >> 4, z >> 4);
            com.darkcraft.mapa.Terreno.Columna c = T.columna(x, z);
            int alto = c.yTop + 1 - (int) Math.round(p[4]);
            minAlto = Math.min(minAlto, alto);
            maxAlto = Math.max(maxAlto, alto);
            boolean lleno = lvl.getBlockState(q.set(x, c.yTop, z)).isCollisionShapeFullBlock(lvl, q)
                    && lvl.getBlockState(q.set(x, c.yTop - 40, z)).isCollisionShapeFullBlock(lvl, q)
                    && lvl.getBlockState(q.set(x, (int) p[4] + 5, z)).isCollisionShapeFullBlock(lvl, q);
            if (lleno && c.morvos == 2 && Math.abs(alto - p[3]) < 12) bien++;
        }
        // el muro: lo mas alto en cada una de ocho rayas desde el centro de la cienaga
        int minMuro = 9999, maxMuro = 0;
        for (int k = 0; k < 8; k++) {
            double a = k * Math.PI / 4;
            int mejor = 0;
            for (double d = 600; d < 4200; d += 8) {
                double x = 7400 + Math.cos(a) * d, z = 6800 + Math.sin(a) * d;
                com.darkcraft.mapa.Terreno.Columna c = T.columna((int) x, (int) z);
                if (c.morvos == 1) mejor = Math.max(mejor, c.yTop + 1 - com.darkcraft.mapa.Terreno.MAR);
            }
            minMuro = Math.min(minMuro, mejor);
            maxMuro = Math.max(maxMuro, mejor);
        }
        // las cascadas
        int conAgua = 0, cae = 0, fuentes = 0, pozas = 0, fugas = 0;
        int[][] lados = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        for (int[] cd : com.darkcraft.mapa.Morvos.CASCADAS) {
            int x = cd[0], z = cd[1];
            lvl.getChunk(x >> 4, z >> 4);
            lvl.getChunk((x + cd[2]) >> 4, (z + cd[3]) >> 4);
            int pie = cd[5] == com.darkcraft.mapa.Morvos.SIN_POZA ? com.darkcraft.mapa.Terreno.MAR : cd[5] + 1;
            net.minecraft.world.level.block.state.BlockState medio = lvl.getBlockState(q.set(x, (pie + cd[4]) / 2, z));
            if (medio.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) conAgua++;
            if (medio.hasProperty(net.minecraft.world.level.block.LiquidBlock.LEVEL)
                    && medio.getValue(net.minecraft.world.level.block.LiquidBlock.LEVEL) == 8) cae++;
            if (lvl.getFluidState(q.set(x + cd[2], cd[4], z + cd[3])).isSource()
                    && lvl.getFluidState(q.set(x, cd[4], z)).isSource()) fuentes++;
            if (cd[5] == com.darkcraft.mapa.Morvos.SIN_POZA) continue;
            boolean llena = true;
            for (int a = -5; a <= 5; a++)
                for (int b = -5; b <= 5; b++) {
                    double r = Math.hypot(a, b);
                    if (r >= com.darkcraft.mapa.Morvos.RADIO_POZA) continue;
                    q.set(x + a, cd[5], z + b);
                    if (!lvl.getFluidState(q).is(net.minecraft.tags.FluidTags.WATER)) {
                        if (!lvl.getBlockState(q).isCollisionShapeFullBlock(lvl, q)) llena = false;
                        continue;
                    }
                    for (int[] d : lados) {
                        q.set(x + a + d[0], cd[5], z + b + d[1]);
                        net.minecraft.world.level.block.state.BlockState v = lvl.getBlockState(q);
                        if (!v.getFluidState().is(net.minecraft.tags.FluidTags.WATER) && !v.isCollisionShapeFullBlock(lvl, q)) fugas++;
                    }
                }
            if (llena) pozas++;
        }
        // los tuneles: a mitad de camino, en el eje
        int tuneles = 0;
        StringBuilder tt = new StringBuilder();
        for (int it = 0; it < com.darkcraft.mapa.Morvos.TUNELES.length; it++) {
            double[] ej = com.darkcraft.mapa.Morvos.ejeTunel(it, 0.5);
            int x = (int) Math.floor(ej[0]), z = (int) Math.floor(ej[1]);
            lvl.getChunk(x >> 4, z >> 4);
            com.darkcraft.mapa.Terreno.Columna c = T.columna(x, z);
            if (c.tunelSuelo == com.darkcraft.mapa.Simas.SIN) {
                tt.append(" sin tunel en ").append(x).append(",").append(z);
                continue;
            }
            boolean hueco = true;
            for (int y = c.tunelSuelo + 1; y <= c.tunelSuelo + 4; y++) if (!lvl.getBlockState(q.set(x, y, z)).isAir()) hueco = false;
            boolean suelo = lvl.getBlockState(q.set(x, c.tunelSuelo, z)).isCollisionShapeFullBlock(lvl, q);
            boolean techo = lvl.getBlockState(q.set(x, c.tunelTecho, z)).isCollisionShapeFullBlock(lvl, q);
            if (hueco && suelo && techo) tuneles++;
            tt.append(" ").append(c.tunelSuelo).append("-").append(c.tunelTecho).append(" bajo ").append(c.yTop + 1);
        }
        log.println("Cienaga 10n: pilares " + bien + "/" + com.darkcraft.mapa.Morvos.PILARES.length + " bien (de " + minAlto + " a "
                + maxAlto + " de alto); el muro, de " + minMuro + " a " + maxMuro + " sobre el mar (lo mas alto en 8 direcciones); cascadas "
                + conAgua + "/" + com.darkcraft.mapa.Morvos.CASCADAS.length + " con agua (que cae: " + cae + ", fuentes: " + fuentes
                + ", pozas llenas: " + pozas + ", fugas " + fugas + ", tiene que ser 0); tuneles " + tuneles + "/"
                + com.darkcraft.mapa.Morvos.TUNELES.length + " con hueco, suelo y techo (" + tt.toString().trim() + ")");
    }

    /**
     * La Ciudad Portuaria (parte 10o): el terreno de la ciudad (la tira del puerto y las gradas llanas, a su altura; lo alto, el
     * cerro del castillo y los acantilados), las cascadas (el agua que cae, las fuentes, las pozas llenas y sin fugas), la del
     * Rio de Hiel (el agua de arriba, la que cae y el canal), los biomas del mar de delante y que no haya bloques de Minecraft.
     */
    /** Si alguna obra pone algo (que no sea aire) por encima de y en la columna (x, z). */
    private static boolean obraEncima(int x, int z, int y) {
        int[] t = new int[2 * 4096];
        for (com.darkcraft.mapa.ObrasDatos.Obra o : com.darkcraft.mapa.ObrasDatos.todas()) {
            if (!o.dentro(x, z)) continue;
            int n = o.tramos(x, z, t);
            int yy = o.y0;
            for (int k = 0; k < n; k++) {
                if (t[2 * k + 1] > 1 && yy + t[2 * k] - 1 > y) return true;
                yy += t[2 * k];
            }
        }
        return false;
    }

    /**
     * El puerto (parte 10p): la obra en el mundo igual que en su fichero (en 160 columnas al azar donde pone algo, bloque a
     * bloque), lo que pone (el faro con su fuego, los pantalanes, los norays y las farolas) y que no haya bloques de Minecraft
     * en unos chunks del muelle.
     */
    /**
     * La obra en el mundo igual que en su fichero: en {@code nChunks} chunks al azar con algo de la obra (todas sus columnas),
     * bloque a bloque (el bloque, sin el estado). En pocos chunks: cada chunk suelto que se genera carga unos 25 a su
     * alrededor, y con 160 columnas al azar el servidor se quedaba sin memoria al guardar (build 92). Devuelve {columnas,
     * bloques, iguales, chunks} y apunta en sb lo que ha visto (y el primero distinto).
     */
    private static int[] obraEnMundo(ServerLevel lvl, com.darkcraft.mapa.ObrasDatos.Obra o, int nChunks, long semilla, StringBuilder sb) {
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        java.util.Random r = new java.util.Random(semilla);
        int[] t = new int[2 * 4096];
        int columnas = 0, bloques = 0, iguales = 0, intentos = 0;
        String primero = "";
        java.util.List<long[]> chunks = new java.util.ArrayList<>();
        while (chunks.size() < nChunks && intentos < 40000) {
            intentos++;
            int x = o.x0 + r.nextInt(o.sx), z = o.z0 + r.nextInt(o.sz);
            int n = o.tramos(x, z, t);
            boolean algo = false;
            for (int k = 0; k < n; k++) if (t[2 * k + 1] > 1) algo = true;
            boolean ya = false;
            for (long[] c : chunks) if (c[0] == x >> 4 && c[1] == z >> 4) ya = true;
            if (algo && !ya) chunks.add(new long[]{x >> 4, z >> 4});
        }
        for (long[] c : chunks)
            for (int lx = 0; lx < 16; lx++)
                for (int lz = 0; lz < 16; lz++) {
                    int x = (int) c[0] * 16 + lx, z = (int) c[1] * 16 + lz;
                    if (x < o.x0 || z < o.z0 || x >= o.x0 + o.sx || z >= o.z0 + o.sz) continue;
                    int n = o.tramos(x, z, t);
                    boolean algo = false;
                    for (int k = 0; k < n; k++) if (t[2 * k + 1] > 1) algo = true;
                    if (!algo) continue;
                    columnas++;
                    lvl.getChunk(x >> 4, z >> 4);
                    int y = o.y0;
                    for (int k = 0; k < n; k++) {
                        int largo = t[2 * k], idx = t[2 * k + 1];
                        if (idx > 1) {
                            String e = o.paleta[idx];
                            String id = e.contains("[") ? e.substring(0, e.indexOf('[')) : e;
                            for (int yy = y; yy < y + largo; yy++) {
                                bloques++;
                                String hay = net.minecraft.core.registries.BuiltInRegistries.BLOCK
                                        .getKey(lvl.getBlockState(q.set(x, yy, z)).getBlock()).toString();
                                if (hay.equals(id)) iguales++;
                                else if (primero.isEmpty())
                                    primero = " (el primero distinto: " + x + "," + yy + "," + z + " hay " + hay + " y no " + id + ")";
                            }
                        }
                        y += largo;
                    }
                }
        sb.append(" la obra en ").append(columnas).append(" columnas de ").append(chunks.size()).append(" chunks: ")
                .append(iguales).append("/").append(bloques).append(" bloques iguales").append(primero).append(";");
        return new int[]{columnas, bloques, iguales, chunks.size()};
    }

    /**
     * La ciudad baja (parte 11d: la Ciudad Portuaria rehecha con las casas goticas de {@code gotica.py}): ver
     * {@link #ciudadGotica}.
     */
    private static void puerto10q(ServerLevel lvl, PrintWriter log) {
        ciudadGotica(lvl, log, "Ciudad 11d (baja)", "puerto_ciudad", 10, 11, new int[][]{{11120 >> 4, -4100 >> 4},
                {11100 >> 4, -3700 >> 4}}, 50, 140, 200);
    }

    /**
     * Las gradas (parte 11d): ver {@link #ciudadGotica}.
     */
    private static void puerto10r(ServerLevel lvl, PrintWriter log) {
        ciudadGotica(lvl, log, "Ciudad 11d (gradas)", "puerto_gradas", 8, 12, new int[][]{{10995 >> 4, -4110 >> 4},
                {10930 >> 4, -4080 >> 4}}, 60, 280, 60);
    }

    /**
     * Los barcos (partes 10w y 11a): los disenos estan (el {@code .barco} de cada uno, "DCB2" con sus tres detalles, y su
     * {@code .txt}), la obra de los amarres tiene sus 12 anclas (9 amarrados y 3 que navegan, con su ruta), en el mundo el ancla
     * del primer galeon tiene su entidad (la que hace que el cliente dibuje el barco), el casco invisible esta debajo de su
     * cubierta (y no hay agua en la bodega), las rutas van por agua honda y no hay bloques de Minecraft (salvo el agua) en su
     * chunk.
     */
    private static void puerto10w(ServerLevel lvl, PrintWriter log) {
        StringBuilder sb = new StringBuilder("Puerto 10w:");
        int mal = 0;
        int disenos = 0;
        StringBuilder caras = new StringBuilder();
        for (String n : com.darkcraft.bloques.Barcos.DISENOS) {
            try (java.io.InputStream in0 = CiTest.class.getResourceAsStream("/darkcraft/barcos/" + n + ".barco");
                 java.io.InputStream tx = CiTest.class.getResourceAsStream("/darkcraft/barcos/" + n + ".txt")) {
                if (in0 == null || tx == null) continue;
                java.io.DataInputStream in = new java.io.DataInputStream(new java.util.zip.GZIPInputStream(in0));
                byte[] magia = new byte[4];
                in.readFully(magia);
                if (!new String(magia, java.nio.charset.StandardCharsets.US_ASCII).equals("DCB2")) continue;
                for (int i = 0; i < 6; i++) in.readInt();
                int np = in.readUnsignedShort();
                for (int i = 0; i < np; i++) {
                    in.readUTF();
                    in.readUTF();
                    in.readInt();
                }
                int nl = in.readUnsignedByte();
                caras.append(" ").append(n).append(" ");
                for (int l = 0; l < nl; l++) {
                    in.readInt();
                    int nq = in.readInt();
                    in.skipNBytes(12L * nq);
                    caras.append(l > 0 ? "/" : "").append(nq);
                }
                if (nl == 3) disenos++;
            } catch (Exception e) {
                caras.append(" ").append(n).append(" ROTO (").append(e).append(")");
            }
        }
        if (disenos != com.darkcraft.bloques.Barcos.DISENOS.length) mal++;
        sb.append(" disenos ").append(disenos).append("/").append(com.darkcraft.bloques.Barcos.DISENOS.length)
                .append(" (caras de cerca/media/lejos:").append(caras).append(");");
        // las rutas de los que navegan: en agua honda en toda la vuelta (cada 10 bloques)
        int secos = 0, puntos = 0;
        for (com.darkcraft.bloques.Barcos.Ruta r : com.darkcraft.bloques.Barcos.RUTAS) {
            if (r == null) continue;
            double per = r.periodo();
            for (double tt = 0; tt < per; tt += 10 / r.vel()) {
                double[] e = r.en(tt);
                // (con el terreno del generador: sin cargar los chunks de toda la vuelta)
                puntos++;
                if (com.darkcraft.mapa.Terreno.get().columna((int) Math.floor(e[0]), (int) Math.floor(e[1])).yTop > 50) secos++;
            }
        }
        sb.append(" rutas: ").append(puntos).append(" puntos, sin agua honda ").append(secos).append(";");
        if (secos > 0 || puntos < 100) mal++;
        com.darkcraft.mapa.ObrasDatos.Obra o = null;
        for (com.darkcraft.mapa.ObrasDatos.Obra ob : com.darkcraft.mapa.ObrasDatos.todas())
            if (ob.nombre.equals("puerto_barcos")) o = ob;
        if (o == null) {
            log.println(sb.append(" no esta la obra puerto_barcos; mal ").append(mal + 1));
            return;
        }
        int anclas = 0, cascos = 0, navegan = 0, anegados = 0, secosBajoAgua = 0;
        int[] t = new int[2 * 4096];
        for (int x = o.x0; x < o.x0 + o.sx; x++)
            for (int z = o.z0; z < o.z0 + o.sz; z++) {
                int n = o.tramos(x, z, t);
                int y = o.y0;
                for (int k = 0; k < n; k++) {
                    String e = o.paleta[t[2 * k + 1]];
                    int largo = t[2 * k];
                    if (e.startsWith("darkcraft:barco[")) {
                        anclas += largo;
                        if (!e.contains("ruta=0")) navegan += largo;
                    }
                    if (e.startsWith("darkcraft:casco")) cascos += largo;
                    // (parte 12a) lo del casco que queda en el agua, anegado; y nada de aire (ni casco seco) bajo el agua
                    int bajo = Math.max(0, Math.min(y + largo, 64) - y);
                    if (e.contains("waterlogged=true")) anegados += bajo;
                    else if (e.startsWith("darkcraft:casco") || e.equals("minecraft:air")) secosBajoAgua += bajo;
                    y += largo;
                }
            }
        if (anclas != 12 || navegan != 3 || cascos < 2000 || anegados < 1000 || secosBajoAgua > 0) mal++;
        sb.append(" en la obra: anclas ").append(anclas).append(" (navegan ").append(navegan).append("), casco ").append(cascos)
                .append(" (anegado bajo el agua ").append(anegados).append(", seco bajo el agua ").append(secosBajoAgua)
                .append(");");
        int[] cmp = obraEnMundo(lvl, o, 4, 17, sb);
        if (cmp[2] < cmp[1] || cmp[0] < 50) mal++;
        // el primer galeon: el ancla con su entidad, el casco bajo la cubierta y, en el agua, el casco anegado (parte 12a: con la
        // linea de flotacion en la superficie, un bloque mas alto)
        net.minecraft.core.BlockPos ancla = new net.minecraft.core.BlockPos(11248, 67, -4139);
        lvl.getChunk(ancla.getX() >> 4, ancla.getZ() >> 4);
        net.minecraft.world.level.block.state.BlockState st = lvl.getBlockState(ancla);
        // la entidad del ancla: la que pone el generador queda a veces guardada (si el chunk a medio hacer se guardo) y el
        // juego la saca cuando el chunk pasa a tener ticks (antes de mandarlo al cliente); CHECK la saca igual (IMMEDIATE la
        // crearia aunque no estuviera)
        boolean entidad = lvl.getChunkAt(ancla).getBlockEntity(ancla,
                net.minecraft.world.level.chunk.LevelChunk.EntityCreationType.CHECK) instanceof com.darkcraft.bloques.BarcoEntidad;
        String debajo = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(lvl.getBlockState(ancla.below()).getBlock()).toString();
        net.minecraft.world.level.block.state.BlockState hondo = lvl.getBlockState(ancla.below(4));
        boolean anegado = hondo.getBlock() instanceof com.darkcraft.bloques.Casco
                && lvl.getFluidState(ancla.below(4)).is(net.minecraft.tags.FluidTags.WATER);
        boolean secoArriba = !lvl.getFluidState(ancla.below(3)).is(net.minecraft.tags.FluidTags.WATER);
        sb.append(" el ancla del galeon: ").append(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()))
                .append(entidad ? " con su entidad" : " SIN entidad").append(", debajo ").append(debajo)
                .append(anegado ? ", el casco del agua anegado" : ", el casco del agua SIN AGUA")
                .append(secoArriba ? " y el de encima seco" : " y el de encima CON AGUA").append(";");
        if (!(st.getBlock() instanceof com.darkcraft.bloques.Barco) || !entidad || !debajo.equals("darkcraft:casco") || !anegado
                || !secoArriba) mal++;
        int mc = 0;
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        net.minecraft.world.level.chunk.LevelChunk lc = lvl.getChunk(ancla.getX() >> 4, ancla.getZ() >> 4);
        for (int lx = 0; lx < 16; lx++)
            for (int lz = 0; lz < 16; lz++)
                for (int yy = 50; yy < 100; yy++) {
                    net.minecraft.world.level.block.state.BlockState s2 = lc.getBlockState(q.set(lc.getPos().x * 16 + lx, yy, lc.getPos().z * 16 + lz));
                    String ns = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s2.getBlock()).getNamespace();
                    if (ns.equals("minecraft") && !s2.isAir() && !s2.is(net.minecraft.world.level.block.Blocks.WATER)) mc++;
                }
        if (mc > 0) mal++;
        sb.append(" bloques de Minecraft: ").append(mc).append(";");
        mal += atajos12h4(lvl, sb);
        sb.append(" mal ").append(mal);
        log.println(sb);
    }

    /**
     * El astillero (parte 10x): la obra en el mundo igual que en su fichero (en 6 chunks), lo que hay en ella (las cinco naves
     * con sus barcos a medio hacer, las gruas, la cordeleria, la veleria, el aserradero, la herreria, los almacenes, el patio
     * de la madera, la puerta y el barrio de los pescadores: las ocho anclas —el galeon del dique, el de la grada, la barca y el bote en tierra y las barcas y botes del
     * embarcadero—, la campana de la ermita y las redes), el ancla del galeon que se apareja en el dique (con su entidad y el diseno sin velas), el agua
     * del canal del aserradero y que no haya bloques de Minecraft (salvo el agua) en el chunk de la nave del medio y en el de la
     * rueda del aserradero.
     */
    private static void puerto10x(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.ObrasDatos.Obra o = null;
        for (com.darkcraft.mapa.ObrasDatos.Obra ob : com.darkcraft.mapa.ObrasDatos.todas())
            if (ob.nombre.equals("puerto_astillero")) o = ob;
        if (o == null) {
            log.println("Puerto 10x: no esta la obra puerto_astillero; mal 1");
            return;
        }
        StringBuilder sb = new StringBuilder("Puerto 10x:");
        int mal = 0;
        int[] cmp = obraEnMundo(lvl, o, 6, 19, sb);
        if (cmp[2] < cmp[1] || cmp[0] < 50) mal++;
        java.util.Map<String, Integer> cuenta = new java.util.TreeMap<>();
        String[] claves = {"tablones", "serrin", "cuerda_tendida", "lona", "farola", "ventana_puerto", "viga_roble",
                "pizarra_azul", "barco[", "tronco_roble", "madera_roble_valla", "escudo_pared", "campana", "red_colgada"};
        int[] t = new int[2 * 4096];
        for (int x = o.x0; x < o.x0 + o.sx; x++)
            for (int z = o.z0; z < o.z0 + o.sz; z++) {
                int n = o.tramos(x, z, t);
                for (int k = 0; k < n; k++) {
                    String e = o.paleta[t[2 * k + 1]];
                    for (String c : claves)
                        if (e.startsWith("darkcraft:" + c)) cuenta.merge(c, t[2 * k], Integer::sum);
                }
            }
        sb.append(" en la obra ").append(cuenta).append(";");
        if (cuenta.getOrDefault("tablones", 0) < 200 || cuenta.getOrDefault("serrin", 0) < 300
                || cuenta.getOrDefault("cuerda_tendida", 0) < 150 || cuenta.getOrDefault("lona", 0) < 200
                || cuenta.getOrDefault("farola", 0) < 15 || cuenta.getOrDefault("barco[", 0) != 8
                || cuenta.getOrDefault("campana", 0) < 1 || cuenta.getOrDefault("red_colgada", 0) < 10) mal++;
        // el galeon que se apareja: el ancla (con el diseno sin velas) con su entidad
        net.minecraft.core.BlockPos ancla = new net.minecraft.core.BlockPos(10903, 67, -4784);
        lvl.getChunk(ancla.getX() >> 4, ancla.getZ() >> 4);
        net.minecraft.world.level.block.state.BlockState st = lvl.getBlockState(ancla);
        boolean entidad = lvl.getChunkAt(ancla).getBlockEntity(ancla,
                net.minecraft.world.level.chunk.LevelChunk.EntityCreationType.CHECK) instanceof com.darkcraft.bloques.BarcoEntidad;
        boolean armando = st.getBlock() instanceof com.darkcraft.bloques.Barco
                && com.darkcraft.bloques.Barcos.DISENOS[st.getValue(com.darkcraft.bloques.Barco.DISENO)].equals("galeon_armando");
        sb.append(" el ancla del galeon del dique: ").append(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()))
                .append(armando ? " (sin velas)" : " (NO ES EL GALEON SIN VELAS)").append(entidad ? " con su entidad" : " SIN entidad")
                .append(";");
        if (!armando || !entidad) mal++;
        // el canal del aserradero, con agua
        boolean canal = lvl.getFluidState(new net.minecraft.core.BlockPos(10702, 66, -4822)).is(net.minecraft.tags.FluidTags.WATER);
        sb.append(canal ? " el canal del aserradero con agua;" : " el canal del aserradero SIN AGUA;");
        if (!canal) mal++;
        int mc = 0;
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        for (int[] ch : new int[][]{{10780 >> 4, -4862 >> 4}, {10704 >> 4, -4824 >> 4}}) {
            net.minecraft.world.level.chunk.LevelChunk lc = lvl.getChunk(ch[0], ch[1]);
            for (int lx = 0; lx < 16; lx++)
                for (int lz = 0; lz < 16; lz++)
                    for (int yy = 50; yy < 110; yy++) {
                        net.minecraft.world.level.block.state.BlockState s2 = lc.getBlockState(q.set(ch[0] * 16 + lx, yy, ch[1] * 16 + lz));
                        String ns = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s2.getBlock()).getNamespace();
                        if (ns.equals("minecraft") && !s2.isAir() && !s2.is(net.minecraft.world.level.block.Blocks.WATER)) mc++;
                    }
        }
        if (mc > 0) mal++;
        sb.append(" bloques de Minecraft: ").append(mc).append(";");
        mal += atajos12h4(lvl, sb);
        sb.append(" mal ").append(mal);
        log.println(sb);
    }

    /**
     * Los campos de toda la Ciudad Portuaria (parte 10z): en 6 x 6 chunks tierra adentro (alrededor de 8000, -4200), lo que dice
     * {@code Campos} por el terreno (cuantas columnas son de un campo y de que, los linderos) contra lo que hay en el mundo: los
     * muros de piedra seca donde tocan (y unidos con lo de al lado), las cancelas, lo que crece, los olivos y los almiares, y que
     * no haya bloques de Minecraft; y las cuatro aldeas de tierra adentro (cada obra en el mundo, lo que hay en ellas y la
     * campana de su iglesia).
     */
    private static void campos10z(ServerLevel lvl, PrintWriter log) {
        StringBuilder sb = new StringBuilder("Campos 10z:");
        int mal = 0;
        com.darkcraft.mapa.Terreno T = com.darkcraft.mapa.Terreno.get();
        com.darkcraft.mapa.Terreno.Columna[] cols = new com.darkcraft.mapa.Terreno.Columna[256];
        int campo = 0, muros = 0, murosBien = 0, unidos = 0, cancelas = 0, cultivos = 0, conCultivo = 0, olivos = 0, fardos = 0, mc = 0;
        java.util.Map<String, Integer> tipos = new java.util.TreeMap<>();
        java.util.Set<String> crece = java.util.Set.of("darkcraft:espigas", "darkcraft:hierba_alta_dorada", "darkcraft:flores_azules",
                "darkcraft:flores_oro", "darkcraft:trebol", "darkcraft:helecho", "darkcraft:racimo_roble", "darkcraft:hojas_roble",
                "darkcraft:madera_roble_valla", "darkcraft:flores_sangre", "darkcraft:flores_prado");
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        int cx0 = (8000 >> 4) - 3, cz0 = (-4200 >> 4) - 3;
        for (int cz = cz0; cz < cz0 + 6; cz++)
            for (int cx = cx0; cx < cx0 + 6; cx++) {
                net.minecraft.world.level.chunk.LevelChunk lc = lvl.getChunk(cx, cz);
                T.chunk(cx, cz, cols);
                for (int k = 0; k < 256; k++) {
                    com.darkcraft.mapa.Terreno.Columna c = cols[k];
                    int x = cx * 16 + (k & 15), z = cz * 16 + (k >> 4), y = c.yTop + 1;
                    net.minecraft.world.level.block.state.BlockState s = lc.getBlockState(q.set(x, y, z));
                    String id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()).toString();
                    if (c.campo != com.darkcraft.mapa.Campos.NADA) {
                        campo++;
                        tipos.merge(com.darkcraft.mapa.Campos.NOMBRES[c.campo], 1, Integer::sum);
                        if (c.lindero == com.darkcraft.mapa.Campos.LINDERO && c.cerca == com.darkcraft.mapa.Campos.MURO) {
                            muros++;
                            if (s.getBlock() instanceof net.minecraft.world.level.block.WallBlock) {
                                murosBien++;
                                if (s.getValue(net.minecraft.world.level.block.WallBlock.NORTH_WALL) != net.minecraft.world.level.block.state.properties.WallSide.NONE
                                        || s.getValue(net.minecraft.world.level.block.WallBlock.SOUTH_WALL) != net.minecraft.world.level.block.state.properties.WallSide.NONE
                                        || s.getValue(net.minecraft.world.level.block.WallBlock.EAST_WALL) != net.minecraft.world.level.block.state.properties.WallSide.NONE
                                        || s.getValue(net.minecraft.world.level.block.WallBlock.WEST_WALL) != net.minecraft.world.level.block.state.properties.WallSide.NONE)
                                    unidos++;
                            }
                        }
                        if (c.lindero == com.darkcraft.mapa.Campos.CANCELA && s.getBlock() instanceof net.minecraft.world.level.block.FenceGateBlock)
                            cancelas++;
                        if (c.lindero == com.darkcraft.mapa.Campos.DENTRO && com.darkcraft.mapa.Campos.labrado(c.campo)
                                && c.campo != com.darkcraft.mapa.Campos.ARADO && c.campo != com.darkcraft.mapa.Campos.BARBECHO) {
                            conCultivo++;
                            if (crece.contains(id)) cultivos++;
                        }
                    }
                    for (int yy = c.yTop - 2; yy < c.yTop + 14; yy++) {
                        net.minecraft.world.level.block.state.BlockState s2 = lc.getBlockState(q.set(x, yy, z));
                        if (s2.isAir()) continue;
                        String id2 = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s2.getBlock()).toString();
                        if (id2.equals("darkcraft:tronco_ceniza")) olivos++;
                        else if (id2.equals("darkcraft:fardo_paja")) fardos++;
                        else if (id2.startsWith("minecraft:") && !s2.is(net.minecraft.world.level.block.Blocks.WATER)) mc++;
                    }
                }
            }
        sb.append(" en 6 x 6 chunks junto a 8000,-4200: ").append(campo).append(" columnas de campos ").append(tipos)
                .append("; muros ").append(murosBien).append("/").append(muros).append(" (unidos ").append(unidos).append(")")
                .append(", cancelas ").append(cancelas).append(", lo que crece ").append(cultivos).append("/").append(conCultivo)
                .append(", troncos de olivo ").append(olivos).append(", fardos ").append(fardos).append(";");
        if (campo < 3000 || tipos.size() < 5 || murosBien < 0.8 * muros || muros < 50 || unidos < 0.9 * murosBien
                || cultivos < 0.6 * conCultivo) mal++;
        if (mc > 0) mal++;
        sb.append(" bloques de Minecraft: ").append(mc).append(";");
        // las aldeas de tierra adentro: cada obra en el mundo (en 2 chunks), lo que hay en ellas y la campana de cada iglesia
        int aldeas = 0;
        java.util.Map<String, Integer> cuenta = new java.util.TreeMap<>();
        int[] t = new int[2 * 4096];
        for (com.darkcraft.mapa.ObrasDatos.Obra o : com.darkcraft.mapa.ObrasDatos.todas()) {
            if (!o.nombre.startsWith("puerto_campos_aldea")) continue;
            aldeas++;
            sb.append(" ").append(o.nombre.substring(20)).append(":");
            int[] cmp = obraEnMundo(lvl, o, 2, 40 + aldeas, sb);
            if (cmp[2] < cmp[1] || cmp[0] < 50) mal++;
            for (int x = o.x0; x < o.x0 + o.sx; x++)
                for (int z = o.z0; z < o.z0 + o.sz; z++) {
                    int n = o.tramos(x, z, t);
                    for (int k = 0; k < n; k++) {
                        String e = o.paleta[t[2 * k + 1]];
                        for (String c : new String[]{"campana", "fuente", "remate_chimenea", "ventana_puerto", "lapida", "espigas"})
                            if (e.startsWith("darkcraft:" + c)) cuenta.merge(c, t[2 * k], Integer::sum);
                    }
                }
            soltar(lvl, "campos 10z " + o.nombre);
        }
        sb.append(" en las aldeas ").append(cuenta).append(";");
        if (aldeas != 4 || cuenta.getOrDefault("campana", 0) != 4 || cuenta.getOrDefault("fuente", 0) != 2
                || cuenta.getOrDefault("remate_chimenea", 0) < 100 || cuenta.getOrDefault("ventana_puerto", 0) < 1000
                || cuenta.getOrDefault("espigas", 0) < 5000) mal++;
        for (int[] e : new int[][]{{8279, 207, -4408}, {6982, 192, -3400}, {8179, 208, -2108}, {9582, 271, -5650}}) {
            net.minecraft.core.BlockPos p = new net.minecraft.core.BlockPos(e[0], e[1], e[2]);
            lvl.getChunk(p.getX() >> 4, p.getZ() >> 4);
            String hay = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(lvl.getBlockState(p).getBlock()).toString();
            sb.append(" la campana en ").append(e[0]).append(",").append(e[1]).append(",").append(e[2]).append(": ").append(hay).append(";");
            if (!hay.equals("darkcraft:campana")) mal++;
        }
        sb.append(" mal ").append(mal);
        log.println(sb);
    }

    /**
     * Los campos y las aldeas (parte 10y): las tres obras en el mundo igual que en su fichero (en 3 chunks cada una), lo que hay
     * en ellas (los cuatro molinos, las dos campanas, la fuente, los campos de trigo y cebada, los muros de piedra seca y las
     * cancelas, las vinas, los olivos, las casas con sus ventanas y chimeneas, las lapidas), la piedra del molino y la campana
     * del campanario en el mundo, el puente de la garganta (grava en el tablero y aire debajo del arco) y que no haya bloques de
     * Minecraft (salvo el agua) en el chunk de la plaza del arrabal y en el de un molino.
     */
    private static void puerto10y(ServerLevel lvl, PrintWriter log) {
        StringBuilder sb = new StringBuilder("Puerto 10y:");
        int mal = 0;
        java.util.Map<String, Integer> cuenta = new java.util.TreeMap<>();
        String[] claves = {"rueda_molino", "campana", "fuente", "espigas", "hierba_alta_dorada", "piedra_rio_muro",
                "madera_roble_cancela", "cuerda_tendida", "tronco_ceniza", "ventana_puerto", "remate_chimenea", "lapida", "farola",
                "fardo_paja", "hojas_pantano", "altar_piedra"};
        int[] t = new int[2 * 4096];
        int obras = 0;
        for (com.darkcraft.mapa.ObrasDatos.Obra o : com.darkcraft.mapa.ObrasDatos.todas()) {
            if (!o.nombre.startsWith("puerto_campos") || o.nombre.startsWith("puerto_campos_aldea")) continue;
            obras++;
            sb.append(" ").append(o.nombre.substring(14)).append(":");
            int[] cmp = obraEnMundo(lvl, o, 3, 23 + obras, sb);
            if (cmp[2] < cmp[1] || cmp[0] < 50) mal++;
            for (int x = o.x0; x < o.x0 + o.sx; x++)
                for (int z = o.z0; z < o.z0 + o.sz; z++) {
                    int n = o.tramos(x, z, t);
                    for (int k = 0; k < n; k++) {
                        String e = o.paleta[t[2 * k + 1]];
                        for (String c : claves)
                            if (e.startsWith("darkcraft:" + c)) cuenta.merge(c, t[2 * k], Integer::sum);
                    }
                }
            soltar(lvl, "puerto 10y " + o.nombre);
        }
        if (obras != 3) mal++;
        sb.append(" en las obras ").append(cuenta).append(";");
        if (cuenta.getOrDefault("rueda_molino", 0) != 4 || cuenta.getOrDefault("campana", 0) != 2
                || cuenta.getOrDefault("fuente", 0) != 1 || cuenta.getOrDefault("espigas", 0) < 50000
                || cuenta.getOrDefault("hierba_alta_dorada", 0) < 10000 || cuenta.getOrDefault("piedra_rio_muro", 0) < 5000
                || cuenta.getOrDefault("madera_roble_cancela", 0) < 50 || cuenta.getOrDefault("tronco_ceniza", 0) < 500
                || cuenta.getOrDefault("ventana_puerto", 0) < 1000 || cuenta.getOrDefault("remate_chimenea", 0) < 50
                || cuenta.getOrDefault("lapida", 0) < 10 || cuenta.getOrDefault("farola", 0) < 12) mal++;
        // la piedra de un molino, la campana del campanario del arrabal y el puente de la garganta, en el mundo
        String[][] sitios = {{"10531", "254", "-4030", "darkcraft:rueda_molino"}, {"10481", "269", "-3510", "darkcraft:campana"},
                {"10150", "250", "-4868", "darkcraft:grava"}, {"10150", "240", "-4868", "minecraft:air"}};
        for (String[] e : sitios) {
            net.minecraft.core.BlockPos p = new net.minecraft.core.BlockPos(Integer.parseInt(e[0]), Integer.parseInt(e[1]),
                    Integer.parseInt(e[2]));
            lvl.getChunk(p.getX() >> 4, p.getZ() >> 4);
            String hay = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(lvl.getBlockState(p).getBlock()).toString();
            sb.append(" en ").append(e[0]).append(",").append(e[1]).append(",").append(e[2]).append(": ").append(hay).append(";");
            if (!hay.equals(e[3])) mal++;
        }
        int mc = 0;
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        for (int[] ch : new int[][]{{10510 >> 4, -3500 >> 4}, {10531 >> 4, -4030 >> 4}}) {
            net.minecraft.world.level.chunk.LevelChunk lc = lvl.getChunk(ch[0], ch[1]);
            for (int lx = 0; lx < 16; lx++)
                for (int lz = 0; lz < 16; lz++)
                    for (int yy = 200; yy < 300; yy++) {
                        net.minecraft.world.level.block.state.BlockState s2 = lc.getBlockState(q.set(ch[0] * 16 + lx, yy, ch[1] * 16 + lz));
                        String ns = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s2.getBlock()).getNamespace();
                        if (ns.equals("minecraft") && !s2.isAir() && !s2.is(net.minecraft.world.level.block.Blocks.WATER)) mc++;
                    }
        }
        if (mc > 0) mal++;
        sb.append(" bloques de Minecraft: ").append(mc).append(";");
        mal += atajos12h4(lvl, sb);
        sb.append(" mal ").append(mal);
        log.println(sb);
    }

    /**
     * Las murallas, las puertas y los puentes (parte 10v): la obra en el mundo igual que en su fichero (en 6 chunks), lo que hay
     * en ella (las torres con su gallardete, las farolas, las puertas, los escudos, los bancos del paseo), el tablero de los dos
     * puentes en el mundo (adoquines a 251 en medio, aire debajo del arco) y que no haya bloques de Minecraft (salvo el agua del
     * rio) en el chunk de la puerta del oeste y en el del puente del castillo.
     */
    private static void puerto10v(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.ObrasDatos.Obra o = null;
        for (com.darkcraft.mapa.ObrasDatos.Obra ob : com.darkcraft.mapa.ObrasDatos.todas())
            if (ob.nombre.equals("puerto_murallas")) o = ob;
        if (o == null) {
            log.println("Puerto 10v: no esta la obra puerto_murallas; mal 1");
            return;
        }
        StringBuilder sb = new StringBuilder("Puerto 10v:");
        int mal = 0;
        int[] cmp = obraEnMundo(lvl, o, 6, 16, sb);
        if (cmp[2] < cmp[1] || cmp[0] < 100) mal++;
        java.util.Map<String, Integer> cuenta = new java.util.TreeMap<>();
        String[] claves = {"gallardete", "farola", "madera_negra_puerta", "escudo_pared", "banco_roble", "adoquin_puerto",
                "sillar_puerto_cornisa", "estandarte_puerto", "losas_puerto"};
        int[] t = new int[2 * 4096];
        for (int x = o.x0; x < o.x0 + o.sx; x++)
            for (int z = o.z0; z < o.z0 + o.sz; z++) {
                int n = o.tramos(x, z, t);
                for (int k = 0; k < n; k++) {
                    String e = o.paleta[t[2 * k + 1]];
                    String id = e.contains("[") ? e.substring(0, e.indexOf('[')) : e;
                    for (String c : claves)
                        if (id.equals("darkcraft:" + c)) cuenta.merge(c, t[2 * k], Integer::sum);
                }
            }
        if (cuenta.getOrDefault("gallardete", 0) < 25 || cuenta.getOrDefault("farola", 0) < 20
                || cuenta.getOrDefault("madera_negra_puerta", 0) < 8 || cuenta.getOrDefault("escudo_pared", 0) < 2
                || cuenta.getOrDefault("adoquin_puerto", 0) < 2000) mal++;
        sb.append(" en la obra ").append(cuenta).append(";");
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        for (int[] pu : new int[][]{{10802, -3954}, {10958, -3905}}) {
            lvl.getChunk(pu[0] >> 4, pu[1] >> 4);
            String tablero = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(
                    lvl.getBlockState(q.set(pu[0], 251, pu[1])).getBlock()).toString();
            boolean hueco = lvl.getBlockState(q.set(pu[0], 225, pu[1])).isAir();
            sb.append(" el puente de ").append(pu[0]).append(": ").append(tablero).append(hueco ? ", hueco debajo" : ", SIN hueco")
                    .append(";");
            if (!tablero.equals("darkcraft:adoquin_puerto") || !hueco) mal++;
        }
        int mc = 0;
        for (int[] ch : new int[][]{{10668 >> 4, -3500 >> 4}, {10802 >> 4, -3954 >> 4}}) {
            net.minecraft.world.level.chunk.LevelChunk lc = lvl.getChunk(ch[0], ch[1]);
            for (int lx = 0; lx < 16; lx++)
                for (int lz = 0; lz < 16; lz++)
                    for (int yy = 160; yy < 320; yy++) {
                        net.minecraft.world.level.block.state.BlockState st = lc.getBlockState(q.set(ch[0] * 16 + lx, yy, ch[1] * 16 + lz));
                        String ns = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()).getNamespace();
                        if (ns.equals("minecraft") && !st.isAir() && !st.is(net.minecraft.world.level.block.Blocks.WATER)) mc++;
                    }
        }
        if (mc > 0) mal++;
        sb.append(" bloques de Minecraft: ").append(mc).append(";");
        mal += atajos12h4(lvl, sb);
        sb.append(" mal ").append(mal);
        log.println(sb);
    }

    /**
     * El castillo nuevo (parte 12h1; la funcion se sigue llamando como la del de la 10u): la obra en el mundo igual que en su
     * fichero (en 6 chunks), lo que hay en ella (un gallardete en cada torre, estandartes, vidrieras, ventanas, el rastrillo,
     * las estatuas de las escalinatas, braseros y el agua del foso del anejo), en el mundo el asta de lo alto de la gran torre
     * (a 517), el tablero del Puente Mayor, el agua del foso, el fondo del foso seco y que no haya bloques de Minecraft (salvo el
     * agua) en el chunk de la gran torre y en el del Puente Mayor.
     */
    /**
     * Los atajos y las paredes ilusorias (parte 12h4), en el aire sobre el castillo: una puerta del atajo que mira al oeste no se
     * abre desde el oeste y si desde el este (y, abierta, ya no se cierra), y una pared ilusoria de 2 x 2 se desvanece entera
     * de un golpe (y la de al lado, de piedra de verdad, no). Devuelve cuantas cosas han ido mal.
     */
    private static int atajos12h4(ServerLevel lvl, StringBuilder sb) {
        int mal = 0;
        net.minecraft.core.BlockPos pa = new net.minecraft.core.BlockPos(10800, 460, -4170);
        net.minecraft.world.level.block.Block atajo = com.darkcraft.bloques.Bloques.de("puerta_atajo_negra");
        net.minecraft.world.level.block.Block piedra = com.darkcraft.bloques.Bloques.de("sillar_puerto");
        net.minecraft.world.level.block.Block ilusoria = com.darkcraft.bloques.Bloques.de("pared_ilusoria_sillar_puerto");
        if (atajo == null || piedra == null || ilusoria == null) {
            sb.append(" los atajos: faltan bloques;");
            return 1;
        }
        net.minecraft.world.level.block.state.BlockState abajo = atajo.defaultBlockState()
                .setValue(net.minecraft.world.level.block.DoorBlock.FACING, net.minecraft.core.Direction.WEST)
                .setValue(net.minecraft.world.level.block.DoorBlock.HALF,
                        net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER);
        lvl.setBlock(pa.below(), piedra.defaultBlockState(), 2);
        lvl.setBlock(pa, abajo, 2);
        lvl.setBlock(pa.above(), abajo.setValue(net.minecraft.world.level.block.DoorBlock.HALF,
                net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER), 2);
        net.minecraftforge.common.util.FakePlayer fp = net.minecraftforge.common.util.FakePlayerFactory.getMinecraft(lvl);
        net.minecraft.world.phys.BlockHitResult hit = new net.minecraft.world.phys.BlockHitResult(
                net.minecraft.world.phys.Vec3.atCenterOf(pa), net.minecraft.core.Direction.WEST, pa, false);
        boolean[] abierta = new boolean[3];
        double[] xs = {pa.getX() - 1.0, pa.getX() + 2.0, pa.getX() + 2.0};   // por delante, por detras y otra vez
        for (int k = 0; k < 3; k++) {
            fp.setPos(xs[k], pa.getY(), pa.getZ() + 0.5);
            lvl.getBlockState(pa).use(lvl, fp, net.minecraft.world.InteractionHand.MAIN_HAND, hit);
            abierta[k] = lvl.getBlockState(pa).getValue(net.minecraft.world.level.block.DoorBlock.OPEN);
        }
        if (abierta[0] || !abierta[1] || !abierta[2]) mal++;
        sb.append(" la puerta del atajo: por delante ").append(abierta[0] ? "se abre" : "no se abre").append(", por detras ")
                .append(abierta[1] ? "se abre" : "no se abre").append(", otra vez ").append(abierta[2] ? "abierta" : "cerrada")
                .append(";");
        // la pared ilusoria: 2 x 2 y, al lado, una de piedra
        for (int dx = 0; dx < 2; dx++)
            for (int dy = 0; dy < 2; dy++)
                lvl.setBlock(pa.offset(3 + dx, dy, 0), ilusoria.defaultBlockState(), 2);
        lvl.setBlock(pa.offset(5, 0, 0), piedra.defaultBlockState(), 2);
        int n = com.darkcraft.bloques.ParedIlusoria.desvanecer(lvl, pa.offset(3, 1, 0));
        int quedan = 0;
        for (int dx = 0; dx < 2; dx++)
            for (int dy = 0; dy < 2; dy++)
                if (!lvl.getBlockState(pa.offset(3 + dx, dy, 0)).isAir()) quedan++;
        boolean piedraSigue = lvl.getBlockState(pa.offset(5, 0, 0)).is(piedra);
        if (n != 4 || quedan != 0 || !piedraSigue) mal++;
        sb.append(" la pared ilusoria: ").append(n).append(" desvanecidas, quedan ").append(quedan).append(", la piedra de al lado ")
                .append(piedraSigue ? "sigue" : "no esta").append(";");
        for (net.minecraft.core.BlockPos p : new net.minecraft.core.BlockPos[]{pa.below(), pa, pa.above(), pa.offset(5, 0, 0)})
            lvl.setBlock(p, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 2);
        return mal;
    }

    private static void puerto10u(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.ObrasDatos.Obra o = null;
        for (com.darkcraft.mapa.ObrasDatos.Obra ob : com.darkcraft.mapa.ObrasDatos.todas())
            if (ob.nombre.equals("puerto_castillo")) o = ob;
        if (o == null) {
            log.println("Castillo 12h: no esta la obra puerto_castillo; mal 1");
            return;
        }
        StringBuilder sb = new StringBuilder("Castillo 12h:");
        int mal = 0;
        int[] cmp = obraEnMundo(lvl, o, 6, 15, sb);
        if (cmp[2] < cmp[1] || cmp[0] < 100) mal++;
        java.util.Map<String, Integer> cuenta = new java.util.TreeMap<>();
        String[] claves = {"gallardete", "estandarte_puerto", "vidrio_emplomado_panel", "ventana_alta_abajo", "reja_forjada",
                "estatua_caballero", "brasero", "escudo_pared", "gargola_piedra", "puerta_iglesia", "minecraft:water",
                "puerta_herrada_negra", "trono_real", "antorcha_pared", "columna_palida", "losas_puerto_escalera",
                "arena_dorada", "altar_piedra", "banco_roble", "jergon", "armadura", "trono_piedra", "puerta_reja",
                "sarcofago", "osario", "arcon_oro", "picota", "puerta_atajo_reja", "puerta_atajo_negra", "arcon_hierro",
                "arcon_roble", "arana_grande_oro", "arana_grande", "candelabro_pie_oro", "esfera_armilar", "mesa_caoba",
                "silla_alta", "polvo", "telarana_rincon", "hierba_verde", "estatua_orante", "cama_dosel_roja",
                "cama_dosel_azul", "escritorio", "estanteria_caoba", "velas_derretidas", "monton_huesos"};
        int[] t = new int[2 * 4096];
        for (int x = o.x0; x < o.x0 + o.sx; x++)
            for (int z = o.z0; z < o.z0 + o.sz; z++) {
                int n = o.tramos(x, z, t);
                for (int k = 0; k < n; k++) {
                    String e = o.paleta[t[2 * k + 1]];
                    String id = e.contains("[") ? e.substring(0, e.indexOf('[')) : e;
                    for (String c : claves) {
                        if (id.equals(c.contains(":") ? c : "darkcraft:" + c)) cuenta.merge(c, t[2 * k], Integer::sum);
                    }
                    if (id.startsWith("darkcraft:pared_ilusoria_")) cuenta.merge("pared_ilusoria", t[2 * k], Integer::sum);
                }
            }
        // (parte 12h4) los pasadizos secretos y los atajos: tres trozos de pared ilusoria (22 celdas) y cuatro puertas del atajo
        if (cuenta.getOrDefault("pared_ilusoria", 0) < 20 || cuenta.getOrDefault("puerta_atajo_reja", 0) != 4
                || cuenta.getOrDefault("puerta_atajo_negra", 0) != 4 || cuenta.getOrDefault("arcon_hierro", 0) < 1
                || cuenta.getOrDefault("arcon_roble", 0) < 1) mal++;
        // (parte 12h5) lo de cada sala: los muebles hechos en Blender (el trono real, las aranas grandes, los candelabros de
        // pie, la esfera armilar), las mesas y sillas, las camas con dosel, el jardin del claustro y lo abandonado
        if (cuenta.getOrDefault("trono_real", 0) != 1 || cuenta.getOrDefault("arana_grande_oro", 0) < 6
                || cuenta.getOrDefault("arana_grande", 0) < 3 || cuenta.getOrDefault("candelabro_pie_oro", 0) < 10
                || cuenta.getOrDefault("esfera_armilar", 0) < 1 || cuenta.getOrDefault("mesa_caoba", 0) < 30
                || cuenta.getOrDefault("silla_alta", 0) < 80 || cuenta.getOrDefault("polvo", 0) < 2000
                || cuenta.getOrDefault("telarana_rincon", 0) < 500 || cuenta.getOrDefault("hierba_verde", 0) < 300
                || cuenta.getOrDefault("estatua_orante", 0) != 1 || cuenta.getOrDefault("escritorio", 0) < 20
                || cuenta.getOrDefault("cama_dosel_roja", 0) + cuenta.getOrDefault("cama_dosel_azul", 0) < 30
                || cuenta.getOrDefault("estanteria_caoba", 0) < 30 || cuenta.getOrDefault("velas_derretidas", 0) < 200
                || cuenta.getOrDefault("monton_huesos", 0) < 15) mal++;
        if (cuenta.getOrDefault("gallardete", 0) < 30 || cuenta.getOrDefault("estandarte_puerto", 0) < 120
                || cuenta.getOrDefault("vidrio_emplomado_panel", 0) < 1000 || cuenta.getOrDefault("estatua_caballero", 0) < 8
                || cuenta.getOrDefault("reja_forjada", 0) < 10 || cuenta.getOrDefault("minecraft:water", 0) < 2000
                || cuenta.getOrDefault("puerta_herrada_negra", 0) < 200
                || cuenta.getOrDefault("antorcha_pared", 0) < 100 || cuenta.getOrDefault("arena_dorada", 0) < 1000
                || cuenta.getOrDefault("altar_piedra", 0) != 1 || cuenta.getOrDefault("jergon", 0) < 30
                || cuenta.getOrDefault("puerta_reja", 0) < 20 || cuenta.getOrDefault("sarcofago", 0) < 8
                || cuenta.getOrDefault("osario", 0) < 100 || cuenta.getOrDefault("arcon_oro", 0) < 6) mal++;
        sb.append(" en la obra ").append(cuenta).append(";");
        // en el mundo: el asta de la gran torre, el tablero del Puente Mayor, el agua del foso del anejo y el fondo del foso seco
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        java.util.function.Function<int[], String> que = p -> net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(
                lvl.getBlockState(q.set(p[0], p[1], p[2])).getBlock()).getPath();
        String asta = que.apply(new int[]{10776, 517, -4228});
        String tablero = que.apply(new int[]{10621, 255, -4185}), encima = que.apply(new int[]{10621, 256, -4185});
        String foso = que.apply(new int[]{10500, 248, -4353}), seco = que.apply(new int[]{10760, 245, -4350});
        // (parte 12h2) el trono en su estrado y el suelo de la sala del trono
        String trono = que.apply(new int[]{10826, 309, -4242}), suelo = que.apply(new int[]{10805, 305, -4242});
        // (parte 12h3) la arena del coliseo y el aire encima
        String arena = que.apply(new int[]{10507, 254, -4262}), sobre = que.apply(new int[]{10507, 256, -4262});
        // (parte 12h4) el agua del aljibe y el aire del pasillo de las mazmorras
        String aljibe = que.apply(new int[]{10810, 289, -4215}), mazmorra = que.apply(new int[]{10810, 283, -4261});
        if (!aljibe.equals("water") || !mazmorra.equals("air")) mal++;
        // (parte 12h5) una arana grande de la sala del trono, la mesa del gran salon y la fuente y un arbol del claustro
        String arana = que.apply(new int[]{10804, 329, -4242}), mesa = que.apply(new int[]{10799, 306, -4261});
        String fuente = que.apply(new int[]{10811, 297, -4215}), orante = que.apply(new int[]{10812, 299, -4215});
        String arbol = que.apply(new int[]{10804, 298, -4221});
        if (!arana.equals("arana_grande_oro") || !mesa.equals("mesa_caoba") || !fuente.equals("water")
                || !orante.equals("estatua_orante") || !arbol.equals("tronco_roble")) mal++;
        sb.append(" la arana del trono: ").append(arana).append(", la mesa del salon: ").append(mesa).append(", la fuente: ")
                .append(fuente).append(" (").append(orante).append("), el arbol del claustro: ").append(arbol).append(";");
        sb.append(" el aljibe: ").append(aljibe).append(", las mazmorras: ").append(mazmorra).append(";");
        if (!arena.equals("arena_dorada") || !sobre.equals("air")) mal++;
        sb.append(" la arena del coliseo: ").append(arena).append(" (encima ").append(sobre).append(");");
        if (!asta.equals("gallardete") || !tablero.equals("losas_puerto") || !encima.equals("air") || !foso.equals("water")
                || !seco.equals("air") || !trono.equals("trono_real") || !suelo.equals("suelo_ajedrez")) mal++;
        sb.append(" el trono: ").append(trono).append(" (suelo ").append(suelo).append(");");
        sb.append(" el asta de la gran torre (517): ").append(asta).append(", el tablero del Puente Mayor: ").append(tablero)
                .append(" (encima ").append(encima).append("), el foso del anejo: ").append(foso).append(", el foso seco: ")
                .append(seco).append(";");
        int mc = 0;
        for (int[] ch : new int[][]{{10776 >> 4, -4228 >> 4, 280, 520}, {10621 >> 4, -4185 >> 4, 170, 300}}) {
            net.minecraft.world.level.chunk.LevelChunk lc = lvl.getChunk(ch[0], ch[1]);
            for (int lx = 0; lx < 16; lx++)
                for (int lz = 0; lz < 16; lz++)
                    for (int yy = ch[2]; yy < ch[3]; yy++) {
                        net.minecraft.world.level.block.state.BlockState st = lc.getBlockState(q.set(ch[0] * 16 + lx, yy, ch[1] * 16 + lz));
                        String ns = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()).getNamespace();
                        if (ns.equals("minecraft") && !st.isAir() && !st.is(net.minecraft.world.level.block.Blocks.WATER)) mc++;
                    }
        }
        if (mc > 0) mal++;
        sb.append(" bloques de Minecraft: ").append(mc).append(";");
        mal += atajos12h4(lvl, sb);
        sb.append(" mal ").append(mal);
        log.println(sb);
    }

    /**
     * La catedral (parte 10t): la obra en el mundo igual que en su fichero (en 6 chunks), lo que hay en ella (las tallas, las
     * puertas, los bancos, las aranas, el altar y las vidrieras de bloque entero), el suelo de la nave en su sitio y que no haya
     * bloques de Minecraft en el chunk de la fachada y en el del crucero.
     */
    private static void puerto10t(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.ObrasDatos.Obra o = null;
        for (com.darkcraft.mapa.ObrasDatos.Obra ob : com.darkcraft.mapa.ObrasDatos.todas())
            if (ob.nombre.equals("puerto_catedral")) o = ob;
        if (o == null) {
            log.println("Puerto 10t: no esta la obra puerto_catedral; mal 1");
            return;
        }
        StringBuilder sb = new StringBuilder("Puerto 10t:");
        int mal = 0;
        int[] cmp = obraEnMundo(lvl, o, 6, 14, sb);
        if (cmp[2] < cmp[1] || cmp[0] < 100) mal++;
        java.util.Map<String, Integer> cuenta = new java.util.TreeMap<>();
        String[] claves = {"talla_puerto", "puerta_iglesia", "banco_roble", "arana_oro", "altar_oro", "trono_oro",
                "vidriera_", "pizarra_azul", "suelo_ajedrez", "estandarte_puerto"};
        int[] t = new int[2 * 4096];
        for (int x = o.x0; x < o.x0 + o.sx; x++)
            for (int z = o.z0; z < o.z0 + o.sz; z++) {
                int n = o.tramos(x, z, t);
                for (int k = 0; k < n; k++) {
                    String e = o.paleta[t[2 * k + 1]];
                    String id = e.contains("[") ? e.substring(0, e.indexOf('[')) : e;
                    for (String c : claves) {
                        boolean es = c.endsWith("_") ? id.startsWith("darkcraft:" + c) : id.equals("darkcraft:" + c);
                        if (es) cuenta.merge(c, t[2 * k], Integer::sum);
                    }
                }
            }
        if (cuenta.getOrDefault("talla_puerto", 0) < 30000 || cuenta.getOrDefault("banco_roble", 0) < 100
                || cuenta.getOrDefault("altar_oro", 0) < 1 || cuenta.getOrDefault("puerta_iglesia", 0) < 16) mal++;
        sb.append(" en la obra ").append(cuenta).append(";");
        // el suelo de la nave (en medio, a la altura del enlosado)
        net.minecraft.world.level.block.state.BlockState suelo = lvl.getBlockState(new net.minecraft.core.BlockPos(10750, 251, -3641));
        String sId = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(suelo.getBlock()).toString();
        if (!sId.equals("darkcraft:suelo_ajedrez")) mal++;
        sb.append(" el suelo de la nave: ").append(sId).append(";");
        int mc = 0, tallas = 0;
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        for (int[] ch : new int[][]{{10782 >> 4, -3640 >> 4}, {10721 >> 4, -3640 >> 4}}) {
            net.minecraft.world.level.chunk.LevelChunk lc = lvl.getChunk(ch[0], ch[1]);
            for (int lx = 0; lx < 16; lx++)
                for (int lz = 0; lz < 16; lz++)
                    for (int yy = 240; yy < 380; yy++) {
                        net.minecraft.world.level.block.state.BlockState st = lc.getBlockState(q.set(ch[0] * 16 + lx, yy, ch[1] * 16 + lz));
                        net.minecraft.resources.ResourceLocation k = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock());
                        if (k.getNamespace().equals("minecraft") && !st.isAir() && !st.is(net.minecraft.world.level.block.Blocks.WATER)) mc++;
                        if (k.getPath().equals("talla_puerto")) tallas++;
                    }
        }
        if (mc > 0 || tallas < 500) mal++;
        sb.append(" en dos chunks: tallas ").append(tallas).append(", bloques de Minecraft ").append(mc).append("; mal ").append(mal);
        log.println(sb);
    }

    /**
     * La ciudad alta (parte 11d): ver {@link #ciudadGotica}; y el arbol aureo de la plaza entero (la corteza de su tronco en su
     * chunk: la obra no lo pisa).
     */
    private static void puerto10s(ServerLevel lvl, PrintWriter log) {
        ciudadGotica(lvl, log, "Ciudad 11d (alta)", "puerto_alta", 8, 13, new int[][]{{10970 >> 4, -3700 >> 4},
                {10900 >> 4, -3560 >> 4}}, 230, 330, 150);
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        net.minecraft.world.level.block.Block corteza = com.darkcraft.bloques.Bloques.de("corteza_aureo");
        int ca = 0;
        net.minecraft.world.level.chunk.LevelChunk la = lvl.getChunk(10840 >> 4, -3640 >> 4);
        for (int lx = 0; lx < 16; lx++)
            for (int lz = 0; lz < 16; lz++)
                for (int yy = 240; yy < 330; yy++)
                    if (la.getBlockState(q.set((10840 >> 4) * 16 + lx, yy, (-3640 >> 4) * 16 + lz)).is(corteza)) ca++;
        log.println("Ciudad 11d (alta): la corteza del arbol aureo en su chunk: " + ca + "; mal " + (ca < 200 ? 1 : 0));
    }

    /**
     * Un barrio de la ciudad gotica (parte 11d): la obra en el mundo igual que en su fichero (en {@code nChunks} chunks), lo
     * que hay en ella (las casas: puertas herradas, ventanas emplomadas y altas, camas, mesas, velas, telaranas, polvo, la
     * talla de los arcos; lo de las calles: farolas, bancos, puestos, pozos), las ventanas de alrededor de una encendidas de
     * noche y apagadas de dia ({@code Ventana.toca}) y que no haya bloques de Minecraft (salvo aire y agua) en dos chunks.
     */
    private static void ciudadGotica(ServerLevel lvl, PrintWriter log, String etiqueta, String nombre, int nChunks, long semilla,
                                     int[][] chunksMc, int yA, int yB, int minCasas) {
        com.darkcraft.mapa.ObrasDatos.Obra o = null;
        for (com.darkcraft.mapa.ObrasDatos.Obra ob : com.darkcraft.mapa.ObrasDatos.todas())
            if (ob.nombre.equals(nombre)) o = ob;
        if (o == null) {
            log.println(etiqueta + ": no esta la obra " + nombre + "; mal 1");
            return;
        }
        StringBuilder sb = new StringBuilder(etiqueta + ":");
        int mal = 0;
        int[] cmp = obraEnMundo(lvl, o, nChunks, semilla, sb);
        if (cmp[2] < cmp[1] || cmp[0] < 100) mal++;
        java.util.Map<String, Integer> cuenta = new java.util.TreeMap<>();
        String[] claves = {"puerta_herrada", "ventana_rombos", "ventana_alta_abajo", "cama_", "mesa_", "velas_derretidas",
                "telarana_", "polvo", "talla_casas", "farola", "banco_roble", "toldo_", "estante_pared", "arcon_", "hiedra",
                "valla_troncos"};
        int[] t = new int[2 * 4096];
        int vx = 0, vy = 0, vz = 0;
        for (int x = o.x0; x < o.x0 + o.sx; x++)
            for (int z = o.z0; z < o.z0 + o.sz; z++) {
                int n = o.tramos(x, z, t);
                int y = o.y0;
                for (int k = 0; k < n; k++) {
                    String e = o.paleta[t[2 * k + 1]];
                    String id = e.contains("[") ? e.substring(0, e.indexOf('[')) : e;
                    for (String c : claves) {
                        boolean es = c.endsWith("_") || c.equals("puerta_herrada") || c.equals("ventana_rombos")
                                ? id.startsWith("darkcraft:" + c) : id.equals("darkcraft:" + c);
                        if (es) cuenta.merge(c, t[2 * k], Integer::sum);
                    }
                    if (id.startsWith("darkcraft:ventana_rombos") && vx == 0 && (x - o.x0) > o.sx / 3 && (z - o.z0) > o.sz / 3) {
                        vx = x;
                        vy = y;
                        vz = z;
                    }
                    y += t[2 * k];
                }
            }
        // (una puerta son dos bloques: las casas, por las puertas)
        int casas = cuenta.getOrDefault("puerta_herrada", 0) / 2;
        if (casas < minCasas || cuenta.getOrDefault("cama_", 0) < minCasas || cuenta.getOrDefault("talla_casas", 0) < minCasas)
            mal++;
        sb.append(" casas (por las puertas) ").append(casas).append("; en la obra ").append(cuenta).append(";");
        if (vx != 0) {
            long antes = lvl.getDayTime();
            net.minecraft.core.BlockPos c = new net.minecraft.core.BlockPos(vx, vy, vz);
            for (int dx = -1; dx <= 1; dx++)
                for (int dz = -1; dz <= 1; dz++) lvl.getChunk((vx >> 4) + dx, (vz >> 4) + dz);
            lvl.setDayTime(15000);
            int[] noche = com.darkcraft.bloques.Ventana.actualizarAlrededor(lvl, c, 1);
            lvl.setDayTime(6000);
            int[] dia = com.darkcraft.bloques.Ventana.actualizarAlrededor(lvl, c, 1);
            lvl.setDayTime(antes);
            if (noche[0] < 5 || noche[1] < 1 || dia[1] != 0) mal++;
            sb.append(" ventanas junto a ").append(vx).append(",").append(vy).append(",").append(vz).append(": ").append(noche[0])
                    .append(", encendidas de noche ").append(noche[1]).append(" y de dia ").append(dia[1]).append(";");
        }
        int mc = 0;
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        for (int[] ch : chunksMc) {
            net.minecraft.world.level.chunk.LevelChunk lc = lvl.getChunk(ch[0], ch[1]);
            for (int lx = 0; lx < 16; lx++)
                for (int lz = 0; lz < 16; lz++)
                    for (int yy = yA; yy < yB; yy++) {
                        net.minecraft.world.level.block.state.BlockState s = lc.getBlockState(q.set(ch[0] * 16 + lx, yy, ch[1] * 16 + lz));
                        String ns = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()).getNamespace();
                        if (ns.equals("minecraft") && !s.isAir() && !s.is(net.minecraft.world.level.block.Blocks.WATER)) mc++;
                    }
        }
        if (mc > 0) mal++;
        sb.append(" bloques de Minecraft: ").append(mc).append(";");
        mal += atajos12h4(lvl, sb);
        sb.append(" mal ").append(mal);
        log.println(sb);
    }

    private static void puerto10p(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.ObrasDatos.Obra o = null;
        for (com.darkcraft.mapa.ObrasDatos.Obra ob : com.darkcraft.mapa.ObrasDatos.todas())
            if (ob.nombre.equals("puerto_muelles")) o = ob;
        if (o == null) {
            log.println("Puerto 10p: no esta la obra puerto_muelles; mal 1");
            return;
        }
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        StringBuilder sb = new StringBuilder("Puerto 10p:");
        int mal = 0;
        int[] t = new int[2 * 4096];
        int[] cmp = obraEnMundo(lvl, o, 12, 10, sb);
        if (cmp[2] < cmp[1] || cmp[0] < 100) mal++;
        // lo que pone, contado en toda la obra (en el fichero) y el fuego del faro en el mundo
        java.util.Map<String, Integer> cuenta = new java.util.TreeMap<>();
        int fx = 0, fy = 0, fz = 0;
        for (int x = o.x0; x < o.x0 + o.sx; x++)
            for (int z = o.z0; z < o.z0 + o.sz; z++) {
                int n = o.tramos(x, z, t);
                int y = o.y0;
                for (int k = 0; k < n; k++) {
                    String e = o.paleta[t[2 * k + 1]];
                    for (String clave : new String[]{"brasero_sagrado", "noray", "farola", "madera_gris", "toldo_", "escalera_mano_hierro"})
                        if (e.startsWith("darkcraft:" + clave) && (clave.endsWith("_") || e.length() == ("darkcraft:" + clave).length()
                                || e.charAt(("darkcraft:" + clave).length()) == '[')) {
                            cuenta.merge(clave, t[2 * k], Integer::sum);
                            if (clave.equals("brasero_sagrado")) {
                                fx = x;
                                fy = y;
                                fz = z;
                            }
                        }
                    y += t[2 * k];
                }
            }
        lvl.getChunk(fx >> 4, fz >> 4);
        String fuego = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(lvl.getBlockState(q.set(fx, fy, fz)).getBlock())
                .toString();
        if (!fuego.equals("darkcraft:brasero_sagrado") || cuenta.getOrDefault("noray", 0) < 100
                || cuenta.getOrDefault("farola", 0) < 40) mal++;
        sb.append(" el fuego del faro en ").append(fx).append(",").append(fy).append(",").append(fz).append(": ").append(fuego)
                .append("; en la obra ").append(cuenta).append(";");
        // bloques de Minecraft en cuatro chunks del muelle (salvo aire y agua)
        int mc = 0;
        for (int[] ch : new int[][]{{11160 >> 4, -3800 >> 4}, {11150 >> 4, -3890 >> 4}, {11300 >> 4, -4262 >> 4},
                {11180 >> 4, -4100 >> 4}}) {
            net.minecraft.world.level.chunk.LevelChunk c = lvl.getChunk(ch[0], ch[1]);
            for (int lx = 0; lx < 16; lx++)
                for (int lz = 0; lz < 16; lz++)
                    for (int yy = 40; yy < 130; yy++) {
                        net.minecraft.world.level.block.state.BlockState s = c.getBlockState(q.set(ch[0] * 16 + lx, yy, ch[1] * 16 + lz));
                        String ns = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()).getNamespace();
                        if (ns.equals("minecraft") && !s.isAir() && !s.is(net.minecraft.world.level.block.Blocks.WATER)) mc++;
                    }
        }
        if (mc > 0) mal++;
        sb.append(" bloques de Minecraft: ").append(mc).append(";");
        mal += atajos12h4(lvl, sb);
        sb.append(" mal ").append(mal);
        log.println(sb);
    }

    private static void puerto10o(ServerLevel lvl, PrintWriter log) {
        com.darkcraft.mapa.Terreno T = com.darkcraft.mapa.Terreno.get();
        net.minecraft.core.BlockPos.MutableBlockPos q = new net.minecraft.core.BlockPos.MutableBlockPos();
        StringBuilder sb = new StringBuilder("Puerto 10o:");
        int mal = 0;
        // la tira y las gradas: en el juego, a su altura (y llanas: unos cuantos sitios de cada una)
        int tira = 0, tiraMal = 0, gradas = 0, gradasMal = 0;
        String primeroMal = "";
        java.util.Map<Integer, Integer> porGrada = new java.util.TreeMap<>();
        java.util.Set<Integer> conObra = new java.util.TreeSet<>();
        for (int z = -4150; z <= -3400; z += 25)
            for (int x = 10820; x <= 11240; x += 7) {
                com.darkcraft.mapa.Terreno.Columna c = T.columna(x, z);
                if (c.puerto != com.darkcraft.mapa.Puerto.P_TIRA && c.puerto != com.darkcraft.mapa.Puerto.P_GRADA) continue;
                if (c.cauce || c.poza || c.agua > c.yTop + 1) continue;
                int esperado = c.puerto == com.darkcraft.mapa.Puerto.P_TIRA ? com.darkcraft.mapa.Puerto.TIRA
                        : com.darkcraft.mapa.Puerto.GRADAS[c.grada - 1];
                // (con una obra encima —una casa, una farola, una escalera— no se mira: el suelo de la obra, las calles, si)
                if (obraEncima(x, z, esperado - 1)) {
                    if (c.puerto == com.darkcraft.mapa.Puerto.P_GRADA) conObra.add(c.grada);
                    continue;
                }
                lvl.getChunk(x >> 4, z >> 4);
                // (el suelo: lo primero macizo bajando desde 12 por encima de donde tiene que estar; encima puede haber una
                // planta, y muy arriba, la rama de un arbol de lo alto del acantilado)
                int y = esperado + 12;
                while (y > esperado - 6) {
                    net.minecraft.world.level.block.state.BlockState st = lvl.getBlockState(q.set(x, y - 1, z));
                    // (las hojas y la madera de un arbol de una repisa que cae encima no son el suelo)
                    if (st.isCollisionShapeFullBlock(lvl, q) && !st.is(net.minecraft.tags.BlockTags.LEAVES)
                            && !st.is(net.minecraft.tags.BlockTags.LOGS)) break;
                    y--;
                }
                boolean bien = y == esperado;
                if (!bien && primeroMal.isEmpty())
                    primeroMal = " (el primero mal: " + x + "," + z + " a " + y + ", " + lvl.getBlockState(q.set(x, y - 1, z)) + ")";
                if (c.puerto == com.darkcraft.mapa.Puerto.P_TIRA) {
                    tira++;
                    if (!bien) tiraMal++;
                } else {
                    gradas++;
                    if (!bien) gradasMal++;
                    porGrada.merge(c.grada, 1, Integer::sum);
                }
            }
        java.util.Set<Integer> vistas = new java.util.TreeSet<>(porGrada.keySet());
        vistas.addAll(conObra);
        if (tiraMal > 0 || gradasMal > 0 || tira < 50 || vistas.size() < 9) mal++;
        sb.append(" la tira ").append(tira - tiraMal).append("/").append(tira).append(" a ").append(com.darkcraft.mapa.Puerto.TIRA)
                .append(", las gradas ").append(gradas - gradasMal).append("/").append(gradas).append(" a su altura (")
                .append(vistas.size()).append(" de ").append(com.darkcraft.mapa.Puerto.GRADAS.length).append(" vistas, ")
                .append(conObra.size()).append(" con casas encima)")
                .append(primeroMal).append(";");
        // lo alto: el cerro del castillo y los acantilados del norte y del sur (lo mas alto a 40 del frente)
        com.darkcraft.mapa.Terreno.Columna cc = T.columna((int) com.darkcraft.mapa.Puerto.CASTILLO_X, (int) com.darkcraft.mapa.Puerto.CASTILLO_Z);
        if (cc.yTop + 1 != com.darkcraft.mapa.Puerto.CASTILLO_Y) mal++;
        sb.append(" el castillo a ").append(cc.yTop + 1).append(";");
        int minAc = 9999, maxAc = 0;
        for (int z : new int[]{-6100, -5800, -5500, -5200, -3200, -3000, -2800}) {
            double[] p = com.darkcraft.mapa.Puerto.puntoEn(z);
            com.darkcraft.mapa.Terreno.Columna c = T.columna((int) (p[0] + p[2] * 40), (int) (p[1] + p[3] * 40));
            int alto = c.yTop + 1 - com.darkcraft.mapa.Terreno.MAR;
            minAc = Math.min(minAc, alto);
            maxAc = Math.max(maxAc, alto);
        }
        if (minAc < 150) mal++;
        sb.append(" los acantilados, de ").append(minAc).append(" a ").append(maxAc).append(" sobre el mar;");
        // las cascadas
        int conAgua = 0, cae = 0, fuentes = 0, pozas = 0, conPoza = 0, fugas = 0;
        int[][] lados = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        for (int[] cd : com.darkcraft.mapa.Puerto.CASCADAS) {
            int x = cd[0], z = cd[1];
            lvl.getChunk(x >> 4, z >> 4);
            lvl.getChunk((x + cd[2]) >> 4, (z + cd[3]) >> 4);
            int pie = cd[5] == com.darkcraft.mapa.Morvos.SIN_POZA ? com.darkcraft.mapa.Terreno.MAR : cd[5] + 1;
            net.minecraft.world.level.block.state.BlockState medio = lvl.getBlockState(q.set(x, (pie + cd[4]) / 2, z));
            if (medio.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) conAgua++;
            if (medio.hasProperty(net.minecraft.world.level.block.LiquidBlock.LEVEL)
                    && medio.getValue(net.minecraft.world.level.block.LiquidBlock.LEVEL) == 8) cae++;
            if (lvl.getFluidState(q.set(x + cd[2], cd[4], z + cd[3])).isSource()
                    && lvl.getFluidState(q.set(x, cd[4], z)).isSource()) fuentes++;
            if (cd[5] == com.darkcraft.mapa.Morvos.SIN_POZA) continue;
            conPoza++;
            boolean llena = true;
            for (int a = -5; a <= 5; a++)
                for (int b = -5; b <= 5; b++) {
                    if (Math.hypot(a, b) >= com.darkcraft.mapa.Morvos.RADIO_POZA) continue;
                    q.set(x + a, cd[5], z + b);
                    if (!lvl.getFluidState(q).is(net.minecraft.tags.FluidTags.WATER)) {
                        if (!lvl.getBlockState(q).isCollisionShapeFullBlock(lvl, q)) llena = false;
                        continue;
                    }
                    for (int[] d : lados) {
                        q.set(x + a + d[0], cd[5], z + b + d[1]);
                        net.minecraft.world.level.block.state.BlockState v = lvl.getBlockState(q);
                        if (!v.getFluidState().is(net.minecraft.tags.FluidTags.WATER) && !v.isCollisionShapeFullBlock(lvl, q)) fugas++;
                    }
                }
            if (llena) pozas++;
        }
        int nc = com.darkcraft.mapa.Puerto.CASCADAS.length;
        if (conAgua < nc || cae < nc || fuentes < nc || pozas < conPoza || fugas > 0) mal++;
        sb.append(" cascadas ").append(conAgua).append("/").append(nc).append(" con agua (que cae: ").append(cae).append(", fuentes: ")
                .append(fuentes).append(", pozas llenas: ").append(pozas).append("/").append(conPoza).append(", fugas ").append(fugas)
                .append(", tiene que ser 0);");
        // la del Rio de Hiel: el agua que cae a media altura en todo su ancho, la de arriba y el canal
        int[] rio = com.darkcraft.mapa.Puerto.cascadaRio(T);
        if (rio == null) {
            mal++;
            sb.append(" la cascada del rio: NO ESTA;");
        } else {
            int caeRio = 0;
            for (int k = 0; k < rio[7]; k++) {
                // (el borde de la cascada no es del todo recto: la columna del agua, en una de las cuatro de mas al este)
                for (int a = 0; a < 4; a++) {
                    int x = rio[0] - a, z = rio[1] + k;
                    lvl.getChunk(x >> 4, z >> 4);
                    net.minecraft.world.level.block.state.BlockState v = lvl.getBlockState(q.set(x, (rio[4] + com.darkcraft.mapa.Terreno.MAR) / 2, z));
                    if (v.hasProperty(net.minecraft.world.level.block.LiquidBlock.LEVEL)
                            && v.getValue(net.minecraft.world.level.block.LiquidBlock.LEVEL) == 8) {
                        caeRio++;
                        break;
                    }
                }
            }
            int zm = rio[1] + rio[7] / 2;
            lvl.getChunk((rio[0] - 8) >> 4, zm >> 4);
            lvl.getChunk((rio[0] + 30) >> 4, zm >> 4);
            boolean arriba = lvl.getFluidState(q.set(rio[0] - 8, rio[4], zm)).isSource();
            boolean canal = lvl.getFluidState(q.set(rio[0] + 30, com.darkcraft.mapa.Terreno.MAR - 1, zm)).isSource();
            if (caeRio < rio[7] * 0.8 || !arriba || !canal) mal++;
            sb.append(" la cascada del rio en ").append(rio[0]).append(",").append(zm).append(": ").append(rio[7]).append(" de ancho, cae en ")
                    .append(caeRio).append(", de ").append(rio[4] + 1).append(" a ").append(com.darkcraft.mapa.Terreno.MAR).append(", el rio de arriba ")
                    .append(arriba ? "si" : "NO").append(", el canal ").append(canal ? "si" : "NO").append(";");
        }
        // los biomas del mar de delante (la bahia turquesa, su mar azul) y de lo alto
        String bBahia = lvl.getBiome(q.set(11260, 62, -3700)).unwrapKey().map(k -> k.location().getPath()).orElse("?");
        String bAlta = lvl.getBiome(q.set(11800, 62, -3700)).unwrapKey().map(k -> k.location().getPath()).orElse("?");
        String bAlto = lvl.getBiome(q.set(10700, 250, -3600)).unwrapKey().map(k -> k.location().getPath()).orElse("?");
        if (!bBahia.equals("bahia") || !bAlta.equals("altamar") || !bAlto.equals("puerto")) mal++;
        sb.append(" biomas: delante ").append(bBahia).append(", mas afuera ").append(bAlta).append(", lo alto ").append(bAlto).append(";");
        // y que no haya bloques de Minecraft (salvo el aire y el agua) en unos chunks de la ciudad
        int ajenos = 0;
        long t0 = System.nanoTime();
        int[][] chs = {{11160 >> 4, -3700 >> 4}, {11040 >> 4, -3900 >> 4}, {10960 >> 4, -4080 >> 4}, {10800 >> 4, -4180 >> 4},
                {10020 >> 4, -5880 >> 4}, {10700 >> 4, -4830 >> 4}};
        for (int[] ch : chs) {
            net.minecraft.world.level.chunk.LevelChunk lc = lvl.getChunk(ch[0], ch[1]);
            for (int x = 0; x < 16; x++)
                for (int z = 0; z < 16; z++)
                    for (int y = 40; y < 320; y++) {
                        net.minecraft.world.level.block.state.BlockState v = lc.getBlockState(q.set(ch[0] * 16 + x, y, ch[1] * 16 + z));
                        net.minecraft.resources.ResourceLocation id = net.minecraftforge.registries.ForgeRegistries.BLOCKS.getKey(v.getBlock());
                        if (id != null && id.getNamespace().equals("minecraft") && !v.isAir() && v.getBlock() != net.minecraft.world.level.block.Blocks.WATER)
                            ajenos++;
                    }
        }
        if (ajenos > 0) mal++;
        sb.append(" bloques de Minecraft: ").append(ajenos).append(" (").append((System.nanoTime() - t0) / 1000000).append(" ms);")
                .append(" mal ").append(mal);
        log.println(sb);
    }

    /**
     * La lejania de Distant Horizons (parte 9d): unas secciones de nuestro generador de lo de lejos en sitios y detalles
     * distintos (el arbol aureo, Hondaraiz con sus gigantes, la montana, el mar...), sobre datos de mentira que miran lo
     * mismo que DH.
     */
    private static void lejania9d(PrintWriter log) {
        if (!net.minecraftforge.fml.ModList.get().isLoaded("distanthorizons")) {
            log.println("Lejania 9d: sin Distant Horizons");
            return;
        }
        int[][] sitios = {{600, -1800, 0}, {600, -1800, 2}, {600, -1800, 4}, {300, 9500, 0}, {300, 9500, 1}, {-7866, 7949, 0},
                {-7866, 7949, 3}, {2600, -7400, 2}, {7400, 6800, 1}, {-6000, -7300, 3}, {0, 0, 6}, {-14000, 0, 5}};
        log.println(com.darkcraft.mapa.dh.LejaniaDH.probar(sitios));
    }

    /** Sitios de cada region para la prueba del terreno (parte 9a). */
    private static final Object[][] SITIOS = {
            {"prados", -7000, 7000}, {"hondaraiz", 100, 9900}, {"ecos", -4700, 2500}, {"aurelia", -7600, -400},
            {"sauceluto", -8900, -4600}, {"cefiro", -10200, 3500}, {"altiplano", -1400, -2600}, {"corazon", 600, -1800},
            {"lithar", -3900, -4400}, {"fragua", -6000, -7600}, {"yermo", -9400, -7800}, {"ferrogris", -1000, -6000},
            {"cumbres", 2600, -7400}, {"escarcha", 7800, -8800}, {"paramo", 6600, 1800}, {"puerto", 7600, -3600},
            {"vael", 3800, -1400}, {"cienaga", 7400, 6800}, {"brezales", 1800, 5400}, {"dientes", 0, -11300},
    };

    /**
     * El terreno (fase 2, parte 9a): que el mundo sea el continente, lo que tarda en hacerse un chunk de cada region y que no
     * haya ningun bloque de Minecraft (salvo el aire, el agua y la lava); lo de arriba de cada sitio comparado con el
     * generador; y el dibujo del continente entero ({@code mapa_terreno.png}) y de unos trozos bloque a bloque.
     */
    private static void mapa9a(ServerLevel lvl, PrintWriter log, File out) throws Exception {
        net.minecraft.world.level.chunk.ChunkGenerator gen = lvl.getChunkSource().getGenerator();
        log.println("Mapa 9a: generador " + gen.getClass().getSimpleName() + " (biomas " + gen.getBiomeSource().getClass().getSimpleName()
                + "), mundo de " + lvl.getMinBuildHeight() + " a " + (lvl.getMaxBuildHeight() - 1) + ", aparicion "
                + lvl.getSharedSpawnPos().toShortString() + ", borde " + (int) lvl.getWorldBorder().getSize());
        if (!(gen instanceof com.darkcraft.mapa.GeneradorContinente)) {
            log.println("Mapa 9a: ERROR el mundo no es el continente");
            return;
        }
        java.util.Map<String, Integer> deMinecraft = new java.util.TreeMap<>();
        java.util.Map<String, Integer> biomas = new java.util.TreeMap<>();
        long t0 = System.nanoTime();
        int chunks = 0;
        for (Object[] s : SITIOS) {
            int x = (Integer) s[1], z = (Integer) s[2];
            for (int dx = 0; dx < 2; dx++)
                for (int dz = 0; dz < 2; dz++) {
                    net.minecraft.world.level.chunk.LevelChunk ch = lvl.getChunk((x >> 4) + dx, (z >> 4) + dz);
                    chunks++;
                    for (net.minecraft.world.level.chunk.LevelChunkSection sec : ch.getSections()) {
                        if (sec.hasOnlyAir()) continue;
                        sec.getStates().count((st, n) -> {
                            net.minecraft.world.level.block.Block b = st.getBlock();
                            if (b == net.minecraft.world.level.block.Blocks.AIR || b == net.minecraft.world.level.block.Blocks.WATER
                                    || b == net.minecraft.world.level.block.Blocks.LAVA) return;
                            net.minecraft.resources.ResourceLocation id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(b);
                            if (!id.getNamespace().equals(DarkCraftMod.MODID)) deMinecraft.merge(id.toString(), n, Integer::sum);
                        });
                    }
                }
        }
        long ms = (System.nanoTime() - t0) / 1_000_000;
        log.println("Mapa 9a: " + chunks + " chunks de " + SITIOS.length + " sitios en " + ms + " ms (" + (ms / Math.max(1, chunks))
                + " ms cada uno, con los de alrededor); bloques de Minecraft (sin aire, agua ni lava): "
                + (deMinecraft.isEmpty() ? "0" : deMinecraft.toString()));
        com.darkcraft.mapa.Terreno T = com.darkcraft.mapa.Terreno.get();
        int malos = 0;
        for (Object[] s : SITIOS) {
            int x = (Integer) s[1], z = (Integer) s[2];
            com.darkcraft.mapa.Terreno.Columna c = T.columna(x, z);
            // lo que hay en el mundo en la altura del suelo del generador (encima puede haber un arbol)
            net.minecraft.world.level.block.state.BlockState st = lvl.getBlockState(new net.minecraft.core.BlockPos(x, c.yTop, z));
            String id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()).toString();
            int arriba = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, x, z);
            String bioma = lvl.getBiome(new net.minecraft.core.BlockPos(x, c.yTop + 1, z)).unwrapKey().map(k -> k.location().getPath()).orElse("?");
            biomas.merge(bioma, 1, Integer::sum);
            boolean bien = id.equals(com.darkcraft.mapa.Terreno.MATERIALES[c.arriba]);
            if (!bien) malos++;
            log.println("  " + s[0] + " (" + x + ", " + z + "): " + T.describir(x, z) + " | en el mundo: " + id + " a " + c.yTop
                    + ", lo mas alto a " + arriba + ", bioma " + bioma + (bien ? "" : "  <-- NO CASA"));
        }
        log.println("Mapa 9a: sitios que no casan con el generador: " + malos + "; biomas " + biomas);
        t0 = System.nanoTime();
        com.darkcraft.mapa.DibujoMapa D = new com.darkcraft.mapa.DibujoMapa(T, null);
        javax.imageio.ImageIO.write(D.general(0.05), "png", new File(out, "mapa_terreno.png"));
        int[][] trozos = {{-7900, 7300}, {-4300, 600}, {7300, -3900}, {2300, -7700}, {-6300, -7900}, {7100, 6500}};
        for (int i = 0; i < trozos.length; i++)
            javax.imageio.ImageIO.write(D.trozo(trozos[i][0], trozos[i][1], 512), "png", new File(out, "mapa_trozo_" + (i + 1) + ".png"));
        log.println("Mapa 9a: dibujos (mapa_terreno.png y " + trozos.length + " trozos) en " + (System.nanoTime() - t0) / 1_000_000 + " ms");
    }

    private static void bloques8b(MinecraftServer server, ServerLevel m, PrintWriter log) {
        int sinBotin = 0, malEtiqueta = 0, malSuelta = 0, n = 0, rompibles = 0, conBotin = 0;
        java.util.List<String> malos = new java.util.ArrayList<>();
        net.minecraft.world.item.ItemStack pico = new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_PICKAXE);
        net.minecraft.core.BlockPos pos = new net.minecraft.core.BlockPos(0, 300, 0);
        for (String id : com.darkcraft.bloques.Bloques.ids()) {
            n++;
            net.minecraft.world.level.block.Block b = com.darkcraft.bloques.Bloques.de(id);
            if (server.getLootData().getLootTable(b.getLootTable()) == net.minecraft.world.level.storage.loot.LootTable.EMPTY) {
                sinBotin++;
                if (malos.size() < 6) malos.add("sin botin " + id);
            }
            net.minecraft.world.level.block.state.BlockState st = b.defaultBlockState();
            boolean etiq = !(id.endsWith("_muro") && !st.is(net.minecraft.tags.BlockTags.WALLS))
                    && !(id.endsWith("_escalera") && !st.is(net.minecraft.tags.BlockTags.STAIRS))
                    && !(id.endsWith("_losa") && !st.is(net.minecraft.tags.BlockTags.SLABS))
                    && !(id.endsWith("_valla") && !(st.is(net.minecraft.tags.BlockTags.FENCES) && st.is(net.minecraft.tags.BlockTags.WOODEN_FENCES)))
                    && !(id.endsWith("_cancela") && !st.is(net.minecraft.tags.BlockTags.FENCE_GATES))
                    && !(id.endsWith("_puerta") && !st.is(net.minecraft.tags.BlockTags.DOORS))
                    && !(id.endsWith("_trampilla") && !st.is(net.minecraft.tags.BlockTags.TRAPDOORS))
                    && (st.is(net.minecraft.tags.BlockTags.MINEABLE_WITH_PICKAXE) || st.is(net.minecraft.tags.BlockTags.MINEABLE_WITH_AXE)
                    || st.is(net.minecraft.tags.BlockTags.MINEABLE_WITH_SHOVEL) || st.is(net.minecraft.tags.BlockTags.MINEABLE_WITH_HOE));
            if (!etiq) {
                malEtiqueta++;
                if (malos.size() < 6) malos.add("etiquetas " + id);
            }
            if (b instanceof com.darkcraft.bloques.Rompible) {
                // lo que se rompe (parte 8k): su botin es al azar (muchas veces nada) y nunca se suelta a si mismo
                rompibles++;
                for (int k = 0; k < 40; k++) {
                    java.util.List<net.minecraft.world.item.ItemStack> sale = net.minecraft.world.level.block.Block.getDrops(st, m, pos, null, null, pico);
                    if (!sale.isEmpty()) conBotin++;
                    for (net.minecraft.world.item.ItemStack it : sale)
                        if (it.getItem() == b.asItem()) {
                            malSuelta++;
                            if (malos.size() < 6) malos.add("se suelta a si mismo " + id);
                        }
                }
                continue;
            }
            if (id.endsWith("_losa"))
                st = st.setValue(net.minecraft.world.level.block.SlabBlock.TYPE, net.minecraft.world.level.block.state.properties.SlabType.DOUBLE);
            java.util.List<net.minecraft.world.item.ItemStack> sale = net.minecraft.world.level.block.Block.getDrops(st, m, pos, null, null, pico);
            int quiere = id.endsWith("_losa") ? 2 : 1;
            if (sale.size() != 1 || sale.get(0).getItem() != b.asItem() || sale.get(0).getCount() != quiere) {
                malSuelta++;
                if (malos.size() < 6) malos.add("suelta " + id + " " + sale);
            }
        }
        log.println("Bloques 8b: " + n + " bloques de " + com.darkcraft.bloques.CatalogoBloques.MATERIALES.length + " materiales; sin botin "
                + sinBotin + ", etiquetas mal " + malEtiqueta + ", sueltan mal " + malSuelta + "; rompibles " + rompibles + " (de "
                + rompibles * 40 + " roturas, con botin " + conBotin + ")" + (malos.isEmpty() ? "" : " | " + malos));
    }

}
