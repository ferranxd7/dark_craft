package com.darkcraft.combate;

import com.darkcraft.cuerpo.Animaciones;
import com.darkcraft.cuerpo.DatosCuerpo;
import com.darkcraft.cuerpo.Huesos;
import com.darkcraft.cuerpo.Pose;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;
import org.joml.Vector4f;

import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.WeakHashMap;

/**
 * El combate de Dark Craft (parte 13a3; el formulario de los enemigos: "como Elden Ring"): los golpes de las armas. Cada jugador
 * tiene su {@link Estado} (en el servidor y en los clientes: lo que hace, desde cuando y hacia donde). Lo que pide el jugador
 * (golpe ligero, golpe corriendo, cargar el fuerte y soltarlo: {@link Peticion}) lo decide {@link #decidir}: los ligeros van en
 * cadena (1, 2, 3 y otra vez), cada uno se puede pedir desde su {@code combo[0]} (se guarda) y empieza en su {@code combo[1]}
 * (corta lo de antes). Lo deciden igual el cliente (para que se vea al momento) y el servidor (el que manda: lo cuenta a los
 * demas). Los tiempos van con la hora del mundo (en ticks, la misma en el servidor y en los clientes).
 * <p>
 * En el servidor, cada tick, la hoja del arma (de las animaciones: el agarre de la mano derecha y la hoja a lo largo de su +z, del
 * {@link Arma#hojaDesde} al {@link Arma#hojaHasta}) barre lo de la ventana en la que corta y a quien toca le da (una vez por
 * golpe): el dano del arma (por {@link #FUERTE} el fuerte, por {@link #CARGADO} cargado), con poco empujon, el sonido y la
 * sangre ({@link Efectos}).
 */
public final class Combate {
    private Combate() {}

    public static final float FUERTE = 1.5F, CARGADO = 2.0F;
    /** Lo que se tarda en soltar el boton para que sea un golpe ligero (si no, se carga el fuerte). */
    public static final float CARGA_DESDE = 0.22F;
    /** Cargado del todo (y se suelta solo): segundos de carga. */
    public static final float CARGA_MAX = 1.1F;
    /** Lo que sigue la cadena de ligeros despues de acabar uno (ticks): 0,35 s. */
    public static final double CADENA = 7;

    public enum Peticion { LIGERO, CORRIENDO, CARGAR, SOLTAR, RODAR, PASO_ATRAS }

    /** El aguante (parte 13a4): lo que hay como mucho y lo que se recupera por segundo (con la guardia, un 40 %). */
    public static final float AGUANTE = 100F, RECUPERA = 34F;
    /** Lo que cuesta cada cosa (de aguante). */
    public static final float COSTE_LIGERO = 12F, COSTE_CORRIENDO = 14F, COSTE_FUERTE = 22F, COSTE_RODAR = 15F, COSTE_PASO = 9F;
    /**
     * Si el aguante manda (sin el, no se puede golpear ni rodar). De momento no: sin la barra no se ve (las barras de vida,
     * aguante y mana, "mas adelante"); si cuenta para la guardia, que se rompe cuando no queda.
     */
    public static boolean AGUANTE_MANDA = false;

    /** Lo que hace un jugador. */
    public static final class Estado {
        /** La animacion (null: nada); el paso de la cadena de ligeros (1 a 3). */
        public String clip;
        public int paso;
        /** Cuando acabo el ultimo ligero (ticks): poco despues, el siguiente sigue la cadena. */
        public double finCadena = -1000;
        /** Cuando empezo (la hora del mundo, en ticks) y hacia donde (yaw). */
        public double inicio;
        public float yaw;
        /** El fuerte: cuando se empezo a cargar (ticks) y lo cargado al soltar (0 a 1). */
        public double cargaInicio = -1;
        public float carga;
        /** Lo pedido mientras tanto (se hace en cuanto se pueda). */
        public Peticion guardada;
        /** Hacia donde lo guardado (rodar). */
        public float guardadaYaw;
        /** A quien ha dado ya este golpe (ids). */
        public final Set<Integer> golpeados = new HashSet<>();
        /** La ultima hora (ticks) mirada del barrido. */
        public double barridoHasta;
        /** El aguante (parte 13a4) y desde cuando se recupera (ticks). */
        public float aguante = AGUANTE;
        public double aguanteDesde;
        /**
         * La guardia: desde cuando (ticks) y si esta puede parar (desviar el golpe al principio: no si la de antes empezo hace
         * menos de {@link Defensa#ENTRE_GUARDIAS}, asi no se para pulsando sin parar).
         */
        public double guardiaDesde = -1000, ultimaGuardia = -1000;
        public boolean puedeParar;
        /** La hora (ticks) del ultimo golpe parado con la guardia (empuja menos). */
        public double bloqueadoEn = -1;
        /**
         * El golpe critico (parte 13b3): el decidido (hasta empezarlo; {@link Critico#buscar}), a quien (su numero; -1, a nadie) y
         * los golpes ya dados (bits).
         */
        public Critico.Objetivo objetivo;
        public int critico = -1, criticoHechos;

