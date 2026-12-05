package com.darkcraft.combate;

import com.darkcraft.DarkCraftMod;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.event.entity.living.LivingKnockBackEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Lo que le pasa al jugador cuando le llega un golpe (parte 13a4; el formulario de los enemigos: "rodar, bloquear y parar", "el
 * tambaleo, de los dos lados"), en el servidor. Un golpe es lo que hace alguien (con su mano, un proyectil o lo que lance): el
 * fuego, las caidas o ahogarse no cuentan.
 * <ul>
 * <li><b>Rodando</b>, en la ventana {@code inmune} de la animacion (rodar, el paso atras), no le hace nada.</li>
 * <li><b>En guardia</b> con un arma ({@link Arma#enGuardia}) y el golpe de delante: al principio de la guardia
 * ({@link #PARAR_TICKS}; si la de antes no fue hace nada) <b>lo desvia</b> (no le hace nada; al que le ataco, aturdido:
 * {@link Postura}); si no, <b>lo para</b>: recibe lo que no para el arma ({@link Arma#guardia}) a costa de aguante y retrocede
 * un poco; sin aguante, <b>la guardia se rompe</b> (recibe lo mismo y se queda abierto un rato).</li>
 * <li>Si no, <b>se tambalea</b> (corta lo que hacia), salvo en lo que no se tambalea (el fuerte: {@code hiper}); con un golpe
 * fuerte, mas.</li>
 * </ul>
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class Defensa {
    private Defensa() {}

    /** Los ticks del principio de la guardia en los que se desvia el golpe (0,25 s). */
    public static final int PARAR_TICKS = 5;
    /** Lo que tiene que pasar entre dos guardias para que la segunda pueda desviar (0,6 s). */
    public static final int ENTRE_GUARDIAS = 12;
    /** El angulo (a cada lado) de lo que se para por delante. */
    public static final float DELANTE = 100F;
    /** El golpe que tambalea fuerte (de dano). */
    public static final float FUERTE = 7F;

    /** Para la prueba: los golpes esquivados rodando, parados, desviados, guardias rotas y tambaleos. */
    public static int esquivados, parados, desviados, rotas, tambaleos;

    /**
     * Si es un golpe de alguien (no fuego, caidas, ahogarse... ni lo que hacen los efectos de las armas: la hemorragia, el veneno,
     * la quemadura, que estan en {@code minecraft:no_impact}; si no, cada vez que quemaba se tambaleaba y hasta lo podia desviar).
     */
    static boolean golpe(DamageSource s) {
        return (s.getEntity() != null || s.getDirectEntity() != null) && !s.is(DamageTypeTags.BYPASSES_INVULNERABILITY)
                && !s.is(DamageTypeTags.NO_IMPACT);
    }

    /** Si el golpe le llega de delante (de donde esta lo que le da, a menos de {@link #DELANTE} de hacia donde mira). */
    static boolean deDelante(Player p, DamageSource s) {
        Vec3 desde = s.getSourcePosition();
        if (desde == null) return false;
        double dx = desde.x - p.getX(), dz = desde.z - p.getZ();
        if (dx * dx + dz * dz < 1e-6) return true;
        float hacia = (float) Math.toDegrees(Math.atan2(-dx, dz));
        return Math.abs(Mth.wrapDegrees(hacia - p.getYRot())) <= DELANTE;
    }

    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void alAtacar(LivingAttackEvent ev) {
        if (!(ev.getEntity() instanceof ServerPlayer p) || !golpe(ev.getSource()) || ev.getAmount() <= 0F) return;
        Combate.Estado e = Combate.de(p);
        // rodando: nada
        if (Combate.inmune(p, e)) {
            ev.setCanceled(true);
            esquivados++;
            return;
        }
        // en guardia, al principio y de delante (no los proyectiles): lo desvia
        DamageSource s = ev.getSource();
        double ahora = p.level().getGameTime();
        if (Arma.enGuardia(p) && e.puedeParar && ahora - e.guardiaDesde <= PARAR_TICKS && deDelante(p, s)
                && !(s.getDirectEntity() instanceof Projectile)) {
            ev.setCanceled(true);
            desviar(p, e, s);
        }
    }

    /** Con que esta en guardia (el escudo o el arma): el tipo (el de sus animaciones), lo que para y la estabilidad. */
    public record Guardia(String tipo, float para, float estabilidad) {}

    /** La guardia del jugador (null: no esta en guardia). */
    public static Guardia guardia(Player p) {
        if (!p.isUsingItem()) return null;
        if (p.getUseItem().getItem() instanceof Escudo es) return new Guardia("escudo", es.guardia, es.estabilidad);
        if (p.getUseItem().getItem() instanceof Arma a) return new Guardia(a.tipo, a.guardia, a.estabilidad);
        return null;
    }

    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void alHerir(LivingHurtEvent ev) {
        if (!(ev.getEntity() instanceof ServerPlayer p) || !golpe(ev.getSource()) || ev.getAmount() <= 0F) return;
        Combate.Estado e = Combate.de(p);
        DamageSource s = ev.getSource();
        double ahora = p.level().getGameTime();
        Guardia g = guardia(p);
        float dano = ev.getAmount();
        if (g != null && deDelante(p, s)) {
            float coste = 10F + dano * 3F * (1F - g.estabilidad());
            ev.setAmount(dano * (1F - g.para()));
            e.bloqueadoEn = ahora;
            if (e.aguante < coste) {
                romper(p, e, ahora);
            } else {
                Combate.gastar(e, coste, ahora);
                parados++;
                String clip = g.tipo() + "_bloquear_golpe";
                if (Combate.animaciones().tiene(clip) && !Combate.hiper(p, e)) empezar(p, e, clip, ahora);
                efectos(p, Armas.BLOQUEAR.get(), 10);
            }
            return;
        }
        // si no, se tambalea (salvo en lo que no se tambalea)
        if (Combate.hiper(p, e)) return;
        tambaleo(p, e, dano >= FUERTE ? "tambaleo_fuerte" : "tambaleo", ahora);
    }

    /** Lo parado empuja menos (la mitad). */
    @SubscribeEvent
    public static void alEmpujar(LivingKnockBackEvent ev) {
        if (ev.getEntity() instanceof ServerPlayer p && Combate.de(p).bloqueadoEn == p.level().getGameTime())
            ev.setStrength(ev.getStrength() * 0.5F);
    }

    /** Desvia el golpe: nada para el jugador; el que le dio, aturdido y echado atras; chispas y el sonido. */
    static void desviar(ServerPlayer p, Combate.Estado e, DamageSource s) {
        desviados++;
        e.puedeParar = false;
        Entity quien = s.getEntity() != null ? s.getEntity() : s.getDirectEntity();
        if (quien instanceof LivingEntity le && le != p) {
            Postura.aturdir(le, 40);
            le.knockback(0.5, p.getX() - le.getX(), p.getZ() - le.getZ());
            if (le instanceof ServerPlayer otro) tambaleo(otro, Combate.de(otro), "tambaleo_fuerte", otro.level().getGameTime());
        }
        Guardia g = guardia(p);
        String clip = g == null ? null : g.tipo() + "_desvio";
        if (clip != null && Combate.animaciones().tiene(clip)) empezar(p, e, clip, p.level().getGameTime());
        efectos(p, Armas.DESVIO.get(), 22);
    }

    /** La guardia rota: deja de estar en guardia y se queda abierto un rato. */
    static void romper(ServerPlayer p, Combate.Estado e, double ahora) {
        rotas++;
        Combate.gastar(e, e.aguante + 10F, ahora);
        p.stopUsingItem();
        if (Combate.animaciones().tiene("guardia_rota")) empezar(p, e, "guardia_rota", ahora);
        efectos(p, Armas.GUARDIA_ROTA.get(), 16);
    }

    /** El tambaleo: corta lo que hacia (y la guardia). */
    static void tambaleo(ServerPlayer p, Combate.Estado e, String clip, double ahora) {
        if (!Combate.animaciones().tiene(clip) || p.isPassenger() || p.isSleeping()) return;
        tambaleos++;
        if (p.isUsingItem()) p.stopUsingItem();
        empezar(p, e, clip, ahora);
    }

    private static void empezar(ServerPlayer p, Combate.Estado e, String clip, double ahora) {
        Combate.empezar(e, clip, ahora, p.getYRot());
        RedCombate.contar(p, e);
    }

    /** El sonido y las chispas delante del jugador, donde chocan las armas. */
    static void efectos(ServerPlayer p, SoundEvent sonido, int chispas) {
        if (!(p.level() instanceof ServerLevel sl)) return;
        double r = Math.toRadians(p.getYRot());
        Vec3 donde = p.position().add(-Math.sin(r) * 0.75 - Math.cos(r) * 0.15, 1.35, Math.cos(r) * 0.75 - Math.sin(r) * 0.15);
        sl.playSound(null, donde.x, donde.y, donde.z, sonido, SoundSource.PLAYERS, 1.0F, 0.94F + sl.random.nextFloat() * 0.12F);
        for (int i = 0; i < chispas; i++) {
            double vx = -Math.sin(r) * 0.12 + (sl.random.nextDouble() - 0.5) * 0.34;
            double vy = 0.06 + sl.random.nextDouble() * 0.2;
            double vz = Math.cos(r) * 0.12 + (sl.random.nextDouble() - 0.5) * 0.34;
            sl.sendParticles(Particulas.CHISPA.get(), donde.x, donde.y, donde.z, 0, vx, vy, vz, 1.0);
        }
    }
}
