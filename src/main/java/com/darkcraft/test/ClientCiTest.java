package com.darkcraft.test;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.client.Lejania;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.GameType;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.io.File;
import java.io.FileWriter;
import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/**
 * Prueba automatica del CLIENTE (solo en la CI, con -Ddarkcraft.ciClient=true): abre el mundo que dejo la prueba del
 * servidor (plano), monta el muestrario de los bloques en lo alto, saca las capturas y cierra el juego. Informe en
 * {@code ci-cliente/informe_cliente.txt} (la linea "Dentro del mundo" la busca {@code ci/cliente/lanzar.sh}).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, value = Dist.CLIENT)
public final class ClientCiTest {
    private ClientCiTest() {}

    public static final boolean ON = Boolean.getBoolean("darkcraft.ciClient");
    private static final int LIMIT = 144 * 60 * 20;

    private static boolean loading, done;
    private static int ticks, inGame = -1, frames, fps;
    /** Mientras el servidor monta el muestrario (unos segundos), el plan se para: si no, las primeras capturas salian vacias. */
    private static volatile boolean esperaServidor;
    private static long fpsT;
    private static PrintWriter log;
    private static final List<Step> steps = new ArrayList<>();
    private static int next;
    private static int base;

    private record Step(int at, String what, Consumer<Minecraft> run) {}

    private static void log(String s) {
        try {
            if (log == null) {
                File d = new File(net.minecraftforge.fml.loading.FMLPaths.GAMEDIR.get().toFile(), "ci-cliente");
                d.mkdirs();
                log = new PrintWriter(new FileWriter(new File(d, "informe_cliente.txt")), true);
            }
            log.println(String.format("[%6.1f s] %s", ticks / 20f, s));
        } catch (Exception ex) {
            DarkCraftMod.LOGGER.error("[CI cliente] no se puede escribir el informe", ex);
        }
        DarkCraftMod.LOGGER.info("[CI cliente] {}", s);
    }

    /**
     * Una captura para el momento justo: se hace al acabar de dibujar el primer fotograma en que se cumple {@code capturaCuando}
     * (con la fraccion del tick de ese fotograma) y entonces se llama a {@code capturaHecha} (que la hace). Desde un tick, la
     * captura es el ultimo fotograma dibujado: con pocos fotogramas por segundo, de hasta 3 ticks antes (en la build 177 el
     * hacha de un critico salia todavia en alto).
     */
    private static java.util.function.Predicate<Float> capturaCuando;
    private static Consumer<Float> capturaHecha;

    @SubscribeEvent
    public static void onRender(TickEvent.RenderTickEvent e) {
        if (!ON) return;
        if (e.phase == TickEvent.Phase.END) {
            if (capturaCuando != null && !done && capturaCuando.test(e.renderTickTime)) {
                Consumer<Float> hecha = capturaHecha;
                capturaCuando = null;
                capturaHecha = null;
                if (hecha != null) hecha.accept(e.renderTickTime);
            }
            return;
        }
        frames++;
        long now = System.currentTimeMillis();
        if (now - fpsT >= 1000) {
            fps = frames;
            frames = 0;
            fpsT = now;
        }
    }

    @SubscribeEvent
    public static void onTick(TickEvent.ClientTickEvent e) {
        if (!ON || done || e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        ticks++;
        try {
            if (ticks > LIMIT) {
                log("TIEMPO AGOTADO: se cierra el juego");
                finish(mc);
                return;
            }
            if ((mc.level == null || mc.player == null) && inGame < 0) {
                if (!loading && mc.screen instanceof TitleScreen && ticks > 40) {
                    loading = true;
                    log("Pantalla de titulo: abriendo el mundo 'darkcraft'");
                    lejaniaAlEmpezar();
                    mc.createWorldOpenFlows().loadLevel(mc.screen, "darkcraft");
                } else if (loading && mc.screen instanceof net.minecraft.client.gui.screens.ConfirmScreen cs && ticks % 40 == 0) {
                    // por si el juego pregunta algo al abrir el mundo (los ajustes "experimentales"): si
                    for (net.minecraft.client.gui.components.events.GuiEventListener l : cs.children())
                        if (l instanceof net.minecraft.client.gui.components.Button b) {
                            log("pregunta al abrir el mundo (" + cs.getTitle().getString() + "): se pulsa '" + b.getMessage().getString() + "'");
                            b.onPress();
                            break;
                        }
                } else if (ticks % 200 == 0) {
                    log("esperando... pantalla=" + (mc.screen == null ? "ninguna" : mc.screen.getClass().getName()));
                }
                return;
            }
            if (inGame < 0) {
                inGame = ticks;
                log("Dentro del mundo");
                plan();
            }
            if (esperaServidor) {
                inGame++;
                if (mc.player != null && mc.player.isCreative()) mc.player.getAbilities().flying = true;
                return;
            }
            int t = ticks - inGame;
            // en creativo, siempre volando: si no, al tocar el suelo deja de volar y en el siguiente salto a lo alto (donde
            // esta el muestrario) se cae y las capturas salen vacias
            if (mc.player != null && mc.player.isCreative()) mc.player.getAbilities().flying = true;
            while (next < steps.size() && t >= steps.get(next).at) {
                Step s = steps.get(next++);
                // (los que empiezan por "·", sin apuntar: los que miran algo cada tick)
                if (!s.what.startsWith("·"))
                    log(s.what + "  | fps=" + fps + " | " + (mc.level != null ? mc.levelRenderer.getChunkStatistics() : "fuera del mundo"));
                s.run.accept(mc);
            }
        } catch (Throwable ex) {
            log("ERROR: " + ex);
            DarkCraftMod.LOGGER.error("[CI cliente] fallo", ex);
            finish(mc);
        }
    }

    /**
     * El plan de la prueba ({@code -Ddarkcraft.ciPlan}): "completo" (todo, tambien Luz Áurea) o "shader" (solo Luz Áurea en
     * unos sitios, para probar el shader deprisa: se lanza a mano, {@code gh workflow run build.yml -f plan=shader}).
     */
    private static final String PLAN = System.getProperty("darkcraft.ciPlan", "completo");
    /**
     * Si las partes de antes (el mapa, el tiempo, la cienaga) sacan sus capturas con el shader. En el plan completo, no: cada vez
     * que se enciende el shader el juego por software (llvmpipe) compila todos sus programas otra vez y, a la quinta o sexta, se
     * caia (SIGSEGV en libgallium; builds 56 y 59). Ahi el shader se enciende una sola vez, al final (Luz Aurea, la prision y
     * los sitios con Luz Aurea).
     */
    private static final boolean SHADER_SUELTO = !PLAN.equals("completo");
    /** En el plan "sitios:<trozo>", el trozo del nombre de los sitios que se ven (vacio: todos). */
    private static String FILTRO_SITIOS = "";
    /**
     * En el plan completo, los sitios se ven de uno en N, y cada build otra ronda (el numero de la build, de
     * {@code -Ddarkcraft.ciRun}): con todos (y las dos pasadas, sin shaders y con Luz Áurea) ya no cabia en el tiempo de la prueba
     * (en la build 99 se corto en el sitio 45 de la segunda pasada). N es lo que haga falta para que en cada pasada se vean como
     * mucho 36 (y por lo menos de tres en tres): con 142 sitios y de tres en tres, la build 113 acabo a los 140 minutos de los 144.
     * Cada parte prueba los suyos enteros con "sitios:<trozo>".
     */
    private static int muestraSitios(int cuantos) {
        return Math.max(3, (cuantos + 35) / 36);
    }

    private static int rondaSitios(int muestra) {
        return Math.floorMod(Integer.getInteger("darkcraft.ciRun", 0), muestra);
    }

    /** Lo que se hace, en orden: el muestrario de los bloques y cerrar. */
    private static void plan() {
        steps.clear();
        next = 0;
        particulaCharco();
        if (PLAN.equals("shader")) {
            log("Plan: solo el shader");
            int fin = luzAurea(20);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("prision")) {
            log("Plan: la Prision de Carcava");
            int fin = prision(20);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("bloques") || PLAN.startsWith("bloques:")) {
            // ("bloques:<id>": el muestrario entero, pero las capturas solo de los bloques desde ese; mas deprisa)
            String desde = PLAN.startsWith("bloques:") ? PLAN.substring(8) : "";
            log("Plan: los bloques" + (desde.isEmpty() ? "" : ", las capturas desde " + desde));
            int fin = bloquesDesde(20, desde);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("combate")) {
            log("Plan: el combate (parte 13a: la camara en tercera persona, fijar al enemigo, los ajustes, el cuerpo, la espada, la defensa y las armas)");
            int fin = combate13a(20, true);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("enemigos")) {
            log("Plan: los enemigos (parte 13b: el soldado hueco, su pelea y los criticos; parte 13c: el caballero acorazado; 13d: el"
                    + " aldeano enloquecido; 13e: los tiradores; 13f: el verdugo y el carcelero; 13g: el perro de guerra; 13h: el"
                    + " caballero gigante; 13i: el Segador)");
            int fin = enemigos13b(20, true);
            fin = pelea13b2(fin + 20, true);
            fin = critico13b3(fin + 20, true);
            fin = caballero13c1(fin + 20, true);
            fin = caballero13c2(fin + 20, true);
            fin = aldeano13d1(fin + 20, true);
            fin = aldeano13d2(fin + 20, true);
            fin = tirador13e1(fin + 20, true);
            fin = tirador13e2(fin + 20, true);
            fin = ballestero13e2b(fin + 20, true);
            fin = verdugo13f1(fin + 20, true);
            fin = verdugo13f2a(fin + 20, true);
            fin = carcelero13f2b(fin + 20, true);
            fin = perro13g1(fin + 20, true);
            fin = perro13g2(fin + 20, true);
            fin = gigante13h1(fin + 20, true);
            fin = gigante13h2(fin + 20, true);
            fin = segador13i1(fin + 20, true);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("minijefes")) {
            log("Plan: los minijefes (parte 13i: el Segador: su cuerpo, la guadana y como se mueve)");
            int fin = segador13i1(20, true);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("gigantes")) {
            log("Plan: el caballero gigante (parte 13h: su cuerpo, la alabarda, como se mueve, sus pasos y su pelea)");
            int fin = gigante13h1(20, true);
            fin = gigante13h2(fin + 20, true);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("perros")) {
            log("Plan: el perro de guerra (parte 13g: su cuerpo, como se mueve y su pelea)");
            int fin = perro13g1(20, true);
            fin = perro13g2(fin + 20, true);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("tiradores")) {
            log("Plan: los tiradores huecos (parte 13e: el ballestero y el arquero: su cuerpo, sus armas, como se mueven y los disparos)");
            int fin = tirador13e1(20, true);
            fin = tirador13e2(fin + 20, true);
            fin = ballestero13e2b(fin + 20, true);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("verdugos")) {
            log("Plan: el verdugo y el carcelero (parte 13f: sus cuerpos, sus armas, como se mueven y sus peleas)");
            int fin = verdugo13f1(20, true);
            fin = verdugo13f2a(fin + 20, true);
            fin = carcelero13f2b(fin + 20, true);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("aldeanos")) {
            log("Plan: el aldeano enloquecido (parte 13d: su cuerpo, sus armas, como se mueve y su pelea)");
            int fin = aldeano13d1(20, true);
            fin = aldeano13d2(fin + 20, true);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("caballeros")) {
            log("Plan: el caballero acorazado (parte 13c: su cuerpo y su pelea)");
            int fin = caballero13c1(20, true);
            fin = caballero13c2(fin + 20, true);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        if (PLAN.equals("sitios") || PLAN.startsWith("sitios:")) {
            // ("sitios:<trozo>": solo los sitios cuyo nombre lleva ese trozo, p. ej. "sitios:aureo"; o alguno de varios separados por
            // "+", "sitios:puertas+fauna_viejo" —con comas no: portablemc parte por ellas los argumentos de Java—; mas deprisa)
            FILTRO_SITIOS = PLAN.startsWith("sitios:") ? PLAN.substring(7) : "";
            log("Plan: los sitios nuevos (parte 10g en adelante)" + (FILTRO_SITIOS.isEmpty() ? "" : ", solo los de \"" + FILTRO_SITIOS + "\""));
            int fin = sitios10(20, 0, 2);
            atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
            return;
        }
        // (parte 13a) la camara de tercera persona, fijar y los ajustes, donde aparece el jugador (sin el castillo: es corto)
        int fin = combate13a(20, false);
        // (los enemigos, sin el castillo, en un suelo llano grande: donde aparece el jugador, los de lejos quedaban en lo alto de un
        // arbol o detras de una loma y no le veian —en la build 197 fallaban la pelea del soldado, la del caballero, la del aldeano y
        // los tiradores—; antes de cada prueba, el jugador vuelve al medio)
        fin = arena(fin + 20);
        fin = enemigos13b(fin + 10, false);
        fin = pelea13b2(arena(fin + 10) + 10, false);
        fin = critico13b3(arena(fin + 10) + 10, false);
        fin = caballero13c1(arena(fin + 10) + 10, false);
        fin = caballero13c2(arena(fin + 10) + 10, false);
        fin = aldeano13d1(arena(fin + 10) + 10, false);
        fin = aldeano13d2(arena(fin + 10) + 10, false);
        fin = tirador13e1(arena(fin + 10) + 10, false);
        fin = tirador13e2(arena(fin + 10) + 10, false);
        fin = ballestero13e2b(arena(fin + 10) + 10, false);
        fin = verdugo13f1(arena(fin + 10) + 10, false);
        fin = verdugo13f2a(arena(fin + 10) + 10, false);
        fin = carcelero13f2b(arena(fin + 10) + 10, false);
        fin = perro13g1(arena(fin + 10) + 10, false);
        fin = perro13g2(arena(fin + 10) + 10, false);
        fin = gigante13h1(arena(fin + 10) + 10, false);
        fin = gigante13h2(arena(fin + 10) + 10, false);
        fin = segador13i1(arena(fin + 10) + 10, false);
        fin = bloques8b(fin + 20);
        base = 0;
        fin = mapa9a(fin + 20);
        fin = cielos9e(fin + 20);
        fin = simas9f(fin + 20);
        fin = tiempo9g(fin + 20);
        fin = cienaga9k(fin + 20);
        // los sitios sin shaders y, despues, todo lo del shader seguido (se enciende una vez)
        fin = sitios10(fin + 20, 0, 1);
        if (Lejania.hayOculus()) {
            fin = luzAurea(fin + 20);
            fin = prision(fin + 20);
            fin = sitios10(fin + 20, 1, 2);
            atTicks(fin + 10, "Luz Aurea: sin shaders otra vez", m -> log("  luz aurea: " + Lejania.shaders(false)));
            fin += 30;
        }
        fin = lejania9d(fin + 20);
        atTicks(fin + 20, "Fin de la prueba", ClientCiTest::finish);
    }

    /**
     * Las particulas del suelo encharcado (las que salen al correr por encima): pedian el color de la lamina con un tinte que
     * el juego no conocia y el juego se cerraba (informe del usuario del 29-11-2026). Aqui se crea una a mano.
     */
    private static void particulaCharco() {
        Minecraft mc = Minecraft.getInstance();
        try {
            var st = com.darkcraft.bloques.Bloques.de("hierba_pantano_encharcada").defaultBlockState();
            var pos = mc.player.position();
            mc.particleEngine.createParticle(new net.minecraft.core.particles.BlockParticleOption(
                    net.minecraft.core.particles.ParticleTypes.BLOCK, st), pos.x, pos.y, pos.z, 0, 0, 0);
            log("Particula del suelo encharcado: ok");
        } catch (Throwable t) {
            log("Particula del suelo encharcado: FALLO " + t);
        }
    }

    /** Las versiones de Distant Horizons, Oculus y Embeddium (van dentro del jar) y, para la prueba, sin shaders ni lejania. */
    private static void lejaniaAlEmpezar() {
        log("Mods dentro de Dark Craft: distanthorizons " + Lejania.version("distanthorizons") + ", oculus " + Lejania.version("oculus")
                + ", embeddium " + Lejania.version("embeddium"));
        log("  al arrancar: " + Lejania.resumenDH());
        log("  al arrancar: " + Lejania.resumenOculus());
        if (Lejania.hayOculus()) log("  para la prueba: " + Lejania.shaders(false));
        if (Lejania.hayDH()) log("  para la prueba: " + Lejania.dhPoner(false, "graphics", "renderingEnabled") + ", "
                + Lejania.dhPoner(false, "worldGenerator", "enableDistantWorldGeneration") + " -> " + Lejania.resumenDH());
    }

    private static void server(Minecraft mc, Consumer<ServerPlayer> r) {
        MinecraftServer srv = mc.getSingleplayerServer();
        if (srv == null) {
            log("sin servidor integrado");
            return;
        }
        srv.execute(() -> {
            try {
                ServerPlayer sp = srv.getPlayerList().getPlayers().get(0);
                r.accept(sp);
            } catch (Throwable ex) {
                log("ERROR en el servidor: " + ex);
                DarkCraftMod.LOGGER.error("[CI cliente] fallo en el servidor", ex);
            }
        });
    }

    /** La memoria que se usa (y la que hay) y los chunks cargados en el servidor y en el cliente. */
    private static String memoria(Minecraft m) {
        Runtime rt = Runtime.getRuntime();
        long usada = (rt.totalMemory() - rt.freeMemory()) >> 20, max = rt.maxMemory() >> 20;
        MinecraftServer srv = m.getSingleplayerServer();
        int servidor = srv == null ? -1 : srv.overworld().getChunkSource().getLoadedChunksCount();
        int cliente = m.level == null ? -1 : m.level.getChunkSource().getLoadedChunksCount();
        return "memoria " + usada + "/" + max + " MB, chunks " + servidor + " (servidor) y " + cliente + " (cliente)";
    }

    private static void shot(Minecraft mc, String name) {
        try {
            Consumer<net.minecraft.network.chat.Component> msg = c -> {};
            net.minecraft.client.Screenshot.grab(mc.gameDirectory, name + ".png", mc.getMainRenderTarget(), msg);
            log("captura " + name);
        } catch (Throwable ex) {
            log("captura " + name + " fallida: " + ex);
        }
    }

    private static void atTicks(int t, String what, Consumer<Minecraft> r) {
        steps.add(new Step(base + t, what, r));
    }

    private static void enPrimeraPersona(Minecraft m) {
        m.setCameraEntity(m.player);
        m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
        m.options.hideGui = false;
    }

    private static void finish(Minecraft mc) {
        if (done) return;
        done = true;
        log("Cerrando el juego");
        if (log != null) log.close();
        mc.stop();
    }

    // ------------------------------------------------------------------ el terreno (fase 2, parte 9a)

    /** Un sitio desde el que mirar: la camara (x, z, alto: sobre el suelo si es menor de 1000), a donde mira y lo que baja la vista. */
    private record Mirador(String nombre, double x, double z, double alto, double mx, double mz, float abajo) {}

    private static final Mirador[] MIRADORES = {
            new Mirador("prados_inicio", Double.NaN, 0, 1.6, 0, 0, 2f),
            new Mirador("prados_alto", -6500, 6300, 60, -3000, 3000, 12f),
            new Mirador("lago_aurelia", -7200, 60, 22, -7200, -600, 4f),
            new Mirador("cantil_ecos", -4080, 850, 4, -3954, 724, -22f),
            new Mirador("subida_ecos", -3900, 1200, 3, -3300, 500, -6f),
            new Mirador("cascada_orvanne", -5150, -1760, 20, -5095, -1900, -10f),
            new Mirador("altiplano", -1800, -2000, 4, 600, -1800, 0f),
            new Mirador("corazon_aureo", 820, -1560, 25, 600, -1800, 8f),
            new Mirador("arbol_raices", 900, -1500, 60, 600, -1800, -25f),
            new Mirador("arbol_copa", 600, -1260, 1500, 600, -1800, -12f),
            new Mirador("lithar", -3500, -4000, 4, -3900, -4600, 2f),
            new Mirador("monte_fragua", -6000, -7260, 25, -6000, -7600, 18f),
            new Mirador("crater", -6000, -7480, 80, -6000, -7600, 60f),
            new Mirador("ferrogris", -1200, -5600, 4, 1000, -8000, -12f),
            new Mirador("cumbres", 2500, -7100, 70, 2600, -7600, 6f),
            new Mirador("escarcha", 7700, -8120, 12, 7700, -8800, 6f),
            new Mirador("paramo", 5600, 2400, 5, 8000, 1000, 2f),
            new Mirador("puerto", 11470, -3560, 30, 10980, -3950, -6f),
            new Mirador("vael", 3500, -1000, 4, 4200, -2000, 0f),
            new Mirador("cienaga", 7000, 6400, 4, 7800, 7200, 4f),
            new Mirador("brezales", 1500, 5000, 5, 2300, 6000, 2f),
            new Mirador("hondaraiz", 300, 9500, 140, 300, 10300, 24f),
            new Mirador("agujas_cefiro", -9400, 3000, 90, -11000, 3200, 4f),
            new Mirador("sauceluto", -8610, -4300, 14, -8610, -4600, 10f),
            new Mirador("dientes", 0, -10700, 50, 0, -11300, -6f),
    };

    /**
     * El terreno (parte 9a): en cada mirador (de dia, sin la mano ni la barra) se espera a que se cargue el terreno de alrededor
     * y se saca {@code cliente_mapa<NN>_<nombre>}; antes y despues se ve cuanto hay a la vista. Con la vista a 12 chunks (sin la
     * lejania de Distant Horizons).
     */
    private static int mapa9a(int t0) {
        int t = t0;
        atTicks(t, "Mapa 9a: el terreno de las Tierras Veladas", m -> {
            // 12 (con 16, en la build 11 el recorrido acabo sin memoria: el servidor, lento, no soltaba los chunks de antes)
            m.options.renderDistance().set(12);
            m.options.hideGui = true;
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                // de dia todo el recorrido (si no, a la mitad se hacia de noche)
                lvl.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DAYLIGHT).set(false, lvl.getServer());
                lvl.setDayTime(4500);
                log("  mapa 9a: generador " + lvl.getChunkSource().getGenerator().getClass().getSimpleName() + ", mundo de "
                        + lvl.getMinBuildHeight() + " a " + (lvl.getMaxBuildHeight() - 1) + ", aparicion "
                        + lvl.getSharedSpawnPos().toShortString() + ", borde " + (int) lvl.getWorldBorder().getSize());
            });
        });
        t += 10;
        for (int i = 0; i < MIRADORES.length; i++) {
            final Mirador v = MIRADORES[i];
            final int n = i + 1;
            atTicks(t, "Mapa 9a: " + v.nombre(), m -> server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                com.darkcraft.mapa.Terreno T = com.darkcraft.mapa.Terreno.get();
                double x = v.x(), z = v.z(), y;
                float yaw;
                if (Double.isNaN(x)) {
                    float[] mirada = {0};
                    BlockPos p = com.darkcraft.mapa.RegistroMapa.aparicion(mirada);
                    x = p.getX() + 0.5;
                    z = p.getZ() + 0.5;
                    y = p.getY() + v.alto();
                    yaw = mirada[0];
                } else {
                    com.darkcraft.mapa.Terreno.Columna c = T.columna((int) Math.floor(x), (int) Math.floor(z));
                    y = v.alto() >= 1000 ? v.alto() : com.darkcraft.mapa.Terreno.cima(c) + 1 + v.alto();
                    yaw = (float) Math.toDegrees(Math.atan2(-(v.mx() - x), v.mz() - z));
                }
                sp.setInvisible(true);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                lvl.setDayTime(4500);
                sp.teleportTo(lvl, x, y, z, yaw, v.abajo());
                log("  mapa 9a: " + v.nombre() + " en " + (int) x + "," + (int) y + "," + (int) z + ": " + T.describir((int) x, (int) z));
            }));
            atTicks(t + 700, "captura: el terreno, " + v.nombre(), m -> {
                log("  mapa 9a: a la vista " + m.levelRenderer.getChunkStatistics() + "; " + memoria(m) + "; saltos de agua (cascadas) "
                        + com.darkcraft.client.mapa.Cascadas.saltos());
                shot(m, String.format(java.util.Locale.ROOT, "cliente_mapa%02d_%s", n, v.nombre()));
            });
            t += 710;
        }
        // con el shader (Complementary, el que pone el instalador): el principio y el cantil
        if (Lejania.hayOculus() && SHADER_SUELTO) {
            atTicks(t, "Mapa 9a: con shaders", m -> log("  mapa 9a: " + Lejania.shaders(true)));
            t += 20;
            for (int i : new int[]{0, 3}) {
                final Mirador v = MIRADORES[i];
                atTicks(t, "Mapa 9a (shaders): " + v.nombre(), m -> server(m, sp -> {
                    double x = v.x(), z = v.z(), y;
                    float yaw;
                    if (Double.isNaN(x)) {
                        float[] mirada = {0};
                        BlockPos p = com.darkcraft.mapa.RegistroMapa.aparicion(mirada);
                        x = p.getX() + 0.5;
                        z = p.getZ() + 0.5;
                        y = p.getY() + v.alto();
                        yaw = mirada[0];
                    } else {
                        com.darkcraft.mapa.Terreno.Columna c = com.darkcraft.mapa.Terreno.get().columna((int) Math.floor(x), (int) Math.floor(z));
                        y = com.darkcraft.mapa.Terreno.cima(c) + 1 + v.alto();
                        yaw = (float) Math.toDegrees(Math.atan2(-(v.mx() - x), v.mz() - z));
                    }
                    sp.serverLevel().setDayTime(4500);
                    sp.teleportTo(sp.serverLevel(), x, y, z, yaw, v.abajo());
                }));
                atTicks(t + 700, "captura: con shaders, " + v.nombre(), m -> shot(m, "cliente_mapa_shader_" + v.nombre()));
                t += 710;
            }
            atTicks(t, "Mapa 9a: sin shaders otra vez", m -> log("  mapa 9a: " + Lejania.shaders(false)));
            t += 20;
        }
        return t;
    }

    // ------------------------------------------------------------------ los cielos (fase 2, parte 9e)

    /** Un cielo que mirar: el sitio (como un mirador), la hora del dia (0 amanece, 6000 mediodia, 18000 medianoche). */
    private record CieloDe(String nombre, double x, double z, double alto, double mx, double mz, float abajo, int hora) {}

    private static final CieloDe[] CIELOS = {
            new CieloDe("prados_dia_arbol", Double.NaN, 0, 2, 0, 0, -6f, 6000),
            new CieloDe("prados_noche_arbol", Double.NaN, 0, 2, 0, 0, -10f, 16500),
            new CieloDe("escarcha_noche", 7700, -8120, 20, 7700, -9200, -32f, 18000),
            new CieloDe("paramo_dia", 6600, 1800, 12, 7600, 1800, -55f, 6000),
            new CieloDe("paramo_noche", 6600, 1800, 12, 7600, 1800, -40f, 17000),
            new CieloDe("vael_mediodia", 3800, -1400, 24, 4800, -1400, -18f, 6000),
            new CieloDe("aurelia_luna", -7200, 60, 22, -5000, 60, -14f, 14200),
            new CieloDe("fragua_cielo", -6000, -7000, 30, -6000, -7600, -12f, 7000),
            // las estrellas fugaces (parte 10e): una quieta delante de la camara en los Prados de noche, en la nieve y en Vael
            new CieloDe("prados_fugaz", Double.NaN, 0, 2, 0, 0, -30f, 18000),
            new CieloDe("escarcha_fugaz", 7700, -8120, 20, 7700, -9200, -32f, 18000),
            new CieloDe("vael_fugaz", 3800, -1400, 24, 4800, -1400, -24f, 6000),
    };

    /**
     * Los cielos (parte 9e): sin shaders, el cielo pintado de cada region a varias horas (el arbol a lo lejos de dia y de
     * noche, la aurora de Escarcha, el remolino del Paramo, el anochecer de Vael a mediodia, la luna grande de Aurelia, el humo
     * de Fragua) y, por el camino, lo que va por el aire de cada region. Capturas {@code cliente_cielo<NN>_<nombre>}.
     */
    private static int cielos9e(int t0) {
        int t = t0;
        for (int i = 0; i < CIELOS.length; i++) {
            final CieloDe v = CIELOS[i];
            final int n = i + 1;
            final boolean fugaz = v.nombre().contains("fugaz");
            atTicks(t, "Cielos 9e: " + v.nombre(), m -> { com.darkcraft.client.mapa.EstrellasFugaces.prueba = fugaz ? 0.62F : -1F; server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                double x = v.x(), z = v.z(), y;
                float yaw;
                if (Double.isNaN(x)) {
                    float[] mirada = {0};
                    BlockPos p = com.darkcraft.mapa.RegistroMapa.aparicion(mirada);
                    x = p.getX() + 0.5;
                    z = p.getZ() + 0.5;
                    y = p.getY() + v.alto();
                    yaw = mirada[0];
                } else {
                    com.darkcraft.mapa.Terreno.Columna c = com.darkcraft.mapa.Terreno.get().columna((int) Math.floor(x), (int) Math.floor(z));
                    y = com.darkcraft.mapa.Terreno.cima(c) + 1 + v.alto();
                    yaw = (float) Math.toDegrees(Math.atan2(-(v.mx() - x), v.mz() - z));
                }
                sp.setInvisible(true);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                lvl.setDayTime(v.hora());
                sp.teleportTo(lvl, x, y, z, yaw, v.abajo());
                log("  cielos 9e: " + v.nombre() + " en " + (int) x + "," + (int) y + "," + (int) z + " a las " + v.hora());
            }); });
            atTicks(t + 400, "captura: el cielo, " + v.nombre(), m -> {
                log("  cielos 9e: " + memoria(m) + (fugaz ? "; " + com.darkcraft.client.mapa.EstrellasFugaces.estado() : ""));
                shot(m, String.format(java.util.Locale.ROOT, "cliente_cielo%02d_%s", n, v.nombre()));
            });
            t += 410;
        }
        atTicks(t, "Cielos 9e: de dia otra vez", m -> {
            com.darkcraft.client.mapa.EstrellasFugaces.prueba = -1F;
            server(m, sp -> sp.serverLevel().setDayTime(4500));
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ el tiempo de cada region (fase 2, parte 9g)

    /** Un tiempo que mirar: el sitio (como un mirador), hacia donde y cuanto hacia abajo, si hay tormenta y si con el shader. */
    private record TiempoDe(String nombre, double x, double z, double alto, double mx, double mz, float abajo, boolean tormenta,
                            boolean shader) {}

    private static final TiempoDe[] TIEMPOS = {
            new TiempoDe("prados_lluvia", -4200, 5000, 2, -3200, 5200, 3f, false, false),
            new TiempoDe("sauceluto_llovizna", -8920, -4580, 2, -7900, -4400, 3f, false, false),
            new TiempoDe("paramo_sin_lluvia", 6560, 1800, 2, 7600, 1800, 3f, false, false),
            new TiempoDe("cumbres_ventisca", 3440, -6960, 2, 4400, -6960, 3f, false, false),
            new TiempoDe("escarcha_nieve", 8220, -9220, 2, 7400, -8800, 3f, false, false),
            new TiempoDe("yermo_polvo", -9380, -7820, 2, -8400, -7820, 3f, true, false),
            new TiempoDe("puerto_despejado", 7620, -3580, 4, 8600, -3580, -2f, true, false),
            new TiempoDe("fragua_ceniza", -6060, -8260, 2, -6060, -7600, 3f, false, false),
            new TiempoDe("cienaga_niebla", 7380, 6780, 2, 8400, 6780, 3f, false, false),
            new TiempoDe("paramo_sin_lluvia_shader", 6560, 1800, 2, 7600, 1800, 3f, false, true),
    };

    /**
     * El tiempo de cada region (parte 9g): con lluvia (o tormenta) en cada sitio, lo que cae alli (lluvia, llovizna, lluvia
     * roja, ventisca, nieve, polvo, ceniza), la niebla de la Cienaga y los rayos secos de las Gargantas (dos, delante, justo
     * antes de la captura); la lluvia roja otra vez con el shader. Capturas {@code cliente_tiempo<NN>_<nombre>}.
     */
    private static int tiempo9g(int t0) {
        int t = t0;
        for (int i = 0; i < TIEMPOS.length; i++) {
            final TiempoDe v = TIEMPOS[i];
            final int n = i + 1;
            if (v.shader()) {
                if (!Lejania.hayOculus() || !SHADER_SUELTO) continue;
                atTicks(t, "Tiempo 9g: con shaders", m -> log("  tiempo 9g: " + Lejania.shaders(true)));
                t += 20;
            }
            atTicks(t, "Tiempo 9g: " + v.nombre(), m -> server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                com.darkcraft.mapa.Terreno.Columna c = com.darkcraft.mapa.Terreno.get().columna((int) Math.floor(v.x()),
                        (int) Math.floor(v.z()));
                double y = com.darkcraft.mapa.Terreno.cima(c) + 1 + v.alto();
                float yaw = (float) Math.toDegrees(Math.atan2(-(v.mx() - v.x()), v.mz() - v.z()));
                sp.setInvisible(true);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                lvl.setDayTime(5000);
                lvl.setWeatherParameters(0, 24000, true, v.tormenta());
                sp.teleportTo(lvl, v.x() + 0.5, y, v.z() + 0.5, yaw, v.abajo());
                log("  tiempo 9g: " + v.nombre() + " en " + (int) v.x() + "," + (int) y + "," + (int) v.z());
            }));
            int espera = v.shader() ? 700 : 400;
            if (v.tormenta())
                for (int k : new int[]{espera - 7, espera - 3})
                    atTicks(t + k, "Tiempo 9g: un rayo, " + v.nombre(), m -> server(m, sp -> {
                        double a = Math.toRadians(sp.getYRot());
                        int x = (int) Math.floor(sp.getX() - Math.sin(a) * 48), z = (int) Math.floor(sp.getZ() + Math.cos(a) * 48);
                        log("  tiempo 9g: rayo seco en " + x + "," + z + ": "
                                + com.darkcraft.mapa.Tormentas.rayo(sp.serverLevel(), x, z));
                    }));
            atTicks(t + espera, "captura: el tiempo, " + v.nombre(), m -> {
                log("  tiempo 9g: " + com.darkcraft.client.mapa.Tiempo.estado() + "; " + memoria(m));
                shot(m, String.format(java.util.Locale.ROOT, "cliente_tiempo%02d_%s", n, v.nombre()));
            });
            t += espera + 10;
            if (v.shader()) {
                atTicks(t, "Tiempo 9g: sin shaders otra vez", m -> log("  tiempo 9g: " + Lejania.shaders(false)));
                t += 20;
            }
        }
        atTicks(t, "Tiempo 9g: sin lluvia otra vez", m -> server(m, sp -> {
            sp.serverLevel().setWeatherParameters(24000, 0, false, false);
            sp.serverLevel().setDayTime(4500);
        }));
        return t + 10;
    }

    // ------------------------------------------------------------------ Luz Aurea, el shader de Dark Craft (parte 9l)

    /** Un sitio con el shader: como un mirador (x NaN = la aparicion) y la hora. */
    private record VistaL(String nombre, double x, double z, double alto, double mx, double mz, float abajo, int hora) {}

    /** Las del arbol (mx = 600, mz = -1800) lo miran de lejos; la de la cienaga (x = z = 0) va a la laguna de {@link #laguna}. */
    private static final VistaL[] VISTAS_L = {
            new VistaL("prados_dia", Double.NaN, 0, 2, 0, 0, -8f, 6000),
            new VistaL("prados_tarde", Double.NaN, 0, 2, 0, 0, -6f, 12200),
            new VistaL("corazon_aureo", 820, -1560, 25, 600, -1800, -12f, 6000),
            new VistaL("paramo", 6600, 1800, 12, 7600, 1800, -28f, 6000),
            new VistaL("vael_mediodia", 3800, -1400, 24, 4800, -1400, -14f, 6000),
            new VistaL("escarcha_noche", 7700, -8120, 20, 7700, -9200, -28f, 18000),
            new VistaL("cumbres_nubes", 3440, -6960, 30, 4400, -6960, -4f, 6000),
            new VistaL("cienaga", 0, 0, 0.6, 0, 0, 8f, 5000),
            new VistaL("fragua", -6000, -7000, 30, -6000, -7600, -10f, 7000),
            new VistaL("paramo_noche", 6600, 1800, 12, 7600, 1800, -28f, 18000),
            new VistaL("vael_medianoche", 3800, -1400, 24, 4800, -1400, -14f, 18000),
            new VistaL("escarcha_mediodia", 7700, -8120, 20, 7700, -9200, -20f, 6000),
            new VistaL("corazon_noche", 820, -1560, 25, 600, -1800, -12f, 16000),
            new VistaL("arbol_lejos_dia", -4000, 4000, 40, 600, -1800, -9f, 6000),
            new VistaL("arbol_lejos_noche", -4000, 4000, 40, 600, -1800, -9f, 18000),
            new VistaL("arbol_rayos_bosque", 300, 9500, 2, 600, -1800, -14f, 3000),
            new VistaL("arbol_desde_escarcha", 7700, -8120, 20, 600, -1800, -6f, 18000),
            new VistaL("ecos_manana", -4700, 2300, 70, -4700, 2900, 10f, 23700),
            new VistaL("ecos_mediodia", -4700, 2300, 70, -4700, 2900, 10f, 6000),
            new VistaL("vael_suelo", 3700, -1500, 0.2, 3900, -1300, 4f, 6000),
            // (parte 12f: la tarde dorada de los Prados, el sol al oeste)
            new VistaL("prados_hacia_el_sol", -6150, 6700, 22, -9000, 6700, -12f, 6000),
            new VistaL("prados_medianoche", Double.NaN, 0, 2, 0, 0, -8f, 18000),
            // (parte 12f: la luna grande y fria de dia, en Aurelia; antes, en los Prados)
            new VistaL("aurelia_luna_de_dia", -7200, 60, 22, -7900, 440, -24f, 18000),
            new VistaL("hondaraiz_medianoche", 300, 9520, 130, 600, -1800, -6f, 18000),
            // el cielo cubierto de la tormenta violeta (29-11-2026 por la noche): con lluvia y un relampago, la isla de la
            // prision y el mar a la altura del puente (a medianoche: tiene que ser de manana)
            // (parte 12f: los relampagos, en el mar y la isla; los Prados ya no tienen la tormenta)
            new VistaL("isla_lluvia_relampago", -8250, 8250, 30, -7820, 7920, -12f, 6000),
            new VistaL("isla_prision", -8250, 8250, 30, -7820, 7920, -6f, 6000),
            new VistaL("mar_puente", -8060, 8105, 82, -7820, 7920, -4f, 18000),
            // 30-11-2026: la tormenta de arena del Yermo y el mar que acaba en la niebla (desde la isla, hacia el sur: el final
            // del mundo esta a 3,7 km)
            new VistaL("yermo_arena", -9400, -7800, 2, -8400, -7800, 2f, 5000),
            new VistaL("mar_horizonte", -8250, 8450, 70, -8250, 12000, 3f, 6000),
            // 30-11-2026 (parte 10e): las estrellas fugaces, una quieta delante de la camara (en los Prados, a traves de las
            // nubes del cielo cubierto)
            new VistaL("prados_fugaz", -6500, 6300, 60, -4000, 6300, -28f, 6000),
            new VistaL("escarcha_fugaz", 7700, -8120, 20, 7700, -9200, -30f, 18000),
            new VistaL("vael_fugaz", 3800, -1400, 24, 4800, -1400, -22f, 6000),
    };

    /** Lleva al jugador (invisible y volando) a un sitio, mirando hacia (mx, mz) y bajando la vista {@code abajo}. */
    private static void ir(ServerPlayer sp, double x0, double z0, double alto, double mx, double mz, float abajo, int hora) {
        ServerLevel lvl = sp.serverLevel();
        double x = x0, z = z0, y;
        float yaw;
        if (Double.isNaN(x)) {
            float[] mirada = {0};
            BlockPos p = com.darkcraft.mapa.RegistroMapa.aparicion(mirada);
            x = p.getX() + 0.5;
            z = p.getZ() + 0.5;
            y = p.getY() + alto;
            yaw = mirada[0];
        } else {
            if (x == 0 && z == 0) {
                // la laguna de la cienaga (parte 9k)
                double[] l = laguna(7380, 6780);
                x = l[0];
                z = l[1];
                mx = l[2];
                mz = l[3];
            }
            com.darkcraft.mapa.Terreno.Columna c = com.darkcraft.mapa.Terreno.get().columna((int) Math.floor(x), (int) Math.floor(z));
            y = alto >= 1000 ? alto : com.darkcraft.mapa.Terreno.cima(c) + 1 + alto;
            yaw = (float) Math.toDegrees(Math.atan2(-(mx - x), mz - z));
        }
        sp.setInvisible(true);
        sp.getAbilities().flying = true;
        sp.onUpdateAbilities();
        lvl.setDayTime(hora);
        sp.teleportTo(lvl, x, y, z, yaw, abajo);
    }

    /**
     * Luz Áurea (parte 9l): con el shader encendido, unos sitios a unas horas (cada region con su cielo), capturas
     * {@code cliente_luz<NN>_<nombre>} y lo que dice Oculus del pack.
     */
    private static int luzAurea(int t0) {
        int t = t0;
        atTicks(t, "Luz Aurea: el shader encendido", m -> {
            m.options.renderDistance().set(12);
            m.options.hideGui = true;
            log("  luz aurea: " + Lejania.shaders(true) + "; " + Lejania.resumenOculus());
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                lvl.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DAYLIGHT).set(false, lvl.getServer());
                lvl.setWeatherParameters(24000, 0, false, false);
            });
        });
        t += 40;
        for (int i = 0; i < VISTAS_L.length; i++) {
            final VistaL v = VISTAS_L[i];
            final int n = i + 1;
            final boolean lluvia = v.nombre().contains("lluvia");
            final boolean fugaz = v.nombre().contains("fugaz");
            atTicks(t, "Luz Aurea: " + v.nombre(), m -> {
                // con lluvia, un relampago quieto para la captura; las fugaces, una estrella fugaz quieta
                com.darkcraft.client.mapa.Relampagos.prueba = lluvia ? 1F : -1F;
                com.darkcraft.client.mapa.EstrellasFugaces.prueba = fugaz ? 0.62F : -1F;
                server(m, sp -> {
                    if (lluvia) sp.serverLevel().setWeatherParameters(0, 24000, true, false);
                    else sp.serverLevel().setWeatherParameters(24000, 0, false, false);
                    ir(sp, v.x(), v.z(), v.alto(), v.mx(), v.mz(), v.abajo(), v.hora());
                    log("  luz aurea: " + v.nombre() + " en " + (int) sp.getX() + "," + (int) sp.getY() + "," + (int) sp.getZ()
                            + " a las " + v.hora() + (lluvia ? ", lloviendo" : ""));
                });
            });
            atTicks(t + 600, "captura: Luz Aurea, " + v.nombre(), m -> {
                log("  luz aurea: " + Lejania.resumenOculus() + "; " + com.darkcraft.client.mapa.CieloVelo.estado() + "; fps " + fps
                        + "; " + memoria(m));
                shot(m, String.format(java.util.Locale.ROOT, "cliente_luz%02d_%s", n, v.nombre()));
            });
            t += 610;
        }
        atTicks(t, "Luz Aurea: sin estrella fugaz de prueba", m -> com.darkcraft.client.mapa.EstrellasFugaces.prueba = -1F);
        return t + 1;
    }

    // ------------------------------------------------------------------ la Prision de Carcava (fase 3)

    /** Un sitio desde el que mirar la prision: la camara y hacia donde mira (en el mundo), la hora y si llueve. */
    private record VistaP(String nombre, double x, double y, double z, double mx, double my, double mz, int hora, boolean lluvia) {}

    private static final VistaP[] VISTAS_P = {
            new VistaP("mar_norte", -8250, 168, 8065, -8250, 200, 8250, 6000, false),
            new VistaP("pie_escalinata", -8250, 145.2, 8128, -8250, 196, 8215, 6000, false),
            new VistaP("tres_cuartos", -8315, 185, 8160, -8250, 195, 8240, 6000, false),
            new VistaP("lado_este", -8170, 190, 8265, -8250, 190, 8265, 6000, false),
            new VistaP("portada", -8250, 175, 8196, -8250, 196, 8215, 6000, false),
            new VistaP("estatua", -8248, 170.5, 8186, -8253, 170.5, 8190, 6000, false),
            new VistaP("nave_dentro", -8250, 176, 8219, -8250, 188, 8290, 6000, false),
            new VistaP("coro", -8250, 177, 8287, -8250, 175, 8307, 6000, false),
            new VistaP("cripta", -8250, 165.5, 8221.5, -8250, 165, 8262, 6000, false),
            new VistaP("celda", -8256.5, 165.6, 8227, -8247, 165.2, 8227, 6000, false),
            new VistaP("detras", -8175, 205, 8385, -8250, 195, 8290, 6000, false),
            new VistaP("puerta", -8243, 133, 8082, -8250, 137, 8104, 6000, false),
            new VistaP("muralla", -8140, 152, 8150, -8240, 138, 8108, 6000, false),
            new VistaP("desde_puente", -8251, 130, 8020, -8250, 152, 8110, 6000, false),
            new VistaP("caracol", -8253, 174.6, 8276, -8246, 189, 8283, 6000, false),
            new VistaP("campanas", -8254.5, 221.6, 8284.5, -8250, 227, 8277, 6000, false),
            new VistaP("senda", -8045, 76, 8212, -8092, 98, 8258, 6000, false),
            new VistaP("explanada", -8264, 147, 8119, -8250, 143, 8135, 6000, false),
            new VistaP("olas", -8262, 66, 8072, -8250, 67, 8090, 6000, false),
            new VistaP("puente", -8150, 92, 7835, -8250, 104, 7960, 6000, false),
            new VistaP("puente_lejos", -8060, 140, 7860, -8250, 120, 8000, 6000, false),
            new VistaP("puente_torre", -8251, 129.6, 7888, -8250, 133, 7920, 6000, false),
            new VistaP("puente_batalla", -8248, 131, 7950, -8251, 128, 7930, 6000, false),
            new VistaP("puerta_prados", -8224, 121, 7628, -8250, 134, 7676, 6000, false),
            new VistaP("puente_arcos", -8263, 67, 7848, -8250, 92, 7880, 6000, false),
            new VistaP("tres_cuartos_lluvia", -8315, 185, 8160, -8250, 195, 8240, 6000, true),
            // 30-11-2026: el mar que acaba en la niebla, desde lo alto de la isla hacia el sur (el final del mundo, a 3,7 km)
            new VistaP("mar_sur", -8250, 140, 8440, -8250, 120, 11000, 6000, false),
            // 30-11-2026: una hornacina con velas y un brasero en el tablero (de noche, para ver la luz) y la escalera de los
            // Prados de lado
            new VistaP("hornacina_noche", -8250.5, 129.6, 7985, -8253, 130, 7991, 18000, false),
            new VistaP("escalera_prados", -8226, 114, 7642, -8250, 115, 7656, 6000, false),
            // 30-11-2026 (parte 10f): las ruinas: el paso de tablones del vano caido, el medio vano caido, el tablero hundido
            // con escombros, la campana caida en el crucero, la torre medio caida, las estatuas caidas, la nave sin tejado y la
            // fuente seca
            new VistaP("ruina_tablones", -8250, 130, 7818, -8250, 126.5, 7850, 6000, false),
            new VistaP("ruina_medio_vano", -8200, 125, 7722, -8250, 112, 7748, 6000, false),
            new VistaP("ruina_hundimiento", -8250, 130, 7968, -8250, 126, 7983, 6000, false),
            new VistaP("ruina_campana", -8244, 177, 8271, -8250, 174, 8279, 6000, false),
            new VistaP("ruina_torre", -8195, 222, 8245, -8250, 218, 8280, 6000, false),
            new VistaP("ruina_estatuas", -8264, 166, 8158, -8250, 157, 8178, 6000, false),
            new VistaP("ruina_nave", -8250, 176, 8219, -8250, 206, 8230, 6000, false),
            new VistaP("ruina_fuente", -8257, 146.5, 8123, -8250, 143, 8132, 6000, false),
    };

    /**
     * La Prision de Carcava (fase 3, la obra de {@code tools/estructuras/catedral.py} que pone el generador): con el shader,
     * desde unos sitios, capturas {@code cliente_prision<NN>_<nombre>}; antes, lo que hay en unos sitios de la obra (para ver
     * que el generador la ha puesto).
     */
    private static int prision(int t0) {
        int t = t0;
        atTicks(t, "Prision: el shader encendido", m -> {
            m.options.renderDistance().set(12);
            m.options.hideGui = true;
            if (Lejania.hayOculus()) log("  prision: " + Lejania.shaders(true));
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                lvl.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DAYLIGHT).set(false, lvl.getServer());
                lvl.setWeatherParameters(24000, 0, false, false);
            });
        });
        t += 40;
        for (int i = 0; i < VISTAS_P.length; i++) {
            final VistaP v = VISTAS_P[i];
            final int n = i + 1;
            atTicks(t, "Prision: " + v.nombre(), m -> {
                com.darkcraft.client.mapa.Relampagos.prueba = v.lluvia() ? 1F : -1F;
                server(m, sp -> {
                    ServerLevel lvl = sp.serverLevel();
                    if (v.lluvia()) lvl.setWeatherParameters(0, 24000, true, false);
                    else lvl.setWeatherParameters(24000, 0, false, false);
                    double dx = v.mx() - v.x(), dy = v.my() - v.y(), dz = v.mz() - v.z();
                    float yaw = (float) Math.toDegrees(Math.atan2(-dx, dz));
                    float pitch = (float) -Math.toDegrees(Math.atan2(dy, Math.sqrt(dx * dx + dz * dz)));
                    sp.setInvisible(true);
                    sp.getAbilities().flying = true;
                    sp.onUpdateAbilities();
                    lvl.setDayTime(v.hora());
                    sp.teleportTo(lvl, v.x(), v.y(), v.z(), yaw, pitch);
                    log("  prision: " + v.nombre() + " en " + (int) v.x() + "," + (int) v.y() + "," + (int) v.z());
                });
            });
            if (i == 0) {
                // lo que ha puesto el generador en unos sitios de la obra (cuando ya esta generado)
                atTicks(t + 300, "Prision: lo que hay", m -> server(m, sp -> {
                    ServerLevel lvl = sp.serverLevel();
                    int[][] sitios = {{-8250, 172, 8220}, {-8250, 190, 8215}, {-8250, 172, 8200}, {-8265, 180, 8240},
                            {-8250, 230, 8280}, {-8250, 160, 8190}, {-8250, 127, 8040}, {-8250, 70, 8061}};
                    StringBuilder sb = new StringBuilder("  prision: lo que hay:");
                    for (int[] p : sitios)
                        sb.append(' ').append(p[0]).append(',').append(p[1]).append(',').append(p[2]).append('=')
                                .append(BuiltInRegistries.BLOCK.getKey(lvl.getBlockState(new BlockPos(p[0], p[1], p[2])).getBlock()).getPath());
                    log(sb.toString());
                }));
            }
            atTicks(t + 700, "captura: Prision, " + v.nombre(), m -> {
                log("  prision: " + (Lejania.hayOculus() ? Lejania.resumenOculus() + "; " : "") + "fps " + fps + "; " + memoria(m)
                        + "; olas rotas " + com.darkcraft.client.mapa.Olas.rotas());
                shot(m, String.format(java.util.Locale.ROOT, "cliente_prision%02d_%s", n, v.nombre()));
            });
            t += 710;
        }
        atTicks(t, "Prision: sin lluvia otra vez", m -> {
            com.darkcraft.client.mapa.Relampagos.prueba = -1F;
            server(m, sp -> sp.serverLevel().setWeatherParameters(24000, 0, false, false));
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ los sitios nuevos (parte 10g en adelante)

    /** Un sitio nuevo que mirar (la camara y hacia donde mira, en el mundo), la hora y la tormenta de arena (1 si, 0 no). */
    private record VistaS(String nombre, double x, double y, double z, double mx, double my, double mz, int hora, float arena) {
        VistaS(String nombre, double x, double y, double z, double mx, double my, double mz, int hora) {
            this(nombre, x, y, z, mx, my, mz, hora, 0F);
        }
    }

    /** Los animales puestos para una captura (se quitan despues). */
    private static final List<net.minecraft.world.entity.Entity> FAUNA = new ArrayList<>();

    /**
     * Los animales de una captura de la fauna (parte 11h), alrededor de lo que mira la camara: el jugador pasa a espectador (los
     * animales no le ven: ni huyen ni atacan) y se ponen gaviotas posadas (desde la parte 12d, solo en los muelles y los barcos)
     * y volando en un circulo fijo, jabalies (un grupo con su comportamiento normal, o el viejo quieto, de lado) o aguilas (en
     * circulos fijos, delante del acantilado: no se posan).
     */
    private static void faunaSitio(ServerPlayer sp, VistaS v) {
        quitarFauna();
        ServerLevel lvl = sp.serverLevel();
        sp.setGameMode(GameType.SPECTATOR);
        net.minecraft.world.phys.Vec3 cam = new net.minecraft.world.phys.Vec3(v.x(), v.y(), v.z());
        net.minecraft.world.phys.Vec3 dir = new net.minecraft.world.phys.Vec3(v.mx() - v.x(), 0, v.mz() - v.z()).normalize();
        net.minecraft.world.phys.Vec3 lado = new net.minecraft.world.phys.Vec3(-dir.z, 0, dir.x);
        net.minecraft.util.RandomSource r = net.minecraft.util.RandomSource.create(v.nombre().hashCode());
        String n = v.nombre();
        float yawLado = (float) Math.toDegrees(Math.atan2(-lado.x, lado.z));
        if (n.equals("puerto_fauna_gaviotas")) {
            // (parte 12d: posadas solo en los muelles y los barcos: cada una en lo de muelle mas cercano a su sitio)
            for (int k = 0; k < 7; k++)
                faunaPosadaMuelle(lvl, cam.add(dir.scale(8 + k * 2.4)).add(lado.scale((k % 2 == 0 ? 1 : -1) * (1.2 + k * 0.6))),
                        r.nextFloat() * 360F);
            for (int k = 0; k < 4; k++)
                faunaVolando(lvl, com.darkcraft.fauna.Fauna.GAVIOTA.get(), cam.add(dir.scale(22)).add(0, 6 + k * 1.5, 0), 4 + k * 2,
                        k % 2 == 0 ? 1 : -1);
        } else if (n.equals("puerto_fauna_gaviotas_vuelo")) {
            for (int k = 0; k < 9; k++)
                faunaVolando(lvl, com.darkcraft.fauna.Fauna.GAVIOTA.get(), cam.add(dir.scale(26 + (k % 3) * 6)).add(lado.scale((k % 3 - 1) * 7))
                        .add(0, 10 + k, 0), 4 + (k % 4) * 2.5, k % 2 == 0 ? 1 : -1);
        } else if (n.equals("puerto_fauna_jabalies")) {
            net.minecraft.world.phys.Vec3 p = cam.add(dir.scale(15));
            BlockPos b = BlockPos.containing(p.x, lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING,
                    (int) Math.floor(p.x), (int) Math.floor(p.z)), p.z);
            com.darkcraft.fauna.Poblador.grupo(lvl, b, new int[]{com.darkcraft.fauna.Jabali.HEMBRA, -1, -1, -1, com.darkcraft.fauna.Jabali.MACHO,
                    com.darkcraft.fauna.Jabali.HEMBRA}, r);
            FAUNA.addAll(lvl.getEntitiesOfClass(com.darkcraft.fauna.Jabali.class, new net.minecraft.world.phys.AABB(b).inflate(6)));
        } else if (n.equals("puerto_fauna_viejo")) {
            com.darkcraft.fauna.Jabali j = com.darkcraft.fauna.Fauna.JABALI.get().create(lvl);
            net.minecraft.world.phys.Vec3 p = cam.add(dir.scale(4.6));
            // (el suelo de debajo de las copas: parte 12d, en un bosquete)
            BlockPos pj = com.darkcraft.fauna.Poblador.bajoLasCopas(lvl, (int) Math.floor(p.x), (int) Math.floor(p.z));
            int y = pj == null ? (int) Math.round(p.y) : pj.getY();
            j.moveTo(p.x, y, p.z, yawLado, 0);
            j.setYHeadRot(yawLado - 25);
            j.setYBodyRot(yawLado);
            j.ponerTipo(com.darkcraft.fauna.Jabali.VIEJO);
            // donde quepa (en la build 124 quedo medio metido en el escalon de detras y se ahogo en la pared): hacia la camara
            for (int k = 0; k < 8 && !lvl.noCollision(j); k++) {
                net.minecraft.world.phys.Vec3 q = cam.add(dir.scale(4.6 - 0.5 * (k + 1)));
                BlockPos pq = com.darkcraft.fauna.Poblador.bajoLasCopas(lvl, (int) Math.floor(q.x), (int) Math.floor(q.z));
                j.moveTo(q.x, pq == null ? y : pq.getY(), q.z, yawLado, 0);
            }
            j.setInvulnerable(true);
            j.setNoAi(true);
            lvl.addFreshEntity(j);
            FAUNA.add(j);
        } else if (n.equals("puerto_fauna_aguila")) {
            // (parte 12d: delante del acantilado, sobre el mar, y sin posarse) una, donde mira la camara, y otra mas alla y mas baja
            faunaVolando(lvl, com.darkcraft.fauna.Fauna.AGUILA.get(), new net.minecraft.world.phys.Vec3(v.mx(), v.my(), v.mz()), 9, 1);
            faunaVolando(lvl, com.darkcraft.fauna.Fauna.AGUILA.get(), new net.minecraft.world.phys.Vec3(v.mx(), v.my() - 30, v.mz())
                    .add(dir.scale(22)), 13, -1);
        } else if (n.equals("puerto_fauna_aguila_vuelo")) {
            faunaVolando(lvl, com.darkcraft.fauna.Fauna.AGUILA.get(), new net.minecraft.world.phys.Vec3(v.mx(), v.my(), v.mz()), 7, -1);
        }
        log("  sitios: puestos " + FAUNA.size() + " animales");
    }

    /** Fuera los animales de la captura de antes (se quitan al poner los de la siguiente y al acabar los sitios). */
    private static void quitarFauna() {
        if (FAUNA.isEmpty()) return;
        int n0 = FAUNA.size();
        for (net.minecraft.world.entity.Entity e : FAUNA) e.discard();
        FAUNA.clear();
        log("  sitios: fuera los " + n0 + " animales de la captura de antes");
    }

    /** Lo de los muelles y los barcos en lo que se posa una gaviota (parte 12d; como {@code Gaviota.valorPosadero}). */
    private static final java.util.regex.Pattern MUELLE = java.util.regex.Pattern.compile("casco.*|noray|losas_puerto.*|adoquin_puerto.*|"
            + "madera_gris.*|sillar_puerto(_musgoso)?|caja_pescado|rollo_cuerda|red_.*|barril.*|caja|caja_vieja|toldo_.*");

    /** Una gaviota posada en lo de muelle o de barco mas cercano a p (a menos de 5; si no hay, ninguna). */
    private static void faunaPosadaMuelle(ServerLevel lvl, net.minecraft.world.phys.Vec3 p, float yaw) {
        int px = (int) Math.floor(p.x), pz = (int) Math.floor(p.z);
        double mejor = Double.MAX_VALUE;
        net.minecraft.world.phys.Vec3 sitio = null;
        for (int dx = -5; dx <= 5; dx++)
            for (int dz = -5; dz <= 5; dz++) {
                int x = px + dx, z = pz + dz;
                int y = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, x, z);
                BlockPos b = new BlockPos(x, y - 1, z);
                String id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(lvl.getBlockState(b).getBlock()).getPath();
                if (!MUELLE.matcher(id).matches() || !lvl.getFluidState(b).isEmpty()) continue;
                double d = dx * dx + dz * dz;
                if (d < mejor && FAUNA.stream().noneMatch(e -> e.blockPosition().getX() == x && e.blockPosition().getZ() == z)) {
                    mejor = d;
                    sitio = new net.minecraft.world.phys.Vec3(x + 0.5, y, z + 0.5);
                }
            }
        if (sitio != null) faunaPosada(lvl, com.darkcraft.fauna.Fauna.GAVIOTA.get(), sitio, yaw, false);
    }

    /** Un ave posada en lo alto del sitio (en el agua, flotando); quieta si se pide (sin pensar). */
    private static void faunaPosada(ServerLevel lvl, net.minecraft.world.entity.EntityType<? extends com.darkcraft.fauna.Ave> tipo,
                                    net.minecraft.world.phys.Vec3 p, float yaw, boolean quieta) {
        com.darkcraft.fauna.Ave a = tipo.create(lvl);
        if (a == null) return;
        int y = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, (int) Math.floor(p.x), (int) Math.floor(p.z));
        BlockPos b = new BlockPos((int) Math.floor(p.x), y - 1, (int) Math.floor(p.z));
        double alto = lvl.getBlockState(b).getCollisionShape(lvl, b).isEmpty() ? y : b.getY()
                + lvl.getBlockState(b).getCollisionShape(lvl, b).max(net.minecraft.core.Direction.Axis.Y);
        a.nacer(new net.minecraft.world.phys.Vec3(Math.floor(p.x) + 0.5, alto, Math.floor(p.z) + 0.5), true);
        a.setYRot(yaw);
        a.setYBodyRot(yaw);
        a.setYHeadRot(yaw);
        if (quieta) a.setNoAi(true);
        lvl.addFreshEntity(a);
        FAUNA.add(a);
    }

    /** Un ave que da vueltas en un circulo fijo. */
    private static void faunaVolando(ServerLevel lvl, net.minecraft.world.entity.EntityType<? extends com.darkcraft.fauna.Ave> tipo,
                                     net.minecraft.world.phys.Vec3 centro, double radio, int sentido) {
        com.darkcraft.fauna.Ave a = tipo.create(lvl);
        if (a == null) return;
        double ang = lvl.random.nextDouble() * Math.PI * 2;
        a.nacer(centro.add(Math.cos(ang) * radio, 0, Math.sin(ang) * radio), false);
        a.circuloFijo(centro, radio, sentido);
        lvl.addFreshEntity(a);
        FAUNA.add(a);
    }

    /** Lo alto del suelo en (x, z) (con el agua) mas {@code alto}. */
    /**
     * Desde (mx, mz), sobre el mar delante de un acantilado, hacia (x, z), en tierra: el borde de lo alto (la primera columna a
     * 200 o mas), uno y medio hacia tierra y 4 por encima: {x, y, z}; si no lo encuentra, (x, z) a 1,6 del suelo.
     */
    private static double[] bordeAcantilado(double mx, double mz, double x, double z) {
        double dx = x - mx, dz = z - mz, l = Math.hypot(dx, dz);
        dx /= l;
        dz /= l;
        for (double s = 0; s < l + 40; s += 0.5) {
            double px = mx + dx * s, pz = mz + dz * s;
            if (com.darkcraft.mapa.Terreno.cima(com.darkcraft.mapa.Terreno.get().columna((int) Math.floor(px), (int) Math.floor(pz))) >= 200) {
                double qx = px + dx * 1.5, qz = pz + dz * 1.5;
                return new double[]{qx, suelo(qx, qz, 4), qz};
            }
        }
        return new double[]{x, suelo(x, z, 1.6), z};
    }

    private static double suelo(double x, double z, double alto) {
        return com.darkcraft.mapa.Terreno.cima(com.darkcraft.mapa.Terreno.get().columna((int) Math.floor(x), (int) Math.floor(z)))
                + 1 + alto;
    }

    /**
     * Los sitios: la Grieta de Nevermar (parte 10g) desde el final del camino (donde ira el puente), desde arriba, por dentro,
     * de lejos y desde lo hondo. Las alturas salen del terreno (el eje y el borde de la grieta).
     */
    private static VistaS[] vistasSitios() {
        com.darkcraft.mapa.Grieta G = com.darkcraft.mapa.Grieta.get();
        com.darkcraft.mapa.Terreno T = com.darkcraft.mapa.Terreno.get();
        java.util.List<VistaS> l = new java.util.ArrayList<>();
        // el final del camino: el borde sur, junto al eje donde x = el del puente
        double sPuente = 0;
        for (double q = 0, mejor = 1e9; q < G.largo(); q += 4) {
            double dd = Math.abs(G.eje(q)[0] - com.darkcraft.mapa.DatosContinente.GRIETA_PUENTE_X);
            if (dd < mejor) {
                mejor = dd;
                sPuente = q;
            }
        }
        double[] p = G.eje(sPuente), p2 = G.eje(sPuente + 8);
        double tx = p2[0] - p[0], tz = p2[1] - p[1], tl = Math.hypot(tx, tz);
        double nx = -tz / tl, nz = tx / tl;      // al sur
        // donde ira el puente: por encima de la grieta, junto al borde sur, mirando a lo largo de ella hacia el oeste y abajo
        // (desde el suelo del borde, las laderas del monte tapaban la grieta)
        double[] q = G.eje(Math.max(0, sPuente - 300));
        l.add(new VistaS("grieta_borde", p[0] + nx * 22, p[2] + 45, p[1] + nz * 22, q[0], q[2] - 160, q[1], 6000));
        double[] a = G.eje(G.largo() * 0.5), a2 = G.eje(G.largo() * 0.5 + 300);
        l.add(new VistaS("grieta_arriba", a[0], a[2] + 140, a[1], a2[0], a2[2] - 300, a2[1], 6000));
        double[] d = G.eje(G.largo() * 0.71), d2 = G.eje(G.largo() * 0.71 + 200);
        l.add(new VistaS("grieta_dentro", d[0], d[2] - 110, d[1], d2[0], d2[2] - 320, d2[1], 6000));
        // desde lo alto, al lado (con la vista a 12 chunks, mas lejos no se dibuja): la grieta como una raja en las cumbres
        double[] w = G.eje(G.largo() * 0.3), w2 = G.eje(G.largo() * 0.3 + 140);
        double lx = w[0] + nx * 150, lz = w[1] + nz * 150;
        double ly = Math.max(w[2] + 150, suelo(lx, lz, 40));
        l.add(new VistaS("grieta_lejos", lx, ly, lz, w2[0], w2[2] - 40, w2[1], 6000));
        // hondo: donde aun llega algo de luz, mirando hacia lo oscuro (mas abajo, a 380, ya no se ve nada)
        l.add(new VistaS("grieta_hondo", d[0], d[2] - 165, d[1], d2[0], d2[2] - 430, d2[1], 6000));
        // el Yermo de Arena (parte 10h): las dunas a mediodia, desde lo alto, con la tormenta de arena, al atardecer y de noche
        l.add(new VistaS("yermo_dunas", -10500, suelo(-10500, -8000, 3), -8000, -9800, suelo(-9800, -8600, 0) + 10, -8600, 6000));
        l.add(new VistaS("yermo_alto", -10000, suelo(-10000, -7600, 110), -7600, -10600, suelo(-10600, -8600, 0), -8600, 5000));
        l.add(new VistaS("yermo_tormenta", -10500, suelo(-10500, -8000, 3), -8000, -9800, suelo(-9800, -8600, 0) + 10, -8600, 6000,
                1F));
        l.add(new VistaS("yermo_tarde", -10300, suelo(-10300, -8400, 12), -8400, -11000, suelo(-11000, -8400, 0) + 20, -8400, 11800));
        l.add(new VistaS("yermo_noche", -10500, suelo(-10500, -8000, 3), -8000, -9800, suelo(-9800, -8600, 0) + 90, -8600, 18000));
        // los huesos gigantes y el oasis (parte 10i)
        double[] h2 = com.darkcraft.mapa.Huesos.get().sitios().get(1);
        l.add(new VistaS("yermo_huesos", h2[0] + 70, suelo(h2[0] + 70, h2[1] + 55, 9), h2[1] + 55, h2[0], h2[2] - 12, h2[1], 6000));
        l.add(new VistaS("yermo_costillas", h2[0] + 4, suelo(h2[0] + 4, h2[1] + 3, 2), h2[1] + 3, h2[0] + 30, h2[2] - 6, h2[1] - 18, 5000));
        int ox = com.darkcraft.mapa.Terreno.OASIS_X, oz = com.darkcraft.mapa.Terreno.OASIS_Z;
        l.add(new VistaS("yermo_oasis", ox + 95, suelo(ox + 95, oz + 70, 30), oz + 70, ox, suelo(ox, oz, 0), oz, 6000));
        l.add(new VistaS("yermo_oasis_orilla", ox + 50, suelo(ox + 50, oz + 12, 1.7), oz + 12, ox - 20, suelo(ox, oz, 0) + 9, oz - 6, 6000));
        l.add(new VistaS("yermo_oasis_tarde", ox - 60, suelo(ox - 60, oz - 40, 6), oz - 40, ox + 30, suelo(ox, oz, 0) + 12, oz + 20, 11900));
        // el Paramo Carmesi (parte 10j): un canon grande por dentro, el paramo roto desde lo alto de un monte cortado, la Herida y
        // el pantano de sangre
        com.darkcraft.mapa.Terreno.Columna fondo = null;
        double fx = 0, fz = 0;
        for (int dx = -500; dx <= 500 && fondo == null; dx += 20)
            for (int dz = -500; dz <= 500; dz += 20) {
                com.darkcraft.mapa.Terreno.Columna c = T.columna(8250 + dx, 500 + dz);
                if (c.canon > 0.95 && c.agua <= c.yTop + 1) {
                    fondo = c;
                    fx = 8250 + dx;
                    fz = 500 + dz;
                    break;
                }
            }
        if (fondo != null) {
            double[] m = vistaLarga(T, fx, fz, 4, 320);
            l.add(new VistaS("paramo_canon", fx, suelo(fx, fz, 3), fz, m[0], m[1] + 6, m[2], 6000));
        }
        double mx = 8000, mz = 1000, my = -1;
        for (int dx = -600; dx <= 600; dx += 24)
            for (int dz = -600; dz <= 600; dz += 24) {
                double y = suelo(8000 + dx, 1000 + dz, 0);
                if (y > my) {
                    my = y;
                    mx = 8000 + dx;
                    mz = 1000 + dz;
                }
            }
        double[] mm = vistaLarga(T, mx, mz, 6, 600);
        l.add(new VistaS("paramo_monte", mx, my + 6, mz, mm[0], mm[1] - 30, mm[2], 5000));
        com.darkcraft.mapa.Grieta H = com.darkcraft.mapa.Grieta.todas()[1];
        double[] h1 = H.eje(H.largo() * 0.45), hb2 = H.eje(H.largo() * 0.45 + 8), h3 = H.eje(H.largo() * 0.45 + 180);
        double hx = hb2[0] - h1[0], hz = hb2[1] - h1[1], hl = Math.hypot(hx, hz);
        double hnx = -hz / hl, hnz = hx / hl;
        double bx = h1[0] + hnx * 48, bz = h1[1] + hnz * 48;
        l.add(new VistaS("paramo_herida", bx, suelo(bx, bz, 4), bz, h3[0], h3[2] - 90, h3[1], 6000));
        l.add(new VistaS("paramo_herida_arriba", h1[0] + hnx * 12, h1[2] + 55, h1[1] + hnz * 12, h3[0], h3[2] - 150, h3[1], 6000));
        double sx = com.darkcraft.mapa.Terreno.SANGRE_X, sz = com.darkcraft.mapa.Terreno.SANGRE_Z;
        double ox2 = sx, oz2 = sz;
        for (double r = 0; r < 700; r += 4) {
            double xx = sx - r * 0.906, zz = sz - r * 0.423;
            if (T.sangre(xx, zz) > 1.06) {
                ox2 = xx;
                oz2 = zz;
                break;
            }
        }
        l.add(new VistaS("paramo_sangre", ox2, suelo(ox2, oz2, 2.5), oz2, sx, T.nivelSangre() + 3, sz, 6000));
        l.add(new VistaS("paramo_sangre_alto", sx - 170, T.nivelSangre() + 60, sz + 90, sx + 120, T.nivelSangre(), sz - 60, 6000));
        l.add(new VistaS("paramo_sangre_tarde", ox2, suelo(ox2, oz2, 2.5), oz2, sx, T.nivelSangre() + 3, sz, 11800));
        // (parte 10m: en el Paramo nunca es de noche, tampoco sin shaders: a medianoche se tiene que ver como a mediodia)
        l.add(new VistaS("paramo_medianoche", ox2, suelo(ox2, oz2, 2.5), oz2, sx, T.nivelSangre() + 3, sz, 18000));
        // (parte 10k) las piedras (una aguja y una pena) y los arboles (uno retorcido con hojas y uno muerto)
        com.darkcraft.mapa.Rocas R = com.darkcraft.mapa.Rocas.get();
        boolean aguja = false, pena = false;
        for (int ix = 8000 / com.darkcraft.mapa.Rocas.CELDA; ix < 9400 / com.darkcraft.mapa.Rocas.CELDA && !(aguja && pena); ix++)
            for (int iz = 0; iz < 2000 / com.darkcraft.mapa.Rocas.CELDA && !(aguja && pena); iz++) {
                com.darkcraft.mapa.Rocas.Formacion f = R.formacion(ix, iz);
                if (f == null || !(f.clase().equals("aguja") && !aguja || f.clase().equals("pena") && !pena)) continue;
                double fx2 = (f.x0() + f.x1()) / 2.0, fz2 = (f.z0() + f.z1()) / 2.0, fy = (f.y0() + f.y1()) / 2.0;
                double cxx = fx2 + 15, czz = fz2 + 9;
                l.add(new VistaS("paramo_" + f.clase(), cxx, suelo(cxx, czz, 3), czz, fx2, fy, fz2, 6000));
                if (f.clase().equals("aguja")) aguja = true;
                else pena = true;
            }
        l.add(new VistaS("paramo_arbol", 7800, suelo(7800, 1500, 30), 1500, 7900, suelo(7900, 1500, 0), 1500, 6000));
        l.add(new VistaS("paramo_arbol_muerto", 8600, suelo(8600, 300, 30), 300, 8700, suelo(8700, 300, 0), 300, 6000));
        // (parte 10l) los arboles aureos pequenos: uno de los de alrededor del grande (de dia, al atardecer y de noche) y el de los
        // Prados
        java.util.List<int[]> bases = com.darkcraft.mapa.ArbolesAureos.get().bases();
        for (int k : new int[]{0, 6}) {
            int[] b = bases.get(k);
            double ang = 0.6 + k;
            double vx = b[0] + Math.cos(ang) * 62, vz = b[2] + Math.sin(ang) * 62;
            String n = k == 0 ? "aureo_pequeno" : "aureo_prados";
            l.add(new VistaS(n, vx, Math.max(suelo(vx, vz, 6), b[1] + 14), vz, b[0], b[1] + b[3] * 0.55, b[2], 6000));
            if (k == 0) {
                l.add(new VistaS(n + "_tarde", vx, Math.max(suelo(vx, vz, 6), b[1] + 14), vz, b[0], b[1] + b[3] * 0.55, b[2], 11900));
                l.add(new VistaS(n + "_noche", vx, Math.max(suelo(vx, vz, 6), b[1] + 14), vz, b[0], b[1] + b[3] * 0.55, b[2], 18000));
                // (debajo de la copa: un sitio entre las raices desde el que se vea la copa sin corteza delante; en la build 65 la
                // camara quedo dentro de una raiz)
                com.darkcraft.mapa.ArbolesAureos A = com.darkcraft.mapa.ArbolesAureos.get();
                double myA = b[1] + b[3] * 0.85, ux = Double.NaN, uz = 0, uy = 0;
                buscar:
                for (double rr : new double[]{15, 18, 21, 24})
                    for (int i = 0; i < 40; i++) {
                        double an = ang + 0.4 + i * 0.157, x = b[0] + 0.5 + Math.cos(an) * rr, z = b[2] + 0.5 + Math.sin(an) * rr;
                        double y = suelo(x, z, 1);
                        boolean libre = true;
                        for (int s = 0; s <= 40 && libre; s++) {
                            double t = s / 40.0 * 0.55;
                            libre = !A.corteza(x + (b[0] + 0.5 - x) * t, y + 1.6 + (myA - y - 1.6) * t, z + (b[2] + 0.5 - z) * t);
                        }
                        for (int h = 0; h < 3 && libre; h++) libre = !A.corteza(x, y + h, z);
                        if (libre) {
                            ux = x;
                            uz = z;
                            uy = y;
                            break buscar;
                        }
                    }
                if (Double.isNaN(ux)) {
                    ux = b[0] + Math.cos(ang + 0.4) * 26;
                    uz = b[2] + Math.sin(ang + 0.4) * 26;
                    uy = suelo(ux, uz, 2);
                }
                l.add(new VistaS(n + "_debajo", ux, uy, uz, b[0] + 0.5, myA, b[2] + 0.5, 6000));
            }
        }
        // (parte 10n) la Cienaga de Morvos amurallada: la pared de dentro con una cascada, los pilares (de dia y de noche), una
        // cascada de un pilar, desde lo alto del muro, un tunel por dentro, la pared del mar con su cascada y un paso
        int[] c0 = com.darkcraft.mapa.Morvos.CASCADAS[0];
        double cvx = c0[0] - c0[2] * 150, cvz = c0[1] - c0[3] * 150;
        l.add(new VistaS("cienaga_muro", cvx, suelo(cvx, cvz, 3), cvz, c0[0], c0[4] - 70, c0[1], 6000));
        // (dentro del grupo: con la vista a 12 chunks, de mas lejos no se dibujaban; en el juego los de lejos los pone la lejania)
        l.add(new VistaS("cienaga_pilares", 6400, suelo(6400, 7440, 16), 7440, 6230, 165, 7290, 6000));
        l.add(new VistaS("cienaga_pilares_noche", 6400, suelo(6400, 7440, 16), 7440, 6230, 165, 7290, 18000));
        for (int[] cp : com.darkcraft.mapa.Morvos.CASCADAS)
            if (cp[0] == 6298 && cp[1] == 7193) {
                double px = cp[0] - cp[2] * 95, pz = cp[1] - cp[3] * 95;
                l.add(new VistaS("cienaga_pilar_cascada", px, suelo(px, pz, 10), pz, cp[0], cp[4] - 90, cp[1], 6000));
            }
        l.add(new VistaS("cienaga_arriba", 5450, Math.max(suelo(5450, 6500, 30), 330), 6500, 6300, 120, 7300, 6000));
        int[] tu = com.darkcraft.mapa.Morvos.TUNELES[0];
        double[] te = com.darkcraft.mapa.Morvos.ejeTunel(0, 0.86);
        l.add(new VistaS("cienaga_tunel", te[0], te[2] + 3.4, te[1], tu[2] + (tu[2] - tu[0]) * 0.2, tu[5] + 4,
                tu[3] + (tu[3] - tu[1]) * 0.2, 6000));
        for (int[] cm : com.darkcraft.mapa.Morvos.CASCADAS)
            if (cm[0] == 6157 && cm[1] == 9726) {
                double mx2 = cm[0] - cm[2] * 190, mz2 = cm[1] - cm[3] * 190;
                l.add(new VistaS("cienaga_mar", mx2, com.darkcraft.mapa.Terreno.MAR + 8, mz2, cm[0], cm[4] - 110, cm[1], 6000));
            }
        int[] pa = com.darkcraft.mapa.Morvos.PASOS[0];
        double pvx = pa[0] + (pa[2] - pa[0]) * 0.3, pvz = pa[1] + (pa[3] - pa[1]) * 0.3;
        l.add(new VistaS("cienaga_paso", pvx, suelo(pvx, pvz, 6), pvz, pa[2], suelo(pa[2], pa[3], 0) + 20, pa[3], 6000));
        // (parte 10o) la Ciudad Portuaria (sin la ciudad: el terreno; con la vista a 12 chunks, todo a menos de unos 190): desde
        // el muelle mirando al norte (como la imagen: el acantilado verde con su cascada a la izquierda y, al fondo, la cascada
        // del rio), desde el mar, el acantilado verde de cerca (la caliza, el musgo y una cascada), la cascada del rio desde el
        // canal, las gradas desde la tira, el cerro del castillo, los acantilados del norte desde el mar, el astillero, el mar
        // hacia el horizonte y el muelle de noche
        double ti = com.darkcraft.mapa.Puerto.TIRA, mar = com.darkcraft.mapa.Terreno.MAR;
        l.add(new VistaS("puerto_muelle", 11150, ti + 2.6, -3700, 11085, 128, -3925, 6000));
        l.add(new VistaS("puerto_mar", 11230, mar + 28, -3700, 11060, 150, -3780, 6000));
        l.add(new VistaS("puerto_acantilado_cerca", 11068, ti + 2.6, -3690, 11030, 106, -3712, 6000));
        int[] rio = com.darkcraft.mapa.Puerto.cascadaRio(com.darkcraft.mapa.Terreno.get());
        if (rio != null) {
            int zm = rio[1] + rio[7] / 2;
            l.add(new VistaS("puerto_cascada_rio", rio[0] + 70, ti + 2.6, zm + 18, rio[0], 125, zm, 6000));
        }
        l.add(new VistaS("puerto_gradas", 11140, ti + 2.6, -4000, 10990, 170, -4090, 6000));
        l.add(new VistaS("puerto_castillo", 10905, 305, -4045, com.darkcraft.mapa.Puerto.CASTILLO_X, com.darkcraft.mapa.Puerto.CASTILLO_Y,
                com.darkcraft.mapa.Puerto.CASTILLO_Z, 6000));
        l.add(new VistaS("puerto_acantilados", 10240, mar + 18, -5640, 10080, 165, -5720, 6000));
        l.add(new VistaS("puerto_astillero", 10850, ti + 2.6, -4780, 10650, 140, -4930, 6000));
        l.add(new VistaS("puerto_horizonte", 11158, ti + 3.5, -3760, 12500, mar + 6, -3760, 6000));
        l.add(new VistaS("puerto_muelle_noche", 11150, ti + 2.6, -3700, 11085, 128, -3925, 18000));
        // (parte 10p) el puerto: el faro en la punta del rompeolas (de dia y de noche), desde un pantalan hacia el muelle y los
        // puestos del pescado
        l.add(new VistaS("puerto_faro", 11262, ti + 3.5, -4236, 11316, 92, -4262, 6000));
        l.add(new VistaS("puerto_faro_noche", 11262, ti + 3.5, -4236, 11316, 92, -4262, 18000));
        l.add(new VistaS("puerto_pantalan", 11196, ti + 2.6, -3771, 11140, 76, -3762, 6000));
        l.add(new VistaS("puerto_puestos", 11162, ti + 2.6, -3792, 11150, 69, -3777, 6000));
        // (parte 11d) la ciudad nueva (casas goticas, calles en curva, plazas, pasadizos, patios; abandonada y en ruinas): la
        // plaza del mercado a pie y desde arriba, la calle mayor, un pasadizo, una casa hundida, una sala y el salon de una
        // mansion por dentro, las gradas desde la tira y una calle de la quinta, la plaza del arbol aureo, la avenida, el
        // mirador, la calle real, la ciudad alta desde arriba, y de noche
        l.add(new VistaS("puerto_ciudad_mercado", 11136.5, ti + 2.6, -3690.5, 11116.5, 69, -3705.5, 6000));
        l.add(new VistaS("puerto_ciudad_mercado_alto", 11169.5, 105, -3664.5, 11114.5, 70, -3709.5, 6000));
        l.add(new VistaS("puerto_ciudad_calle_mayor", 11128.7, ti + 2.6, -3926, 11134.7, 69, -3896, 6000));
        l.add(new VistaS("puerto_ciudad_pasadizo", 11157.5, ti + 2.6, -3928.5, 11148.5, 68.5, -3929.5, 6000));
        l.add(new VistaS("puerto_ciudad_hundida", 11223.5, ti + 22, -4135.5, 11209.5, 72, -4144.5, 6000));
        l.add(new VistaS("puerto_ciudad_sala", 11223.5, ti + 2.6, -4166.5, 11218.5, 67.6, -4175.5, 6000));
        l.add(new VistaS("puerto_ciudad_salon", 11074.5, ti + 2.6, -3862.5, 11068.5, 67.8, -3873.5, 6000));
        l.add(new VistaS("puerto_ciudad_gradas", 11200, 190, -4000, 11000, 170, -4110, 6000));
        l.add(new VistaS("puerto_ciudad_gradas_calle", 10989.3, 146.6, -4121.5, 10995.3, 147, -4091.5, 6000));
        l.add(new VistaS("puerto_ciudad_alta_plaza", 10887.5, suelo(10887.5, -3629.5, 1.6), -3629.5, 10840, 262, -3640, 6000));
        l.add(new VistaS("puerto_ciudad_alta_avenida", 10984, suelo(10984, -3639.5, 1.6), -3639.5, 10900, 252, -3640, 6000));
        l.add(new VistaS("puerto_ciudad_alta_mirador", 11033.3, suelo(11033.3, -3693.8, 1.6), -3693.8, 11030, 240, -3800, 6000));
        l.add(new VistaS("puerto_ciudad_alta_real", 10948.9, suelo(10948.9, -3708.1, 1.6), -3708.1, 10955, 248, -3678, 6000));
        l.add(new VistaS("puerto_ciudad_alta_vista", 11090, 300, -3600, 10900, 250, -3700, 6000));
        l.add(new VistaS("puerto_ciudad_noche", 11128.7, ti + 2.6, -3926, 11134.7, 69, -3896, 18000));
        l.add(new VistaS("puerto_ciudad_alta_noche", 11090, 300, -3600, 10900, 250, -3700, 18000));
        // (parte 11f) la muralla de la region: la puerta del Paramo desde fuera, desde dentro y desde el paso, el adarve, una
        // torre, un tramo roto, el rio que pasa por debajo, la muralla por el monte, una subida al adarve, la puerta de noche y
        // la muralla de lejos (los numeros salen de MuroRegion: si cambia la muralla, sacarlos otra vez)
        l.add(new VistaS("puerto_muro_puerta_fuera", 8480.6, 169.0, -1579.5, 8452.1, 173.0, -1634.6, 6000));
        l.add(new VistaS("puerto_muro_puerta_dentro", 8422.5, 172.0, -1681.2, 8452.1, 173.0, -1634.6, 6000));
        l.add(new VistaS("puerto_muro_puerta_paso", 8448.5, 163.6, -1642.1, 8470.5, 165.0, -1599.1, 6000));
        l.add(new VistaS("puerto_muro_adarve", 9775.9, 217.6, -2295.5, 9720.1, 216.0, -2272.9, 6000));
        l.add(new VistaS("puerto_muro_torre", 8346.3, 176.0, -1514.8, 8298.9, 209.0, -1552.2, 6000));
        l.add(new VistaS("puerto_muro_brecha", 7670.7, 193.0, -1177.5, 7657.6, 178.0, -1224.8, 6000));
        l.add(new VistaS("puerto_muro_rio", 6968.7, 170.0, -899.7, 7000.0, 167.0, -932.0, 6000));
        l.add(new VistaS("puerto_muro_monte", 7709.6, 469.0, -6326.0, 7575.5, 653.0, -6252.5, 6000));
        l.add(new VistaS("puerto_muro_subida", 7790.0, 178.0, -1329.1, 7833.1, 198.0, -1322.0, 6000));
        l.add(new VistaS("puerto_muro_puerta_noche", 8480.6, 169.0, -1579.5, 8452.1, 173.0, -1634.6, 18000));
        l.add(new VistaS("puerto_muro_lejos", 8403.3, 223.0, -1249.4, 8256.6, 201.0, -1533.8, 6000));
        // (parte 10t) la catedral: la fachada desde la plaza del arbol, el costado con los arbotantes, la nave hacia el altar,
        // el roseton desde dentro, la linterna del crucero desde abajo y la fachada de noche
        l.add(new VistaS("puerto_catedral", 10796, suelo(10796, -3586, 1.6), -3586, 10782, 292, -3640, 6000));
        l.add(new VistaS("puerto_catedral_lado", 10736, 266, -3712, 10728, 278, -3640, 6000));
        l.add(new VistaS("puerto_catedral_nave", 10776, 253.8, -3640, 10702, 263, -3640, 6000));
        l.add(new VistaS("puerto_catedral_roseton", 10734, 254.5, -3640, 10782, 283, -3640, 6000));
        l.add(new VistaS("puerto_catedral_crucero", 10724, 253.8, -3646, 10719, 318, -3638, 6000));
        l.add(new VistaS("puerto_catedral_noche", 10796, suelo(10796, -3586, 1.6), -3586, 10782, 292, -3640, 18000));
        // (parte 10u) el castillo: desde las gradas y el mar, la puerta del sur desde la cuesta, el patio de armas, el patio de
        // honor, el gran salon, la sala del senor en la torre del homenaje, la capilla y de noche
        // (parte 12h1) el castillo nuevo por fuera: desde la otra orilla del sur, la puerta del sur de la muralla de fuera (desde
        // el puente de la ciudad), la escalinata del sur, el Puente Mayor desde la puerta del anejo, desde el fondo de la garganta,
        // la escalinata del oeste, el patio de armas con el cuerpo y la gran torre, la gran torre hacia arriba, el Puente
        // Cubierto, el anejo con su Gran Puerta y su foso, el foso seco, el adarve de la muralla de dentro, desde el mar y de
        // noche
        l.add(new VistaS("puerto_castillo_sur", 10790, 262, -3925, 10790, 340, -4150, 6000));
        l.add(new VistaS("puerto_castillo_puerta_sur", 10802.5, 252, -3966, 10802.5, 262, -3990, 6000));
        l.add(new VistaS("puerto_castillo_escalinata_sur", 10802.5, 252, -4006, 10802.5, 286, -4070, 6000));
        l.add(new VistaS("puerto_castillo_puente_mayor", 10600.5, 256, -4185.5, 10660, 268, -4185.5, 6000));
        // (en la build 139 la de la garganta quedo dentro de su pared y la de la escalinata dentro del segundo peldano)
        l.add(new VistaS("puerto_castillo_garganta", 10640.5, 179, -4126.5, 10622.5, 236, -4185.5, 6000));
        l.add(new VistaS("puerto_castillo_escalinata", 10649.5, 256, -4185.5, 10712, 292, -4185.5, 6000));
        l.add(new VistaS("puerto_castillo_patio", 10735, 298, -4165, 10776, 360, -4228, 6000));
        l.add(new VistaS("puerto_castillo_gran_torre", 10742, 298, -4228, 10776, 470, -4228, 6000));
        l.add(new VistaS("puerto_castillo_cubierto", 10655, 254, -4302, 10630, 300, -4262, 6000));
        l.add(new VistaS("puerto_castillo_anejo", 10405, 256, -4232, 10446, 266, -4217, 6000));
        l.add(new VistaS("puerto_castillo_foso", 10690, 255, -4362, 10760, 250, -4350, 6000));
        l.add(new VistaS("puerto_castillo_adarve", 10755.5, 322, -4282, 10790.5, 323, -4287, 6000));
        // (parte 12h2) por dentro: la sala del trono desde la entrada y desde el estrado, el gran salon, un pasillo, la
        // biblioteca, la escalera grande, el caracol de una torre y los puentes cubiertos entre torres
        l.add(new VistaS("puerto_castillo_trono", 10799.5, 307, -4241.5, 10826, 310, -4241.5, 6000));
        l.add(new VistaS("puerto_castillo_trono_estrado", 10822.5, 309, -4241.5, 10798, 309, -4244, 6000));
        l.add(new VistaS("puerto_castillo_salon", 10797.5, 306, -4261.5, 10829, 309, -4259, 6000));
        l.add(new VistaS("puerto_castillo_pasillo", 10800.5, 322, -4258.5, 10830, 323, -4258, 6000));
        l.add(new VistaS("puerto_castillo_biblioteca", 10798.5, 322, -4196.5, 10828, 326, -4194, 6000));
        l.add(new VistaS("puerto_castillo_escalera", 10792.5, 298, -4226.5, 10788, 303, -4238, 6000));
        l.add(new VistaS("puerto_castillo_caracol", 10787.5, 314, -4267.5, 10782.5, 318, -4267.5, 6000));
        l.add(new VistaS("puerto_castillo_puentes", 10755, 392, -4250, 10782, 388, -4248, 6000));
        // (parte 12h3) el patio de armas, la capilla por fuera y por dentro, el coliseo desde las gradas, desde la arena y por
        // fuera, los cuarteles y el patio de practicas
        l.add(new VistaS("puerto_castillo_patio_armas", 10728.5, 302, -4150.5, 10760, 326, -4228, 6000));
        l.add(new VistaS("puerto_castillo_capilla", 10718.5, 298, -4152.5, 10745, 306, -4132, 6000));
        l.add(new VistaS("puerto_castillo_capilla_dentro", 10733.5, 298, -4132.5, 10771, 302, -4132.5, 6000));
        l.add(new VistaS("puerto_castillo_coliseo", 10507.5, 270, -4236.5, 10507.5, 256, -4266, 6000));
        l.add(new VistaS("puerto_castillo_coliseo_arena", 10507.5, 255, -4250.5, 10507.5, 268, -4280, 6000));
        l.add(new VistaS("puerto_castillo_coliseo_fuera", 10470.5, 255, -4205.5, 10507, 268, -4245, 6000));
        l.add(new VistaS("puerto_castillo_cuarteles", 10520.5, 255, -4130.5, 10490, 260, -4108, 6000));
        // (parte 12h4) por debajo: el aljibe, las mazmorras, la sala del verdugo, la cripta y las catacumbas
        l.add(new VistaS("puerto_castillo_aljibe", 10797.5, 290, -4225.5, 10820, 290, -4210, 6000));
        l.add(new VistaS("puerto_castillo_mazmorras", 10793.5, 282, -4260.5, 10830, 282.5, -4260.5, 6000));
        l.add(new VistaS("puerto_castillo_verdugo", 10794.5, 282, -4219.5, 10800, 282, -4219.5, 6000));
        l.add(new VistaS("puerto_castillo_cripta", 10735.5, 290, -4132.5, 10766, 290, -4132.5, 6000));
        l.add(new VistaS("puerto_castillo_catacumbas", 10734.5, 274, -4160.5, 10734.5, 274.5, -4198, 6000));
        // (parte 12h4) los pasadizos secretos (detras de las paredes ilusorias) y los atajos (las puertas que solo se abren
        // desde un lado)
        l.add(new VistaS("puerto_castillo_tesoro", 10825.5, 290, -4238.5, 10819, 290.5, -4244, 6000));
        l.add(new VistaS("puerto_castillo_celda_olvidada", 10828.5, 282, -4270.5, 10827, 282.5, -4278, 6000));
        l.add(new VistaS("puerto_castillo_tumba", 10727.5, 290, -4129.5, 10722, 290.5, -4133, 6000));
        l.add(new VistaS("puerto_castillo_atajo_cubierto", 10700.5, 306, -4260.5, 10707.5, 307, -4260.5, 6000));
        l.add(new VistaS("puerto_castillo_postigo", 10774.5, 298, -4246, 10782.5, 299, -4248.5, 6000));
        // (parte 12h5) lo de cada sala: desde la puerta de cada cuarto, mirando dentro; el claustro, un pasillo de los nobles,
        // una torre y los restos del patio de armas
        l.add(new VistaS("puerto_castillo_cocina", 10798.5, 298, -4260.3, 10798.5, 298.4, -4266.5, 6000));
        l.add(new VistaS("puerto_castillo_cuartel", 10798.5, 298, -4194.7, 10798.5, 298.4, -4189.5, 6000));
        l.add(new VistaS("puerto_castillo_consejo", 10835.3, 306, -4219.5, 10840.5, 306.4, -4219.5, 6000));
        l.add(new VistaS("puerto_castillo_capilla_privada", 10835.3, 306, -4211.5, 10840.5, 306.4, -4211.5, 6000));
        l.add(new VistaS("puerto_castillo_estudio", 10789.7, 306, -4251.5, 10784.5, 306.4, -4251.5, 6000));
        l.add(new VistaS("puerto_castillo_dormitorio", 10789.7, 338, -4203.5, 10784.5, 338.4, -4203.5, 6000));
        l.add(new VistaS("puerto_castillo_claustro", 10799.5, 302, -4203.5, 10815, 298, -4221, 6000));
        l.add(new VistaS("puerto_castillo_pasillo_noble", 10832.5, 338, -4201.5, 10832.5, 339, -4232, 6000));
        l.add(new VistaS("puerto_castillo_torre_cuarto", 10709, 306, -4261, 10719.5, 306.4, -4250.5, 6000));
        l.add(new VistaS("puerto_castillo_gran_torre_aposentos", 10782.5, 354, -4233.5, 10772, 354.2, -4223, 6000));
        l.add(new VistaS("puerto_castillo_patio_restos", 10726.5, 298, -4166.5, 10750, 298.5, -4196, 6000));
        l.add(new VistaS("puerto_castillo_mar", 11010, 330, -4090, 10800, 360, -4200, 6000));
        l.add(new VistaS("puerto_castillo_noche", 11010, 330, -4090, 10800, 360, -4200, 18000));
        // (parte 11i) las puertas de madera tallada de las iglesias, de cerca: la portada mayor de la catedral, la de la capilla del
        // castillo, la de la iglesia del arrabal del oeste y la de la ermita de los pescadores (`-f plan=sitios:puertas`)
        l.add(new VistaS("puerto_puertas_catedral", 10789.5, 253.7, -3638.5, 10781.5, 253.4, -3640.5, 6000));
        l.add(new VistaS("puerto_puertas_iglesia", 10490.5, 252.7, -3500.5, 10484.5, 252.2, -3502, 6000));
        l.add(new VistaS("puerto_puertas_ermita", 10606.5, 68.6, -5025.5, 10604, 68.4, -5032, 6000));
        // (parte 12c) las entradas: el rellano y los peldanos delante de la portada de la catedral, de la iglesia del arrabal,
        // de la iglesia de la aldea del vado y del faro, y el camino de la puerta del sur de la muralla (`-f plan=sitios:entrada`)
        l.add(new VistaS("puerto_entrada_catedral", 10793.5, suelo(10793, -3641, 1.6), -3640.5, 10781.5, 252.6, -3640.5, 6000));
        l.add(new VistaS("puerto_entrada_iglesia", 10494.5, suelo(10494, -3502, 1.6), -3501.5, 10484.5, 251.6, -3502, 6000));
        l.add(new VistaS("puerto_entrada_aldea", 8292.5, suelo(8292, -4400, 1.6), -4399.5, 8283, 190.5, -4400, 6000));
        l.add(new VistaS("puerto_entrada_faro", 11303.5, suelo(11303, -4262, 1.6), -4261.5, 11312.5, 69, -4262, 6000));
        l.add(new VistaS("puerto_entrada_muralla_sur", 10950.5, suelo(10950, -3398, 1.6), -3397.5, 10950.5, 256.5, -3382, 6000));
        // (la puerta de atras de una casa del arrabal, con la cancela del huerto delante)
        l.add(new VistaS("puerto_entrada_huerto", 10486.5, suelo(10486, -3401, 1.6), -3400.5, 10492.5, 251, -3400.5, 6000));
        // (parte 12e) el tiempo de la ciudad: cubierto de nubes gris oscuro de tormenta y, a ratos, la llovizna fina (en estas
        // capturas, puesta: Tormentas.pruebaLlovizna; en las demas del puerto, sin llovizna): desde el muelle hacia el mercado y
        // hacia la bahia con los barcos, desde el mirador de la ciudad alta (sin llovizna) y de noche
        l.add(new VistaS("puerto_tiempo_llovizna", 11150, ti + 2.6, -3700, 11085, 128, -3925, 6000));
        l.add(new VistaS("puerto_tiempo_llovizna_bahia", 11168, ti + 2.6, -3712, 11240, 70, -3700, 6000));
        l.add(new VistaS("puerto_tiempo_cielo", 11033.3, suelo(11033.3, -3693.8, 1.6), -3693.8, 11030, 240, -3800, 6000));
        l.add(new VistaS("puerto_tiempo_llovizna_noche", 11136.5, ti + 2.6, -3690.5, 11116.5, 69, -3705.5, 18000));
        // (parte 10v) las murallas, las puertas y los puentes de la garganta: la puerta del oeste por fuera y por dentro, la del
        // sur, el adarve, el puente del castillo de lado y por encima, el del este desde el fondo de la garganta, la muralla del
        // norte por fuera (sube hasta el castillo) y la puerta del oeste de noche
        l.add(new VistaS("puerto_murallas_oeste", 10626, suelo(10626, -3524, 1.6), -3524, 10668, 262, -3500, 6000));
        // (build 120: con la ciudad nueva, a ras del suelo la camara quedaba dentro de un arbol: mas alto)
        l.add(new VistaS("puerto_murallas_oeste_dentro", 10704, suelo(10704, -3489, 13), -3489, 10668, 262, -3500, 6000));
        l.add(new VistaS("puerto_murallas_sur", 10964, suelo(10964, -3348, 1.6), -3348, 10950, 262, -3382, 6000));
        l.add(new VistaS("puerto_murallas_adarve", 10669.5, 261.6, -3436.5, 10668.5, 262, -3600, 6000));
        l.add(new VistaS("puerto_murallas_puente", 10850, 250, -3942, 10802, 238, -3954, 6000));
        l.add(new VistaS("puerto_murallas_puente_tablero", 10802.5, 253.6, -3984.5, 10802.5, 253, -3900, 6000));
        l.add(new VistaS("puerto_murallas_garganta", 10935, 183, -3905, 10958, 246, -3905, 6000));
        l.add(new VistaS("puerto_murallas_norte", 11030, 266, -4345, 10950, 275, -4285, 6000));
        l.add(new VistaS("puerto_murallas_noche", 10626, suelo(10626, -3524, 1.6), -3524, 10668, 262, -3500, 18000));
        // (parte 10w) los barcos amarrados: el galeon desde su pantalan y desde la bahia, en su cubierta, el otro galeon, una
        // barca y un bote, una carabela y de noche (los barcos se mecen: el ancla dibuja el barco entero)
        l.add(new VistaS("puerto_barcos_galeon", 11274, 69.6, -4127.5, 11248, 72, -4138, 6000));
        l.add(new VistaS("puerto_barcos_bahia", 11312, 78, -4108, 11240, 70, -4136, 6000));
        l.add(new VistaS("puerto_barcos_cubierta", 11252.5, 68.6, -4140.5, 11262, 77, -4136, 6000));
        // (parte 12a) el agua junto al casco: desde el pantalan, mirando la linea de flotacion del galeon y la de la barca
        l.add(new VistaS("puerto_barcos_agua_galeon", 11239.5, 68.8, -4130.5, 11246, 63.9, -4134.5, 6000));
        l.add(new VistaS("puerto_barcos_agua_barca", 11232.5, 68.8, -4129.5, 11238, 64, -4125.5, 6000));
        l.add(new VistaS("puerto_barcos_agua_pasarela", 11256.5, 68.6, -4129.5, 11251, 67.5, -4134, 6000));
        l.add(new VistaS("puerto_barcos_galeon_sur", 11204, 69.6, -3836.5, 11184, 72, -3848, 6000));
        l.add(new VistaS("puerto_barcos_barca", 11228, 68.6, -4129.5, 11238, 64.5, -4124, 6000));
        l.add(new VistaS("puerto_barcos_carabela", 11196, 68.6, -3698.5, 11179, 71, -3707, 6000));
        l.add(new VistaS("puerto_barcos_noche", 11274, 69.6, -4127.5, 11248, 72, -4138, 18000));
        // (parte 11a) los que navegan (con el reloj de los barcos parado donde pasan mas cerca de su ancla: la barca, la
        // carabela y el galeon de fuera), el galeon de la grada del astillero y la barca del varadero (quietos)
        l.add(new VistaS("puerto_barcos_navega_barca", 11440, 69, -3425, 11470, 65, -3450, 6000));
        l.add(new VistaS("puerto_barcos_navega_carabela", 11428, 70, -3866, 11460, 67, -3900, 6000));
        l.add(new VistaS("puerto_barcos_navega_galeon", 11560, 74, -3770, 11670, 70, -3800, 6000));
        l.add(new VistaS("puerto_barcos_obra", 10790, 73, -4813, 10830, 69, -4819, 6000));
        l.add(new VistaS("puerto_barcos_varadero", 10675, 72, -4995, 10650, 66, -4982, 6000));
        l.add(new VistaS("puerto_barcos_proa", 11290, 70, -4134, 11270, 69, -4139, 6000));
        l.add(new VistaS("puerto_barcos_popa", 11222, 70, -4146, 11231, 70, -4139, 6000));
        // (parte 10x) el astillero: la bateria de las atarazanas desde el mar, una grada con su arco, dentro de dos naves (el
        // casco forrado a medias y el esqueleto de cuadernas), el galeon que se apareja en el dique, una grua de rueda, la rueda
        // del aserradero, la cordeleria, la veleria, la puerta y de noche
        l.add(new VistaS("puerto_astillero_mar", 10960, 85, -4900, 10840, 74, -4860, 6000));
        l.add(new VistaS("puerto_astillero_grada", 10872, 70, -4832, 10829, 72, -4840, 6000));
        l.add(new VistaS("puerto_astillero_nave", 10736.5, 69.6, -4866.5, 10790, 73, -4860, 6000));
        l.add(new VistaS("puerto_astillero_esqueleto", 10745.5, 72.6, -4882.5, 10755, 70, -4888, 6000));
        l.add(new VistaS("puerto_astillero_galeon", 10930, 72, -4803, 10903, 75, -4786, 6000));
        l.add(new VistaS("puerto_astillero_grua", 10812, 70, -4869, 10794, 74, -4877, 6000));
        l.add(new VistaS("puerto_astillero_serreria", 10716, 71, -4812, 10704, 69, -4824, 6000));
        l.add(new VistaS("puerto_astillero_cordeleria", 10775.5, 70.4, -4767.5, 10850, 68, -4768, 6000));
        l.add(new VistaS("puerto_astillero_veleria", 10790.5, 74.6, -4784.5, 10830, 73, -4782, 6000));
        l.add(new VistaS("puerto_astillero_puerta", 11090, 74, -4580, 11110, 72, -4556, 6000));
        l.add(new VistaS("puerto_astillero_noche", 10960, 85, -4900, 10840, 74, -4860, 18000));
        // el barrio de los pescadores: desde arriba, la calle, la ermita, el varadero y el embarcadero con sus barcas
        l.add(new VistaS("puerto_astillero_pescadores", 10690, 105, -4930, 10610, 70, -5000, 6000));
        l.add(new VistaS("puerto_astillero_pescadores_calle", 10604.5, 68.6, -4943, 10604.5, 68, -5020, 6000));
        l.add(new VistaS("puerto_astillero_pescadores_ermita", 10612, 72, -5018, 10603, 74, -5037, 6000));
        l.add(new VistaS("puerto_astillero_pescadores_varadero", 10675, 72, -4995, 10650, 66, -4982, 6000));
        l.add(new VistaS("puerto_astillero_pescadores_embarcadero", 10700, 70, -4950, 10690, 66, -4965, 6000));
        l.add(new VistaS("puerto_astillero_pescadores_noche", 10604.5, 68.6, -4943, 10604.5, 68, -5020, 18000));
        // (parte 10y) los campos y las aldeas de lo alto: el arrabal de la puerta del oeste con la plaza, la iglesia por fuera y
        // por dentro y el cementerio; la granja; los molinos; la aldea del molino con su fuente; el puente de la garganta (de
        // lado y por encima); la aldea del norte con la ermita; los campos desde arriba; y el arrabal de noche
        l.add(new VistaS("puerto_campos_arrabal", 10640, 276, -3545, 10500, 252, -3500, 6000));
        l.add(new VistaS("puerto_campos_plaza", 10527.5, 251, -3501.5, 10470, 258, -3503, 6000));
        l.add(new VistaS("puerto_campos_iglesia", 10522, 260, -3484, 10474, 264, -3506, 6000));
        l.add(new VistaS("puerto_campos_iglesia_dentro", 10482.5, 251, -3502.5, 10462, 253, -3502.5, 6000));
        l.add(new VistaS("puerto_campos_cementerio", 10490, 262, -3478, 10472, 251, -3491, 6000));
        l.add(new VistaS("puerto_campos_granja", 10285, 248, -3272, 10245, 236, -3245, 6000));
        // (desde la parte 12h, los molinos estan al sur del anejo del castillo)
        l.add(new VistaS("puerto_campos_molinos", 10496, 266, -3990, 10531, 262, -4030, 6000));
        l.add(new VistaS("puerto_campos_molinos_garganta", 10610, 275, -3990, 10530, 262, -3985, 6000));
        l.add(new VistaS("puerto_campos_aldea_molino", 10312, 261, -4294, 10299, 257, -4310, 6000));
        l.add(new VistaS("puerto_campos_puente", 10205, 236, -4866, 10150, 240, -4862, 6000));
        l.add(new VistaS("puerto_campos_puente_tablero", 10150.5, 251, -4892, 10150.5, 252, -4840, 6000));
        l.add(new VistaS("puerto_campos_aldea_norte", 10078, 259, -5158, 10050, 258, -5173, 6000));
        l.add(new VistaS("puerto_campos_campos", 10560, 330, -3300, 10420, 245, -3480, 6000));
        l.add(new VistaS("puerto_campos_noche", 10527.5, 251, -3501.5, 10470, 258, -3503, 18000));
        // (parte 10z) los campos de toda la region, tierra adentro (alrededor de 8000, -4200): el mosaico desde arriba, el trigo,
        // el olivar, la vina, el bosquete y los campos al atardecer
        l.add(new VistaS("puerto_campos_mosaico", 8150, 300, -4350, 7980, 185, -4180, 6000));
        l.add(new VistaS("puerto_campos_trigo", 8000.5, 184, -4232.5, 8006, 183, -4190, 6000));
        l.add(new VistaS("puerto_campos_olivar", 8000.5, 187, -4255.5, 8020, 183, -4298, 6000));
        l.add(new VistaS("puerto_campos_vina", 8112.5, 188, -4222.5, 8144, 186, -4183, 6000));
        l.add(new VistaS("puerto_campos_bosquete", 8001.5, 190, -4196.5, 8030, 186, -4158, 6000));
        l.add(new VistaS("puerto_campos_tarde", 8150, 230, -4300, 7980, 185, -4180, 11500));
        // las aldeas de tierra adentro: la del vado desde arriba y la plaza de cada una
        l.add(new VistaS("puerto_campos_aldea_vado", 8420, 290, -4520, 8300, 186, -4400, 6000));
        l.add(new VistaS("puerto_campos_aldea_vado_plaza", 8314.5, 188, -4400.5, 8270, 194, -4402, 6000));
        l.add(new VistaS("puerto_campos_aldea_oeste_plaza", 7014.5, 178, -3400.5, 6970, 184, -3402, 6000));
        l.add(new VistaS("puerto_campos_aldea_sur_plaza", 8214.5, 188, -2100.5, 8170, 194, -2102, 6000));
        l.add(new VistaS("puerto_campos_aldea_alta_plaza", 9614.5, 257, -5650.5, 9570, 263, -5652, 18000));
        // (parte 11h; desde la 12d, cada uno en su sitio) los animales: gaviotas posadas en el muelle y en los barcos y otras
        // volando; gaviotas dando vueltas sobre la darsena; un grupo de jabalies en un bosquete de los campos; el macho viejo de
        // cerca, en el bosquete; dos aguilas que dan vueltas delante del acantilado del norte, vistas desde lo alto; y otra vista
        // desde el mar, al pie de la pared (los pone faunaSitio poco antes de la captura; el bosquete y el acantilado, buscados
        // fuera del juego con Campos, Terreno y Puerto)
        l.add(new VistaS("puerto_fauna_gaviotas", 11150, ti + 2.6, -3700, 11200, mar + 2, -3712, 6000));
        l.add(new VistaS("puerto_fauna_gaviotas_vuelo", 11168, ti + 2.6, -3712, 11205, mar + 16, -3712, 6000));
        l.add(new VistaS("puerto_fauna_jabalies", 8030.5, suelo(8030.5, -4198.5, 2.5), -4198.5, 8030.5, suelo(8030.5, -4183.5, 0.3), -4183.5, 6000));
        l.add(new VistaS("puerto_fauna_viejo", 8030.5, suelo(8030.5, -4176.5, 0.5), -4176.5, 8030.5, suelo(8030.5, -4182.5, 0.2), -4182.5, 6000));
        // (desde la parte 12f, la camara en el borde mismo del acantilado: en la build 132, unos metros atras, el campo de lo
        // alto tapaba lo de delante de la pared y no se veian las aguilas)
        double[] borde = bordeAcantilado(10507.2, -5237.0, 10469.1, -5206.2);
        // (parte 12g: el aguila, a 14 de la camara y algo por debajo: a 50, en la build 136, era un punto en la niebla)
        double adx = 10507.2 - borde[0], adz = -5237.0 - borde[2], adl = Math.hypot(adx, adz);
        l.add(new VistaS("puerto_fauna_aguila", borde[0], borde[1], borde[2], borde[0] + adx / adl * 14, borde[1] - 4,
                borde[2] + adz / adl * 14, 6000));
        l.add(new VistaS("puerto_fauna_aguila_vuelo", 10534.6, mar + 5.5, -5259.1, 10503.4, 112, -5233.9, 6000));
        // (parte 12f) el cielo de cada region, sin shaders y con Luz Áurea: desde un mirador de cada una hacia donde se ve mas
        // cielo (los Prados hacia el sol de la tarde, al oeste, y hacia el arbol; Hondaraiz entre los troncos, hacia el sol de la
        // manana; Aurelia hacia su luna de dia), con el reloj a mediodia (las de hora fija, a la suya; los Prados tambien a
        // medianoche: tiene que salir la misma tarde)
        Object[][] cielos = {
                // (los Prados, por encima de las copas: en la build 134 la camara quedo dentro de un arbol; y no muy alta: a 70, en la
                // build 137, todo lo que se veia del suelo quedaba a mas de 120, en la niebla del borde de lo que se dibuja —12
                // chunks en la prueba, sin la lejania—)
                // (desde la parte 12h5, sobre el Lago Velado, a 95 de su orilla del oeste: en la build 140, a 26 sobre el suelo en
                // (-6500, 6300), la camara volvio a quedar dentro de un arbol —los arboles son 3 mas altos desde la 10e—)
                {"prados", -6150, 6700, 22, -9000, 30, 6700, 6000}, {"prados_arbol", -6150, 6700, 22, 600, 300, -1800, 6000},
                {"prados_medianoche", -6150, 6700, 22, -9000, 30, 6700, 18000},
                {"hondaraiz", 300, 9500, 2, 1300, 70, 9500, 6000}, {"ecos", -4700, 2300, 70, -4700, 80, 2900, 6000},
                {"aurelia", -7200, 60, 22, -7900, 560, 440, 6000}, {"sauceluto", -8610, -4300, 14, -8610, 50, -4600, 6000},
                {"cefiro", -9400, 3000, 90, -11000, 80, 3200, 6000}, {"altiplano", -1800, -2000, 4, 600, 300, -1800, 6000},
                {"lithar", -3500, -4000, 4, -3900, 60, -4600, 6000}, {"ferrogris", -1200, -5600, 4, 1000, 250, -8000, 6000},
                {"brezales", 1500, 5000, 5, 2300, 60, 6000, 6000}, {"corazon", 820, -1560, 25, 600, 300, -1800, 6000},
                {"paramo", 6600, 1800, 12, 7600, 100, 1800, 6000}, {"vael", 3800, -1400, 24, 4800, 100, -1400, 6000},
                {"escarcha", 7700, -8120, 20, 7700, 200, -9200, 6000}, {"cumbres", 2500, -7100, 160, 2600, 260, -7600, 6000},
                {"dientes", 0, -10700, 50, 0, 60, -11300, 6000}, {"fragua", -6000, -7000, 30, -6000, 200, -7600, 6000},
                {"cienaga", 7000, 6400, 4, 7800, 60, 7200, 6000}, {"yermo", -9400, -7800, 2, -8400, 60, -7800, 6000}};
        for (Object[] c : cielos) {
            double x = ((Number) c[1]).doubleValue(), z = ((Number) c[2]).doubleValue(), y = suelo(x, z, ((Number) c[3]).doubleValue());
            l.add(new VistaS("cielo_" + c[0], x, y, z, ((Number) c[4]).doubleValue(), y + ((Number) c[5]).doubleValue(),
                    ((Number) c[6]).doubleValue(), ((Number) c[7]).intValue()));
        }
        // (el mar, lejos de la isla de Carcava: al sur de Hondaraiz, sobre el agua, mirando al oeste)
        l.add(new VistaS("cielo_mar", -1500, 80, 11600, -2500, 110, 11600, 6000));
        // (parte 12g) lo hecho en Blender: el muestrario en el aire sobre el mar (lo pone muestraBlender antes de la primera
        // captura): las vallas y las cancelas de lejos, de cerca la de troncos, las cancelas y el palo, y los objetos redondos de
        // las casas en una mesa y en el suelo; y lo de verdad: la cerca de una huerta con su cancela en la aldea del vado, la de
        // troncos en un jardin de la ciudad alta y dos cuartos de casas de la ciudad alta con los objetos nuevos
        l.add(new VistaS("blender_vallas", MV_X + 16.5, MV_Y + 7, MV_Z + 17.5, MV_X + 6, MV_Y, MV_Z + 5, 6000));
        // (las de cerca, de pie en el suelo del muestrario: la camara a 1,62 por encima de los pies; la mira, desde los pies)
        l.add(new VistaS("blender_vallas_troncos", MV_X + 2.6, MV_Y, MV_Z + 2.2, MV_X + 2.4, MV_Y - 1.0, MV_Z + 0.5, 6000));
        l.add(new VistaS("blender_cancela", MV_X + 3.5, MV_Y, MV_Z + 9.6, MV_X + 3.5, MV_Y - 1.1, MV_Z + 7.5, 6000));
        l.add(new VistaS("blender_cancela_abierta", MV_X + 6.2, MV_Y, MV_Z + 9.6, MV_X + 7.5, MV_Y - 1.0, MV_Z + 7.6, 6000));
        l.add(new VistaS("blender_palo", MV_X + 13.6, MV_Y, MV_Z + 9.0, MV_X + 11.5, MV_Y, MV_Z + 7.5, 6000));
        l.add(new VistaS("blender_objetos", MV_X + 5, MV_Y, MV_Z + 18.0, MV_X + 5, MV_Y - 1.2, MV_Z + 14.5, 6000));
        l.add(new VistaS("blender_objetos_mesa", MV_X + 1.5, MV_Y, MV_Z + 15.8, MV_X + 1.5, MV_Y - 0.4, MV_Z + 14.5, 6000));
        l.add(new VistaS("blender_objetos_noche", MV_X + 1.5, MV_Y, MV_Z + 15.8, MV_X + 1.5, MV_Y - 0.4, MV_Z + 14.5, 18000));
        l.add(new VistaS("blender_barril", MV_X + 8.5, MV_Y, MV_Z + 16.5, MV_X + 8.0, MV_Y - 1.0, MV_Z + 14.5, 6000));
        l.add(new VistaS("blender_vallas_aldea", 8266, 192, -4322, 8275, 188, -4329, 6000));
        l.add(new VistaS("blender_vallas_jardin", 10850, 254.5, -3519, 10842, 251.5, -3518, 6000));
        l.add(new VistaS("blender_casa_cuarto", 11025.5, 255.4, -3514.5, 11028.5, 254.3, -3514.5, 6000));
        l.add(new VistaS("blender_casa_cuarto2", 11025.5, 249.4, -3730.5, 11022.5, 248.3, -3733.5, 6000));
        return l.toArray(new VistaS[0]);
    }

    /** Donde va el muestrario de lo hecho en Blender (parte 12g): en el aire, sobre el mar al sur de Hondaraiz. */
    private static final int MV_X = -1700, MV_Y = 200, MV_Z = 11650;
    private static boolean muestraPuesta;

    /**
     * El muestrario de lo hecho en Blender (parte 12g), una vez: sobre un suelo de hierba, la valla de troncos (una fila con una
     * esquina) y la de troncos muerta, la de roble viejo con una cancela cerrada y otra abierta, las de madera negra, gris,
     * caoba y azul de dos en dos, tres postes de roble uno encima de otro (un palo: las espalderas, el pozo) y una cancela de
     * madera gris entre dos muros (en el muro, mas baja), unidas con lo de al lado como al ponerlas a mano; y los objetos
     * redondos de las casas: las velas derretidas, el candelabro, la jarra con las copas y la comida en cuatro mesas, y las
     * vasijas y dos barriles tumbados en el suelo.
     */
    private static void muestraBlender(ServerLevel lvl) {
        if (muestraPuesta) return;
        muestraPuesta = true;
        java.util.function.Function<String, net.minecraft.world.level.block.state.BlockState> b =
                id -> com.darkcraft.bloques.Bloques.de(id).defaultBlockState();
        List<BlockPos> unir = new ArrayList<>();
        java.util.function.BiConsumer<BlockPos, net.minecraft.world.level.block.state.BlockState> pon = (q, st) -> {
            lvl.setBlock(q, st, 2);
            unir.add(q);
        };
        net.minecraft.world.level.block.state.BlockState hierba = b.apply("hierba_verde");
        for (int x = MV_X - 2; x <= MV_X + 15; x++)
            for (int z = MV_Z - 2; z <= MV_Z + 17; z++)
                lvl.setBlock(new BlockPos(x, MV_Y - 1, z), hierba, 2);
        for (int i = 0; i <= 6; i++) pon.accept(new BlockPos(MV_X + i, MV_Y, MV_Z), b.apply("valla_troncos"));
        for (int k = 1; k <= 2; k++) pon.accept(new BlockPos(MV_X + 6, MV_Y, MV_Z + k), b.apply("valla_troncos"));
        for (int i = 0; i <= 5; i++) pon.accept(new BlockPos(MV_X + i, MV_Y, MV_Z + 4), b.apply("valla_troncos_muerta"));
        for (int i = 0; i <= 9; i++) {
            BlockPos q = new BlockPos(MV_X + i, MV_Y, MV_Z + 7);
            if (i == 3 || i == 7)
                pon.accept(q, b.apply("madera_roble_cancela")
                        .setValue(net.minecraft.world.level.block.FenceGateBlock.FACING, net.minecraft.core.Direction.SOUTH)
                        .setValue(net.minecraft.world.level.block.FenceGateBlock.OPEN, i == 7));
            else pon.accept(q, b.apply("madera_roble_valla"));
        }
        String[] maderas = {"madera_negra", "madera_gris", "madera_caoba", "madera_azul"};
        for (int k = 0; k < maderas.length; k++)
            for (int i = 0; i < 2; i++) pon.accept(new BlockPos(MV_X + 3 * k + i, MV_Y, MV_Z + 10), b.apply(maderas[k] + "_valla"));
        for (int y = 0; y < 3; y++) pon.accept(new BlockPos(MV_X + 11, MV_Y + y, MV_Z + 7), b.apply("madera_roble_valla"));
        pon.accept(new BlockPos(MV_X + 12, MV_Y, MV_Z + 4), b.apply("sillar_gris_muro"));
        pon.accept(new BlockPos(MV_X + 14, MV_Y, MV_Z + 4), b.apply("sillar_gris_muro"));
        pon.accept(new BlockPos(MV_X + 13, MV_Y, MV_Z + 4), b.apply("madera_gris_cancela")
                .setValue(net.minecraft.world.level.block.FenceGateBlock.FACING, net.minecraft.core.Direction.SOUTH));
        for (BlockPos q : unir)
            lvl.setBlock(q, net.minecraft.world.level.block.Block.updateFromNeighbourShapes(lvl.getBlockState(q), lvl, q), 2);
        // los objetos redondos: en cuatro mesas y en el suelo, mirando al sur (a la camara)
        String[] enMesa = {"velas_derretidas", "candelabro_mesa", "jarra_copas", "comida_mesa"};
        for (int i = 0; i < enMesa.length; i++) {
            lvl.setBlock(new BlockPos(MV_X + i, MV_Y, MV_Z + 14), b.apply("mesa_roble"), 2);
            lvl.setBlock(new BlockPos(MV_X + i, MV_Y + 1, MV_Z + 14), mirando(b.apply(enMesa[i]), net.minecraft.core.Direction.SOUTH), 2);
        }
        lvl.setBlock(new BlockPos(MV_X + 5, MV_Y, MV_Z + 14), mirando(b.apply("vasijas"), net.minecraft.core.Direction.SOUTH), 2);
        lvl.setBlock(new BlockPos(MV_X + 7, MV_Y, MV_Z + 14), mirando(b.apply("barril_tumbado"), net.minecraft.core.Direction.SOUTH), 2);
        lvl.setBlock(new BlockPos(MV_X + 9, MV_Y, MV_Z + 14), mirando(b.apply("barril_tumbado"), net.minecraft.core.Direction.EAST), 2);
        net.minecraft.world.level.block.state.BlockState c = lvl.getBlockState(new BlockPos(MV_X + 13, MV_Y, MV_Z + 4));
        log("  sitios: el muestrario de lo hecho en Blender, " + unir.size() + " vallas y cancelas y 7 objetos; la valla de troncos "
                + "del medio " + lvl.getBlockState(new BlockPos(MV_X + 3, MV_Y, MV_Z)) + "; la cancela entre los muros " + c
                + "; las velas " + lvl.getBlockState(new BlockPos(MV_X, MV_Y + 1, MV_Z + 14)));
    }

    /** El estado mirando hacia `d` (si mira a algun lado). */
    private static net.minecraft.world.level.block.state.BlockState mirando(net.minecraft.world.level.block.state.BlockState s,
                                                                         net.minecraft.core.Direction d) {
        return s.hasProperty(net.minecraft.world.level.block.state.properties.BlockStateProperties.HORIZONTAL_FACING)
                ? s.setValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.HORIZONTAL_FACING, d) : s;
    }

    /** El bloque del tronco ({@code darkcraft:<id>}) mas cercano a p en los chunks ya cargados (a 72 como mucho), o null. */
    private static BlockPos buscarTronco(ServerLevel lvl, BlockPos p, String id) {
        net.minecraft.world.level.block.Block t = com.darkcraft.bloques.Bloques.de(id);
        BlockPos mejor = null;
        double d = Double.MAX_VALUE;
        BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
        for (int dx = -72; dx <= 72; dx += 1)
            for (int dz = -72; dz <= 72; dz += 1) {
                int x = p.getX() + dx, z = p.getZ() + dz;
                if (!lvl.hasChunk(x >> 4, z >> 4)) continue;
                int top = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, x, z);
                for (int y = top; y > top - 30; y--) {
                    q.set(x, y, z);
                    if (lvl.getBlockState(q).getBlock() == t) {
                        double dd = dx * dx + dz * dz;
                        if (dd < d) {
                            d = dd;
                            mejor = new BlockPos(x, y, z);
                        }
                        break;
                    }
                }
            }
        // el pie del tronco
        if (mejor != null) {
            BlockPos.MutableBlockPos b = mejor.mutable();
            while (lvl.getBlockState(b.below()).getBlock() == t) b.move(0, -1, 0);
            return b.immutable();
        }
        return null;
    }

    /**
     * Desde (x, z) a {@code alto} del suelo, el sitio a donde se ve mas lejos sin que lo tape el terreno (en 24 direcciones,
     * hasta {@code r} bloques): x, y (el suelo de alli) y z.
     */
    private static double[] vistaLarga(com.darkcraft.mapa.Terreno T, double x, double z, double alto, int r) {
        double y0 = suelo(x, z, alto);
        double mejor = -1;
        double[] res = {x + r, y0, z};
        for (int k = 0; k < 24; k++) {
            double a = k * Math.PI * 2 / 24, dx = Math.cos(a), dz = Math.sin(a);
            int libre = 0;
            for (int d = 8; d <= r; d += 8) {
                if (suelo(x + dx * d, z + dz * d, 0) > y0 + d * 0.05) break;
                libre = d;
            }
            if (libre > mejor) {
                mejor = libre;
                res = new double[]{x + dx * Math.max(libre, 40), suelo(x + dx * Math.max(libre, 40), z + dz * Math.max(libre, 40), 0),
                        z + dz * Math.max(libre, 40)};
            }
        }
        return res;
    }

    /** Los sitios nuevos, sin shaders (pasada 0) y con Luz Aurea (pasada 1, si esta Oculus): las pasadas de desde a hasta - 1. */
    private static int sitios10(int t0, int desde, int hasta) {
        int t = t0;
        VistaS[] vs = vistasSitios();
        if (!FILTRO_SITIOS.isEmpty())
            vs = java.util.Arrays.stream(vs)
                    .filter(v -> java.util.Arrays.stream(FILTRO_SITIOS.split("\\+")).anyMatch(v.nombre()::contains))
                    .toArray(VistaS[]::new);
        final int muestra = muestraSitios(vs.length), ronda = rondaSitios(muestra);
        for (int pasada = desde; pasada < Math.min(hasta, Lejania.hayOculus() ? 2 : 1); pasada++) {
            final boolean luz = pasada == 1;
            atTicks(t, "Sitios: " + (luz ? "con Luz Aurea" : "sin shaders") + (PLAN.equals("completo")
                    ? " (uno de cada " + muestra + ", los de la ronda " + ronda + ")" : ""), m -> {
                m.options.renderDistance().set(12);
                m.options.hideGui = true;
                if (Lejania.hayOculus()) log("  sitios: " + Lejania.shaders(luz));
                server(m, sp -> {
                    // en creativo (sin el muestrario, el plan "sitios" empezaba en supervivencia: el jugador se caia en la grieta)
                    sp.setGameMode(GameType.CREATIVE);
                    sp.setInvulnerable(true);
                    ServerLevel lvl = sp.serverLevel();
                    lvl.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DAYLIGHT).set(false, lvl.getServer());
                    lvl.setWeatherParameters(24000, 0, false, false);
                });
            });
            t += 40;
            for (int i = 0; i < vs.length; i++) {
                if (PLAN.equals("completo") && i % muestra != ronda)
                    continue;
                final VistaS v = vs[i];
                final int n = i + 1;
                atTicks(t, "Sitios: " + v.nombre(), m -> server(m, sp -> {
                    com.darkcraft.client.mapa.TormentaArena.prueba = v.arena();
                    // (parte 12e) la llovizna de la Ciudad Portuaria: puesta en las capturas del tiempo y quitada en las demas
                    com.darkcraft.mapa.Tormentas.pruebaLlovizna = v.nombre().contains("llovizna") ? 1F : 0F;
                    ServerLevel lvl = sp.serverLevel();
                    double dx = v.mx() - v.x(), dy = v.my() - v.y(), dz = v.mz() - v.z();
                    float yaw = (float) Math.toDegrees(Math.atan2(-dx, dz));
                    float pitch = (float) -Math.toDegrees(Math.atan2(dy, Math.sqrt(dx * dx + dz * dz)));
                    sp.setInvisible(true);
                    sp.getAbilities().flying = true;
                    sp.onUpdateAbilities();
                    lvl.setDayTime(v.hora());
                    sp.teleportTo(lvl, v.x(), v.y(), v.z(), yaw, pitch);
                    log("  sitios: " + v.nombre() + " en " + (int) v.x() + "," + (int) v.y() + "," + (int) v.z() + " mirando a "
                            + (int) v.mx() + "," + (int) v.my() + "," + (int) v.mz());
                }));
                // (parte 10k) los arboles del Paramo: cuando ya se ha generado lo de alrededor, el tronco mas cercano y, a 10 bloques de
                // el, mirandolo
                if (v.nombre().startsWith("paramo_arbol"))
                    atTicks(t + 420, "Sitios: busco un arbol", m -> server(m, sp -> {
                        BlockPos b = buscarTronco(sp.serverLevel(), sp.blockPosition(), v.nombre().endsWith("muerto")
                                ? "tronco_muerto" : "tronco_sangre");
                        if (b == null) {
                            log("  sitios: ningun arbol cerca");
                            return;
                        }
                        double a = Math.atan2(sp.getZ() - b.getZ(), sp.getX() - b.getX());
                        double x = b.getX() + 0.5 + Math.cos(a) * 11, z = b.getZ() + 0.5 + Math.sin(a) * 11;
                        double y = suelo(x, z, 3);
                        double dx = b.getX() + 0.5 - x, dy = b.getY() + 6 - y, dz = b.getZ() + 0.5 - z;
                        sp.teleportTo(sp.serverLevel(), x, y, z, (float) Math.toDegrees(Math.atan2(-dx, dz)),
                                (float) -Math.toDegrees(Math.atan2(dy, Math.hypot(dx, dz))));
                        log("  sitios: el arbol en " + b.getX() + "," + b.getY() + "," + b.getZ());
                    }));
                // (parte 11a) los barcos que navegan: el reloj de los barcos, donde su barco pasa mas cerca del ancla
                if (v.nombre().startsWith("puerto_barcos_navega")) {
                    int r = v.nombre().endsWith("carabela") ? 1 : v.nombre().endsWith("galeon") ? 2 : 3;
                    atTicks(t + 10, "Sitios: el reloj de los barcos", m -> {
                        com.darkcraft.bloques.Barcos.pruebaSegundos = com.darkcraft.bloques.Barcos.RUTAS[r].segundoEn(Math.PI);
                        log("  sitios: el reloj de los barcos en " + (int) com.darkcraft.bloques.Barcos.pruebaSegundos + " s (ruta "
                                + r + ")");
                    });
                    atTicks(t + 700, "Sitios: los barcos que navegan", m -> {
                        int cuantos = 0;
                        if (m.level != null)
                            for (net.minecraft.world.entity.Entity e : m.level.entitiesForRendering())
                                if (e instanceof com.darkcraft.bloques.BarcoNavegante bn) {
                                    cuantos++;
                                    log("  sitios: barco que navega: " + com.darkcraft.bloques.Barcos.DISENOS[bn.diseno] + " (ruta "
                                            + bn.ruta + ", ancla " + bn.ancla.toShortString() + ")");
                                }
                        log("  sitios: barcos que navegan en el cliente: " + cuantos);
                    });
                    atTicks(t + 805, "Sitios: el reloj de los barcos otra vez", m -> com.darkcraft.bloques.Barcos.pruebaSegundos = -1);
                }
                // (parte 12g) el muestrario de lo hecho en Blender: una vez, con la camara ya alli (asi se generan los chunks de
                // alrededor)
                if (v.nombre().startsWith("blender") && !v.nombre().contains("aldea") && !v.nombre().contains("jardin")
                        && !v.nombre().contains("casa"))
                    atTicks(t + 300, "Sitios: lo hecho en Blender", m -> server(m, sp -> muestraBlender(sp.serverLevel())));
                // (parte 10q) las ventanas de alrededor, como tocan a esa hora (con los ticks al azar tardan un par de minutos)
                if (v.nombre().startsWith("puerto"))
                    for (int tt : new int[]{t + 420, t + 760})
                        atTicks(tt, "Sitios: las ventanas", m -> server(m, sp -> {
                            int[] ve = com.darkcraft.bloques.Ventana.actualizarAlrededor(sp.serverLevel(), sp.blockPosition(), 8);
                            log("  sitios: ventanas " + ve[0] + ", encendidas " + ve[1]);
                        }));
                // (parte 11h) los animales de las capturas de la fauna, poco antes (con el jugador como espectador: asi no le temen)
                if (v.nombre().startsWith("puerto_fauna")) {
                    atTicks(t + 560, "Sitios: los animales", m -> server(m, sp -> faunaSitio(sp, v)));
                    atTicks(t + 806, "Sitios: otra vez en creativo", m -> server(m, sp -> {
                        sp.setGameMode(GameType.CREATIVE);
                        sp.getAbilities().flying = true;
                        sp.onUpdateAbilities();
                    }));
                }
                atTicks(t + 800, "captura: " + v.nombre(), m -> {
                    log("  sitios: " + (luz ? Lejania.resumenOculus() + "; " + com.darkcraft.client.mapa.CieloVelo.estado() + "; " : "")
                            + com.darkcraft.client.mapa.TormentaArena.estado()
                            + (v.nombre().startsWith("cienaga") || v.nombre().startsWith("puerto")
                            ? "; " + com.darkcraft.client.mapa.BrumaMorvos.estado() : "")
                            + (v.nombre().startsWith("puerto") ? "; " + com.darkcraft.client.mapa.Tiempo.estado() + "; "
                            + com.darkcraft.client.mapa.AireRegiones.gaviotas()
                            + "; animales en el cliente: " + (m.level == null ? "-" : com.darkcraft.client.fauna.ClienteFauna.contar(m.level)) : "")
                            // (parte 12f) el cielo de cada region: lo de Tiempo (la hora del cielo sin shaders, la luz, la niebla)
                            + (v.nombre().startsWith("cielo") ? "; " + com.darkcraft.client.mapa.Tiempo.estado() : "")
                            + "; fps " + fps + "; " + memoria(m));
                    shot(m, String.format(java.util.Locale.ROOT, "cliente_sitio%02d_%s%s", n, v.nombre(), luz ? "_luz" : ""));
                });
                t += 810;
            }
        }
        atTicks(t, "Sitios: sin shaders otra vez", m -> {
            server(m, sp -> quitarFauna());
            com.darkcraft.client.mapa.TormentaArena.prueba = -1;
            com.darkcraft.mapa.Tormentas.pruebaLlovizna = -1;
            if (Lejania.hayOculus()) log("  sitios: " + Lejania.shaders(false));
        });
        return t + 20;
    }

    // ------------------------------------------------------------------ la cienaga y los bosques (fase 2, parte 9k)

    /** Algo que mirar de la parte 9k: el sitio (como un mirador), la hora, si llueve y si con el shader. */
    private record VistaK(String nombre, double x, double z, double alto, double mx, double mz, float abajo, int hora,
                          boolean lluvia, boolean shader) {}

    /** Las de la cienaga (x = z = 0) van a una laguna: la busca {@link #laguna} cerca de (7380, 6780). */
    private static final VistaK[] VISTAS_K = {
            new VistaK("cienaga_suelo", 0, 0, 0.6, 0, 0, 10f, 5000, false, false),
            new VistaK("cienaga_alto", 0, 0, 24, 0, 0, 32f, 5000, false, false),
            new VistaK("cienaga_lluvia", 0, 0, 0.6, 0, 0, 18f, 5000, true, false),
            new VistaK("cienaga_amanecer", 0, 0, 0.6, 0, 0, 4f, 23300, false, false),
            new VistaK("cienaga_noche", 0, 0, 0.6, 0, 0, 4f, 18000, false, false),
            new VistaK("hondaraiz_dentro", 250, 9450, 0.2, 400, 9650, -4f, 5000, false, false),
            new VistaK("vael_dentro", 3700, -1500, 0.2, 3900, -1300, -4f, 5000, false, false),
            new VistaK("cienaga_shader", 0, 0, 0.6, 0, 0, 10f, 5000, false, true),
            // la tormenta de arena del Yermo de Ceniza (30-11-2026): sin shaders y con el shader
            new VistaK("yermo_arena", -9400, -7800, 2, -8400, -7800, 2f, 5000, false, false),
            new VistaK("yermo_arena_shader", -9400, -7800, 2, -8400, -7800, 2f, 5000, false, true),
    };

    private static double[] laguna;

    /**
     * Un sitio de la cienaga para mirar los charcos (parte 10c; en la 9k era una laguna de suelo encharcado): cerca de (x0, z0),
     * el cuadro de 48 x 48 con mas charcos; la camara en su borde sur, mirando al norte a traves de ellos. Devuelve
     * {x, z, mx, mz} (desde donde y hacia donde mirar).
     */
    static double[] laguna(double x0, double z0) {
        if (laguna != null) return laguna;
        com.darkcraft.mapa.Terreno T = com.darkcraft.mapa.Terreno.get();
        int chunks = 30, lado = chunks * 16;
        int cx0 = Math.floorDiv((int) x0 - lado / 2, 16), cz0 = Math.floorDiv((int) z0 - lado / 2, 16);
        boolean[] hay = new boolean[lado * lado];
        com.darkcraft.mapa.Terreno.Columna[] buf = new com.darkcraft.mapa.Terreno.Columna[256];
        for (int cz = 0; cz < chunks; cz++)
            for (int cx = 0; cx < chunks; cx++) {
                java.util.Arrays.fill(buf, null);
                T.chunk(cx0 + cx, cz0 + cz, buf);
                for (int k = 0; k < 256; k++) hay[(cz * 16 + (k >> 4)) * lado + cx * 16 + (k & 15)] = buf[k].charco;
            }
        // lo que suma cada cuadro de 48 x 48 (con la tabla de sumas)
        int[] S = new int[(lado + 1) * (lado + 1)];
        for (int z = 0; z < lado; z++)
            for (int x = 0; x < lado; x++)
                S[(z + 1) * (lado + 1) + x + 1] = (hay[z * lado + x] ? 1 : 0) + S[z * (lado + 1) + x + 1] + S[(z + 1) * (lado + 1) + x]
                        - S[z * (lado + 1) + x];
        int w = 48, mejor = -1, bx = 0, bz = 0;
        for (int z = 0; z + w <= lado; z += 4)
            for (int x = 0; x + w <= lado; x += 4) {
                int n = S[(z + w) * (lado + 1) + x + w] - S[z * (lado + 1) + x + w] - S[(z + w) * (lado + 1) + x] + S[z * (lado + 1) + x];
                if (n > mejor) {
                    mejor = n;
                    bx = x;
                    bz = z;
                }
            }
        double ox = cx0 * 16, oz = cz0 * 16;
        double x = ox + bx + w / 2.0, z = oz + bz + w + 2;
        laguna = new double[]{x, z, x, z - 200};
        log("  cienaga 10c: los charcos en " + (int) (ox + bx) + "," + (int) (oz + bz) + " (" + mejor + " columnas de charco en "
                + w + " x " + w + ")");
        return laguna;
    }

    /**
     * La cienaga sin agua quieta y los bosques mas claros (parte 9k): el suelo encharcado de cerca, desde arriba, con lluvia (las
     * ondas), al amanecer y de noche (la niebla a ras de suelo, sin shaders) y con el shader; y Hondaraiz y Vael por dentro.
     * Capturas {@code cliente_cienaga<NN>_<nombre>}.
     */
    private static int cienaga9k(int t0) {
        int t = t0;
        for (int i = 0; i < VISTAS_K.length; i++) {
            final VistaK v = VISTAS_K[i];
            final int n = i + 1;
            if (v.shader()) {
                if (!Lejania.hayOculus() || !SHADER_SUELTO) continue;
                atTicks(t, "Cienaga 9k: con shaders", m -> log("  cienaga 9k: " + Lejania.shaders(true)));
                t += 20;
            }
            atTicks(t, "Cienaga 9k: " + v.nombre(), m -> server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                double[] sitio = v.x() == 0 && v.z() == 0 ? laguna(7380, 6780) : new double[]{v.x(), v.z(), v.mx(), v.mz()};
                double vx = sitio[0], vz = sitio[1];
                com.darkcraft.mapa.Terreno.Columna c = com.darkcraft.mapa.Terreno.get().columna((int) Math.floor(vx),
                        (int) Math.floor(vz));
                double y = com.darkcraft.mapa.Terreno.cima(c) + 1 + v.alto();
                float yaw = (float) Math.toDegrees(Math.atan2(-(sitio[2] - vx), sitio[3] - vz));
                sp.setInvisible(true);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                lvl.setDayTime(v.hora());
                if (v.lluvia()) lvl.setWeatherParameters(0, 24000, true, false);
                else lvl.setWeatherParameters(24000, 0, false, false);
                sp.teleportTo(lvl, vx + 0.5, y, vz + 0.5, yaw, v.abajo());
                log("  cienaga 9k: " + v.nombre() + " en " + (int) vx + "," + (int) y + "," + (int) vz + ": "
                        + com.darkcraft.mapa.Terreno.get().describir((int) vx, (int) vz));
            }));
            int espera = v.shader() ? 700 : 450;
            atTicks(t + espera, "captura: " + v.nombre(), m -> {
                log("  cienaga 9k: " + com.darkcraft.client.mapa.Charcos.estado() + "; "
                        + com.darkcraft.client.mapa.TormentaArena.estado() + "; " + memoria(m));
                shot(m, String.format(java.util.Locale.ROOT, "cliente_cienaga%02d_%s", n, v.nombre()));
            });
            t += espera + 10;
            if (v.shader()) {
                atTicks(t, "Cienaga 9k: sin shaders otra vez", m -> log("  cienaga 9k: " + Lejania.shaders(false)));
                t += 20;
            }
        }
        atTicks(t, "Cienaga 9k: de dia y sin lluvia otra vez", m -> server(m, sp -> {
            sp.serverLevel().setWeatherParameters(24000, 0, false, false);
            sp.serverLevel().setDayTime(4500);
        }));
        return t + 10;
    }

    // ------------------------------------------------------------------ las Simas de Umbria (fase 2, parte 9f)

    /**
     * Las Simas (parte 9f): una sima vista desde su borde, una sala de las cuevas por dentro (con el techo de cristales y
     * raices que relucen) y el rio de abajo. Capturas {@code cliente_simas<NN>_<nombre>}.
     */
    private static int simas9f(int t0) {
        int t = t0;
        String[] nombres = {"sima_desde_el_borde", "sala", "rio"};
        for (int i = 0; i < nombres.length; i++) {
            final int n = i + 1;
            final String nombre = nombres[i];
            atTicks(t, "Simas 9f: " + nombre, m -> server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                com.darkcraft.mapa.Simas S = com.darkcraft.mapa.Simas.get();
                com.darkcraft.mapa.Terreno T = com.darkcraft.mapa.Terreno.get();
                double x, y, z;
                float yaw, pitch;
                if (n == 1) {
                    int[] p = com.darkcraft.mapa.DatosContinente.SIMAS_POZOS[0];
                    x = p[0] + p[2] * 2.2;
                    z = p[1] + 0.5;
                    y = com.darkcraft.mapa.Terreno.cima(T.columna((int) x, (int) z)) + 14;
                    yaw = 90f;            // hacia el oeste, al centro de la sima
                    pitch = 48f;
                } else if (n == 2) {
                    int[] p = com.darkcraft.mapa.DatosContinente.SIMAS_POZOS[3];
                    com.darkcraft.mapa.Simas.Hueco h = new com.darkcraft.mapa.Simas.Hueco();
                    int bx = p[0], bz = p[1], mejor = 0;
                    for (int dx = -260; dx <= 260; dx += 10)
                        for (int dz = -260; dz <= 260; dz += 10) {
                            S.hueco(p[0] + dx, p[1] + dz, 100, h);
                            if (h.hay() && !h.pozo && h.techo - h.suelo > mejor) {
                                mejor = h.techo - h.suelo;
                                bx = p[0] + dx;
                                bz = p[1] + dz;
                            }
                        }
                    com.darkcraft.mapa.Terreno.Columna c = T.columna(bx, bz);
                    x = bx + 0.5;
                    z = bz + 0.5;
                    // (a +9 mirando arriba quedaba debajo de una seta gigante: las laminas, de cerca, parecian rayas)
                    y = c.cuevaSuelo + 18;
                    yaw = 0f;
                    pitch = 6f;
                } else {
                    int[] r = com.darkcraft.mapa.DatosContinente.SIMAS_RIO;
                    int k = (r.length / 4) * 2;
                    x = r[k] + 0.5;
                    z = r[k + 1] + 0.5;
                    com.darkcraft.mapa.Terreno.Columna c = T.columna((int) x, (int) z);
                    y = (c.cuevaAgua != com.darkcraft.mapa.Simas.SIN ? c.cuevaAgua : c.cuevaSuelo + 1) + 4;
                    yaw = (float) Math.toDegrees(Math.atan2(-(r[k + 2] - r[k]), r[k + 3] - r[k + 1]));
                    pitch = 10f;
                }
                sp.setInvisible(true);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                lvl.setDayTime(6000);
                sp.teleportTo(lvl, x, y, z, yaw, pitch);
                log("  simas 9f: " + nombre + " en " + (int) x + "," + (int) y + "," + (int) z + " (bioma "
                        + lvl.getBiome(BlockPos.containing(x, y, z)).unwrapKey().map(k2 -> k2.location().getPath()).orElse("?") + ")");
            }));
            atTicks(t + 500, "captura: las Simas, " + nombre, m -> {
                log("  simas 9f: " + memoria(m));
                shot(m, String.format(java.util.Locale.ROOT, "cliente_simas%02d_%s", n, nombre));
            });
            t += 510;
        }
        return t + 10;
    }

    // ------------------------------------------------------------------ la lejania (fase 2, parte 9d)

    private static final Mirador[] LEJOS = {
            new Mirador("arbol_lejos", 600, 0, 350, 600, -1800, -12f),
            new Mirador("prados_lejos", -7000, 7000, 300, -4000, 3000, 8f),
    };

    /**
     * La lejania (parte 9d): con Distant Horizons encendido (dibuja y genera lo de lejos con nuestro generador,
     * {@code mapa.dh.GeneradorLejano}), desde lejos del arbol aureo (a 1,8 km) y desde lo alto de los prados. Se espera a que
     * DH haga lo de alrededor y se saca {@code cliente_lejania<NN>_<nombre>}; despues se vuelve a apagar.
     */
    private static int lejania9d(int t0) {
        if (!Lejania.hayDH()) return t0;
        int t = t0;
        atTicks(t, "Lejania 9d: Distant Horizons encendido", m -> {
            log("  lejania 9d: " + Lejania.dhPoner(true, "graphics", "renderingEnabled") + ", "
                    + Lejania.dhPoner(true, "worldGenerator", "enableDistantWorldGeneration") + " -> " + Lejania.resumenDH());
            // (en la build 15 se probo a quitarle a DH el freno de servidor "enfermo" y de moverse deprisa, y a recargar los
            // chunks: no genero nada; sin tocarlo, en la build 14, si)
            log("  lejania 9d: " + com.darkcraft.mapa.dh.LejaniaDH.estado());
        });
        t += 10;
        for (int i = 0; i < LEJOS.length; i++) {
            final Mirador v = LEJOS[i];
            final int n = i + 1;
            atTicks(t, "Lejania 9d: " + v.nombre(), m -> server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                com.darkcraft.mapa.Terreno.Columna c = com.darkcraft.mapa.Terreno.get().columna((int) Math.floor(v.x()), (int) Math.floor(v.z()));
                double y = v.alto() >= 1000 ? v.alto() : com.darkcraft.mapa.Terreno.cima(c) + 1 + v.alto();
                float yaw = (float) Math.toDegrees(Math.atan2(-(v.mx() - v.x()), v.mz() - v.z()));
                sp.setInvisible(true);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                lvl.setDayTime(4500);
                sp.teleportTo(lvl, v.x(), y, v.z(), yaw, v.abajo());
                log("  lejania 9d: " + v.nombre() + " en " + (int) v.x() + "," + (int) y + "," + (int) v.z());
            }));
            atTicks(t + 1200, "Lejania 9d: a medias, " + v.nombre(), m -> log("  lejania 9d: " + com.darkcraft.mapa.dh.LejaniaDH.estado()));
            atTicks(t + 2400, "captura: la lejania, " + v.nombre(), m -> {
                log("  lejania 9d: " + com.darkcraft.mapa.dh.LejaniaDH.estado() + "; a la vista " + m.levelRenderer.getChunkStatistics()
                        + "; " + memoria(m));
                shot(m, String.format(java.util.Locale.ROOT, "cliente_lejania%02d_%s", n, v.nombre()));
            });
            t += 2410;
        }
        atTicks(t, "Lejania 9d: Distant Horizons apagado otra vez", m -> log("  lejania 9d: "
                + Lejania.dhPoner(false, "graphics", "renderingEnabled") + ", "
                + Lejania.dhPoner(false, "worldGenerator", "enableDistantWorldGeneration")));
        return t + 10;
    }

    // ------------------------------------------------------------------ los bloques nuevos (parte 8b)

    private static int mx, my, mz, arbolesX;

    /**
     * El muestrario de los bloques (parte 8b en adelante), en lo alto de un mundo plano (a 250), a mediodia: un modulo por
     * material en fila a lo largo de x (cada 7). Los de bloque entero: un muro de 4 x 4 (asi se ven las variantes al azar),
     * delante dos escaleras, una losa abajo, otra colgada arriba y tres muros (uno sobre otro y uno pegado al muro); las
     * columnas, tres de pie y dos tumbadas. Suelo de enlosado. Capturas {@code cliente_bq01..05} (de cuatro en cuatro) y
     * {@code bq06..08} de cerca (musgo, marmol negro y la arqueria tallada). Lineas {@code bloques 8b ...}: lo registrado y,
     * en el cliente, los estados sin modelo, los objetos sin modelo y las texturas que no miden 128 x 128.
     */
    private static int bloques8b(int t0) {
        base = 0;
        int t = t0;
        atTicks(t, "Bloques 8b: el muestrario", m -> {
            m.setScreen(null);
            enPrimeraPersona(m);
            m.options.hideGui = true;   // (despues: enPrimeraPersona lo vuelve a sacar)
            esperaServidor = true;
            server(m, sp -> {
              try {
                sp.setGameMode(GameType.CREATIVE);
                ServerLevel lvl = sp.serverLevel();
                // en el mar, al sur de la peninsula de Hondaraiz (el mundo es el continente desde la parte 9a)
                mx = -1500;
                my = 250;
                mz = 11800;
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(1000000, 0, false, false);   // (con 6000 llovia en las capturas de noche)
                lvl.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_WEATHER_CYCLE).set(false, lvl.getServer());
                sp.setInvisible(true);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                int n = muestrario(lvl, mx, my, mz);
                log("  bloques 8b: " + com.darkcraft.bloques.Bloques.cuantos() + " bloques de "
                        + com.darkcraft.bloques.CatalogoBloques.MATERIALES.length + " materiales; puestos " + n + " en " + mx + "," + my + "," + mz);
                sp.setInvisible(true);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.teleportTo(lvl, mx + 12.5, my + 1.4, mz - 12.5, 0f, 9f);
              } finally {
                esperaServidor = false;
              }
            });
        });
        t += 50;
        atTicks(t, "Bloques 8b: los modelos y las texturas en el cliente", m -> log("  bloques 8b (cliente): " + modelosBloques(m)));
        // el muestrario esta lejos de la aparicion: tiempo para que llegue y se dibuje lo de alrededor
        t += 160;
        int grupos = (com.darkcraft.bloques.CatalogoBloques.MATERIALES.length + 3) / 4;
        for (int g = 0; g < grupos; g++) {
            final int gg = g;
            atTicks(t, "Bloques 8b: grupo " + (g + 1), m -> server(m, sp -> sp.teleportTo(sp.serverLevel(), mx + gg * 28 + 12.5, my + 1.4, mz - 12.5, 0f, 9f)));
            atTicks(t + 30, "captura: bloques, grupo " + (g + 1), m -> shot(m, String.format(java.util.Locale.ROOT, "cliente_bq%02d_grupo", gg + 1)));
            t += 34;
        }
        final String[] cercaIds = {"sillar_musgoso", "marmol_negro", "piedra_tallada", "madera_roble", "entramado_cruz",
                "tejado_escamas", "hierba_verde", "roca_gris", "flores_sangre", "hongos_rojos", "tronco_roble", "corteza_pantano",
                "rama_roble", "hojas_roble", "musgo_colgante", "liana", "oro_labrado", "barrotes", "vidriera_roja", "brasero_almas",
                "candelabro", "farol", "silla_roble", "estanteria_roble", "libros", "estandarte_valdrenn", "gargola_piedra", "ataud",
                "raices_vivas", "pared_ojos", "cristal_violeta", "piedra_sangrante", "jarron_grande",
                "arcon_oro", "escalera_cuerda", "puerta_reja", "porton_hierro", "estatua_caballero", "estatua_orante",
                "estatua_doliente", "marmol_blanco",
                "hierba_dorada", "estrato_rojo", "obsidiana", "roca_liquen", "hielo_glaciar", "roca_lava", "veta_oro", "brezo",
                "cardo", "nenufares_flor", "carambanos", "cristal_ambar",
                "sillar_aureo", "mosaico_azul", "osario", "tejado_paja", "trono_oro", "altar_piedra", "armadura", "mesa_alquimia",
                "hoguera", "fuente", "cuadro_paisaje", "farola", "cama_roble", "sarcofago"};
        final String[] nombres = {"musgo", "marmol_negro", "tallada", "roble_puerta", "entramado_cruz", "tejado_escamas",
                "hierba_verde", "roca_gris", "flores_sangre", "hongos_rojos", "tronco_roble", "corteza_pantano", "rama_roble",
                "hojas_roble", "musgo_colgante", "liana", "oro_labrado", "barrotes", "vidriera_roja", "brasero_almas", "candelabro",
                "farol", "silla_roble", "estanteria_roble", "libros", "estandarte_valdrenn", "gargola_piedra", "ataud",
                "raices_vivas", "pared_ojos", "cristal_violeta", "piedra_sangrante", "jarron_grande",
                "arcon_oro", "escalera_cuerda", "puerta_reja", "porton_hierro", "estatua_caballero", "estatua_orante",
                "estatua_doliente", "arco_cornisa_marmol",
                "hierba_dorada", "estrato_rojo", "obsidiana", "roca_liquen", "hielo_glaciar", "roca_lava", "veta_oro", "brezo",
                "cardo", "nenufares_flor", "carambanos", "cristal_ambar",
                "sillar_aureo", "mosaico_azul", "osario", "tejado_paja", "trono_oro", "altar_piedra", "armadura", "mesa_alquimia",
                "hoguera", "fuente", "cuadro_paisaje", "farola", "cama_roble", "sarcofago"};
        final int[] cerca = new int[cercaIds.length];
        final float[] cabeceo = new float[cercaIds.length];
        // donde se pone la camara: alto sobre el suelo, cuanto se aparta hacia el norte y cuanto mira hacia abajo
        final double[] alto = new double[cercaIds.length], atras = new double[cercaIds.length];
        for (int i = 0; i < cercaIds.length; i++) {
            for (int k = 0; k < com.darkcraft.bloques.CatalogoBloques.MATERIALES.length; k++)
                if (com.darkcraft.bloques.CatalogoBloques.MATERIALES[k].id().equals(cercaIds[i])) cerca[i] = k;
            String c = cercaIds[i];
            boolean abajo = c.startsWith("hierba") || c.startsWith("flores") || c.startsWith("hongos") || c.startsWith("cristal")
                    || c.startsWith("jarron") || c.startsWith("arcon") || c.startsWith("nenufares") || c.equals("brezo")
                    || c.equals("cardo") || c.equals("mosaico_azul") || c.equals("hoguera") || c.equals("fuente")
                    || c.startsWith("cama") || c.equals("sarcofago") || c.equals("mesa_alquimia") || c.equals("altar_piedra");
            boolean lejos = c.startsWith("estatua") || c.startsWith("puerta_reja") || c.startsWith("porton") || c.startsWith("escalera_")
                    || c.equals("marmol_blanco") || c.startsWith("trono") || c.equals("armadura") || c.equals("farola")
                    || c.equals("sillar_aureo");
            cabeceo[i] = abajo ? 32f : lejos ? 10f : 2f;
            alto[i] = abajo ? 1.6 : lejos ? 0.6 : 1.15;
            atras[i] = abajo ? 2.2 : lejos ? 3.6 : 0.6;
        }
        for (int i = 0; i < cerca.length; i++) {
            final int k = cerca[i], n = i + 6;
            final String nom = nombres[i];
            final float pitch = cabeceo[i];
            final double dy = alto[i], dz = atras[i];
            atTicks(t, "Bloques 8b: de cerca, " + nom, m -> server(m, sp -> sp.teleportTo(sp.serverLevel(), mx + k * 7 + 2.0,
                    my + dy, mz - dz, 0f, pitch)));
            atTicks(t + 24, "captura: de cerca, " + nom, m -> shot(m, String.format(java.util.Locale.ROOT, "cliente_bq%02d_%s", n + grupos - 5, nom)));
            t += 28;
        }
        // las luces de noche (parte 8g): el fuego de los siete colores y los braseros, y las velas, candelabros, aranas, faroles
        // y antorchas
        int luz0 = 0;
        for (int k = 0; k < com.darkcraft.bloques.CatalogoBloques.MATERIALES.length; k++)
            if (com.darkcraft.bloques.CatalogoBloques.MATERIALES[k].id().equals("fuego")) luz0 = k;
        final int kLuz = luz0;
        final int nNoche = grupos + cercaIds.length + 1;
        // (27 materiales de luces, 7 bloques cada uno: cinco capturas las cubren)
        final double[] centros = {21.5, 63.5, 105.5, 147.5, 182.5};
        atTicks(t, "Bloques 8g: de noche", m -> server(m, sp -> sp.serverLevel().setDayTime(18000)));
        for (int i = 0; i < centros.length; i++) {
            final double cx = centros[i];
            final int n = nNoche + i;
            atTicks(t, "Bloques 8g: las luces de noche, " + (i + 1), m -> server(m, sp -> sp.teleportTo(sp.serverLevel(),
                    mx + kLuz * 7 + cx, my + 4.0, mz - 16.5, 0f, 12f)));
            atTicks(t + 40, "captura: las luces de noche, " + (i + 1), m -> shot(m, String.format(java.util.Locale.ROOT,
                    "cliente_bq%02d_luces_noche", n)));
            t += 44;
        }
        atTicks(t, "Bloques 8g: de dia otra vez", m -> server(m, sp -> sp.serverLevel().setDayTime(6000)));
        t += 4;
        // los arboles de muestra (parte 8e): tres capturas desde el sur y una desde abajo
        final double[][] vistasArboles = {{12.5, 7.0, -17.0, 0f, 14f}, {44.5, 7.0, -18.0, 0f, 14f}, {62.5, 6.0, -12.0, 0f, 12f},
                {41.5, 1.6, -2.5, 45f, -40f}, {66.5, 5.0, -12.0, -47f, 25f}, {73.5, 1.0, -4.5, 0f, 5f},
                {12.5, 6.0, 9.0, 0f, 10f}, {40.5, 7.0, 8.0, 0f, 12f}, {64.5, 6.0, 10.0, 0f, 10f}};
        final String[] nombresArboles = {"arboles_1", "arboles_2", "arboles_3", "arboles_desde_abajo", "agua", "agua_dentro",
                "arboles_nuevos_1", "arboles_nuevos_2", "arboles_nuevos_3"};
        for (int i = 0; i < vistasArboles.length; i++) {
            final double[] v = vistasArboles[i];
            final int n = grupos + cercaIds.length + 6 + i;
            final String nom = nombresArboles[i];
            atTicks(t, "Bloques 8e: " + nom, m -> server(m, sp -> sp.teleportTo(sp.serverLevel(), arbolesX + v[0], my + v[1],
                    mz + v[2], (float) v[3], (float) v[4])));
            atTicks(t + 30, "captura: " + nom, m -> shot(m, String.format(java.util.Locale.ROOT, "cliente_bq%02d_%s", n, nom)));
            t += 34;
        }
        // lo que reluce de la parte 8m, de noche: la lava enfriada, los hongos y las flores de luz y las raices luminosas
        final String[] relucen = {"roca_lava", "hongos_luz", "flores_luna", "raices_luz", "hoguera", "piedra_runica", "farola"};
        atTicks(t, "Bloques 8m: de noche", m -> server(m, sp -> sp.serverLevel().setDayTime(18000)));
        for (int i = 0; i < relucen.length; i++) {
            int k = 0;
            for (int q = 0; q < com.darkcraft.bloques.CatalogoBloques.MATERIALES.length; q++)
                if (com.darkcraft.bloques.CatalogoBloques.MATERIALES[q].id().equals(relucen[i])) k = q;
            final int kk = k;
            final int n = grupos + cercaIds.length + 6 + vistasArboles.length + i;
            final String nom = relucen[i];
            final boolean suelo = !nom.equals("roca_lava") && !nom.equals("raices_luz") && !nom.equals("piedra_runica")
                    && !nom.equals("farola");
            atTicks(t, "Bloques 8m: de noche, " + nom, m -> server(m, sp -> sp.teleportTo(sp.serverLevel(), mx + kk * 7 + 2.0,
                    my + (suelo ? 1.6 : 1.15), mz - (suelo ? 2.2 : 0.8), 0f, suelo ? 32f : 2f)));
            atTicks(t + 36, "captura: de noche, " + nom, m -> shot(m, String.format(java.util.Locale.ROOT, "cliente_bq%02d_noche_%s", n, nom)));
            t += 40;
        }
        // y el arbol aureo y la seta gigante de noche (parte 8n): sus hojas y sus motas dan luz
        final double[][] nocheArboles = {{36.5, 5.0, 12.0, 0f, 8f}, {72.5, 4.0, 18.0, 0f, 12f}};
        final String[] nombresNoche = {"noche_arbol_aureo", "noche_seta"};
        for (int i = 0; i < nocheArboles.length; i++) {
            final double[] v = nocheArboles[i];
            final int n = grupos + cercaIds.length + 6 + vistasArboles.length + relucen.length + i;
            final String nom = nombresNoche[i];
            atTicks(t, "Bloques 8n: " + nom, m -> server(m, sp -> sp.teleportTo(sp.serverLevel(), arbolesX + v[0], my + v[1],
                    mz + v[2], (float) v[3], (float) v[4])));
            atTicks(t + 36, "captura: " + nom, m -> shot(m, String.format(java.util.Locale.ROOT, "cliente_bq%02d_%s", n, nom)));
            t += 40;
        }
        atTicks(t, "Bloques 8m: de dia otra vez", m -> server(m, sp -> sp.serverLevel().setDayTime(6000)));
        t += 4;
        atTicks(t, "Fin del muestrario", m -> {
            m.options.hideGui = false;
            server(m, sp -> {
                sp.setInvisible(false);
                sp.teleportTo(sp.serverLevel(), mx + 0.5, my + 1.0, mz - 8.5, 0f, 0f);
            });
        });
        return t + 10;
    }

    /**
     * El plan "bloques:<id>" (parte 11b): monta el muestrario entero (como el de la parte 8b) y saca las capturas solo de los
     * materiales desde {@code desde} (los nuevos de una parte): de cuatro en cuatro, cada uno de cerca y, de noche, los que dan
     * luz (con las ventanas encendidas).
     */
    private static int bloquesDesde(int t0, String desde) {
        base = 0;
        int t = t0;
        atTicks(t, "Bloques: el muestrario", m -> {
            m.setScreen(null);
            enPrimeraPersona(m);
            m.options.hideGui = true;
            esperaServidor = true;
            server(m, sp -> {
              try {
                sp.setGameMode(GameType.CREATIVE);
                ServerLevel lvl = sp.serverLevel();
                mx = -1500;
                my = 250;
                mz = 11800;
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(1000000, 0, false, false);
                lvl.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_WEATHER_CYCLE).set(false, lvl.getServer());
                sp.setInvisible(true);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                int n = muestrario(lvl, mx, my, mz);
                log("  bloques: " + com.darkcraft.bloques.Bloques.cuantos() + " bloques de "
                        + com.darkcraft.bloques.CatalogoBloques.MATERIALES.length + " materiales; puestos " + n);
                sp.teleportTo(lvl, mx + 12.5, my + 1.4, mz - 12.5, 0f, 9f);
              } finally {
                esperaServidor = false;
              }
            });
        });
        t += 50;
        atTicks(t, "Bloques: los modelos y las texturas en el cliente", m -> log("  bloques (cliente): " + modelosBloques(m)));
        t += 160;
        com.darkcraft.bloques.CatalogoBloques.Material[] mats = com.darkcraft.bloques.CatalogoBloques.MATERIALES;
        int k0 = 0;
        for (int k = 0; k < mats.length; k++)
            if (mats[k].id().equals(desde)) k0 = k;
        final int primero = k0;
        log("  bloques: capturas de " + (mats.length - primero) + " materiales (desde " + mats[primero].id() + ")");
        int n = 1;
        for (int g = primero; g < mats.length; g += 4) {
            final int gg = g, nn = n++;
            atTicks(t, "Bloques: grupo desde " + mats[g].id(), m -> server(m, sp -> sp.teleportTo(sp.serverLevel(),
                    mx + gg * 7 + 12.5, my + 3.4, mz - 14.5, 0f, 14f)));
            atTicks(t + 30, "captura: grupo", m -> shot(m, String.format(java.util.Locale.ROOT, "cliente_bn%02d_grupo_%s", nn,
                    mats[gg].id())));
            t += 34;
        }
        for (int k = primero; k < mats.length; k++) {
            final int kk = k, nn = n++;
            String f = mats[k].formas();
            boolean alto = f.indexOf('<') >= 0 || f.indexOf('>') >= 0 || f.equals(")") || f.equals("|");
            final double dy = alto ? 3.6 : 1.9, dz = alto ? 6.5 : 3.2;
            final float pitch = alto ? 18f : 24f;
            atTicks(t, "Bloques: de cerca, " + mats[k].id(), m -> server(m, sp -> sp.teleportTo(sp.serverLevel(),
                    mx + kk * 7 + 2.0, my + dy, mz - dz, 0f, pitch)));
            atTicks(t + 24, "captura: de cerca", m -> shot(m, String.format(java.util.Locale.ROOT, "cliente_bn%02d_%s", nn,
                    mats[kk].id())));
            t += 28;
        }
        // de noche: los que dan luz (las ventanas, encendidas)
        atTicks(t, "Bloques: de noche", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(18000);
            int xm = mx + (primero + mats.length) * 7 / 2;
            int[] ve = com.darkcraft.bloques.Ventana.actualizarAlrededor(sp.serverLevel(), new BlockPos(xm, my + 1, mz + 1),
                    (mats.length - primero) * 7 / 32 + 2);
            log("  bloques de noche: " + ve[0] + " ventanas, " + ve[1] + " encendidas");
        }));
        t += 4;
        for (int k = primero; k < mats.length; k++) {
            if (mats[k].luz() <= 0 && !mats[k].opciones().contains("v")) continue;
            final int kk = k, nn = n++;
            atTicks(t, "Bloques: de noche, " + mats[k].id(), m -> server(m, sp -> sp.teleportTo(sp.serverLevel(),
                    mx + kk * 7 + 2.0, my + 1.9, mz - 3.2, 0f, 20f)));
            atTicks(t + 36, "captura: de noche", m -> shot(m, String.format(java.util.Locale.ROOT, "cliente_bn%02d_noche_%s", nn,
                    mats[kk].id())));
            t += 40;
        }
        atTicks(t, "Bloques: de dia otra vez", m -> {
            m.options.hideGui = false;
            server(m, sp -> sp.serverLevel().setDayTime(6000));
        });
        return t + 10;
    }

    private static int muestrario(ServerLevel lvl, int x0, int y0, int z0) {
        int n = 0;
        net.minecraft.world.level.block.state.BlockState suelo = com.darkcraft.bloques.Bloques.de("enlosado").defaultBlockState();
        java.util.List<BlockPos> unir = new java.util.ArrayList<>();
        com.darkcraft.bloques.CatalogoBloques.Material[] mats = com.darkcraft.bloques.CatalogoBloques.MATERIALES;
        for (int i = 0; i < mats.length; i++) {
          try {
            String id = mats[i].id();
            String f = mats[i].formas();
            int x = x0 + i * 7;
            for (int dx = -2; dx <= 5; dx++)
                for (int dz = -4; dz <= 4; dz++) {
                    lvl.setBlock(new BlockPos(x + dx, y0 - 1, z0 + dz), suelo, 2);
                    n++;
                }
            net.minecraft.world.level.block.Block b = com.darkcraft.bloques.Bloques.de(id);
            if (f.indexOf('X') >= 0) {
                // una planta: un parche de 4 x 3 sobre hierba
                net.minecraft.world.level.block.state.BlockState hierba = com.darkcraft.bloques.Bloques.de("hierba_verde").defaultBlockState();
                for (int dx = 0; dx < 4; dx++)
                    for (int dz = 0; dz < 3; dz++) {
                        lvl.setBlock(new BlockPos(x + dx, y0 - 1, z0 + dz), hierba, 2);
                        lvl.setBlock(new BlockPos(x + dx, y0, z0 + dz), b.defaultBlockState(), 2);
                        n++;
                    }
                continue;
            }
            if (f.length() == 1 && "fsvcpalt".indexOf(f.charAt(0)) >= 0) {
                n += luces(lvl, f, id, b, x, y0, z0);
                continue;
            }
            if (f.equals("%") || f.equals("$")) {
                // los adornos (parte 8o): los de pared en un muro, los que cuelgan de una viga y los demas dos veces (uno
                // mirando al norte, hacia la camara, y otro al este); lo de dos bloques (camas, sarcofago), uno de frente y otro
                // de lado
                String op = mats[i].opciones();
                net.minecraft.world.level.block.state.BlockState st = b.defaultBlockState();
                net.minecraft.world.level.block.state.properties.DirectionProperty fa =
                        net.minecraft.world.level.block.HorizontalDirectionalBlock.FACING;
                if (f.equals("$")) {
                    net.minecraft.world.level.block.state.properties.EnumProperty<net.minecraft.world.level.block.state.properties.BedPart> pa =
                            com.darkcraft.bloques.Doble.PARTE;
                    lvl.setBlock(new BlockPos(x + 1, y0, z0), st.setValue(fa, net.minecraft.core.Direction.SOUTH)
                            .setValue(pa, net.minecraft.world.level.block.state.properties.BedPart.FOOT), 2);
                    lvl.setBlock(new BlockPos(x + 1, y0, z0 + 1), st.setValue(fa, net.minecraft.core.Direction.SOUTH)
                            .setValue(pa, net.minecraft.world.level.block.state.properties.BedPart.HEAD), 2);
                    lvl.setBlock(new BlockPos(x + 3, y0, z0 - 2), st.setValue(fa, net.minecraft.core.Direction.WEST)
                            .setValue(pa, net.minecraft.world.level.block.state.properties.BedPart.FOOT), 2);
                    lvl.setBlock(new BlockPos(x + 2, y0, z0 - 2), st.setValue(fa, net.minecraft.core.Direction.WEST)
                            .setValue(pa, net.minecraft.world.level.block.state.properties.BedPart.HEAD), 2);
                    n += 4;
                } else if (op.indexOf('p') >= 0) {
                    for (int dx = 0; dx < 4; dx++)
                        for (int dy = 0; dy < 3; dy++) lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 2), bq("sillar_gris"), 2);
                    lvl.setBlock(new BlockPos(x + 1, y0 + 1, z0 + 1), st.setValue(fa, net.minecraft.core.Direction.NORTH), 2);
                    n += 1;
                } else if (op.indexOf('c') >= 0) {
                    for (int dx = 0; dx < 4; dx++) lvl.setBlock(new BlockPos(x + dx, y0 + 3, z0 + 1), bq("sillar_gris"), 2);
                    lvl.setBlock(new BlockPos(x + 1, y0 + 2, z0 + 1), st.hasProperty(fa) ? st.setValue(fa, net.minecraft.core.Direction.NORTH) : st, 2);
                    n += 1;
                } else {
                    lvl.setBlock(new BlockPos(x + 1, y0, z0 + 1), st.hasProperty(fa) ? st.setValue(fa, net.minecraft.core.Direction.NORTH) : st, 2);
                    lvl.setBlock(new BlockPos(x + 3, y0, z0 + 1), st.hasProperty(fa) ? st.setValue(fa, net.minecraft.core.Direction.EAST) : st, 2);
                    n += 2;
                }
                continue;
            }
            if (f.equals("~")) {
                // lo que flota en el agua (parte 8m): un estanque de 4 x 3 con borde de sillar y las hojas encima
                for (int dx = -1; dx <= 4; dx++)
                    for (int dz = -1; dz <= 3; dz++) {
                        boolean orilla = dx == -1 || dx == 4 || dz == -1 || dz == 3;
                        lvl.setBlock(new BlockPos(x + dx, y0 - 2, z0 + dz), bq("sillar_gris"), 2);
                        lvl.setBlock(new BlockPos(x + dx, y0 - 1, z0 + dz), orilla ? bq("sillar_gris")
                                : net.minecraft.world.level.block.Blocks.WATER.defaultBlockState(), 2);
                    }
                for (int dx = 0; dx < 4; dx++)
                    for (int dz = 0; dz < 3; dz++)
                        if ((dx + 2 * dz) % 5 != 3) {
                            lvl.setBlock(new BlockPos(x + dx, y0, z0 + dz), b.defaultBlockState(), 2);
                            n++;
                        }
                continue;
            }
            if (f.length() == 1 && "dgnqwxyzSuF".indexOf(f.charAt(0)) >= 0) {
                // la decoracion (parte 8i): estandartes y tapices colgados de un muro, la jaula de una viga y lo demas dos veces
                if (f.equals("d") || f.equals("g")) {
                    for (int dx = 0; dx < 4; dx++)
                        for (int dy = 0; dy < 4; dy++) lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 2), bq("sillar_gris"), 2);
                    net.minecraft.world.level.block.state.BlockState st = b.defaultBlockState().setValue(
                            net.minecraft.world.level.block.HorizontalDirectionalBlock.FACING, net.minecraft.core.Direction.NORTH);
                    if (f.equals("d")) {
                        lvl.setBlock(new BlockPos(x + 1, y0 + 3, z0 + 1), st, 2);
                    } else {
                        for (int dx = 1; dx < 3; dx++)
                            for (int dy = 1; dy < 3; dy++) lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 1), st, 2);
                    }
                    n += 20;
                } else if (f.equals("F")) {
                    for (int dx = 0; dx < 4; dx++) lvl.setBlock(new BlockPos(x + dx, y0 + 3, z0 + 1), bq("sillar_gris"), 2);
                    lvl.setBlock(new BlockPos(x + 1, y0 + 2, z0 + 1), b.defaultBlockState(), 2);
                    n += 5;
                } else {
                    // (la telarana no tiene hacia donde mirar: las dos iguales)
                    net.minecraft.world.level.block.state.BlockState st = b.defaultBlockState();
                    lvl.setBlock(new BlockPos(x + 1, y0, z0 + 1), st, 2);
                    lvl.setBlock(new BlockPos(x + 2, y0, z0 + 1), st.hasProperty(net.minecraft.world.level.block.HorizontalDirectionalBlock.FACING)
                            ? st.setValue(net.minecraft.world.level.block.HorizontalDirectionalBlock.FACING, net.minecraft.core.Direction.EAST) : st, 2);
                    n += 2;
                }
                continue;
            }
            if (f.length() == 1 && "mhbkoejir".indexOf(f.charAt(0)) >= 0) {
                // los muebles (parte 8h): las pilas de una a cuatro, las estanterias en un muro de 4 x 2 y los demas tres veces
                // (dos mirando al norte y uno al este)
                if (f.equals("i")) {
                    for (int k = 0; k < 4; k++)
                        lvl.setBlock(new BlockPos(x + k, y0, z0 + 1), b.defaultBlockState().setValue(com.darkcraft.bloques.Pila.CUANTOS, k + 1), 2);
                    n += 4;
                } else if (f.equals("e")) {
                    for (int dx = 0; dx < 4; dx++)
                        for (int dy = 0; dy < 2; dy++) lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 2), b.defaultBlockState(), 2);
                    n += 8;
                } else {
                    net.minecraft.world.level.block.state.BlockState st = b.defaultBlockState();
                    lvl.setBlock(new BlockPos(x + 1, y0, z0 + 1), st, 2);
                    lvl.setBlock(new BlockPos(x + 2, y0, z0 + 1), st, 2);
                    lvl.setBlock(new BlockPos(x + 1, y0, z0 - 1), st.setValue(net.minecraft.world.level.block.HorizontalDirectionalBlock.FACING,
                            net.minecraft.core.Direction.EAST), 2);
                    n += 3;
                }
                continue;
            }
            if (f.equals("(")) {
                // las vallas de troncos (parte 11b): una fila de cuatro con un codo y un poste suelto (se unen como las del juego)
                BlockPos[] ps = {new BlockPos(x, y0, z0 + 1), new BlockPos(x + 1, y0, z0 + 1), new BlockPos(x + 2, y0, z0 + 1),
                        new BlockPos(x + 3, y0, z0 + 1), new BlockPos(x + 3, y0, z0 + 2), new BlockPos(x + 1, y0, z0 - 2)};
                for (BlockPos p : ps) {
                    lvl.setBlock(p, b.defaultBlockState(), 2);
                    unir.add(p);
                }
                n += ps.length;
                continue;
            }
            if (f.equals(")") || f.equals("|")) {
                // las puertas herradas (parte 11b): una cerrada en un muro y, al lado, una puerta doble (las dos hojas); y las
                // del atajo (parte 12h4)
                for (int dx = 0; dx < 5; dx++)
                    for (int dy = 0; dy < 3; dy++) lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 2), bq("sillar_gris"), 2);
                Object[][] hojas = {{0, net.minecraft.world.level.block.state.properties.DoorHingeSide.LEFT},
                        {2, net.minecraft.world.level.block.state.properties.DoorHingeSide.LEFT},
                        {3, net.minecraft.world.level.block.state.properties.DoorHingeSide.RIGHT}};
                for (Object[] h : hojas) {
                    int dx = (Integer) h[0];
                    net.minecraft.world.level.block.state.BlockState abajo = b.defaultBlockState()
                            .setValue(net.minecraft.world.level.block.DoorBlock.FACING, net.minecraft.core.Direction.SOUTH)
                            .setValue(net.minecraft.world.level.block.DoorBlock.HINGE,
                                    (net.minecraft.world.level.block.state.properties.DoorHingeSide) h[1])
                            .setValue(net.minecraft.world.level.block.DoorBlock.HALF,
                                    net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER);
                    lvl.setBlock(new BlockPos(x + dx, y0, z0 + 2), abajo, 2);
                    lvl.setBlock(new BlockPos(x + dx, y0 + 1, z0 + 2), abajo.setValue(net.minecraft.world.level.block.DoorBlock.HALF,
                            net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER), 2);
                    n += 2;
                }
                continue;
            }
            if (f.length() == 1 && "#!+&".indexOf(f.charAt(0)) >= 0) {
                // lo que faltaba (parte 8l): arcones (cerrado, abierto y uno que brilla), escaleras de mano y puertas (cerrada y
                // abierta) en un muro y la estatua delante de el
                net.minecraft.world.level.block.state.BlockState st = b.defaultBlockState();
                if (!f.equals("#"))
                    for (int dx = 0; dx < 4; dx++)
                        for (int dy = 0; dy < 3; dy++) lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 2), bq("sillar_gris"), 2);
                switch (f) {
                    case "#" -> {
                        lvl.setBlock(new BlockPos(x + 1, y0, z0 + 1), st, 2);
                        lvl.setBlock(new BlockPos(x + 2, y0, z0 + 1), st.setValue(com.darkcraft.bloques.Arcon.ABIERTO, true), 2);
                        lvl.setBlock(new BlockPos(x + 3, y0, z0 + 1), st.setValue(com.darkcraft.bloques.Arcon.BRILLA, true), 2);
                        n += 3;
                    }
                    case "!" -> {
                        for (int dy = 0; dy < 3; dy++)
                            for (int dx = 1; dx < 3; dx++)
                                lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 1), st.setValue(net.minecraft.world.level.block.LadderBlock.FACING,
                                        net.minecraft.core.Direction.NORTH), 2);
                        n += 6;
                    }
                    case "+" -> {
                        for (int k = 0; k < 2; k++) {
                            net.minecraft.world.level.block.state.BlockState abajo = st
                                    .setValue(net.minecraft.world.level.block.DoorBlock.FACING, net.minecraft.core.Direction.NORTH)
                                    .setValue(net.minecraft.world.level.block.DoorBlock.OPEN, k == 1)
                                    .setValue(net.minecraft.world.level.block.DoorBlock.HALF, net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER);
                            lvl.setBlock(new BlockPos(x + 1 + k, y0, z0 + 2), abajo, 2);
                            lvl.setBlock(new BlockPos(x + 1 + k, y0 + 1, z0 + 2), abajo.setValue(net.minecraft.world.level.block.DoorBlock.HALF,
                                    net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER), 2);
                        }
                        n += 4;
                    }
                    default -> {
                        lvl.setBlock(new BlockPos(x + 2, y0, z0 + 1), st.setValue(net.minecraft.world.level.block.HorizontalDirectionalBlock.FACING,
                                net.minecraft.core.Direction.NORTH), 2);
                        n += 1;
                    }
                }
                continue;
            }
            if (f.length() == 1 && "478".indexOf(f.charAt(0)) >= 0) {
                // lo vivo que no es un bloque entero (parte 8k): los cristales en el suelo, en un muro y colgando de una viga; el
                // charco de sangre en el suelo; los jarrones, tres en fila y uno sobre un pedestal
                if (f.equals("4")) {
                    for (int dx = 0; dx < 4; dx++) {
                        for (int dy = 0; dy < 3; dy++) lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 2), bq("sillar_gris"), 2);
                        lvl.setBlock(new BlockPos(x + dx, y0 + 3, z0 + 1), bq("sillar_gris"), 2);
                    }
                    net.minecraft.world.level.block.state.properties.DirectionProperty hacia = net.minecraft.world.level.block.AmethystClusterBlock.FACING;
                    lvl.setBlock(new BlockPos(x, y0, z0), b.defaultBlockState().setValue(hacia, net.minecraft.core.Direction.UP), 2);
                    lvl.setBlock(new BlockPos(x + 2, y0, z0), b.defaultBlockState().setValue(hacia, net.minecraft.core.Direction.UP), 2);
                    lvl.setBlock(new BlockPos(x + 1, y0 + 1, z0 + 1), b.defaultBlockState().setValue(hacia, net.minecraft.core.Direction.NORTH), 2);
                    lvl.setBlock(new BlockPos(x + 3, y0 + 1, z0 + 1), b.defaultBlockState().setValue(hacia, net.minecraft.core.Direction.NORTH), 2);
                    lvl.setBlock(new BlockPos(x + 2, y0 + 2, z0 + 1), b.defaultBlockState().setValue(hacia, net.minecraft.core.Direction.DOWN), 2);
                    n += 5;
                } else if (f.equals("7")) {
                    int[][] ps = {{0, 0}, {1, 0}, {1, 1}, {2, 1}, {3, 0}, {0, 2}};
                    for (int[] q : ps) lvl.setBlock(new BlockPos(x + q[0], y0, z0 + q[1]), b.defaultBlockState(), 2);
                    n += ps.length;
                } else {
                    for (int dx = 1; dx < 4; dx++) lvl.setBlock(new BlockPos(x + dx, y0, z0 + 1), b.defaultBlockState(), 2);
                    lvl.setBlock(new BlockPos(x, y0, z0 + 2), bq("sillar_gris"), 2);
                    lvl.setBlock(new BlockPos(x, y0 + 1, z0 + 2), b.defaultBlockState(), 2);
                    n += 5;
                }
                continue;
            }
            if (f.indexOf('W') >= 0) {
                // vidrio: un muro de 4 x 3 y, delante, dos filas de paneles (se unen entre si)
                for (int dx = 0; dx < 4; dx++)
                    for (int dy = 0; dy < 3; dy++) {
                        lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 2), b.defaultBlockState(), 2);
                        n++;
                    }
                net.minecraft.world.level.block.Block panel = com.darkcraft.bloques.Bloques.de(id + "_panel");
                if (panel != null)
                    for (int dx = 0; dx < 4; dx++)
                        for (int dy = 0; dy < 2; dy++) {
                            BlockPos p = new BlockPos(x + dx, y0 + dy, z0);
                            lvl.setBlock(p, panel.defaultBlockState(), 2);
                            unir.add(p);
                            n++;
                        }
                continue;
            }
            if (f.equals("I")) {
                // una reja: cuatro de ancho y dos de alto, y un poste suelto
                for (int dx = 0; dx < 4; dx++)
                    for (int dy = 0; dy < 2; dy++) {
                        BlockPos p = new BlockPos(x + dx, y0 + dy, z0 + 1);
                        lvl.setBlock(p, b.defaultBlockState(), 2);
                        unir.add(p);
                        n++;
                    }
                lvl.setBlock(new BlockPos(x + 1, y0, z0 - 1), b.defaultBlockState(), 2);
                n++;
                continue;
            }
            if (f.equals("Z")) {
                // cadenas: dos colgando de una viga y una tendida entre dos postes
                for (int dx = 0; dx < 4; dx++) lvl.setBlock(new BlockPos(x + dx, y0 + 3, z0 + 1), suelo, 2);
                for (int k = 0; k < 3; k++) lvl.setBlock(new BlockPos(x + 1, y0 + 2 - k, z0 + 1), b.defaultBlockState(), 2);
                for (int k = 0; k < 2; k++) lvl.setBlock(new BlockPos(x + 2, y0 + 2 - k, z0 + 1), b.defaultBlockState(), 2);
                lvl.setBlock(new BlockPos(x, y0, z0 - 1), suelo, 2);
                lvl.setBlock(new BlockPos(x + 3, y0, z0 - 1), suelo, 2);
                net.minecraft.world.level.block.state.BlockState tendida = b.defaultBlockState()
                        .setValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS, net.minecraft.core.Direction.Axis.X);
                lvl.setBlock(new BlockPos(x + 1, y0, z0 - 1), tendida, 2);
                lvl.setBlock(new BlockPos(x + 2, y0, z0 - 1), tendida, 2);
                n += 7;
                continue;
            }
            if (f.equals("K")) {
                // racimos de hojas: una fila de cuatro y dos encima
                for (int dx = 0; dx < 4; dx++) {
                    lvl.setBlock(new BlockPos(x + dx, y0, z0 + 1), b.defaultBlockState(), 2);
                    n++;
                }
                lvl.setBlock(new BlockPos(x + 1, y0 + 1, z0 + 1), b.defaultBlockState(), 2);
                lvl.setBlock(new BlockPos(x + 2, y0 + 1, z0 + 2), b.defaultBlockState(), 2);
                n += 2;
                continue;
            }
            if (f.equals("R") || f.equals("Q") || f.equals("U")) {
                // una rama: de pie (se une al suelo), un codo, dos brazos y un trozo de lado
                BlockPos[] ps = {new BlockPos(x + 1, y0, z0 + 1), new BlockPos(x + 1, y0 + 1, z0 + 1), new BlockPos(x + 1, y0 + 2, z0 + 1),
                        new BlockPos(x + 2, y0 + 2, z0 + 1), new BlockPos(x + 3, y0 + 2, z0 + 1), new BlockPos(x + 3, y0 + 3, z0 + 1),
                        new BlockPos(x + 1, y0 + 2, z0), new BlockPos(x, y0 + 1, z0 + 1), new BlockPos(x + 3, y0, z0 - 1)};
                for (BlockPos p : ps) lvl.setBlock(p, b.defaultBlockState(), 2);
                for (BlockPos p : ps) lvl.setBlock(p, ((com.darkcraft.bloques.Rama) b).unida(lvl, p), 2);
                n += ps.length;
                continue;
            }
            if (f.indexOf('O') >= 0) {
                // hojas: un monton de 4 x 3 x 2
                for (int dx = 0; dx < 4; dx++)
                    for (int dy = 0; dy < 3; dy++)
                        for (int dz = 1; dz < 3; dz++) {
                            if (dy == 2 && (dx == 0 || dx == 3)) continue;
                            lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + dz), b.defaultBlockState()
                                    .setValue(net.minecraft.world.level.block.LeavesBlock.PERSISTENT, true), 2);
                            n++;
                        }
                continue;
            }
            if (f.indexOf('G') >= 0) {
                // lo que cuelga: de una viga de enlosado, de uno a tres de largo
                int[] largos = {1, 3, 2, 3};
                for (int dx = 0; dx < 4; dx++) {
                    lvl.setBlock(new BlockPos(x + dx, y0 + 3, z0 + 1), suelo, 2);
                    for (int k = 0; k < largos[dx]; k++) {
                        lvl.setBlock(new BlockPos(x + dx, y0 + 2 - k, z0 + 1), b.defaultBlockState()
                                .setValue(com.darkcraft.bloques.Colgante.PUNTA, k == largos[dx] - 1), 2);
                        n++;
                    }
                }
                continue;
            }
            if (f.indexOf('Y') >= 0) {
                // una liana: por la cara de delante de un muro de sillar (con huecos)
                net.minecraft.world.level.block.state.BlockState muro = com.darkcraft.bloques.Bloques.de("sillar_gris").defaultBlockState();
                for (int dx = 0; dx < 4; dx++)
                    for (int dy = 0; dy < 4; dy++) {
                        lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 2), muro, 2);
                        if ((dx == 0 && dy == 3) || (dx == 3 && dy >= 2)) continue;
                        lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 1), b.defaultBlockState()
                                .setValue(net.minecraft.world.level.block.VineBlock.SOUTH, true), 2);
                        n++;
                    }
                continue;
            }
            if (f.indexOf('A') >= 0) {
                // hojarasca: sobre tierra, 4 x 3
                net.minecraft.world.level.block.state.BlockState tierra = com.darkcraft.bloques.Bloques.de("tierra").defaultBlockState();
                for (int dx = 0; dx < 4; dx++)
                    for (int dz = 0; dz < 3; dz++) {
                        lvl.setBlock(new BlockPos(x + dx, y0 - 1, z0 + dz), tierra, 2);
                        lvl.setBlock(new BlockPos(x + dx, y0, z0 + dz), b.defaultBlockState(), 2);
                        n++;
                    }
                continue;
            }
            if (f.indexOf('N') >= 0) {
                // las ocho alturas de la capa de nieve
                for (int k = 0; k < 8; k++) {
                    lvl.setBlock(new BlockPos(x + k % 4, y0, z0 + k / 4), b.defaultBlockState()
                            .setValue(net.minecraft.world.level.block.SnowLayerBlock.LAYERS, k + 1), 2);
                    n++;
                }
                continue;
            }
            if (f.equals("BL")) {
                // un suelo: tambien de suelo delante del muro (asi se ve la cara de arriba)
                for (int dx = -1; dx <= 4; dx++)
                    for (int dz = -3; dz <= 1; dz++)
                        lvl.setBlock(new BlockPos(x + dx, y0 - 1, z0 + dz), b.defaultBlockState(), 2);
            }
            if (f.indexOf('C') >= 0) {
                for (int y = 0; y < 4; y++)
                    lvl.setBlock(new BlockPos(x + 1, y0 + y, z0 + 2), b.defaultBlockState(), 2);
                net.minecraft.world.level.block.state.BlockState tumbada = b.defaultBlockState()
                        .setValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS, net.minecraft.core.Direction.Axis.X);
                lvl.setBlock(new BlockPos(x + 2, y0, z0), tumbada, 2);
                lvl.setBlock(new BlockPos(x + 3, y0, z0), tumbada, 2);
                n += 6;
                continue;
            }
            for (int dx = 0; dx < 4; dx++)
                for (int dy = 0; dy < 4; dy++) {
                    lvl.setBlock(new BlockPos(x + dx, y0 + dy, z0 + 2), b.defaultBlockState(), 2);
                    n++;
                }
            // el arco (parte 8l): un hueco de dos en el muro con el arco encima; y la cornisa delante de la hilada de arriba
            net.minecraft.world.level.block.Block arco = com.darkcraft.bloques.Bloques.de(id + "_arco");
            net.minecraft.world.level.block.Block cornisa = com.darkcraft.bloques.Bloques.de(id + "_cornisa");
            if (arco != null) {
                lvl.setBlock(new BlockPos(x + 1, y0, z0 + 2), net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 2);
                lvl.setBlock(new BlockPos(x + 1, y0 + 1, z0 + 2), net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 2);
                lvl.setBlock(new BlockPos(x + 1, y0 + 2, z0 + 2), arco.defaultBlockState().setValue(
                        net.minecraft.world.level.block.HorizontalDirectionalBlock.FACING, net.minecraft.core.Direction.NORTH), 2);
                n++;
            }
            if (cornisa != null)
                for (int dx = 0; dx < 4; dx++) {
                    lvl.setBlock(new BlockPos(x + dx, y0 + 3, z0 + 1), cornisa.defaultBlockState().setValue(
                            net.minecraft.world.level.block.HorizontalDirectionalBlock.FACING, net.minecraft.core.Direction.NORTH), 2);
                    n++;
                }
            net.minecraft.world.level.block.Block e = com.darkcraft.bloques.Bloques.de(id + "_escalera");
            net.minecraft.world.level.block.Block l = com.darkcraft.bloques.Bloques.de(id + "_losa");
            net.minecraft.world.level.block.Block w = com.darkcraft.bloques.Bloques.de(id + "_muro");
            net.minecraft.world.level.block.Block v = com.darkcraft.bloques.Bloques.de(id + "_valla");
            net.minecraft.world.level.block.Block c = com.darkcraft.bloques.Bloques.de(id + "_cancela");
            net.minecraft.world.level.block.Block d = com.darkcraft.bloques.Bloques.de(id + "_puerta");
            net.minecraft.world.level.block.Block t = com.darkcraft.bloques.Bloques.de(id + "_trampilla");
            if (e != null) {
                net.minecraft.world.level.block.state.BlockState st = e.defaultBlockState()
                        .setValue(net.minecraft.world.level.block.StairBlock.FACING, net.minecraft.core.Direction.SOUTH);
                lvl.setBlock(new BlockPos(x, y0, z0), st, 2);
                lvl.setBlock(new BlockPos(x + 1, y0, z0), st, 2);
                lvl.setBlock(new BlockPos(x, y0, z0 + 1), b.defaultBlockState(), 2);
                lvl.setBlock(new BlockPos(x + 1, y0, z0 + 1), b.defaultBlockState(), 2);
                lvl.setBlock(new BlockPos(x, y0 + 1, z0 + 1), st, 2);
                lvl.setBlock(new BlockPos(x + 1, y0 + 1, z0 + 1), st.setValue(net.minecraft.world.level.block.StairBlock.HALF,
                        net.minecraft.world.level.block.state.properties.Half.TOP), 2);
                n += 6;
            }
            // las rampas (parte 10a): delante, dos rectas que suben hacia el modulo, una esquina de fuera y una boca abajo
            net.minecraft.world.level.block.Block ra = com.darkcraft.bloques.Bloques.de(id + "_rampa");
            if (ra != null) {
                net.minecraft.world.level.block.state.BlockState sr = ra.defaultBlockState()
                        .setValue(net.minecraft.world.level.block.StairBlock.FACING, net.minecraft.core.Direction.SOUTH);
                lvl.setBlock(new BlockPos(x, y0, z0 - 2), sr, 2);
                lvl.setBlock(new BlockPos(x + 1, y0, z0 - 2), sr, 2);
                lvl.setBlock(new BlockPos(x + 2, y0, z0 - 2), sr.setValue(net.minecraft.world.level.block.StairBlock.SHAPE,
                        net.minecraft.world.level.block.state.properties.StairsShape.OUTER_RIGHT), 2);
                lvl.setBlock(new BlockPos(x + 3, y0 + 1, z0 - 2), sr.setValue(net.minecraft.world.level.block.StairBlock.HALF,
                        net.minecraft.world.level.block.state.properties.Half.TOP), 2);
                n += 4;
            }
            // los tejados lisos (parte 11b): un tejado de dos aguas sobre el muro (cuatro columnas, tres filas; en la del muro,
            // con el muro debajo) y, al lado, un chapitel de 2 x 2
            net.minecraft.world.level.block.Block tj = com.darkcraft.bloques.Bloques.de(id + "_tejado");
            if (tj != null) {
                for (int col = 0; col < 4; col++) {
                    net.minecraft.core.Direction sube = col < 2 ? net.minecraft.core.Direction.EAST : net.minecraft.core.Direction.WEST;
                    int pie = y0 + 4 + 2 * (col < 2 ? col : 3 - col);
                    for (int dz = 1; dz <= 3; dz++)
                        for (int k = 0; k < 3; k++) {
                            boolean muro = dz == 2;
                            lvl.setBlock(new BlockPos(x + col, pie + k - 1, z0 + dz), tj.defaultBlockState()
                                    .setValue(com.darkcraft.bloques.Tejado.FACING, sube)
                                    .setValue(com.darkcraft.bloques.Tejado.NIVEL, k)
                                    .setValue(com.darkcraft.bloques.Tejado.RELLENO, muro ? com.darkcraft.bloques.Tejado.Relleno.CARCAVA
                                            : com.darkcraft.bloques.Tejado.Relleno.NO), 2);
                            n++;
                        }
                    // (el hastial: el muro de carcava hasta la placa, en la fila del muro)
                    for (int y = y0 + 4; y < pie - 1; y++) lvl.setBlock(new BlockPos(x + col, y, z0 + 2), bq("carcava"), 2);
                }
            }
            net.minecraft.world.level.block.Block ch = com.darkcraft.bloques.Bloques.de(id + "_chapitel");
            if (ch != null) {
                net.minecraft.core.Direction[] hacia = {net.minecraft.core.Direction.EAST, net.minecraft.core.Direction.SOUTH,
                        net.minecraft.core.Direction.WEST, net.minecraft.core.Direction.NORTH};
                int[][] sitio = {{0, 0}, {1, 0}, {1, 1}, {0, 1}};
                for (int q = 0; q < 4; q++)
                    for (int k = 0; k < 4; k++) {
                        lvl.setBlock(new BlockPos(x + 4 + sitio[q][0], y0 + k, z0 - 3 + sitio[q][1]), ch.defaultBlockState()
                                .setValue(com.darkcraft.bloques.Tejado.FACING, hacia[q])
                                .setValue(com.darkcraft.bloques.Tejado.FORMA, com.darkcraft.bloques.Tejado.Forma.EXTERIOR)
                                .setValue(com.darkcraft.bloques.Tejado.Chapitel.NIVEL4, k), 2);
                        n++;
                    }
            }
            if (l != null) {
                lvl.setBlock(new BlockPos(x + 2, y0, z0), l.defaultBlockState(), 2);
                lvl.setBlock(new BlockPos(x + 2, y0 + 2, z0 + 1), l.defaultBlockState().setValue(net.minecraft.world.level.block.SlabBlock.TYPE,
                        net.minecraft.world.level.block.state.properties.SlabType.TOP), 2);
                n += 2;
            }
            net.minecraft.world.level.block.Block poste = w != null ? w : v;
            if (poste != null) {
                for (BlockPos p : new BlockPos[]{new BlockPos(x + 3, y0, z0), new BlockPos(x + 3, y0 + 1, z0), new BlockPos(x + 3, y0, z0 + 1)}) {
                    lvl.setBlock(p, poste.defaultBlockState(), 2);
                    unir.add(p);
                    n++;
                }
            }
            if (v != null) {
                // una valla delante con su cancela en medio
                for (int dx = 0; dx < 4; dx++) {
                    BlockPos p = new BlockPos(x + dx, y0, z0 - 2);
                    if (dx == 1 && c != null)
                        lvl.setBlock(p, c.defaultBlockState().setValue(net.minecraft.world.level.block.FenceGateBlock.FACING,
                                net.minecraft.core.Direction.NORTH), 2);
                    else
                        lvl.setBlock(p, v.defaultBlockState(), 2);
                    unir.add(p);
                    n++;
                }
            }
            if (d != null) {
                net.minecraft.world.level.block.state.BlockState abajo = d.defaultBlockState()
                        .setValue(net.minecraft.world.level.block.DoorBlock.FACING, net.minecraft.core.Direction.SOUTH)
                        .setValue(net.minecraft.world.level.block.DoorBlock.HALF, net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER);
                lvl.setBlock(new BlockPos(x + 2, y0 + 1, z0 + 2), abajo, 2);
                lvl.setBlock(new BlockPos(x + 2, y0 + 2, z0 + 2), abajo.setValue(net.minecraft.world.level.block.DoorBlock.HALF,
                        net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER), 2);
                n += 2;
            }
            if (t != null) {
                // una cerrada en el suelo y otra abierta en el muro, como un postigo
                lvl.setBlock(new BlockPos(x + 3, y0, z0 - 1), t.defaultBlockState(), 2);
                lvl.setBlock(new BlockPos(x + 3, y0 + 2, z0 + 1), t.defaultBlockState()
                        .setValue(net.minecraft.world.level.block.TrapDoorBlock.FACING, net.minecraft.core.Direction.NORTH)
                        .setValue(net.minecraft.world.level.block.TrapDoorBlock.OPEN, true), 2);
                n += 2;
            }
                  } catch (Throwable t) {
            log("  muestrario: ERROR en " + mats[i].id() + ": " + t);
          }
        }
        // los muros y las vallas se unen a lo que tienen al lado (como al ponerlos a mano)
        for (BlockPos p : unir)
            lvl.setBlock(p, net.minecraft.world.level.block.Block.updateFromNeighbourShapes(lvl.getBlockState(p), lvl, p), 2);
        arbolesX = x0 + mats.length * 7 + 8;
        n += arbolesMuestra(lvl, arbolesX, y0, z0);
        return n;
    }

    /** Las luces de la parte 8g en el muestrario: el fuego en el suelo, braseros, velas de una a cuatro, candelabros, apliques
     *  en un muro, aranas colgadas de una viga (una de una cadena), faroles de pie y colgados y antorchas de pie y de pared. */
    private static int luces(ServerLevel lvl, String f, String id, net.minecraft.world.level.block.Block b, int x, int y0, int z0) {
        int n = 0;
        net.minecraft.world.level.block.state.BlockState sillar = bq("sillar_gris");
        java.util.function.BiConsumer<BlockPos, net.minecraft.world.level.block.state.BlockState> poner = (p, st) -> lvl.setBlock(p, st, 2);
        switch (f) {
            case "f" -> {
                for (int dx = 0; dx < 3; dx++) poner.accept(new BlockPos(x + dx, y0, z0 + 1), b.defaultBlockState());
                n += 3;
            }
            case "s" -> {
                poner.accept(new BlockPos(x + 1, y0, z0 + 1), b.defaultBlockState());
                poner.accept(new BlockPos(x + 3, y0, z0), b.defaultBlockState());
                n += 2;
            }
            case "v" -> {
                for (int k = 0; k < 4; k++)
                    poner.accept(new BlockPos(x + k, y0, z0 + 1), b.defaultBlockState().setValue(com.darkcraft.bloques.Vela.VELAS, k + 1));
                n += 4;
            }
            case "c" -> {
                poner.accept(new BlockPos(x + 1, y0, z0 + 1), b.defaultBlockState());
                poner.accept(new BlockPos(x + 3, y0, z0), b.defaultBlockState().setValue(
                        net.minecraft.world.level.block.HorizontalDirectionalBlock.FACING, net.minecraft.core.Direction.EAST));
                n += 2;
            }
            case "p", "t" -> {
                for (int dx = 0; dx < 4; dx++)
                    for (int dy = 0; dy < 3; dy++) poner.accept(new BlockPos(x + dx, y0 + dy, z0 + 2), sillar);
                if (f.equals("p")) {
                    net.minecraft.world.level.block.state.BlockState ap = b.defaultBlockState().setValue(
                            net.minecraft.world.level.block.HorizontalDirectionalBlock.FACING, net.minecraft.core.Direction.NORTH);
                    poner.accept(new BlockPos(x + 1, y0 + 1, z0 + 1), ap);
                    poner.accept(new BlockPos(x + 2, y0 + 2, z0 + 1), ap);
                } else {
                    poner.accept(new BlockPos(x + 1, y0, z0 + 1), b.defaultBlockState());
                    poner.accept(new BlockPos(x + 2, y0 + 1, z0 + 1), com.darkcraft.bloques.Bloques.de(id + "_pared").defaultBlockState()
                            .setValue(net.minecraft.world.level.block.WallTorchBlock.FACING, net.minecraft.core.Direction.NORTH));
                }
                n += 14;
            }
            case "a", "l" -> {
                for (int dx = 0; dx < 4; dx++) poner.accept(new BlockPos(x + dx, y0 + 3, z0 + 1), sillar);
                if (f.equals("a")) {
                    poner.accept(new BlockPos(x + 1, y0 + 2, z0 + 1), b.defaultBlockState());
                    poner.accept(new BlockPos(x + 3, y0 + 2, z0 + 1), bq("cadena_hierro"));
                    poner.accept(new BlockPos(x + 3, y0 + 1, z0 + 1), b.defaultBlockState());
                } else {
                    poner.accept(new BlockPos(x + 1, y0, z0 + 1), b.defaultBlockState());
                    poner.accept(new BlockPos(x + 2, y0 + 2, z0 + 1), b.defaultBlockState()
                            .setValue(net.minecraft.world.level.block.LanternBlock.HANGING, true));
                }
                n += 7;
            }
            default -> {
            }
        }
        return n;
    }

    private static net.minecraft.world.level.block.state.BlockState bq(String id) {
        return com.darkcraft.bloques.Bloques.de(id).defaultBlockState();
    }

    /** Seis arboles pequenos hechos a mano con las piezas de la parte 8e, sobre un prado: roble (con liana y hojarasca),
     *  fresno palido, pino negro (nevado arriba, con pinocha), cipres musgoso (tronco de 2 x 2 de corteza, raices de
     *  escaleras, ramas, musgo y barba que cuelgan), sanguino y uno muerto. */
    private static int arbolesMuestra(ServerLevel lvl, int x0, int y0, int z0) {
        int n = 0;
        net.minecraft.world.level.block.state.BlockState hierba = bq("hierba_verde");
        for (int dx = -6; dx <= 78; dx++)
            for (int dz = -8; dz <= 34; dz++) {
                lvl.setBlock(new BlockPos(x0 + dx, y0 - 1, z0 + dz), hierba, 2);
                for (int dy = 0; dy < 16; dy++) lvl.setBlock(new BlockPos(x0 + dx, y0 + dy, z0 + dz), net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 2);
            }
        java.util.List<BlockPos> ramas = new java.util.ArrayList<>();
        // 1) roble
        n += redondo(lvl, x0, y0, z0 + 2, "roble", 6, 3, ramas);
        for (int dy = 0; dy < 3; dy++)
            lvl.setBlock(new BlockPos(x0, y0 + dy, z0 + 1), bq("liana").setValue(net.minecraft.world.level.block.VineBlock.SOUTH, true), 2);
        n += alfombra(lvl, x0, y0, z0 + 2, "hojarasca_roble", 4);
        // 2) fresno palido
        n += redondo(lvl, x0 + 12, y0, z0 + 2, "ceniza", 7, 3, ramas);
        n += alfombra(lvl, x0 + 12, y0, z0 + 2, "hojarasca_ceniza", 3);
        // 3) pino negro
        int xp = x0 + 24, zp = z0 + 2;
        for (int dy = 0; dy < 10; dy++) lvl.setBlock(new BlockPos(xp, y0 + dy, zp), bq("tronco_pino"), 2);
        int[] radios = {0, 0, 0, 3, 3, 2, 3, 2, 2, 1, 1, 0};
        for (int dy = 3; dy < radios.length; dy++) {
            int r = radios[dy];
            for (int dx = -r; dx <= r; dx++)
                for (int dz = -r; dz <= r; dz++) {
                    if (dx * dx + dz * dz > r * r + r) continue;
                    BlockPos p = new BlockPos(xp + dx, y0 + dy, zp + dz);
                    if (!lvl.getBlockState(p).isAir()) continue;
                    lvl.setBlock(p, bq("hojas_pino"), 2);
                    n++;
                }
        }
        lvl.setBlock(new BlockPos(xp, y0 + radios.length, zp), bq("hojas_pino"), 2);
        // racimos de agujas en las puntas de cada piso
        for (int dy = 3; dy < radios.length; dy++) {
            int r = radios[dy] + 1;
            if (r < 2) continue;
            for (net.minecraft.core.Direction d : new net.minecraft.core.Direction[]{net.minecraft.core.Direction.NORTH,
                    net.minecraft.core.Direction.EAST, net.minecraft.core.Direction.SOUTH, net.minecraft.core.Direction.WEST}) {
                BlockPos p = new BlockPos(xp, y0 + dy, zp).relative(d, r);
                if (lvl.getBlockState(p).isAir()) {
                    lvl.setBlock(p, bq("racimo_pino"), 2);
                    n++;
                }
            }
        }
        // la nieve en lo de arriba de cada columna de agujas
        for (int dx = -3; dx <= 3; dx++)
            for (int dz = -3; dz <= 3; dz++)
                for (int dy = radios.length + 1; dy >= 3; dy--) {
                    BlockPos p = new BlockPos(xp + dx, y0 + dy, zp + dz);
                    if (lvl.getBlockState(p).is(com.darkcraft.bloques.Bloques.de("hojas_pino"))) {
                        lvl.setBlock(p, bq("hojas_pino_nevado"), 2);
                        break;
                    }
                }
        n += alfombra(lvl, xp, y0, zp, "pinocha", 4);
        // 4) cipres musgoso: tronco de 2 x 2, raices, ramas, copa ancha y lo que cuelga
        int xc = x0 + 37, zc = z0 + 1;
        for (int dy = 0; dy < 8; dy++)
            for (int a = 0; a < 2; a++)
                for (int b = 0; b < 2; b++) lvl.setBlock(new BlockPos(xc + a, y0 + dy, zc + b), bq("corteza_pantano"), 2);
        net.minecraft.world.level.block.state.BlockState raiz = bq("corteza_pantano_escalera");
        for (int a = 0; a < 2; a++) {
            lvl.setBlock(new BlockPos(xc + a, y0, zc - 1), raiz.setValue(net.minecraft.world.level.block.StairBlock.FACING, net.minecraft.core.Direction.SOUTH), 2);
            lvl.setBlock(new BlockPos(xc + a, y0, zc + 2), raiz.setValue(net.minecraft.world.level.block.StairBlock.FACING, net.minecraft.core.Direction.NORTH), 2);
            lvl.setBlock(new BlockPos(xc - 1, y0, zc + a), raiz.setValue(net.minecraft.world.level.block.StairBlock.FACING, net.minecraft.core.Direction.EAST), 2);
            lvl.setBlock(new BlockPos(xc + 2, y0, zc + a), raiz.setValue(net.minecraft.world.level.block.StairBlock.FACING, net.minecraft.core.Direction.WEST), 2);
        }
        lvl.setBlock(new BlockPos(xc - 2, y0, zc), bq("corteza_pantano_losa"), 2);
        lvl.setBlock(new BlockPos(xc + 3, y0, zc + 1), bq("corteza_pantano_losa"), 2);
        for (int k = 1; k <= 3; k++) {
            lvl.setBlock(new BlockPos(xc - k, y0 + 6, zc), bq("tronco_pantano").setValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS, net.minecraft.core.Direction.Axis.X), 2);
            BlockPos r = new BlockPos(xc + 1 + k, y0 + 5 + (k > 1 ? 1 : 0), zc + 1);
            lvl.setBlock(r, bq("rama_pantano"), 2);
            ramas.add(r);
        }
        for (int dx = -5; dx <= 6; dx++)
            for (int dz = -4; dz <= 5; dz++)
                for (int dy = 7; dy <= 10; dy++) {
                    double ex = (dx - 0.5) / 5.5, ez = (dz - 0.5) / 4.6, ey = (dy - 8.6) / 1.9;
                    if (ex * ex + ez * ez + ey * ey > 1.0) continue;
                    BlockPos p = new BlockPos(xc + dx, y0 + dy, zc + dz);
                    if (!lvl.getBlockState(p).isAir()) continue;
                    lvl.setBlock(p, bq("hojas_pantano"), 2);
                    n++;
                }
        int[][] cuelgan = {{-4, 0, 3}, {-2, -3, 4}, {3, -2, 2}, {5, 2, 3}, {0, 4, 4}, {-3, 3, 2}, {4, -1, 3}, {2, 4, 2}};
        for (int i = 0; i < cuelgan.length; i++) {
            int cx = xc + cuelgan[i][0], cz = zc + cuelgan[i][1];
            int arriba = y0 + 10;
            while (arriba > y0 + 6 && lvl.getBlockState(new BlockPos(cx, arriba, cz)).isAir()) arriba--;
            for (int k = 1; k <= cuelgan[i][2]; k++) {
                BlockPos p = new BlockPos(cx, arriba - k, cz);
                if (!lvl.getBlockState(p).isAir()) break;
                lvl.setBlock(p, bq(i % 3 == 2 ? "barba_gris" : "musgo_colgante").setValue(com.darkcraft.bloques.Colgante.PUNTA, k == cuelgan[i][2]), 2);
                n++;
            }
        }
        for (int dy = 1; dy < 5; dy++)
            lvl.setBlock(new BlockPos(xc, y0 + dy, zc - 1), bq("liana").setValue(net.minecraft.world.level.block.VineBlock.SOUTH, true), 2);
        // 5) sanguino
        n += redondo(lvl, x0 + 52, y0, z0 + 2, "sangre", 5, 3, ramas);
        n += alfombra(lvl, x0 + 52, y0, z0 + 2, "hojarasca_sangre", 3);
        // 6) muerto: tronco y ramas en zigzag, sin hojas
        int xm = x0 + 64, zm = z0 + 2;
        for (int dy = 0; dy < 7; dy++) lvl.setBlock(new BlockPos(xm, y0 + dy, zm), bq("tronco_muerto"), 2);
        // {dx, dy, dz, grueso: 0 ramita, 1 rama, 2 gruesa}
        int[][] rm = {{1, 3, 0, 2}, {2, 3, 0, 1}, {2, 4, 0, 1}, {3, 5, 0, 0}, {3, 6, 0, 0}, {-1, 5, 0, 2}, {-2, 5, 0, 1}, {-2, 6, 0, 1},
                {-3, 7, 0, 0}, {-3, 8, 0, 0}, {0, 7, 0, 1}, {0, 8, 0, 1}, {1, 8, 0, 0}, {1, 9, 0, 0}, {0, 4, -1, 1}, {0, 4, -2, 1},
                {0, 5, -2, 0}, {0, 6, -2, 0}, {0, 6, 1, 1}, {0, 6, 2, 0}, {0, 7, 2, 0}};
        String[] gruesos = {"ramita_muerto", "rama_muerto", "rama_gruesa_muerto"};
        for (int[] r : rm) {
            BlockPos p = new BlockPos(xm + r[0], y0 + r[1], zm + r[2]);
            lvl.setBlock(p, bq(gruesos[r[3]]), 2);
            ramas.add(p);
        }
        // los arboles nuevos (parte 8n), en otra fila mas al sur
        n += arbolesNuevos(lvl, x0, y0, z0 + 26, ramas);
        // (si algo se puso luego encima de una rama, ya no es una rama: se salta)
        for (BlockPos p : ramas) {
            if (!(lvl.getBlockState(p).getBlock() instanceof com.darkcraft.bloques.Rama rama)) continue;
            lvl.setBlock(p, rama.unida(lvl, p), 2);
            n++;
        }
        // 7) el agua (parte 8j): un estanque de 3 de hondo con su borde de sillar y una cascada que cae de una columna
        int ax = x0 + 70, az = z0 - 7;
        net.minecraft.world.level.block.state.BlockState sillar = bq("sillar_gris");
        for (int dx = 0; dx < 8; dx++)
            for (int dz = 0; dz < 6; dz++)
                for (int dy = 0; dy < 3; dy++) {
                    boolean borde = dx == 0 || dx == 7 || dz == 0 || dz == 5;
                    lvl.setBlock(new BlockPos(ax + dx, y0 + dy, az + dz), borde ? sillar : net.minecraft.world.level.block.Blocks.WATER.defaultBlockState(), 2);
                    n++;
                }
        // una columna dentro del estanque con la fuente de la cascada arriba (con la bandera 3: el agua corre y cae al
        // estanque por los cuatro lados)
        for (int dy = 0; dy < 6; dy++) lvl.setBlock(new BlockPos(ax + 5, y0 + dy, az + 2), sillar, 2);
        lvl.setBlock(new BlockPos(ax + 5, y0 + 6, az + 2), net.minecraft.world.level.block.Blocks.WATER.defaultBlockState(), 3);
        return n;
    }

    /** Los arboles nuevos de la parte 8n: sauce (con las ramas que lloran), alamo dorado, penumbra, aureo (mas grande), roble
     *  anciano (tronco de 2 x 2 con raices), petrificado (sin hojas) y una seta gigante. */
    private static int arbolesNuevos(ServerLevel lvl, int x0, int y0, int z, java.util.List<BlockPos> ramas) {
        int n = 0;
        // 1) sauce, y lo que llora del borde de abajo de la copa
        n += redondo(lvl, x0, y0, z, "sauce", 6, 3, ramas);
        for (int i = 0; i < 16; i++) {
            double a = i * Math.PI / 8;
            int cx = x0 + (int) Math.round(Math.cos(a) * 3.3), cz = z + (int) Math.round(Math.sin(a) * 3.3);
            int y = y0 + 2;
            while (y < y0 + 12 && lvl.getBlockState(new BlockPos(cx, y, cz)).isAir()) y++;
            int largo = 2 + Math.floorMod(i * 7, 4);
            for (int k = 1; k <= largo; k++) {
                BlockPos p = new BlockPos(cx, y - k, cz);
                if (!lvl.getBlockState(p).isAir()) break;
                lvl.setBlock(p, bq("lloros_sauce").setValue(com.darkcraft.bloques.Colgante.PUNTA, k == largo), 2);
                n++;
            }
        }
        n += alfombra(lvl, x0, y0, z, "hojarasca_sauce", 3);
        // 2) alamo dorado: alto y estrecho
        n += redondo(lvl, x0 + 12, y0, z, "alamo", 7, 2, ramas);
        n += alfombra(lvl, x0 + 12, y0, z, "hojarasca_alamo", 4);
        // 3) penumbra
        n += redondo(lvl, x0 + 23, y0, z, "penumbra", 6, 3, ramas);
        n += alfombra(lvl, x0 + 23, y0, z, "hojarasca_penumbra", 3);
        // 4) aureo: mas grande, con hojarasca de oro
        n += redondo(lvl, x0 + 36, y0, z, "aureo", 8, 4, ramas);
        n += alfombra(lvl, x0 + 36, y0, z, "hojarasca_aureo", 5);
        // 5) roble anciano: el tronco de 2 x 2 (el de redondo y tres columnas de corteza) con raices de escaleras
        int xa = x0 + 51;
        n += redondo(lvl, xa, y0, z, "anciano", 7, 4, ramas);
        for (int dy = 0; dy < 5; dy++) {
            lvl.setBlock(new BlockPos(xa + 1, y0 + dy, z), bq("corteza_anciano"), 2);
            lvl.setBlock(new BlockPos(xa, y0 + dy, z + 1), bq("corteza_anciano"), 2);
            lvl.setBlock(new BlockPos(xa + 1, y0 + dy, z + 1), bq("corteza_anciano"), 2);
        }
        net.minecraft.world.level.block.state.BlockState raiz = bq("corteza_anciano_escalera");
        for (int a = 0; a < 2; a++) {
            lvl.setBlock(new BlockPos(xa + a, y0, z - 1), raiz.setValue(net.minecraft.world.level.block.StairBlock.FACING, net.minecraft.core.Direction.SOUTH), 2);
            lvl.setBlock(new BlockPos(xa + a, y0, z + 2), raiz.setValue(net.minecraft.world.level.block.StairBlock.FACING, net.minecraft.core.Direction.NORTH), 2);
            lvl.setBlock(new BlockPos(xa - 1, y0, z + a), raiz.setValue(net.minecraft.world.level.block.StairBlock.FACING, net.minecraft.core.Direction.EAST), 2);
            lvl.setBlock(new BlockPos(xa + 2, y0, z + a), raiz.setValue(net.minecraft.world.level.block.StairBlock.FACING, net.minecraft.core.Direction.WEST), 2);
        }
        // 6) petrificado: tronco y ramas de piedra en zigzag (como el muerto)
        int xm = x0 + 63;
        for (int dy = 0; dy < 6; dy++) lvl.setBlock(new BlockPos(xm, y0 + dy, z), bq("tronco_petrificado"), 2);
        int[][] rm = {{1, 3, 0, 2}, {2, 3, 0, 1}, {2, 4, 0, 1}, {3, 5, 0, 0}, {-1, 4, 0, 2}, {-2, 4, 0, 1}, {-2, 5, 0, 1},
                {-3, 6, 0, 0}, {0, 6, 0, 1}, {0, 7, 0, 1}, {1, 7, 0, 0}, {0, 4, -1, 1}, {0, 5, -2, 0}, {0, 5, 1, 1}, {0, 6, 2, 0}};
        String[] gruesos = {"ramita_petrificado", "rama_petrificado", "rama_gruesa_petrificado"};
        for (int[] r : rm) {
            BlockPos p = new BlockPos(xm + r[0], y0 + r[1], z + r[2]);
            lvl.setBlock(p, bq(gruesos[r[3]]), 2);
            ramas.add(p);
        }
        // 7) seta gigante: el pie, el sombrero en cupula y las laminas debajo
        int xs = x0 + 72;
        for (int dy = 0; dy < 6; dy++) lvl.setBlock(new BlockPos(xs, y0 + dy, z), bq("pie_seta"), 2);
        for (int dx = -3; dx <= 3; dx++)
            for (int dz = -3; dz <= 3; dz++) {
                int d2 = dx * dx + dz * dz;
                if (d2 <= 10) lvl.setBlock(new BlockPos(xs + dx, y0 + 6, z + dz), bq(d2 <= 2 ? "laminas_seta" : "sombrero_seta"), 2);
                if (d2 <= 5) lvl.setBlock(new BlockPos(xs + dx, y0 + 7, z + dz), bq("sombrero_seta"), 2);
                if (d2 <= 1) lvl.setBlock(new BlockPos(xs + dx, y0 + 8, z + dz), bq("sombrero_seta"), 2);
                if (d2 > 2 && d2 <= 10) lvl.setBlock(new BlockPos(xs + dx, y0 + 5, z + dz), d2 >= 8 ? bq("sombrero_seta") : bq("laminas_seta"), 2);
                n += 3;
            }
        lvl.setBlock(new BlockPos(xs, y0 + 5, z), bq("pie_seta"), 2);
        return n;
    }

    /** Un arbol de copa redonda de una especie (tronco, cuatro ramas en cruz y la copa con huecos al azar fijo). */
    private static int redondo(ServerLevel lvl, int x, int y0, int z, String sp, int alto, int r, java.util.List<BlockPos> ramas) {
        int n = 0;
        for (int dy = 0; dy < alto; dy++) lvl.setBlock(new BlockPos(x, y0 + dy, z), bq("tronco_" + sp), 2);
        net.minecraft.core.Direction[] lados = {net.minecraft.core.Direction.NORTH, net.minecraft.core.Direction.EAST,
                net.minecraft.core.Direction.SOUTH, net.minecraft.core.Direction.WEST};
        for (int i = 0; i < 4; i++) {
            BlockPos a = new BlockPos(x, y0 + alto - 2 + (i % 2), z).relative(lados[i]);
            BlockPos b = a.relative(lados[i]).above();
            lvl.setBlock(a, bq("rama_gruesa_" + sp), 2);
            lvl.setBlock(a.above(), bq("rama_" + sp), 2);
            lvl.setBlock(b, bq("ramita_" + sp), 2);
            ramas.add(a);
            ramas.add(a.above());
            ramas.add(b);
        }
        int cy = y0 + alto + 1;
        for (int dx = -r - 2; dx <= r + 2; dx++)
            for (int dz = -r - 2; dz <= r + 2; dz++)
                for (int dy = -r - 1; dy <= r + 1; dy++) {
                    double d = (dx * dx + dz * dz) / (double) ((r + 0.7) * (r + 0.7)) + dy * dy / (double) (r * r);
                    BlockPos p = new BlockPos(x + dx, cy + dy, z + dz);
                    if (!lvl.getBlockState(p).isAir()) continue;
                    if (d <= 1.0 && !(d > 0.7 && Math.floorMod(dx * 31 + dz * 17 + dy * 13, 7) == 0)) {
                        lvl.setBlock(p, bq("hojas_" + sp), 2);
                        n++;
                    } else if (d <= 1.45 && dy > -r && Math.floorMod(dx * 13 + dz * 29 + dy * 7, 3) == 0) {
                        // el borde de la copa, con racimos (no un cubo)
                        lvl.setBlock(p, bq("racimo_" + sp), 2);
                        n++;
                    }
                }
        return n;
    }

    /** Hojarasca alrededor de un tronco (no en todos los sitios). */
    private static int alfombra(ServerLevel lvl, int x, int y0, int z, String id, int r) {
        int n = 0;
        for (int dx = -r; dx <= r; dx++)
            for (int dz = -r; dz <= r; dz++) {
                if (dx * dx + dz * dz > r * r || Math.floorMod(dx * 7 + dz * 11, 5) == 0) continue;
                BlockPos p = new BlockPos(x + dx, y0, z + dz);
                if (!lvl.getBlockState(p).isAir()) continue;
                lvl.setBlock(p, bq(id), 2);
                n++;
            }
        return n;
    }

    /** En el cliente: cuantos estados de los bloques nuevos no tienen modelo, cuantos objetos no lo tienen y cuantas texturas
     *  no miden 128 x 128 (deberian ser cero las tres cosas). */
    private static String modelosBloques(Minecraft m) {
        net.minecraft.client.renderer.block.BlockModelShaper forma = m.getModelManager().getBlockModelShaper();
        net.minecraft.client.resources.model.BakedModel falta = m.getModelManager().getMissingModel();
        int estados = 0, sinModelo = 0, objetos = 0, objSinModelo = 0, de128 = 0, otras = 0;
        java.util.List<String> malos = new java.util.ArrayList<>();
        for (String id : com.darkcraft.bloques.Bloques.ids()) {
            net.minecraft.world.level.block.Block b = com.darkcraft.bloques.Bloques.de(id);
            for (net.minecraft.world.level.block.state.BlockState st : b.getStateDefinition().getPossibleStates()) {
                estados++;
                if (forma.getBlockModel(st) == falta) {
                    sinModelo++;
                    if (malos.size() < 6) malos.add(st.toString());
                }
            }
            objetos++;
            if (m.getItemRenderer().getItemModelShaper().getItemModel(b.asItem()) == falta) {
                objSinModelo++;
                if (malos.size() < 6) malos.add("objeto " + id);
            }
            net.minecraft.client.renderer.texture.SpriteContents c = forma.getParticleIcon(b.defaultBlockState()).contents();
            if (c.width() == 128 && c.height() == 128) de128++;
            else {
                otras++;
                if (malos.size() < 6) malos.add(id + " " + c.width() + "x" + c.height());
            }
        }
        return estados + " estados, " + sinModelo + " sin modelo; " + objetos + " objetos, " + objSinModelo + " sin modelo; texturas de 128x128 "
                + de128 + ", de otro tamano " + otras + (malos.isEmpty() ? "" : " | " + malos);
    }

    // ------------------------------------------------------------------ el combate (fase 5, parte 13a)

    /** Lo del cuerpo en el informe: lo que hace su animador y cuantas veces se ha dibujado. */
    private static String cuerpo(Minecraft m) {
        return "cuerpo: " + com.darkcraft.client.cuerpo.Animador.de(m.player).estado() + "; dibujado "
                + com.darkcraft.client.cuerpo.ClienteCuerpo.dibujados + (com.darkcraft.client.cuerpo.ClienteCuerpo.roto ? " (ROTO)" : "");
    }

    /** Suelta todas las teclas de moverse. */
    private static void sueltaTeclas(Minecraft m) {
        for (var k : new net.minecraft.client.KeyMapping[]{m.options.keyUp, m.options.keyDown, m.options.keyLeft, m.options.keyRight,
                m.options.keySprint, m.options.keyShift, m.options.keyJump})
            k.setDown(false);
    }

    /**
     * El cuerpo del caballero (parte 13a2): con la camara de tercera persona, de frente quieto, de lado trotando, corriendo,
     * agachado, saltando, con algo en la mano y golpeando, y fijado al jabali andando de lado. Capturas
     * {@code cliente_cuerpo<NN>_<que>}; en el informe, lo que hace su animador.
     */
    private static int cuerpo13a(int t, int[] mal) {
        atTicks(t, "Cuerpo: quieto, de frente", m -> {
            sueltaTeclas(m);
            com.darkcraft.client.combate.Fijar.soltar();
            m.options.hideGui = true;
            // (mas cerca, para ver el cuerpo)
            com.darkcraft.client.combate.Ajustes.distancia = 2.6;
            com.darkcraft.client.combate.Camara.poner(m.player.getYRot() + 180F, 8F);
        });
        atTicks(t + 30, "captura: cuerpo quieto", m -> {
            log("  " + cuerpo(m));
            if (com.darkcraft.client.cuerpo.ClienteCuerpo.dibujados == 0 || com.darkcraft.client.cuerpo.ClienteCuerpo.roto) mal[0]++;
            shot(m, "cliente_cuerpo01_quieto");
        });
        t += 40;
        // trotando hacia la izquierda de la camara (asi se ve de lado)
        atTicks(t, "Cuerpo: trotar", m -> {
            com.darkcraft.client.combate.Camara.poner(m.player.getYRot() + 90F, 6F);
            m.options.keyLeft.setDown(true);
        });
        atTicks(t + 22, "captura: cuerpo trotando", m -> {
            log("  " + cuerpo(m));
            shot(m, "cliente_cuerpo02_trotar");
        });
        atTicks(t + 24, "Cuerpo: correr", m -> m.options.keySprint.setDown(true));
        atTicks(t + 44, "captura: cuerpo corriendo", m -> {
            log("  " + cuerpo(m) + "; corriendo " + m.player.isSprinting());
            shot(m, "cliente_cuerpo03_correr");
        });
        atTicks(t + 46, "Cuerpo: saltar", m -> m.options.keyJump.setDown(true));
        atTicks(t + 50, "captura: cuerpo saltando", m -> {
            m.options.keyJump.setDown(false);
            log("  " + cuerpo(m) + "; en el suelo " + m.player.onGround());
            shot(m, "cliente_cuerpo04_salto");
        });
        atTicks(t + 70, "Cuerpo: agachado", m -> {
            sueltaTeclas(m);
            m.options.keyShift.setDown(true);
            m.options.keyLeft.setDown(true);
        });
        atTicks(t + 100, "captura: cuerpo agachado", m -> {
            log("  " + cuerpo(m) + "; agachado " + m.player.isCrouching());
            shot(m, "cliente_cuerpo05_agachado");
            sueltaTeclas(m);
        });
        t += 110;
        // con algo en la mano (un farol de Dark Craft) y golpeando
        atTicks(t, "Cuerpo: un farol en la mano", m -> server(m, sp -> sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                new net.minecraft.world.item.ItemStack(com.darkcraft.bloques.Bloques.de("farol")))));
        atTicks(t + 10, "Cuerpo: la camara de tres cuartos", m -> com.darkcraft.client.combate.Camara.poner(m.player.getYRot() + 140F, 10F));
        atTicks(t + 30, "captura: cuerpo con el farol", m -> {
            float[] h = com.darkcraft.client.cuerpo.DibujoCuerpo.manoDerecha();
            log("  " + cuerpo(m) + "; la mano derecha en " + (h == null ? "-" : String.format(java.util.Locale.ROOT, "%.1f %.1f %.1f", h[0], h[1], h[2])));
            shot(m, "cliente_cuerpo06_farol");
            m.player.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
        });
        atTicks(t + 34, "captura: cuerpo golpeando", m -> {
            log("  golpe " + m.player.getAttackAnim(0F));
            shot(m, "cliente_cuerpo07_golpe");
        });
        t += 40;
        // fijado al jabali, andando de lado
        atTicks(t, "Cuerpo: fijado, de lado", m -> {
            var j = jabaliCombate == null ? null : m.level.getEntity(jabaliCombate.getId());
            if (j instanceof net.minecraft.world.entity.LivingEntity le) com.darkcraft.client.combate.Fijar.fijar(le);
            m.options.keyRight.setDown(true);
        });
        atTicks(t + 16, "captura: cuerpo de lado", m -> {
            log("  " + cuerpo(m));
            shot(m, "cliente_cuerpo08_de_lado");
        });
        atTicks(t + 20, "Cuerpo: fin", m -> {
            sueltaTeclas(m);
            com.darkcraft.client.combate.Fijar.soltar();
            com.darkcraft.client.combate.Ajustes.distancia = 4.0;
            server(m, sp -> sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY));
        });
        return t + 30;
    }

    /** El maniqui y el jabali de la prueba de la espada (se quitan al acabar). */
    private static net.minecraft.world.entity.Entity maniquiCombate, jabaliSangre;
    /** Donde empieza la prueba de la espada. */
    private static double espadaX, espadaY, espadaZ;

    /** Pide un golpe como si se pulsara el boton de golpear {@code ticks} ticks (1: ligero; 18: el fuerte cargado). */
    private static void pulsa(int ticks) {
        com.darkcraft.client.combate.EntradaCombate.pruebaTicks = ticks;
        com.darkcraft.client.combate.EntradaCombate.alPulsar();
    }

    /**
     * Un suelo llano de losas (de Dark Craft) para las pruebas del combate sin el castillo: de 4 al oeste a 9 al este y de 5 a cada
     * lado de (x, z), a la altura de lo mas alto del suelo de ahi, sin nada encima (24 de alto). Devuelve la y donde se pisa.
     */
    private static int sueloLlano(ServerLevel lvl, int x, int z) {
        return sueloLlano(lvl, x, z, 4, 9, 5);
    }

    /** Como {@link #sueloLlano(ServerLevel, int, int)}, de {@code oeste} al oeste a {@code este} al este y {@code lado} a cada lado. */
    private static int sueloLlano(ServerLevel lvl, int x, int z, int oeste, int este, int lado) {
        int y0 = lvl.getMinBuildHeight();
        for (int dx = -oeste; dx <= este; dx++)
            for (int dz = -lado; dz <= lado; dz++)
                y0 = Math.max(y0, lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x + dx, z + dz));
        var losa = com.darkcraft.bloques.Bloques.de("enlosado").defaultBlockState();
        var aire = net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
        for (int dx = -oeste; dx <= este; dx++)
            for (int dz = -lado; dz <= lado; dz++) {
                lvl.setBlock(new net.minecraft.core.BlockPos(x + dx, y0 - 1, z + dz), losa, 2);
                for (int dy = 0; dy < 24; dy++) lvl.setBlock(new net.minecraft.core.BlockPos(x + dx, y0 + dy, z + dz), aire, 2);
            }
        return y0;
    }

    /** El medio del suelo llano de las pruebas de los enemigos sin el castillo (x, y donde se pisa, z), o null. */
    private static double[] ARENA;

    /**
     * (El plan completo, parte 13g2) El suelo llano grande de las pruebas de los enemigos sin el castillo: la primera vez, alrededor
     * de donde esta el jugador (53 x 53, a la altura del suelo del medio —lo mas bajo de 5 x 5: no la copa de un arbol—, con 30 de
     * aire encima); y el jugador, al medio. Devuelve el tick siguiente.
     */
    private static int arena(int t) {
        atTicks(t, "Arena de los enemigos", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            if (ARENA == null) {
                int x = (int) Math.floor(sp.getX()), z = (int) Math.floor(sp.getZ());
                int y0 = Integer.MAX_VALUE;
                for (int dx = -2; dx <= 2; dx++)
                    for (int dz = -2; dz <= 2; dz++)
                        y0 = Math.min(y0, lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x + dx,
                                z + dz));
                var losa = com.darkcraft.bloques.Bloques.de("enlosado").defaultBlockState();
                var aire = net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
                var pos = new net.minecraft.core.BlockPos.MutableBlockPos();
                for (int dx = -26; dx <= 26; dx++)
                    for (int dz = -26; dz <= 26; dz++) {
                        lvl.setBlock(pos.set(x + dx, y0 - 1, z + dz), losa, 2);
                        for (int dy = 0; dy < 30; dy++) {
                            pos.set(x + dx, y0 + dy, z + dz);
                            if (!lvl.getBlockState(pos).isAir()) lvl.setBlock(pos, aire, 2);
                        }
                    }
                ARENA = new double[]{x + 0.5, y0, z + 0.5};
                log("  arena: el suelo llano de los enemigos en " + x + "," + y0 + "," + z);
            }
            sp.teleportTo(lvl, ARENA[0], ARENA[1] + 0.05, ARENA[2], -90F, 6F);
            sp.setYHeadRot(-90F);
            sp.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        }));
        return t + 5;
    }

    /** Vuelve el jugador al sitio de empezar, mirando al este (al maniqui). */
    private static void alSitio(ServerPlayer sp) {
        sp.teleportTo(sp.serverLevel(), espadaX, espadaY, espadaZ, -90F, 0F);
        sp.setYHeadRot(-90F);
    }

    /**
     * La espada larga (parte 13a3): con la espada en la mano y un maniqui delante (al este, a 1,9), la guardia, los tres golpes
     * ligeros seguidos, el fuerte cargado, un golpe a un jabali viejo (la sangre y, despues, las manchas del suelo), la espada en
     * primera persona (quieta y golpeando) y el inventario. En el informe, lo que empezo el servidor y lo que recibio el maniqui.
     * Capturas {@code cliente_espada<NN>_<que>}.
     */
    private static int espada13a3(int t, int[] mal, boolean castillo) {
        atTicks(t, "Espada: preparar", m -> {
            sueltaTeclas(m);
            com.darkcraft.client.combate.Fijar.soltar();
            m.options.hideGui = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 3.4;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                espadaX = castillo ? 10730.5 : Math.floor(sp.getX()) + 0.5;
                espadaZ = castillo ? -4214.5 : Math.floor(sp.getZ()) + 0.5;
                espadaY = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                        (int) Math.floor(espadaX), (int) Math.floor(espadaZ));
                // (sin el castillo, donde aparece el jugador: un suelo llano de losas y nada encima; en la build 183 aparecio en un
                // bosque, entre matas y arboles, el jabali quedo debajo de las hojas y el mandoble y la lanza no le dieron)
                if (!castillo) espadaY = sueloLlano(lvl, (int) Math.floor(espadaX), (int) Math.floor(espadaZ));
                alSitio(sp);
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
                sp.getInventory().setItem(1, new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.OBJETO_MANIQUI.get()));
                com.darkcraft.combate.Maniqui mq = com.darkcraft.combate.Armas.MANIQUI.get().create(lvl);
                double mx = espadaX + 1.9;
                int my = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(mx),
                        (int) Math.floor(espadaZ));
                mq.moveTo(mx, my, espadaZ, 90F, 0F);
                mq.setYBodyRot(90F);
                mq.setYHeadRot(90F);
                lvl.addFreshEntity(mq);
                maniquiCombate = mq;
                com.darkcraft.combate.CombateServidor.empezados = 0;
                com.darkcraft.combate.Combate.ultimo = "-";
                log(String.format(java.util.Locale.ROOT, "  espada: el jugador en %.1f %.1f %.1f, el maniqui en %.1f %d %.1f", espadaX,
                        espadaY, espadaZ, mx, my, espadaZ));
            });
        });
        atTicks(t + 30, "Espada: la camara de tres cuartos", m -> {
            boolean arma = com.darkcraft.combate.Arma.de(m.player) != null;
            log("  espada: en la mano " + BuiltInRegistries.ITEM.getKey(m.player.getMainHandItem().getItem()) + (arma ? "" : " (NO ES UN ARMA)"));
            if (!arma) mal[0]++;
            com.darkcraft.client.combate.Camara.poner(155F, 10F);
        });
        atTicks(t + 40, "captura: espada en guardia", m -> {
            log("  " + cuerpo(m));
            shot(m, "cliente_espada01_guardia");
        });
        // los tres ligeros seguidos (cada uno se pide cuando el de antes ya se puede cortar)
        atTicks(t + 44, "Espada: ligero 1", m -> pulsa(1));
        atTicks(t + 50, "captura: espada ligero 1", m -> {
            log("  espada: " + golpeEn(m));
            shot(m, "cliente_espada02_ligero1");
        });
        atTicks(t + 56, "Espada: ligero 2", m -> pulsa(1));
        atTicks(t + 62, "captura: espada ligero 2", m -> {
            log("  espada: " + golpeEn(m));
            shot(m, "cliente_espada03_ligero2");
        });
        atTicks(t + 68, "Espada: ligero 3", m -> pulsa(1));
        atTicks(t + 75, "captura: espada ligero 3", m -> {
            log("  espada: " + golpeEn(m));
            shot(m, "cliente_espada04_ligero3");
        });
        atTicks(t + 100, "Espada: lo de los ligeros", m -> server(m, sp -> {
            var mq = (com.darkcraft.combate.Maniqui) sp.serverLevel().getEntity(maniquiCombate.getId());
            int empezados = com.darkcraft.combate.CombateServidor.empezados;
            log(String.format(java.util.Locale.ROOT, "  espada: ligeros: el servidor empezo %d golpes; el maniqui recibio %d (%.1f en total); el ultimo: %s",
                    empezados, mq == null ? -1 : mq.golpes, mq == null ? 0F : mq.recibido, com.darkcraft.combate.Combate.ultimo));
            if (empezados < 3 || mq == null || mq.golpes < 3) mal[0]++;
            alSitio(sp);
        }));
        // el fuerte: cargando 0,9 s y soltado
        atTicks(t + 110, "Espada: cargar el fuerte", m -> pulsa(18));
        atTicks(t + 124, "captura: espada cargando", m -> {
            log("  espada: " + golpeEn(m));
            shot(m, "cliente_espada05_carga");
        });
        atTicks(t + 131, "captura: espada fuerte", m -> {
            log("  espada: " + golpeEn(m));
            shot(m, "cliente_espada06_fuerte");
        });
        atTicks(t + 150, "Espada: lo del fuerte", m -> server(m, sp -> {
            var mq = (com.darkcraft.combate.Maniqui) sp.serverLevel().getEntity(maniquiCombate.getId());
            log(String.format(java.util.Locale.ROOT, "  espada: fuerte: el maniqui recibio %d golpes; el ultimo de %.1f; %s",
                    mq == null ? -1 : mq.golpes, mq == null ? 0F : mq.ultimo, com.darkcraft.combate.Combate.ultimo));
            if (mq == null || mq.golpes < 4 || mq.ultimo < 7F * com.darkcraft.combate.Combate.FUERTE - 0.01F) mal[0]++;
        }));
        // la sangre: un jabali viejo quieto en el sitio del maniqui
        atTicks(t + 154, "Espada: un jabali viejo", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            if (maniquiCombate != null) {
                var mq = lvl.getEntity(maniquiCombate.getId());
                if (mq != null) mq.discard();
            }
            com.darkcraft.fauna.Jabali j = com.darkcraft.fauna.Fauna.JABALI.get().create(lvl);
            j.ponerTipo(com.darkcraft.fauna.Jabali.VIEJO);
            double jx = espadaX + 1.9;
            int jy = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(jx),
                    (int) Math.floor(espadaZ));
            j.moveTo(jx, jy, espadaZ, 0F, 0F);
            j.setYBodyRot(0F);
            j.setYHeadRot(0F);
            j.setNoAi(true);
            lvl.addFreshEntity(j);
            jabaliSangre = j;
            alSitio(sp);
        }));
        atTicks(t + 172, "Espada: golpe al jabali", m -> pulsa(1));
        atTicks(t + 179, "captura: espada sangre", m -> {
            log("  espada: " + golpeEn(m));
            shot(m, "cliente_espada07_sangre");
        });
        atTicks(t + 184, "Espada: mirar al suelo", m -> com.darkcraft.client.combate.Camara.poner(150F, 48F));
        atTicks(t + 215, "captura: espada manchas", m -> {
            shot(m, "cliente_espada08_manchas");
            server(m, sp -> {
                var j = jabaliSangre == null ? null : (net.minecraft.world.entity.LivingEntity) sp.serverLevel().getEntity(jabaliSangre.getId());
                log(String.format(java.util.Locale.ROOT, "  espada: el jabali viejo: vida %.1f de %.1f; %s", j == null ? -1F : j.getHealth(),
                        j == null ? -1F : j.getMaxHealth(), com.darkcraft.combate.Combate.ultimo));
                if (j == null || j.getHealth() >= j.getMaxHealth()) mal[0]++;
                // (fuera, que no tape la primera persona)
                if (j != null) j.discard();
                jabaliSangre = null;
            });
        });
        // en primera persona: quieta y golpeando (el brazo del juego)
        atTicks(t + 220, "Espada: primera persona", m -> {
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            m.options.hideGui = false;
            m.player.setYRot(-90F);
            m.player.setXRot(12F);
        });
        atTicks(t + 228, "captura: espada en primera persona", m -> shot(m, "cliente_espada09_primera"));
        atTicks(t + 230, "Espada: golpe en primera persona", m -> pulsa(1));
        atTicks(t + 234, "captura: espada golpe en primera persona", m -> {
            log("  espada: " + golpeEn(m));
            shot(m, "cliente_espada10_primera_golpe");
        });
        atTicks(t + 250, "Espada: el inventario", m -> m.setScreen(new net.minecraft.client.gui.screens.inventory.InventoryScreen(m.player)));
        atTicks(t + 260, "captura: espada inventario", m -> shot(m, "cliente_espada11_inventario"));
        atTicks(t + 265, "Espada: fin", m -> {
            m.setScreen(null);
            m.options.hideGui = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            com.darkcraft.client.combate.Ajustes.distancia = 4.0;
            server(m, sp -> {
                if (jabaliSangre != null) {
                    var j = sp.serverLevel().getEntity(jabaliSangre.getId());
                    if (j != null) j.discard();
                }
                jabaliSangre = maniquiCombate = null;
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY);
                sp.getInventory().setItem(1, net.minecraft.world.item.ItemStack.EMPTY);
            });
        });
        return t + 275;
    }

    /** El jabali que da los golpes en la prueba de la defensa (se quita al acabar). */
    private static net.minecraft.world.entity.Entity jabaliDefensa;
    private static boolean defensaHecho;
    private static net.minecraft.world.phys.Vec3 defensaDesde;

    /** Le da un golpe al jugador de parte del jabali (de delante) y dice cuanta vida le quito. */
    private static float golpeDelJabali(ServerPlayer sp, float dano) {
        var j = jabaliDefensa == null ? null : sp.serverLevel().getEntity(jabaliDefensa.getId());
        if (!(j instanceof net.minecraft.world.entity.LivingEntity le)) return -1F;
        sp.invulnerableTime = 0;
        float antes = sp.getHealth();
        sp.hurt(sp.damageSources().mobAttack(le), dano);
        return antes - sp.getHealth();
    }

    /**
     * La defensa (parte 13a4): rodar de lado (y un golpe en medio, que no le hace nada), el paso atras, la guardia con la espada
     * (un golpe parado: recibe el 40 %), la guardia rota (sin aguante), el desvio (al principio de la guardia: no le hace nada y
     * el jabali queda aturdido) y el tambaleo (flojo y fuerte). Los golpes se los da un jabali viejo quieto delante. Capturas
     * {@code cliente_defensa<NN>_<que>}.
     */
    private static int defensa13a4(int t, int[] mal, boolean castillo) {
        atTicks(t, "Defensa: preparar", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.options.hideGui = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 3.4;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                alSitio(sp);
                sp.setInvulnerable(false);
                sp.setHealth(sp.getMaxHealth());
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
                com.darkcraft.fauna.Jabali j = com.darkcraft.fauna.Fauna.JABALI.get().create(lvl);
                j.ponerTipo(com.darkcraft.fauna.Jabali.VIEJO);
                double jx = espadaX + 2.4;
                int jy = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(jx),
                        (int) Math.floor(espadaZ));
                j.moveTo(jx, jy, espadaZ, 90F, 0F);
                j.setYBodyRot(90F);
                j.setYHeadRot(90F);
                j.setNoAi(true);
                j.setInvulnerable(true);
                lvl.addFreshEntity(j);
                jabaliDefensa = j;
                com.darkcraft.combate.Defensa.esquivados = com.darkcraft.combate.Defensa.parados = 0;
                com.darkcraft.combate.Defensa.desviados = com.darkcraft.combate.Defensa.rotas = com.darkcraft.combate.Defensa.tambaleos = 0;
            });
        });
        atTicks(t + 20, "Defensa: la camara de lado", m -> com.darkcraft.client.combate.Camara.poner(155F, 10F));
        // rodar hacia el sur (de lado) y, en medio, un golpe: no le hace nada
        atTicks(t + 30, "Defensa: rodar", m -> {
            defensaDesde = m.player.position();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = 0F;
            com.darkcraft.client.combate.EntradaCombate.rodar();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
        });
        atTicks(t + 34, "captura: defensa rodando", m -> {
            log("  defensa: " + golpeEn(m));
            shot(m, "cliente_defensa01_rodar");
        });
        atTicks(t + 35, "Defensa: un golpe rodando", m -> server(m, sp -> {
            float quito = golpeDelJabali(sp, 4F);
            var e = com.darkcraft.combate.Combate.de(sp);
            log(String.format(java.util.Locale.ROOT, "  defensa: rodando (%s), un golpe de 4 le quito %.1f; esquivados %d", e.clip, quito,
                    com.darkcraft.combate.Defensa.esquivados));
            if (quito != 0F || com.darkcraft.combate.Defensa.esquivados < 1) mal[0]++;
        }));
        atTicks(t + 52, "Defensa: lo rodado", m -> {
            var d = m.player.position().subtract(defensaDesde);
            log(String.format(java.util.Locale.ROOT, "  defensa: rodando se movio %.2f al sur y %.2f al este", d.z, d.x));
            if (d.z < 2.0 || Math.abs(d.x) > 0.8) mal[0]++;
        });
        // el paso atras (sin direccion): hacia el oeste, mirando al este
        atTicks(t + 56, "Defensa: paso atras", m -> {
            defensaDesde = m.player.position();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            com.darkcraft.client.combate.EntradaCombate.pruebaPasoAtras();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
        });
        atTicks(t + 60, "captura: defensa paso atras", m -> {
            log("  defensa: " + golpeEn(m));
            shot(m, "cliente_defensa02_paso_atras");
        });
        atTicks(t + 74, "Defensa: lo del paso atras", m -> {
            var d = m.player.position().subtract(defensaDesde);
            log(String.format(java.util.Locale.ROOT, "  defensa: el paso atras se movio %.2f al oeste", -d.x));
            if (-d.x < 0.8) mal[0]++;
        });
        // la guardia: fijado al jabali, el boton derecho pulsado
        atTicks(t + 78, "Defensa: en guardia", m -> {
            server(m, sp -> alSitio(sp));
        });
        atTicks(t + 86, "Defensa: fijar y en guardia", m -> {
            var j = jabaliDefensa == null ? null : m.level.getEntity(jabaliDefensa.getId());
            if (j instanceof net.minecraft.world.entity.LivingEntity le) com.darkcraft.client.combate.Fijar.fijar(le);
            m.options.keyUse.setDown(true);
        });
        atTicks(t + 100, "Defensa: un golpe parado", m -> server(m, sp -> {
            boolean guardia = com.darkcraft.combate.Arma.enGuardia(sp);
            float quito = golpeDelJabali(sp, 6F);
            log(String.format(java.util.Locale.ROOT, "  defensa: en guardia %s; un golpe de 6 le quito %.2f; parados %d, aguante %.0f", guardia,
                    quito, com.darkcraft.combate.Defensa.parados, com.darkcraft.combate.Combate.de(sp).aguante));
            if (!guardia || Math.abs(quito - 2.4F) > 0.3F || com.darkcraft.combate.Defensa.parados < 1) mal[0]++;
        }));
        atTicks(t + 102, "captura: defensa golpe parado", m -> shot(m, "cliente_defensa03_parado"));
        atTicks(t + 108, "captura: defensa en guardia", m -> {
            log("  defensa: " + cuerpo(m));
            shot(m, "cliente_defensa04_guardia");
        });
        // la guardia rota: sin aguante
        atTicks(t + 120, "Defensa: guardia rota", m -> server(m, sp -> {
            com.darkcraft.combate.Combate.de(sp).aguante = 5F;
            float quito = golpeDelJabali(sp, 6F);
            var e = com.darkcraft.combate.Combate.de(sp);
            log(String.format(java.util.Locale.ROOT, "  defensa: sin aguante, un golpe de 6 le quito %.2f; rotas %d; %s; en guardia %s", quito,
                    com.darkcraft.combate.Defensa.rotas, e.clip, com.darkcraft.combate.Arma.enGuardia(sp)));
            if (com.darkcraft.combate.Defensa.rotas < 1 || !"guardia_rota".equals(e.clip)) mal[0]++;
        }));
        atTicks(t + 121, "Defensa: suelta la guardia", m -> m.options.keyUse.setDown(false));
        atTicks(t + 124, "captura: defensa guardia rota", m -> {
            log("  defensa: " + golpeEn(m));
            shot(m, "cliente_defensa05_guardia_rota");
        });
        // el desvio: una guardia nueva y el golpe enseguida
        atTicks(t + 160, "Defensa: otra guardia", m -> {
            defensaHecho = false;
            server(m, sp -> {
                sp.setHealth(sp.getMaxHealth());
                com.darkcraft.combate.Combate.de(sp).aguante = com.darkcraft.combate.Combate.AGUANTE;
            });
            m.options.keyUse.setDown(true);
        });
        for (int k = 161; k <= 172; k++)
            atTicks(t + k, "Defensa: el golpe al empezar la guardia", m -> server(m, sp -> {
                if (defensaHecho || !com.darkcraft.combate.Arma.enGuardia(sp)) return;
                defensaHecho = true;
                var e = com.darkcraft.combate.Combate.de(sp);
                double lleva = sp.level().getGameTime() - e.guardiaDesde;
                float quito = golpeDelJabali(sp, 6F);
                var j = (net.minecraft.world.entity.LivingEntity) sp.serverLevel().getEntity(jabaliDefensa.getId());
                log(String.format(java.util.Locale.ROOT, "  defensa: a %.0f ticks de la guardia, un golpe de 6 le quito %.2f; desviados %d; el jabali aturdido %s",
                        lleva, quito, com.darkcraft.combate.Defensa.desviados, j != null && com.darkcraft.combate.Postura.aturdido(j)));
                if (quito != 0F || com.darkcraft.combate.Defensa.desviados < 1 || j == null || !com.darkcraft.combate.Postura.aturdido(j))
                    mal[0]++;
            }));
        atTicks(t + 175, "captura: defensa desvio", m -> {
            log("  defensa: " + golpeEn(m));
            shot(m, "cliente_defensa06_desvio");
        });
        atTicks(t + 190, "Defensa: sin guardia", m -> {
            if (!defensaHecho) {
                log("  defensa: la guardia nueva no llego a empezar");
                mal[0]++;
            }
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            com.darkcraft.client.combate.Camara.poner(155F, 10F);
        });
        // el tambaleo, flojo y fuerte
        atTicks(t + 200, "Defensa: tambaleo", m -> server(m, sp -> {
            float quito = golpeDelJabali(sp, 3F);
            var e = com.darkcraft.combate.Combate.de(sp);
            log(String.format(java.util.Locale.ROOT, "  defensa: sin guardia, un golpe de 3 le quito %.2f; %s; tambaleos %d", quito, e.clip,
                    com.darkcraft.combate.Defensa.tambaleos));
            if (!"tambaleo".equals(e.clip)) mal[0]++;
        }));
        atTicks(t + 203, "captura: defensa tambaleo", m -> {
            log("  defensa: " + golpeEn(m));
            shot(m, "cliente_defensa07_tambaleo");
        });
        atTicks(t + 222, "Defensa: tambaleo fuerte", m -> server(m, sp -> {
            float quito = golpeDelJabali(sp, 9F);
            var e = com.darkcraft.combate.Combate.de(sp);
            log(String.format(java.util.Locale.ROOT, "  defensa: un golpe de 9 le quito %.2f; %s", quito, e.clip));
            if (!"tambaleo_fuerte".equals(e.clip)) mal[0]++;
        }));
        atTicks(t + 226, "captura: defensa tambaleo fuerte", m -> {
            log("  defensa: " + golpeEn(m));
            shot(m, "cliente_defensa08_tambaleo_fuerte");
        });
        atTicks(t + 260, "Defensa: fin", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            com.darkcraft.client.combate.Ajustes.distancia = 4.0;
            server(m, sp -> {
                if (jabaliDefensa != null) {
                    var j = sp.serverLevel().getEntity(jabaliDefensa.getId());
                    if (j != null) j.discard();
                }
                jabaliDefensa = null;
                sp.setHealth(sp.getMaxHealth());
                sp.setInvulnerable(true);
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY);
                log(String.format("  defensa: esquivados %d, parados %d, desviados %d, rotas %d, tambaleos %d",
                        com.darkcraft.combate.Defensa.esquivados, com.darkcraft.combate.Defensa.parados,
                        com.darkcraft.combate.Defensa.desviados, com.darkcraft.combate.Defensa.rotas, com.darkcraft.combate.Defensa.tambaleos));
            });
        });
        return t + 270;
    }

    /** El jabali de la prueba de las armas (con mucha vida; se quita al acabar). */
    private static net.minecraft.world.entity.Entity jabaliArmas;

    /** Un jabali viejo quieto con 200 de vida a {@code d} al este del sitio de la prueba. */
    private static void jabaliDeArmas(ServerPlayer sp, double d) {
        ServerLevel lvl = sp.serverLevel();
        if (jabaliArmas != null) {
            var viejo = lvl.getEntity(jabaliArmas.getId());
            if (viejo != null) viejo.discard();
        }
        com.darkcraft.fauna.Jabali j = com.darkcraft.fauna.Fauna.JABALI.get().create(lvl);
        j.ponerTipo(com.darkcraft.fauna.Jabali.VIEJO);
        j.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).setBaseValue(200.0);
        j.setHealth(200F);
        double jx = espadaX + d;
        int jy = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(jx),
                (int) Math.floor(espadaZ));
        j.moveTo(jx, jy, espadaZ, 90F, 0F);
        j.setYBodyRot(90F);
        j.setYHeadRot(90F);
        j.setNoAi(true);
        lvl.addFreshEntity(j);
        jabaliArmas = j;
    }

    /**
     * Las primeras armas (parte 13a5): la katana (en guardia, los tres ligeros contra un jabali —al tercero salta el sangrado— y el
     * fuerte) y la daga (en guardia y los tres ligeros: el veneno). Capturas {@code cliente_armas<NN>_<que>}.
     */
    private static int armas13a5(int t, int[] mal, boolean castillo) {
        atTicks(t, "Armas: la katana", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.options.hideGui = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 3.4;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            server(m, sp -> {
                alSitio(sp);
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.KATANA.get()));
                jabaliDeArmas(sp, 1.9);
                com.darkcraft.combate.Estados.SALTOS.clear();
            });
        });
        atTicks(t + 20, "Armas: la camara de tres cuartos", m -> com.darkcraft.client.combate.Camara.poner(155F, 10F));
        atTicks(t + 30, "captura: armas katana en guardia", m -> {
            log("  armas: en la mano " + BuiltInRegistries.ITEM.getKey(m.player.getMainHandItem().getItem()) + "; " + cuerpo(m));
            shot(m, "cliente_armas01_katana_guardia");
        });
        atTicks(t + 34, "Armas: katana ligero 1", m -> pulsa(1));
        atTicks(t + 39, "captura: armas katana ligero 1", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas02_katana_ligero1");
        });
        atTicks(t + 46, "Armas: katana ligero 2", m -> pulsa(1));
        atTicks(t + 58, "Armas: katana ligero 3", m -> pulsa(1));
        atTicks(t + 64, "captura: armas katana sangrado", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas03_katana_sangrado");
        });
        atTicks(t + 84, "Armas: lo de la katana", m -> server(m, sp -> {
            var j = jabaliArmas == null ? null : (net.minecraft.world.entity.LivingEntity) sp.serverLevel().getEntity(jabaliArmas.getId());
            int sangre = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.SANGRE, 0);
            log(String.format(java.util.Locale.ROOT, "  armas: katana: el jabali con %.1f de 200; el sangrado salto %d veces; lo ultimo: %s",
                    j == null ? -1F : j.getHealth(), sangre, com.darkcraft.combate.Combate.ultimo));
            if (sangre < 1 || j == null || j.getHealth() > 200F - 19F) mal[0]++;
            alSitio(sp);
        }));
        atTicks(t + 92, "Armas: katana fuerte", m -> pulsa(18));
        atTicks(t + 113, "captura: armas katana fuerte", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas04_katana_fuerte");
        });
        // la daga
        atTicks(t + 140, "Armas: la daga", m -> server(m, sp -> {
            alSitio(sp);
            sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                    new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.DAGA.get()));
            jabaliDeArmas(sp, 1.6);
        }));
        atTicks(t + 160, "captura: armas daga en guardia", m -> {
            log("  armas: en la mano " + BuiltInRegistries.ITEM.getKey(m.player.getMainHandItem().getItem()) + "; " + cuerpo(m));
            shot(m, "cliente_armas05_daga_guardia");
        });
        atTicks(t + 164, "Armas: daga ligero 1", m -> pulsa(1));
        atTicks(t + 168, "captura: armas daga ligero 1", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas06_daga_ligero1");
        });
        atTicks(t + 174, "Armas: daga ligero 2", m -> pulsa(1));
        atTicks(t + 184, "Armas: daga ligero 3", m -> pulsa(1));
        // (el tercero llega justo cuando acaba el segundo: tiene que seguir la cadena, no volver al primero)
        atTicks(t + 190, "Armas: la cadena de la daga", m -> {
            String g = golpeEn(m);
            log("  armas: daga, el tercero: " + g);
            if (!g.startsWith("daga_ligero_3")) mal[0]++;
        });
        atTicks(t + 205, "captura: armas daga veneno", m -> shot(m, "cliente_armas07_daga_veneno"));
        atTicks(t + 210, "Armas: lo de la daga", m -> server(m, sp -> {
            var j = jabaliArmas == null ? null : (net.minecraft.world.entity.LivingEntity) sp.serverLevel().getEntity(jabaliArmas.getId());
            int veneno = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.VENENO, 0);
            boolean activo = j != null && com.darkcraft.combate.Estados.activo(j, com.darkcraft.combate.Estados.Efecto.VENENO);
            log(String.format(java.util.Locale.ROOT, "  armas: daga: el jabali con %.1f de 200; el veneno salto %d veces (ahora %s); lo ultimo: %s",
                    j == null ? -1F : j.getHealth(), veneno, activo ? "envenenado" : "sin veneno", com.darkcraft.combate.Combate.ultimo));
            if (veneno < 1 || !activo) mal[0]++;
        }));
        atTicks(t + 220, "Armas: fin", m -> {
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            com.darkcraft.client.combate.Ajustes.distancia = 4.0;
            server(m, sp -> {
                if (jabaliArmas != null) {
                    var j = sp.serverLevel().getEntity(jabaliArmas.getId());
                    if (j != null) j.discard();
                }
                jabaliArmas = null;
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY);
            });
        });
        return t + 230;
    }

    /** Un golpe del jabali de las armas al jugador (lo que le quito). */
    private static float golpeDeArmas(ServerPlayer sp, float dano) {
        var j = jabaliArmas == null ? null : sp.serverLevel().getEntity(jabaliArmas.getId());
        if (!(j instanceof net.minecraft.world.entity.LivingEntity le)) return -1F;
        sp.invulnerableTime = 0;
        float antes = sp.getHealth();
        sp.hurt(sp.damageSources().mobAttack(le), dano);
        return antes - sp.getHealth();
    }

    /** La vida del jabali de las armas (-1 si no esta). */
    private static float vidaJabaliArmas(ServerPlayer sp) {
        var j = jabaliArmas == null ? null : sp.serverLevel().getEntity(jabaliArmas.getId());
        return j instanceof net.minecraft.world.entity.LivingEntity le ? le.getHealth() : -1F;
    }

    /**
     * Las armas a dos manos (parte 13a5b): el mandoble (en guardia, los tres ligeros contra un jabali —el primero cuesta mas
     * aguante y un golpe en medio no le tambalea—, la carga, el fuerte y andando con el en el hombro) y la lanza (en guardia, las
     * dos estocadas, el barrido, la carga y el fuerte). Capturas {@code cliente_armas<NN>_<que>} (de la 08).
     */
    private static int armas13a5b(int t, int[] mal, boolean castillo) {
        atTicks(t, "Armas: el mandoble", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.options.hideGui = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 3.6;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            server(m, sp -> {
                sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                alSitio(sp);
                sp.setInvulnerable(false);
                sp.setHealth(sp.getMaxHealth());
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.MANDOBLE.get()));
                jabaliDeArmas(sp, 2.6);
                com.darkcraft.combate.Defensa.tambaleos = 0;
            });
        });
        atTicks(t + 20, "Armas: la camara de tres cuartos", m -> com.darkcraft.client.combate.Camara.poner(150F, 12F));
        atTicks(t + 30, "captura: armas mandoble en guardia", m -> {
            log("  armas: en la mano " + BuiltInRegistries.ITEM.getKey(m.player.getMainHandItem().getItem()) + "; " + cuerpo(m));
            shot(m, "cliente_armas08_mandoble_guardia");
        });
        atTicks(t + 34, "Armas: mandoble ligero 1", m -> pulsa(1));
        atTicks(t + 37, "Armas: el aguante del mandoble", m -> {
            var e = com.darkcraft.combate.Combate.de(m.player);
            log(String.format(java.util.Locale.ROOT, "  armas: mandoble: %s; el aguante en el cliente %.1f (cuesta 19,2)", golpeEn(m),
                    e.aguante));
            if (e.aguante < 77F || e.aguante > 84F) mal[0]++;
            server(m, sp -> {
                float a = com.darkcraft.combate.Combate.de(sp).aguante;
                log(String.format(java.util.Locale.ROOT, "  armas: el aguante en el servidor %.1f", a));
                if (a < 77F || a > 84F) mal[0]++;
            });
        });
        // (un golpe en medio del primero: el mandoble no se tambalea mientras golpea)
        atTicks(t + 40, "Armas: un golpe al mandoble", m -> server(m, sp -> log(String.format(java.util.Locale.ROOT,
                "  armas: el jabali le quito %.2f golpeando con el mandoble", golpeDeArmas(sp, 3F)))));
        atTicks(t + 44, "captura: armas mandoble ligero 1", m -> {
            String g = golpeEn(m);
            log("  armas: " + g + "; tambaleos " + com.darkcraft.combate.Defensa.tambaleos);
            if (!g.startsWith("mandoble_ligero_1") || com.darkcraft.combate.Defensa.tambaleos != 0) mal[0]++;
            shot(m, "cliente_armas09_mandoble_ligero1");
        });
        atTicks(t + 56, "Armas: mandoble ligero 2", m -> pulsa(1));
        atTicks(t + 66, "captura: armas mandoble ligero 2", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas10_mandoble_ligero2");
        });
        atTicks(t + 79, "Armas: mandoble ligero 3", m -> pulsa(1));
        atTicks(t + 92, "captura: armas mandoble ligero 3", m -> {
            String g = golpeEn(m);
            log("  armas: " + g);
            if (!g.startsWith("mandoble_ligero_3")) mal[0]++;
            shot(m, "cliente_armas11_mandoble_ligero3");
        });
        atTicks(t + 120, "Armas: lo del mandoble", m -> server(m, sp -> {
            float v = vidaJabaliArmas(sp);
            log(String.format(java.util.Locale.ROOT, "  armas: mandoble: el jabali con %.1f de 200; lo ultimo: %s", v,
                    com.darkcraft.combate.Combate.ultimo));
            if (v < 0F || v > 200F - 20F) mal[0]++;
        }));
        atTicks(t + 124, "Armas: mandoble fuerte", m -> pulsa(22));
        atTicks(t + 136, "captura: armas mandoble carga", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas12_mandoble_carga");
        });
        atTicks(t + 152, "captura: armas mandoble fuerte", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas13_mandoble_fuerte");
        });
        // andando con el mandoble (en el hombro)
        atTicks(t + 185, "Armas: andar con el mandoble", m -> {
            server(m, sp -> {
                alSitio(sp);
                var j = jabaliArmas == null ? null : sp.serverLevel().getEntity(jabaliArmas.getId());
                if (j != null) j.discard();
                jabaliArmas = null;
            });
            com.darkcraft.client.combate.Camara.poner(120F, 10F);
            m.options.keyLeft.setDown(true);
        });
        atTicks(t + 204, "captura: armas mandoble andando", m -> {
            log("  armas: andando con el mandoble; " + cuerpo(m));
            shot(m, "cliente_armas14_mandoble_andando");
            m.options.keyLeft.setDown(false);
        });
        // la lanza
        int t2 = t + 215;
        atTicks(t2, "Armas: la lanza", m -> server(m, sp -> {
            alSitio(sp);
            sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                    new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.LANZA.get()));
            jabaliDeArmas(sp, 2.8);
        }));
        atTicks(t2 + 6, "Armas: la camara de la lanza", m -> com.darkcraft.client.combate.Camara.poner(150F, 12F));
        atTicks(t2 + 20, "captura: armas lanza en guardia", m -> {
            log("  armas: en la mano " + BuiltInRegistries.ITEM.getKey(m.player.getMainHandItem().getItem()) + "; " + cuerpo(m));
            shot(m, "cliente_armas15_lanza_guardia");
        });
        atTicks(t2 + 24, "Armas: lanza ligero 1", m -> pulsa(1));
        atTicks(t2 + 30, "captura: armas lanza estocada", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas16_lanza_estocada");
        });
        atTicks(t2 + 40, "Armas: lanza ligero 2", m -> pulsa(1));
        atTicks(t2 + 55, "Armas: lanza ligero 3", m -> pulsa(1));
        atTicks(t2 + 63, "captura: armas lanza barrido", m -> {
            String g = golpeEn(m);
            log("  armas: " + g);
            if (!g.startsWith("lanza_ligero_3")) mal[0]++;
            shot(m, "cliente_armas17_lanza_barrido");
        });
        atTicks(t2 + 84, "Armas: lanza fuerte", m -> pulsa(20));
        atTicks(t2 + 96, "captura: armas lanza carga", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas18_lanza_carga");
        });
        atTicks(t2 + 108, "captura: armas lanza fuerte", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas19_lanza_fuerte");
        });
        atTicks(t2 + 134, "Armas: lo de la lanza", m -> server(m, sp -> {
            float v = vidaJabaliArmas(sp);
            log(String.format(java.util.Locale.ROOT, "  armas: lanza: el jabali con %.1f de 200; lo ultimo: %s", v,
                    com.darkcraft.combate.Combate.ultimo));
            if (v < 0F || v > 200F - 12F) mal[0]++;
        }));
        atTicks(t2 + 140, "Armas: fin de las de dos manos", m -> {
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            com.darkcraft.client.combate.Ajustes.distancia = 4.0;
            server(m, sp -> {
                if (jabaliArmas != null) {
                    var j = sp.serverLevel().getEntity(jabaliArmas.getId());
                    if (j != null) j.discard();
                }
                jabaliArmas = null;
                sp.setInvulnerable(true);
                sp.setHealth(sp.getMaxHealth());
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY);
            });
        });
        return t2 + 150;
    }

    /** Si ya se dio el golpe del desvio con el escudo (la prueba lo intenta unos ticks). */
    private static boolean escudoHecho;

    /**
     * El hacha, la maza y el escudo (parte 13a5c): el hacha (en guardia, los tres ligeros y el fuerte contra un jabali), la maza
     * (cuatro ligeros: el aturdir tiene que saltar) y la espada con el escudo (llevandolo, en guardia con el escudo —un golpe de
     * delante no le quita nada—, el desvio con el escudo —el jabali aturdido— y un golpe de la espada con el escudo delante).
     * Capturas {@code cliente_armas<NN>_<que>} (de la 20).
     */
    private static int armas13a5c(int t, int[] mal, boolean castillo) {
        atTicks(t, "Armas: el hacha", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.options.hideGui = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 3.4;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            server(m, sp -> {
                alSitio(sp);
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.HACHA.get()));
                jabaliDeArmas(sp, 2.2);
                com.darkcraft.combate.Estados.SALTOS.clear();
            });
        });
        atTicks(t + 10, "Armas: la camara del hacha", m -> com.darkcraft.client.combate.Camara.poner(150F, 12F));
        atTicks(t + 24, "captura: armas hacha en guardia", m -> {
            log("  armas: en la mano " + BuiltInRegistries.ITEM.getKey(m.player.getMainHandItem().getItem()) + "; " + cuerpo(m));
            shot(m, "cliente_armas20_hacha_guardia");
        });
        atTicks(t + 28, "Armas: hacha ligero 1", m -> pulsa(1));
        atTicks(t + 34, "captura: armas hacha ligero 1", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas21_hacha_ligero1");
        });
        atTicks(t + 44, "Armas: hacha ligero 2", m -> pulsa(1));
        atTicks(t + 60, "Armas: hacha ligero 3", m -> pulsa(1));
        atTicks(t + 90, "Armas: hacha fuerte", m -> pulsa(20));
        atTicks(t + 113, "captura: armas hacha fuerte", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas22_hacha_fuerte");
        });
        atTicks(t + 140, "Armas: lo del hacha", m -> server(m, sp -> {
            float v = vidaJabaliArmas(sp);
            log(String.format(java.util.Locale.ROOT, "  armas: hacha: el jabali con %.1f de 200; lo ultimo: %s", v,
                    com.darkcraft.combate.Combate.ultimo));
            if (v < 0F || v > 200F - 16F) mal[0]++;
        }));
        // la maza: cuatro ligeros (el aturdir salta al cuarto)
        atTicks(t + 145, "Armas: la maza", m -> server(m, sp -> {
            alSitio(sp);
            sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                    new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.MAZA.get()));
            jabaliDeArmas(sp, 2.2);
        }));
        atTicks(t + 165, "Armas: maza ligero 1", m -> pulsa(1));
        atTicks(t + 171, "captura: armas maza ligero 1", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas23_maza_ligero1");
        });
        atTicks(t + 181, "Armas: maza ligero 2", m -> pulsa(1));
        atTicks(t + 197, "Armas: maza ligero 3", m -> pulsa(1));
        atTicks(t + 225, "Armas: maza otra vez", m -> pulsa(1));
        atTicks(t + 241, "Armas: maza y otra", m -> pulsa(1));
        atTicks(t + 233, "captura: armas maza aturde", m -> shot(m, "cliente_armas24_maza_aturde"));
        atTicks(t + 262, "Armas: lo de la maza", m -> server(m, sp -> {
            float v = vidaJabaliArmas(sp);
            int aturde = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.ATURDIR, 0);
            log(String.format(java.util.Locale.ROOT, "  armas: maza: el jabali con %.1f de 200; el aturdir salto %d veces; lo ultimo: %s",
                    v, aturde, com.darkcraft.combate.Combate.ultimo));
            if (aturde < 1 || v > 200F - 16F) mal[0]++;
        }));
        // la espada con el escudo
        atTicks(t + 267, "Armas: la espada y el escudo", m -> server(m, sp -> {
            sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
            alSitio(sp);
            sp.setInvulnerable(false);
            sp.setHealth(sp.getMaxHealth());
            sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                    new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
            sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND,
                    new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESCUDO.get()));
            jabaliDeArmas(sp, 2.4);
            com.darkcraft.combate.Combate.de(sp).aguante = com.darkcraft.combate.Combate.AGUANTE;
            com.darkcraft.combate.Defensa.parados = com.darkcraft.combate.Defensa.desviados = 0;
        }));
        atTicks(t + 274, "Armas: la camara del escudo", m -> com.darkcraft.client.combate.Camara.poner(135F, 12F));
        atTicks(t + 287, "captura: armas escudo llevandolo", m -> {
            log("  armas: con el escudo; " + cuerpo(m));
            shot(m, "cliente_armas25_escudo_llevar");
        });
        // (fijado al jabali: en guardia el jugador mira hacia donde mira la camara, y la camara esta de lado)
        atTicks(t + 292, "Armas: fijar y en guardia con el escudo", m -> {
            var j = jabaliArmas == null ? null : m.level.getEntity(jabaliArmas.getId());
            if (j instanceof net.minecraft.world.entity.LivingEntity le) com.darkcraft.client.combate.Fijar.fijar(le);
            m.options.keyUse.setDown(true);
        });
        atTicks(t + 306, "Armas: un golpe al escudo", m -> server(m, sp -> {
            boolean conEscudo = sp.isUsingItem() && sp.getUseItem().getItem() instanceof com.darkcraft.combate.Escudo;
            float quito = golpeDeArmas(sp, 6F);
            log(String.format(java.util.Locale.ROOT, "  armas: en guardia con el escudo %s; un golpe de 6 le quito %.2f; parados %d; %s",
                    conEscudo, quito, com.darkcraft.combate.Defensa.parados, com.darkcraft.combate.Combate.de(sp).clip));
            if (!conEscudo || quito > 0.01F || com.darkcraft.combate.Defensa.parados < 1) mal[0]++;
        }));
        atTicks(t + 308, "captura: armas escudo parado", m -> shot(m, "cliente_armas26_escudo_parado"));
        atTicks(t + 318, "captura: armas escudo en guardia", m -> {
            log("  armas: en guardia con el escudo; " + cuerpo(m));
            shot(m, "cliente_armas27_escudo_guardia");
        });
        atTicks(t + 322, "Armas: suelta el escudo", m -> m.options.keyUse.setDown(false));
        // el desvio con el escudo: una guardia nueva y el golpe enseguida
        atTicks(t + 342, "Armas: otra guardia con el escudo", m -> {
            escudoHecho = false;
            server(m, sp -> {
                sp.setHealth(sp.getMaxHealth());
                alSitio(sp);
            });
            var j = jabaliArmas == null ? null : m.level.getEntity(jabaliArmas.getId());
            if (j instanceof net.minecraft.world.entity.LivingEntity le) com.darkcraft.client.combate.Fijar.fijar(le);
            m.options.keyUse.setDown(true);
        });
        for (int k = 343; k <= 354; k++)
            atTicks(t + k, "Armas: el golpe al empezar la guardia del escudo", m -> server(m, sp -> {
                if (escudoHecho || !com.darkcraft.combate.Arma.enGuardia(sp)) return;
                escudoHecho = true;
                float quito = golpeDeArmas(sp, 6F);
                var j = jabaliArmas == null ? null : (net.minecraft.world.entity.LivingEntity) sp.serverLevel().getEntity(jabaliArmas.getId());
                log(String.format(java.util.Locale.ROOT, "  armas: el desvio con el escudo: le quito %.2f; desviados %d; %s; el jabali aturdido %s",
                        quito, com.darkcraft.combate.Defensa.desviados, com.darkcraft.combate.Combate.de(sp).clip,
                        j != null && com.darkcraft.combate.Postura.aturdido(j)));
                if (quito != 0F || com.darkcraft.combate.Defensa.desviados < 1 || j == null || !com.darkcraft.combate.Postura.aturdido(j))
                    mal[0]++;
            }));
        atTicks(t + 356, "captura: armas escudo desvio", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas28_escudo_desvio");
        });
        atTicks(t + 364, "Armas: suelta el escudo otra vez", m -> {
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
        });
        // un golpe de la espada con el escudo delante
        atTicks(t + 382, "Armas: espada con escudo", m -> pulsa(1));
        atTicks(t + 388, "captura: armas escudo y espada", m -> {
            log("  armas: " + golpeEn(m));
            shot(m, "cliente_armas29_escudo_golpe");
        });
        atTicks(t + 407, "Armas: fin del hacha, la maza y el escudo", m -> {
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            com.darkcraft.client.combate.Ajustes.distancia = 4.0;
            server(m, sp -> {
                if (jabaliArmas != null) {
                    var j = sp.serverLevel().getEntity(jabaliArmas.getId());
                    if (j != null) j.discard();
                }
                jabaliArmas = null;
                sp.setInvulnerable(true);
                sp.setHealth(sp.getMaxHealth());
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY);
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
            });
        });
        return t + 417;
    }

    /** Lo que hace el jugador ahora en el combate (para el informe). */
    private static String golpeEn(Minecraft m) {
        var e = com.darkcraft.combate.Combate.de(m.player);
        var c = com.darkcraft.combate.Combate.clipActual(m.player, e);
        return c == null ? "sin golpe" : String.format(java.util.Locale.ROOT, "%s a %.2f s, paso %d, carga %.2f, mira a %.0f", c.nombre,
                com.darkcraft.combate.Combate.tiempo(m.player, e, 0F), e.paso, e.carga, net.minecraft.util.Mth.wrapDegrees(m.player.getYRot()));
    }

    /** El jabali de la prueba de fijar (se quita al acabar). */
    private static net.minecraft.world.entity.Entity jabaliCombate;
    /** Donde estaba el jugador al empezar a andar (para ver hacia donde fue). */
    private static net.minecraft.world.phys.Vec3 desdeCombate;

    // ------------------------------------------------------------------ los enemigos (parte 13b)

    private static final java.util.List<com.darkcraft.enemigos.SoldadoHueco> HUECOS = new java.util.ArrayList<>();

    /** El soldado hueco del cliente con el mismo numero que el del servidor (o null). */
    private static com.darkcraft.enemigos.SoldadoHueco huecoCliente(Minecraft m, int k) {
        if (m.level == null || k >= HUECOS.size()) return null;
        return m.level.getEntity(HUECOS.get(k).getId()) instanceof com.darkcraft.enemigos.SoldadoHueco h ? h : null;
    }

    /**
     * El soldado hueco (parte 13b1): cuatro soldados (la espada y el escudo con el capacete, la lanza y el escudo con el yelmo de
     * nasal, el hacha con el capacete y la maza y el escudo con el nasal) en el patio de armas del castillo ({@code castillo}; si
     * no, delante de donde este el jugador), quietos (de frente, de lado, de espaldas y la cara de cerca; de noche, los ojos), uno
     * que anda (la ronda), otro que se pone alerta (el respingo y la guardia) y otro que muere (cae y se deshace en ceniza: tiene
     * que irse del mundo). Capturas {@code cliente_hueco<NN>_<que>}; la linea "enemigos 13b1: ..." dice lo que fallo.
     */
    private static int enemigos13b(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        atTicks(t, "Enemigos: preparar", m -> {
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                if (castillo) {
                    o[0] = 10730.5;
                    o[1] = 298;
                    o[2] = -4214.5;
                } else {
                    o[0] = Math.floor(sp.getX()) + 0.5;
                    o[1] = -999;
                    o[2] = Math.floor(sp.getZ()) + 0.5;
                }
                for (var h : HUECOS) if (lvl.getEntity(h.getId()) != null) h.discard();
                HUECOS.clear();
                // (primero el jugador, para que se cargue lo de alrededor; los soldados, cuando ya esta)
                sp.teleportTo(lvl, o[0] - 1.5, castillo ? o[1] + 0.1 : sp.getY(), o[2], -90F, 8F);
            });
        });
        t += castillo ? 600 : 60;
        atTicks(t, "Enemigos: los soldados", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            // cuatro soldados en fila, mirando al oeste (al jugador)
            for (int k = 0; k < 4; k++) {
                var h = com.darkcraft.enemigos.Enemigos.SOLDADO_HUECO.get().create(lvl);
                double x = o[0] + 4.0, z = o[2] - 2.55 + 1.7 * k;
                double y = o[1] > -900 ? o[1] : lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                        (int) Math.floor(x), (int) Math.floor(z));
                h.moveTo(x, y, z, 90F, 0F);
                h.setYBodyRot(90F);
                h.setYHeadRot(90F);
                h.setNoAi(true);
                lvl.addFreshEntity(h);
                h.preparar(k);
                HUECOS.add(h);
            }
            sp.teleportTo(lvl, o[0] - 1.5, HUECOS.get(0).getY() + 0.1, o[2], -90F, 8F);
            log("  enemigos: cuatro soldados huecos en " + (int) o[0] + "," + (int) HUECOS.get(0).getY() + "," + (int) o[2]);
        }));
        t += 40;
        // el grupo
        atTicks(t, "captura: hueco grupo", m -> {
            StringBuilder sb = new StringBuilder("  enemigos: ");
            for (int k = 0; k < 4; k++) {
                var h = huecoCliente(m, k);
                if (h == null) {
                    sb.append("[").append(k).append(": no esta en el cliente] ");
                    mal[0]++;
                    continue;
                }
                sb.append("[").append(k).append(": ").append(h.variante()).append(" ").append(h.casco()).append(", ")
                        .append(BuiltInRegistries.ITEM.getKey(h.getMainHandItem().getItem()).getPath()).append(" y ")
                        .append(h.getOffhandItem().isEmpty() ? "nada" : BuiltInRegistries.ITEM.getKey(h.getOffhandItem().getItem()).getPath())
                        .append("; ").append(com.darkcraft.client.enemigos.AnimadorHueco.de(h).resumen).append("] ");
                if (h.variante() != k) mal[0]++;
            }
            log(sb.toString());
            shot(m, "cliente_hueco01_grupo");
        });
        // de cerca: el de la espada de frente, de lado, de espaldas y la cara
        double[][] vistas = {{2.3, 0.0, 0.0, -90F, 10F}, {0.0, -2.4, 4.0, 0F, 8F}, {0.0, 2.4, 4.0, 90F, 8F}, {1.15, 0.0, 1.15, -90F, -9F}};
        String[] nombres = {"cliente_hueco02_frente", "cliente_hueco03_lado", "cliente_hueco04_espalda", "cliente_hueco05_cara"};
        for (int k = 0; k < 4; k++) {
            final int kk = k;
            atTicks(t + 10 + k * 20, "Enemigos: " + nombres[k], m -> server(m, sp -> {
                var h = HUECOS.get(0);
                double[] v = vistas[kk];
                // (delante del soldado: al oeste; de lado: al norte; de espaldas: al este)
                double x = kk == 0 ? h.getX() - v[0] : kk == 3 ? h.getX() - v[0] : kk == 1 ? h.getX() + 0.2 : h.getX() + 2.4;
                double z = kk == 1 ? h.getZ() - 2.4 : kk == 2 ? h.getZ() : h.getZ();
                double y = kk == 3 ? h.getY() + 1.6 - 1.62 : h.getY() + (kk == 0 ? 0.45 : 0.4);
                sp.teleportTo(sp.serverLevel(), x, y, z, (float) v[3], (float) v[4]);
                sp.setYHeadRot((float) v[3]);
            }));
            atTicks(t + 22 + k * 20, "captura: " + nombres[k], m -> shot(m, nombres[kk]));
        }
        t += 100;
        // de noche: los ojos
        atTicks(t, "Enemigos: de noche", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(18000);
            var h = HUECOS.get(1);
            sp.teleportTo(sp.serverLevel(), h.getX() - 3.2, h.getY() + 0.2, h.getZ() + 0.4, -90F, 2F);
        }));
        // (el cliente recibe la hora cada 20 ticks)
        atTicks(t + 32, "captura: hueco noche", m -> {
            log("  enemigos: de noche, la hora en el cliente " + (m.level == null ? -1 : m.level.getDayTime() % 24000));
            shot(m, "cliente_hueco06_noche");
        });
        atTicks(t + 36, "Enemigos: de dia otra vez", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(6000);
            // (el que va a andar, con su IA unos ticks antes: si no, no esta en el suelo y no hace el camino)
            HUECOS.get(3).setNoAi(false);
        }));
        t += 60;
        // uno que anda (la ronda): el de la maza, hacia el oeste y vuelta
        atTicks(t, "Enemigos: andar", m -> server(m, sp -> {
            var h = HUECOS.get(3);
            boolean camino = h.getNavigation().moveTo(h.getX() - 7.0, h.getY(), h.getZ() + 3.0, com.darkcraft.enemigos.SoldadoHueco.ANDAR);
            log("  enemigos: el de la maza, en el suelo " + h.onGround() + ", el camino " + camino);
            sp.teleportTo(sp.serverLevel(), h.getX() - 3.0, h.getY() + 0.3, h.getZ() + 5.0, -150F, 6F);
        }));
        atTicks(t + 40, "captura: hueco andar", m -> {
            var h = huecoCliente(m, 3);
            String r = h == null ? "no esta" : com.darkcraft.client.enemigos.AnimadorHueco.de(h).resumen;
            log("  enemigos: andando: " + r);
            if (h == null || !r.contains("andar 0.") && !r.contains("andar 1.")) mal[0]++;
            if (h != null && com.darkcraft.client.enemigos.AnimadorHueco.de(h).resumen.contains("andar 0.00")) mal[0]++;
            shot(m, "cliente_hueco07_andar");
        });
        atTicks(t + 52, "captura: hueco andar 2", m -> shot(m, "cliente_hueco08_andar2"));
        t += 70;
        // uno que se pone alerta (el de la lanza)
        atTicks(t, "Enemigos: alerta", m -> server(m, sp -> {
            var h = HUECOS.get(1);
            sp.teleportTo(sp.serverLevel(), h.getX() - 3.4, h.getY() + 0.3, h.getZ() - 1.2, -70F, 6F);
            h.alertar();
        }));
        atTicks(t + 8, "captura: hueco alerta", m -> shot(m, "cliente_hueco09_alerta"));
        atTicks(t + 30, "captura: hueco guardia", m -> {
            var h = huecoCliente(m, 1);
            boolean ok = h != null && h.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA && "alerta".equals(h.accion());
            log("  enemigos: alerta en el cliente " + ok + (h == null ? "" : "; " + com.darkcraft.client.enemigos.AnimadorHueco.de(h).resumen));
            if (!ok) mal[0]++;
            shot(m, "cliente_hueco10_guardia");
        });
        t += 40;
        // uno que muere (el del hacha): cae, se deshace en ceniza y se va
        atTicks(t, "Enemigos: muerte", m -> server(m, sp -> {
            var h = HUECOS.get(2);
            sp.teleportTo(sp.serverLevel(), h.getX() - 2.2, h.getY() + 0.6, h.getZ() - 2.6, -45F, 22F);
            h.hurt(sp.damageSources().playerAttack(sp), 100F);
            log("  enemigos: el del hacha, muerto " + h.isDeadOrDying());
        }));
        atTicks(t + 16, "captura: hueco cae", m -> shot(m, "cliente_hueco11_cae"));
        atTicks(t + 36, "captura: hueco tendido", m -> shot(m, "cliente_hueco12_tendido"));
        atTicks(t + 52, "captura: hueco ceniza", m -> {
            var h = huecoCliente(m, 2);
            log("  enemigos: deshaciendose: " + (h == null ? "ya no esta" : com.darkcraft.client.enemigos.AnimadorHueco.de(h).resumen
                    + String.format(java.util.Locale.ROOT, ", ceniza %.2f", com.darkcraft.client.enemigos.DibujoHueco.ceniza(h, 0F))));
            shot(m, "cliente_hueco13_ceniza");
        });
        atTicks(t + 64, "captura: hueco ceniza 2", m -> shot(m, "cliente_hueco14_ceniza2"));
        atTicks(t + 100, "Enemigos: se ha ido", m -> server(m, sp -> {
            var h = HUECOS.get(2);
            boolean fuera = sp.serverLevel().getEntity(h.getId()) == null;
            log("  enemigos: el muerto ya no esta en el mundo: " + fuera);
            if (!fuera) mal[0]++;
        }));
        t += 110;
        atTicks(t, "Enemigos: fin", m -> {
            log("enemigos 13b1: mal " + mal[0]);
            server(m, sp -> {
                for (var h : HUECOS) if (sp.serverLevel().getEntity(h.getId()) != null) h.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
            });
        });
        return t + 10;
    }

    /** Para la prueba del caballero acorazado: los caballeros que se ponen (en el servidor). */
    private static final java.util.List<com.darkcraft.enemigos.CaballeroAcorazado> CABALLEROS = new java.util.ArrayList<>();

    private static com.darkcraft.enemigos.CaballeroAcorazado caballeroCliente(Minecraft m, int k) {
        if (m.level == null || k >= CABALLEROS.size()) return null;
        return m.level.getEntity(CABALLEROS.get(k).getId()) instanceof com.darkcraft.enemigos.CaballeroAcorazado c ? c : null;
    }

    private static String resumenCaballero(Minecraft m, int k) {
        var c = caballeroCliente(m, k);
        return c == null ? "no esta en el cliente" : com.darkcraft.client.enemigos.AnimadorHueco.de(c).resumen;
    }

    /** Un numero del resumen del animador, el que va despues de lo que se dice ("correr ": su peso). */
    private static float valorResumen(String resumen, String clave) {
        int i = resumen.indexOf(clave);
        if (i < 0) return Float.NaN;
        try {
            return Float.parseFloat(resumen.substring(i + clave.length()).split("[ /(]")[0]);
        } catch (RuntimeException e) {
            return Float.NaN;
        }
    }

    /** Lo que se ha ido la capa hacia atras abajo del todo (grados), del resumen del animador ("capa a/b/c/d"). */
    private static float capaAbajo(String resumen) {
        int i = resumen.indexOf(" capa ");
        if (i < 0) return Float.NaN;
        String[] p = resumen.substring(i + 6).split(" ")[0].split("/");
        try {
            return Float.parseFloat(p[3]);
        } catch (RuntimeException e) {
            return Float.NaN;
        }
    }

    /**
     * El caballero acorazado (parte 13c1): cuatro caballeros (el mandoble con el almete y la capa, la espada y el escudo con la
     * celada de cimera, la maza y el escudo con la celada y la capa, y un capitan con el mandoble: el almete con su penacho, la
     * capa con el arbol aureo y los filos dorados) en el patio de armas del castillo ({@code castillo}; si no, delante de donde
     * este el jugador), quietos (de frente, de lado, de espaldas —la capa—, la cara de cerca, el capitan de frente y de espaldas; de
     * noche, los ojos), uno que anda (la ronda: la capa se mece), otro que corre (la capa se va hacia atras), las alertas (con el
     * mandoble: del hombro a la guardia a dos manos; con el escudo) y otro que muere (cae y se deshace en ceniza: tiene que irse del
     * mundo). Y en el servidor: que salgan las tres cosas y algun capitan, la vida del capitan y su nombre.
     * Capturas {@code cliente_caballero<NN>_<que>}; la linea "caballero 13c1: ..." dice lo que fallo.
     */
    private static int caballero13c1(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        atTicks(t, "Caballeros: preparar", m -> {
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                if (castillo) {
                    o[0] = 10730.5;
                    o[1] = 298;
                    o[2] = -4214.5;
                } else {
                    o[0] = Math.floor(sp.getX()) + 0.5;
                    o[1] = -999;
                    o[2] = Math.floor(sp.getZ()) + 0.5;
                }
                for (var c : CABALLEROS) if (lvl.getEntity(c.getId()) != null) c.discard();
                CABALLEROS.clear();
                sp.teleportTo(lvl, o[0] - 1.5, castillo ? o[1] + 0.1 : sp.getY(), o[2], -90F, 8F);
            });
        });
        t += castillo ? 600 : 60;
        atTicks(t, "Caballeros: en el servidor", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            // como salen en el mundo: las tres cosas y algun capitan (de 60)
            int[] cuantos = new int[3];
            int capitanes = 0;
            String nombre = "-";
            float vida = 0F;
            for (int k = 0; k < 60; k++) {
                var c = com.darkcraft.enemigos.Enemigos.CABALLERO_ACORAZADO.get().create(lvl);
                c.moveTo(o[0], 400, o[2], 0F, 0F);
                c.finalizeSpawn(lvl, lvl.getCurrentDifficultyAt(c.blockPosition()), net.minecraft.world.entity.MobSpawnType.SPAWN_EGG,
                        null, null);
                cuantos[c.variante()]++;
                if (c.capitan()) {
                    capitanes++;
                    nombre = c.getName().getString();
                    vida = c.getMaxHealth();
                }
                c.discard();
            }
            var cap = com.darkcraft.enemigos.Enemigos.CABALLERO_ACORAZADO.get().create(lvl);
            cap.ponerCapitan(true);
            boolean bien = cap.getMaxHealth() == (float) com.darkcraft.enemigos.CaballeroAcorazado.VIDA_CAPITAN
                    && cap.getHealth() == cap.getMaxHealth() && cuantos[0] > 0 && cuantos[1] > 0 && cuantos[2] > 0;
            log("  caballeros: de 60, mandoble " + cuantos[0] + ", espada y escudo " + cuantos[1] + ", maza y escudo " + cuantos[2]
                    + "; capitanes " + capitanes + (capitanes > 0 ? " (\"" + nombre + "\", vida " + vida + ")" : "") + "; el capitan a mano: vida "
                    + cap.getHealth() + "/" + cap.getMaxHealth() + ", \"" + cap.getName().getString() + "\", armadura "
                    + cap.getArmorValue() + (bien ? "" : "  MAL"));
            if (!bien) mal[0]++;
            cap.discard();
        }));
        t += 10;
        atTicks(t, "Caballeros: los caballeros", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            // cuatro caballeros en fila, mirando al oeste (al jugador)
            int[][] cosas = {{com.darkcraft.enemigos.CaballeroAcorazado.MANDOBLE, 0}, {com.darkcraft.enemigos.CaballeroAcorazado.ESPADA_ESCUDO, 0},
                    {com.darkcraft.enemigos.CaballeroAcorazado.MAZA_ESCUDO, 0}, {com.darkcraft.enemigos.CaballeroAcorazado.MANDOBLE, 1}};
            for (int k = 0; k < 4; k++) {
                var c = com.darkcraft.enemigos.Enemigos.CABALLERO_ACORAZADO.get().create(lvl);
                double x = o[0] + 4.0, z = o[2] - 2.7 + 1.8 * k;
                double y = o[1] > -900 ? o[1] : lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                        (int) Math.floor(x), (int) Math.floor(z));
                c.moveTo(x, y, z, 90F, 0F);
                c.setYBodyRot(90F);
                c.setYHeadRot(90F);
                c.setNoAi(true);
                lvl.addFreshEntity(c);
                c.preparar(cosas[k][0], cosas[k][1] == 1);
                CABALLEROS.add(c);
            }
            sp.teleportTo(lvl, o[0] - 1.8, CABALLEROS.get(0).getY() + 0.1, o[2], -90F, 8F);
            log("  caballeros: cuatro caballeros acorazados en " + (int) o[0] + "," + (int) CABALLEROS.get(0).getY() + "," + (int) o[2]);
        }));
        t += 40;
        atTicks(t, "captura: caballero grupo", m -> {
            StringBuilder sb = new StringBuilder("  caballeros: ");
            String[] cascos = {"almete", "cimera", "cimera", "almete"};
            for (int k = 0; k < 4; k++) {
                var c = caballeroCliente(m, k);
                if (c == null) {
                    sb.append("[").append(k).append(": no esta en el cliente] ");
                    mal[0]++;
                    continue;
                }
                sb.append("[").append(k).append(": ").append(c.variante()).append(c.capitan() ? " capitan" : "").append(" ")
                        .append(c.casco()).append(c.lleva("capa") ? " con capa" : "").append(c.lleva("penacho") ? " y penacho" : "")
                        .append(", ").append(BuiltInRegistries.ITEM.getKey(c.getMainHandItem().getItem()).getPath()).append(" y ")
                        .append(c.getOffhandItem().isEmpty() ? "nada" : BuiltInRegistries.ITEM.getKey(c.getOffhandItem().getItem()).getPath())
                        .append(", ").append(c.textura()).append("; ").append(resumenCaballero(m, k)).append("] ");
                if (!c.casco().equals(cascos[k]) || c.capitan() != (k == 3) || c.lleva("capa") == (k == 1)) mal[0]++;
            }
            log(sb.toString());
            shot(m, "cliente_caballero01_grupo");
        });
        // de cerca: el del mandoble de frente, de lado, de espaldas (la capa) y la cara; el capitan de frente y de espaldas
        String[] nombres = {"cliente_caballero02_frente", "cliente_caballero03_lado", "cliente_caballero04_espalda",
                "cliente_caballero05_cara", "cliente_caballero06_capitan", "cliente_caballero07_capitan_espalda"};
        for (int k = 0; k < 6; k++) {
            final int kk = k;
            atTicks(t + 10 + k * 20, "Caballeros: " + nombres[k], m -> server(m, sp -> {
                // (la cara, la del de la espada y el escudo: con el mandoble al hombro, el puno tapa la cara)
                var c = CABALLEROS.get(kk >= 4 ? 3 : kk == 3 ? 1 : 0);
                double x, y, z;
                float yaw, pitch;
                switch (kk) {
                    case 0 -> { x = c.getX() - 2.5; y = c.getY() + 0.45; z = c.getZ(); yaw = -90F; pitch = 10F; }
                    case 4 -> { x = c.getX() - 2.4; y = c.getY() + 0.45; z = c.getZ() + 0.8; yaw = -108F; pitch = 10F; }
                    case 1 -> { x = c.getX() + 0.2; y = c.getY() + 0.4; z = c.getZ() - 2.6; yaw = 0F; pitch = 8F; }
                    case 3 -> { x = c.getX() - 1.25; y = c.getY() + 0.1; z = c.getZ() + 0.15; yaw = -97F; pitch = -6F; }
                    default -> { x = c.getX() + 2.6; y = c.getY() + 0.45; z = c.getZ(); yaw = 90F; pitch = 10F; }
                }
                sp.teleportTo(sp.serverLevel(), x, y, z, yaw, pitch);
                sp.setYHeadRot(yaw);
            }));
            atTicks(t + 22 + k * 20, "captura: " + nombres[k], m -> {
                if (kk == 2) log("  caballeros: la capa quieta: " + resumenCaballero(m, 0));
                shot(m, nombres[kk]);
            });
        }
        t += 140;
        // de noche: los ojos (detras de la vista del yelmo)
        atTicks(t, "Caballeros: de noche", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(18000);
            var c = CABALLEROS.get(1);
            sp.teleportTo(sp.serverLevel(), c.getX() - 3.0, c.getY() + 0.25, c.getZ() + 0.3, -90F, 2F);
        }));
        atTicks(t + 32, "captura: caballero noche", m -> shot(m, "cliente_caballero08_noche"));
        atTicks(t + 36, "Caballeros: de dia otra vez", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(6000);
            // (los que van a andar y a correr, con su IA unos ticks antes: si no, no estan en el suelo y no hacen el camino)
            CABALLEROS.get(1).setNoAi(false);
            CABALLEROS.get(2).setNoAi(false);
        }));
        t += 60;
        // uno que anda (la ronda): el de la maza, con su capa, hacia el oeste
        atTicks(t, "Caballeros: andar", m -> server(m, sp -> {
            var c = CABALLEROS.get(2);
            boolean camino = c.getNavigation().moveTo(c.getX() - 7.0, c.getY(), c.getZ() + 2.0, com.darkcraft.enemigos.CaballeroAcorazado.ANDAR_K);
            log("  caballeros: el de la maza, en el suelo " + c.onGround() + ", el camino " + camino);
            sp.teleportTo(sp.serverLevel(), c.getX() - 1.0, c.getY() + 0.5, c.getZ() + 4.2, -165F, 8F);
        }));
        atTicks(t + 40, "captura: caballero andar", m -> {
            String r = resumenCaballero(m, 2);
            log("  caballeros: andando: " + r);
            if (!(valorResumen(r, "andar ") > 0.2F)) mal[0]++;
            shot(m, "cliente_caballero09_andar");
        });
        atTicks(t + 50, "Caballeros: andar, de espaldas", m -> server(m, sp -> {
            var c = CABALLEROS.get(2);
            sp.teleportTo(sp.serverLevel(), c.getX() + 3.2, c.getY() + 0.6, c.getZ() + 0.6, 100F, 10F);
        }));
        atTicks(t + 58, "captura: caballero andar 2", m -> shot(m, "cliente_caballero10_andar_capa"));
        t += 75;
        // otro que corre (el de la espada y el escudo): la capa... no lleva; el de la maza otra vez, corriendo, de lado
        atTicks(t, "Caballeros: correr", m -> server(m, sp -> {
            var c = CABALLEROS.get(2);
            boolean camino = c.getNavigation().moveTo(c.getX() + 9.0, c.getY(), c.getZ() - 1.0, com.darkcraft.enemigos.CaballeroAcorazado.CORRER_K);
            log("  caballeros: el de la maza corre, el camino " + camino);
            sp.teleportTo(sp.serverLevel(), c.getX() + 5.0, c.getY() + 0.6, c.getZ() + 4.6, 160F, 8F);
        }));
        final float[] capaCorriendo = {Float.NaN};
        atTicks(t + 34, "captura: caballero correr", m -> {
            String r = resumenCaballero(m, 2);
            capaCorriendo[0] = capaAbajo(r);
            log("  caballeros: corriendo: " + r);
            if (!(valorResumen(r, "correr ") > 0.2F)) mal[0]++;
            shot(m, "cliente_caballero11_correr");
        });
        atTicks(t + 42, "captura: caballero correr 2", m -> shot(m, "cliente_caballero12_correr2"));
        atTicks(t + 60, "Caballeros: la capa al correr", m -> {
            log("  caballeros: la capa al correr, abajo " + capaCorriendo[0] + " grados");
            if (!(capaCorriendo[0] > 12F)) mal[0]++;
        });
        t += 70;
        // las alertas: el del mandoble (del hombro a la guardia a dos manos) y el de la espada y el escudo
        atTicks(t, "Caballeros: alerta con el mandoble", m -> server(m, sp -> {
            var c = CABALLEROS.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() - 3.2, c.getY() + 0.35, c.getZ() - 1.6, -62F, 6F);
            c.alertar();
        }));
        atTicks(t + 9, "captura: caballero alerta", m -> {
            String r = resumenCaballero(m, 0);
            log("  caballeros: alerta con el mandoble: " + r);
            if (!r.contains("dos_alerta")) mal[0]++;
            shot(m, "cliente_caballero13_alerta_mandoble");
        });
        atTicks(t + 32, "captura: caballero guardia", m -> {
            var c = caballeroCliente(m, 0);
            String r = resumenCaballero(m, 0);
            boolean ok = c != null && c.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA && "alerta".equals(c.accion())
                    && "dos_alerta".equals(c.clipDe("alerta"));
            log("  caballeros: en guardia con el mandoble " + ok + "; " + r);
            if (!ok) mal[0]++;
            shot(m, "cliente_caballero14_guardia_mandoble");
        });
        atTicks(t + 40, "Caballeros: alerta con el escudo", m -> server(m, sp -> {
            var c = CABALLEROS.get(1);
            c.setNoAi(true);
            c.getNavigation().stop();
            sp.teleportTo(sp.serverLevel(), c.getX() - 3.2, c.getY() + 0.35, c.getZ() + 1.2, -110F, 6F);
            c.alertar();
        }));
        atTicks(t + 72, "captura: caballero guardia escudo", m -> {
            String r = resumenCaballero(m, 1);
            log("  caballeros: alerta con el escudo; " + r);
            shot(m, "cliente_caballero15_guardia_escudo");
        });
        t += 80;
        // uno que muere (el capitan): cae, se deshace en ceniza y se va
        atTicks(t, "Caballeros: muerte", m -> server(m, sp -> {
            var c = CABALLEROS.get(3);
            sp.teleportTo(sp.serverLevel(), c.getX() - 2.4, c.getY() + 0.7, c.getZ() - 2.6, -45F, 22F);
            c.hurt(sp.damageSources().playerAttack(sp), 500F);
            log("  caballeros: el capitan, muerto " + c.isDeadOrDying());
        }));
        atTicks(t + 16, "captura: caballero cae", m -> shot(m, "cliente_caballero16_cae"));
        atTicks(t + 36, "captura: caballero tendido", m -> shot(m, "cliente_caballero17_tendido"));
        atTicks(t + 52, "captura: caballero ceniza", m -> {
            var c = caballeroCliente(m, 3);
            log("  caballeros: deshaciendose: " + (c == null ? "ya no esta" : resumenCaballero(m, 3)
                    + String.format(java.util.Locale.ROOT, ", ceniza %.2f", com.darkcraft.client.enemigos.DibujoHueco.ceniza(c, 0F))));
            shot(m, "cliente_caballero18_ceniza");
        });
        atTicks(t + 100, "Caballeros: se ha ido", m -> server(m, sp -> {
            var c = CABALLEROS.get(3);
            boolean fuera = sp.serverLevel().getEntity(c.getId()) == null;
            log("  caballeros: el muerto ya no esta en el mundo: " + fuera);
            if (!fuera) mal[0]++;
        }));
        t += 110;
        atTicks(t, "Caballeros: fin", m -> {
            log("caballero 13c1: mal " + mal[0]);
            server(m, sp -> {
                for (var c : CABALLEROS) if (sp.serverLevel().getEntity(c.getId()) != null) c.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
            });
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ los tiradores huecos (parte 13e1)

    private static final java.util.List<com.darkcraft.enemigos.TiradorHueco> TIRADORES = new java.util.ArrayList<>();

    private static com.darkcraft.enemigos.TiradorHueco tiradorCliente(Minecraft m, int k) {
        if (m.level == null || k >= TIRADORES.size()) return null;
        return m.level.getEntity(TIRADORES.get(k).getId()) instanceof com.darkcraft.enemigos.TiradorHueco c ? c : null;
    }

    private static String resumenTirador(Minecraft m, int k) {
        var c = tiradorCliente(m, k);
        return c == null ? "no esta en el cliente" : com.darkcraft.client.enemigos.AnimadorHueco.de(c).resumen;
    }

    /** La propiedad "darkcraft:armada" de la ballesta de un ballestero en el cliente (lo que elige su dibujo; -1: no la tiene). */
    private static float armadaCliente(Minecraft m, int k) {
        var c = tiradorCliente(m, k);
        if (c == null) return -1F;
        var f = net.minecraft.client.renderer.item.ItemProperties.getProperty(c.getMainHandItem().getItem(),
                new net.minecraft.resources.ResourceLocation(DarkCraftMod.MODID, "armada"));
        return f == null ? -1F : f.call(c.getMainHandItem(), m.level, c, 0);
    }

    /**
     * Los tiradores huecos (parte 13e1): como salen en el mundo (el ballestero con la ballesta en la derecha, el arquero con el arco
     * en la izquierda; sus texturas, lo que llevan de su malla y su estilo), cuatro en fila (dos ballesteros y dos arqueros) de cerca
     * (de frente, de lado, de espaldas —las aljabas—, la cara), de noche (los ojos), uno que anda y corre, las alertas (el ballestero
     * se echa la ballesta a la cara; el arquero sube el arco y lleva la derecha a la cuerda), la ballesta armada y sin armar (la
     * propiedad del objeto en el cliente), uno con su IA que guarda la distancia (no se acerca al jugador y, si el jugador se le
     * acerca, se aparta; sus disparos, en la 13e2), un golpe que le tambalea y uno que muere (cae, se deshace en ceniza y se va).
     * Capturas {@code cliente_tirador<NN>_<que>}; la linea "tirador 13e1: ..." dice lo que fallo.
     */
    private static int tirador13e1(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        atTicks(t, "Tiradores: preparar", m -> {
            sueltaTeclas(m);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                if (castillo) {
                    o[0] = 10730.5;
                    o[1] = 298;
                    o[2] = -4214.5;
                } else {
                    o[0] = Math.floor(sp.getX()) + 0.5;
                    o[1] = -999;
                    o[2] = Math.floor(sp.getZ()) + 0.5;
                }
                for (var c : TIRADORES) if (lvl.getEntity(c.getId()) != null) c.discard();
                TIRADORES.clear();
                sp.teleportTo(lvl, o[0] - 1.5, castillo ? o[1] + 0.1 : sp.getY(), o[2], -90F, 8F);
            });
        });
        t += castillo ? 600 : 60;
        atTicks(t, "Tiradores: en el servidor", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            var b = com.darkcraft.enemigos.Enemigos.BALLESTERO_HUECO.get().create(lvl);
            b.moveTo(o[0], 400, o[2], 0F, 0F);
            b.finalizeSpawn(lvl, lvl.getCurrentDifficultyAt(b.blockPosition()), net.minecraft.world.entity.MobSpawnType.SPAWN_EGG, null, null);
            var a = com.darkcraft.enemigos.Enemigos.ARQUERO_HUECO.get().create(lvl);
            a.moveTo(o[0], 400, o[2], 0F, 0F);
            a.finalizeSpawn(lvl, lvl.getCurrentDifficultyAt(a.blockPosition()), net.minecraft.world.entity.MobSpawnType.SPAWN_EGG, null, null);
            boolean bien = b.getMainHandItem().is(com.darkcraft.combate.Armas.BALLESTA.get()) && b.getOffhandItem().isEmpty()
                    && a.getOffhandItem().is(com.darkcraft.combate.Armas.ARCO_LARGO.get()) && a.getMainHandItem().isEmpty()
                    && b.lleva("bacinete") && b.lleva("brigantina") && !b.lleva("capucha") && a.lleva("capucha") && a.lleva("aljaba_flechas")
                    && !a.lleva("bacinete") && b.cargada() && b.estilo().isEmpty() && a.estilo().equals("arco_")
                    && "arco_alerta".equals(a.clipDe("alerta")) && "alerta".equals(b.clipDe("alerta")) && !b.tieneEscudo() && !a.tieneEscudo()
                    && b.getMaxHealth() == (float) com.darkcraft.enemigos.TiradorHueco.VIDA
                    && !b.getType().getDescription().getString().startsWith("entity.");
            log("  tiradores: el ballestero lleva " + BuiltInRegistries.ITEM.getKey(b.getMainHandItem().getItem()).getPath()
                    + " (armada " + b.cargada() + "), " + b.textura() + ", vida " + b.getMaxHealth() + ", \"" + b.getType().getDescription().getString()
                    + "\"; el arquero " + BuiltInRegistries.ITEM.getKey(a.getOffhandItem().getItem()).getPath() + " en la izquierda, "
                    + a.textura() + ", \"" + a.getType().getDescription().getString() + "\", su alerta " + a.clipDe("alerta") + (bien ? "" : "  MAL"));
            if (!bien) mal[0]++;
            b.discard();
            a.discard();
        }));
        t += 10;
        atTicks(t, "Tiradores: los tiradores", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            // cuatro en fila, mirando al oeste (al jugador): dos ballesteros y dos arqueros
            for (int k = 0; k < 4; k++) {
                com.darkcraft.enemigos.TiradorHueco c = k % 2 == 0 ? com.darkcraft.enemigos.Enemigos.BALLESTERO_HUECO.get().create(lvl)
                        : com.darkcraft.enemigos.Enemigos.ARQUERO_HUECO.get().create(lvl);
                double x = o[0] + 4.0, z = o[2] - 2.7 + 1.8 * k;
                double y = o[1] > -900 ? o[1] : lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                        (int) Math.floor(x), (int) Math.floor(z));
                c.moveTo(x, y, z, 90F, 0F);
                c.setYBodyRot(90F);
                c.setYHeadRot(90F);
                c.setNoAi(true);
                lvl.addFreshEntity(c);
                c.preparar(0);
                TIRADORES.add(c);
            }
            sp.teleportTo(lvl, o[0] - 1.8, TIRADORES.get(0).getY() + 0.1, o[2], -90F, 8F);
            log("  tiradores: dos ballesteros y dos arqueros en " + (int) o[0] + "," + (int) TIRADORES.get(0).getY() + "," + (int) o[2]);
        }));
        t += 40;
        atTicks(t, "captura: tirador grupo", m -> {
            StringBuilder sb = new StringBuilder("  tiradores: ");
            for (int k = 0; k < 4; k++) {
                var c = tiradorCliente(m, k);
                if (c == null) {
                    sb.append("[").append(k).append(": no esta en el cliente] ");
                    mal[0]++;
                    continue;
                }
                sb.append("[").append(k).append(": ").append(c.textura()).append(", ")
                        .append(c.getMainHandItem().isEmpty() ? "nada" : BuiltInRegistries.ITEM.getKey(c.getMainHandItem().getItem()).getPath())
                        .append(" y ").append(c.getOffhandItem().isEmpty() ? "nada" : BuiltInRegistries.ITEM.getKey(c.getOffhandItem().getItem()).getPath())
                        .append(", estilo \"").append(c.estilo()).append("\"; ").append(resumenTirador(m, k)).append("] ");
                if (c.estilo().equals("arco_") != (k % 2 == 1)) mal[0]++;
            }
            float arm = armadaCliente(m, 0);
            sb.append(" la ballesta del primero, armada ").append(arm);
            if (arm != 1F) mal[0]++;
            log(sb.toString());
            shot(m, "cliente_tirador01_grupo");
        });
        // de cerca: el ballestero de frente y de lado, el arquero de frente, de espaldas (la aljaba de las flechas), la espalda del
        // ballestero (la aljaba de los virotes) y la cara de los dos
        String[] nombres = {"cliente_tirador02_ballestero", "cliente_tirador03_ballestero_lado", "cliente_tirador04_arquero",
                "cliente_tirador05_arquero_espalda", "cliente_tirador06_ballestero_espalda", "cliente_tirador07_cara_ballestero",
                "cliente_tirador08_cara_arquero"};
        for (int k = 0; k < nombres.length; k++) {
            final int kk = k;
            atTicks(t + 10 + k * 20, "Tiradores: " + nombres[k], m -> server(m, sp -> {
                var c = TIRADORES.get(switch (kk) { case 0, 1, 4, 5 -> 0; default -> 1; });
                double x, y, z;
                float yaw, pitch;
                switch (kk) {
                    case 0, 2 -> { x = c.getX() - 2.4; y = c.getY() + 0.4; z = c.getZ() + 0.4; yaw = -100F; pitch = 10F; }
                    case 1 -> { x = c.getX() + 0.2; y = c.getY() + 0.4; z = c.getZ() - 2.8; yaw = 0F; pitch = 8F; }
                    case 3, 4 -> { x = c.getX() + 2.6; y = c.getY() + 0.45; z = c.getZ() - 0.4; yaw = 80F; pitch = 10F; }
                    default -> { x = c.getX() - 1.2; y = c.getY() + 0.08; z = c.getZ() + 0.1; yaw = -94F; pitch = -5F; }
                }
                sp.teleportTo(sp.serverLevel(), x, y, z, yaw, pitch);
                sp.setYHeadRot(yaw);
            }));
            atTicks(t + 22 + k * 20, "captura: " + nombres[k], m -> shot(m, nombres[kk]));
        }
        t += 10 + nombres.length * 20 + 10;
        // de noche: los ojos
        atTicks(t, "Tiradores: de noche", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(18000);
            var c = TIRADORES.get(1);
            sp.teleportTo(sp.serverLevel(), c.getX() - 5.5, c.getY() + 1.2, c.getZ(), -90F, 8F);
        }));
        atTicks(t + 20, "captura: tirador noche", m -> shot(m, "cliente_tirador09_noche"));
        atTicks(t + 26, "Tiradores: de dia otra vez", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(6000);
            // (el que va a andar y a correr, con su IA unos ticks antes: si no, no esta en el suelo y no hace el camino)
            TIRADORES.get(3).setNoAi(false);
        }));
        t += 40;
        // uno que anda (la ronda) y corre: el segundo arquero
        atTicks(t, "Tiradores: andar", m -> server(m, sp -> {
            var c = TIRADORES.get(3);
            boolean camino = c.getNavigation().moveTo(c.getX() - 7.0, c.getY(), c.getZ() + 2.0, com.darkcraft.enemigos.SoldadoHueco.ANDAR);
            log("  tiradores: el arquero, en el suelo " + c.onGround() + ", el camino " + camino);
            sp.teleportTo(sp.serverLevel(), c.getX() - 1.0, c.getY() + 0.5, c.getZ() + 4.2, -165F, 8F);
        }));
        atTicks(t + 40, "captura: tirador andar", m -> {
            String r = resumenTirador(m, 3);
            log("  tiradores: andando: " + r);
            if (!(valorResumen(r, "andar ") > 0.2F)) mal[0]++;
            shot(m, "cliente_tirador10_andar");
        });
        t += 60;
        final double[] desde = new double[3];
        atTicks(t, "Tiradores: correr", m -> server(m, sp -> {
            var c = TIRADORES.get(3);
            boolean camino = c.getNavigation().moveTo(c.getX() + 10.0, c.getY(), c.getZ() - 1.0, com.darkcraft.enemigos.SoldadoHueco.CORRER);
            log("  tiradores: el arquero corre, el camino " + camino);
            sp.teleportTo(sp.serverLevel(), c.getX() + 5.0, c.getY() + 0.6, c.getZ() + 4.6, 160F, 8F);
            desde[0] = c.getX();
            desde[2] = c.getZ();
            desde[1] = sp.serverLevel().getGameTime();
        }));
        // (lo que corre en el cliente, lo mas que se vea de t + 12 a t + 22: con el servidor lento, en la build 203, a los 22 ticks
        // del cliente el servidor habia hecho la mitad y el arquero aun no corria del todo)
        final float[] corre = {0F};
        for (int k = 12; k <= 22; k++) {
            final int kk = k;
            atTicks(t + k, kk == 22 ? "captura: tirador correr" : "· tirador corriendo", m -> {
                String r = resumenTirador(m, 3);
                float v = valorResumen(r, "correr ");
                if (!Float.isNaN(v)) corre[0] = Math.max(corre[0], v);
                if (kk < 22) return;
                log("  tiradores: corriendo: " + r + String.format(java.util.Locale.ROOT, " (lo mas: %.2f)", corre[0]));
                if (!(corre[0] > 0.2F)) mal[0]++;
                shot(m, "cliente_tirador11_correr");
            });
        }
        atTicks(t + 22, "Tiradores: lo que corre", m -> server(m, sp -> {
            var c = TIRADORES.get(3);
            // (por los ticks del servidor: el cliente va por su cuenta)
            double seg = Math.max(0.2, (sp.serverLevel().getGameTime() - desde[1]) / 20.0);
            double v = Math.hypot(c.getX() - desde[0], c.getZ() - desde[2]) / seg;
            log(String.format(java.util.Locale.ROOT, "  tiradores: en 1 s ha corrido %.2f bloques (en %.2f s del servidor)", v, seg));
            if (v < 2.5) mal[0]++;
        }));
        atTicks(t + 50, "Tiradores: parar", m -> server(m, sp -> {
            var c = TIRADORES.get(3);
            c.getNavigation().stop();
            c.setNoAi(true);
        }));
        t += 60;
        // las alertas: el ballestero se echa la ballesta a la cara; el arquero sube el arco y lleva la derecha a la cuerda
        atTicks(t, "Tiradores: alerta del ballestero", m -> server(m, sp -> {
            var c = TIRADORES.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() - 3.0, c.getY() + 0.4, c.getZ() + 1.6, -118F, 6F);
            c.alertar();
        }));
        atTicks(t + 8, "captura: tirador alerta ballestero", m -> {
            String r = resumenTirador(m, 0);
            log("  tiradores: alerta del ballestero: " + r);
            if (!r.contains(" alerta ")) mal[0]++;
            shot(m, "cliente_tirador12_alerta_ballestero");
        });
        atTicks(t + 34, "captura: tirador apunta", m -> {
            var c = tiradorCliente(m, 0);
            boolean ok = c != null && c.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA;
            log("  tiradores: el ballestero apunta " + ok + "; " + resumenTirador(m, 0));
            if (!ok) mal[0]++;
            shot(m, "cliente_tirador13_apunta");
        });
        atTicks(t + 40, "Tiradores: el ballestero, de lado", m -> server(m, sp -> {
            var c = TIRADORES.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() + 0.6, c.getY() + 0.9, c.getZ() - 2.4, 15F, 8F);
        }));
        atTicks(t + 52, "captura: tirador apunta lado", m -> shot(m, "cliente_tirador14_apunta_lado"));
        atTicks(t + 56, "Tiradores: alerta del arquero", m -> server(m, sp -> {
            var c = TIRADORES.get(1);
            sp.teleportTo(sp.serverLevel(), c.getX() - 3.0, c.getY() + 0.4, c.getZ() + 1.6, -118F, 6F);
            c.alertar();
        }));
        atTicks(t + 64, "captura: tirador alerta arquero", m -> {
            String r = resumenTirador(m, 1);
            log("  tiradores: alerta del arquero: " + r);
            if (!r.contains(" arco_alerta ")) mal[0]++;
            shot(m, "cliente_tirador15_alerta_arquero");
        });
        atTicks(t + 92, "captura: tirador listo", m -> {
            log("  tiradores: el arquero, listo: " + resumenTirador(m, 1));
            shot(m, "cliente_tirador16_arquero_listo");
        });
        t += 100;
        // la ballesta sin armar (y armada otra vez): la propiedad del objeto en el cliente
        atTicks(t, "Tiradores: la ballesta sin armar", m -> server(m, sp -> {
            var c = (com.darkcraft.enemigos.BallesteroHueco) TIRADORES.get(2);
            c.cargar(false);
            sp.teleportTo(sp.serverLevel(), c.getX() - 1.6, c.getY() + 1.0, c.getZ() + 0.2, -96F, 30F);
        }));
        atTicks(t + 12, "captura: tirador sin armar", m -> {
            float arm = armadaCliente(m, 2);
            log("  tiradores: la ballesta sin armar, en el cliente armada " + arm);
            if (arm != 0F) mal[0]++;
            shot(m, "cliente_tirador17_sin_armar");
        });
        atTicks(t + 16, "Tiradores: armada otra vez", m -> server(m, sp -> ((com.darkcraft.enemigos.BallesteroHueco) TIRADORES.get(2)).cargar(true)));
        atTicks(t + 28, "captura: tirador armada", m -> {
            float arm = armadaCliente(m, 2);
            log("  tiradores: armada otra vez, en el cliente " + arm);
            if (arm != 1F) mal[0]++;
            shot(m, "cliente_tirador18_armada");
        });
        t += 40;
        // uno con su IA (el primer arquero) contra el jugador (en supervivencia, sin dano): guarda la distancia (no se le acerca)
        // y, si el jugador se le acerca, se aparta (sus disparos, en la 13e2)
        final double[] minDist = {99}, cerca = new double[2];
        atTicks(t, "Tiradores: con su IA", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
            sp.setGameMode(GameType.SURVIVAL);
            sp.getAbilities().flying = false;
            sp.onUpdateAbilities();
            sp.setInvulnerable(false);
            sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                    20 * 60, 4, false, false));
            var c = TIRADORES.get(1);
            c.calmar();
            sp.teleportTo(lvl, c.getX() - 11.0, c.getY() + 0.05, c.getZ(), -90F, 4F);
            sp.setYHeadRot(-90F);
            c.setNoAi(false);
        }));
        atTicks(t + 4, "Tiradores: la camara", m -> {
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 6.0;
            com.darkcraft.client.combate.Camara.poner(150F, 14F);
        });
        // (los pasos, en el orden de su hora: uno puesto antes con una hora mas tarde hace esperar a los de despues; en las builds
        // 194 y 195 lo de "se mueve" iba despues de todo lo de "con su IA" y se media en un tick: salia 0)
        final double[] movido = {0}, antes = {Double.NaN, Double.NaN};
        for (int k = 20; k <= 160; k += 5) {
            final int kk = k;
            atTicks(t + k, "· tirador con su IA", m -> server(m, sp -> {
                var c = TIRADORES.get(1);
                if (kk % 10 == 0) minDist[0] = Math.min(minDist[0], c.distanceTo(sp));
                if (kk == 60 || kk == 140)
                    log(String.format(java.util.Locale.ROOT, "  tiradores: con su IA a %.1f, %s", c.distanceTo(sp),
                            c.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA ? "alerta" : "calma"));
                if (kk >= 60) {
                    if (!Double.isNaN(antes[0])) movido[0] += Math.hypot(c.getX() - antes[0], c.getZ() - antes[1]);
                    antes[0] = c.getX();
                    antes[1] = c.getZ();
                }
            }));
            if (k == 90) atTicks(t + 90, "captura: tirador guarda la distancia", m -> {
                log("  tiradores: guardando la distancia: " + resumenTirador(m, 1));
                shot(m, "cliente_tirador19_distancia");
            });
        }
        // el jugador se le acerca (a 3,5): se aparta
        atTicks(t + 165, "Tiradores: el jugador se acerca", m -> server(m, sp -> {
            var c = TIRADORES.get(1);
            double dx = sp.getX() - c.getX(), dz = sp.getZ() - c.getZ(), l = Math.max(0.01, Math.hypot(dx, dz));
            sp.teleportTo(sp.serverLevel(), c.getX() + dx / l * 3.5, c.getY() + 0.05, c.getZ() + dz / l * 3.5, sp.getYRot(), 4F);
            cerca[0] = c.distanceTo(sp);
        }));
        atTicks(t + 225, "Tiradores: se aparta", m -> server(m, sp -> {
            var c = TIRADORES.get(1);
            cerca[1] = c.distanceTo(sp);
            boolean ok = minDist[0] > 6.0 && cerca[1] > cerca[0] + 1.0 && movido[0] > 1.0;
            log(String.format(java.util.Locale.ROOT, "  tiradores: con su IA lo mas cerca %.1f (tiene que ser mas de 6), se ha movido de lado"
                    + " %.1f en 5 s; el jugador a %.1f, a los 3 s a %.1f%s", minDist[0], movido[0], cerca[0], cerca[1], ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        }));
        atTicks(t + 226, "captura: tirador se aparta", m -> shot(m, "cliente_tirador20_se_aparta"));
        atTicks(t + 230, "Tiradores: con su IA, fin", m -> {
            server(m, sp -> {
                var c = TIRADORES.get(1);
                c.setNoAi(true);
                c.getNavigation().stop();
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
            });
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
        });
        t += 240;
        // un golpe le tambalea (el primer ballestero)
        atTicks(t, "Tiradores: un golpe", m -> server(m, sp -> {
            var c = TIRADORES.get(0);
            c.calmar();
            c.hacer("", c.getYRot());
            sp.teleportTo(sp.serverLevel(), c.getX() - 2.6, c.getY() + 0.3, c.getZ() + 1.4, -118F, 8F);
            c.hurt(sp.damageSources().playerAttack(sp), 4F);
            log("  tiradores: el golpe: " + c.accion() + ", vida " + c.getHealth());
            if (!c.accion().startsWith("tambaleo")) mal[0]++;
        }));
        atTicks(t + 7, "captura: tirador tambaleo", m -> shot(m, "cliente_tirador21_tambaleo"));
        t += 30;
        // uno que muere (el segundo ballestero): cae, se deshace en ceniza y se va
        atTicks(t, "Tiradores: muerte", m -> server(m, sp -> {
            var c = TIRADORES.get(2);
            c.calmar();
            sp.teleportTo(sp.serverLevel(), c.getX() - 2.4, c.getY() + 0.7, c.getZ() - 2.6, -45F, 22F);
            c.hurt(sp.damageSources().playerAttack(sp), 500F);
            log("  tiradores: el segundo ballestero, muerto " + c.isDeadOrDying());
        }));
        atTicks(t + 16, "captura: tirador cae", m -> shot(m, "cliente_tirador22_cae"));
        atTicks(t + 52, "captura: tirador ceniza", m -> shot(m, "cliente_tirador23_ceniza"));
        atTicks(t + 100, "Tiradores: se ha ido", m -> server(m, sp -> {
            var c = TIRADORES.get(2);
            boolean fuera = sp.serverLevel().getEntity(c.getId()) == null;
            log("  tiradores: el muerto ya no esta en el mundo: " + fuera);
            if (!fuera) mal[0]++;
        }));
        t += 110;
        atTicks(t, "Tiradores: fin", m -> {
            log("tirador 13e1: mal " + mal[0]);
            server(m, sp -> {
                for (var c : TIRADORES) if (sp.serverLevel().getEntity(c.getId()) != null) c.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
            });
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ los disparos del ballestero (parte 13e2b)

    private static com.darkcraft.enemigos.BallesteroHueco BALLESTERO;
    private static com.darkcraft.combate.Maniqui DIANA_BALLESTERO;

    private static com.darkcraft.enemigos.BallesteroHueco ballesteroCliente(Minecraft m) {
        if (m.level == null || BALLESTERO == null) return null;
        return m.level.getEntity(BALLESTERO.getId()) instanceof com.darkcraft.enemigos.BallesteroHueco b ? b : null;
    }

    /** La propiedad "darkcraft:armada" de la ballesta del ballestero en el cliente (lo que elige su dibujo; -1: no esta). */
    private static float armadaCliente(Minecraft m) {
        var b = ballesteroCliente(m);
        if (b == null) return -1F;
        var f = net.minecraft.client.renderer.item.ItemProperties.getProperty(com.darkcraft.combate.Armas.BALLESTA.get(),
                new net.minecraft.resources.ResourceLocation(DarkCraftMod.MODID, "armada"));
        return f == null ? -1F : f.call(b.getMainHandItem(), m.level, b, 0);
    }

    /**
     * Los disparos del ballestero (parte 13e2b): uno con su IA contra el jugador (en supervivencia, sin dano: apunta, dispara y la
     * arma; los virotes le dan), con capturas en el momento (apuntando, al disparar, el virote en el aire y armandola: de punta en el
     * suelo, tirando de la cuerda —la ballesta suelta de las manos y su dibujo a medio tensar en el cliente—, el virote en la mano);
     * a mano, un virote que le da (le quita su dano, 9 en normal, y le tambalea fuerte); y de cerca, de tres cuartos, el ballestero
     * apuntando, disparando a un maniqui (que recibe el virote) y armandola paso a paso. Capturas {@code cliente_ballesta<NN>_<que>};
     * la linea "ballestero 13e2b: mal N".
     */
    private static int ballestero13e2b(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        atTicks(t, "Ballestero: preparar", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 4.5;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                if (castillo) {
                    o[0] = 10724.5;
                    o[1] = 298;
                    o[2] = -4214.5;
                } else {
                    int x = (int) Math.floor(sp.getX()), z = (int) Math.floor(sp.getZ());
                    o[1] = sueloLlano(lvl, x + 4, z);
                    o[0] = x + 0.5;
                    o[2] = z + 0.5;
                }
                if (BALLESTERO != null && lvl.getEntity(BALLESTERO.getId()) != null) BALLESTERO.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.setInvulnerable(false);
                sp.removeAllEffects();
                sp.setHealth(sp.getMaxHealth());
                sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                        20 * 45, 4, false, false));
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY);
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
                sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 4F);
                var b = com.darkcraft.enemigos.Enemigos.BALLESTERO_HUECO.get().create(lvl);
                b.moveTo(o[0] + 13.0, o[1], o[2], 90F, 0F);
                b.setYBodyRot(90F);
                b.setYHeadRot(90F);
                b.setNoAi(true);
                lvl.addFreshEntity(b);
                b.preparar(0);
                BALLESTERO = b;
                com.darkcraft.combate.Proyectil.disparados = com.darkcraft.combate.Proyectil.impactos = 0;
                com.darkcraft.combate.Proyectil.atravesados = com.darkcraft.combate.Proyectil.rebotados = 0;
                com.darkcraft.enemigos.BallesteroHueco.disparaEnseguida = false;
                log(String.format(java.util.Locale.ROOT, "  ballestero: el jugador en %.1f,%.1f,%.1f y el ballestero a 13 bloques al este;"
                        + " cargada %s", o[0], o[1], o[2], b.cargada()));
            });
        });
        t += 40;
        atTicks(t, "Ballestero: la camara", m -> com.darkcraft.client.combate.Camara.poner(-78F, 5F));
        atTicks(t + 5, "Ballestero: con su IA", m -> server(m, sp -> {
            BALLESTERO.calmar();
            BALLESTERO.setNoAi(false);
        }));
        // (fijado: se mueve de lado y en la build 201 se salia del dibujo)
        atTicks(t + 8, "Ballestero: fijarlo", m -> {
            var b = ballesteroCliente(m);
            if (b != null) com.darkcraft.client.combate.Fijar.fijar(b);
        });
        // con su IA (30 s): las capturas en su momento (apuntando, al disparar, el virote en el aire y armandola)
        final String[] momentos = {"apuntar", "disparo", "armar", "armar", "armar", "armar"};
        final float[] cuando = {0.25F, 0.03F, 0.6F, 1.2F, 2.2F, 2.6F};
        final String[] noms = {"cliente_ballesta01_apunta", "cliente_ballesta02_dispara", "cliente_ballesta03_en_el_suelo",
                "cliente_ballesta04_tira_de_la_cuerda", "cliente_ballesta05_virote_en_la_mano", "cliente_ballesta06_armada"};
        final int[] hechas = {0};
        final float[] tirando = {-1F, -1F, -1F};
        for (int k = 8; k <= 600; k++) {
            final int kk = k;
            atTicks(t + k, "· el ballestero con su IA", m -> {
                if (hechas[0] < noms.length && capturaCuando == null) {
                    final int i = hechas[0];
                    capturaCuando = pt -> {
                        var b = ballesteroCliente(m);
                        if (b == null) return false;
                        return momentos[i].equals(b.accion()) && b.tAccion(pt) >= cuando[i];
                    };
                    capturaHecha = pt -> {
                        var b = ballesteroCliente(m);
                        var an = com.darkcraft.client.enemigos.AnimadorHueco.de(b);
                        float arm = armadaCliente(m);
                        if (i == 3) {
                            tirando[0] = arm;
                            tirando[1] = an.armaPeso;
                            tirando[2] = (float) Math.sqrt(Math.pow(b.getX() - b.xo, 2) + Math.pow(b.getZ() - b.zo, 2)) * 20F;
                        }
                        log(String.format(java.util.Locale.ROOT, "  ballestero: %s a %.2f s, armada %.2f (la suelta %.2f), cargada %s; %s",
                                b.accion(), b.tAccion(pt), arm, an.armaPeso, b.cargada(), an.resumen));
                        shot(m, noms[i]);
                        hechas[0] = i + 1;
                    };
                }
                if (kk == 600) {
                    capturaCuando = null;
                    capturaHecha = null;
                }
            });
        }
        t += 605;
        atTicks(t, "Ballestero: soltarlo", m -> com.darkcraft.client.combate.Fijar.soltar());
        atTicks(t, "Ballestero: lo de su IA", m -> server(m, sp -> {
            var b = BALLESTERO;
            boolean ok = b.disparados >= 2 && com.darkcraft.combate.Proyectil.impactos >= 1 && hechas[0] >= 5
                    && Math.abs(tirando[0] - 0.25F) < 0.01F && tirando[1] > 0.9F && tirando[2] < 0.05F;
            log(String.format(java.util.Locale.ROOT, "  ballestero: con su IA ha disparado %d (salieron %d, dieron %d), capturas %d de %d;"
                            + " tirando de la cuerda, la ballesta %.2f, suelta %.2f y se mueve %.2f por segundo; el jugador, vida %.1f%s",
                    b.disparados, com.darkcraft.combate.Proyectil.disparados, com.darkcraft.combate.Proyectil.impactos, hechas[0],
                    noms.length, tirando[0], tirando[1], tirando[2], sp.getHealth(), ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
            b.setNoAi(true);
            b.getNavigation().stop();
            b.calmar();
            b.hacer("", b.getYRot());
            for (var e : sp.serverLevel().getEntitiesOfClass(com.darkcraft.combate.Proyectil.class, sp.getBoundingBox().inflate(40))) e.discard();
            sp.removeAllEffects();
            sp.setHealth(sp.getMaxHealth());
            sp.teleportTo(sp.serverLevel(), o[0], o[1] + 0.05, o[2], -90F, 4F);
        }));
        t += 20;
        // a mano: un virote que le da (9 en normal; le tambalea fuerte)
        final float[] vida = new float[1];
        atTicks(t, "Ballestero: un virote que le da", m -> server(m, sp -> {
            sp.getFoodData().setFoodLevel(14);
            sp.getFoodData().setSaturation(0F);
            vida[0] = sp.getHealth();
            com.darkcraft.combate.Proyectil.impactos = 0;
            var desde = BALLESTERO.salida(90F, 0F);
            var obj = sp.position().add(0, sp.getBbHeight() * 0.6, 0);
            var dir = com.darkcraft.combate.Proyectil.apuntar(desde, obj, com.darkcraft.combate.Proyectil.VEL_VIROTE);
            sp.serverLevel().addFreshEntity(com.darkcraft.combate.Proyectil.de(sp.serverLevel(), BALLESTERO,
                    com.darkcraft.combate.Proyectil.VIROTE, com.darkcraft.combate.Armas.BALLESTA.get().dano, desde, dir));
        }));
        atTicks(t + 6, "captura: virote herido", m -> shot(m, "cliente_ballesta07_herido"));
        atTicks(t + 14, "Ballestero: lo que le quito", m -> server(m, sp -> {
            float quito = vida[0] - sp.getHealth();
            var e = com.darkcraft.combate.Combate.de(sp);
            boolean ok = com.darkcraft.combate.Proyectil.impactos == 1 && Math.abs(quito - 9F) < 0.6F && "tambaleo_fuerte".equals(e.clip);
            log(String.format(java.util.Locale.ROOT, "  ballestero: un virote le quito %.2f (%s), dieron %d, el jugador %s; \"%s\"%s", quito,
                    com.darkcraft.combate.Proyectil.ultimoImpacto, com.darkcraft.combate.Proyectil.impactos, e.clip,
                    sp.getCombatTracker().getDeathMessage().getString(), ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
            sp.setHealth(sp.getMaxHealth());
            sp.getFoodData().setFoodLevel(20);
        }));
        t += 30;
        // de cerca, de tres cuartos por delante: apunta y dispara a un maniqui (13 bloques al oeste) y la arma
        atTicks(t, "Ballestero: de cerca", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            for (var e : lvl.getEntitiesOfClass(com.darkcraft.combate.Proyectil.class, sp.getBoundingBox().inflate(40))) e.discard();
            sp.setGameMode(GameType.CREATIVE);
            sp.getAbilities().flying = true;
            sp.onUpdateAbilities();
            sp.setInvulnerable(true);
            var b = BALLESTERO;
            b.moveTo(o[0] + 13.0, o[1], o[2], 90F, 0F);
            b.setYBodyRot(90F);
            b.setYHeadRot(90F);
            var d = com.darkcraft.combate.Armas.MANIQUI.get().create(lvl);
            d.moveTo(o[0], o[1], o[2], -90F, 0F);
            lvl.addFreshEntity(d);
            DIANA_BALLESTERO = d;
            b.setTarget(d);
            b.cargar(true);
            sp.teleportTo(lvl, b.getX() - 2.6, b.getY() + 0.4, b.getZ() + 2.4, -132F, 12F);
            sp.setYHeadRot(-132F);
        }));
        atTicks(t + 4, "Ballestero: primera persona", m -> m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON));
        atTicks(t + 20, "Ballestero: apunta", m -> server(m, sp -> {
            com.darkcraft.enemigos.BallesteroHueco.disparaEnseguida = true;
            boolean apunta = BALLESTERO.apuntarPrueba(DIANA_BALLESTERO);
            log("  ballestero: de cerca, cargada " + BALLESTERO.cargada() + ", apunta " + apunta);
        }));
        final String[] cerca = {"cliente_ballesta08_apuntando", "cliente_ballesta09_disparo", "cliente_ballesta10_la_baja",
                "cliente_ballesta11_el_pie_en_el_estribo", "cliente_ballesta12_coge_la_cuerda", "cliente_ballesta13_tira",
                "cliente_ballesta14_en_la_nuez", "cliente_ballesta15_coge_el_virote", "cliente_ballesta16_lo_pone",
                "cliente_ballesta17_a_la_cara"};
        final String[] cercaAcc = {"apuntar", "disparo", "armar", "armar", "armar", "armar", "armar", "armar", "armar", "armar"};
        final float[] cercaT = {0.15F, 0.04F, 0.3F, 0.62F, 0.9F, 1.25F, 1.62F, 2.12F, 2.36F, 2.7F};
        final int[] hechasCerca = {0};
        final boolean[] armo = {false};
        for (int k = 22; k <= 160; k++) {
            final int kk = k;
            atTicks(t + k, "· el ballestero de cerca", m -> {
                // (despues del disparo, a armarla: sin su IA no la empieza el solo)
                server(m, sp -> {
                    var b = BALLESTERO;
                    if (!armo[0] && "disparo".equals(b.accion()) && b.tAccion(0F) > 0.65F) {
                        armo[0] = true;
                        b.hacer("armar", 90F);
                    }
                });
                if (hechasCerca[0] < cerca.length && capturaCuando == null) {
                    final int i = hechasCerca[0];
                    capturaCuando = pt -> {
                        var b = ballesteroCliente(m);
                        return b != null && cercaAcc[i].equals(b.accion()) && b.tAccion(pt) >= cercaT[i];
                    };
                    capturaHecha = pt -> {
                        var b = ballesteroCliente(m);
                        var an = com.darkcraft.client.enemigos.AnimadorHueco.de(b);
                        log(String.format(java.util.Locale.ROOT, "  ballestero: de cerca, %s a %.2f s, armada %.2f (la suelta %.2f), cargada %s",
                                b.accion(), b.tAccion(pt), armadaCliente(m), an.armaPeso, b.cargada()));
                        shot(m, cerca[i]);
                        hechasCerca[0] = i + 1;
                    };
                }
                if (kk == 160) {
                    capturaCuando = null;
                    capturaHecha = null;
                }
            });
        }
        t += 165;
        atTicks(t, "Ballestero: el maniqui", m -> server(m, sp -> {
            float recibio = DIANA_BALLESTERO.recibido;
            boolean ok = hechasCerca[0] == cerca.length && recibio > 0F && BALLESTERO.cargada();
            log(String.format(java.util.Locale.ROOT, "  ballestero: de cerca, capturas %d de %d; el maniqui recibio %.1f; armada otra vez %s%s",
                    hechasCerca[0], cerca.length, recibio, BALLESTERO.cargada(), ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        }));
        t += 10;
        atTicks(t, "Ballestero: fin", m -> {
            log("ballestero 13e2b: mal " + mal[0]);
            com.darkcraft.enemigos.BallesteroHueco.disparaEnseguida = false;
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                if (BALLESTERO != null && lvl.getEntity(BALLESTERO.getId()) != null) BALLESTERO.discard();
                if (DIANA_BALLESTERO != null && lvl.getEntity(DIANA_BALLESTERO.getId()) != null) DIANA_BALLESTERO.discard();
                for (var e : lvl.getEntitiesOfClass(com.darkcraft.combate.Proyectil.class, sp.getBoundingBox().inflate(40))) e.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
            });
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ el verdugo y el carcelero (parte 13f1)

    private static final java.util.List<com.darkcraft.enemigos.SoldadoHueco> VERDUGOS = new java.util.ArrayList<>();

    private static com.darkcraft.enemigos.SoldadoHueco verdugoCliente(Minecraft m, int k) {
        if (m.level == null || k >= VERDUGOS.size()) return null;
        return m.level.getEntity(VERDUGOS.get(k).getId()) instanceof com.darkcraft.enemigos.SoldadoHueco c ? c : null;
    }

    private static String resumenVerdugo(Minecraft m, int k) {
        var c = verdugoCliente(m, k);
        return c == null ? "no esta en el cliente" : com.darkcraft.client.enemigos.AnimadorHueco.de(c).resumen;
    }

    /**
     * El verdugo y el carcelero (parte 13f1): como salen en el mundo (el verdugo con el hacha o la espada de verdugo a dos manos y
     * el estilo "dos_"; el carcelero con la porra o el bracamarte y el farol en la otra mano), cuatro en fila (los dos verdugos —la
     * capucha negra y la roja— y los dos carceleros —el cuero pardo y el negro—) de cerca (de frente, de lado, de espaldas, la cara
     * y el farol), de noche (los ojos y el resplandor del farol), el verdugo que anda arrastrando el arma y corre, el carcelero que
     * anda con el farol que se mece, las alertas, uno con su IA que se acerca (su pelea, en la 13f2: no ataca), los golpes (el
     * verdugo aguanta uno flojo sin tambalearse; el carcelero no) y uno que muere (cae, se deshace en ceniza y se va). Capturas
     * {@code cliente_verdugo<NN>_<que>}; la linea "verdugo 13f1: ..." dice lo que fallo.
     */
    private static int verdugo13f1(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        atTicks(t, "Verdugos: preparar", m -> {
            sueltaTeclas(m);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                if (castillo) {
                    o[0] = 10730.5;
                    o[1] = 298;
                    o[2] = -4214.5;
                } else {
                    o[0] = Math.floor(sp.getX()) + 0.5;
                    o[1] = -999;
                    o[2] = Math.floor(sp.getZ()) + 0.5;
                }
                for (var c : VERDUGOS) if (lvl.getEntity(c.getId()) != null) c.discard();
                VERDUGOS.clear();
                sp.teleportTo(lvl, o[0] - 1.5, castillo ? o[1] + 0.1 : sp.getY(), o[2], -90F, 8F);
            });
        });
        t += castillo ? 600 : 60;
        atTicks(t, "Verdugos: en el servidor", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            var v = com.darkcraft.enemigos.Enemigos.VERDUGO.get().create(lvl);
            v.moveTo(o[0], 400, o[2], 0F, 0F);
            v.finalizeSpawn(lvl, lvl.getCurrentDifficultyAt(v.blockPosition()), net.minecraft.world.entity.MobSpawnType.SPAWN_EGG, null, null);
            var c = com.darkcraft.enemigos.Enemigos.CARCELERO.get().create(lvl);
            c.moveTo(o[0], 400, o[2], 0F, 0F);
            c.finalizeSpawn(lvl, lvl.getCurrentDifficultyAt(c.blockPosition()), net.minecraft.world.entity.MobSpawnType.SPAWN_EGG, null, null);
            boolean bien = (v.getMainHandItem().is(com.darkcraft.combate.Armas.HACHA_VERDUGO.get())
                    || v.getMainHandItem().is(com.darkcraft.combate.Armas.ESPADA_VERDUGO.get())) && v.getOffhandItem().isEmpty()
                    && (c.getMainHandItem().is(com.darkcraft.combate.Armas.PORRA.get())
                    || c.getMainHandItem().is(com.darkcraft.combate.Armas.BRACAMARTE.get())) && c.llevaFarol()
                    && v.estilo().equals("dos_") && c.estilo().isEmpty() && "dos_alerta".equals(v.clipDe("alerta"))
                    && "alerta".equals(c.clipDe("alerta")) && !v.tieneEscudo() && !c.tieneEscudo()
                    && v.getMaxHealth() == (float) com.darkcraft.enemigos.Verdugo.VIDA
                    && c.getMaxHealth() == (float) com.darkcraft.enemigos.Carcelero.VIDA
                    && !v.getType().getDescription().getString().startsWith("entity.")
                    && !c.getType().getDescription().getString().startsWith("entity.");
            log("  verdugos: el verdugo lleva " + BuiltInRegistries.ITEM.getKey(v.getMainHandItem().getItem()).getPath() + ", " + v.textura()
                    + ", vida " + v.getMaxHealth() + ", \"" + v.getType().getDescription().getString() + "\", su alerta " + v.clipDe("alerta")
                    + "; el carcelero " + BuiltInRegistries.ITEM.getKey(c.getMainHandItem().getItem()).getPath() + " y "
                    + BuiltInRegistries.ITEM.getKey(c.getOffhandItem().getItem()).getPath() + ", " + c.textura() + ", vida " + c.getMaxHealth()
                    + ", \"" + c.getType().getDescription().getString() + "\"" + (bien ? "" : "  MAL"));
            if (!bien) mal[0]++;
            v.discard();
            c.discard();
        }));
        t += 10;
        atTicks(t, "Verdugos: los cuatro", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            // en fila, mirando al oeste (al jugador): el verdugo del hacha (capucha negra), el de la espada (roja), el carcelero de la
            // porra (cuero pardo) y el del bracamarte (negro)
            for (int k = 0; k < 4; k++) {
                com.darkcraft.enemigos.SoldadoHueco c = k < 2 ? com.darkcraft.enemigos.Enemigos.VERDUGO.get().create(lvl)
                        : com.darkcraft.enemigos.Enemigos.CARCELERO.get().create(lvl);
                double x = o[0] + 4.0, z = o[2] - 3.3 + 2.2 * k;
                double y = o[1] > -900 ? o[1] : lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                        (int) Math.floor(x), (int) Math.floor(z));
                c.moveTo(x, y, z, 90F, 0F);
                c.setYBodyRot(90F);
                c.setYHeadRot(90F);
                c.setNoAi(true);
                lvl.addFreshEntity(c);
                if (c instanceof com.darkcraft.enemigos.Verdugo v) v.preparar(k == 0 ? com.darkcraft.enemigos.Verdugo.HACHA_V
                        : com.darkcraft.enemigos.Verdugo.ESPADA_V, k == 0 ? com.darkcraft.enemigos.Verdugo.NEGRA : com.darkcraft.enemigos.Verdugo.ROJA);
                if (c instanceof com.darkcraft.enemigos.Carcelero ca) ca.preparar(k == 2 ? com.darkcraft.enemigos.Carcelero.PORRA
                        : com.darkcraft.enemigos.Carcelero.BRACAMARTE, k == 2 ? com.darkcraft.enemigos.Carcelero.PARDO : com.darkcraft.enemigos.Carcelero.NEGRO);
                VERDUGOS.add(c);
            }
            sp.teleportTo(lvl, o[0] - 2.2, VERDUGOS.get(0).getY() + 0.1, o[2], -90F, 8F);
            log("  verdugos: dos verdugos y dos carceleros en " + (int) o[0] + "," + (int) VERDUGOS.get(0).getY() + "," + (int) o[2]);
        }));
        t += 40;
        atTicks(t, "captura: verdugos grupo", m -> {
            StringBuilder sb = new StringBuilder("  verdugos: ");
            for (int k = 0; k < 4; k++) {
                var c = verdugoCliente(m, k);
                if (c == null) {
                    sb.append("[").append(k).append(": no esta en el cliente] ");
                    mal[0]++;
                    continue;
                }
                sb.append("[").append(k).append(": ").append(c.textura()).append(", ")
                        .append(c.getMainHandItem().isEmpty() ? "nada" : BuiltInRegistries.ITEM.getKey(c.getMainHandItem().getItem()).getPath())
                        .append(" y ").append(c.getOffhandItem().isEmpty() ? "nada" : BuiltInRegistries.ITEM.getKey(c.getOffhandItem().getItem()).getPath())
                        .append(", estilo \"").append(c.estilo()).append("\"; ").append(resumenVerdugo(m, k)).append("] ");
                if (c.estilo().equals("dos_") != (k < 2)) mal[0]++;
            }
            log(sb.toString());
            shot(m, "cliente_verdugo01_grupo");
        });
        // de cerca: el verdugo de frente, de lado y de espaldas (la soga y las correas), el de la espada, la cara del verdugo (los
        // ojos por los agujeros); el carcelero de frente, de lado (las llaves), de espaldas (los grilletes), la cara y el farol
        String[] nombres = {"cliente_verdugo02_verdugo", "cliente_verdugo03_verdugo_lado", "cliente_verdugo04_verdugo_espalda",
                "cliente_verdugo05_verdugo_espada", "cliente_verdugo06_cara_verdugo", "cliente_verdugo07_carcelero",
                "cliente_verdugo08_carcelero_llaves", "cliente_verdugo09_carcelero_espalda", "cliente_verdugo10_cara_carcelero",
                "cliente_verdugo11_farol"};
        for (int k = 0; k < nombres.length; k++) {
            final int kk = k;
            atTicks(t + 10 + k * 20, "Verdugos: " + nombres[k], m -> server(m, sp -> {
                var c = VERDUGOS.get(switch (kk) { case 0, 1, 2, 4 -> 0; case 3 -> 1; case 8 -> 3; default -> 2; });
                double x, y, z;
                float yaw, pitch;
                switch (kk) {
                    case 0, 3, 5 -> { x = c.getX() - 2.7; y = c.getY() + 0.4; z = c.getZ() + 0.5; yaw = -100F; pitch = 10F; }
                    case 1 -> { x = c.getX() + 0.2; y = c.getY() + 0.4; z = c.getZ() - 3.0; yaw = 0F; pitch = 8F; }
                    case 2 -> { x = c.getX() + 2.8; y = c.getY() + 0.45; z = c.getZ() - 0.5; yaw = 80F; pitch = 10F; }
                    case 6 -> { x = c.getX() - 1.05; y = c.getY() - 0.42; z = c.getZ() - 0.85; yaw = -51F; pitch = 14F; }
                    case 7 -> { x = c.getX() + 2.7; y = c.getY() + 0.45; z = c.getZ() + 0.5; yaw = 80F; pitch = 10F; }
                    case 9 -> { x = c.getX() - 1.6; y = c.getY() - 0.1; z = c.getZ() + 1.7; yaw = -135F; pitch = 24F; }
                    default -> { x = c.getX() - 1.25; y = c.getY() + 0.12; z = c.getZ() + 0.1; yaw = -94F; pitch = -5F; }
                }
                sp.teleportTo(sp.serverLevel(), x, y, z, yaw, pitch);
                sp.setYHeadRot(yaw);
            }));
            atTicks(t + 22 + k * 20, "captura: " + nombres[k], m -> shot(m, nombres[kk]));
        }
        t += 10 + nombres.length * 20 + 10;
        // de noche: los ojos y el resplandor del farol
        atTicks(t, "Verdugos: de noche", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(18000);
            var c = VERDUGOS.get(1);
            sp.teleportTo(sp.serverLevel(), c.getX() - 6.0, c.getY() + 1.0, c.getZ() + 1.1, -90F, 8F);
        }));
        atTicks(t + 20, "captura: verdugos noche", m -> shot(m, "cliente_verdugo12_noche"));
        atTicks(t + 24, "Verdugos: el farol de cerca, de noche", m -> server(m, sp -> {
            var c = VERDUGOS.get(2);
            sp.teleportTo(sp.serverLevel(), c.getX() - 2.6, c.getY() + 0.2, c.getZ() + 1.6, -118F, 16F);
        }));
        atTicks(t + 40, "captura: farol noche", m -> shot(m, "cliente_verdugo13_farol_noche"));
        atTicks(t + 46, "Verdugos: de dia otra vez", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(6000);
            // (los que van a andar, con su IA unos ticks antes: si no, no estan en el suelo y no hacen el camino)
            VERDUGOS.get(1).setNoAi(false);
            VERDUGOS.get(3).setNoAi(false);
        }));
        t += 60;
        // el verdugo de la espada anda (arrastrandola) y el carcelero del bracamarte, con el farol que se mece
        final float[] vaiven = {0F}, anda = {0F, 0F};
        atTicks(t, "Verdugos: andar", m -> server(m, sp -> {
            var v = VERDUGOS.get(1);
            var c = VERDUGOS.get(3);
            boolean a = v.getNavigation().moveTo(v.getX() - 7.0, v.getY(), v.getZ() + 1.5, com.darkcraft.enemigos.Verdugo.ANDAR_K);
            boolean b = c.getNavigation().moveTo(c.getX() - 7.0, c.getY(), c.getZ() - 1.0, com.darkcraft.enemigos.Carcelero.ANDAR_K);
            log("  verdugos: andan, los caminos " + a + " y " + b);
            // (delante de el y a un lado: a los 2 s pasa a unos 3 bloques, de tres cuartos)
            sp.teleportTo(sp.serverLevel(), v.getX() - 3.0, v.getY() + 0.3, v.getZ() - 2.6, -25F, 8F);
        }));
        // (los pasos, en el orden de su hora; lo que andan, lo mas de varias muestras: con el servidor cargado, en una sola salia
        // poco)
        for (int k = 4; k <= 58; k += 2) {
            atTicks(t + k, "· andan y el farol que se mece", m -> {
                vaiven[0] = Math.max(vaiven[0], com.darkcraft.client.enemigos.FarolCarcelero.vaiven(VERDUGOS.get(3).getId()));
                float a = valorResumen(resumenVerdugo(m, 1), "andar "), b = valorResumen(resumenVerdugo(m, 3), "andar ");
                if (!Float.isNaN(a)) anda[0] = Math.max(anda[0], a);
                if (!Float.isNaN(b)) anda[1] = Math.max(anda[1], b);
            });
            if (k == 40) atTicks(t + 40, "captura: verdugo andar", m -> {
                String r = resumenVerdugo(m, 1);
                log(String.format(java.util.Locale.ROOT, "  verdugos: el verdugo andando: %s (lo mas: %.2f)", r, anda[0]));
                if (!(anda[0] > 0.5F)) mal[0]++;
                shot(m, "cliente_verdugo14_arrastra");
            });
            if (k == 44) atTicks(t + 44, "Verdugos: al carcelero", m -> server(m, sp -> {
                var c = VERDUGOS.get(3);
                sp.teleportTo(sp.serverLevel(), c.getX() - 2.6, c.getY() + 0.3, c.getZ() - 1.9, -50F, 8F);
            }));
        }
        atTicks(t + 58, "captura: carcelero andar", m -> {
            String r = resumenVerdugo(m, 3);
            log(String.format(java.util.Locale.ROOT, "  verdugos: el carcelero andando: %s (lo mas: %.2f); el farol se ha ido %.3f", r,
                    anda[1], vaiven[0]));
            if (!(anda[1] > 0.5F) || vaiven[0] < 0.01F) mal[0]++;
            shot(m, "cliente_verdugo15_carcelero_anda");
        });
        t += 70;
        // el verdugo corre (por los ticks del servidor)
        final double[] desde = new double[3];
        atTicks(t, "Verdugos: correr", m -> server(m, sp -> {
            var v = VERDUGOS.get(1);
            boolean camino = v.getNavigation().moveTo(v.getX() + 10.0, v.getY(), v.getZ() - 0.5, com.darkcraft.enemigos.Verdugo.CORRER_K);
            log("  verdugos: el verdugo corre, el camino " + camino);
            sp.teleportTo(sp.serverLevel(), v.getX() + 5.0, v.getY() + 0.6, v.getZ() + 4.6, 160F, 8F);
            desde[0] = v.getX();
            desde[2] = v.getZ();
            desde[1] = sp.serverLevel().getGameTime();
        }));
        final float[] corre = {0F};
        for (int k = 10; k <= 22; k++) {
            final int kk = k;
            atTicks(t + k, kk == 22 ? "captura: verdugo correr" : "· verdugo corriendo", m -> {
                String r = resumenVerdugo(m, 1);
                float v = valorResumen(r, "correr ");
                if (!Float.isNaN(v)) corre[0] = Math.max(corre[0], v);
                if (kk < 22) return;
                log("  verdugos: corriendo: " + r + String.format(java.util.Locale.ROOT, " (lo mas: %.2f)", corre[0]));
                if (!(corre[0] > 0.2F)) mal[0]++;
                shot(m, "cliente_verdugo16_corre");
            });
        }
        atTicks(t + 22, "Verdugos: lo que corre", m -> server(m, sp -> {
            var v = VERDUGOS.get(1);
            double seg = Math.max(0.2, (sp.serverLevel().getGameTime() - desde[1]) / 20.0);
            double d = Math.hypot(v.getX() - desde[0], v.getZ() - desde[2]) / seg;
            log(String.format(java.util.Locale.ROOT, "  verdugos: en 1 s ha corrido %.2f bloques (en %.2f s del servidor)", d, seg));
            if (d < 2.3) mal[0]++;
        }));
        atTicks(t + 50, "Verdugos: parar", m -> server(m, sp -> {
            for (int k : new int[]{1, 3}) {
                var c = VERDUGOS.get(k);
                c.getNavigation().stop();
                c.setNoAi(true);
            }
        }));
        t += 60;
        // las alertas: el verdugo levanta el arma del suelo; el carcelero levanta el farol
        atTicks(t, "Verdugos: alerta del verdugo", m -> server(m, sp -> {
            var c = VERDUGOS.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() - 3.2, c.getY() + 0.4, c.getZ() + 1.6, -118F, 6F);
            c.alertar();
        }));
        atTicks(t + 12, "captura: verdugo alerta", m -> {
            String r = resumenVerdugo(m, 0);
            log("  verdugos: alerta del verdugo: " + r);
            if (!r.contains(" dos_alerta ")) mal[0]++;
            shot(m, "cliente_verdugo17_alerta");
        });
        atTicks(t + 40, "captura: verdugo en guardia", m -> {
            var c = verdugoCliente(m, 0);
            boolean ok = c != null && c.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA;
            log("  verdugos: el verdugo en guardia " + ok + "; " + resumenVerdugo(m, 0));
            if (!ok) mal[0]++;
            shot(m, "cliente_verdugo18_guardia");
        });
        atTicks(t + 46, "Verdugos: alerta del carcelero", m -> server(m, sp -> {
            var c = VERDUGOS.get(2);
            sp.teleportTo(sp.serverLevel(), c.getX() - 3.2, c.getY() + 0.4, c.getZ() + 1.6, -118F, 6F);
            c.alertar();
        }));
        atTicks(t + 56, "captura: carcelero alerta", m -> {
            String r = resumenVerdugo(m, 2);
            log("  verdugos: alerta del carcelero: " + r);
            if (!r.contains(" alerta ")) mal[0]++;
            shot(m, "cliente_verdugo19_carcelero_alerta");
        });
        atTicks(t + 84, "captura: carcelero en guardia", m -> {
            log("  verdugos: el carcelero en guardia: " + resumenVerdugo(m, 2));
            shot(m, "cliente_verdugo20_carcelero_guardia");
        });
        t += 92;
        // uno con su IA (el verdugo del hacha) contra el jugador (en supervivencia, sin dano): se le acerca (no ataca: la 13f2)
        final double[] minDist = {99};
        final float[] vida = {0F};
        atTicks(t, "Verdugos: con su IA", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
            sp.setGameMode(GameType.SURVIVAL);
            sp.getAbilities().flying = false;
            sp.onUpdateAbilities();
            sp.setInvulnerable(false);
            sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                    20 * 60, 4, false, false));
            var c = VERDUGOS.get(0);
            c.calmar();
            sp.teleportTo(lvl, c.getX() - 9.0, c.getY() + 0.05, c.getZ(), -90F, 4F);
            sp.setYHeadRot(-90F);
            vida[0] = sp.getHealth();
            c.setNoAi(false);
        }));
        atTicks(t + 4, "Verdugos: la camara", m -> {
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 6.0;
            // (detras del jugador, que mira al este, hacia el verdugo: el verdugo un poco a la izquierda)
            com.darkcraft.client.combate.Camara.poner(-60F, 14F);
        });
        for (int k = 20; k <= 160; k += 10) {
            final int kk = k;
            atTicks(t + k, "· verdugo con su IA", m -> server(m, sp -> {
                var c = VERDUGOS.get(0);
                minDist[0] = Math.min(minDist[0], c.distanceTo(sp));
            }));
            if (k == 100) atTicks(t + 100, "captura: verdugo se acerca", m -> {
                log("  verdugos: con su IA: " + resumenVerdugo(m, 0));
                shot(m, "cliente_verdugo21_se_acerca");
            });
        }
        atTicks(t + 165, "Verdugos: con su IA, fin", m -> {
            server(m, sp -> {
                var c = VERDUGOS.get(0);
                boolean ok = minDist[0] < 4.5 && sp.getHealth() >= vida[0] - 0.01F;
                log(String.format(java.util.Locale.ROOT, "  verdugos: con su IA lo mas cerca %.1f (tiene que ser menos de 4,5), el jugador"
                        + " %.1f de %.1f (no ataca hasta la 13f2)%s", minDist[0], sp.getHealth(), vida[0], ok ? "" : "  MAL"));
                if (!ok) mal[0]++;
                c.setNoAi(true);
                c.getNavigation().stop();
                c.calmar();
                c.hacer("", c.getYRot());
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
            });
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
        });
        t += 175;
        // los golpes: el verdugo aguanta uno flojo sin tambalearse y el siguiente le tambalea; el carcelero, al primero
        atTicks(t, "Verdugos: los golpes", m -> server(m, sp -> {
            var v = VERDUGOS.get(0);
            var c = VERDUGOS.get(2);
            v.calmar();
            c.calmar();
            v.hacer("", v.getYRot());
            c.hacer("", c.getYRot());
            sp.teleportTo(sp.serverLevel(), v.getX() - 2.8, v.getY() + 0.3, v.getZ() + 1.6, -118F, 8F);
            v.hurt(sp.damageSources().playerAttack(sp), 4F);
            String primero = v.accion();
            v.hurt(sp.damageSources().playerAttack(sp), 10F);
            String segundo = v.accion();
            c.hurt(sp.damageSources().playerAttack(sp), 4F);
            boolean ok = !primero.startsWith("tambaleo") && segundo.startsWith("tambaleo") && c.accion().startsWith("tambaleo");
            log("  verdugos: el verdugo, al primer golpe \"" + primero + "\" y al segundo \"" + segundo + "\" (" + v.clipDe(segundo)
                    + "); el carcelero \"" + c.accion() + "\"" + (ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        }));
        atTicks(t + 7, "captura: verdugo tambaleo", m -> shot(m, "cliente_verdugo22_tambaleo"));
        t += 30;
        // uno que muere (el carcelero del bracamarte): cae, se deshace en ceniza y se va
        atTicks(t, "Verdugos: muerte", m -> server(m, sp -> {
            var c = VERDUGOS.get(3);
            c.calmar();
            sp.teleportTo(sp.serverLevel(), c.getX() - 2.4, c.getY() + 0.7, c.getZ() - 2.6, -45F, 22F);
            c.hurt(sp.damageSources().playerAttack(sp), 500F);
            log("  verdugos: el carcelero, muerto " + c.isDeadOrDying());
        }));
        atTicks(t + 16, "captura: carcelero cae", m -> shot(m, "cliente_verdugo23_cae"));
        atTicks(t + 52, "captura: carcelero ceniza", m -> shot(m, "cliente_verdugo24_ceniza"));
        atTicks(t + 100, "Verdugos: se ha ido", m -> server(m, sp -> {
            var c = VERDUGOS.get(3);
            boolean fuera = sp.serverLevel().getEntity(c.getId()) == null;
            log("  verdugos: el muerto ya no esta en el mundo: " + fuera);
            if (!fuera) mal[0]++;
        }));
        t += 110;
        atTicks(t, "Verdugos: fin", m -> {
            log("verdugo 13f1: mal " + mal[0]);
            server(m, sp -> {
                for (var c : VERDUGOS) if (sp.serverLevel().getEntity(c.getId()) != null) c.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
            });
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ el perro de guerra (parte 13g1)

    private static final java.util.List<com.darkcraft.enemigos.PerroGuerra> PERROS = new java.util.ArrayList<>();

    private static com.darkcraft.enemigos.PerroGuerra perroCliente(Minecraft m, int k) {
        if (m.level == null || k >= PERROS.size()) return null;
        return m.level.getEntity(PERROS.get(k).getId()) instanceof com.darkcraft.enemigos.PerroGuerra c ? c : null;
    }

    private static String resumenPerro(Minecraft m, int k) {
        var c = perroCliente(m, k);
        return c == null ? "no esta en el cliente" : com.darkcraft.client.enemigos.AnimadorPerro.de(c).resumen;
    }

    /**
     * El perro de guerra (parte 13g1): como salen en el mundo (el pelo, el jaco y la cadena al azar; sin armas, sin criticos), tres
     * en fila (el pardo con el jaco y la cadena, el gris sin nada y el negro con el jaco) de cerca (de frente, de lado, de espaldas,
     * la cara y el jaco), de noche (los ojos), uno que anda, trota y corre (al galope: mas que el jugador), la alerta (gruñe), la
     * guardia, uno con su IA que se acerca y le rodea (su pelea, en la 13g2: no muerde), los golpes (el tambaleo y el fuerte) y uno
     * que muere (cae de lado, se deshace en ceniza y se va). Capturas {@code cliente_perro<NN>_<que>}; la linea "perro 13g1: ..."
     * dice lo que fallo.
     */
    private static int perro13g1(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        atTicks(t, "Perros: preparar", m -> {
            sueltaTeclas(m);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                if (castillo) {
                    o[0] = 10730.5;
                    o[1] = 298;
                    o[2] = -4214.5;
                } else {
                    // (un suelo llano grande: anda, trota y corre de un lado a otro y, con su IA, viene corriendo desde 11)
                    int x = (int) Math.floor(sp.getX()), z = (int) Math.floor(sp.getZ());
                    o[1] = sueloLlano(lvl, x, z, 10, 14, 8);
                    o[0] = x + 0.5;
                    o[2] = z + 0.5;
                }
                for (var c : PERROS) if (lvl.getEntity(c.getId()) != null) c.discard();
                PERROS.clear();
                sp.teleportTo(lvl, o[0] - 1.5, o[1] + 0.1, o[2], -90F, 8F);
            });
        });
        t += castillo ? 600 : 60;
        atTicks(t, "Perros: en el servidor", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            int[] pelos = new int[3];
            int jaco = 0, cadena = 0;
            boolean bien = true;
            for (int k = 0; k < 40; k++) {
                var p = com.darkcraft.enemigos.Enemigos.PERRO_GUERRA.get().create(lvl);
                p.moveTo(o[0], 400, o[2], 0F, 0F);
                p.finalizeSpawn(lvl, lvl.getCurrentDifficultyAt(p.blockPosition()), net.minecraft.world.entity.MobSpawnType.SPAWN_EGG, null,
                        null);
                pelos[p.pelo()]++;
                if (p.conJaco()) jaco++;
                if (p.conCadena()) cadena++;
                bien &= p.getMainHandItem().isEmpty() && p.getOffhandItem().isEmpty() && !p.criticable() && !p.tieneEscudo()
                        && p.getMaxHealth() == (float) com.darkcraft.enemigos.PerroGuerra.VIDA && "alerta".equals(p.clipDe("alerta"))
                        && !p.getType().getDescription().getString().startsWith("entity.");
                p.discard();
            }
            bien &= pelos[0] > 0 && pelos[1] > 0 && pelos[2] > 0 && jaco > 0 && jaco < 40 && cadena > 0 && cadena < 40;
            log(String.format(java.util.Locale.ROOT, "  perros: de 40, pardos %d, grises %d y negros %d; con el jaco %d y con la cadena %d;"
                            + " \"%s\"%s", pelos[0], pelos[1], pelos[2], jaco, cadena,
                    com.darkcraft.enemigos.Enemigos.PERRO_GUERRA.get().getDescription().getString(), bien ? "" : "  MAL"));
            if (!bien) mal[0]++;
        }));
        t += 10;
        atTicks(t, "Perros: los tres", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            // en fila, mirando al oeste (al jugador): el pardo con el jaco y la cadena, el gris sin nada y el negro con el jaco
            int[] pelo = {com.darkcraft.enemigos.PerroGuerra.PARDO, com.darkcraft.enemigos.PerroGuerra.GRIS,
                    com.darkcraft.enemigos.PerroGuerra.NEGRO};
            for (int k = 0; k < 3; k++) {
                var c = com.darkcraft.enemigos.Enemigos.PERRO_GUERRA.get().create(lvl);
                double x = o[0] + 4.0, z = o[2] - 2.4 + 2.4 * k;
                c.moveTo(x, o[1], z, 90F, 0F);
                c.setYBodyRot(90F);
                c.setYHeadRot(90F);
                c.setNoAi(true);
                lvl.addFreshEntity(c);
                c.preparar(pelo[k], k != 1, k == 0);
                PERROS.add(c);
            }
            sp.teleportTo(lvl, o[0] - 1.6, PERROS.get(0).getY() + 0.1, o[2], -90F, 10F);
            log("  perros: tres en " + (int) o[0] + "," + (int) PERROS.get(0).getY() + "," + (int) o[2]);
        }));
        t += 40;
        atTicks(t, "captura: perros grupo", m -> {
            StringBuilder sb = new StringBuilder("  perros: ");
            for (int k = 0; k < 3; k++) {
                var c = perroCliente(m, k);
                if (c == null) {
                    sb.append("[").append(k).append(": no esta en el cliente] ");
                    mal[0]++;
                    continue;
                }
                sb.append("[").append(k).append(": ").append(c.textura()).append(c.conJaco() ? ", jaco" : "")
                        .append(c.conCadena() ? ", cadena" : "").append("; ").append(resumenPerro(m, k)).append("] ");
            }
            log(sb.toString());
            shot(m, "cliente_perro01_grupo");
        });
        // de cerca: el pardo de frente, de lado (el jaco y la cadena) y de espaldas; la cara; el gris de lado (las costillas) y el negro
        String[] nombres = {"cliente_perro02_frente", "cliente_perro03_lado", "cliente_perro04_espalda", "cliente_perro05_cara",
                "cliente_perro06_gris", "cliente_perro07_negro"};
        for (int k = 0; k < nombres.length; k++) {
            final int kk = k;
            atTicks(t + 10 + k * 20, "Perros: " + nombres[k], m -> server(m, sp -> {
                var c = PERROS.get(kk == 4 ? 1 : kk == 5 ? 2 : 0);
                double x, y, z;
                float yaw, pitch;
                switch (kk) {
                    case 0 -> { x = c.getX() - 2.3; y = c.getY() - 0.2; z = c.getZ() + 0.4; yaw = -100F; pitch = 16F; }
                    case 1 -> { x = c.getX() + 0.1; y = c.getY() - 0.15; z = c.getZ() - 2.6; yaw = 0F; pitch = 14F; }
                    // (el gris, de tres cuartos por detras del pardo: si no, el pardo tapa)
                    case 4 -> { x = c.getX() + 0.6; y = c.getY() - 0.5; z = c.getZ() - 1.25; yaw = 26F; pitch = 20F; }
                    case 2 -> { x = c.getX() + 2.5; y = c.getY() + 0.1; z = c.getZ() - 0.6; yaw = 80F; pitch = 20F; }
                    case 3 -> { x = c.getX() - 2.2; y = c.getY() - 0.52; z = c.getZ() - 0.9; yaw = -57F; pitch = 4F; }
                    default -> { x = c.getX() - 2.2; y = c.getY() - 0.1; z = c.getZ() - 1.4; yaw = -58F; pitch = 16F; }
                }
                sp.teleportTo(sp.serverLevel(), x, y, z, yaw, pitch);
                sp.setYHeadRot(yaw);
            }));
            atTicks(t + 22 + k * 20, "captura: " + nombres[k], m -> shot(m, nombres[kk]));
        }
        t += 10 + nombres.length * 20 + 10;
        // de noche: los ojos
        atTicks(t, "Perros: de noche", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(18000);
            var c = PERROS.get(1);
            sp.teleportTo(sp.serverLevel(), c.getX() - 5.0, c.getY() + 0.6, c.getZ() + 0.2, -90F, 8F);
        }));
        atTicks(t + 20, "captura: perros noche", m -> shot(m, "cliente_perro08_noche"));
        atTicks(t + 26, "Perros: de dia otra vez", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(6000);
            // (el que va a andar, con su IA unos ticks antes: si no, no esta en el suelo y no hace el camino; los otros dos, a un lado:
            // si no, tapaban al que anda)
            PERROS.get(1).setNoAi(false);
            for (int k : new int[]{0, 2}) {
                var c = PERROS.get(k);
                c.teleportTo(o[0] + 12.0, c.getY(), c.getZ());
            }
        }));
        t += 40;
        // el gris anda (al paso), despues trota y despues corre (al galope); la camara al sur, donde va a pasar
        final float[] maxW = {0F, 0F, 0F};
        final double[] desde = new double[3];
        String[] marcha = {"paso", "trote", "galope"};
        double[] velK = {com.darkcraft.enemigos.PerroGuerra.ANDAR_K, 0.8, com.darkcraft.enemigos.PerroGuerra.CORRER_K};
        double[] hasta = {-9.0, 9.0, -12.0}, camX = {-2.0, 3.5, -4.0};
        int[] captura = {36, 30, 16};
        String[] fotos = {"cliente_perro09_paso", "cliente_perro10_trote", "cliente_perro11_galope"};
        for (int j = 0; j < 3; j++) {
            final int jj = j;
            final int tj = t + j * 70;
            atTicks(tj, "Perros: " + marcha[j], m -> server(m, sp -> {
                var c = PERROS.get(1);
                boolean camino = c.getNavigation().moveTo(c.getX() + hasta[jj], c.getY(), c.getZ() + 0.3, velK[jj]);
                log("  perros: " + marcha[jj] + ", el camino " + camino);
                sp.teleportTo(sp.serverLevel(), c.getX() + camX[jj], c.getY() + 0.5, c.getZ() + 5.0, 180F, 14F);
                sp.setYHeadRot(180F);
                desde[0] = c.getX();
                desde[2] = c.getZ();
                desde[1] = sp.serverLevel().getGameTime();
            }));
            for (int k = 4; k <= captura[j] + 8; k += 2) {
                atTicks(tj + k, "· el perro " + marcha[j], m -> {
                    float w = valorResumen(resumenPerro(m, 1), marcha[jj] + " ");
                    if (!Float.isNaN(w)) maxW[jj] = Math.max(maxW[jj], w);
                });
                if (k == captura[j]) atTicks(tj + k, "captura: perro " + marcha[j], m -> shot(m, fotos[jj]));
            }
            atTicks(tj + captura[j] + 10, "Perros: " + marcha[j] + ", lo que ha hecho", m -> {
                log(String.format(java.util.Locale.ROOT, "  perros: %s: %s (lo mas: %.2f)", marcha[jj], resumenPerro(m, 1), maxW[jj]));
                if (!(maxW[jj] > (jj == 2 ? 0.3F : 0.4F))) mal[0]++;
            });
            if (j == 2) atTicks(tj + 18, "Perros: lo que corre", m -> server(m, sp -> {
                var c = PERROS.get(1);
                double seg = Math.max(0.2, (sp.serverLevel().getGameTime() - desde[1]) / 20.0);
                double d = Math.hypot(c.getX() - desde[0], c.getZ() - desde[2]) / seg;
                log(String.format(java.util.Locale.ROOT, "  perros: al galope, %.2f bloques por segundo (en %.2f s del servidor; el jugador"
                        + " corre a 5,6)", d, seg));
                if (d < 4.5) mal[0]++;
            }));
        }
        t += 3 * 70;
        atTicks(t, "Perros: parar", m -> server(m, sp -> {
            var c = PERROS.get(1);
            c.getNavigation().stop();
            c.setNoAi(true);
        }));
        t += 10;
        // la alerta (gruñe) y la guardia
        final int[] ruidos = {0};
        atTicks(t, "Perros: alerta", m -> server(m, sp -> {
            var c = PERROS.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() - 2.6, c.getY() + 0.1, c.getZ() + 1.4, -118F, 12F);
            ruidos[0] = com.darkcraft.enemigos.PerroGuerra.grunidos;
            c.alertar();
        }));
        atTicks(t + 10, "captura: perro alerta", m -> {
            String r = resumenPerro(m, 0);
            log("  perros: la alerta: " + r);
            if (!r.contains(" alerta ")) mal[0]++;
            shot(m, "cliente_perro12_alerta");
        });
        atTicks(t + 40, "captura: perro guardia", m -> {
            var c = perroCliente(m, 0);
            boolean ok = c != null && c.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA;
            log("  perros: en guardia " + ok + "; " + resumenPerro(m, 0));
            if (!ok) mal[0]++;
            shot(m, "cliente_perro13_guardia");
        });
        atTicks(t + 42, "Perros: gruñe", m -> server(m, sp -> {
            int g = com.darkcraft.enemigos.PerroGuerra.grunidos - ruidos[0];
            log("  perros: gruñidos al ponerse alerta: " + g);
            if (g < 1) mal[0]++;
        }));
        t += 50;
        // uno con su IA (el negro) contra el jugador (en supervivencia, sin dano): se acerca corriendo y le rodea (no muerde)
        final double[] minDist = {99};
        final float[] vida = {0F};
        atTicks(t, "Perros: con su IA", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
            sp.setGameMode(GameType.SURVIVAL);
            sp.getAbilities().flying = false;
            sp.onUpdateAbilities();
            sp.setInvulnerable(false);
            sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                    20 * 60, 4, false, false));
            var c = PERROS.get(2);
            c.calmar();
            sp.teleportTo(lvl, c.getX() - 11.0, c.getY() + 0.05, c.getZ(), -90F, 4F);
            sp.setYHeadRot(-90F);
            vida[0] = sp.getHealth();
            c.setNoAi(false);
        }));
        atTicks(t + 4, "Perros: la camara", m -> {
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 6.0;
            // (detras del jugador, que mira al este, hacia el perro: el perro a la derecha; al sureste hay un muro)
            com.darkcraft.client.combate.Camara.poner(-120F, 14F);
        });
        for (int k = 10; k <= 160; k += 5) {
            final int kk = k;
            atTicks(t + k, "· perro con su IA", m -> server(m, sp -> minDist[0] = Math.min(minDist[0], PERROS.get(2).distanceTo(sp))));
            if (k == 60) atTicks(t + 60, "captura: perro se acerca", m -> {
                log("  perros: con su IA: " + resumenPerro(m, 2));
                shot(m, "cliente_perro14_se_acerca");
            });
            if (k == 130) atTicks(t + 130, "captura: perro rodea", m -> {
                log("  perros: rodeando: " + resumenPerro(m, 2));
                shot(m, "cliente_perro15_rodea");
            });
        }
        atTicks(t + 165, "Perros: con su IA, fin", m -> {
            server(m, sp -> {
                var c = PERROS.get(2);
                boolean ok = minDist[0] < 4.0 && sp.getHealth() >= vida[0] - 0.01F;
                log(String.format(java.util.Locale.ROOT, "  perros: con su IA lo mas cerca %.1f (tiene que ser menos de 4), el jugador %.1f"
                        + " de %.1f (no muerde hasta la 13g2)%s", minDist[0], sp.getHealth(), vida[0], ok ? "" : "  MAL"));
                if (!ok) mal[0]++;
                c.setNoAi(true);
                c.getNavigation().stop();
                c.calmar();
                c.hacer("", c.getYRot());
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
            });
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
        });
        t += 175;
        // los golpes: uno flojo le tambalea y uno fuerte, el tambaleo fuerte
        atTicks(t, "Perros: los golpes", m -> server(m, sp -> {
            var c = PERROS.get(0);
            c.calmar();
            c.hacer("", c.getYRot());
            sp.teleportTo(sp.serverLevel(), c.getX() - 2.4, c.getY() + 0.1, c.getZ() + 1.4, -118F, 12F);
            c.hurt(sp.damageSources().playerAttack(sp), 3F);
            String primero = c.accion();
            boolean ok = primero.equals("tambaleo");
            log("  perros: un golpe flojo: \"" + primero + "\"" + (ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        }));
        atTicks(t + 4, "captura: perro tambaleo", m -> shot(m, "cliente_perro16_tambaleo"));
        atTicks(t + 30, "Perros: un golpe fuerte", m -> server(m, sp -> {
            var c = PERROS.get(0);
            c.hurt(sp.damageSources().playerAttack(sp), 10F);
            boolean ok = c.accion().equals("tambaleo_fuerte");
            log("  perros: un golpe fuerte: \"" + c.accion() + "\"" + (ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        }));
        atTicks(t + 34, "captura: perro tambaleo fuerte", m -> shot(m, "cliente_perro17_tambaleo_fuerte"));
        t += 60;
        // uno que muere (el gris): cae de lado, se deshace en ceniza y se va
        atTicks(t, "Perros: muerte", m -> server(m, sp -> {
            var c = PERROS.get(1);
            c.calmar();
            sp.teleportTo(sp.serverLevel(), c.getX() - 2.2, c.getY() + 0.8, c.getZ() - 2.0, -45F, 26F);
            c.hurt(sp.damageSources().playerAttack(sp), 500F);
            log("  perros: el gris, muerto " + c.isDeadOrDying());
        }));
        atTicks(t + 24, "captura: perro cae", m -> {
            log("  perros: muriendo: " + resumenPerro(m, 1));
            shot(m, "cliente_perro18_cae");
        });
        atTicks(t + 52, "captura: perro ceniza", m -> shot(m, "cliente_perro19_ceniza"));
        atTicks(t + 100, "Perros: se ha ido", m -> server(m, sp -> {
            var c = PERROS.get(1);
            boolean fuera = sp.serverLevel().getEntity(c.getId()) == null;
            log("  perros: el muerto ya no esta en el mundo: " + fuera);
            if (!fuera) mal[0]++;
        }));
        t += 110;
        atTicks(t, "Perros: fin", m -> {
            log("perro 13g1: mal " + mal[0]);
            server(m, sp -> {
                for (var c : PERROS) if (sp.serverLevel().getEntity(c.getId()) != null) c.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
            });
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ el caballero gigante (parte 13h1)

    private static final java.util.List<com.darkcraft.enemigos.SoldadoHueco> GIGANTES = new java.util.ArrayList<>();

    private static com.darkcraft.enemigos.SoldadoHueco giganteCliente(Minecraft m, int k) {
        if (m.level == null || k >= GIGANTES.size()) return null;
        return m.level.getEntity(GIGANTES.get(k).getId()) instanceof com.darkcraft.enemigos.SoldadoHueco c ? c : null;
    }

    private static String resumenGigante(Minecraft m, int k) {
        var c = giganteCliente(m, k);
        return c == null ? "no esta en el cliente" : com.darkcraft.client.enemigos.AnimadorHueco.de(c).resumen;
    }

    private static String pasosGigante() {
        return String.format(java.util.Locale.ROOT, "pasos %d, golpes %d, polvo %d, temblor max %.2f",
                com.darkcraft.client.enemigos.PasosGigante.pasosVistos, com.darkcraft.client.enemigos.PasosGigante.golpesVistos,
                com.darkcraft.client.enemigos.PasosGigante.polvo, com.darkcraft.client.enemigos.PasosGigante.temblorMax);
    }

    /**
     * El caballero gigante (parte 13h1): como sale en el mundo (la alabarda, sin escudo, sin criticos, su vida, sus ojos, su
     * tamano y su nombre), uno junto a un soldado hueco (para ver lo grande que es) de cerca (de frente, de lado, de espaldas —la
     * capa—, la cara —el gran yelmo y la corona—), de noche (los ojos), uno que anda (sus pasos: el sonido, el polvo y el temblor de
     * la camara de quien esta cerca) y corre, la alerta (el pisoton), la guardia con la alabarda, uno con su IA que se acerca (no
     * ataca hasta la 13h2), los golpes (con su postura aguanta unos cuantos sin tambalearse) y uno que muere (cae de rodillas, se
     * derrumba —el golpe y la sacudida grande—, se deshace en ceniza y se va). Capturas {@code cliente_gigante<NN>_<que>}; la linea
     * "gigante 13h1: ..." dice lo que fallo.
     */
    private static int gigante13h1(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        atTicks(t, "Gigante: preparar", m -> {
            sueltaTeclas(m);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                if (castillo) {
                    // (el patio de armas: de la puerta del oeste a la gran torre; la estatua, mas al sur)
                    o[0] = 10730.5;
                    o[1] = 298;
                    o[2] = -4214.5;
                } else {
                    int x = (int) Math.floor(sp.getX()), z = (int) Math.floor(sp.getZ());
                    o[1] = sueloLlano(lvl, x, z, 10, 16, 16);
                    o[0] = x + 0.5;
                    o[2] = z + 0.5;
                }
                for (var c : GIGANTES) if (lvl.getEntity(c.getId()) != null) c.discard();
                GIGANTES.clear();
                sp.teleportTo(lvl, o[0] - 1.5, o[1] + 0.1, o[2], -90F, 8F);
            });
        });
        t += castillo ? 600 : 60;
        atTicks(t, "Gigante: en el servidor", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            var g = com.darkcraft.enemigos.Enemigos.CABALLERO_GIGANTE.get().create(lvl);
            g.moveTo(o[0], 400, o[2], 0F, 0F);
            g.finalizeSpawn(lvl, lvl.getCurrentDifficultyAt(g.blockPosition()), net.minecraft.world.entity.MobSpawnType.SPAWN_EGG, null,
                    null);
            boolean bien = g.getMainHandItem().is(com.darkcraft.combate.Armas.ALABARDA.get()) && g.getOffhandItem().isEmpty()
                    && !g.criticable() && !g.tieneEscudo() && g.getMaxHealth() == (float) com.darkcraft.enemigos.CaballeroGigante.VIDA
                    && "dos_".equals(g.estilo()) && "dos_alerta".equals(g.clipDe("alerta")) && g.lleva("yelmo_gigante")
                    && g.lleva("capa") && g.getBbHeight() > 3.9F && Math.abs(g.getEyeHeight() - 3.6F) < 0.05F
                    && !g.getType().getDescription().getString().startsWith("entity.");
            log(String.format(java.util.Locale.ROOT, "  gigante: \"%s\", la alabarda %s, vida %.0f, alto %.2f, los ojos a %.2f, critico %s%s",
                    g.getType().getDescription().getString(), g.getMainHandItem().getHoverName().getString(), g.getMaxHealth(),
                    g.getBbHeight(), g.getEyeHeight(), g.criticable(), bien ? "" : "  MAL"));
            if (!bien) mal[0]++;
            g.discard();
        }));
        t += 10;
        atTicks(t, "Gigante: el gigante y un soldado", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            // mirando al oeste (al jugador): el gigante y, a su lado (al sur), un soldado hueco para ver lo grande que es
            var g = com.darkcraft.enemigos.Enemigos.CABALLERO_GIGANTE.get().create(lvl);
            g.moveTo(o[0] + 8.0, o[1], o[2], 90F, 0F);
            g.setYBodyRot(90F);
            g.setYHeadRot(90F);
            g.setNoAi(true);
            lvl.addFreshEntity(g);
            g.preparar(0);
            GIGANTES.add(g);
            var s = com.darkcraft.enemigos.Enemigos.SOLDADO_HUECO.get().create(lvl);
            s.moveTo(o[0] + 8.0, o[1], o[2] + 2.4, 90F, 0F);
            s.setYBodyRot(90F);
            s.setYHeadRot(90F);
            s.setNoAi(true);
            lvl.addFreshEntity(s);
            s.preparar(com.darkcraft.enemigos.SoldadoHueco.ESPADA);
            GIGANTES.add(s);
            sp.teleportTo(lvl, o[0] - 0.5, g.getY() + 0.3, o[2] + 1.0, -96F, -6F);
            log("  gigante: en " + (int) g.getX() + "," + (int) g.getY() + "," + (int) g.getZ());
        }));
        t += 40;
        atTicks(t, "captura: gigante grupo", m -> {
            var c = giganteCliente(m, 0);
            log("  gigante: " + (c == null ? "no esta en el cliente" : c.textura() + "; " + resumenGigante(m, 0)));
            if (c == null) mal[0]++;
            shot(m, "cliente_gigante01_con_soldado");
        });
        // de cerca: de frente, de tres cuartos, de lado, de espaldas (la capa) y la cara (el gran yelmo y la corona)
        String[] nombres = {"cliente_gigante02_frente", "cliente_gigante03_tres_cuartos", "cliente_gigante04_lado",
                "cliente_gigante05_espalda", "cliente_gigante06_cara"};
        for (int k = 0; k < nombres.length; k++) {
            final int kk = k;
            atTicks(t + 10 + k * 20, "Gigante: " + nombres[k], m -> server(m, sp -> {
                var c = GIGANTES.get(0);
                double x, y, z;
                float yaw, pitch;
                switch (kk) {
                    case 0 -> { x = c.getX() - 5.6; y = c.getY() + 1.2; z = c.getZ(); yaw = -90F; pitch = -2F; }
                    case 1 -> { x = c.getX() - 4.2; y = c.getY() + 1.4; z = c.getZ() - 3.6; yaw = -49F; pitch = -2F; }
                    case 2 -> { x = c.getX() + 0.2; y = c.getY() + 1.3; z = c.getZ() - 5.8; yaw = 0F; pitch = -3F; }
                    case 3 -> { x = c.getX() + 5.0; y = c.getY() + 1.6; z = c.getZ() - 1.6; yaw = 72F; pitch = 0F; }
                    default -> { x = c.getX() - 2.4; y = c.getY() + 2.5; z = c.getZ() + 0.35; yaw = -97F; pitch = 6F; }
                }
                sp.teleportTo(sp.serverLevel(), x, y, z, yaw, pitch);
                sp.setYHeadRot(yaw);
            }));
            atTicks(t + 22 + k * 20, "captura: " + nombres[k], m -> shot(m, nombres[kk]));
        }
        t += 10 + nombres.length * 20 + 10;
        // de noche: los ojos (detras de la vista del gran yelmo)
        atTicks(t, "Gigante: de noche", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(18000);
            var c = GIGANTES.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() - 5.0, c.getY() + 2.4, c.getZ() + 0.3, -90F, 4F);
        }));
        atTicks(t + 30, "captura: gigante noche", m -> shot(m, "cliente_gigante07_noche"));
        atTicks(t + 36, "Gigante: de dia otra vez", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(6000);
            // (el soldado, fuera; el gigante, con su IA unos ticks antes de andar: si no, no esta en el suelo y no hace el camino)
            var s = GIGANTES.get(1);
            s.teleportTo(o[0] - 6.0, s.getY(), o[2] - 6.0);
            GIGANTES.get(0).setNoAi(false);
        }));
        t += 50;
        // anda (la ronda) hacia el norte y corre hacia el sur; la camara al oeste, cerca (el suelo tiembla con cada paso)
        final int[] pasosAntes = {0};
        final double[] desde = new double[3];
        atTicks(t, "Gigante: andar", m -> server(m, sp -> {
            var c = (com.darkcraft.enemigos.CaballeroGigante) GIGANTES.get(0);
            boolean camino = c.getNavigation().moveTo(c.getX(), c.getY(), c.getZ() - 12.0, com.darkcraft.enemigos.CaballeroGigante.ANDAR_K);
            log("  gigante: anda, en el suelo " + c.onGround() + ", el camino " + camino);
            sp.teleportTo(sp.serverLevel(), c.getX() - 7.5, c.getY() + 1.6, c.getZ() - 4.0, -80F, -4F);
            sp.setYHeadRot(-80F);
            pasosAntes[0] = com.darkcraft.client.enemigos.PasosGigante.pasosVistos;
            com.darkcraft.client.enemigos.PasosGigante.temblorMax = 0F;
        }));
        atTicks(t + 50, "captura: gigante andar", m -> {
            String r = resumenGigante(m, 0);
            log("  gigante: andando: " + r);
            if (!(valorResumen(r, "andar ") > 0.2F)) mal[0]++;
            shot(m, "cliente_gigante08_andar");
        });
        atTicks(t + 64, "captura: gigante andar 2", m -> shot(m, "cliente_gigante09_andar_paso"));
        atTicks(t + 140, "Gigante: los pasos", m -> {
            int n = com.darkcraft.client.enemigos.PasosGigante.pasosVistos - pasosAntes[0];
            boolean ok = n >= 4 && com.darkcraft.client.enemigos.PasosGigante.temblorMax > 0.12F
                    && com.darkcraft.client.enemigos.PasosGigante.polvo > 0;
            log("  gigante: andando, " + n + " pasos (" + pasosGigante() + ")" + (ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        });
        t += 150;
        atTicks(t, "Gigante: correr", m -> server(m, sp -> {
            var c = (com.darkcraft.enemigos.CaballeroGigante) GIGANTES.get(0);
            boolean camino = c.getNavigation().moveTo(c.getX(), c.getY(), c.getZ() + 14.0, com.darkcraft.enemigos.CaballeroGigante.CORRER_K);
            log("  gigante: corre, el camino " + camino);
            sp.teleportTo(sp.serverLevel(), c.getX() - 8.5, c.getY() + 1.6, c.getZ() + 6.0, -110F, -4F);
            sp.setYHeadRot(-110F);
            desde[0] = c.getX();
            desde[2] = c.getZ();
            desde[1] = sp.serverLevel().getGameTime();
        }));
        atTicks(t + 30, "captura: gigante correr", m -> {
            String r = resumenGigante(m, 0);
            log("  gigante: corriendo: " + r);
            if (!(valorResumen(r, "correr ") > 0.2F)) mal[0]++;
            shot(m, "cliente_gigante10_correr");
        });
        atTicks(t + 40, "Gigante: lo que corre", m -> server(m, sp -> {
            var c = GIGANTES.get(0);
            double seg = Math.max(0.2, (sp.serverLevel().getGameTime() - desde[1]) / 20.0);
            double d = Math.hypot(c.getX() - desde[0], c.getZ() - desde[2]) / seg;
            log(String.format(java.util.Locale.ROOT, "  gigante: corriendo, %.2f bloques por segundo (en %.2f s del servidor)", d, seg));
            if (d < 3.4) mal[0]++;
        }));
        t += 80;
        atTicks(t, "Gigante: parar", m -> server(m, sp -> {
            var c = GIGANTES.get(0);
            c.getNavigation().stop();
            c.setNoAi(true);
        }));
        t += 10;
        // la alerta (levanta la alabarda y se planta de un pisoton) y la guardia
        final int[] golpesAntes = {0};
        atTicks(t, "Gigante: alerta", m -> server(m, sp -> {
            var c = GIGANTES.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() - 6.0, c.getY() + 1.4, c.getZ() + 2.4, -112F, -2F);
            sp.setYHeadRot(-112F);
            golpesAntes[0] = com.darkcraft.client.enemigos.PasosGigante.golpesVistos
                    + com.darkcraft.client.enemigos.PasosGigante.pisotonesVistos;
            com.darkcraft.client.enemigos.PasosGigante.temblorMax = 0F;
            c.alertar();
        }));
        atTicks(t + 12, "captura: gigante alerta", m -> {
            String r = resumenGigante(m, 0);
            log("  gigante: alerta: " + r);
            if (!r.contains("dos_alerta")) mal[0]++;
            shot(m, "cliente_gigante11_alerta");
        });
        atTicks(t + 40, "captura: gigante guardia", m -> {
            var c = giganteCliente(m, 0);
            int g = com.darkcraft.client.enemigos.PasosGigante.golpesVistos + com.darkcraft.client.enemigos.PasosGigante.pisotonesVistos
                    - golpesAntes[0];
            boolean ok = c != null && c.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA && g >= 1
                    && com.darkcraft.client.enemigos.PasosGigante.temblorMax > 0.15F;
            log("  gigante: en guardia " + (c != null && c.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA) + ", el pisoton "
                    + g + " (" + pasosGigante() + "); " + resumenGigante(m, 0) + (ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
            shot(m, "cliente_gigante12_guardia");
        });
        atTicks(t + 46, "Gigante: guardia, de lado", m -> server(m, sp -> {
            var c = GIGANTES.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() + 0.5, c.getY() + 1.4, c.getZ() - 6.5, -4F, 0F);
        }));
        atTicks(t + 54, "captura: gigante guardia de lado", m -> shot(m, "cliente_gigante13_guardia_lado"));
        t += 64;
        // con su IA contra el jugador (en supervivencia, sin dano: la resistencia): se acerca en guardia (y desde la 13h2, ataca)
        final double[] minDist = {99};
        final float[] vida = {0F};
        atTicks(t, "Gigante: con su IA", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
            sp.setGameMode(GameType.SURVIVAL);
            sp.getAbilities().flying = false;
            sp.onUpdateAbilities();
            sp.setInvulnerable(false);
            sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                    20 * 60, 4, false, false));
            var c = GIGANTES.get(0);
            c.calmar();
            sp.teleportTo(lvl, c.getX() - 12.0, c.getY() + 0.05, c.getZ(), -90F, 4F);
            sp.setYHeadRot(-90F);
            vida[0] = sp.getHealth();
            c.setNoAi(false);
        }));
        atTicks(t + 4, "Gigante: la camara", m -> {
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 6.0;
            com.darkcraft.client.combate.Camara.poner(-118F, 10F);
        });
        for (int k = 10; k <= 200; k += 5) {
            final int kk = k;
            atTicks(t + k, "· gigante con su IA", m -> server(m, sp -> minDist[0] = Math.min(minDist[0], GIGANTES.get(0).distanceTo(sp))));
            if (kk == 70) atTicks(t + 70, "captura: gigante se acerca", m -> {
                log("  gigante: con su IA: " + resumenGigante(m, 0));
                shot(m, "cliente_gigante14_se_acerca");
            });
            if (kk == 170) atTicks(t + 170, "captura: gigante en guardia delante", m -> {
                log("  gigante: delante: " + resumenGigante(m, 0));
                shot(m, "cliente_gigante15_delante");
            });
        }
        atTicks(t + 205, "Gigante: con su IA, fin", m -> {
            server(m, sp -> {
                var c = GIGANTES.get(0);
                boolean ok = minDist[0] < 5.5 && sp.getHealth() >= vida[0] - 0.01F;
                log(String.format(java.util.Locale.ROOT, "  gigante: con su IA lo mas cerca %.1f (tiene que ser menos de 5,5), el jugador %.1f"
                        + " de %.1f (sin dano: la resistencia)%s", minDist[0], sp.getHealth(), vida[0], ok ? "" : "  MAL"));
                if (!ok) mal[0]++;
                c.setNoAi(true);
                c.getNavigation().stop();
                c.calmar();
                c.hacer("", c.getYRot());
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
            });
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
        });
        t += 215;
        // los golpes: con su postura aguanta tres de 10 sin tambalearse; al cuarto, el tambaleo fuerte
        atTicks(t, "Gigante: los golpes", m -> server(m, sp -> {
            var c = GIGANTES.get(0);
            c.calmar();
            c.hacer("", c.getYRot());
            sp.teleportTo(sp.serverLevel(), c.getX() - 6.0, c.getY() + 1.4, c.getZ() + 1.8, -108F, -2F);
            StringBuilder sb = new StringBuilder();
            boolean ok = true;
            for (int k = 0; k < 4; k++) {
                c.invulnerableTime = 0;
                c.hurt(sp.damageSources().playerAttack(sp), 10F);
                String a = c.accion();
                sb.append(k + 1).append(": \"").append(a).append("\" ");
                ok &= k < 3 ? a.isEmpty() : a.equals("tambaleo_fuerte");
            }
            log("  gigante: cuatro golpes de 10: " + sb + (ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        }));
        atTicks(t + 6, "captura: gigante tambaleo", m -> {
            log("  gigante: tambaleandose: " + resumenGigante(m, 0));
            shot(m, "cliente_gigante16_tambaleo");
        });
        t += 40;
        // muere: cae de rodillas, se derrumba (el golpe y la sacudida grande), se deshace en ceniza y se va
        atTicks(t, "Gigante: muerte", m -> server(m, sp -> {
            var c = GIGANTES.get(0);
            c.calmar();
            sp.teleportTo(sp.serverLevel(), c.getX() - 4.6, c.getY() + 2.2, c.getZ() - 4.2, -46F, 22F);
            golpesAntes[0] = com.darkcraft.client.enemigos.PasosGigante.golpesVistos;
            com.darkcraft.client.enemigos.PasosGigante.temblorMax = 0F;
            c.invulnerableTime = 0;
            c.hurt(sp.damageSources().playerAttack(sp), 2000F);
            log("  gigante: muerto " + c.isDeadOrDying());
        }));
        atTicks(t + 18, "captura: gigante de rodillas", m -> shot(m, "cliente_gigante17_de_rodillas"));
        atTicks(t + 36, "captura: gigante cae", m -> {
            log("  gigante: muriendo: " + resumenGigante(m, 0));
            shot(m, "cliente_gigante18_cae");
        });
        atTicks(t + 48, "Gigante: los golpes contra el suelo", m -> {
            int g = com.darkcraft.client.enemigos.PasosGigante.golpesVistos - golpesAntes[0];
            boolean ok = g >= 2 && com.darkcraft.client.enemigos.PasosGigante.temblorMax > 0.4F;
            log("  gigante: al caer, " + g + " golpes contra el suelo (" + pasosGigante() + ")" + (ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        });
        atTicks(t + 66, "captura: gigante ceniza", m -> shot(m, "cliente_gigante19_ceniza"));
        atTicks(t + 120, "Gigante: se ha ido", m -> server(m, sp -> {
            var c = GIGANTES.get(0);
            boolean fuera = sp.serverLevel().getEntity(c.getId()) == null;
            log("  gigante: el muerto ya no esta en el mundo: " + fuera);
            if (!fuera) mal[0]++;
        }));
        t += 130;
        atTicks(t, "Gigante: fin", m -> {
            log("gigante 13h1: mal " + mal[0]);
            server(m, sp -> {
                for (var c : GIGANTES) if (sp.serverLevel().getEntity(c.getId()) != null) c.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
            });
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ la pelea del caballero gigante (parte 13h2)

    private static com.darkcraft.enemigos.CaballeroGigante nuevoGigante(ServerLevel lvl, double x, double y, double z, float yaw,
                                                                        boolean ia) {
        var c = com.darkcraft.enemigos.Enemigos.CABALLERO_GIGANTE.get().create(lvl);
        c.moveTo(x, y, z, yaw, 0F);
        c.setYBodyRot(yaw);
        c.setYHeadRot(yaw);
        c.setNoAi(!ia);
        lvl.addFreshEntity(c);
        c.preparar(0);
        GIGANTES.add(c);
        return c;
    }

    private static String pisotonesGigante() {
        return String.format(java.util.Locale.ROOT, "pisotones %d, la alabarda en el suelo %d, polvo %d, temblor max %.2f",
                com.darkcraft.client.enemigos.PasosGigante.pisotonesVistos, com.darkcraft.client.enemigos.PasosGigante.armazosVistos,
                com.darkcraft.client.enemigos.PasosGigante.polvo, com.darkcraft.client.enemigos.PasosGigante.temblorMax);
    }

    /**
     * La pelea del caballero gigante (parte 13h2): con su IA contra el jugador quieto (sin dano: resistencia), que de vez en cuando
     * le golpea (la primera vez que corta cada golpe, una captura); despues, a mano (sin IA) y al jugador sin la resistencia: el
     * barrido desde 3 (le quita 12 y le aparta), el reves, la tanda (los dos empiezan), el golpe de arriba abajo desde 3,6 (le
     * quita 17; la alabarda se clava en el suelo: el polvo y el temblor en el cliente), la estocada desde 5,6 (se echa adelante y le
     * da), el pisoton desde 1,8 (la onda: le quita 9 y le aparta; el polvo y el temblor), su postura (quieto, un golpe de 40 le
     * tambalea; en lo fuerte de su golpe de arriba abajo, no) y su barrido desviado con el escudo. Capturas
     * {@code cliente_gigpelea<NN>_<que>}; la linea "gigante 13h2: ..." dice lo que fallo.
     */
    private static int gigante13h2(int t0, boolean castillo) {
        int primero = steps.size();
        int fin = gigante13h2Pasos(t0, castillo);
        steps.subList(primero, steps.size()).sort(java.util.Comparator.comparingInt(Step::at));
        return fin;
    }

    private static int gigante13h2Pasos(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        final com.darkcraft.enemigos.CaballeroGigante[] c = new com.darkcraft.enemigos.CaballeroGigante[1];
        final java.util.Set<String> vistos = new java.util.TreeSet<>();
        final float[] vida = {0F};
        atTicks(t, "Gigante (pelea): preparar", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 7.0;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            PELEA_VISTO.clear();
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                for (var x : GIGANTES) if (lvl.getEntity(x.getId()) != null) x.discard();
                GIGANTES.clear();
                if (castillo) {
                    o[0] = 10728.5;
                    o[2] = -4214.5;
                    o[1] = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(o[0]),
                            (int) Math.floor(o[2]));
                } else {
                    int x = (int) Math.floor(sp.getX()), z = (int) Math.floor(sp.getZ());
                    o[1] = sueloLlano(lvl, x, z, 10, 18, 12);
                    o[0] = x + 0.5;
                    o[2] = z + 0.5;
                }
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.setInvulnerable(false);
                conResistencia(sp);
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESCUDO.get()));
                sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 6F);
                sp.setYHeadRot(-90F);
                com.darkcraft.combate.Estados.olvidar(sp);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = com.darkcraft.enemigos.SoldadoHueco.ataques = 0;
                com.darkcraft.enemigos.SoldadoHueco.tambaleos = 0;
                com.darkcraft.combate.Defensa.tambaleos = 0;
            });
        });
        atTicks(t + 20, "Gigante (pelea): el gigante", m -> server(m, sp -> {
            c[0] = nuevoGigante(sp.serverLevel(), o[0] + 10.0, o[1], o[2], 90F, true);
            // (con vida de mas: el jugador le golpea de vez en cuando y despues se le hacen cosas a mano)
            c[0].getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).setBaseValue(2000.0);
            c[0].setHealth(2000F);
            log("  gigante pelea: a 10 del jugador, con su IA");
        }));
        atTicks(t + 24, "Gigante (pelea): la camara de lado", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 7.0;
            com.darkcraft.client.combate.Camara.poner(195F, 12F);
        });
        String[][] golpes = {{"barrido", "cliente_gigpelea01_barrido"}, {"reves", "cliente_gigpelea02_reves"},
                {"golpe", "cliente_gigpelea03_golpe"}, {"estocada", "cliente_gigpelea04_estocada"}, {"pisoton", "cliente_gigpelea05_pisoton"}};
        for (int k = 30; k <= 560; k++) {
            final int kk = k;
            atTicks(t + k, "· gigante pelea libre", m -> {
                var k0 = giganteCliente(m, 0);
                if (k0 == null) return;
                String acc = k0.accion();
                var clip = k0.clipAccion();
                float ta = k0.tAccion(0F);
                if (clip != null && clip.corta != null && com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta >= clip.corta[0]
                        && ta <= clip.corta[1]) {
                    vistos.add(acc);
                    for (String[] g : golpes)
                        if (g[0].equals(acc) && PELEA_VISTO.add("g:" + acc)) {
                            log("  gigante pelea: " + acc + ": " + resumenGigante(m, 0));
                            shot(m, g[1]);
                        }
                }
                if (kk % 90 == 0) pulsa(1);
                if (kk % 60 == 0) server(m, sp -> {
                    if (c[0] != null) log("  gigante pelea: " + pelea(c[0], sp));
                });
            });
        }
        t += 570;
        atTicks(t, "Gigante (pelea): lo de la pelea libre", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  gigante pelea: empezo %d golpes y dio %d (el ultimo: %s); se vieron cortar %s; el"
                            + " jugador se tambaleo %d veces", com.darkcraft.enemigos.SoldadoHueco.ataques,
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, vistos,
                    com.darkcraft.combate.Defensa.tambaleos));
            if (com.darkcraft.enemigos.SoldadoHueco.ataques < 2 || com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || vistos.isEmpty())
                mal[0]++;
        }));
        // a mano: el barrido desde 3, al jugador sin la resistencia (su dano en normal: 12) y le aparta
        final net.minecraft.world.phys.Vec3[] antes = {null, null};
        atTicks(t + 4, "Gigante (pelea): el barrido", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 7.5;
            com.darkcraft.client.combate.Camara.poner(205F, 14F);
            server(m, sp -> {
                enemigoDelante(c[0], sp, o, 3.0);
                sinResistencia(sp);
                vida[0] = sp.getHealth();
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            });
        });
        atTicks(t + 10, "Gigante (pelea): su barrido", m -> server(m, sp -> {
            antes[1] = sp.position();
            c[0].hacer("barrido", c[0].yawHacia(sp));
        }));
        atTicks(t + 10 + 14, "captura: gigante barrido preparado", m -> {
            log("  gigante pelea: el barrido, preparado: " + resumenGigante(m, 0));
            shot(m, "cliente_gigpelea06_barrido_atras");
        });
        atTicks(t + 10 + 20, "captura: gigante barrido corta", m -> shot(m, "cliente_gigpelea07_barrido_corta"));
        atTicks(t + 10 + 50, "Gigante (pelea): lo del barrido", m -> server(m, sp -> {
            float quito = vida[0] - sp.getHealth();
            double aparta = antes[1] == null ? 0 : sp.position().distanceTo(antes[1]);
            log(String.format(java.util.Locale.ROOT, "  gigante pelea: el barrido le quito %.1f al jugador (de %.1f) y le aparto %.2f; dados %d"
                    + " (%s)", quito, vida[0], aparta, com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                    com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("barrido")
                    || quito < 11F || quito > 13F || aparta < 0.5) mal[0]++;
        }));
        t += 10 + 56;
        // el reves solo (de la izquierda a la derecha) y la tanda del barrido y el reves (los dos empiezan)
        atTicks(t, "Gigante (pelea): el reves", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 3.0);
            sinResistencia(sp);
            vida[0] = sp.getHealth();
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            c[0].hacer("reves", c[0].yawHacia(sp));
        }));
        atTicks(t + 9, "captura: gigante reves", m -> {
            log("  gigante pelea: el reves: " + resumenGigante(m, 0));
            shot(m, "cliente_gigpelea08_reves_corta");
        });
        atTicks(t + 40, "Gigante (pelea): lo del reves", m -> server(m, sp -> {
            float quito = vida[0] - sp.getHealth();
            log(String.format(java.util.Locale.ROOT, "  gigante pelea: el reves le quito %.1f; dados %d (%s)", quito,
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("reves")
                    || quito < 9F) mal[0]++;
        }));
        final int[] ataquesAntes = {0};
        atTicks(t + 46, "Gigante (pelea): la tanda", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 3.0);
            conResistencia(sp);
            ataquesAntes[0] = com.darkcraft.enemigos.SoldadoHueco.ataques;
            c[0].golpePrueba("barrido", "reves", sp);
        }));
        atTicks(t + 46 + 44, "Gigante (pelea): lo de la tanda", m -> server(m, sp -> {
            int n = com.darkcraft.enemigos.SoldadoHueco.ataques - ataquesAntes[0];
            log("  gigante pelea: la tanda del barrido y el reves: empezo " + n + " (" + pelea(c[0], sp) + ")");
            if (n < 2) mal[0]++;
        }));
        t += 46 + 50;
        // el golpe de arriba abajo desde 3,6: le quita 17; la alabarda se clava en el suelo (el polvo y el temblor en el cliente)
        final int[] armazosAntes = {0};
        atTicks(t, "Gigante (pelea): el golpe de arriba abajo", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 7.5;
            com.darkcraft.client.combate.Camara.poner(215F, 12F);
            server(m, sp -> {
                enemigoDelante(c[0], sp, o, 3.6);
                sinResistencia(sp);
                vida[0] = sp.getHealth();
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
                armazosAntes[0] = com.darkcraft.client.enemigos.PasosGigante.armazosVistos;
                com.darkcraft.client.enemigos.PasosGigante.temblorMax = 0F;
                c[0].hacer("golpe", c[0].yawHacia(sp));
            });
        });
        atTicks(t + 14, "captura: gigante golpe arriba", m -> {
            log("  gigante pelea: el golpe, arriba: " + resumenGigante(m, 0));
            shot(m, "cliente_gigpelea09_golpe_arriba");
        });
        atTicks(t + 30, "captura: gigante golpe clavado", m -> {
            log("  gigante pelea: el golpe, clavado: " + resumenGigante(m, 0) + "; " + pisotonesGigante());
            shot(m, "cliente_gigpelea10_golpe_clavado");
        });
        atTicks(t + 44, "Gigante (pelea): lo del golpe", m -> {
            int a = com.darkcraft.client.enemigos.PasosGigante.armazosVistos - armazosAntes[0];
            float tiembla = com.darkcraft.client.enemigos.PasosGigante.temblorMax;
            server(m, sp -> {
                float quito = vida[0] - sp.getHealth();
                log(String.format(java.util.Locale.ROOT, "  gigante pelea: el golpe le quito %.1f (de %.1f); dados %d (%s); la alabarda en el"
                                + " suelo %d, temblor %.2f", quito, vida[0], com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                        com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, a, tiembla));
                if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("golpe")
                        || quito < 15F || a < 1 || tiembla < 0.3F) mal[0]++;
            });
        });
        t += 56;
        // la estocada desde 5,6: se echa adelante (2,4) y le da
        atTicks(t, "Gigante (pelea): la estocada", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 5.6);
            conResistencia(sp);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            antes[0] = c[0].position();
            c[0].hacer("estocada", c[0].yawHacia(sp));
        }));
        atTicks(t + 12, "captura: gigante estocada recogida", m -> shot(m, "cliente_gigpelea11_estocada_recogida"));
        atTicks(t + 18, "captura: gigante estocada", m -> {
            log("  gigante pelea: la estocada: " + resumenGigante(m, 0));
            shot(m, "cliente_gigpelea12_estocada");
        });
        atTicks(t + 40, "Gigante (pelea): lo de la estocada", m -> server(m, sp -> {
            double ade = antes[0] == null ? 0 : c[0].position().distanceTo(antes[0]);
            log(String.format(java.util.Locale.ROOT, "  gigante pelea: la estocada desde 5,6: se echo adelante %.2f; dados %d (%s)", ade,
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("estocada")
                    || ade < 1.6) mal[0]++;
        }));
        t += 50;
        // el pisoton desde 1,8: la onda le quita 9 y le aparta; el polvo y el temblor en el cliente
        final int[] pisotonesAntes = {0};
        atTicks(t, "Gigante (pelea): el pisoton", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 7.0;
            com.darkcraft.client.combate.Camara.poner(230F, 16F);
            server(m, sp -> {
                enemigoDelante(c[0], sp, o, 1.8);
                sinResistencia(sp);
                vida[0] = sp.getHealth();
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
                antes[1] = sp.position();
                pisotonesAntes[0] = com.darkcraft.client.enemigos.PasosGigante.pisotonesVistos;
                com.darkcraft.client.enemigos.PasosGigante.temblorMax = 0F;
                c[0].hacer("pisoton", c[0].yawHacia(sp));
            });
        });
        atTicks(t + 12, "captura: gigante pisoton rodilla", m -> {
            log("  gigante pelea: el pisoton, la rodilla arriba: " + resumenGigante(m, 0));
            shot(m, "cliente_gigpelea13_pisoton_rodilla");
        });
        atTicks(t + 18, "captura: gigante pisoton", m -> shot(m, "cliente_gigpelea14_pisoton_onda"));
        atTicks(t + 36, "Gigante (pelea): lo del pisoton", m -> {
            int n = com.darkcraft.client.enemigos.PasosGigante.pisotonesVistos - pisotonesAntes[0];
            float tiembla = com.darkcraft.client.enemigos.PasosGigante.temblorMax;
            server(m, sp -> {
                float quito = vida[0] - sp.getHealth();
                double aparta = antes[1] == null ? 0 : sp.position().distanceTo(antes[1]);
                log(String.format(java.util.Locale.ROOT, "  gigante pelea: el pisoton le quito %.1f y le aparto %.2f; dados %d (%s); en el"
                                + " cliente %d pisotones, temblor %.2f", quito, aparta, com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                        com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, n, tiembla));
                if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("pisoton")
                        || quito < 7.5F || aparta < 0.5 || n < 1 || tiembla < 0.4F) mal[0]++;
            });
        });
        t += 46;
        // su postura: quieto, un golpe de 40 le tambalea; en lo fuerte de su golpe de arriba abajo, otro de 40 no
        final String[] tamb = {"", ""};
        atTicks(t, "Gigante (pelea): un golpe quieto", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 3.4);
            conResistencia(sp);
            c[0].invulnerableTime = 0;
            c[0].hurt(sp.damageSources().playerAttack(sp), 40F);
            tamb[0] = c[0].accion();
        }));
        atTicks(t + 4, "captura: gigante tambaleo", m -> shot(m, "cliente_gigpelea15_tambaleo"));
        atTicks(t + 75, "Gigante (pelea): un golpe en su golpe", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 3.6);
            c[0].hacer("golpe", c[0].yawHacia(sp));
        }));
        atTicks(t + 75 + 12, "Gigante (pelea): el golpe en medio", m -> server(m, sp -> {
            c[0].invulnerableTime = 0;
            c[0].hurt(sp.damageSources().playerAttack(sp), 40F);
            tamb[1] = c[0].accion();
            boolean ok = tamb[0].equals("tambaleo_fuerte") && tamb[1].equals("golpe");
            log("  gigante pelea: quieto, un golpe de 40: \"" + tamb[0] + "\"; preparando su golpe, otro: \"" + tamb[1] + "\""
                    + (ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        }));
        t += 75 + 60;
        // su barrido, desviado con el escudo del jugador al empezar la guardia justo antes de que le llegue
        final long[] barrido = {0};
        atTicks(t, "Gigante (pelea): su barrido, al escudo", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 3.0);
            conResistencia(sp);
            c[0].hacer("barrido", c[0].yawHacia(sp));
            barrido[0] = sp.level().getGameTime();
            com.darkcraft.combate.Defensa.desviados = 0;
            com.darkcraft.enemigos.SoldadoHueco.desviados = 0;
        }));
        for (int k = 1; k <= 26; k++)
            atTicks(t + k, "· la guardia del jugador", m -> server(m, sp -> {
                // (la guardia con el escudo, 2 ticks antes de que el barrido le llegue —corta desde 0,90 s—: dentro de las del desvio)
                if (barrido[0] == 0 || sp.isUsingItem() || sp.level().getGameTime() < barrido[0] + 17) return;
                var e = com.darkcraft.combate.Combate.de(sp);
                double ahora = sp.level().getGameTime();
                e.puedeParar = true;
                e.guardiaDesde = ahora;
                e.ultimaGuardia = ahora;
                sp.startUsingItem(net.minecraft.world.InteractionHand.OFF_HAND);
            }));
        for (int k = 18; k <= 44; k++)
            atTicks(t + k, "· desviado", m -> {
                var k0 = giganteCliente(m, 0);
                if (k0 != null && "desviado".equals(k0.accion()) && k0.tAccion(0F) > 0.25F && PELEA_VISTO.add("g:desviado")) {
                    log("  gigante pelea: desviado: " + resumenGigante(m, 0));
                    shot(m, "cliente_gigpelea16_desviado");
                    server(m, sp -> sp.stopUsingItem());
                }
            });
        atTicks(t + 48, "Gigante (pelea): lo del desvio", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  gigante pelea: desviados (el jugador) %d, (el gigante) %d; %s",
                    com.darkcraft.combate.Defensa.desviados, com.darkcraft.enemigos.SoldadoHueco.desviados, pelea(c[0], sp)));
            if (com.darkcraft.combate.Defensa.desviados < 1 || com.darkcraft.enemigos.SoldadoHueco.desviados < 1) mal[0]++;
            sp.stopUsingItem();
        }));
        t += 60;
        atTicks(t, "Gigante (pelea): fin", m -> {
            server(m, sp -> {
                for (var x : GIGANTES) if (sp.serverLevel().getEntity(x.getId()) != null) x.discard();
                GIGANTES.clear();
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
                sp.getFoodData().setFoodLevel(20);
                sp.setHealth(sp.getMaxHealth());
                sp.clearFire();
                com.darkcraft.combate.Estados.olvidar(sp);
            });
            log("gigante 13h2: mal " + mal[0]);
            com.darkcraft.client.combate.Fijar.soltar();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ el Segador (parte 13i1)

    private static final java.util.List<com.darkcraft.enemigos.SoldadoHueco> SEGADORES = new java.util.ArrayList<>();

    private static com.darkcraft.enemigos.SoldadoHueco segadorCliente(Minecraft m, int k) {
        if (m.level == null || k >= SEGADORES.size()) return null;
        return m.level.getEntity(SEGADORES.get(k).getId()) instanceof com.darkcraft.enemigos.SoldadoHueco c ? c : null;
    }

    private static String resumenSegador(Minecraft m, int k) {
        var c = segadorCliente(m, k);
        return c == null ? "no esta en el cliente" : com.darkcraft.client.enemigos.AnimadorHueco.de(c).resumen;
    }

    /**
     * El Segador (parte 13i1): como sale en el mundo (la guadana, sin escudo, recibe criticos, su vida y su nombre), uno junto a un
     * aldeano enloquecido (lo alto que es) de cerca (de frente, de tres cuartos, de lado, de espaldas —la coroza— y la cara —el saco,
     * los ojos que arden, la boca cosida, el sombrero—), de noche (los ojos), uno que anda (con la guadana al hombro) y corre (la
     * coroza se va hacia atras), la alerta (levanta la guadana y llama a los suyos) y la guardia, uno con su IA que se acerca (no
     * ataca hasta la 13i2), los golpes (con su postura aguanta uno de 10 sin tambalearse; al segundo, el tambaleo fuerte) y uno que
     * muere (se deshace en ceniza y se va). Capturas {@code cliente_segador<NN>_<que>}; la linea "segador 13i1: ..." dice lo que
     * fallo.
     */
    private static int segador13i1(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        atTicks(t, "Segador: preparar", m -> {
            sueltaTeclas(m);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                if (castillo) {
                    // (el patio de armas: de la puerta del oeste a la gran torre)
                    o[0] = 10730.5;
                    o[1] = 298;
                    o[2] = -4214.5;
                } else {
                    int x = (int) Math.floor(sp.getX()), z = (int) Math.floor(sp.getZ());
                    o[1] = sueloLlano(lvl, x, z, 10, 16, 16);
                    o[0] = x + 0.5;
                    o[2] = z + 0.5;
                }
                for (var c : SEGADORES) if (lvl.getEntity(c.getId()) != null) c.discard();
                SEGADORES.clear();
                sp.teleportTo(lvl, o[0] - 1.5, o[1] + 0.1, o[2], -90F, 8F);
            });
        });
        t += castillo ? 600 : 60;
        atTicks(t, "Segador: en el servidor", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            var g = com.darkcraft.enemigos.Enemigos.SEGADOR.get().create(lvl);
            g.moveTo(o[0], 400, o[2], 0F, 0F);
            g.finalizeSpawn(lvl, lvl.getCurrentDifficultyAt(g.blockPosition()), net.minecraft.world.entity.MobSpawnType.SPAWN_EGG, null,
                    null);
            boolean bien = g.getMainHandItem().is(com.darkcraft.combate.Armas.GUADANA.get()) && g.getOffhandItem().isEmpty()
                    && g.criticable() && !g.tieneEscudo() && g.getMaxHealth() == (float) com.darkcraft.enemigos.Segador.VIDA
                    && "".equals(g.estilo()) && "alerta".equals(g.clipDe("alerta")) && g.getBbHeight() > 1.95F
                    && !g.getType().getDescription().getString().startsWith("entity.");
            log(String.format(java.util.Locale.ROOT, "  segador: \"%s\", la guadana \"%s\", vida %.0f, alto %.2f, critico %s%s",
                    g.getType().getDescription().getString(), g.getMainHandItem().getHoverName().getString(), g.getMaxHealth(),
                    g.getBbHeight(), g.criticable(), bien ? "" : "  MAL"));
            if (!bien) mal[0]++;
            g.discard();
        }));
        t += 10;
        atTicks(t, "Segador: el segador y un aldeano", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            // mirando al oeste (al jugador): el segador y, a su lado (al sur), un aldeano enloquecido
            var g = com.darkcraft.enemigos.Enemigos.SEGADOR.get().create(lvl);
            g.moveTo(o[0] + 6.0, o[1], o[2], 90F, 0F);
            g.setYBodyRot(90F);
            g.setYHeadRot(90F);
            g.setNoAi(true);
            lvl.addFreshEntity(g);
            g.preparar(0);
            SEGADORES.add(g);
            var a = com.darkcraft.enemigos.Enemigos.ALDEANO_ENLOQUECIDO.get().create(lvl);
            a.moveTo(o[0] + 6.0, o[1], o[2] + 2.2, 90F, 0F);
            a.setYBodyRot(90F);
            a.setYHeadRot(90F);
            a.setNoAi(true);
            lvl.addFreshEntity(a);
            a.preparar(com.darkcraft.enemigos.AldeanoEnloquecido.CUCHILLA, com.darkcraft.enemigos.AldeanoEnloquecido.PARDO, true, false);
            SEGADORES.add(a);
            sp.teleportTo(lvl, o[0] + 0.6, g.getY() + 0.25, o[2] + 1.0, -96F, -6F);
            log("  segador: en " + (int) g.getX() + "," + (int) g.getY() + "," + (int) g.getZ());
        }));
        t += 40;
        atTicks(t, "captura: segador grupo", m -> {
            var c = segadorCliente(m, 0);
            log("  segador: " + (c == null ? "no esta en el cliente" : c.textura() + "; " + resumenSegador(m, 0)));
            if (c == null) mal[0]++;
            shot(m, "cliente_segador01_con_aldeano");
        });
        // de cerca: de frente, de tres cuartos, de lado, de espaldas (la coroza) y la cara (el saco y los ojos, bajo el ala)
        String[] nombres = {"cliente_segador02_frente", "cliente_segador03_tres_cuartos", "cliente_segador04_lado",
                "cliente_segador05_espalda", "cliente_segador06_cara"};
        for (int k = 0; k < nombres.length; k++) {
            final int kk = k;
            atTicks(t + 10 + k * 20, "Segador: " + nombres[k], m -> server(m, sp -> {
                var c = SEGADORES.get(0);
                double x, y, z;
                float yaw, pitch;
                switch (kk) {
                    case 0 -> { x = c.getX() - 3.6; y = c.getY() + 0.6; z = c.getZ(); yaw = -90F; pitch = -4F; }
                    case 1 -> { x = c.getX() - 2.8; y = c.getY() + 0.7; z = c.getZ() - 2.4; yaw = -49F; pitch = -4F; }
                    case 2 -> { x = c.getX() + 0.2; y = c.getY() + 0.6; z = c.getZ() - 3.8; yaw = 0F; pitch = -4F; }
                    case 3 -> { x = c.getX() + 3.2; y = c.getY() + 0.7; z = c.getZ() - 1.0; yaw = 72F; pitch = 2F; }
                    default -> { x = c.getX() - 1.25; y = c.getY() + 0.12; z = c.getZ() + 0.18; yaw = -97F; pitch = -12F; }
                }
                sp.teleportTo(sp.serverLevel(), x, y, z, yaw, pitch);
                sp.setYHeadRot(yaw);
            }));
            atTicks(t + 22 + k * 20, "captura: " + nombres[k], m -> shot(m, nombres[kk]));
        }
        t += 10 + nombres.length * 20 + 10;
        // de noche: los ojos que arden por los agujeros del saco
        atTicks(t, "Segador: de noche", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(18000);
            var c = SEGADORES.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() - 2.6, c.getY() + 0.3, c.getZ() + 0.3, -90F, -6F);
        }));
        atTicks(t + 30, "captura: segador noche", m -> shot(m, "cliente_segador07_noche"));
        atTicks(t + 36, "Segador: de dia otra vez", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(6000);
            // (el aldeano, fuera; el segador, con su IA unos ticks antes de andar: si no, no esta en el suelo y no hace el camino)
            var a = SEGADORES.get(1);
            a.teleportTo(o[0] - 6.0, a.getY(), o[2] - 6.0);
            SEGADORES.get(0).setNoAi(false);
        }));
        t += 50;
        // anda (la ronda, con la guadana al hombro) hacia el norte y corre hacia el sur
        final double[] desde = new double[3];
        atTicks(t, "Segador: andar", m -> server(m, sp -> {
            var c = (com.darkcraft.enemigos.Segador) SEGADORES.get(0);
            boolean camino = c.getNavigation().moveTo(c.getX(), c.getY(), c.getZ() - 9.0, com.darkcraft.enemigos.Segador.ANDAR_K);
            log("  segador: anda, en el suelo " + c.onGround() + ", el camino " + camino);
            sp.teleportTo(sp.serverLevel(), c.getX() - 4.6, c.getY() + 0.9, c.getZ() - 3.0, -80F, 0F);
            sp.setYHeadRot(-80F);
        }));
        atTicks(t + 40, "captura: segador andar", m -> {
            String r = resumenSegador(m, 0);
            log("  segador: andando: " + r);
            if (!(valorResumen(r, "andar ") > 0.2F)) mal[0]++;
            shot(m, "cliente_segador08_andar");
        });
        atTicks(t + 52, "Segador: andar, de espaldas", m -> server(m, sp -> {
            var c = SEGADORES.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() + 3.0, c.getY() + 0.8, c.getZ() + 2.4, 130F, 6F);
        }));
        atTicks(t + 60, "captura: segador andar de espaldas", m -> shot(m, "cliente_segador09_andar_coroza"));
        t += 100;
        final float[] capaCorriendo = {Float.NaN};
        atTicks(t, "Segador: correr", m -> server(m, sp -> {
            var c = (com.darkcraft.enemigos.Segador) SEGADORES.get(0);
            boolean camino = c.getNavigation().moveTo(c.getX(), c.getY(), c.getZ() + 14.0, com.darkcraft.enemigos.Segador.CORRER_K);
            log("  segador: corre, el camino " + camino);
            sp.teleportTo(sp.serverLevel(), c.getX() - 6.0, c.getY() + 1.0, c.getZ() + 5.0, -110F, -2F);
            sp.setYHeadRot(-110F);
            desde[0] = c.getX();
            desde[2] = c.getZ();
            desde[1] = sp.serverLevel().getGameTime();
        }));
        atTicks(t + 26, "captura: segador correr", m -> {
            String r = resumenSegador(m, 0);
            capaCorriendo[0] = capaAbajo(r);
            log("  segador: corriendo: " + r);
            if (!(valorResumen(r, "correr ") > 0.2F)) mal[0]++;
            shot(m, "cliente_segador10_correr");
        });
        atTicks(t + 36, "Segador: lo que corre", m -> server(m, sp -> {
            var c = SEGADORES.get(0);
            double seg = Math.max(0.2, (sp.serverLevel().getGameTime() - desde[1]) / 20.0);
            double d = Math.hypot(c.getX() - desde[0], c.getZ() - desde[2]) / seg;
            boolean ok = d >= 3.0 && capaCorriendo[0] > 8F;
            log(String.format(java.util.Locale.ROOT, "  segador: corriendo, %.2f bloques por segundo (en %.2f s del servidor), la coroza"
                    + " %.0f grados atras%s", d, seg, capaCorriendo[0], ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        }));
        t += 70;
        atTicks(t, "Segador: parar", m -> server(m, sp -> {
            var c = SEGADORES.get(0);
            c.getNavigation().stop();
            c.setNoAi(true);
        }));
        t += 10;
        // la alerta (levanta la guadana y llama a los suyos) y la guardia
        atTicks(t, "Segador: alerta", m -> server(m, sp -> {
            var c = SEGADORES.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() - 4.2, c.getY() + 0.6, c.getZ() + 1.6, -112F, -6F);
            sp.setYHeadRot(-112F);
            c.alertar();
        }));
        atTicks(t + 12, "captura: segador alerta", m -> {
            String r = resumenSegador(m, 0);
            log("  segador: alerta: " + r);
            if (!r.contains("alerta")) mal[0]++;
            shot(m, "cliente_segador11_alerta");
        });
        atTicks(t + 40, "captura: segador guardia", m -> {
            var c = segadorCliente(m, 0);
            boolean ok = c != null && c.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA;
            log("  segador: en guardia " + ok + "; " + resumenSegador(m, 0) + (ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
            shot(m, "cliente_segador12_guardia");
        });
        atTicks(t + 46, "Segador: guardia, de lado", m -> server(m, sp -> {
            var c = SEGADORES.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() + 0.4, c.getY() + 0.7, c.getZ() - 4.6, -4F, 0F);
        }));
        atTicks(t + 54, "captura: segador guardia de lado", m -> shot(m, "cliente_segador13_guardia_lado"));
        t += 64;
        // con su IA contra el jugador (en supervivencia, sin dano: la resistencia): se acerca en guardia (y desde la 13i2, ataca)
        final double[] minDist = {99};
        final float[] vida = {0F};
        atTicks(t, "Segador: con su IA", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
            sp.setGameMode(GameType.SURVIVAL);
            sp.getAbilities().flying = false;
            sp.onUpdateAbilities();
            sp.setInvulnerable(false);
            sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                    20 * 60, 4, false, false));
            var c = SEGADORES.get(0);
            c.calmar();
            sp.teleportTo(lvl, c.getX() - 10.0, c.getY() + 0.05, c.getZ(), -90F, 4F);
            sp.setYHeadRot(-90F);
            vida[0] = sp.getHealth();
            c.setNoAi(false);
        }));
        atTicks(t + 4, "Segador: la camara", m -> {
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 5.0;
            com.darkcraft.client.combate.Camara.poner(-118F, 8F);
        });
        for (int k = 10; k <= 160; k += 5) {
            final int kk = k;
            atTicks(t + k, "· segador con su IA", m -> server(m, sp -> minDist[0] = Math.min(minDist[0], SEGADORES.get(0).distanceTo(sp))));
            if (kk == 60) atTicks(t + 60, "captura: segador se acerca", m -> {
                log("  segador: con su IA: " + resumenSegador(m, 0));
                shot(m, "cliente_segador14_se_acerca");
            });
            if (kk == 140) atTicks(t + 140, "captura: segador en guardia delante", m -> {
                log("  segador: delante: " + resumenSegador(m, 0));
                shot(m, "cliente_segador15_delante");
            });
        }
        atTicks(t + 165, "Segador: con su IA, fin", m -> {
            server(m, sp -> {
                var c = SEGADORES.get(0);
                boolean ok = minDist[0] < 4.5 && sp.getHealth() >= vida[0] - 0.01F;
                log(String.format(java.util.Locale.ROOT, "  segador: con su IA lo mas cerca %.1f (tiene que ser menos de 4,5), el jugador %.1f"
                        + " de %.1f (sin dano: la resistencia)%s", minDist[0], sp.getHealth(), vida[0], ok ? "" : "  MAL"));
                if (!ok) mal[0]++;
                c.setNoAi(true);
                c.getNavigation().stop();
                c.calmar();
                c.hacer("", c.getYRot());
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
            });
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
        });
        t += 175;
        // los golpes: con su postura aguanta uno de 10 sin tambalearse; al segundo, el tambaleo fuerte
        atTicks(t, "Segador: los golpes", m -> server(m, sp -> {
            var c = SEGADORES.get(0);
            c.calmar();
            // (vuelve a donde estaba al principio, mirando al oeste: con su IA se fue hacia el jugador y en la build 222 el
            // jugador quedo metido en un bloque —la captura salio negra—)
            c.teleportTo(o[0] + 6.0, o[1], o[2]);
            c.setYRot(90F);
            c.setYBodyRot(90F);
            c.setYHeadRot(90F);
            c.hacer("", 90F);
            sp.teleportTo(sp.serverLevel(), o[0] + 1.6, o[1] + 0.7, o[2] + 1.4, -108F, -4F);
            StringBuilder sb = new StringBuilder();
            boolean ok = true;
            for (int k = 0; k < 2; k++) {
                c.invulnerableTime = 0;
                c.hurt(sp.damageSources().playerAttack(sp), 10F);
                String a = c.accion();
                sb.append(k + 1).append(": \"").append(a).append("\" ");
                ok &= k < 1 ? a.isEmpty() : a.equals("tambaleo_fuerte");
            }
            log("  segador: dos golpes de 10: " + sb + (ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        }));
        atTicks(t + 6, "captura: segador tambaleo", m -> {
            log("  segador: tambaleandose: " + resumenSegador(m, 0));
            shot(m, "cliente_segador16_tambaleo");
        });
        t += 40;
        // muere: cae, se deshace en ceniza y se va
        atTicks(t, "Segador: muerte", m -> server(m, sp -> {
            var c = SEGADORES.get(0);
            c.calmar();
            sp.teleportTo(sp.serverLevel(), c.getX() - 3.2, c.getY() + 1.6, c.getZ() - 3.0, -46F, 24F);
            c.invulnerableTime = 0;
            c.hurt(sp.damageSources().playerAttack(sp), 2000F);
            log("  segador: muerto " + c.isDeadOrDying());
        }));
        atTicks(t + 26, "captura: segador cae", m -> {
            log("  segador: muriendo: " + resumenSegador(m, 0));
            shot(m, "cliente_segador17_cae");
        });
        atTicks(t + 50, "captura: segador ceniza", m -> shot(m, "cliente_segador18_ceniza"));
        atTicks(t + 110, "Segador: se ha ido", m -> server(m, sp -> {
            var c = SEGADORES.get(0);
            boolean fuera = sp.serverLevel().getEntity(c.getId()) == null;
            log("  segador: el muerto ya no esta en el mundo: " + fuera);
            if (!fuera) mal[0]++;
        }));
        t += 120;
        atTicks(t, "Segador: fin", m -> {
            log("segador 13i1: mal " + mal[0]);
            server(m, sp -> {
                for (var c : SEGADORES) if (sp.serverLevel().getEntity(c.getId()) != null) c.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
            });
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ la pelea del perro de guerra (parte 13g2)

    private static com.darkcraft.enemigos.PerroGuerra nuevoPerro(ServerLevel lvl, double x, double y, double z, float yaw, int pelo,
                                                                boolean ia) {
        var c = com.darkcraft.enemigos.Enemigos.PERRO_GUERRA.get().create(lvl);
        c.moveTo(x, y, z, yaw, 0F);
        c.setYBodyRot(yaw);
        c.setYHeadRot(yaw);
        c.setNoAi(!ia);
        lvl.addFreshEntity(c);
        c.preparar(pelo, pelo != com.darkcraft.enemigos.PerroGuerra.GRIS, pelo == com.darkcraft.enemigos.PerroGuerra.PARDO);
        PERROS.add(c);
        return c;
    }

    /**
     * La pelea del perro de guerra (parte 13g2): el pardo con su IA contra el jugador quieto (sin dano: resistencia), que de vez en
     * cuando le golpea (la primera vez que muerde cada golpe, una captura); despues, a mano (sin IA) y al jugador sin la
     * resistencia: el mordisco (le quita 4,5 y el veneno se le acumula), tres mordiscos (salta el veneno: le va quitando vida), la
     * tanda del mordisco y la dentellada (dos), la sacudida (dos: la mordida y el tiron; un golpe en medio no le tambalea), el salto
     * desde 4 (se echa adelante, le da y le aparta) y su mordisco desviado con el escudo; y un rato con su IA el negro. Capturas
     * {@code cliente_perpelea<NN>_<que>}; la linea "perro 13g2: ..." dice lo que fallo.
     */
    private static int perro13g2(int t0, boolean castillo) {
        int primero = steps.size();
        int fin = perro13g2Pasos(t0, castillo);
        steps.subList(primero, steps.size()).sort(java.util.Comparator.comparingInt(Step::at));
        return fin;
    }

    private static int perro13g2Pasos(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        final com.darkcraft.enemigos.PerroGuerra[] c = new com.darkcraft.enemigos.PerroGuerra[2];
        final java.util.Set<String> vistos = new java.util.TreeSet<>();
        final float[] vida = {0F};
        atTicks(t, "Perros (pelea): preparar", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 6.5;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            PELEA_VISTO.clear();
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                for (var x : PERROS) if (lvl.getEntity(x.getId()) != null) x.discard();
                PERROS.clear();
                if (castillo) {
                    o[0] = 10730.5;
                    o[2] = -4214.5;
                    o[1] = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(o[0]),
                            (int) Math.floor(o[2]));
                } else {
                    int x = (int) Math.floor(sp.getX()), z = (int) Math.floor(sp.getZ());
                    o[1] = sueloLlano(lvl, x, z, 10, 14, 8);
                    o[0] = x + 0.5;
                    o[2] = z + 0.5;
                }
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.setInvulnerable(false);
                conResistencia(sp);
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESCUDO.get()));
                sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 6F);
                sp.setYHeadRot(-90F);
                com.darkcraft.combate.Estados.olvidar(sp);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = com.darkcraft.enemigos.SoldadoHueco.ataques = 0;
                com.darkcraft.enemigos.SoldadoHueco.tambaleos = 0;
                com.darkcraft.combate.Defensa.tambaleos = 0;
            });
        });
        atTicks(t + 20, "Perros (pelea): el pardo", m -> server(m, sp -> {
            c[0] = nuevoPerro(sp.serverLevel(), o[0] + 9.0, o[1], o[2], 90F, com.darkcraft.enemigos.PerroGuerra.PARDO, true);
            // (con vida de mas: el jugador le golpea de vez en cuando y despues se le hacen cosas a mano)
            c[0].getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).setBaseValue(200.0);
            c[0].setHealth(200F);
            log("  perro pelea: el pardo a 9 del jugador, con su IA");
        }));
        atTicks(t + 24, "Perros (pelea): la camara de lado", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 6.5;
            com.darkcraft.client.combate.Camara.poner(190F, 12F);
        });
        String[][] golpes = {{"mordisco", "cliente_perpelea01_mordisco"}, {"dentellada", "cliente_perpelea02_dentellada"},
                {"sacudida", "cliente_perpelea03_sacudida"}, {"salto", "cliente_perpelea04_salto"}};
        for (int k = 30; k <= 470; k++) {
            final int kk = k;
            atTicks(t + k, "· perro pelea libre", m -> {
                var k0 = perroCliente(m, 0);
                if (k0 == null) return;
                String acc = k0.accion();
                var clip = k0.clipAccion();
                float ta = k0.tAccion(0F);
                if (clip != null && clip.corta != null && com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta >= clip.corta[0]
                        && ta <= clip.corta[1]) {
                    vistos.add(acc);
                    for (String[] g : golpes)
                        if (g[0].equals(acc) && PELEA_VISTO.add("p:" + acc)) {
                            log("  perro pelea: " + acc + ": " + resumenPerro(m, 0));
                            shot(m, g[1]);
                        }
                }
                if (kk % 90 == 0) pulsa(1);
                if (kk % 40 == 0) server(m, sp -> {
                    if (c[0] != null) log("  perro pelea: " + pelea(c[0], sp));
                });
            });
        }
        t += 480;
        atTicks(t, "Perros (pelea): lo de la pelea libre", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  perro pelea: empezo %d golpes y dio %d (el ultimo: %s); se vieron morder %s; el"
                            + " jugador se tambaleo %d veces", com.darkcraft.enemigos.SoldadoHueco.ataques,
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, vistos,
                    com.darkcraft.combate.Defensa.tambaleos));
            if (com.darkcraft.enemigos.SoldadoHueco.ataques < 2 || com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || vistos.isEmpty())
                mal[0]++;
        }));
        // a mano: el mordisco, al jugador sin la resistencia (su dano en normal: 4,5) y el veneno que se le acumula (34)
        atTicks(t + 4, "Perros (pelea): el mordisco", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 5.0;
            com.darkcraft.client.combate.Camara.poner(200F, 10F);
            server(m, sp -> {
                enemigoDelante(c[0], sp, o, 1.6);
                sinResistencia(sp);
                com.darkcraft.combate.Estados.olvidar(sp);
                vida[0] = sp.getHealth();
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            });
        });
        atTicks(t + 10, "Perros (pelea): su mordisco", m -> server(m, sp -> c[0].hacer("mordisco", c[0].yawHacia(sp))));
        atTicks(t + 16, "captura: perro mordisco", m -> {
            log("  perro pelea: el mordisco: " + resumenPerro(m, 0));
            shot(m, "cliente_perpelea05_mordisco_cerca");
        });
        atTicks(t + 36, "Perros (pelea): lo del mordisco", m -> server(m, sp -> {
            float quito = vida[0] - sp.getHealth();
            float veneno = com.darkcraft.combate.Estados.acumulado(sp, com.darkcraft.combate.Estados.Efecto.VENENO);
            log(String.format(java.util.Locale.ROOT, "  perro pelea: el mordisco le quito %.1f al jugador (de %.1f); el veneno acumulado %.0f;"
                            + " dados %d (%s)", quito, vida[0], veneno, com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                    com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("mordisco")
                    || quito < 4.0F || quito > 5.0F || veneno < 30F) mal[0]++;
        }));
        t += 44;
        // tres mordiscos: salta el veneno (le va quitando medio corazon cada segundo)
        final int[] venenoAntes = {0};
        final float[] vidaVeneno = {0F};
        atTicks(t, "Perros (pelea): el veneno", m -> server(m, sp -> {
            conResistencia(sp);
            sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
            sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                    20 * 900, 1, false, false));
            // (sin curarse solo: con la comida llena y saturado se curaba mas deprisa de lo que le quita el veneno)
            sp.getFoodData().setFoodLevel(16);
            sp.getFoodData().setSaturation(0F);
            com.darkcraft.combate.Estados.olvidar(sp);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            venenoAntes[0] = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.VENENO, 0);
        }));
        for (int k = 0; k < 3; k++)
            atTicks(t + 4 + 22 * k, "Perros (pelea): mordisco " + (k + 1), m -> server(m, sp -> {
                enemigoDelante(c[0], sp, o, 1.6);
                c[0].hacer("mordisco", c[0].yawHacia(sp));
            }));
        atTicks(t + 4 + 22 * 2 + 20, "Perros (pelea): envenenado", m -> server(m, sp -> {
            sp.setHealth(sp.getMaxHealth());
            vidaVeneno[0] = sp.getHealth();
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
        }));
        atTicks(t + 4 + 22 * 2 + 24, "captura: veneno", m -> shot(m, "cliente_perpelea06_veneno"));
        atTicks(t + 4 + 22 * 2 + 80, "Perros (pelea): lo del veneno", m -> server(m, sp -> {
            int salto = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.VENENO, 0) - venenoAntes[0];
            boolean activo = com.darkcraft.combate.Estados.activo(sp, com.darkcraft.combate.Estados.Efecto.VENENO);
            float quito = vidaVeneno[0] - sp.getHealth();
            log(String.format(java.util.Locale.ROOT, "  perro pelea: tres mordiscos: el veneno salto %d veces, activo %s; en 3 s le quito %.1f",
                    salto, activo, quito));
            if (salto < 1 || !activo || quito < 0.4F) mal[0]++;
            conResistencia(sp);
            com.darkcraft.combate.Estados.olvidar(sp);
        }));
        t += 4 + 22 * 2 + 90;
        // la tanda: el mordisco y la dentellada
        atTicks(t, "Perros (pelea): la tanda", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 1.6);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            c[0].golpePrueba("mordisco", "dentellada", sp);
        }));
        atTicks(t + 13, "captura: perro dentellada", m -> {
            log("  perro pelea: la dentellada: " + resumenPerro(m, 0));
            shot(m, "cliente_perpelea07_dentellada_cerca");
        });
        atTicks(t + 34, "Perros (pelea): lo de la tanda", m -> server(m, sp -> {
            log("  perro pelea: la tanda: dados " + com.darkcraft.enemigos.SoldadoHueco.golpesDados + " ("
                    + com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe + ")");
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 2 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("dentellada"))
                mal[0]++;
        }));
        t += 40;
        // la sacudida: dos (la mordida y el tiron); un golpe de 8 en medio no le tambalea; quieto, si
        final boolean[] tamb = {false, false};
        atTicks(t, "Perros (pelea): la sacudida", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 1.4);
            com.darkcraft.combate.Estados.olvidar(sp);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            c[0].hacer("sacudida", c[0].yawHacia(sp));
        }));
        atTicks(t + 13, "captura: perro sacudida", m -> {
            log("  perro pelea: la sacudida: " + resumenPerro(m, 0));
            shot(m, "cliente_perpelea08_sacudida_cerca");
        });
        atTicks(t + 14, "Perros (pelea): un golpe mientras sacude", m -> server(m, sp -> {
            c[0].hurt(sp.damageSources().playerAttack(sp), 8F);
            tamb[1] = !"sacudida".equals(c[0].accion());
        }));
        atTicks(t + 36, "Perros (pelea): lo de la sacudida", m -> server(m, sp -> {
            log("  perro pelea: la sacudida: dados " + com.darkcraft.enemigos.SoldadoHueco.golpesDados + " ("
                    + com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe + "); un golpe en medio le tambaleo " + tamb[1]);
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 2 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("sacudida")
                    || tamb[1]) mal[0]++;
        }));
        atTicks(t + 40, "Perros (pelea): un golpe quieto", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 2.4);
            c[0].hurt(sp.damageSources().playerAttack(sp), 4F);
            tamb[0] = c[0].accion().startsWith("tambaleo");
            log("  perro pelea: quieto, un golpe de 4 le tambaleo " + tamb[0] + " (" + c[0].accion() + ")");
            if (!tamb[0]) mal[0]++;
        }));
        t += 70;
        // el salto desde 4: se echa adelante, le da y le aparta
        final net.minecraft.world.phys.Vec3[] antes = {null, null};
        atTicks(t, "Perros (pelea): el salto", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 6.5;
            com.darkcraft.client.combate.Camara.poner(195F, 8F);
            server(m, sp -> {
                enemigoDelante(c[0], sp, o, 4.0);
                com.darkcraft.combate.Estados.olvidar(sp);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
                antes[0] = c[0].position();
                antes[1] = sp.position();
                c[0].hacer("salto", c[0].yawHacia(sp));
            });
        });
        atTicks(t + 10, "captura: perro salto", m -> {
            log("  perro pelea: el salto: " + resumenPerro(m, 0));
            shot(m, "cliente_perpelea09_salto_aire");
        });
        atTicks(t + 13, "captura: perro salto muerde", m -> shot(m, "cliente_perpelea10_salto_muerde"));
        atTicks(t + 40, "Perros (pelea): lo del salto", m -> server(m, sp -> {
            double ade = antes[0] == null ? 0 : c[0].position().distanceTo(antes[0]);
            double aparta = antes[1] == null ? 0 : sp.position().distanceTo(antes[1]);
            log(String.format(java.util.Locale.ROOT, "  perro pelea: el salto desde 4: se echo adelante %.2f; dados %d (%s); al jugador le"
                            + " aparto %.2f", ade, com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                    com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, aparta));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("salto")
                    || ade < 1.8 || aparta < 0.3) mal[0]++;
        }));
        t += 50;
        // el salto atras: recula (1,2) de cara a el
        final net.minecraft.world.phys.Vec3[] atras = {null};
        atTicks(t, "Perros (pelea): el salto atras", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 1.8);
            atras[0] = c[0].position();
            c[0].hacer("paso_atras", c[0].yawHacia(sp));
        }));
        atTicks(t + 6, "captura: perro salto atras", m -> shot(m, "cliente_perpelea13_salto_atras"));
        atTicks(t + 16, "Perros (pelea): lo del salto atras", m -> server(m, sp -> {
            double d = atras[0] == null ? 0 : c[0].position().distanceTo(atras[0]);
            log(String.format(java.util.Locale.ROOT, "  perro pelea: el salto atras: reculo %.2f (a %.1f del jugador)", d, c[0].distanceTo(sp)));
            if (d < 0.8) mal[0]++;
        }));
        t += 22;
        // su mordisco, desviado con el escudo del jugador al empezar la guardia: desviado
        final long[] mordisco = {0};
        atTicks(t, "Perros (pelea): su mordisco, al escudo", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 1.6);
            c[0].hacer("mordisco", c[0].yawHacia(sp));
            mordisco[0] = sp.level().getGameTime();
            com.darkcraft.combate.Defensa.desviados = 0;
            com.darkcraft.enemigos.SoldadoHueco.desviados = 0;
        }));
        for (int k = 1; k <= 12; k++)
            atTicks(t + k, "· la guardia del jugador", m -> server(m, sp -> {
                // (la guardia con el escudo, 2 ticks antes de que muerda —a los 0,25 s—: dentro de las del desvio)
                if (mordisco[0] == 0 || sp.isUsingItem() || sp.level().getGameTime() < mordisco[0] + 3) return;
                var e = com.darkcraft.combate.Combate.de(sp);
                double ahora = sp.level().getGameTime();
                e.puedeParar = true;
                e.guardiaDesde = ahora;
                e.ultimaGuardia = ahora;
                sp.startUsingItem(net.minecraft.world.InteractionHand.OFF_HAND);
            }));
        for (int k = 8; k <= 30; k++)
            atTicks(t + k, "· desviado", m -> {
                var k0 = perroCliente(m, 0);
                if (k0 != null && "desviado".equals(k0.accion()) && k0.tAccion(0F) > 0.2F && PELEA_VISTO.add("p:desviado")) {
                    log("  perro pelea: desviado: " + resumenPerro(m, 0));
                    shot(m, "cliente_perpelea11_desviado");
                    server(m, sp -> sp.stopUsingItem());
                }
            });
        atTicks(t + 34, "Perros (pelea): lo del desvio", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  perro pelea: desviados (el jugador) %d, (el perro) %d; %s",
                    com.darkcraft.combate.Defensa.desviados, com.darkcraft.enemigos.SoldadoHueco.desviados, pelea(c[0], sp)));
            if (com.darkcraft.combate.Defensa.desviados < 1 || com.darkcraft.enemigos.SoldadoHueco.desviados < 1) mal[0]++;
            sp.stopUsingItem();
        }));
        t += 44;
        // y un rato de pelea con su IA el negro, desde 8
        atTicks(t, "Perros (pelea): el negro con su IA", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 6.5;
            com.darkcraft.client.combate.Camara.poner(190F, 12F);
            server(m, sp -> {
                c[0].discard();
                c[1] = nuevoPerro(sp.serverLevel(), o[0] + 8.0, o[1], o[2], 90F, com.darkcraft.enemigos.PerroGuerra.NEGRO, false);
                enemigoDelante(c[1], sp, o, 8.0);
                c[1].setNoAi(false);
                com.darkcraft.enemigos.SoldadoHueco.ataques = 0;
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            });
        });
        for (int k = 6; k <= 246; k++) {
            final int kk = k;
            atTicks(t + k, "· perro negro", m -> {
                var k1 = perroCliente(m, 1);
                if (k1 == null) return;
                String acc = k1.accion();
                var clip = k1.clipAccion();
                float ta = k1.tAccion(0F);
                if (clip != null && clip.corta != null && com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta >= clip.corta[0]
                        && ta <= clip.corta[1]) {
                    vistos.add("negro:" + acc);
                    if (PELEA_VISTO.add("p1:golpe")) {
                        log("  perro pelea: el negro, " + acc + ": " + resumenPerro(m, 1));
                        shot(m, "cliente_perpelea12_negro_" + acc);
                    }
                }
                if (kk % 60 == 0) server(m, sp -> log("  perro pelea (negro): " + pelea(c[1], sp)));
            });
        }
        t += 250;
        atTicks(t, "Perros (pelea): fin", m -> {
            server(m, sp -> {
                log(String.format(java.util.Locale.ROOT, "  perro pelea: el negro empezo %d golpes y dio %d (%s); se vieron morder %s",
                        com.darkcraft.enemigos.SoldadoHueco.ataques, com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                        com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, vistos));
                if (com.darkcraft.enemigos.SoldadoHueco.ataques < 1) mal[0]++;
                for (var x : PERROS) if (sp.serverLevel().getEntity(x.getId()) != null) x.discard();
                PERROS.clear();
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
                sp.getFoodData().setFoodLevel(20);
                sp.setHealth(sp.getMaxHealth());
                sp.clearFire();
                com.darkcraft.combate.Estados.olvidar(sp);
            });
            log("perro 13g2: mal " + mal[0]);
            com.darkcraft.client.combate.Fijar.soltar();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ la pelea del verdugo (parte 13f2a)

    private static com.darkcraft.enemigos.Verdugo nuevoVerdugo(ServerLevel lvl, double x, double z, float yaw, int variante, int capucha,
                                                               boolean ia) {
        var c = com.darkcraft.enemigos.Enemigos.VERDUGO.get().create(lvl);
        int y = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(x),
                (int) Math.floor(z));
        c.moveTo(x, y, z, yaw, 0F);
        c.setYBodyRot(yaw);
        c.setYHeadRot(yaw);
        c.setNoAi(!ia);
        lvl.addFreshEntity(c);
        c.preparar(variante, capucha);
        VERDUGOS.add(c);
        return c;
    }

    /** Pone al jugador en {@code o} mirando al este y al enemigo a mano delante de el (al este, a {@code d}), quieto, mirandole. */
    private static void enemigoDelante(com.darkcraft.enemigos.SoldadoHueco c, ServerPlayer sp, double[] o, double d) {
        sp.teleportTo(sp.serverLevel(), o[0], o[1] + 0.05, o[2], -90F, 6F);
        sp.setYHeadRot(-90F);
        sp.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        c.setNoAi(true);
        c.getNavigation().stop();
        c.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        c.setHealth(c.getMaxHealth());
        c.moveTo(sp.getX() + d, sp.getY(), sp.getZ(), 90F, 0F);
        c.hacer("", 90F);
        c.setYRot(90F);
        c.setYBodyRot(90F);
        c.setYHeadRot(90F);
        c.cubrir(false);
    }

    /**
     * La pelea del verdugo (parte 13f2a): el del hacha con su IA contra el jugador quieto (sin dano: resistencia), que de vez en
     * cuando le golpea (la primera vez que corta cada golpe, una captura); despues, a mano (sin IA): el golpe del verdugo al jugador
     * sin la resistencia (su dano: 14; arriba, clavada en el suelo), la sangre (tres hachazos: salta la hemorragia), lo fuerte de sus
     * golpes (un golpe de 20 le tambalea quieto y no en el golpe del verdugo), el arrastre desde 4,6 (las chispas, se echa adelante
     * y le da), el barrido (le aparta), la tanda del hachazo y el reves y su hachazo desviado con el escudo (dos_desviado, abierto) y
     * el critico de frente; y un rato con su IA el de la espada. Capturas {@code cliente_verpelea<NN>_<que>}; la linea "verdugo
     * 13f2a: ..." dice lo que fallo.
     */
    private static int verdugo13f2a(int t0, boolean castillo) {
        int primero = steps.size();
        int fin = verdugo13f2aPasos(t0, castillo);
        steps.subList(primero, steps.size()).sort(java.util.Comparator.comparingInt(Step::at));
        return fin;
    }

    private static int verdugo13f2aPasos(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        final com.darkcraft.enemigos.Verdugo[] c = new com.darkcraft.enemigos.Verdugo[2];
        final java.util.Set<String> vistos = new java.util.TreeSet<>();
        final float[] vida = {0F};
        atTicks(t, "Verdugos (pelea): preparar", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 7.0;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            PELEA_VISTO.clear();
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                for (var x : VERDUGOS) if (lvl.getEntity(x.getId()) != null) x.discard();
                VERDUGOS.clear();
                o[0] = castillo ? 10730.5 : Math.floor(sp.getX()) + 0.5;
                o[2] = castillo ? -4214.5 : Math.floor(sp.getZ()) + 0.5;
                o[1] = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(o[0]),
                        (int) Math.floor(o[2]));
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.setInvulnerable(false);
                conResistencia(sp);
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESCUDO.get()));
                sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 6F);
                sp.setYHeadRot(-90F);
                com.darkcraft.combate.Estados.olvidar(sp);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = com.darkcraft.enemigos.SoldadoHueco.parados = 0;
                com.darkcraft.enemigos.SoldadoHueco.rotas = com.darkcraft.enemigos.SoldadoHueco.desviados = 0;
                com.darkcraft.enemigos.SoldadoHueco.tambaleos = com.darkcraft.enemigos.SoldadoHueco.avisos = 0;
                com.darkcraft.enemigos.SoldadoHueco.ataques = com.darkcraft.enemigos.SoldadoHueco.arrastres = 0;
                com.darkcraft.combate.Defensa.parados = com.darkcraft.combate.Defensa.desviados = 0;
                com.darkcraft.combate.Defensa.tambaleos = com.darkcraft.combate.Defensa.rotas = 0;
            });
        });
        // el del hacha, con su IA, a 7 al este
        atTicks(t + 20, "Verdugos (pelea): el del hacha", m -> server(m, sp -> {
            c[0] = nuevoVerdugo(sp.serverLevel(), o[0] + 7.0, o[2], 90F, com.darkcraft.enemigos.Verdugo.HACHA_V,
                    com.darkcraft.enemigos.Verdugo.NEGRA, true);
            log("  verdugo pelea: uno del hacha a 7 del jugador, con su IA");
        }));
        atTicks(t + 24, "Verdugos (pelea): la camara de lado", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 7.5;
            com.darkcraft.client.combate.Camara.poner(190F, 12F);
        });
        // la pelea libre: 24 s; cada tick se mira lo que hace (la primera vez que corta cada golpe, una captura)
        String[][] golpes = {{"tajo", "cliente_verpelea01_tajo"}, {"reves", "cliente_verpelea02_reves"},
                {"ejecucion", "cliente_verpelea03_ejecucion"}, {"barrido", "cliente_verpelea04_barrido"},
                {"arrastre", "cliente_verpelea05_arrastre"}};
        for (int k = 30; k <= 510; k++) {
            final int kk = k;
            atTicks(t + k, "· verdugo pelea libre", m -> {
                var k0 = verdugoCliente(m, 0);
                if (k0 == null) return;
                String acc = k0.accion();
                var clip = k0.clipAccion();
                float ta = k0.tAccion(0F);
                if (clip != null && clip.corta != null && com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta >= clip.corta[0]
                        && ta <= clip.corta[1]) {
                    vistos.add(acc);
                    for (String[] g : golpes)
                        if (g[0].equals(acc) && PELEA_VISTO.add("v:" + acc)) {
                            log("  verdugo pelea: " + acc + ": " + resumenVerdugo(m, 0));
                            shot(m, g[1]);
                        }
                }
                if (kk % 90 == 0) pulsa(1);
                if (kk % 40 == 0) server(m, sp -> {
                    if (c[0] != null) log("  verdugo pelea: " + pelea(c[0], sp) + "; el jugador: " + com.darkcraft.combate.Combate.de(sp).clip);
                });
            });
        }
        t += 520;
        atTicks(t, "Verdugos (pelea): lo de la pelea libre", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  verdugo pelea: empezo %d golpes y dio %d (el ultimo: %s); se vieron cortar %s;"
                            + " el jugador se tambaleo %d veces; el verdugo se tambaleo %d; arrastrando, %d ticks",
                    com.darkcraft.enemigos.SoldadoHueco.ataques, com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                    com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, vistos, com.darkcraft.combate.Defensa.tambaleos,
                    com.darkcraft.enemigos.SoldadoHueco.tambaleos, com.darkcraft.enemigos.SoldadoHueco.arrastres));
            if (com.darkcraft.enemigos.SoldadoHueco.ataques < 2 || com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || vistos.isEmpty())
                mal[0]++;
        }));
        // a mano: el golpe del verdugo, al jugador sin la resistencia (su dano en normal: 14 de los 20)
        atTicks(t + 4, "Verdugos (pelea): el golpe del verdugo", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 6.0;
            com.darkcraft.client.combate.Camara.poner(200F, 10F);
            server(m, sp -> {
                enemigoDelante(c[0], sp, o, 2.3);
                sinResistencia(sp);
                com.darkcraft.combate.Estados.olvidar(sp);
                vida[0] = sp.getHealth();
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            });
        });
        atTicks(t + 10, "Verdugos (pelea): su golpe", m -> server(m, sp -> c[0].hacer("ejecucion", c[0].yawHacia(sp))));
        atTicks(t + 26, "captura: verdugo arriba", m -> {
            log("  verdugo pelea: el golpe del verdugo, arriba: " + resumenVerdugo(m, 0));
            shot(m, "cliente_verpelea06_ejecucion_arriba");
        });
        atTicks(t + 38, "captura: verdugo clavada", m -> {
            log("  verdugo pelea: clavada: " + resumenVerdugo(m, 0));
            shot(m, "cliente_verpelea07_clavada");
        });
        atTicks(t + 60, "Verdugos (pelea): lo del golpe", m -> {
            String r = resumenVerdugo(m, 0);
            server(m, sp -> {
                float quito = vida[0] - sp.getHealth();
                float sangre = com.darkcraft.combate.Estados.acumulado(sp, com.darkcraft.combate.Estados.Efecto.SANGRE);
                log(String.format(java.util.Locale.ROOT, "  verdugo pelea: el golpe del verdugo le quito %.1f al jugador (de %.1f); la"
                                + " sangre acumulada %.0f; dados %d (%s); en el cliente %s", quito, vida[0], sangre,
                        com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, r));
                if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("ejecucion")
                        || quito < 13.4F || quito > 14.6F || sangre < 30F) mal[0]++;
                conResistencia(sp);
                com.darkcraft.combate.Estados.olvidar(sp);
            });
        });
        t += 70;
        // la sangre: tres hachazos seguidos (40 cada uno) y salta la hemorragia
        final int[] sangraAntes = {0};
        atTicks(t, "Verdugos (pelea): la sangre", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 2.2);
            com.darkcraft.combate.Estados.olvidar(sp);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            sangraAntes[0] = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.SANGRE, 0);
        }));
        for (int k = 0; k < 3; k++) {
            final int kk = k;
            atTicks(t + 6 + 40 * k, "Verdugos (pelea): hachazo " + (k + 1), m -> server(m, sp -> {
                enemigoDelante(c[0], sp, o, 2.2);
                c[0].hacer("tajo", c[0].yawHacia(sp));
            }));
            if (k == 2) atTicks(t + 6 + 40 * k + 17, "captura: verdugo sangre", m -> shot(m, "cliente_verpelea08_sangre"));
        }
        atTicks(t + 140, "Verdugos (pelea): lo de la sangre", m -> server(m, sp -> {
            int salto = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.SANGRE, 0) - sangraAntes[0];
            log(String.format(java.util.Locale.ROOT, "  verdugo pelea: tres hachazos: dados %d (%s); la hemorragia salto %d veces",
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, salto));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 3 || salto < 1) mal[0]++;
            conResistencia(sp);
        }));
        t += 150;
        // lo fuerte de sus golpes: un golpe de 20 le tambalea quieto (su postura es 12) y no en el golpe del verdugo (26,4)
        final boolean[] tamb = {false, false};
        atTicks(t, "Verdugos (pelea): un golpe quieto", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 2.6);
            c[0].hurt(sp.damageSources().playerAttack(sp), 20F);
            tamb[0] = c[0].accion().startsWith("tambaleo");
            log("  verdugo pelea: quieto, un golpe de 20: " + pelea(c[0], sp));
        }));
        atTicks(t + 40, "Verdugos (pelea): su golpe otra vez", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 2.6);
            c[0].hacer("ejecucion", c[0].yawHacia(sp));
        }));
        atTicks(t + 54, "Verdugos (pelea): un golpe mientras ataca", m -> server(m, sp -> {
            c[0].hurt(sp.damageSources().playerAttack(sp), 20F);
            tamb[1] = !"ejecucion".equals(c[0].accion());
            log("  verdugo pelea: atacando, un golpe de 20: " + pelea(c[0], sp));
            if (!tamb[0] || tamb[1]) mal[0]++;
        }));
        t += 110;
        // el arrastre desde 4,6: las chispas por el suelo, se echa adelante y le da
        final net.minecraft.world.phys.Vec3[] antes = {null, null};
        atTicks(t, "Verdugos (pelea): el arrastre", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 7.0;
            com.darkcraft.client.combate.Camara.poner(195F, 10F);
            server(m, sp -> {
                enemigoDelante(c[0], sp, o, 4.6);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
                com.darkcraft.enemigos.SoldadoHueco.arrastres = 0;
            });
        });
        atTicks(t + 6, "Verdugos (pelea): su arrastre", m -> server(m, sp -> {
            antes[0] = c[0].position();
            c[0].hacer("arrastre", c[0].yawHacia(sp));
        }));
        atTicks(t + 6 + 16, "captura: verdugo arrastra", m -> {
            log("  verdugo pelea: arrastrando: " + resumenVerdugo(m, 0));
            shot(m, "cliente_verpelea09_arrastra");
        });
        atTicks(t + 6 + 25, "captura: verdugo arrastre sube", m -> shot(m, "cliente_verpelea10_arrastre_sube"));
        atTicks(t + 60, "Verdugos (pelea): lo del arrastre", m -> server(m, sp -> {
            double ade = antes[0] == null ? 0 : c[0].position().distanceTo(antes[0]);
            log(String.format(java.util.Locale.ROOT, "  verdugo pelea: el arrastre desde 4,6: se echo adelante %.2f (ahora a %.1f); dados %d"
                            + " (%s); arrastrando, %d ticks", ade, c[0].distanceTo(sp), com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                    com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, com.darkcraft.enemigos.SoldadoHueco.arrastres));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("arrastre")
                    || ade < 2.0 || com.darkcraft.enemigos.SoldadoHueco.arrastres < 5) mal[0]++;
        }));
        t += 70;
        // el barrido (le aparta)
        atTicks(t, "Verdugos (pelea): el barrido", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 6.0;
            com.darkcraft.client.combate.Camara.poner(200F, 10F);
            server(m, sp -> {
                enemigoDelante(c[0], sp, o, 2.1);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
                antes[1] = sp.position();
                c[0].hacer("barrido", c[0].yawHacia(sp));
            });
        });
        atTicks(t + 15, "captura: verdugo barrido", m -> {
            log("  verdugo pelea: el barrido: " + resumenVerdugo(m, 0));
            shot(m, "cliente_verpelea11_barrido");
        });
        atTicks(t + 40, "Verdugos (pelea): lo del barrido", m -> server(m, sp -> {
            double aparta = antes[1] == null ? 0 : sp.position().distanceTo(antes[1]);
            log(String.format(java.util.Locale.ROOT, "  verdugo pelea: el barrido: dados %d (%s); al jugador le aparto %.2f",
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, aparta));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("barrido")
                    || aparta < 0.3) mal[0]++;
        }));
        t += 50;
        // la tanda: el hachazo y el reves que le sigue
        atTicks(t, "Verdugos (pelea): la tanda", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 2.3);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            c[0].golpePrueba("tajo", "reves", sp);
        }));
        atTicks(t + 30, "captura: verdugo reves", m -> {
            log("  verdugo pelea: el reves: " + resumenVerdugo(m, 0));
            shot(m, "cliente_verpelea12_reves");
        });
        atTicks(t + 56, "Verdugos (pelea): lo de la tanda", m -> server(m, sp -> {
            log("  verdugo pelea: la tanda: dados " + com.darkcraft.enemigos.SoldadoHueco.golpesDados + " ("
                    + com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe + "); " + pelea(c[0], sp));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 2 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("reves"))
                mal[0]++;
        }));
        t += 62;
        // su hachazo, desviado con el escudo del jugador al empezar la guardia: dos_desviado (abierto) y el critico de frente
        final long[] tajo = {0};
        atTicks(t, "Verdugos (pelea): su hachazo", m -> server(m, sp -> {
            c[0].getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).setBaseValue(200.0);
            enemigoDelante(c[0], sp, o, 2.3);
            c[0].hacer("tajo", c[0].yawHacia(sp));
            tajo[0] = sp.level().getGameTime();
            com.darkcraft.combate.Defensa.desviados = 0;
            com.darkcraft.enemigos.SoldadoHueco.desviados = 0;
        }));
        for (int k = 1; k <= 18; k++)
            atTicks(t + k, "· la guardia del jugador", m -> server(m, sp -> {
                // (la guardia con el escudo, 2 ticks antes de que corte el hachazo —a los 0,7 s—: dentro de las del desvio)
                if (tajo[0] == 0 || sp.isUsingItem() || sp.level().getGameTime() < tajo[0] + 12) return;
                var e = com.darkcraft.combate.Combate.de(sp);
                double ahora = sp.level().getGameTime();
                e.puedeParar = true;
                e.guardiaDesde = ahora;
                e.ultimaGuardia = ahora;
                sp.startUsingItem(net.minecraft.world.InteractionHand.OFF_HAND);
            }));
        final boolean[] abierto = {false};
        for (int k = 16; k <= 36; k++)
            atTicks(t + k, "· desviado", m -> {
                var k0 = verdugoCliente(m, 0);
                if (k0 != null && "desviado".equals(k0.accion()) && k0.tAccion(0F) > 0.35F && PELEA_VISTO.add("v:desviado")) {
                    log("  verdugo pelea: desviado: " + resumenVerdugo(m, 0) + "; abierto " + k0.abierto());
                    abierto[0] = k0.abierto() && resumenVerdugo(m, 0).contains("dos_desviado");
                    shot(m, "cliente_verpelea13_desviado");
                    server(m, sp -> sp.stopUsingItem());
                }
            });
        atTicks(t + 28, "Verdugos (pelea): el critico", m -> pulsa(1));
        atTicks(t + 50, "captura: verdugo critico", m -> shot(m, "cliente_verpelea14_critico"));
        atTicks(t + 52, "Verdugos (pelea): lo del desvio", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  verdugo pelea: desviados (el jugador) %d, (el verdugo) %d; abierto %s; %s",
                    com.darkcraft.combate.Defensa.desviados, com.darkcraft.enemigos.SoldadoHueco.desviados, abierto[0], pelea(c[0], sp)));
            if (com.darkcraft.combate.Defensa.desviados < 1 || com.darkcraft.enemigos.SoldadoHueco.desviados < 1 || !abierto[0]) mal[0]++;
            if (!c[0].enCritico()) {
                log("  verdugo pelea: no esta recibiendo el critico");
                mal[0]++;
            }
            sp.stopUsingItem();
        }));
        t += 150;
        // y un rato de pelea con su IA el de la espada, desde 6
        atTicks(t, "Verdugos (pelea): el de la espada con su IA", m -> server(m, sp -> {
            c[0].discard();
            c[1] = nuevoVerdugo(sp.serverLevel(), o[0] + 6.0, o[2], 90F, com.darkcraft.enemigos.Verdugo.ESPADA_V,
                    com.darkcraft.enemigos.Verdugo.ROJA, false);
            enemigoDelante(c[1], sp, o, 6.0);
            c[1].setNoAi(false);
            com.darkcraft.enemigos.SoldadoHueco.ataques = 0;
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
        }));
        for (int k = 6; k <= 286; k++) {
            final int kk = k;
            atTicks(t + k, "· verdugo de la espada", m -> {
                var k1 = verdugoCliente(m, 1);
                if (k1 == null) return;
                String acc = k1.accion();
                var clip = k1.clipAccion();
                float ta = k1.tAccion(0F);
                if (clip != null && clip.corta != null && com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta >= clip.corta[0]
                        && ta <= clip.corta[1]) {
                    vistos.add("espada:" + acc);
                    if (PELEA_VISTO.add("v1:golpe")) {
                        log("  verdugo pelea: el de la espada, " + acc + ": " + resumenVerdugo(m, 1));
                        shot(m, "cliente_verpelea15_espada_" + acc);
                    }
                }
                if (kk % 70 == 0) server(m, sp -> log("  verdugo pelea (espada): " + pelea(c[1], sp)));
            });
        }
        t += 290;
        atTicks(t, "Verdugos (pelea): fin", m -> {
            server(m, sp -> {
                log(String.format(java.util.Locale.ROOT, "  verdugo pelea: el de la espada empezo %d golpes y dio %d (%s); se vieron cortar %s",
                        com.darkcraft.enemigos.SoldadoHueco.ataques, com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                        com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, vistos));
                if (com.darkcraft.enemigos.SoldadoHueco.ataques < 1) mal[0]++;
                for (var x : VERDUGOS) if (sp.serverLevel().getEntity(x.getId()) != null) x.discard();
                VERDUGOS.clear();
                sp.stopUsingItem();
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
                sp.getFoodData().setFoodLevel(20);
                sp.setHealth(sp.getMaxHealth());
                com.darkcraft.combate.Estados.olvidar(sp);
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
            });
            log("verdugo 13f2a: mal " + mal[0]);
            com.darkcraft.client.combate.Fijar.soltar();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            m.options.keyUse.setDown(false);
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ la pelea del carcelero (parte 13f2b)

    private static com.darkcraft.enemigos.Carcelero nuevoCarcelero(ServerLevel lvl, double x, double z, float yaw, int variante, int cuero,
                                                                   boolean ia) {
        var c = com.darkcraft.enemigos.Enemigos.CARCELERO.get().create(lvl);
        int y = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(x),
                (int) Math.floor(z));
        c.moveTo(x, y, z, yaw, 0F);
        c.setYBodyRot(yaw);
        c.setYHeadRot(yaw);
        c.setNoAi(!ia);
        lvl.addFreshEntity(c);
        c.preparar(variante, cuero);
        VERDUGOS.add(c);
        return c;
    }

    /**
     * La pelea del carcelero (parte 13f2b): el de la porra con su IA contra el jugador quieto (sin dano: resistencia), que de vez en
     * cuando le golpea (la primera vez que corta cada golpe, una captura); despues, a mano (sin IA): el golpe de arriba abajo al
     * jugador sin la resistencia (su dano: 9), el farolazo (le prende fuego), el barrigazo desde 2,4 (se echa encima, le da y le
     * aparta), la porra que aturde (cuatro porrazos: salta), la tanda del porrazo y el reves, lo fuerte de su porrazo (un golpe de
     * 10 le tambalea quieto y no mientras ataca); y un rato con su IA el del bracamarte. Capturas {@code cliente_carpelea<NN>_<que>};
     * la linea "carcelero 13f2b: ..." dice lo que fallo.
     */
    private static int carcelero13f2b(int t0, boolean castillo) {
        int primero = steps.size();
        int fin = carcelero13f2bPasos(t0, castillo);
        steps.subList(primero, steps.size()).sort(java.util.Comparator.comparingInt(Step::at));
        return fin;
    }

    private static int carcelero13f2bPasos(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        final com.darkcraft.enemigos.Carcelero[] c = new com.darkcraft.enemigos.Carcelero[2];
        final java.util.Set<String> vistos = new java.util.TreeSet<>();
        final float[] vida = {0F};
        atTicks(t, "Carceleros (pelea): preparar", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 7.0;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            PELEA_VISTO.clear();
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                for (var x : VERDUGOS) if (lvl.getEntity(x.getId()) != null) x.discard();
                VERDUGOS.clear();
                o[0] = castillo ? 10730.5 : Math.floor(sp.getX()) + 0.5;
                o[2] = castillo ? -4214.5 : Math.floor(sp.getZ()) + 0.5;
                o[1] = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(o[0]),
                        (int) Math.floor(o[2]));
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.setInvulnerable(false);
                conResistencia(sp);
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
                sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 6F);
                sp.setYHeadRot(-90F);
                com.darkcraft.combate.Estados.olvidar(sp);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = com.darkcraft.enemigos.SoldadoHueco.ataques = 0;
                com.darkcraft.enemigos.SoldadoHueco.tambaleos = 0;
                com.darkcraft.combate.Defensa.tambaleos = 0;
            });
        });
        atTicks(t + 20, "Carceleros (pelea): el de la porra", m -> server(m, sp -> {
            c[0] = nuevoCarcelero(sp.serverLevel(), o[0] + 7.0, o[2], 90F, com.darkcraft.enemigos.Carcelero.PORRA,
                    com.darkcraft.enemigos.Carcelero.PARDO, true);
            log("  carcelero pelea: uno de la porra a 7 del jugador, con su IA");
        }));
        atTicks(t + 24, "Carceleros (pelea): la camara de lado", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 7.0;
            com.darkcraft.client.combate.Camara.poner(190F, 12F);
        });
        String[][] golpes = {{"tajo", "cliente_carpelea01_porrazo"}, {"reves", "cliente_carpelea02_reves"},
                {"golpe", "cliente_carpelea03_golpe"}, {"farolazo", "cliente_carpelea04_farolazo"},
                {"barrigazo", "cliente_carpelea05_barrigazo"}};
        for (int k = 30; k <= 430; k++) {
            final int kk = k;
            atTicks(t + k, "· carcelero pelea libre", m -> {
                var k0 = verdugoCliente(m, 0);
                if (k0 == null) return;
                String acc = k0.accion();
                var clip = k0.clipAccion();
                float ta = k0.tAccion(0F);
                if (clip != null && clip.corta != null && com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta >= clip.corta[0]
                        && ta <= clip.corta[1]) {
                    vistos.add(acc);
                    for (String[] g : golpes)
                        if (g[0].equals(acc) && PELEA_VISTO.add("k:" + acc)) {
                            log("  carcelero pelea: " + acc + ": " + resumenVerdugo(m, 0));
                            shot(m, g[1]);
                        }
                }
                if (kk % 80 == 0) pulsa(1);
                if (kk % 40 == 0) server(m, sp -> {
                    if (c[0] != null) log("  carcelero pelea: " + pelea(c[0], sp));
                });
            });
        }
        t += 440;
        atTicks(t, "Carceleros (pelea): lo de la pelea libre", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  carcelero pelea: empezo %d golpes y dio %d (el ultimo: %s); se vieron cortar %s;"
                            + " el jugador se tambaleo %d veces", com.darkcraft.enemigos.SoldadoHueco.ataques,
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, vistos,
                    com.darkcraft.combate.Defensa.tambaleos));
            if (com.darkcraft.enemigos.SoldadoHueco.ataques < 2 || com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || vistos.isEmpty())
                mal[0]++;
        }));
        // a mano: el golpe de arriba abajo, al jugador sin la resistencia (su dano en normal: 9)
        atTicks(t + 4, "Carceleros (pelea): el golpe", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 6.0;
            com.darkcraft.client.combate.Camara.poner(200F, 10F);
            server(m, sp -> {
                enemigoDelante(c[0], sp, o, 2.2);
                sinResistencia(sp);
                com.darkcraft.combate.Estados.olvidar(sp);
                vida[0] = sp.getHealth();
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            });
        });
        atTicks(t + 10, "Carceleros (pelea): su golpe", m -> server(m, sp -> c[0].hacer("golpe", c[0].yawHacia(sp))));
        atTicks(t + 22, "captura: carcelero golpe arriba", m -> {
            log("  carcelero pelea: el golpe, arriba: " + resumenVerdugo(m, 0));
            shot(m, "cliente_carpelea06_golpe_arriba");
        });
        atTicks(t + 27, "captura: carcelero golpe suelo", m -> shot(m, "cliente_carpelea07_golpe_suelo"));
        atTicks(t + 50, "Carceleros (pelea): lo del golpe", m -> server(m, sp -> {
            float quito = vida[0] - sp.getHealth();
            log(String.format(java.util.Locale.ROOT, "  carcelero pelea: el golpe le quito %.1f al jugador (de %.1f); dados %d (%s)", quito,
                    vida[0], com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("golpe")
                    || quito < 8.4F || quito > 9.6F) mal[0]++;
            conResistencia(sp);
            com.darkcraft.combate.Estados.olvidar(sp);
        }));
        t += 60;
        // el farolazo, de cerca: le prende fuego
        final boolean[] arde = {false};
        atTicks(t, "Carceleros (pelea): el farolazo", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 1.4);
            com.darkcraft.combate.Estados.olvidar(sp);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            c[0].hacer("farolazo", c[0].yawHacia(sp));
        }));
        atTicks(t + 11, "captura: carcelero farolazo", m -> {
            log("  carcelero pelea: el farolazo: " + resumenVerdugo(m, 0));
            shot(m, "cliente_carpelea08_farolazo");
        });
        for (int k = 12; k <= 40; k += 2)
            atTicks(t + k, "· arde", m -> server(m, sp -> {
                if (com.darkcraft.combate.Estados.activo(sp, com.darkcraft.combate.Estados.Efecto.FUEGO)) arde[0] = true;
            }));
        atTicks(t + 42, "Carceleros (pelea): lo del farolazo", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  carcelero pelea: el farolazo: dados %d (%s); ardio %s",
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, arde[0]));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("farolazo")
                    || !arde[0]) mal[0]++;
            com.darkcraft.combate.Estados.olvidar(sp);
            sp.clearFire();
        }));
        t += 60;
        // el barrigazo desde 2,4: se echa encima, le da y le aparta
        final net.minecraft.world.phys.Vec3[] antes = {null, null};
        atTicks(t, "Carceleros (pelea): el barrigazo", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 2.4);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            antes[0] = c[0].position();
            antes[1] = sp.position();
            c[0].hacer("barrigazo", c[0].yawHacia(sp));
        }));
        atTicks(t + 9, "captura: carcelero barrigazo", m -> {
            log("  carcelero pelea: el barrigazo: " + resumenVerdugo(m, 0));
            shot(m, "cliente_carpelea09_barrigazo");
        });
        atTicks(t + 36, "Carceleros (pelea): lo del barrigazo", m -> server(m, sp -> {
            double ade = antes[0] == null ? 0 : c[0].position().distanceTo(antes[0]);
            double aparta = antes[1] == null ? 0 : sp.position().distanceTo(antes[1]);
            log(String.format(java.util.Locale.ROOT, "  carcelero pelea: el barrigazo desde 2,4: se echo adelante %.2f; dados %d (%s); al"
                            + " jugador le aparto %.2f", ade, com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                    com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, aparta));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("barrigazo")
                    || ade < 0.8 || aparta < 0.4) mal[0]++;
        }));
        t += 44;
        // la porra aturde: cuatro porrazos (30 cada uno) y salta
        final int[] aturdeAntes = {0};
        atTicks(t, "Carceleros (pelea): aturdir", m -> server(m, sp -> {
            com.darkcraft.combate.Estados.olvidar(sp);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            aturdeAntes[0] = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.ATURDIR, 0);
        }));
        for (int k = 0; k < 4; k++) {
            atTicks(t + 4 + 34 * k, "Carceleros (pelea): porrazo " + (k + 1), m -> server(m, sp -> {
                enemigoDelante(c[0], sp, o, 2.1);
                c[0].hacer("tajo", c[0].yawHacia(sp));
            }));
        }
        atTicks(t + 4 + 34 * 3 + 30, "Carceleros (pelea): lo de aturdir", m -> server(m, sp -> {
            int salto = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.ATURDIR, 0) - aturdeAntes[0];
            log(String.format(java.util.Locale.ROOT, "  carcelero pelea: cuatro porrazos: dados %d (%s); el aturdir salto %d veces",
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, salto));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 4 || salto < 1) mal[0]++;
        }));
        t += 4 + 34 * 3 + 40;
        // la tanda: el porrazo y el reves
        atTicks(t, "Carceleros (pelea): la tanda", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 2.1);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            c[0].golpePrueba("tajo", "reves", sp);
        }));
        atTicks(t + 22, "captura: carcelero reves", m -> {
            log("  carcelero pelea: el reves: " + resumenVerdugo(m, 0));
            shot(m, "cliente_carpelea10_reves");
        });
        atTicks(t + 44, "Carceleros (pelea): lo de la tanda", m -> server(m, sp -> {
            log("  carcelero pelea: la tanda: dados " + com.darkcraft.enemigos.SoldadoHueco.golpesDados + " ("
                    + com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe + ")");
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 2 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("reves"))
                mal[0]++;
        }));
        t += 50;
        // lo fuerte de su porrazo: un golpe de 10 le tambalea quieto y no mientras ataca (22,4)
        final boolean[] tamb = {false, false};
        atTicks(t, "Carceleros (pelea): un golpe quieto", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 2.6);
            c[0].hurt(sp.damageSources().playerAttack(sp), 10F);
            tamb[0] = c[0].accion().startsWith("tambaleo");
        }));
        atTicks(t + 30, "Carceleros (pelea): su porrazo otra vez", m -> server(m, sp -> {
            enemigoDelante(c[0], sp, o, 2.6);
            c[0].hacer("tajo", c[0].yawHacia(sp));
        }));
        atTicks(t + 39, "Carceleros (pelea): un golpe mientras ataca", m -> server(m, sp -> {
            c[0].hurt(sp.damageSources().playerAttack(sp), 10F);
            tamb[1] = !"tajo".equals(c[0].accion());
            log("  carcelero pelea: quieto se tambaleo " + tamb[0] + "; atacando " + tamb[1] + "; " + pelea(c[0], sp));
            if (!tamb[0] || tamb[1]) mal[0]++;
        }));
        t += 70;
        // y un rato de pelea con su IA el del bracamarte, desde 6
        atTicks(t, "Carceleros (pelea): el del bracamarte con su IA", m -> server(m, sp -> {
            c[0].discard();
            c[1] = nuevoCarcelero(sp.serverLevel(), o[0] + 6.0, o[2], 90F, com.darkcraft.enemigos.Carcelero.BRACAMARTE,
                    com.darkcraft.enemigos.Carcelero.NEGRO, false);
            enemigoDelante(c[1], sp, o, 6.0);
            c[1].setNoAi(false);
            com.darkcraft.enemigos.SoldadoHueco.ataques = 0;
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
        }));
        for (int k = 6; k <= 246; k++) {
            final int kk = k;
            atTicks(t + k, "· carcelero del bracamarte", m -> {
                var k1 = verdugoCliente(m, 1);
                if (k1 == null) return;
                String acc = k1.accion();
                var clip = k1.clipAccion();
                float ta = k1.tAccion(0F);
                if (clip != null && clip.corta != null && com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta >= clip.corta[0]
                        && ta <= clip.corta[1]) {
                    vistos.add("bracamarte:" + acc);
                    if (PELEA_VISTO.add("k1:golpe")) {
                        log("  carcelero pelea: el del bracamarte, " + acc + ": " + resumenVerdugo(m, 1));
                        shot(m, "cliente_carpelea11_bracamarte_" + acc);
                    }
                }
                if (kk % 60 == 0) server(m, sp -> log("  carcelero pelea (bracamarte): " + pelea(c[1], sp)));
            });
        }
        t += 250;
        atTicks(t, "Carceleros (pelea): fin", m -> {
            server(m, sp -> {
                log(String.format(java.util.Locale.ROOT, "  carcelero pelea: el del bracamarte empezo %d golpes y dio %d (%s); se vieron cortar %s",
                        com.darkcraft.enemigos.SoldadoHueco.ataques, com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                        com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, vistos));
                if (com.darkcraft.enemigos.SoldadoHueco.ataques < 1) mal[0]++;
                for (var x : VERDUGOS) if (sp.serverLevel().getEntity(x.getId()) != null) x.discard();
                VERDUGOS.clear();
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
                sp.getFoodData().setFoodLevel(20);
                sp.setHealth(sp.getMaxHealth());
                sp.clearFire();
                com.darkcraft.combate.Estados.olvidar(sp);
            });
            log("carcelero 13f2b: mal " + mal[0]);
            com.darkcraft.client.combate.Fijar.soltar();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ los disparos del arquero (parte 13e2)

    private static com.darkcraft.enemigos.ArqueroHueco ARQUERO;
    private static com.darkcraft.combate.Maniqui DIANA_ARQUERO;

    private static com.darkcraft.enemigos.ArqueroHueco arqueroCliente(Minecraft m) {
        if (m.level == null || ARQUERO == null) return null;
        return m.level.getEntity(ARQUERO.getId()) instanceof com.darkcraft.enemigos.ArqueroHueco a ? a : null;
    }

    /** La propiedad "darkcraft:tension" del arco del arquero en el cliente (lo que elige su dibujo; -1: no esta). */
    private static float tensionCliente(Minecraft m) {
        var a = arqueroCliente(m);
        if (a == null) return -1F;
        var f = net.minecraft.client.renderer.item.ItemProperties.getProperty(com.darkcraft.combate.Armas.ARCO_LARGO.get(),
                new net.minecraft.resources.ResourceLocation(DarkCraftMod.MODID, "tension"));
        return f == null ? -1F : f.call(a.getOffhandItem(), m.level, a, 0);
    }

    /** Una flecha del arquero hacia `a` (el pecho de un ser) desde `desde` (para las pruebas a mano). */
    private static com.darkcraft.combate.Proyectil flechaA(ServerLevel lvl, net.minecraft.world.phys.Vec3 desde, net.minecraft.world.entity.LivingEntity a) {
        var obj = a.position().add(0, a.getBbHeight() * 0.6, 0);
        var dir = com.darkcraft.combate.Proyectil.apuntar(desde, obj, com.darkcraft.combate.Proyectil.VEL_FLECHA);
        var p = com.darkcraft.combate.Proyectil.de(lvl, ARQUERO, com.darkcraft.combate.Proyectil.FLECHA, 6.5F, desde, dir);
        lvl.addFreshEntity(p);
        return p;
    }

    /**
     * Los disparos del arquero (parte 13e2): uno con su IA contra el jugador (en supervivencia, sin dano: encoca, tensa, le sigue con
     * el arco y suelta; las flechas le dan), con capturas en el momento (encocando con la flecha en la mano, tensado del todo con la
     * tension del arco en el cliente, al soltar y la flecha en el aire); a mano, una flecha que le da (le quita su dano y le
     * tambalea), otra que le atraviesa rodando, otra que para el escudo (rebota) y otra que se clava en el suelo; y de cerca, de lado,
     * el arquero encocando, tensando y soltando contra un maniqui (que recibe la flecha). Capturas {@code cliente_flecha<NN>_<que>};
     * la linea "arquero 13e2: mal N".
     */
    private static int tirador13e2(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        atTicks(t, "Arquero: preparar", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 4.5;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                if (castillo) {
                    o[0] = 10724.5;
                    o[1] = 298;
                    o[2] = -4214.5;
                } else {
                    int x = (int) Math.floor(sp.getX()), z = (int) Math.floor(sp.getZ());
                    o[1] = sueloLlano(lvl, x + 4, z);
                    o[0] = x + 0.5;
                    o[2] = z + 0.5;
                }
                if (ARQUERO != null && lvl.getEntity(ARQUERO.getId()) != null) ARQUERO.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.setInvulnerable(false);
                sp.removeAllEffects();
                sp.setHealth(sp.getMaxHealth());
                sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                        20 * 40, 4, false, false));
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY);
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
                sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 4F);
                var a = com.darkcraft.enemigos.Enemigos.ARQUERO_HUECO.get().create(lvl);
                a.moveTo(o[0] + 12.0, o[1], o[2], 90F, 0F);
                a.setYBodyRot(90F);
                a.setYHeadRot(90F);
                a.setNoAi(true);
                lvl.addFreshEntity(a);
                a.preparar(0);
                ARQUERO = a;
                com.darkcraft.combate.Proyectil.disparados = com.darkcraft.combate.Proyectil.impactos = 0;
                com.darkcraft.combate.Proyectil.atravesados = com.darkcraft.combate.Proyectil.rebotados = 0;
                com.darkcraft.enemigos.ArqueroHueco.sueltaEnseguida = false;
                log(String.format(java.util.Locale.ROOT, "  arquero: el jugador en %.1f,%.1f,%.1f y el arquero a 12 bloques al este; cargado %s",
                        o[0], o[1], o[2], a.cargado()));
            });
        });
        t += 40;
        atTicks(t, "Arquero: la camara", m -> com.darkcraft.client.combate.Camara.poner(-78F, 5F));
        atTicks(t + 5, "Arquero: con su IA", m -> server(m, sp -> {
            ARQUERO.calmar();
            ARQUERO.setNoAi(false);
        }));
        // con su IA (25 s): las capturas en su momento (encocando, tensado, al soltar, la flecha en el aire)
        final String[] momentos = {"cargar", "tensar", "soltar", "vuela"};
        final float[] cuando = {0.66F, 1.0F, 0.04F, 0F};
        final String[] noms = {"cliente_flecha01_encoca", "cliente_flecha02_tensa", "cliente_flecha03_suelta", "cliente_flecha04_vuela"};
        final int[] hechas = {0};
        final float[] tensionVista = {-1F};
        for (int k = 8; k <= 500; k++) {
            final int kk = k;
            atTicks(t + k, "· el arquero con su IA", m -> {
                if (hechas[0] < noms.length && capturaCuando == null) {
                    final int i = hechas[0];
                    capturaCuando = pt -> {
                        var a = arqueroCliente(m);
                        if (a == null) return false;
                        if (momentos[i].equals("vuela")) {
                            for (var e : m.level.entitiesForRendering())
                                if (e instanceof com.darkcraft.combate.Proyectil p && !p.clavado() && p.distanceTo(m.player) < 7.0) return true;
                            return false;
                        }
                        return momentos[i].equals(a.accion()) && a.tAccion(pt) >= cuando[i];
                    };
                    capturaHecha = pt -> {
                        var a = arqueroCliente(m);
                        var an = com.darkcraft.client.enemigos.AnimadorHueco.de(a);
                        float ten = tensionCliente(m);
                        if (i == 1) tensionVista[0] = ten;
                        log(String.format(java.util.Locale.ROOT, "  arquero: %s a %.2f s, tension %.2f, cuerda %s, cargado %s; %s",
                                a.accion(), a.tAccion(pt), ten, an.cuerdaDatos, a.cargado(), an.resumen));
                        shot(m, noms[i]);
                        hechas[0] = i + 1;
                    };
                }
                if (kk == 500) {
                    capturaCuando = null;
                    capturaHecha = null;
                }
            });
        }
        t += 505;
        atTicks(t, "Arquero: lo de su IA", m -> server(m, sp -> {
            var a = ARQUERO;
            boolean ok = a.soltadas >= 2 && com.darkcraft.combate.Proyectil.impactos >= 1 && hechas[0] >= 3 && tensionVista[0] >= 0.8F;
            log(String.format(java.util.Locale.ROOT, "  arquero: con su IA ha soltado %d (salieron %d, dieron %d), capturas %d de %d, la"
                            + " tension tensando %.2f; el jugador, vida %.1f%s", a.soltadas, com.darkcraft.combate.Proyectil.disparados,
                    com.darkcraft.combate.Proyectil.impactos, hechas[0], noms.length, tensionVista[0], sp.getHealth(), ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
            a.setNoAi(true);
            a.getNavigation().stop();
            a.calmar();
            a.hacer("", a.getYRot());
            for (var e : sp.serverLevel().getEntitiesOfClass(com.darkcraft.combate.Proyectil.class, sp.getBoundingBox().inflate(40))) e.discard();
            sp.removeAllEffects();
            sp.setHealth(sp.getMaxHealth());
            sp.teleportTo(sp.serverLevel(), o[0], o[1] + 0.05, o[2], -90F, 4F);
        }));
        t += 20;
        // a mano: una flecha que le da (le quita su dano, 6,5 en normal, y le tambalea)
        final float[] vida = new float[1];
        atTicks(t, "Arquero: una flecha que le da", m -> server(m, sp -> {
            // (con hambre, asi no se cura mientras: en la build 198 se curo 0,8 en los 8 ticks)
            sp.getFoodData().setFoodLevel(14);
            sp.getFoodData().setSaturation(0F);
            vida[0] = sp.getHealth();
            com.darkcraft.combate.Proyectil.impactos = 0;
            flechaA(sp.serverLevel(), ARQUERO.salida(90F, 0F), sp);
        }));
        // (si se ha tambaleado: se mira cada tick; el tambaleo dura 0,45 s y la flecha tarda lo suyo: en la build 202, a los 14
        // ticks ya se le habia pasado)
        final String[] tambaleo = {null};
        for (int k = 1; k <= 14; k++) {
            if (k == 7) atTicks(t + 7, "captura: flecha herido", m -> shot(m, "cliente_flecha05_herido"));
            atTicks(t + k, "· el jugador tambaleado", m -> server(m, sp -> {
                String c = com.darkcraft.combate.Combate.de(sp).clip;
                if (c != null && c.startsWith("tambaleo")) tambaleo[0] = c;
            }));
        }
        atTicks(t + 14, "Arquero: lo que le quito", m -> server(m, sp -> {
            float quito = vida[0] - sp.getHealth();
            boolean ok = com.darkcraft.combate.Proyectil.impactos == 1 && Math.abs(quito - 6.5F) < 0.6F && "tambaleo".equals(tambaleo[0]);
            log(String.format(java.util.Locale.ROOT, "  arquero: una flecha le quito %.2f (%s), dieron %d, el jugador %s; \"%s\"%s", quito,
                    com.darkcraft.combate.Proyectil.ultimoImpacto, com.darkcraft.combate.Proyectil.impactos, tambaleo[0],
                    sp.getCombatTracker().getDeathMessage().getString(), ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
            sp.setHealth(sp.getMaxHealth());
            sp.getFoodData().setFoodLevel(20);
        }));
        t += 30;
        // rodando: le atraviesa (sale de 3 bloques en cuanto empieza a rodar)
        atTicks(t, "Arquero: rodar", m -> {
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = 0F;
            com.darkcraft.client.combate.EntradaCombate.rodar();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
        });
        atTicks(t + 3, "Arquero: una flecha rodando", m -> server(m, sp -> {
            vida[0] = sp.getHealth();
            com.darkcraft.combate.Proyectil.atravesados = 0;
            flechaA(sp.serverLevel(), sp.position().add(3.0, 1.2, 0), sp);
        }));
        atTicks(t + 5, "captura: flecha rodando", m -> shot(m, "cliente_flecha06_rueda"));
        atTicks(t + 16, "Arquero: lo de rodar", m -> server(m, sp -> {
            float quito = vida[0] - sp.getHealth();
            boolean ok = com.darkcraft.combate.Proyectil.atravesados >= 1 && quito < 0.01F;
            log(String.format(java.util.Locale.ROOT, "  arquero: rodando, la flecha le atraveso %d, le quito %.2f%s",
                    com.darkcraft.combate.Proyectil.atravesados, quito, ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
            sp.teleportTo(sp.serverLevel(), o[0], o[1] + 0.05, o[2], -90F, 4F);
            sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                    new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
            sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND,
                    new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESCUDO.get()));
            com.darkcraft.combate.Combate.de(sp).aguante = com.darkcraft.combate.Combate.AGUANTE;
        }));
        t += 30;
        // con el escudo: la para (no le hace nada) y rebota
        atTicks(t, "Arquero: fijar y en guardia con el escudo", m -> {
            var a = arqueroCliente(m);
            if (a != null) com.darkcraft.client.combate.Fijar.fijar(a);
            m.options.keyUse.setDown(true);
        });
        atTicks(t + 14, "Arquero: una flecha al escudo", m -> server(m, sp -> {
            vida[0] = sp.getHealth();
            com.darkcraft.combate.Proyectil.rebotados = 0;
            com.darkcraft.combate.Defensa.parados = 0;
            flechaA(sp.serverLevel(), ARQUERO.salida(90F, 0F), sp);
        }));
        atTicks(t + 20, "captura: flecha escudo", m -> shot(m, "cliente_flecha07_escudo"));
        atTicks(t + 30, "Arquero: lo del escudo", m -> {
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            server(m, sp -> {
                float quito = vida[0] - sp.getHealth();
                boolean ok = com.darkcraft.combate.Proyectil.rebotados >= 1 && com.darkcraft.combate.Defensa.parados >= 1 && quito < 0.01F;
                log(String.format(java.util.Locale.ROOT, "  arquero: con el escudo, parados %d, rebotaron %d, le quito %.2f%s",
                        com.darkcraft.combate.Defensa.parados, com.darkcraft.combate.Proyectil.rebotados, quito, ok ? "" : "  MAL"));
                if (!ok) mal[0]++;
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY);
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
            });
        });
        t += 40;
        // una que se clava en el suelo, delante del jugador
        final com.darkcraft.combate.Proyectil[] clavada = new com.darkcraft.combate.Proyectil[1];
        atTicks(t, "Arquero: una flecha al suelo", m -> server(m, sp -> {
            var desde = new net.minecraft.world.phys.Vec3(o[0] + 3.0, o[1] + 3.2, o[2] + 0.6);
            var dir = new net.minecraft.world.phys.Vec3(o[0] + 4.6, o[1], o[2] + 0.9).subtract(desde).normalize();
            var p = com.darkcraft.combate.Proyectil.de(sp.serverLevel(), ARQUERO, com.darkcraft.combate.Proyectil.FLECHA, 6.5F, desde, dir);
            sp.serverLevel().addFreshEntity(p);
            clavada[0] = p;
        }));
        atTicks(t + 12, "Arquero: la camara de la clavada", m -> com.darkcraft.client.combate.Camara.poner(-70F, 24F));
        atTicks(t + 24, "captura: flecha clavada", m -> {
            var p = clavada[0];
            var pc = p == null ? null : m.level.getEntity(p.getId());
            boolean ok = p != null && p.clavado() && !p.isRemoved() && pc instanceof com.darkcraft.combate.Proyectil q && q.clavado();
            log(String.format(java.util.Locale.ROOT, "  arquero: la flecha al suelo, clavada %s (en el cliente %s)%s", p != null && p.clavado(),
                    pc instanceof com.darkcraft.combate.Proyectil q && q.clavado(), ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
            shot(m, "cliente_flecha08_clavada");
        });
        t += 30;
        // de cerca y de lado: encoca, tensa y suelta contra un maniqui (12 bloques al oeste)
        atTicks(t, "Arquero: de cerca", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            for (var e : lvl.getEntitiesOfClass(com.darkcraft.combate.Proyectil.class, sp.getBoundingBox().inflate(40))) e.discard();
            sp.setGameMode(GameType.CREATIVE);
            sp.getAbilities().flying = true;
            sp.onUpdateAbilities();
            sp.setInvulnerable(true);
            var a = ARQUERO;
            a.moveTo(o[0] + 12.0, o[1], o[2], 90F, 0F);
            var d = com.darkcraft.combate.Armas.MANIQUI.get().create(lvl);
            d.moveTo(o[0], o[1], o[2], -90F, 0F);
            lvl.addFreshEntity(d);
            DIANA_ARQUERO = d;
            a.setTarget(d);
            a.cargar(false);
            sp.teleportTo(lvl, a.getX() - 0.6, a.getY() + 0.5, a.getZ() + 3.4, 170F, 6F);
            sp.setYHeadRot(170F);
        }));
        atTicks(t + 4, "Arquero: primera persona", m -> m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON));
        atTicks(t + 20, "Arquero: encoca", m -> server(m, sp -> {
            ARQUERO.hacer("cargar", 90F);
            com.darkcraft.enemigos.ArqueroHueco.sueltaEnseguida = true;
        }));
        final String[] cerca = {"cliente_flecha09_coge", "cliente_flecha10_saca", "cliente_flecha11_encocada", "cliente_flecha12_tensando",
                "cliente_flecha13_tensado", "cliente_flecha14_suelta"};
        final String[] cercaAcc = {"cargar", "cargar", "cargar", "tensar", "tensar", "soltar"};
        final float[] cercaT = {0.4F, 0.62F, 0.98F, 0.4F, 0.72F, 0.03F};
        final int[] hechasCerca = {0};
        final float[] recibio = {0};
        for (int k = 22; k <= 140; k++) {
            final int kk = k;
            atTicks(t + k, "· el arquero de cerca", m -> {
                // (para tensar y soltar, de cara: delante y a su izquierda, fuera de donde va la flecha)
                if (kk == 45) server(m, sp -> {
                    var a = ARQUERO;
                    sp.teleportTo(sp.serverLevel(), a.getX() - 2.7, a.getY() + 0.35, a.getZ() - 2.3, -50F, 5F);
                    sp.setYHeadRot(-50F);
                });
                if (kk == 48) server(m, sp -> {
                    boolean tensa = ARQUERO.tensarPrueba(DIANA_ARQUERO);
                    log("  arquero: de cerca, cargado " + ARQUERO.cargado() + ", tensa " + tensa);
                });
                if (hechasCerca[0] < cerca.length && capturaCuando == null) {
                    final int i = hechasCerca[0];
                    capturaCuando = pt -> {
                        var a = arqueroCliente(m);
                        return a != null && cercaAcc[i].equals(a.accion()) && a.tAccion(pt) >= cercaT[i];
                    };
                    capturaHecha = pt -> {
                        var a = arqueroCliente(m);
                        log(String.format(java.util.Locale.ROOT, "  arquero: de cerca, %s a %.2f s, tension %.2f, cuerda %s",
                                a.accion(), a.tAccion(pt), tensionCliente(m), com.darkcraft.client.enemigos.AnimadorHueco.de(a).cuerdaDatos));
                        shot(m, cerca[i]);
                        hechasCerca[0] = i + 1;
                    };
                }
                if (kk == 140) {
                    capturaCuando = null;
                    capturaHecha = null;
                }
            });
        }
        t += 145;
        atTicks(t, "Arquero: el maniqui", m -> server(m, sp -> {
            recibio[0] = DIANA_ARQUERO.recibido;
            boolean ok = hechasCerca[0] == cerca.length && recibio[0] > 0F;
            log(String.format(java.util.Locale.ROOT, "  arquero: de cerca, capturas %d de %d; el maniqui recibio %.1f%s", hechasCerca[0],
                    cerca.length, recibio[0], ok ? "" : "  MAL"));
            if (!ok) mal[0]++;
        }));
        t += 10;
        atTicks(t, "Arquero: fin", m -> {
            log("arquero 13e2: mal " + mal[0]);
            com.darkcraft.enemigos.ArqueroHueco.sueltaEnseguida = false;
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                if (ARQUERO != null && lvl.getEntity(ARQUERO.getId()) != null) ARQUERO.discard();
                if (DIANA_ARQUERO != null && lvl.getEntity(DIANA_ARQUERO.getId()) != null) DIANA_ARQUERO.discard();
                for (var e : lvl.getEntitiesOfClass(com.darkcraft.combate.Proyectil.class, sp.getBoundingBox().inflate(40))) e.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
            });
        });
        return t + 10;
    }

    // ------------------------------------------------------------------ el aldeano enloquecido (parte 13d1)

    private static final java.util.List<com.darkcraft.enemigos.AldeanoEnloquecido> ALDEANOS = new java.util.ArrayList<>();

    private static com.darkcraft.enemigos.AldeanoEnloquecido aldeanoCliente(Minecraft m, int k) {
        if (m.level == null || k >= ALDEANOS.size()) return null;
        return m.level.getEntity(ALDEANOS.get(k).getId()) instanceof com.darkcraft.enemigos.AldeanoEnloquecido c ? c : null;
    }

    private static String resumenAldeano(Minecraft m, int k) {
        var c = aldeanoCliente(m, k);
        return c == null ? "no esta en el cliente" : com.darkcraft.client.enemigos.AnimadorHueco.de(c).resumen;
    }

    /**
     * El aldeano enloquecido (parte 13d1): como salen en el mundo (de 60: las cuatro cosas, los tres colores, el sombrero y el
     * mandil), cuatro en fila (la cuchilla, la horca, la hoz y el garrote; con la antorcha los de una mano) de cerca, de noche (el
     * fuego de las antorchas), uno que anda y corre, las alertas (con la horca y con la cuchilla), uno con su IA que se acerca al
     * jugador y le rodea sin atacar (su pelea, en la 13d2), un golpe que le tambalea y uno que muere (cae, se deshace en ceniza y
     * se va). Capturas {@code cliente_aldeano<NN>_<que>}; la linea "aldeano 13d1: ..." dice lo que fallo.
     */
    private static int aldeano13d1(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        final int[] fuegoAntes = {0};
        atTicks(t, "Aldeanos: preparar", m -> {
            sueltaTeclas(m);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                if (castillo) {
                    o[0] = 10730.5;
                    o[1] = 298;
                    o[2] = -4214.5;
                } else {
                    o[0] = Math.floor(sp.getX()) + 0.5;
                    o[1] = -999;
                    o[2] = Math.floor(sp.getZ()) + 0.5;
                }
                for (var c : ALDEANOS) if (lvl.getEntity(c.getId()) != null) c.discard();
                ALDEANOS.clear();
                sp.teleportTo(lvl, o[0] - 1.5, castillo ? o[1] + 0.1 : sp.getY(), o[2], -90F, 8F);
            });
        });
        t += castillo ? 600 : 60;
        atTicks(t, "Aldeanos: en el servidor", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            // como salen en el mundo (de 60)
            int[] cosas = new int[4], colores = new int[3];
            int sombreros = 0, mandiles = 0, mandilCuchilla = 0, antorchas = 0;
            for (int k = 0; k < 60; k++) {
                var c = com.darkcraft.enemigos.Enemigos.ALDEANO_ENLOQUECIDO.get().create(lvl);
                c.moveTo(o[0], 400, o[2], 0F, 0F);
                c.finalizeSpawn(lvl, lvl.getCurrentDifficultyAt(c.blockPosition()), net.minecraft.world.entity.MobSpawnType.SPAWN_EGG,
                        null, null);
                cosas[c.variante()]++;
                colores[c.ropa()]++;
                if (c.lleva("sombrero")) sombreros++;
                if (c.lleva("mandil")) {
                    mandiles++;
                    if (c.variante() == com.darkcraft.enemigos.AldeanoEnloquecido.CUCHILLA) mandilCuchilla++;
                }
                if (c.llevaAntorcha()) antorchas++;
                c.discard();
            }
            var a = com.darkcraft.enemigos.Enemigos.ALDEANO_ENLOQUECIDO.get().create(lvl);
            a.ponerVariante(com.darkcraft.enemigos.AldeanoEnloquecido.HOZ);
            boolean bien = cosas[0] > 0 && cosas[1] > 0 && cosas[2] > 0 && cosas[3] > 0 && colores[0] > 0 && colores[1] > 0
                    && colores[2] > 0 && sombreros > 5 && sombreros < 50 && antorchas == 60 - cosas[1] && a.llevaAntorcha()
                    && !a.tieneEscudo() && a.getMaxHealth() == (float) com.darkcraft.enemigos.AldeanoEnloquecido.VIDA;
            log("  aldeanos: de 60, cuchilla " + cosas[0] + ", horca " + cosas[1] + ", hoz " + cosas[2] + ", garrote " + cosas[3]
                    + "; pardos " + colores[0] + ", grises " + colores[1] + ", rojos " + colores[2] + "; sombreros " + sombreros
                    + ", mandiles " + mandiles + " (" + mandilCuchilla + " de los de la cuchilla), antorchas " + antorchas
                    + "; uno a mano: vida " + a.getMaxHealth() + ", antorcha " + a.llevaAntorcha() + ", escudo " + a.tieneEscudo()
                    + (bien ? "" : "  MAL"));
            if (!bien) mal[0]++;
            a.discard();
        }));
        t += 10;
        atTicks(t, "Aldeanos: los aldeanos", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            // cuatro en fila, mirando al oeste (al jugador): la variante, el color, el sombrero y el mandil
            int[][] cosas = {{com.darkcraft.enemigos.AldeanoEnloquecido.CUCHILLA, 0, 1, 1}, {com.darkcraft.enemigos.AldeanoEnloquecido.HORCA, 1, 0, 0},
                    {com.darkcraft.enemigos.AldeanoEnloquecido.HOZ, 2, 1, 0}, {com.darkcraft.enemigos.AldeanoEnloquecido.GARROTE, 0, 0, 1}};
            for (int k = 0; k < 4; k++) {
                var c = com.darkcraft.enemigos.Enemigos.ALDEANO_ENLOQUECIDO.get().create(lvl);
                double x = o[0] + 4.0, z = o[2] - 2.7 + 1.8 * k;
                double y = o[1] > -900 ? o[1] : lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                        (int) Math.floor(x), (int) Math.floor(z));
                c.moveTo(x, y, z, 90F, 0F);
                c.setYBodyRot(90F);
                c.setYHeadRot(90F);
                c.setNoAi(true);
                lvl.addFreshEntity(c);
                c.preparar(cosas[k][0], cosas[k][1], cosas[k][2] == 1, cosas[k][3] == 1);
                ALDEANOS.add(c);
            }
            sp.teleportTo(lvl, o[0] - 1.8, ALDEANOS.get(0).getY() + 0.1, o[2], -90F, 8F);
            log("  aldeanos: cuatro aldeanos enloquecidos en " + (int) o[0] + "," + (int) ALDEANOS.get(0).getY() + "," + (int) o[2]);
        }));
        t += 40;
        atTicks(t, "captura: aldeano grupo", m -> {
            StringBuilder sb = new StringBuilder("  aldeanos: ");
            String[] texturas = {"darkcraft:entity/aldeano_enloquecido", "darkcraft:entity/aldeano_enloquecido_gris",
                    "darkcraft:entity/aldeano_enloquecido_rojo", "darkcraft:entity/aldeano_enloquecido"};
            for (int k = 0; k < 4; k++) {
                var c = aldeanoCliente(m, k);
                if (c == null) {
                    sb.append("[").append(k).append(": no esta en el cliente] ");
                    mal[0]++;
                    continue;
                }
                sb.append("[").append(k).append(": ").append(c.variante()).append(" ").append(c.textura())
                        .append(c.lleva("sombrero") ? " con sombrero" : "").append(c.lleva("mandil") ? " y mandil" : "").append(", ")
                        .append(BuiltInRegistries.ITEM.getKey(c.getMainHandItem().getItem()).getPath()).append(" y ")
                        .append(c.getOffhandItem().isEmpty() ? "nada" : BuiltInRegistries.ITEM.getKey(c.getOffhandItem().getItem()).getPath())
                        .append(", estilo \"").append(c.estilo()).append("\"; ").append(resumenAldeano(m, k)).append("] ");
                if (!c.textura().equals(texturas[k]) || c.llevaAntorcha() == (k == 1) || c.estilo().equals("dos_") != (k == 1)) mal[0]++;
            }
            log(sb.toString());
            shot(m, "cliente_aldeano01_grupo");
        });
        // de cerca: el de la cuchilla de frente, el de la horca de lado, el de la hoz de espaldas y de frente (el sombrero), la cara
        // del del garrote (la capucha)
        String[] nombres = {"cliente_aldeano02_frente", "cliente_aldeano03_horca_lado", "cliente_aldeano04_espalda",
                "cliente_aldeano05_sombrero", "cliente_aldeano06_cara"};
        for (int k = 0; k < 5; k++) {
            final int kk = k;
            atTicks(t + 10 + k * 20, "Aldeanos: " + nombres[k], m -> server(m, sp -> {
                var c = ALDEANOS.get(switch (kk) { case 0 -> 0; case 1 -> 1; case 2, 3 -> 2; default -> 3; });
                double x, y, z;
                float yaw, pitch;
                switch (kk) {
                    case 0 -> { x = c.getX() - 2.4; y = c.getY() + 0.4; z = c.getZ() + 0.4; yaw = -100F; pitch = 10F; }
                    case 1 -> { x = c.getX() + 0.2; y = c.getY() + 0.4; z = c.getZ() - 2.8; yaw = 0F; pitch = 8F; }
                    case 2 -> { x = c.getX() + 2.6; y = c.getY() + 0.45; z = c.getZ(); yaw = 90F; pitch = 10F; }
                    case 3 -> { x = c.getX() - 2.2; y = c.getY() + 0.5; z = c.getZ() - 0.6; yaw = -75F; pitch = 10F; }
                    default -> { x = c.getX() - 1.2; y = c.getY() + 0.08; z = c.getZ() + 0.1; yaw = -94F; pitch = -5F; }
                }
                sp.teleportTo(sp.serverLevel(), x, y, z, yaw, pitch);
                sp.setYHeadRot(yaw);
            }));
            atTicks(t + 22 + k * 20, "captura: " + nombres[k], m -> shot(m, nombres[kk]));
        }
        t += 120;
        // de noche: el fuego de las antorchas
        atTicks(t, "Aldeanos: de noche", m -> {
            fuegoAntes[0] = com.darkcraft.client.combate.FuegoAntorcha.veces;
            server(m, sp -> {
                sp.serverLevel().setDayTime(18000);
                var c = ALDEANOS.get(0);
                sp.teleportTo(sp.serverLevel(), c.getX() - 3.2, c.getY() + 0.5, c.getZ() + 1.6, -115F, 6F);
            });
        });
        atTicks(t + 34, "captura: aldeano noche", m -> {
            int veces = com.darkcraft.client.combate.FuegoAntorcha.veces - fuegoAntes[0];
            log("  aldeanos: de noche, el fuego de las antorchas ha salido " + veces + " veces");
            if (veces < 20) mal[0]++;
            shot(m, "cliente_aldeano07_noche");
        });
        atTicks(t + 40, "Aldeanos: de noche, de lejos", m -> server(m, sp -> {
            var c = ALDEANOS.get(1);
            sp.teleportTo(sp.serverLevel(), c.getX() - 6.5, c.getY() + 1.4, c.getZ(), -90F, 10F);
        }));
        atTicks(t + 56, "captura: aldeano noche lejos", m -> shot(m, "cliente_aldeano08_noche_grupo"));
        atTicks(t + 60, "Aldeanos: de dia otra vez", m -> server(m, sp -> {
            sp.serverLevel().setDayTime(6000);
            // (el que va a andar y a correr, con su IA unos ticks antes: si no, no esta en el suelo y no hace el camino)
            ALDEANOS.get(2).setNoAi(false);
        }));
        t += 80;
        // uno que anda (la ronda): el de la hoz, hacia el oeste
        atTicks(t, "Aldeanos: andar", m -> server(m, sp -> {
            var c = ALDEANOS.get(2);
            boolean camino = c.getNavigation().moveTo(c.getX() - 7.0, c.getY(), c.getZ() + 2.0, com.darkcraft.enemigos.AldeanoEnloquecido.ANDAR_K);
            log("  aldeanos: el de la hoz, en el suelo " + c.onGround() + ", el camino " + camino);
            sp.teleportTo(sp.serverLevel(), c.getX() - 1.0, c.getY() + 0.5, c.getZ() + 4.2, -165F, 8F);
        }));
        atTicks(t + 40, "captura: aldeano andar", m -> {
            String r = resumenAldeano(m, 2);
            log("  aldeanos: andando: " + r);
            if (!(valorResumen(r, "andar ") > 0.2F)) mal[0]++;
            shot(m, "cliente_aldeano09_andar");
        });
        t += 60;
        atTicks(t, "Aldeanos: correr", m -> server(m, sp -> {
            var c = ALDEANOS.get(2);
            boolean camino = c.getNavigation().moveTo(c.getX() + 10.0, c.getY(), c.getZ() - 1.0, com.darkcraft.enemigos.AldeanoEnloquecido.CORRER_K);
            log("  aldeanos: el de la hoz corre, el camino " + camino);
            sp.teleportTo(sp.serverLevel(), c.getX() + 5.0, c.getY() + 0.6, c.getZ() + 4.6, 160F, 8F);
        }));
        final double[] desde = new double[3];
        atTicks(t + 2, "Aldeanos: correr, desde", m -> server(m, sp -> {
            var c = ALDEANOS.get(2);
            desde[0] = c.getX();
            desde[2] = c.getZ();
        }));
        atTicks(t + 22, "captura: aldeano correr", m -> {
            String r = resumenAldeano(m, 2);
            log("  aldeanos: corriendo: " + r);
            if (!(valorResumen(r, "correr ") > 0.2F)) mal[0]++;
            shot(m, "cliente_aldeano10_correr");
        });
        atTicks(t + 22, "Aldeanos: lo que corre", m -> server(m, sp -> {
            var c = ALDEANOS.get(2);
            double v = Math.hypot(c.getX() - desde[0], c.getZ() - desde[2]) / 1.0;
            log(String.format(java.util.Locale.ROOT, "  aldeanos: en 1 s ha corrido %.2f bloques", v));
            if (v < 3.0) mal[0]++;
        }));
        atTicks(t + 30, "captura: aldeano correr 2", m -> shot(m, "cliente_aldeano11_correr2"));
        atTicks(t + 50, "Aldeanos: parar", m -> server(m, sp -> {
            var c = ALDEANOS.get(2);
            c.getNavigation().stop();
            c.setNoAi(true);
        }));
        t += 60;
        // las alertas: el de la horca (grita con ella en alto y la baja: dos_alerta) y el de la cuchilla
        atTicks(t, "Aldeanos: alerta con la horca", m -> server(m, sp -> {
            var c = ALDEANOS.get(1);
            sp.teleportTo(sp.serverLevel(), c.getX() - 3.2, c.getY() + 0.35, c.getZ() - 1.6, -62F, 6F);
            c.alertar();
        }));
        atTicks(t + 7, "captura: aldeano alerta horca", m -> {
            String r = resumenAldeano(m, 1);
            log("  aldeanos: alerta con la horca: " + r);
            if (!r.contains("dos_alerta")) mal[0]++;
            shot(m, "cliente_aldeano12_alerta_horca");
        });
        atTicks(t + 34, "captura: aldeano guardia horca", m -> {
            var c = aldeanoCliente(m, 1);
            boolean ok = c != null && c.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA && "dos_alerta".equals(c.clipDe("alerta"));
            log("  aldeanos: en guardia con la horca " + ok + "; " + resumenAldeano(m, 1));
            if (!ok) mal[0]++;
            shot(m, "cliente_aldeano13_guardia_horca");
        });
        atTicks(t + 40, "Aldeanos: alerta con la cuchilla", m -> server(m, sp -> {
            var c = ALDEANOS.get(0);
            sp.teleportTo(sp.serverLevel(), c.getX() - 3.0, c.getY() + 0.35, c.getZ() + 1.4, -115F, 6F);
            c.alertar();
        }));
        atTicks(t + 47, "captura: aldeano grita", m -> {
            String r = resumenAldeano(m, 0);
            log("  aldeanos: grita: " + r);
            if (!r.contains(" alerta ")) mal[0]++;
            shot(m, "cliente_aldeano14_grita");
        });
        atTicks(t + 74, "captura: aldeano guardia", m -> {
            log("  aldeanos: en guardia con la cuchilla: " + resumenAldeano(m, 0));
            shot(m, "cliente_aldeano15_guardia");
        });
        t += 80;
        // uno con su IA (el del garrote) contra el jugador (en supervivencia, sin dano): se acerca y le rodea (desde la 13d2, ataca)
        final int[] ataquesAntes = {0};
        final double[] minDist = {99};
        atTicks(t, "Aldeanos: con su IA", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
            sp.setGameMode(GameType.SURVIVAL);
            sp.getAbilities().flying = false;
            sp.onUpdateAbilities();
            sp.setInvulnerable(false);
            sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                    20 * 60, 4, false, false));
            var c = ALDEANOS.get(3);
            c.calmar();
            sp.teleportTo(lvl, c.getX() - 9.0, c.getY() + 0.05, c.getZ(), -90F, 4F);
            sp.setYHeadRot(-90F);
            c.setNoAi(false);
            ataquesAntes[0] = com.darkcraft.enemigos.SoldadoHueco.ataques;
        }));
        atTicks(t + 4, "Aldeanos: la camara", m -> {
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 6.0;
            com.darkcraft.client.combate.Camara.poner(150F, 14F);
        });
        for (int k = 10; k <= 200; k += 10) {
            final int kk = k;
            atTicks(t + k, "· aldeano con su IA", m -> server(m, sp -> {
                var c = ALDEANOS.get(3);
                minDist[0] = Math.min(minDist[0], c.distanceTo(sp));
                if (kk == 60 || kk == 140)
                    log(String.format(java.util.Locale.ROOT, "  aldeanos: con su IA a %.1f, %s, %s", c.distanceTo(sp),
                            c.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA ? "alerta" : "calma", c.accion().isEmpty() ? "-" : c.accion()));
            }));
        }
        atTicks(t + 70, "captura: aldeano acecha", m -> shot(m, "cliente_aldeano16_acecha"));
        atTicks(t + 150, "captura: aldeano rodea", m -> {
            log("  aldeanos: rodeando: " + resumenAldeano(m, 3));
            shot(m, "cliente_aldeano17_rodea");
        });
        atTicks(t + 205, "Aldeanos: con su IA, fin", m -> {
            server(m, sp -> {
                var c = ALDEANOS.get(3);
                int ataques = com.darkcraft.enemigos.SoldadoHueco.ataques - ataquesAntes[0];
                boolean ok = minDist[0] < 4.5;
                log(String.format(java.util.Locale.ROOT, "  aldeanos: con su IA se ha acercado hasta %.1f, ataques %d%s", minDist[0], ataques,
                        ok ? "" : "  MAL"));
                if (!ok) mal[0]++;
                c.setNoAi(true);
                c.getNavigation().stop();
                sp.setGameMode(GameType.CREATIVE);
                sp.getAbilities().flying = true;
                sp.onUpdateAbilities();
                sp.setInvulnerable(true);
            });
            m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
        });
        t += 215;
        // un golpe le tambalea (el de la cuchilla)
        atTicks(t, "Aldeanos: un golpe", m -> server(m, sp -> {
            var c = ALDEANOS.get(0);
            c.calmar();
            c.hacer("", c.getYRot());
            sp.teleportTo(sp.serverLevel(), c.getX() - 2.6, c.getY() + 0.3, c.getZ() + 1.4, -118F, 8F);
            c.hurt(sp.damageSources().playerAttack(sp), 4F);
            log("  aldeanos: el golpe: " + c.accion() + ", vida " + c.getHealth());
            if (!c.accion().startsWith("tambaleo")) mal[0]++;
        }));
        atTicks(t + 7, "captura: aldeano tambaleo", m -> shot(m, "cliente_aldeano18_tambaleo"));
        t += 30;
        // uno que muere (el de la horca): cae, se deshace en ceniza y se va
        atTicks(t, "Aldeanos: muerte", m -> server(m, sp -> {
            var c = ALDEANOS.get(1);
            c.calmar();
            sp.teleportTo(sp.serverLevel(), c.getX() - 2.4, c.getY() + 0.7, c.getZ() - 2.6, -45F, 22F);
            c.hurt(sp.damageSources().playerAttack(sp), 500F);
            log("  aldeanos: el de la horca, muerto " + c.isDeadOrDying());
        }));
        atTicks(t + 16, "captura: aldeano cae", m -> shot(m, "cliente_aldeano19_cae"));
        atTicks(t + 52, "captura: aldeano ceniza", m -> shot(m, "cliente_aldeano20_ceniza"));
        atTicks(t + 100, "Aldeanos: se ha ido", m -> server(m, sp -> {
            var c = ALDEANOS.get(1);
            boolean fuera = sp.serverLevel().getEntity(c.getId()) == null;
            log("  aldeanos: el muerto ya no esta en el mundo: " + fuera);
            if (!fuera) mal[0]++;
        }));
        t += 110;
        atTicks(t, "Aldeanos: fin", m -> {
            log("aldeano 13d1: mal " + mal[0]);
            server(m, sp -> {
                for (var c : ALDEANOS) if (sp.serverLevel().getEntity(c.getId()) != null) c.discard();
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
            });
        });
        return t + 10;
    }

    private static com.darkcraft.enemigos.AldeanoEnloquecido nuevoAldeano(ServerLevel lvl, double x, double z, float yaw, int variante,
                                                                         int color, boolean ia) {
        var c = com.darkcraft.enemigos.Enemigos.ALDEANO_ENLOQUECIDO.get().create(lvl);
        int y = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(x),
                (int) Math.floor(z));
        c.moveTo(x, y, z, yaw, 0F);
        c.setYBodyRot(yaw);
        c.setYHeadRot(yaw);
        c.setNoAi(!ia);
        lvl.addFreshEntity(c);
        c.preparar(variante, color, variante == com.darkcraft.enemigos.AldeanoEnloquecido.HOZ,
                variante == com.darkcraft.enemigos.AldeanoEnloquecido.CUCHILLA);
        ALDEANOS.add(c);
        return c;
    }

    /** Pone al jugador en {@code o} mirando al este y al aldeano a mano delante de el (al este, a {@code d}), quieto, mirandole. */
    private static void aldeanoDelante(com.darkcraft.enemigos.AldeanoEnloquecido c, ServerPlayer sp, double[] o, double d) {
        sp.teleportTo(sp.serverLevel(), o[0], o[1] + 0.05, o[2], -90F, 6F);
        sp.setYHeadRot(-90F);
        sp.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        c.setNoAi(true);
        c.getNavigation().stop();
        c.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        c.setHealth(c.getMaxHealth());
        c.moveTo(sp.getX() + d, sp.getY(), sp.getZ(), 90F, 0F);
        c.hacer("", 90F);
        c.setYRot(90F);
        c.setYBodyRot(90F);
        c.setYHeadRot(90F);
    }

    /** El jugador sin la resistencia y con hambre (asi no se cura mientras se mira lo que le quitan), con toda la vida. */
    private static void sinResistencia(ServerPlayer sp) {
        sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
        sp.stopUsingItem();
        sp.getFoodData().setFoodLevel(16);
        sp.getFoodData().setSaturation(0F);
        sp.setHealth(sp.getMaxHealth());
    }

    private static void conResistencia(ServerPlayer sp) {
        sp.getFoodData().setFoodLevel(20);
        sp.getFoodData().setSaturation(5F);
        sp.setHealth(sp.getMaxHealth());
        sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                20 * 900, 4, false, false));
    }

    /**
     * La pelea del aldeano enloquecido (parte 13d2): el de la cuchilla y la antorcha con su IA contra el jugador quieto (sin dano:
     * resistencia), que de vez en cuando le golpea (la primera vez que corta cada golpe, una captura); despues, a mano (sin IA) y al
     * jugador sin la resistencia: el frenesi (tres golpes en un solo ataque, y la sangre que se le acumula), el antorchazo (le
     * prende fuego y la quemadura le quita vida; su dano no le tambalea), se abalanza desde 3,8; con la horca, el pinchazo doble,
     * la clava, el barrido (le aparta) y la embestida desde 4,4; y el del garrote (aturde); y un rato con su IA el de la horca.
     * Capturas {@code cliente_aldpelea<NN>_<que>}; la linea "aldeano 13d2: ..." dice lo que fallo.
     */
    private static int aldeano13d2(int t0, boolean castillo) {
        int primero = steps.size();
        int fin = aldeano13d2Pasos(t0, castillo);
        steps.subList(primero, steps.size()).sort(java.util.Comparator.comparingInt(Step::at));
        return fin;
    }

    private static int aldeano13d2Pasos(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        final com.darkcraft.enemigos.AldeanoEnloquecido[] c = new com.darkcraft.enemigos.AldeanoEnloquecido[3];
        final java.util.Set<String> vistos = new java.util.TreeSet<>();
        final float[] vida = {0F};
        final net.minecraft.world.phys.Vec3[] antes = {null, null};
        atTicks(t, "Aldeanos (pelea): preparar", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 6.5;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            PELEA_VISTO.clear();
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                for (var x : ALDEANOS) if (lvl.getEntity(x.getId()) != null) x.discard();
                ALDEANOS.clear();
                o[0] = castillo ? 10730.5 : Math.floor(sp.getX()) + 0.5;
                o[2] = castillo ? -4214.5 : Math.floor(sp.getZ()) + 0.5;
                o[1] = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(o[0]),
                        (int) Math.floor(o[2]));
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.setInvulnerable(false);
                conResistencia(sp);
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
                sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 6F);
                sp.setYHeadRot(-90F);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = com.darkcraft.enemigos.SoldadoHueco.ataques = 0;
                com.darkcraft.enemigos.SoldadoHueco.tambaleos = 0;
                com.darkcraft.combate.Defensa.tambaleos = 0;
            });
        });
        // el de la cuchilla y la antorcha, con su IA, a 7 al este
        atTicks(t + 20, "Aldeanos (pelea): el de la cuchilla", m -> server(m, sp -> {
            c[0] = nuevoAldeano(sp.serverLevel(), o[0] + 7.0, o[2], 90F, com.darkcraft.enemigos.AldeanoEnloquecido.CUCHILLA, 0, true);
            log("  aldeano pelea: uno de la cuchilla y la antorcha a 7 del jugador, con su IA");
        }));
        atTicks(t + 24, "Aldeanos (pelea): la camara de lado", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 6.5;
            com.darkcraft.client.combate.Camara.poner(195F, 12F);
        });
        String[][] golpes = {{"tajo", "cliente_aldpelea01_tajo"}, {"reves", "cliente_aldpelea02_reves"},
                {"frenesi", "cliente_aldpelea03_frenesi"}, {"antorcha", "cliente_aldpelea04_antorcha"},
                {"abalanza", "cliente_aldpelea05_abalanza"}};
        for (int k = 30; k <= 430; k++) {
            final int kk = k;
            atTicks(t + k, "· aldeano pelea libre", m -> {
                var a0 = aldeanoCliente(m, 0);
                if (a0 == null) return;
                String acc = a0.accion();
                var clip = a0.clipAccion();
                float ta = a0.tAccion(0F);
                if (clip != null && clip.corta != null && com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta >= clip.corta[0]
                        && ta <= clip.corta[1]) {
                    vistos.add(acc);
                    for (String[] g : golpes)
                        if (g[0].equals(acc) && PELEA_VISTO.add("a:" + acc)) {
                            log("  aldeano pelea: " + acc + ": " + resumenAldeano(m, 0));
                            shot(m, g[1]);
                        }
                }
                if (kk % 90 == 0) pulsa(1);
                if (kk % 40 == 0) server(m, sp -> {
                    if (c[0] != null) log("  aldeano pelea: " + pelea(c[0], sp) + "; el jugador: " + com.darkcraft.combate.Combate.de(sp).clip);
                });
            });
        }
        t += 440;
        atTicks(t, "Aldeanos (pelea): lo de la pelea libre", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  aldeano pelea: empezo %d golpes y dio %d (el ultimo: %s); se vieron cortar %s;"
                            + " el jugador se tambaleo %d veces; el aldeano se tambaleo %d", com.darkcraft.enemigos.SoldadoHueco.ataques,
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, vistos,
                    com.darkcraft.combate.Defensa.tambaleos, com.darkcraft.enemigos.SoldadoHueco.tambaleos));
            if (com.darkcraft.enemigos.SoldadoHueco.ataques < 3 || com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || vistos.isEmpty())
                mal[0]++;
        }));
        // a mano: el frenesi, al jugador sin la resistencia: tres golpes en un solo ataque (y la sangre que se le acumula: o salta,
        // si ya llevaba de la pelea libre)
        final int[] sangraAntes = {0};
        atTicks(t + 4, "Aldeanos (pelea): el frenesi", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 4.4;
            com.darkcraft.client.combate.Camara.poner(200F, 6F);
            server(m, sp -> {
                aldeanoDelante(c[0], sp, o, 2.0);
                sinResistencia(sp);
                vida[0] = sp.getHealth();
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
                sangraAntes[0] = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.SANGRE, 0);
            });
        });
        atTicks(t + 10, "Aldeanos (pelea): su frenesi", m -> server(m, sp -> c[0].golpePrueba("frenesi", null, sp)));
        atTicks(t + 24, "captura: aldeano frenesi 1", m -> {
            log("  aldeano pelea: el frenesi: " + resumenAldeano(m, 0));
            shot(m, "cliente_aldpelea06_frenesi_1");
        });
        atTicks(t + 30, "captura: aldeano frenesi 2", m -> shot(m, "cliente_aldpelea07_frenesi_2"));
        atTicks(t + 50, "Aldeanos (pelea): lo del frenesi", m -> server(m, sp -> {
            float quito = vida[0] - sp.getHealth();
            float sangre = com.darkcraft.combate.Estados.acumulado(sp, com.darkcraft.combate.Estados.Efecto.SANGRE);
            int salto = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.SANGRE, 0) - sangraAntes[0];
            log(String.format(java.util.Locale.ROOT, "  aldeano pelea: el frenesi dio %d golpes (%s) y le quito %.1f; la sangre acumulada %.0f"
                            + " (salto %d); %s", com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe,
                    quito, sangre, salto, pelea(c[0], sp)));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 3 || quito < 6F || (sangre < 59F && salto < 1)) mal[0]++;
            conResistencia(sp);
        }));
        t += 60;
        // el antorchazo: le prende fuego (la quemadura le quita vida, sin tambalearle)
        final int[] tambAntes = {0};
        atTicks(t, "Aldeanos (pelea): el antorchazo", m -> {
            com.darkcraft.client.combate.Camara.poner(160F, 8F);
            server(m, sp -> {
                aldeanoDelante(c[0], sp, o, 1.9);
                sinResistencia(sp);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            });
        });
        atTicks(t + 6, "Aldeanos (pelea): su antorchazo", m -> server(m, sp -> c[0].golpePrueba("antorcha", null, sp)));
        atTicks(t + 15, "captura: aldeano antorchazo", m -> {
            log("  aldeano pelea: el antorchazo: " + resumenAldeano(m, 0));
            shot(m, "cliente_aldpelea08_antorchazo");
        });
        atTicks(t + 22, "Aldeanos (pelea): ardiendo", m -> server(m, sp -> {
            vida[0] = sp.getHealth();
            tambAntes[0] = com.darkcraft.combate.Defensa.tambaleos;
            boolean arde = com.darkcraft.combate.Estados.activo(sp, com.darkcraft.combate.Estados.Efecto.FUEGO);
            log("  aldeano pelea: el antorchazo dio " + com.darkcraft.enemigos.SoldadoHueco.golpesDados + " ("
                    + com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe + "); arde " + arde);
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("antorcha")
                    || !arde) mal[0]++;
        }));
        atTicks(t + 30, "Aldeanos (pelea): la camara del fuego", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 3.6;
            com.darkcraft.client.combate.Camara.poner(120F, 12F);
        });
        atTicks(t + 40, "captura: aldeano quema", m -> shot(m, "cliente_aldpelea09_quema"));
        atTicks(t + 52, "Aldeanos (pelea): lo de la quemadura", m -> server(m, sp -> {
            float quito = vida[0] - sp.getHealth();
            int tamb = com.darkcraft.combate.Defensa.tambaleos - tambAntes[0];
            log(String.format(java.util.Locale.ROOT, "  aldeano pelea: la quemadura le quito %.1f en 1,5 s; el jugador se tambaleo %d veces mientras",
                    quito, tamb));
            if (quito < 2F || tamb > 0) mal[0]++;
            conResistencia(sp);
        }));
        t += 80;
        // se abalanza desde 3,8: se echa adelante y le da
        atTicks(t, "Aldeanos (pelea): se abalanza", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 5.2;
            com.darkcraft.client.combate.Camara.poner(205F, 8F);
            server(m, sp -> {
                aldeanoDelante(c[0], sp, o, 3.8);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            });
        });
        atTicks(t + 30, "Aldeanos (pelea): su salto", m -> server(m, sp -> {
            antes[0] = c[0].position();
            c[0].golpePrueba("abalanza", null, sp);
        }));
        atTicks(t + 42, "captura: aldeano en el aire", m -> {
            log("  aldeano pelea: se abalanza: " + resumenAldeano(m, 0));
            shot(m, "cliente_aldpelea10_salto");
        });
        atTicks(t + 49, "captura: aldeano cae", m -> shot(m, "cliente_aldpelea11_salto_cae"));
        atTicks(t + 70, "Aldeanos (pelea): lo del salto", m -> server(m, sp -> {
            double salto = antes[0] == null ? 0 : c[0].position().distanceTo(antes[0]);
            log(String.format(java.util.Locale.ROOT, "  aldeano pelea: se abalanzo %.2f (ahora a %.1f); dados %d (%s)", salto, c[0].distanceTo(sp),
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("abalanza")
                    || salto < 2.0) mal[0]++;
        }));
        t += 80;
        // con la horca: el pinchazo doble
        atTicks(t, "Aldeanos (pelea): el de la horca", m -> server(m, sp -> {
            c[0].discard();
            sp.teleportTo(sp.serverLevel(), o[0], o[1] + 0.05, o[2], -90F, 6F);
            c[1] = nuevoAldeano(sp.serverLevel(), o[0] + 2.7, o[2], 90F, com.darkcraft.enemigos.AldeanoEnloquecido.HORCA, 1, false);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
        }));
        atTicks(t + 4, "Aldeanos (pelea): la camara de la horca", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 6.0;
            com.darkcraft.client.combate.Camara.poner(205F, 10F);
        });
        atTicks(t + 30, "Aldeanos (pelea): su pinchazo", m -> server(m, sp -> {
            aldeanoDelante(c[1], sp, o, 2.7);
            c[1].golpePrueba("estocada", "estocada", sp);
        }));
        atTicks(t + 39, "captura: aldeano pinchazo", m -> {
            log("  aldeano pelea: el pinchazo: " + resumenAldeano(m, 1));
            shot(m, "cliente_aldpelea12_pinchazo");
        });
        atTicks(t + 80, "Aldeanos (pelea): lo del pinchazo", m -> server(m, sp -> {
            log("  aldeano pelea: el pinchazo doble: dados " + com.darkcraft.enemigos.SoldadoHueco.golpesDados + " ("
                    + com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe + "); " + pelea(c[1], sp));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 2 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("estocada"))
                mal[0]++;
        }));
        t += 90;
        // la clava
        atTicks(t, "Aldeanos (pelea): la clava", m -> server(m, sp -> {
            aldeanoDelante(c[1], sp, o, 2.5);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            c[1].golpePrueba("clavar", null, sp);
        }));
        atTicks(t + 9, "captura: aldeano clava arriba", m -> shot(m, "cliente_aldpelea13_clava_arriba"));
        atTicks(t + 14, "captura: aldeano clava", m -> {
            log("  aldeano pelea: la clava: " + resumenAldeano(m, 1));
            shot(m, "cliente_aldpelea14_clava");
        });
        atTicks(t + 34, "Aldeanos (pelea): lo de la clava", m -> server(m, sp -> {
            log("  aldeano pelea: la clava: dados " + com.darkcraft.enemigos.SoldadoHueco.golpesDados + " ("
                    + com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe + ")");
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("clavar"))
                mal[0]++;
        }));
        t += 40;
        // el barrido (le aparta)
        atTicks(t, "Aldeanos (pelea): el barrido", m -> server(m, sp -> {
            aldeanoDelante(c[1], sp, o, 2.1);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            antes[1] = sp.position();
            c[1].golpePrueba("barrido", null, sp);
        }));
        atTicks(t + 10, "captura: aldeano barrido", m -> {
            log("  aldeano pelea: el barrido: " + resumenAldeano(m, 1));
            shot(m, "cliente_aldpelea15_barrido");
        });
        atTicks(t + 34, "Aldeanos (pelea): lo del barrido", m -> server(m, sp -> {
            double aparta = antes[1] == null ? 0 : sp.position().distanceTo(antes[1]);
            log(String.format(java.util.Locale.ROOT, "  aldeano pelea: el barrido: dados %d (%s); al jugador le aparto %.2f",
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, aparta));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("barrido")
                    || aparta < 0.3) mal[0]++;
        }));
        t += 40;
        // la embestida desde 4,4
        atTicks(t, "Aldeanos (pelea): la embestida", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 7.0;
            server(m, sp -> {
                aldeanoDelante(c[1], sp, o, 4.4);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            });
        });
        atTicks(t + 20, "Aldeanos (pelea): su embestida", m -> server(m, sp -> {
            antes[0] = c[1].position();
            c[1].golpePrueba("embestida", null, sp);
        }));
        atTicks(t + 28, "captura: aldeano embiste", m -> {
            log("  aldeano pelea: la embestida: " + resumenAldeano(m, 1));
            shot(m, "cliente_aldpelea16_embestida");
        });
        atTicks(t + 34, "captura: aldeano embiste 2", m -> shot(m, "cliente_aldpelea17_embestida_mete"));
        atTicks(t + 56, "Aldeanos (pelea): lo de la embestida", m -> server(m, sp -> {
            double corrio = antes[0] == null ? 0 : c[1].position().distanceTo(antes[0]);
            log(String.format(java.util.Locale.ROOT, "  aldeano pelea: la embestida: corrio %.2f; dados %d (%s)", corrio,
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("embestida")
                    || corrio < 2.0) mal[0]++;
        }));
        t += 60;
        // el del garrote: aturde (lo acumulado salta con el cuarto golpe)
        final int[] aturdeAntes = {0};
        atTicks(t, "Aldeanos (pelea): el del garrote", m -> server(m, sp -> {
            c[1].discard();
            c[2] = nuevoAldeano(sp.serverLevel(), o[0] + 2.0, o[2], 90F, com.darkcraft.enemigos.AldeanoEnloquecido.GARROTE, 2, false);
            aldeanoDelante(c[2], sp, o, 2.0);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            aturdeAntes[0] = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.ATURDIR, 0);
        }));
        atTicks(t + 10, "Aldeanos (pelea): su tanda 1", m -> server(m, sp -> c[2].golpePrueba("tajo", "reves", sp)));
        atTicks(t + 50, "Aldeanos (pelea): su tanda 2", m -> server(m, sp -> {
            aldeanoDelante(c[2], sp, o, 2.0);
            c[2].golpePrueba("tajo", "reves", sp);
        }));
        atTicks(t + 70, "captura: aldeano garrote", m -> shot(m, "cliente_aldpelea18_garrote"));
        atTicks(t + 92, "Aldeanos (pelea): lo del garrote", m -> server(m, sp -> {
            int aturde = com.darkcraft.combate.Estados.SALTOS.getOrDefault(com.darkcraft.combate.Estados.Efecto.ATURDIR, 0) - aturdeAntes[0];
            float acum = com.darkcraft.combate.Estados.acumulado(sp, com.darkcraft.combate.Estados.Efecto.ATURDIR);
            log(String.format(java.util.Locale.ROOT, "  aldeano pelea: el garrote dio %d golpes; aturdio %d veces (acumulado %.0f)",
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, aturde, acum));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 2 || (com.darkcraft.enemigos.SoldadoHueco.golpesDados >= 4 && aturde < 1)
                    || (aturde < 1 && acum < 25F)) mal[0]++;
        }));
        t += 100;
        // y un rato con su IA, el de la horca, desde 6
        atTicks(t, "Aldeanos (pelea): la horca con su IA", m -> server(m, sp -> {
            c[2].discard();
            c[1] = nuevoAldeano(sp.serverLevel(), o[0] + 6.0, o[2], 90F, com.darkcraft.enemigos.AldeanoEnloquecido.HORCA, 0, false);
            aldeanoDelante(c[1], sp, o, 6.0);
            c[1].setNoAi(false);
            com.darkcraft.enemigos.SoldadoHueco.ataques = 0;
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
        }));
        for (int k = 6; k <= 246; k++) {
            final int kk = k;
            atTicks(t + k, "· aldeano de la horca", m -> {
                var a1 = aldeanoCliente(m, ALDEANOS.size() - 1);
                if (a1 == null) return;
                String acc = a1.accion();
                var clip = a1.clipAccion();
                float ta = a1.tAccion(0F);
                if (clip != null && clip.corta != null && com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta >= clip.corta[0]
                        && ta <= clip.corta[1]) {
                    vistos.add("horca:" + acc);
                    if (PELEA_VISTO.add("h:golpe")) {
                        log("  aldeano pelea: el de la horca, " + acc + ": " + resumenAldeano(m, ALDEANOS.size() - 1));
                        shot(m, "cliente_aldpelea19_horca_" + acc);
                    }
                }
                if (kk % 60 == 0) server(m, sp -> log("  aldeano pelea (horca): " + pelea(c[1], sp)));
            });
        }
        t += 250;
        atTicks(t, "Aldeanos (pelea): fin", m -> {
            server(m, sp -> {
                log(String.format(java.util.Locale.ROOT, "  aldeano pelea: el de la horca empezo %d golpes y dio %d (%s); se vieron cortar %s",
                        com.darkcraft.enemigos.SoldadoHueco.ataques, com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                        com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, vistos));
                if (com.darkcraft.enemigos.SoldadoHueco.ataques < 1) mal[0]++;
                for (var x : ALDEANOS) if (sp.serverLevel().getEntity(x.getId()) != null) x.discard();
                ALDEANOS.clear();
                sp.stopUsingItem();
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
                sp.getFoodData().setFoodLevel(20);
                sp.setHealth(sp.getMaxHealth());
            });
            log("aldeano 13d2: mal " + mal[0]);
            com.darkcraft.client.combate.Fijar.soltar();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            m.options.keyUse.setDown(false);
        });
        return t + 10;
    }

    private static com.darkcraft.enemigos.CaballeroAcorazado nuevoCaballero(ServerLevel lvl, double x, double z, float yaw, int variante,
                                                                            boolean capitan, boolean ia) {
        var c = com.darkcraft.enemigos.Enemigos.CABALLERO_ACORAZADO.get().create(lvl);
        int y = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(x),
                (int) Math.floor(z));
        c.moveTo(x, y, z, yaw, 0F);
        c.setYBodyRot(yaw);
        c.setYHeadRot(yaw);
        c.setNoAi(!ia);
        lvl.addFreshEntity(c);
        c.preparar(variante, capitan);
        CABALLEROS.add(c);
        return c;
    }

    /**
     * Pone al jugador en {@code o} mirando al este y al caballero a mano delante de el (al este, a {@code d}), quieto y sin hacer
     * nada, mirandole. (Los tambaleos van echando atras al jugador: en la build 184 acabo contra el muro del patio y las capturas
     * salian tapadas.)
     */
    private static void caballeroDelante(com.darkcraft.enemigos.CaballeroAcorazado k, ServerPlayer sp, double[] o, double d) {
        sp.teleportTo(sp.serverLevel(), o[0], o[1] + 0.05, o[2], -90F, 6F);
        sp.setYHeadRot(-90F);
        sp.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        k.setNoAi(true);
        k.getNavigation().stop();
        k.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        k.setHealth(k.getMaxHealth());
        k.moveTo(sp.getX() + d, sp.getY(), sp.getZ(), 90F, 0F);
        k.hacer("", 90F);
        k.setYRot(90F);
        k.setYBodyRot(90F);
        k.setYHeadRot(90F);
        k.cubrir(false);
    }

    /**
     * La pelea del caballero acorazado (parte 13c2): el del mandoble con su IA contra el jugador quieto (sin dano: resistencia), que
     * de vez en cuando le golpea (la primera vez de cada golpe, una captura); despues, a mano (sin IA): el golpe de arriba abajo al
     * jugador sin la resistencia (su dano: 11), lo fuerte de sus golpes (un golpe de 20 le tambalea quieto y no mientras ataca), su
     * tajo desviado (dos_desviado, abierto) y el critico de frente, la estocada desde lejos (3,8) y la tanda del tajo y el reves; y
     * el de la espada y el escudo: el salto desde 4,2, el aguante de su escudo y un rato de pelea con su IA. Capturas
     * {@code cliente_cabpelea<NN>_<que>}; la linea "caballero 13c2: ..." dice lo que fallo.
     */
    private static int caballero13c2(int t0, boolean castillo) {
        // (los pasos, por orden de cuando van: los que miran algo cada tick se ponen despues de las capturas)
        int primero = steps.size();
        int fin = caballero13c2Pasos(t0, castillo);
        steps.subList(primero, steps.size()).sort(java.util.Comparator.comparingInt(Step::at));
        return fin;
    }

    private static int caballero13c2Pasos(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        final com.darkcraft.enemigos.CaballeroAcorazado[] c = new com.darkcraft.enemigos.CaballeroAcorazado[2];
        final java.util.Set<String> vistos = new java.util.TreeSet<>();
        atTicks(t, "Caballeros (pelea): preparar", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 7.0;
            // (lo que hace el jugador, hacia el este: hacia el caballero)
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            PELEA_VISTO.clear();
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                for (var x : CABALLEROS) if (lvl.getEntity(x.getId()) != null) x.discard();
                CABALLEROS.clear();
                o[0] = castillo ? 10730.5 : Math.floor(sp.getX()) + 0.5;
                o[2] = castillo ? -4214.5 : Math.floor(sp.getZ()) + 0.5;
                o[1] = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(o[0]),
                        (int) Math.floor(o[2]));
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.setInvulnerable(false);
                sp.setHealth(sp.getMaxHealth());
                sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                        20 * 900, 4, false, false));
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESCUDO.get()));
                sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 6F);
                sp.setYHeadRot(-90F);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = com.darkcraft.enemigos.SoldadoHueco.parados = 0;
                com.darkcraft.enemigos.SoldadoHueco.rotas = com.darkcraft.enemigos.SoldadoHueco.desviados = 0;
                com.darkcraft.enemigos.SoldadoHueco.tambaleos = com.darkcraft.enemigos.SoldadoHueco.avisos = 0;
                com.darkcraft.enemigos.SoldadoHueco.ataques = 0;
                com.darkcraft.combate.Defensa.parados = com.darkcraft.combate.Defensa.desviados = 0;
                com.darkcraft.combate.Defensa.tambaleos = com.darkcraft.combate.Defensa.rotas = 0;
            });
        });
        // el del mandoble, con su IA, a 7 al este
        atTicks(t + 20, "Caballeros (pelea): el del mandoble", m -> server(m, sp -> {
            c[0] = nuevoCaballero(sp.serverLevel(), o[0] + 7.0, o[2], 90F, com.darkcraft.enemigos.CaballeroAcorazado.MANDOBLE, false, true);
            log("  caballero pelea: uno del mandoble a 7 del jugador, con su IA");
        }));
        atTicks(t + 24, "Caballeros (pelea): la camara de lado", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 7.5;
            com.darkcraft.client.combate.Camara.poner(190F, 12F);
        });
        // la pelea libre: 20 s; cada tick se mira lo que hace (la primera vez que corta cada golpe, una captura)
        String[][] golpes = {{"tajo", "cliente_cabpelea01_tajo"}, {"reves", "cliente_cabpelea02_reves"},
                {"golpe", "cliente_cabpelea03_golpe"}, {"estocada", "cliente_cabpelea04_estocada"}};
        for (int k = 30; k <= 430; k++) {
            final int kk = k;
            atTicks(t + k, "· caballero pelea libre", m -> {
                var k0 = caballeroCliente(m, 0);
                if (k0 == null) return;
                String acc = k0.accion();
                var clip = k0.clipAccion();
                float ta = k0.tAccion(0F);
                if (clip != null && clip.corta != null && com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta >= clip.corta[0]
                        && ta <= clip.corta[1]) {
                    vistos.add(acc);
                    for (String[] g : golpes)
                        if (g[0].equals(acc) && PELEA_VISTO.add("c:" + acc)) {
                            log("  caballero pelea: " + acc + ": " + resumenCaballero(m, 0));
                            shot(m, g[1]);
                        }
                }
                if (kk % 80 == 0) pulsa(1);
                if (kk % 40 == 0) server(m, sp -> {
                    if (c[0] != null) log("  caballero pelea: " + pelea(c[0], sp) + "; el jugador: " + com.darkcraft.combate.Combate.de(sp).clip);
                });
            });
        }
        t += 440;
        atTicks(t, "Caballeros (pelea): lo de la pelea libre", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  caballero pelea: empezo %d golpes y dio %d (el ultimo: %s); se vieron cortar %s;"
                            + " el jugador se tambaleo %d veces; el caballero se tambaleo %d", com.darkcraft.enemigos.SoldadoHueco.ataques,
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, vistos,
                    com.darkcraft.combate.Defensa.tambaleos, com.darkcraft.enemigos.SoldadoHueco.tambaleos));
            if (com.darkcraft.enemigos.SoldadoHueco.ataques < 2 || com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || vistos.isEmpty())
                mal[0]++;
        }));
        // a mano: el golpe de arriba abajo, al jugador sin la resistencia (su dano en normal: 11 de los 20)
        final float[] vidaAntes = {0F};
        atTicks(t + 4, "Caballeros (pelea): el golpe", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 6.0;
            com.darkcraft.client.combate.Camara.poner(200F, 10F);
            server(m, sp -> {
                caballeroDelante(c[0], sp, o, 2.6);
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
                sp.stopUsingItem();
                // (con hambre: asi no se cura solo mientras se mira lo que le quito)
                sp.getFoodData().setFoodLevel(16);
                sp.getFoodData().setSaturation(0F);
                sp.setHealth(sp.getMaxHealth());
                vidaAntes[0] = sp.getHealth();
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            });
        });
        atTicks(t + 10, "Caballeros (pelea): su golpe", m -> server(m, sp -> c[0].hacer("golpe", c[0].yawHacia(sp))));
        atTicks(t + 25, "captura: caballero golpe arriba", m -> {
            log("  caballero pelea: el golpe, arriba: " + resumenCaballero(m, 0));
            shot(m, "cliente_cabpelea05_golpe_arriba");
        });
        atTicks(t + 30, "captura: caballero golpe abajo", m -> shot(m, "cliente_cabpelea06_golpe_suelo"));
        atTicks(t + 40, "Caballeros (pelea): lo del golpe", m -> {
            String r = resumenCaballero(m, 0);
            server(m, sp -> {
                float quito = vidaAntes[0] - sp.getHealth();
                log(String.format(java.util.Locale.ROOT, "  caballero pelea: el golpe le quito %.1f al jugador (de %.1f); dados %d (%s); en el cliente %s",
                        quito, vidaAntes[0], com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, r));
                if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("golpe")
                        || quito < 10.4F || quito > 11.6F || !r.contains("dos_golpe")) mal[0]++;
                sp.getFoodData().setFoodLevel(20);
                sp.getFoodData().setSaturation(5F);
                sp.setHealth(sp.getMaxHealth());
                sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                        20 * 900, 4, false, false));
            });
        });
        t += 50;
        // lo fuerte de sus golpes: un golpe de 20 le tambalea quieto (su postura es 18) y no mientras ataca (32,4)
        final boolean[] tamb = {false, false};
        atTicks(t, "Caballeros (pelea): un golpe quieto", m -> server(m, sp -> {
            caballeroDelante(c[0], sp, o, 2.6);
            c[0].hurt(sp.damageSources().playerAttack(sp), 20F);
            tamb[0] = c[0].accion().startsWith("tambaleo") || c[0].accion().startsWith("dos_tambaleo");
            log("  caballero pelea: quieto, un golpe de 20: " + pelea(c[0], sp));
        }));
        atTicks(t + 40, "Caballeros (pelea): su golpe otra vez", m -> server(m, sp -> {
            caballeroDelante(c[0], sp, o, 2.6);
            c[0].hacer("golpe", c[0].yawHacia(sp));
        }));
        atTicks(t + 52, "Caballeros (pelea): un golpe mientras ataca", m -> server(m, sp -> {
            c[0].hurt(sp.damageSources().playerAttack(sp), 20F);
            tamb[1] = !"golpe".equals(c[0].accion());
            log("  caballero pelea: atacando, un golpe de 20: " + pelea(c[0], sp));
            if (!tamb[0] || tamb[1]) mal[0]++;
        }));
        t += 90;
        // su tajo, desviado con el escudo del jugador al empezar la guardia: dos_desviado (abierto) y el critico de frente
        final long[] tajo = {0};
        atTicks(t, "Caballeros (pelea): su tajo", m -> server(m, sp -> {
            c[0].getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).setBaseValue(200.0);
            caballeroDelante(c[0], sp, o, 2.4);
            c[0].hacer("tajo", c[0].yawHacia(sp));
            tajo[0] = sp.level().getGameTime();
            com.darkcraft.combate.Defensa.desviados = 0;
            com.darkcraft.enemigos.SoldadoHueco.desviados = 0;
        }));
        for (int k = 1; k <= 16; k++)
            atTicks(t + k, "· la guardia del jugador", m -> server(m, sp -> {
                // (la guardia con el escudo, 2 ticks antes de que corte el tajo: dentro de las del desvio)
                if (tajo[0] == 0 || sp.isUsingItem() || sp.level().getGameTime() < tajo[0] + 11) return;
                var e = com.darkcraft.combate.Combate.de(sp);
                double ahora = sp.level().getGameTime();
                e.puedeParar = true;
                e.guardiaDesde = ahora;
                e.ultimaGuardia = ahora;
                sp.startUsingItem(net.minecraft.world.InteractionHand.OFF_HAND);
            }));
        final boolean[] abierto = {false};
        for (int k = 14; k <= 34; k++)
            atTicks(t + k, "· desviado", m -> {
                var k0 = caballeroCliente(m, 0);
                if (k0 != null && "desviado".equals(k0.accion()) && k0.tAccion(0F) > 0.35F && PELEA_VISTO.add("c:desviado")) {
                    log("  caballero pelea: desviado: " + resumenCaballero(m, 0) + "; abierto " + k0.abierto());
                    abierto[0] = k0.abierto() && resumenCaballero(m, 0).contains("dos_desviado");
                    shot(m, "cliente_cabpelea07_desviado");
                    server(m, sp -> sp.stopUsingItem());
                }
            });
        // el critico de frente (abierto, desde 0,25 s del desviado), con el golpe de siempre
        atTicks(t + 26, "Caballeros (pelea): el critico", m -> pulsa(1));
        atTicks(t + 48, "captura: caballero critico", m -> shot(m, "cliente_cabpelea08_critico"));
        atTicks(t + 50, "Caballeros (pelea): lo del desvio", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  caballero pelea: desviados (el jugador) %d, (el caballero) %d; abierto %s; %s",
                    com.darkcraft.combate.Defensa.desviados, com.darkcraft.enemigos.SoldadoHueco.desviados, abierto[0], pelea(c[0], sp)));
            if (com.darkcraft.combate.Defensa.desviados < 1 || com.darkcraft.enemigos.SoldadoHueco.desviados < 1 || !abierto[0]) mal[0]++;
            if (!c[0].enCritico()) {
                log("  caballero pelea: no esta recibiendo el critico");
                mal[0]++;
            }
            sp.stopUsingItem();
        }));
        t += 150;
        // la estocada desde lejos (3,8): se echa adelante y le llega
        atTicks(t, "Caballeros (pelea): la estocada", m -> server(m, sp -> {
            caballeroDelante(c[0], sp, o, 3.8);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
        }));
        atTicks(t + 4, "Caballeros (pelea): su estocada", m -> server(m, sp -> c[0].hacer("estocada", c[0].yawHacia(sp))));
        atTicks(t + 19, "captura: caballero estocada", m -> shot(m, "cliente_cabpelea09_estocada_lejos"));
        atTicks(t + 36, "Caballeros (pelea): lo de la estocada", m -> server(m, sp -> {
            log("  caballero pelea: la estocada desde 3,8: dados " + com.darkcraft.enemigos.SoldadoHueco.golpesDados + " ("
                    + com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe + "); " + pelea(c[0], sp));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("estocada"))
                mal[0]++;
        }));
        t += 44;
        // la tanda: el tajo y el reves que le sigue
        atTicks(t, "Caballeros (pelea): la tanda", m -> server(m, sp -> {
            caballeroDelante(c[0], sp, o, 2.4);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
            c[0].golpePrueba("tajo", "reves", sp);
        }));
        atTicks(t + 26, "captura: caballero reves", m -> {
            log("  caballero pelea: el reves: " + resumenCaballero(m, 0));
            shot(m, "cliente_cabpelea10_reves");
        });
        atTicks(t + 50, "Caballeros (pelea): lo de la tanda", m -> server(m, sp -> {
            log("  caballero pelea: la tanda: dados " + com.darkcraft.enemigos.SoldadoHueco.golpesDados + " ("
                    + com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe + "); " + pelea(c[0], sp));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 2 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("reves"))
                mal[0]++;
        }));
        t += 56;
        // el de la espada y el escudo: el salto desde 4,2
        final net.minecraft.world.phys.Vec3[] antesSalto = {null};
        atTicks(t, "Caballeros (pelea): el del escudo", m -> server(m, sp -> {
            c[0].discard();
            sp.teleportTo(sp.serverLevel(), o[0], o[1] + 0.05, o[2], -90F, 6F);
            sp.setYHeadRot(-90F);
            sp.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
            c[1] = nuevoCaballero(sp.serverLevel(), o[0] + 4.2, o[2], 90F, com.darkcraft.enemigos.CaballeroAcorazado.ESPADA_ESCUDO,
                    false, false);
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
        }));
        atTicks(t + 4, "Caballeros (pelea): la camara del salto", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 7.0;
            com.darkcraft.client.combate.Camara.poner(195F, 10F);
        });
        atTicks(t + 40, "Caballeros (pelea): su salto", m -> server(m, sp -> {
            antesSalto[0] = c[1].position();
            c[1].hacer("salto", c[1].yawHacia(sp));
        }));
        atTicks(t + 52, "captura: caballero salto", m -> {
            log("  caballero pelea: el salto: " + resumenCaballero(m, 1));
            shot(m, "cliente_cabpelea11_salto");
        });
        atTicks(t + 58, "captura: caballero salto cae", m -> shot(m, "cliente_cabpelea12_salto_cae"));
        atTicks(t + 80, "Caballeros (pelea): lo del salto", m -> server(m, sp -> {
            double salto = antesSalto[0] == null ? 0 : c[1].position().distanceTo(antesSalto[0]);
            log(String.format(java.util.Locale.ROOT, "  caballero pelea: el salto desde 4,2: se echo adelante %.2f (ahora a %.1f); dados %d (%s);"
                            + " el escudo aguanta %.0f", salto, c[1].distanceTo(sp), com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                    com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, c[1].aguanteEscudo()));
            if (com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1 || !com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe.startsWith("salto")
                    || salto < 2.0 || c[1].aguanteEscudo() < 99F) mal[0]++;
        }));
        t += 86;
        // y un rato de pelea con su IA, desde 6
        atTicks(t, "Caballeros (pelea): el del escudo con su IA", m -> server(m, sp -> {
            caballeroDelante(c[1], sp, o, 6.0);
            c[1].setNoAi(false);
            com.darkcraft.enemigos.SoldadoHueco.ataques = 0;
            com.darkcraft.enemigos.SoldadoHueco.golpesDados = 0;
        }));
        for (int k = 6; k <= 246; k++) {
            final int kk = k;
            atTicks(t + k, "· caballero del escudo", m -> {
                var k1 = caballeroCliente(m, 1);
                if (k1 == null) return;
                String acc = k1.accion();
                var clip = k1.clipAccion();
                float ta = k1.tAccion(0F);
                if (clip != null && clip.corta != null && com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta >= clip.corta[0]
                        && ta <= clip.corta[1]) {
                    vistos.add("escudo:" + acc);
                    if (PELEA_VISTO.add("c1:golpe")) {
                        log("  caballero pelea: el del escudo, " + acc + ": " + resumenCaballero(m, 1));
                        shot(m, "cliente_cabpelea13_escudo_" + acc);
                    }
                }
                if (kk % 60 == 0) server(m, sp -> log("  caballero pelea (escudo): " + pelea(c[1], sp)));
            });
        }
        t += 250;
        atTicks(t, "Caballeros (pelea): fin", m -> {
            server(m, sp -> {
                log(String.format(java.util.Locale.ROOT, "  caballero pelea: el del escudo empezo %d golpes y dio %d (%s); se vieron cortar %s",
                        com.darkcraft.enemigos.SoldadoHueco.ataques, com.darkcraft.enemigos.SoldadoHueco.golpesDados,
                        com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe, vistos));
                if (com.darkcraft.enemigos.SoldadoHueco.ataques < 1) mal[0]++;
                for (var x : CABALLEROS) if (sp.serverLevel().getEntity(x.getId()) != null) x.discard();
                CABALLEROS.clear();
                sp.stopUsingItem();
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
                sp.setHealth(sp.getMaxHealth());
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
            });
            log("caballero 13c2: mal " + mal[0]);
            com.darkcraft.client.combate.Fijar.soltar();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            m.options.keyUse.setDown(false);
        });
        return t + 10;
    }

    /** Para la prueba de la pelea: lo que ya se ha capturado (una vez cada cosa) y el soldado de cada momento. */
    private static final java.util.Set<String> PELEA_VISTO = new java.util.HashSet<>();

    private static com.darkcraft.enemigos.SoldadoHueco nuevoHueco(ServerLevel lvl, double x, double z, float yaw, int variante, boolean ia) {
        var h = com.darkcraft.enemigos.Enemigos.SOLDADO_HUECO.get().create(lvl);
        int y = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(x),
                (int) Math.floor(z));
        h.moveTo(x, y, z, yaw, 0F);
        h.setYBodyRot(yaw);
        h.setYHeadRot(yaw);
        h.setNoAi(!ia);
        lvl.addFreshEntity(h);
        h.preparar(variante);
        HUECOS.add(h);
        return h;
    }

    private static String pelea(com.darkcraft.enemigos.SoldadoHueco h, ServerPlayer sp) {
        return String.format(java.util.Locale.ROOT, "%s %.2f s, a %.1f, %s, cubierto %s, vida %.1f, escudo %.0f", h.accion().isEmpty() ? "-"
                : h.accion(), h.tAccion(0F), h.distanceTo(sp), h.estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA ? "alerta" : "calma",
                h.cubierto(), h.getHealth(), h.aguanteEscudo());
    }

    /**
     * La pelea del soldado hueco (parte 13b2): uno de espada y escudo, con su IA, contra el jugador quieto (sin dano: resistencia),
     * que de vez en cuando le golpea: se pone alerta, se acerca, rodea, se cubre y ataca (la primera vez de cada cosa, una
     * captura); despues, a mano (sin IA): cubierto, los golpes del jugador en el escudo hasta que se le rompe la guardia
     * (abierto), el tambaleo, su tajo desviado por el escudo del jugador al empezar la guardia (abierto) y su estocada parada; y
     * uno que ve al jugador y avisa a otro que no le ve. Capturas {@code cliente_pelea<NN>_<que>}; la linea "pelea 13b2: ..."
     * dice lo que fallo.
     */
    private static int pelea13b2(int t0, boolean castillo) {
        // (los pasos de esta parte, al final, por orden de cuando van: aqui se ponen desordenados —los que miran algo cada tick—
        // y uno no puede quedarse esperando al de antes)
        int primero = steps.size();
        int fin = pelea13b2Pasos(t0, castillo);
        steps.subList(primero, steps.size()).sort(java.util.Comparator.comparingInt(Step::at));
        return fin;
    }

    private static int pelea13b2Pasos(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        final com.darkcraft.enemigos.SoldadoHueco[] h = new com.darkcraft.enemigos.SoldadoHueco[3];
        atTicks(t, "Pelea: preparar", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 5.4;
            // (lo que hace el jugador, hacia el este: hacia el soldado)
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            PELEA_VISTO.clear();
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                for (var x : HUECOS) if (lvl.getEntity(x.getId()) != null) x.discard();
                HUECOS.clear();
                o[0] = castillo ? 10730.5 : Math.floor(sp.getX()) + 0.5;
                o[2] = castillo ? -4214.5 : Math.floor(sp.getZ()) + 0.5;
                o[1] = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(o[0]),
                        (int) Math.floor(o[2]));
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.setInvulnerable(false);
                sp.setHealth(sp.getMaxHealth());
                sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                        20 * 900, 4, false, false));
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESCUDO.get()));
                sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 6F);
                sp.setYHeadRot(-90F);
                com.darkcraft.enemigos.SoldadoHueco.golpesDados = com.darkcraft.enemigos.SoldadoHueco.parados = 0;
                com.darkcraft.enemigos.SoldadoHueco.rotas = com.darkcraft.enemigos.SoldadoHueco.desviados = 0;
                com.darkcraft.enemigos.SoldadoHueco.tambaleos = com.darkcraft.enemigos.SoldadoHueco.avisos = 0;
                com.darkcraft.enemigos.SoldadoHueco.ataques = 0;
                com.darkcraft.combate.Defensa.parados = com.darkcraft.combate.Defensa.desviados = 0;
                com.darkcraft.combate.Defensa.tambaleos = com.darkcraft.combate.Defensa.rotas = 0;
            });
        });
        // uno de espada y escudo, con su IA, a 7 al este
        atTicks(t + 20, "Pelea: el soldado", m -> server(m, sp -> {
            h[0] = nuevoHueco(sp.serverLevel(), o[0] + 7.0, o[2], 90F, com.darkcraft.enemigos.SoldadoHueco.ESPADA, true);
            log("  pelea: un soldado de espada y escudo a 7 del jugador, con su IA");
        }));
        // (la camara de lado, desde el sur y algo mas lejos: el jugador a la izquierda y el soldado a la derecha, tambien a 7; con la
        // de 162 y a 5,4, en la build 172, el soldado se quedaba fuera hasta que llegaba)
        atTicks(t + 24, "Pelea: la camara de lado", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 7.0;
            com.darkcraft.client.combate.Camara.poner(190F, 12F);
        });
        // la pelea libre: 14 s; cada tick se mira si hace algo nuevo (la primera vez, una captura); el jugador golpea de vez en cuando
        String[][] cosas = {{"alerta", "cliente_pelea01_alerta"}, {"golpe", "cliente_pelea02_golpe"}, {"cubierto", "cliente_pelea04_cubierto"},
                {"rodea", "cliente_pelea05_rodea"}};
        for (int k = 30; k <= 310; k++) {
            final int kk = k;
            atTicks(t + k, "· pelea libre", m -> {
                var c = huecoCliente(m, 0);
                if (c == null) return;
                var an = com.darkcraft.client.enemigos.AnimadorHueco.de(c);
                String acc = c.accion();
                float ta = c.tAccion(0F);
                String que = null;
                if ("alerta".equals(acc) && ta > 0.25F && ta < 0.6F) que = "alerta";
                else if (com.darkcraft.enemigos.SoldadoHueco.esGolpe(acc) && ta > 0.42F && ta < 0.62F) que = "golpe";
                else if (c.cubierto() && !c.ocupado()) que = "cubierto";
                else if (an.resumen.matches(".*en guardia 0\\.[6-9].*") && !c.ocupado()) que = "rodea";
                if (que != null && PELEA_VISTO.add(que)) {
                    for (String[] s : cosas)
                        if (s[0].equals(que)) {
                            log("  pelea: " + que + ": " + an.resumen);
                            shot(m, s[1]);
                        }
                    if ("golpe".equals(que)) PELEA_VISTO.add("golpe2:" + kk);
                }
                // (justo despues del golpe, otra)
                if (PELEA_VISTO.contains("golpe2:" + (kk - 5)) && PELEA_VISTO.add("golpe2")) shot(m, "cliente_pelea03_golpe2");
                if (kk % 70 == 0) pulsa(1);
                if (kk % 20 == 0) server(m, sp -> {
                    if (h[0] != null) log("  pelea: " + pelea(h[0], sp) + "; el jugador: " + com.darkcraft.combate.Combate.de(sp).clip);
                });
            });
        }
        t += 320;
        atTicks(t, "Pelea: lo de la pelea libre", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  pelea: el soldado empezo %d golpes y dio %d (el ultimo: %s); el jugador se tambaleo %d veces;"
                            + " el soldado paro %d y se tambaleo %d", com.darkcraft.enemigos.SoldadoHueco.ataques,
                    com.darkcraft.enemigos.SoldadoHueco.golpesDados, com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe,
                    com.darkcraft.combate.Defensa.tambaleos, com.darkcraft.enemigos.SoldadoHueco.parados,
                    com.darkcraft.enemigos.SoldadoHueco.tambaleos));
            if (com.darkcraft.enemigos.SoldadoHueco.ataques < 1 || com.darkcraft.enemigos.SoldadoHueco.golpesDados < 1) mal[0]++;
            if (com.darkcraft.combate.Defensa.tambaleos < 1) mal[0]++;
            for (String s : new String[]{"alerta", "golpe"})
                if (!PELEA_VISTO.contains(s)) {
                    log("  pelea: no se vio " + s);
                    mal[0]++;
                }
        }));
        // a mano: cubierto con el escudo, a 1,9 delante del jugador; el jugador le golpea hasta romperle la guardia
        final boolean[] rotaVista = {false};
        atTicks(t + 4, "Pelea: cubierto", m -> {
            com.darkcraft.client.combate.Ajustes.distancia = 5.4;
            com.darkcraft.client.combate.Camara.poner(162F, 12F);
            server(m, sp -> {
                var s = h[0];
                s.setNoAi(true);
                s.getNavigation().stop();
                s.setHealth(s.getMaxHealth());
                s.moveTo(sp.getX() + 1.9, sp.getY(), sp.getZ(), 90F, 0F);
                // (sin lo que estuviera haciendo: en la build 173 seguia con un tajo de la pelea libre, mirando hacia donde
                // estaba el jugador antes, y los golpes le llegaban de lado: ni uno parado)
                s.hacer("", 90F);
                s.setYRot(90F);
                s.setYBodyRot(90F);
                s.setYHeadRot(90F);
                s.cubrir(true);
                sp.teleportTo(sp.serverLevel(), sp.getX(), sp.getY(), sp.getZ(), -90F, 6F);
                sp.setYHeadRot(-90F);
                com.darkcraft.enemigos.SoldadoHueco.parados = com.darkcraft.enemigos.SoldadoHueco.rotas = 0;
            });
        });
        for (int k = 0; k < 6; k++) {
            final int kk = k;
            atTicks(t + 14 + k * 26, "Pelea: golpe al escudo", m -> {
                // (abierto, con la guardia rota, el golpe seria un critico de frente, parte 13b3: esos van en su prueba)
                var c = huecoCliente(m, 0);
                boolean abierto = c != null && c.abierto();
                if (!abierto) pulsa(1);
                server(m, sp -> log("  pelea: golpe " + (kk + 1) + " al escudo" + (abierto ? " (no: abierto)" : "") + ": " + pelea(h[0], sp)
                        + "; parados " + com.darkcraft.enemigos.SoldadoHueco.parados + ", rotas " + com.darkcraft.enemigos.SoldadoHueco.rotas));
            });
        }
        atTicks(t + 26, "captura: pelea bloqueo", m -> {
            var c = huecoCliente(m, 0);
            log("  pelea: el escudo: " + (c == null ? "-" : com.darkcraft.client.enemigos.AnimadorHueco.de(c).resumen));
            shot(m, "cliente_pelea06_bloqueo");
        });
        for (int k = 30; k <= 175; k++)
            atTicks(t + k, "· la guardia rota", m -> {
                var c = huecoCliente(m, 0);
                if (c != null && "guardia_rota".equals(c.accion()) && c.tAccion(0F) > 0.45F && PELEA_VISTO.add("rota")) {
                    log("  pelea: la guardia rota: " + com.darkcraft.client.enemigos.AnimadorHueco.de(c).resumen);
                    shot(m, "cliente_pelea07_guardia_rota");
                }
                // (en el servidor: al romperse, la vida entera —lo parado no le hizo nada— y, un poco despues, abierto)
                server(m, sp -> {
                    var s = h[0];
                    if (!"guardia_rota".equals(s.accion()) || rotaVista[0]) return;
                    float ta = s.tAccion(0F);
                    if (ta < 0.5F || ta > 1.2F) return;
                    rotaVista[0] = true;
                    log(String.format(java.util.Locale.ROOT, "  pelea: la guardia rota a %.2f s: abierto (el critico) %s; vida %.1f",
                            ta, s.abierto(), s.getHealth()));
                    if (!s.abierto() || s.getHealth() < s.getMaxHealth()) mal[0]++;
                });
            });
        t += 180;
        atTicks(t, "Pelea: lo del escudo", m -> server(m, sp -> {
            var s = h[0];
            log(String.format(java.util.Locale.ROOT, "  pelea: paro %d golpes, guardias rotas %d, vida %.1f (de %.1f)",
                    com.darkcraft.enemigos.SoldadoHueco.parados, com.darkcraft.enemigos.SoldadoHueco.rotas, s.getHealth(), s.getMaxHealth()));
            if (com.darkcraft.enemigos.SoldadoHueco.parados < 2 || com.darkcraft.enemigos.SoldadoHueco.rotas < 1) mal[0]++;
            if (!rotaVista[0] || !PELEA_VISTO.contains("rota")) mal[0]++;
            s.cubrir(false);
            s.setHealth(s.getMaxHealth());
            com.darkcraft.enemigos.SoldadoHueco.tambaleos = 0;
        }));
        // sin el escudo: un golpe le tambalea
        atTicks(t + 6, "Pelea: tambaleo", m -> pulsa(1));
        for (int k = 8; k <= 40; k++)
            atTicks(t + k, "· el tambaleo", m -> {
                var c = huecoCliente(m, 0);
                if (c != null && c.accion().startsWith("tambaleo") && c.tAccion(0F) > 0.06F && PELEA_VISTO.add("tambaleo"))
                    shot(m, "cliente_pelea08_tambaleo");
            });
        t += 44;
        atTicks(t, "Pelea: lo del tambaleo", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  pelea: el soldado se tambaleo %d veces; vida %.1f",
                    com.darkcraft.enemigos.SoldadoHueco.tambaleos, h[0].getHealth()));
            if (com.darkcraft.enemigos.SoldadoHueco.tambaleos < 1 || h[0].getHealth() >= h[0].getMaxHealth()) mal[0]++;
        }));
        // su tajo, desviado con el escudo del jugador al empezar la guardia: se queda abierto
        final long[] tajo = {0};
        atTicks(t + 10, "Pelea: su tajo", m -> server(m, sp -> {
            var s = h[0];
            s.setHealth(s.getMaxHealth());
            s.hacer("tajo", s.yawHacia(sp));
            tajo[0] = sp.level().getGameTime();
            com.darkcraft.combate.Defensa.desviados = 0;
            com.darkcraft.enemigos.SoldadoHueco.desviados = 0;
        }));
        for (int k = 11; k <= 24; k++)
            atTicks(t + k, "· la guardia del jugador", m -> server(m, sp -> {
                // (la guardia con el escudo, 2 ticks antes de que corte el tajo: dentro de las del desvio)
                if (tajo[0] == 0 || sp.isUsingItem() || sp.level().getGameTime() < tajo[0] + 8) return;
                var e = com.darkcraft.combate.Combate.de(sp);
                double ahora = sp.level().getGameTime();
                e.puedeParar = true;
                e.guardiaDesde = ahora;
                e.ultimaGuardia = ahora;
                sp.startUsingItem(net.minecraft.world.InteractionHand.OFF_HAND);
            }));
        for (int k = 14; k <= 50; k++)
            atTicks(t + k, "· desviado", m -> {
                var c = huecoCliente(m, 0);
                if (c != null && "desviado".equals(c.accion()) && c.tAccion(0F) > 0.3F && PELEA_VISTO.add("desviado"))
                    shot(m, "cliente_pelea09_desviado");
            });
        t += 54;
        atTicks(t, "Pelea: lo del desvio", m -> server(m, sp -> {
            log(String.format(java.util.Locale.ROOT, "  pelea: desviados (el jugador) %d, desviados (el soldado) %d; %s; vida del jugador %.1f",
                    com.darkcraft.combate.Defensa.desviados, com.darkcraft.enemigos.SoldadoHueco.desviados, pelea(h[0], sp), sp.getHealth()));
            if (com.darkcraft.combate.Defensa.desviados < 1 || com.darkcraft.enemigos.SoldadoHueco.desviados < 1) mal[0]++;
            sp.stopUsingItem();
        }));
        // su estocada, parada con el escudo: la guardia (la tecla de usar, como el jugador) un segundo antes (no desvia); en guardia
        // el jugador mira hacia el soldado (pruebaHacia: en la build 172 miraba hacia la camara, de lado, y la estocada le llegaba
        // por el costado)
        atTicks(t + 8, "Pelea: la guardia", m -> {
            server(m, sp -> {
                var s = h[0];
                s.moveTo(sp.getX() + 2.6, sp.getY(), sp.getZ(), 90F, 0F);
                s.setYRot(90F);
                com.darkcraft.combate.Defensa.parados = 0;
            });
            m.options.keyUse.setDown(true);
        });
        atTicks(t + 30, "Pelea: su estocada", m -> server(m, sp -> {
            log("  pelea: el jugador en guardia " + com.darkcraft.combate.Arma.enGuardia(sp));
            h[0].hacer("estocada", h[0].yawHacia(sp));
        }));
        atTicks(t + 43, "captura: pelea estocada", m -> shot(m, "cliente_pelea10_estocada"));
        t += 64;
        atTicks(t, "Pelea: lo de la estocada", m -> {
            m.options.keyUse.setDown(false);
            server(m, sp -> {
                log(String.format(java.util.Locale.ROOT, "  pelea: el jugador paro %d (el ultimo: %s)", com.darkcraft.combate.Defensa.parados,
                        com.darkcraft.enemigos.SoldadoHueco.ultimoGolpe));
                if (com.darkcraft.combate.Defensa.parados < 1) mal[0]++;
            });
        });
        // avisar: uno que ve al jugador (a 8) y otro mas alla (a 16: no le ve) que se entera por el
        atTicks(t + 6, "Pelea: avisar", m -> {
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                for (var x : HUECOS) if (lvl.getEntity(x.getId()) != null) x.discard();
                HUECOS.clear();
                com.darkcraft.enemigos.SoldadoHueco.avisos = 0;
                h[1] = nuevoHueco(lvl, o[0] + 8.0, o[2] + 1.0, 90F, com.darkcraft.enemigos.SoldadoHueco.LANZA, true);
                h[2] = nuevoHueco(lvl, o[0] + 16.5, o[2] - 1.0, -90F, com.darkcraft.enemigos.SoldadoHueco.MAZA, true);
                sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 6F);
                sp.setYHeadRot(-90F);
            });
        });
        atTicks(t + 10, "Pelea: la camara", m -> com.darkcraft.client.combate.Camara.poner(-70F, 12F));
        atTicks(t + 60, "captura: pelea avisado", m -> {
            var c = huecoCliente(m, 1);
            log("  pelea: el avisado: " + (c == null ? "-" : com.darkcraft.client.enemigos.AnimadorHueco.de(c).resumen));
            shot(m, "cliente_pelea11_avisado");
        });
        t += 70;
        atTicks(t, "Pelea: lo del aviso", m -> server(m, sp -> {
            boolean alerta = h[2] != null && h[2].estado() == com.darkcraft.enemigos.SoldadoHueco.ALERTA;
            log(String.format(java.util.Locale.ROOT, "  pelea: avisos %d; el de la maza (a %.1f del jugador) alerta %s; el de la lanza %s",
                    com.darkcraft.enemigos.SoldadoHueco.avisos, h[2] == null ? -1 : h[2].distanceTo(sp), alerta,
                    h[1] == null ? "-" : pelea(h[1], sp)));
            if (com.darkcraft.enemigos.SoldadoHueco.avisos < 1 || !alerta) mal[0]++;
        }));
        // las runas y lo que suelta: el jugador mata al de la lanza (que suelte su arma y su escudo, para verlo)
        final double[] dondeMuere = new double[3];
        atTicks(t + 4, "Pelea: matar", m -> server(m, sp -> {
            var s = h[1];
            com.darkcraft.enemigos.SoldadoHueco.sueltaSiempre = true;
            com.darkcraft.runas.Runas.poner(sp, 0);
            com.darkcraft.runas.Runas.dadas = 0;
            s.setNoAi(true);
            // (algo al sur: asi, con la camara de la interfaz, no queda detras del jugador)
            s.moveTo(sp.getX() + 2.4, sp.getY(), sp.getZ() + 1.6, 90F, 0F);
            dondeMuere[0] = s.getX();
            dondeMuere[1] = s.getY();
            dondeMuere[2] = s.getZ();
            s.hurt(sp.damageSources().playerAttack(sp), 1000F);
        }));
        atTicks(t + 8, "Pelea: la interfaz", m -> {
            m.options.hideGui = false;
            com.darkcraft.client.combate.Camara.poner(-100F, 14F);
        });
        // (cuando ya ha subido la cuenta y aun se ve lo ganado: 0,7 s de "+N" y la cuenta sube en 0,9 s)
        atTicks(t + 38, "captura: pelea runas", m -> {
            log("  pelea: runas en el cliente " + com.darkcraft.client.runas.HudRunas.total() + " (se ven "
                    + com.darkcraft.client.runas.HudRunas.mostradas() + ")");
            shot(m, "cliente_pelea12_runas");
        });
        atTicks(t + 40, "Pelea: sin la interfaz", m -> m.options.hideGui = true);
        atTicks(t + 54, "captura: pelea suelta", m -> shot(m, "cliente_pelea13_suelta"));
        atTicks(t + 56, "Pelea: lo que suelta", m -> {
            // el mensaje de muerte de sus golpes (con los textos del cliente)
            String msg = net.minecraft.network.chat.Component.translatable("death.attack.darkcraft.enemigo", m.player.getDisplayName(),
                    net.minecraft.network.chat.Component.translatable("entity.darkcraft.soldado_hueco")).getString();
            log("  pelea: el mensaje de muerte: " + msg);
            if (msg.startsWith("death.")) mal[0]++;
            int runasCliente = com.darkcraft.client.runas.HudRunas.total();
            server(m, sp -> {
                var sueltas = sp.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class,
                        new net.minecraft.world.phys.AABB(dondeMuere[0] - 3, dondeMuere[1] - 1, dondeMuere[2] - 3, dondeMuere[0] + 3,
                                dondeMuere[1] + 3, dondeMuere[2] + 3));
                StringBuilder sb = new StringBuilder();
                for (var c : sueltas) sb.append(BuiltInRegistries.ITEM.getKey(c.getItem().getItem()).getPath()).append(" ");
                int runas = com.darkcraft.runas.Runas.de(sp);
                log(String.format(java.util.Locale.ROOT, "  pelea: runas %d (dadas %d; en el cliente %d); suelta: %s", runas,
                        com.darkcraft.runas.Runas.dadas, runasCliente, sb.toString().trim()));
                if (runas < com.darkcraft.enemigos.SoldadoHueco.RUNAS || runasCliente != runas || sueltas.size() < 2) mal[0]++;
                for (var c : sueltas) c.discard();
                com.darkcraft.enemigos.SoldadoHueco.sueltaSiempre = false;
            });
        });
        t += 60;
        atTicks(t, "Pelea: fin", m -> {
            log("pelea 13b2: mal " + mal[0]);
            com.darkcraft.client.combate.Fijar.soltar();
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            m.options.keyUse.setDown(false);
            server(m, sp -> {
                for (var x : HUECOS) if (sp.serverLevel().getEntity(x.getId()) != null) x.discard();
                HUECOS.clear();
                sp.stopUsingItem();
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
                sp.setHealth(sp.getMaxHealth());
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
            });
        });
        return t + 10;
    }


    /**
     * Los golpes criticos (parte 13b3): el jugador (con su arma) y un soldado sin IA puesto a mano, en cinco casos: por la espalda
     * con la espada (con vida de mas: se levanta), de frente con la guardia rota (la espada; se levanta), de frente desviado con el
     * hacha (con su vida: muere en el critico y se deshace en ceniza), por la espalda con el hacha (la patada en la corva y los dos
     * golpes; se levanta) y por la espalda con el mandoble (el paso atras y la estocada con un paso). El golpe ligero de siempre
     * (`pulsa(1)`): lo decide el critico. Capturas {@code cliente_critico<NN>_<que>}; la linea "critico 13b3: ..." dice lo que fallo.
     */
    private static int critico13b3(int t0, boolean castillo) {
        // (los pasos, por orden de cuando van: los que miran algo cada tick se ponen despues de las capturas)
        int primero = steps.size();
        int fin = critico13b3Pasos(t0, castillo);
        steps.subList(primero, steps.size()).sort(java.util.Comparator.comparingInt(Step::at));
        return fin;
    }

    private static int critico13b3Pasos(int t0, boolean castillo) {
        int t = t0;
        final int[] mal = {0};
        final double[] o = new double[3];
        final com.darkcraft.enemigos.SoldadoHueco[] h = new com.darkcraft.enemigos.SoldadoHueco[1];
        atTicks(t, "Critico: preparar", m -> {
            sueltaTeclas(m);
            m.options.keyUse.setDown(false);
            com.darkcraft.client.combate.Fijar.soltar();
            m.setScreen(null);
            m.options.hideGui = true;
            m.setCameraEntity(m.player);
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Ajustes.distancia = 3.6;
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = -90F;
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                for (var x : HUECOS) if (lvl.getEntity(x.getId()) != null) x.discard();
                HUECOS.clear();
                o[0] = castillo ? 10730.5 : Math.floor(sp.getX()) + 0.5;
                o[2] = castillo ? -4214.5 : Math.floor(sp.getZ()) + 0.5;
                o[1] = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(o[0]),
                        (int) Math.floor(o[2]));
                // (fuera del castillo, un suelo llano: el critico necesita a los dos a la misma altura)
                if (!castillo) {
                    var losa = com.darkcraft.bloques.Bloques.de("enlosado").defaultBlockState();
                    var aire = net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
                    for (int x = -3; x <= 6; x++)
                        for (int z = -3; z <= 3; z++) {
                            BlockPos b = BlockPos.containing(o[0] + x, o[1] - 1, o[2] + z);
                            lvl.setBlockAndUpdate(b, losa);
                            for (int y = 1; y <= 8; y++) lvl.setBlockAndUpdate(b.above(y), aire);
                        }
                }
                sp.setGameMode(GameType.SURVIVAL);
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.setHealth(sp.getMaxHealth());
                sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE,
                        20 * 600, 4, false, false));
                sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 6F);
                sp.setYHeadRot(-90F);
                com.darkcraft.combate.Critico.empezados = com.darkcraft.combate.Critico.golpes = 0;
                com.darkcraft.combate.Critico.ultimo = "-";
            });
        });
        // cada caso: el arma, el soldado (de espaldas o de cara, a su sitio), lo que le pasa antes y el golpe ligero
        // (las capturas, a los segundos de la animacion del soldado: los ticks del cliente van mas despacio que la hora del mundo)
        record Caso(String nombre, net.minecraft.world.item.Item arma, boolean escudo, boolean deCara, double lejos, double vida,
                    String antes, String clip, String recibe, boolean muere, float camara, float[] capturas, String[] que) {}
        Caso[] casos = {
                new Caso("por la espalda con la espada", com.darkcraft.combate.Armas.ESPADA_LARGA.get(), true, false, 1.3, 60.0, null,
                        "critico_espalda", "critico_espalda_recibe", false, 170F, new float[]{0.42F, 1.25F, 2.3F, 3.3F},
                        new String[]{"espalda_estocada", "espalda_empujon", "espalda_tendido", "espalda_levanta"}),
                new Caso("de frente con la guardia rota (espada)", com.darkcraft.combate.Armas.ESPADA_LARGA.get(), true, true, 1.7, 60.0,
                        "guardia_rota", "critico_frente", "critico_frente_recibe", false, 190F, new float[]{0.45F, 1.25F, 2.2F, 3.2F},
                        new String[]{"frente_estocada", "frente_patada", "frente_tendido", "frente_levanta"}),
                new Caso("de frente desviado con el hacha (muere)", com.darkcraft.combate.Armas.HACHA.get(), false, true, 1.7, 26.0,
                        "desviado", "critico_frente_golpe", "critico_frente_golpe_recibe", true, 190F,
                        new float[]{0.3F, 0.42F, 1.2F, 2.2F, 3.0F}, new String[]{"hacha_frente_alto", "hacha_frente_golpe", "hacha_frente_cae",
                        "hacha_frente_ceniza", "hacha_frente_ceniza2"}),
                new Caso("por la espalda con el hacha", com.darkcraft.combate.Armas.HACHA.get(), false, false, 1.3, 60.0, null,
                        "critico_espalda_golpe", "critico_espalda_golpe_recibe", false, 170F, new float[]{0.1F, 0.42F, 0.95F, 1.12F, 1.6F},
                        new String[]{"hacha_espalda_patada", "hacha_espalda_golpe", "hacha_espalda_arriba", "hacha_espalda_segundo",
                                "hacha_espalda_cae"}),
                new Caso("por la espalda con el mandoble", com.darkcraft.combate.Armas.MANDOBLE.get(), false, false, 1.5, 60.0, null,
                        "mandoble_critico_espalda", "critico_espalda_recibe", false, 170F, new float[]{0.2F, 0.42F, 0.8F},
                        new String[]{"mandoble_recoge", "mandoble_estocada", "mandoble_dentro"})};
        int nCap = 0;
        for (Caso c : casos) {
            final int[] antes = {0};
            final String[] recibio = {null};
            final float[] vidaAntes = {0F};
            final int[] criticos = {0};
            atTicks(t, "Critico: " + c.nombre(), m -> {
                com.darkcraft.client.combate.Camara.poner(c.camara(), 10F);
                server(m, sp -> {
                    ServerLevel lvl = sp.serverLevel();
                    for (var x : HUECOS) if (lvl.getEntity(x.getId()) != null) x.discard();
                    HUECOS.clear();
                    sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(c.arma()));
                    sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, c.escudo()
                            ? new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESCUDO.get())
                            : net.minecraft.world.item.ItemStack.EMPTY);
                    sp.teleportTo(lvl, o[0], o[1] + 0.05, o[2], -90F, 6F);
                    sp.setYHeadRot(-90F);
                    // (el soldado al este: de espaldas mira al este, -90; de cara, al oeste, 90)
                    float yaw = c.deCara() ? 90F : -90F;
                    var s = nuevoHueco(lvl, o[0] + c.lejos(), o[2], yaw, com.darkcraft.enemigos.SoldadoHueco.ESPADA, false);
                    s.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).setBaseValue(c.vida());
                    s.setHealth((float) c.vida());
                    h[0] = s;
                    antes[0] = com.darkcraft.combate.Critico.empezados;
                    criticos[0] = com.darkcraft.combate.Critico.golpes;
                });
            });
            int k = t + 12;
            if (c.antes() != null) {
                atTicks(k, "Critico: " + c.antes(), m -> server(m, sp -> h[0].hacer(c.antes(), 90F)));
                k += 8;
            }
            atTicks(k, "Critico: el golpe", m -> {
                server(m, sp -> vidaAntes[0] = h[0].getHealth());
                pulsa(1);
            });
            // (lo que hace cada uno en el cliente, un poco despues)
            atTicks(k + 4, "Critico: lo que hacen", m -> {
                var e = com.darkcraft.combate.Combate.de(m.player);
                var cl = huecoCliente(m, 0);
                log("  critico: " + c.nombre() + ": el jugador " + e.clip + ", el soldado " + (cl == null ? "-" : cl.accion()));
                // (las horas de empezar de los dos, en el cliente y en el servidor: tienen que ser la misma)
                log(String.format(java.util.Locale.ROOT, "  critico: en el cliente (hora %d) el jugador desde %.0f, el soldado desde %d",
                        m.level.getGameTime(), e.inicio, cl == null ? -1 : cl.accionDesde()));
                server(m, sp -> {
                    var es = com.darkcraft.combate.Combate.de(sp);
                    log(String.format(java.util.Locale.ROOT, "  critico: en el servidor (hora %d) el jugador %s desde %.0f, el soldado %s desde %d",
                            sp.level().getGameTime(), es.clip, es.inicio, h[0] == null ? "-" : h[0].accion(), h[0] == null ? -1 : h[0].accionDesde()));
                });
                if (!c.clip().equals(e.clip)) mal[0]++;
            });
            final String[] noms = new String[c.capturas().length];
            for (int i = 0; i < noms.length; i++)
                noms[i] = String.format(java.util.Locale.ROOT, "cliente_critico%02d_%s", ++nCap, c.que()[i]);
            final int[] hechas = {0};
            // (cada captura, en el fotograma en que el soldado llega a ese momento de su animacion: capturaCuando)
            for (int j = 1; j <= 150; j++)
                atTicks(k + j, "· capturas del critico", m -> {
                    if (hechas[0] >= noms.length || capturaCuando != null) return;
                    final int i = hechas[0];
                    capturaCuando = pt -> {
                        var cl = huecoCliente(m, 0);
                        return cl != null && com.darkcraft.enemigos.SoldadoHueco.esCritico(cl.accion()) && cl.tAccion(pt) >= c.capturas()[i];
                    };
                    capturaHecha = pt -> {
                        var cl = huecoCliente(m, 0);
                        var ej = com.darkcraft.combate.Combate.de(m.player);
                        log(String.format(java.util.Locale.ROOT, "  critico: a %.2f s (el jugador %s a %.2f s): ", cl.tAccion(pt), ej.clip,
                                ej.clip == null ? -1F : com.darkcraft.combate.Combate.tiempo(m.player, ej, pt))
                                + com.darkcraft.client.enemigos.AnimadorHueco.de(cl).resumen + (cl.deathTime > 0 ? " (muerto, cae "
                                + cl.caeTicks() + ")" : ""));
                        shot(m, noms[i]);
                        hechas[0] = i + 1;
                    };
                });
            for (int i = 2; i < 30; i++)
                atTicks(k + i, "· lo que recibe", m -> server(m, sp -> {
                    if (h[0] != null && com.darkcraft.enemigos.SoldadoHueco.esCritico(h[0].accion())) recibio[0] = h[0].accion();
                }));
            int dura = 154;
            atTicks(k + dura, "Critico: lo de " + c.nombre(), m -> {
                capturaCuando = null;
                capturaHecha = null;
                server(m, sp -> {
                    var s = h[0];
                    if (hechas[0] < noms.length) {
                        log("  critico: " + c.nombre() + ": solo " + hechas[0] + " capturas de " + noms.length);
                        mal[0]++;
                    }
                    boolean vivo = s.isAlive() && !s.isRemoved();
                    float hecho = vidaAntes[0] - (vivo ? s.getHealth() : 0F);
                    int empezo = com.darkcraft.combate.Critico.empezados - antes[0];
                    int golpes = com.darkcraft.combate.Critico.golpes - criticos[0];
                    log(String.format(java.util.Locale.ROOT, "  critico: %s: empezados %d, golpes %d (el ultimo: %s), recibio %s, vida %.1f de %.1f"
                                    + " (le quito %.1f), %s", c.nombre(), empezo, golpes, com.darkcraft.combate.Critico.ultimo, recibio[0],
                            vivo ? s.getHealth() : 0F, vidaAntes[0], hecho, vivo ? "vivo: " + pelea(s, sp) : "se fue del mundo"));
                    if (empezo != 1 || !c.recibe().equals(recibio[0])) mal[0]++;
                    if (c.muere() ? vivo : (!vivo || golpes != 2 || hecho < 10F)) mal[0]++;
                    // (levantado: ya no recibe nada)
                    if (!c.muere() && s.enCritico()) mal[0]++;
                });
            });
            t = k + dura + 8;
        }
        atTicks(t, "Critico: fin", m -> {
            log("critico 13b3: mal " + mal[0]);
            com.darkcraft.client.combate.EntradaCombate.pruebaHacia = null;
            server(m, sp -> {
                for (var x : HUECOS) if (sp.serverLevel().getEntity(x.getId()) != null) x.discard();
                HUECOS.clear();
                sp.removeEffect(net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
                sp.setHealth(sp.getMaxHealth());
                sp.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
                sp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,
                        new net.minecraft.world.item.ItemStack(com.darkcraft.combate.Armas.ESPADA_LARGA.get()));
            });
        });
        return t + 10;
    }


    /**
     * La camara de tercera persona (parte 13a): detras del jugador, girada a su alrededor sin que el se mueva, el otro hombro, andando
     * hacia donde mira la camara (el jugador se vuelve y va alli), fijar a un jabali (la camara y el jugador lo miran, la marca,
     * andar de lado a su alrededor y soltarlo), F5 (de tercera a primera y al reves), contra una pared (la camara se acerca) y las
     * pantallas de los ajustes. En el patio de armas del castillo ({@code castillo}) o donde este el jugador (en el plan completo,
     * al empezar; sin la pared). Capturas {@code cliente_combate<NN>_<que>}; la linea "combate 13a: ..." dice lo que fallo.
     */
    private static int combate13a(int t0, boolean castillo) {
        int t = t0;
        final double px = 10730.5, py = 298, pz = -4214.5;
        final int[] mal = {0};
        atTicks(t, "Combate: preparar", m -> {
            m.setScreen(null);
            m.options.renderDistance().set(12);
            m.options.hideGui = true;
            com.darkcraft.client.combate.Camara.pruebaCI = true;
            m.setCameraEntity(m.player);
            m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            com.darkcraft.client.combate.Camara.reiniciar();
            server(m, sp -> {
                ServerLevel lvl = sp.serverLevel();
                sp.setGameMode(GameType.SURVIVAL);
                sp.setInvulnerable(true);
                sp.setInvisible(false);
                lvl.setDayTime(6000);
                lvl.setWeatherParameters(24000, 0, false, false);
                if (castillo) sp.teleportTo(lvl, px, py, pz, -90F, 0F);
                else sp.teleportTo(lvl, sp.getX(), sp.getY(), sp.getZ(), -90F, 0F);
                log("  combate: el jugador en " + (int) sp.getX() + "," + (int) sp.getY() + "," + (int) sp.getZ());
            });
        });
        t += castillo ? 640 : 200;
        atTicks(t, "Combate: detras del jugador", m -> {
            boolean activa = com.darkcraft.client.combate.Camara.activa();
            if (!activa) mal[0]++;
            com.darkcraft.client.combate.Camara.poner(m.player.getYRot(), 12F);
            log("  combate: camara activa " + activa + ", vista " + m.options.getCameraType() + ", jugador en " + m.player.blockPosition().toShortString());
        });
        atTicks(t + 20, "captura: combate detras", m -> {
            var c = m.gameRenderer.getMainCamera();
            double d = c.getPosition().distanceTo(m.player.getEyePosition());
            log(String.format(java.util.Locale.ROOT, "  combate: la camara a %.2f de los ojos (los ajustes: %.1f), yaw %.1f, pitch %.1f",
                    d, com.darkcraft.client.combate.Ajustes.distancia, c.getYRot(), c.getXRot()));
            if (d < 2.5 || d > 6) mal[0]++;
            shot(m, "cliente_combate01_detras");
        });
        t += 30;
        atTicks(t, "Combate: la camara girada", m -> com.darkcraft.client.combate.Camara.poner(m.player.getYRot() + 150F, 18F));
        atTicks(t + 20, "captura: combate girada", m -> {
            float jy = m.player.getYRot(), cy = m.gameRenderer.getMainCamera().getYRot();
            log(String.format(java.util.Locale.ROOT, "  combate: la camara gira sola: jugador %.1f, camara %.1f", jy, cy));
            if (Math.abs(net.minecraft.util.Mth.wrapDegrees(cy - jy - 150F)) > 3F) mal[0]++;
            shot(m, "cliente_combate02_girada");
        });
        t += 30;
        atTicks(t, "Combate: el otro hombro", m -> {
            com.darkcraft.client.combate.Ajustes.hombro = -1;
            com.darkcraft.client.combate.Camara.poner(m.player.getYRot() - 25F, 10F);
        });
        atTicks(t + 20, "captura: combate hombro izquierdo", m -> {
            shot(m, "cliente_combate03_hombro_izquierdo");
            com.darkcraft.client.combate.Ajustes.hombro = 1;
        });
        t += 30;
        // andar: la camara mira al sur y se pulsa "adelante": el jugador se vuelve al sur y va hacia alli
        atTicks(t, "Combate: andar hacia donde mira la camara", m -> {
            com.darkcraft.client.combate.Camara.poner(0F, 14F);
            desdeCombate = m.player.position();
            m.options.keyUp.setDown(true);
        });
        atTicks(t + 26, "captura: combate andando", m -> shot(m, "cliente_combate04_andando"));
        atTicks(t + 30, "Combate: parar", m -> {
            m.options.keyUp.setDown(false);
            var d = m.player.position().subtract(desdeCombate);
            log(String.format(java.util.Locale.ROOT, "  combate: andando: el jugador mira a %.1f (la camara 0), se movio %.2f al este y %.2f al sur",
                    net.minecraft.util.Mth.wrapDegrees(m.player.getYRot()), d.x, d.z));
            if (Math.abs(net.minecraft.util.Mth.wrapDegrees(m.player.getYRot())) > 10F || d.z < (castillo ? 2 : 0.5)
                    || Math.abs(d.x) > d.z * 0.4 + 0.3) mal[0]++;
        });
        t += 40;
        // fijar: un jabali quieto delante, a la izquierda
        atTicks(t, "Combate: un jabali", m -> server(m, sp -> {
            ServerLevel lvl = sp.serverLevel();
            com.darkcraft.fauna.Jabali j = com.darkcraft.fauna.Fauna.JABALI.get().create(lvl);
            double x = sp.getX() + 2.5, z = sp.getZ() + 6.5;
            int y = lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(x), (int) Math.floor(z));
            j.moveTo(x, y, z, 160F, 0F);
            j.setYHeadRot(160F);
            j.setYBodyRot(160F);
            j.setInvulnerable(true);
            j.setNoAi(true);
            lvl.addFreshEntity(j);
            jabaliCombate = j;
            log("  combate: el jabali en " + j.blockPosition().toShortString());
        }));
        atTicks(t + 20, "Combate: fijar", m -> {
            com.darkcraft.client.combate.Camara.poner(10F, 14F);
            com.darkcraft.client.combate.Fijar.pulsar();
            var o = com.darkcraft.client.combate.Fijar.objetivo();
            log("  combate: fijado: " + (o == null ? "nadie" : BuiltInRegistries.ENTITY_TYPE.getKey(o.getType()).getPath()));
            if (!(o instanceof com.darkcraft.fauna.Jabali)) mal[0]++;
            m.options.hideGui = false;
        });
        atTicks(t + 50, "captura: combate fijado", m -> {
            var o = com.darkcraft.client.combate.Fijar.objetivo();
            if (o != null) {
                var c = m.gameRenderer.getMainCamera();
                net.minecraft.world.phys.Vec3 d = o.position().add(0, o.getBbHeight() * 0.58, 0).subtract(c.getPosition());
                float yawObj = (float) Math.toDegrees(Math.atan2(-d.x, d.z));
                float[] s = com.darkcraft.client.combate.Hud.marcaEnPantalla();
                log(String.format(java.util.Locale.ROOT, "  combate: fijado: la camara a %.1f del jabali, el jugador a %.1f; la marca en %s (pantalla %dx%d)",
                        net.minecraft.util.Mth.wrapDegrees(c.getYRot() - yawObj),
                        net.minecraft.util.Mth.wrapDegrees(m.player.getYRot() - yawObj),
                        s == null ? "ningun sitio" : (int) s[0] + "," + (int) s[1], m.getWindow().getWidth(), m.getWindow().getHeight()));
                if (Math.abs(net.minecraft.util.Mth.wrapDegrees(c.getYRot() - yawObj)) > 12F || s == null) mal[0]++;
            }
            shot(m, "cliente_combate05_fijado");
        });
        t += 60;
        // de lado alrededor del jabali (izquierda), mirandolo
        atTicks(t, "Combate: de lado, fijado", m -> {
            desdeCombate = m.player.position();
            m.options.keyLeft.setDown(true);
        });
        atTicks(t + 20, "Combate: parar", m -> {
            m.options.keyLeft.setDown(false);
            var o = com.darkcraft.client.combate.Fijar.objetivo();
            if (o == null) {
                log("  combate: de lado: ya no estaba fijado");
                mal[0]++;
                return;
            }
            net.minecraft.world.phys.Vec3 d = o.position().subtract(m.player.position());
            float yawObj = (float) Math.toDegrees(Math.atan2(-d.x, d.z));
            double movido = m.player.position().distanceTo(desdeCombate);
            log(String.format(java.util.Locale.ROOT, "  combate: de lado: el jugador mira a %.1f del jabali, se movio %.2f",
                    net.minecraft.util.Mth.wrapDegrees(m.player.getYRot() - yawObj), movido));
            if (Math.abs(net.minecraft.util.Mth.wrapDegrees(m.player.getYRot() - yawObj)) > 20F || movido < 1) mal[0]++;
            shot(m, "cliente_combate06_de_lado");
        });
        atTicks(t + 30, "Combate: soltar", m -> {
            com.darkcraft.client.combate.Fijar.pulsar();
            log("  combate: soltado: " + (com.darkcraft.client.combate.Fijar.objetivo() == null ? "si" : "no"));
            if (com.darkcraft.client.combate.Fijar.objetivo() != null) mal[0]++;
            m.options.hideGui = true;
        });
        t += 40;
        // F5: de la de detras a primera persona y otra vez a la de detras (nunca la de frente)
        atTicks(t, "Combate: F5", m -> net.minecraft.client.KeyMapping.click(m.options.keyTogglePerspective.getKey()));
        atTicks(t + 5, "Combate: F5 otra vez", m -> {
            log("  combate: F5: " + m.options.getCameraType());
            if (m.options.getCameraType() != net.minecraft.client.CameraType.FIRST_PERSON) mal[0]++;
            net.minecraft.client.KeyMapping.click(m.options.keyTogglePerspective.getKey());
        });
        atTicks(t + 10, "Combate: tras F5", m -> {
            log("  combate: F5 otra vez: " + m.options.getCameraType());
            if (m.options.getCameraType() != net.minecraft.client.CameraType.THIRD_PERSON_BACK) mal[0]++;
        });
        t += 15;
        t = cuerpo13a(t, mal);
        t = espada13a3(t, mal, castillo);
        t = defensa13a4(t, mal, castillo);
        t = armas13a5(t, mal, castillo);
        t = armas13a5b(t, mal, castillo);
        t = armas13a5c(t, mal, castillo);
        if (castillo) {
            // de espaldas a la gran torre: la camara, que iria dentro del muro, se acerca
            atTicks(t, "Combate: contra la pared", m -> server(m, sp -> sp.teleportTo(sp.serverLevel(), 10764.5, py, -4232.5, 90F, 0F)));
            atTicks(t + 20, "Combate: la camara al oeste", m -> com.darkcraft.client.combate.Camara.poner(90F, 10F));
            atTicks(t + 40, "captura: combate pared", m -> {
                double d = com.darkcraft.client.combate.Camara.distancia();
                log(String.format(java.util.Locale.ROOT, "  combate: contra la pared, la camara a %.2f del hombro (sin pared, %.1f)", d,
                        com.darkcraft.client.combate.Ajustes.distancia));
                if (d > com.darkcraft.client.combate.Ajustes.distancia - 0.5) mal[0]++;
                shot(m, "cliente_combate07_pared");
            });
            t += 50;
        }
        // las pantallas: el apartado de Dark Craft y las opciones del juego con su boton
        atTicks(t, "Combate: los ajustes de Dark Craft", m -> {
            m.options.hideGui = false;
            m.setScreen(new com.darkcraft.client.combate.PantallaDarkCraft(null));
        });
        atTicks(t + 10, "captura: combate ajustes", m -> shot(m, "cliente_combate08_ajustes"));
        atTicks(t + 15, "Combate: las opciones", m -> m.setScreen(new net.minecraft.client.gui.screens.OptionsScreen(null, m.options)));
        atTicks(t + 25, "captura: combate opciones", m -> {
            boolean boton = false;
            String buscado = net.minecraft.network.chat.Component.translatable("darkcraft.ajustes.boton").getString();
            if (m.screen != null)
                for (var c : m.screen.children())
                    if (c instanceof net.minecraft.client.gui.components.Button b && b.getMessage().getString().equals(buscado)) boton = true;
            log("  combate: el boton \"" + buscado + "\" en las opciones: " + (boton ? "si" : "no"));
            if (!boton) mal[0]++;
            shot(m, "cliente_combate09_opciones");
        });
        t += 30;
        atTicks(t, "Combate: fin", m -> {
            m.setScreen(null);
            m.options.hideGui = true;
            com.darkcraft.client.combate.Camara.pruebaCI = false;
            com.darkcraft.client.combate.Fijar.soltar();
            enPrimeraPersona(m);
            server(m, sp -> {
                if (jabaliCombate != null) jabaliCombate.discard();
                jabaliCombate = null;
                sp.setGameMode(GameType.CREATIVE);
            });
            log("combate 13a: mal " + mal[0]);
        });
        return t + 10;
    }

}