        public boolean activo() {
            return clip != null;
        }
    }

    /**
     * Los estados, aparte los del cliente y los del servidor: las entidades del juego son iguales si tienen el mismo numero, y en
     * un mundo de un jugador el del cliente y el del servidor lo tienen (con un solo mapa compartian el estado: el servidor veia
     * empezado lo que habia empezado el cliente; build 153).
     */
    private static final Map<Player, Estado> CLIENTE = new WeakHashMap<>(), SERVIDOR = new WeakHashMap<>();

    public static synchronized Estado de(Player p) {
        return (p.level().isClientSide ? CLIENTE : SERVIDOR).computeIfAbsent(p, k -> new Estado());
    }

    public static Animaciones animaciones() {
        return Animaciones.de("jugador");
    }

    /** Los segundos desde que empezo lo que hace ({@code pt}: la fraccion del tick, en el cliente). */
    public static float tiempo(Player p, Estado e, float pt) {
        return (float) ((p.level().getGameTime() + pt - e.inicio) / 20.0);
    }

    /** El clip que hace ahora (null: nada), con lo que ya ha acabado quitado. */
    public static Animaciones.Clip clipActual(Player p, Estado e) {
        if (e.clip == null) return null;
        Animaciones an = animaciones();
        if (!an.tiene(e.clip)) {
            e.clip = null;
            return null;
        }
        Animaciones.Clip c = an.clip(e.clip);
        if (!c.bucle && tiempo(p, e, 0F) > c.largo) {
            // (el paso de la cadena se queda un poco: si el siguiente llega enseguida, sigue)
            if (c.nombre.contains("_ligero_")) e.finCadena = e.inicio + c.largo * 20.0;
            else e.paso = 0;
            e.clip = null;
            return null;
        }
        return c;
    }

    /**
     * Lo que pasa con lo que se pide ahora: el clip que empieza (o null: nada, o se guarda para luego). {@code ahora}: la hora del
     * mundo (ticks); {@code corriendo}: si va esprintando.
     */
    public static String decidir(Player p, Estado e, Peticion pide, double ahora, boolean corriendo) {
        return decidir(p, e, pide, ahora, corriendo, p.getYRot());
    }

