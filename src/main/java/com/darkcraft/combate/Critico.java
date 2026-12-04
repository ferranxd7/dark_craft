package com.darkcraft.combate;

import com.darkcraft.cuerpo.Animaciones;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Los golpes criticos (parte 13b3; el formulario de los enemigos: los criticos "con su animacion", como en Elden Ring): <b>por la
 * espalda</b> (al golpear detras de un enemigo que no mira) y <b>de frente</b> cuando esta abierto (con la guardia rota o
 * desviado: su {@link Criticable#abierto}). El caballero y el enemigo hacen cada uno su animacion a la vez
 * ({@code tools/combate/criticos.py} y {@code tools/enemigos/hueco_critico.py}): con la espada, la katana y la daga la estocada
 * que le atraviesa; con el mandoble y la lanza lo mismo con las dos manos y mas lejos; con el hacha y la maza los golpes de arriba
 * abajo con el enemigo de rodillas (sus animaciones son otras: {@link #recibe}).
 *
 * <p>Lo decide {@link #buscar} igual en el cliente (para verlo al momento) y en el servidor (el que manda) cuando se pide un golpe
 * ligero: el enemigo mas cercano por detras (a menos de {@link #ESPALDA}, en el cono de su espalda) o abierto delante (a menos de
 * {@link #FRENTE}), al que el caballero mira, que quepa en su sitio. El servidor le pone alli (de espaldas o de cara, a la
 * {@code distancia} de la animacion), le da los dos golpes a sus tiempos ({@code critico}: el arma por {@link Arma#critico}, sin
 * empujon, con su sonido y mucha sangre) y el caballero, mientras, no recibe nada ({@code inmune}) ni se tambalea ({@code hiper}).
 */
public final class Critico {
    private Critico() {}

    /** Hasta donde (bloques, de centro a centro) se puede dar: por la espalda y de frente. */
    public static final double ESPALDA = 1.75, FRENTE = 2.7;
    /** El cono de la espalda del enemigo (grados a cada lado), el de delante y lo girado que puede estar el caballero hacia el. */
    public static final float DETRAS = 62F, DELANTE = 65F, MIRA = 70F;

    /** Un critico: a quien, si es de frente, la animacion del caballero y la del enemigo, hacia donde mira el caballero y donde se
     * pone el enemigo. */
    public record Objetivo(LivingEntity quien, boolean frente, String clip, String recibe, float yaw, Vec3 donde) {}

    /** Para la prueba: criticos empezados en el servidor, golpes dados y el ultimo. */
    public static int empezados, golpes;
    public static String ultimo = "-";

    /** Si es un clip de critico del caballero. */
    public static boolean es(String clip) {
        return clip != null && clip.contains("critico_") && !clip.endsWith("_recibe");
    }

    /** Las de golpes de arriba abajo (el hacha y la maza: el enemigo, de rodillas). */
    public static boolean pesada(Arma a) {
        return a.tipo.equals("hacha") || a.tipo.equals("maza");
    }

    /** La animacion del caballero. */
    public static String clip(Arma a, boolean frente) {
        String lado = frente ? "frente" : "espalda";
        return switch (a.tipo) {
            case "hacha", "maza" -> "critico_" + lado + "_golpe";
            case "mandoble", "lanza" -> a.tipo + "_critico_" + lado;
            default -> "critico_" + lado;
        };
    }

    /** La del enemigo. */
    public static String recibe(Arma a, boolean frente) {
        return "critico_" + (frente ? "frente" : "espalda") + (pesada(a) ? "_golpe" : "") + "_recibe";
    }

    /**
     * El critico que se le puede dar ahora (o null), golpeando hacia {@code yaw}: el enemigo mas cercano por detras o abierto
     * delante, al que mira el caballero, que quepa en el sitio de la animacion.
     */
    public static Objetivo buscar(Player p, Arma a, float yaw) {
        if (a == null || p.isPassenger() || !p.onGround()) return null;
        Animaciones an = Combate.animaciones();
        Objetivo mejor = null;
        double mejorD = Double.MAX_VALUE;
        for (LivingEntity s : p.level().getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(FRENTE + 0.5),
                x -> x instanceof Criticable c && c.criticable() && Combate.blanco(p, x))) {
            double dx = s.getX() - p.getX(), dz = s.getZ() - p.getZ();
            double d = Math.sqrt(dx * dx + dz * dz);
            if (d < 0.3 || Math.abs(s.getY() - p.getY()) > 0.8) continue;
            // (hacia el enemigo: el caballero tiene que mirarle)
            float hacia = (float) Math.toDegrees(Math.atan2(-dx, dz));
            if (Math.abs(Mth.wrapDegrees(hacia - yaw)) > MIRA) continue;
            // donde esta el caballero visto desde el enemigo: 0, delante; 180, detras
            float alCaballero = Math.abs(Mth.wrapDegrees(hacia + 180F - s.getYRot()));
            boolean frente;
            if (alCaballero >= 180F - DETRAS && d <= ESPALDA) frente = false;
            else if (alCaballero <= DELANTE && d <= FRENTE && ((Criticable) s).abierto()) frente = true;
            else continue;
            String clip = clip(a, frente);
            if (!an.tiene(clip)) continue;
            Animaciones.Clip c = an.clip(clip);
            float dist = c.distancia != null ? c.distancia[0] : 0.85F;
            double r = Math.toRadians(hacia);
            Vec3 donde = new Vec3(p.getX() - Math.sin(r) * dist, s.getY(), p.getZ() + Math.cos(r) * dist);
            if (!cabe(s, donde)) continue;
            if (d < mejorD) {
                mejorD = d;
                mejor = new Objetivo(s, frente, clip, recibe(a, frente), hacia, donde);
            }
        }
        return mejor;
    }

    /** Si el enemigo cabe en ese sitio: sin bloques en su caja y con suelo debajo (no se queda en el aire). */
    static boolean cabe(LivingEntity s, Vec3 donde) {
        Level l = s.level();
        AABB caja = s.getBoundingBox().move(donde.subtract(s.position())).deflate(0.02);
        if (!l.noCollision(s, caja)) return false;
        return !l.noCollision(s, new AABB(caja.minX, caja.minY - 0.6, caja.minZ, caja.maxX, caja.minY - 0.01, caja.maxZ));
    }

    /** Empieza (en el servidor): el enemigo a su sitio, con su animacion (de espaldas o de cara al caballero). */
    static void empezar(ServerPlayer p, Combate.Estado e, Objetivo o) {
        e.critico = o.quien().getId();
        e.criticoHechos = 0;
        ((Criticable) o.quien()).recibirCritico(o.recibe(), o.frente() ? o.yaw() + 180F : o.yaw(), o.donde(), p);
        empezados++;
        ultimo = o.clip() + " a " + net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(o.quien().getType()).getPath();
    }

    /** Cada tick (en el servidor) mientras dura: los dos golpes, cada uno a su tiempo. */
    static void tick(ServerPlayer p, Combate.Estado e, Animaciones.Clip c) {
        if (c.critico == null || e.critico < 0) return;
        float t = Combate.tiempo(p, e, 0F);
        for (int k = 0; k < 2 && k * 2 + 1 < c.critico.length; k++) {
            if ((e.criticoHechos & (1 << k)) != 0 || t < c.critico[k * 2]) continue;
            e.criticoHechos |= 1 << k;
            Entity en = p.level().getEntity(e.critico);
            if (en instanceof LivingEntity s && s.isAlive()) dar(p, s, c.critico[k * 2 + 1], k);
        }
    }

    /** Uno de los golpes: la parte del dano del critico, sin empujon, su sonido y mucha sangre. */
    private static void dar(ServerPlayer p, LivingEntity s, float parte, int cual) {
        Arma a = Arma.de(p);
        float dano = (a != null ? a.dano * a.critico : 24F) * parte;
        if (a != null && a.efecto != null && !a.efecto.acumula) dano += dano * a.acumula;
        s.invulnerableTime = 0;
        Efectos.sinEmpujon = true;
        boolean dio;
        try {
            dio = s.hurt(p.damageSources().playerAttack(p), dano);
        } finally {
            Efectos.sinEmpujon = false;
        }
        golpes++;
        ultimo = (cual == 0 ? "primero" : "segundo") + (dio ? String.format(java.util.Locale.ROOT, " (%.1f)", dano) : " (no le hizo nada)");
        if (!dio || !(p.level() instanceof ServerLevel sl)) return;
        // (por donde entra: el pecho, hacia donde mira el caballero)
        Vec3 dir = s.position().subtract(p.position());
        dir = new Vec3(dir.x, 0, dir.z).normalize();
        Vec3 donde = s.position().add(0, s.getBbHeight() * (pesada(a) ? 0.55 : 0.6), 0).subtract(dir.scale(0.12));
        boolean sacar = cual == 1 && a != null && !pesada(a);
        sl.playSound(null, donde.x, donde.y, donde.z, sacar ? Armas.DESCLAVAR.get() : Armas.CRITICO.get(), SoundSource.PLAYERS, 1.0F,
                (a != null && a.tipo.equals("daga") ? 1.15F : 0.95F) + sl.random.nextFloat() * 0.1F);
        Efectos.golpe(sl, s, donde, dir, dano * 1.6F);
        if (a != null) Estados.golpe(sl, s, a, dano, p);
    }
}