    /** Lo mismo, golpeando hacia {@code yaw} (para el critico: el enemigo al que se mira). */
    public static String decidir(Player p, Estado e, Peticion pide, double ahora, boolean corriendo, float yaw) {
        Animaciones an = animaciones();
        Animaciones.Clip c = clipActual(p, e);
        float t = c == null ? 0F : (float) ((ahora - e.inicio) / 20.0);
        boolean cargando = c != null && c.nombre.endsWith("_pesado_carga");
        // rodar y el paso atras (con o sin arma): en el suelo; cortando lo de antes desde su `rodar`
        if (pide == Peticion.RODAR || pide == Peticion.PASO_ATRAS) {
            if (!p.onGround() || p.isPassenger() || p.isSwimming() || p.getAbilities().flying || p.isSleeping()) return null;
            if (AGUANTE_MANDA && e.aguante <= 0F) return null;
            boolean puede = c == null || cargando || (c.rodar != null && t >= c.rodar[0]);
            if (!puede) {
                if (c.combo != null && t >= c.combo[0]) e.guardada = pide;
                return null;
            }
            String n = pide == Peticion.RODAR ? "rodar" : "paso_atras";
            return an.tiene(n) ? n : null;
        }
        Arma a = Arma.de(p);
        if (a == null) return null;
        if (AGUANTE_MANDA && e.aguante <= 0F && pide != Peticion.SOLTAR) return null;
        if (pide == Peticion.SOLTAR) {
            if (!cargando) return null;
            e.carga = Mth.clamp((float) ((ahora - e.cargaInicio) / 20.0) / CARGA_MAX, 0F, 1F);
            return a.tipo + "_pesado";
        }
        // libre o en el corte del golpe de antes: empieza; antes de eso, se guarda (si ya se puede pedir)
        boolean libre = c == null || (c.combo != null && t >= c.combo[1]) || (c.combo == null && !cargando && c.bucle);
        if (!libre) {
            if (c.combo != null && t >= c.combo[0]) e.guardada = pide;
            return null;
        }
        return switch (pide) {
            case LIGERO -> {
                // un golpe critico (parte 13b3): por la espalda o, abierto, de frente (corriendo, no: el golpe de correr)
                Critico.Objetivo o = corriendo && c == null ? null : Critico.buscar(p, a, yaw);
                if (o != null) {
                    e.objetivo = o;
                    yield o.clip();
                }
                boolean sigue = c != null ? c.nombre.startsWith(a.tipo + "_ligero_") : e.paso > 0 && ahora - e.finCadena <= CADENA;
                int siguiente = sigue ? e.paso % 3 + 1 : 1;
                String n = (corriendo && c == null ? a.tipo + "_corriendo" : a.tipo + "_ligero_" + siguiente);
                yield an.tiene(n) ? n : null;
            }
            case CORRIENDO -> an.tiene(a.tipo + "_corriendo") ? a.tipo + "_corriendo" : null;
            case CARGAR -> an.tiene(a.tipo + "_pesado_carga") ? a.tipo + "_pesado_carga" : null;
            default -> null;
        };
    }

    /** Empieza el clip (lo decidido) a la hora {@code ahora}, mirando hacia {@code yaw}. */
    public static void empezar(Estado e, String clip, double ahora, float yaw) {
        if (clip.endsWith("_ligero_1") || clip.endsWith("_ligero_2") || clip.endsWith("_ligero_3"))
            e.paso = clip.charAt(clip.length() - 1) - '0';
        else if (!clip.endsWith("_pesado")) e.paso = 0;
        if (clip.endsWith("_pesado_carga")) {
            e.cargaInicio = ahora;
            e.carga = 0F;
        }
        e.clip = clip;
        e.inicio = ahora;
        e.yaw = yaw;
        e.guardada = null;
        // (a quien se le da el critico lo pone el servidor al empezarlo: Critico.empezar)
        e.critico = -1;
        e.criticoHechos = 0;
        e.golpeados.clear();
        e.barridoHasta = ahora;
    }

    /** Si el jugador no puede andar (esta golpeando, cargando, rodando o tambaleandose). */
    public static boolean quieto(Player p) {
        Estado e = de(p);
        return clipActual(p, e) != null;
    }

    /** Lo que cuesta de aguante el clip con el arma que lleva (las pesadas, mas: {@link Arma#peso}). */
    public static float coste(Player p, String clip) {
        float c = coste(clip);
        Arma a = Arma.de(p);
        if (a != null && clip != null && clip.startsWith(a.tipo + "_")) c *= a.peso;
        return c;
    }

    /** Lo que cuesta empezar este clip (de aguante). */
    public static float coste(String clip) {
        if (clip == null) return 0F;
        if (clip.equals("rodar")) return COSTE_RODAR;
        if (clip.equals("paso_atras")) return COSTE_PASO;
        if (clip.endsWith("_corriendo")) return COSTE_CORRIENDO;
        if (clip.endsWith("_pesado")) return COSTE_FUERTE;
        if (clip.contains("_ligero_")) return COSTE_LIGERO;
        return 0F;
    }

    /** El aguante que se recupera en un tick (en el servidor y en el cliente; con la guardia, menos). */
    public static void recuperar(Player p, Estado e, double ahora) {
        if (ahora >= e.aguanteDesde && e.aguante < AGUANTE)
            e.aguante = Math.min(AGUANTE, e.aguante + RECUPERA / 20F * (Arma.enGuardia(p) ? 0.4F : 1F));
    }

    /** Gasta aguante (puede quedar por debajo de 0: se recupera desde ahi) y para la recuperacion un rato. */
    public static void gastar(Estado e, float cuanto, double ahora) {
        if (cuanto <= 0F) return;
        e.aguante = Math.max(-30F, e.aguante - cuanto);
        e.aguanteDesde = ahora + 12;
    }

    /** Si ahora es de los que no se tambalean con un golpe (el fuerte, desde que se carga hasta que corta). */
    public static boolean hiper(Player p, Estado e) {
        Animaciones.Clip c = clipActual(p, e);
        if (c == null || c.hiper == null) return false;
        float t = tiempo(p, e, 0F);
        return t >= c.hiper[0] && t <= c.hiper[1];
    }

    /** Si ahora no le hace nada un golpe (rodando). */
    public static boolean inmune(Player p, Estado e) {
        Animaciones.Clip c = clipActual(p, e);
        if (c == null || c.inmune == null) return false;
        float t = tiempo(p, e, 0F);
        return t >= c.inmune[0] && t <= c.inmune[1];
    }

    // ------------------------------------------------------------------ la hoja (para ver a quien da)

    private static Matrix4f[] mats;

    /**
     * La hoja del arma en el mundo a los {@code t} segundos del clip: {base, punta}. El cuerpo (sin la pose de andar: la del clip
     * entera) en el sitio del jugador, mirando hacia el yaw del golpe, a la escala del jugador.
     */
    public static synchronized Vec3[] hoja(Player p, Animaciones.Clip c, float t, float yaw, Arma a) {
        DatosCuerpo.Variante var = DatosCuerpo.de("jugador").variantes.get("ancho");
        Pose pose = new Pose(animaciones().huesos.length);
        c.muestra(t, pose);
        mats = Huesos.calcular(var, pose, mats);
        int mano = var.indice("mano_d");
        float[] g = var.agarres().get("d");
        Matrix4f m = mats[mano];
        Vector4f agarre = m.transform(new Vector4f(g[0], g[1], g[2], 1F));
        Vector4f eje = m.transform(new Vector4f(0F, 0F, 1F, 0F));
        float esc = 0.9375F / 16F;
        double sy = Math.sin(Math.toRadians(-yaw)), cy = Math.cos(Math.toRadians(-yaw));
        Vec3[] out = new Vec3[2];
        for (int k = 0; k < 2; k++) {
            float d = k == 0 ? a.hojaDesde : a.hojaHasta;
            double x = (agarre.x + eje.x * d) * esc, y = (agarre.y + eje.y * d) * esc, z = (agarre.z + eje.z * d) * esc;
            // el giro del cuerpo (como Axis.YP.rotationDegrees(-yaw)): x' = x cos + z sin, z' = -x sin + z cos
            out[k] = new Vec3(p.getX() + x * cy + z * sy, p.getY() + y, p.getZ() - x * sy + z * cy);
        }
        return out;
    }

    /** Si se puede dar a e (vivo, no el jugador ni los suyos ni lo que no es de pelear). */
    public static boolean blanco(Player p, Entity e) {
        if (!(e instanceof LivingEntity le) || e == p || !le.isAlive() || e.isSpectator() || e instanceof ArmorStand) return false;
        if (p.isAlliedTo(e) || (e instanceof OwnableEntity o && p.getUUID().equals(o.getOwnerUUID()))) return false;
        if (e instanceof Player otro && !p.canHarmPlayer(otro)) return false;
        return !e.isInvulnerable() || e instanceof Maniqui;
    }

    /**
     * Lo que se agranda la caja de cada uno para ver si le da la hoja (lo gruesa que es lo que barre: si no, los bajos como un
     * jabali se escapaban por debajo de los tajos; build 153).
     */
    public static final double HOJA = 0.2;

    /** Lo que se mira del barrido en cada tick (lo ultimo que dio, para la prueba). */
    public static String ultimo = "-";

    /** Cada tick, en el servidor: si el golpe corta ahora, la hoja barre lo de este tick y da a quien toque. */
    public static void barrer(ServerPlayer p) {
        Estado e = de(p);
        Animaciones.Clip c = clipActual(p, e);
        Arma a = Arma.de(p);
        if (c == null || c.corta == null || a == null) return;
        double ahora = p.level().getGameTime();
        double desde = Math.max(e.barridoHasta, e.inicio + c.corta[0] * 20.0), hasta = Math.min(ahora, e.inicio + c.corta[1] * 20.0);
        if (ahora > e.barridoHasta) e.barridoHasta = ahora;
        if (hasta <= desde - 1e-6) return;
        boolean fuerte = c.nombre.endsWith("_pesado");
        float dano = a.dano * (fuerte ? Mth.lerp(e.carga, FUERTE, CARGADO) : c.nombre.endsWith("_corriendo") ? 1.2F : 1F);
        AABB zona = p.getBoundingBox().inflate(3.5);
        var seres = p.level().getEntities(p, zona, x -> blanco(p, x));
        if (seres.isEmpty()) return;
        int pasos = 5;
        Vec3[] antes = null;
        for (int k = 0; k <= pasos; k++) {
            double tk = desde + (hasta - desde) * k / pasos;
            Vec3[] h = hoja(p, c, (float) ((tk - e.inicio) / 20.0), e.yaw, a);
            for (Entity s : seres) {
                if (e.golpeados.contains(s.getId())) continue;
                AABB caja = s.getBoundingBox().inflate(HOJA);
                boolean toca = caja.contains(h[1]) || caja.clip(h[0], h[1]).isPresent();
                // lo barrido entre la hoja de antes y esta (la punta y el medio)
                if (!toca && antes != null) {
                    Vec3 medio0 = antes[0].add(antes[1]).scale(0.5), medio1 = h[0].add(h[1]).scale(0.5);
                    toca = caja.clip(antes[1], h[1]).isPresent() || caja.clip(medio0, medio1).isPresent();
                }
                if (toca) {
                    e.golpeados.add(s.getId());
                    dar(p, (LivingEntity) s, dano, h, c.nombre);
                }
            }
            antes = h;
        }
    }

    /** El golpe: el dano (sin la espera entre golpes del juego: los de la cadena van seguidos), poco empujon, sonido y sangre. */
    private static void dar(ServerPlayer p, LivingEntity s, float dano, Vec3[] h, String clip) {
        Arma a = Arma.de(p);
        // (los efectos que dan dano de mas: fuego, sagrado, almas y la magia arcana)
        if (a != null && a.efecto != null && !a.efecto.acumula) dano += dano * a.acumula;
        s.invulnerableTime = 0;
        Efectos.empujonFlojo = true;
        boolean dio;
        try {
            dio = s.hurt(p.damageSources().playerAttack(p), dano);
        } finally {
            Efectos.empujonFlojo = false;
        }
        Vec3 donde = s.getBoundingBox().clip(h[0], h[1]).orElse(s.getBoundingBox().getCenter());
        ultimo = clip + " a " + net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(s.getType()).getPath()
                + (dio ? " (" + dano + ")" : " (no le hizo nada)");
        // (lo que no le hizo nada, como lo parado con un escudo, no sangra: el que lo para pone su sonido y sus chispas)
        if (dio && p.level() instanceof ServerLevel sl) {
            Efectos.golpe(sl, s, donde, h[1].subtract(h[0]).normalize(), dano);
            if (a != null) Estados.golpe(sl, s, a, dano, p);
        }
    }

    /** Al empezar a cortar (en el servidor): el sonido del tajo (mas agudo cuanto mas ligera el arma). */
    public static void tajo(ServerPlayer p, Estado e, Animaciones.Clip c) {
        Arma a = Arma.de(p);
        float tono = a == null ? 1F : switch (a.tipo) {
            case "daga" -> 1.35F;
            case "katana" -> 1.12F;
            case "lanza" -> 1.22F;
            case "mandoble" -> 0.74F;
            case "hacha" -> 0.9F;
            case "maza" -> 0.8F;
            default -> 1F;
        };
        p.level().playSound(null, p.getX(), p.getY() + 1.2, p.getZ(),
                c.nombre.endsWith("_pesado") ? Armas.TAJO_FUERTE.get() : Armas.TAJO.get(), SoundSource.PLAYERS,
                a != null && a.tipo.equals("daga") ? 0.7F : 0.9F, tono * (0.92F + p.getRandom().nextFloat() * 0.16F));
    }
}
