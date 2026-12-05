package com.darkcraft.combate;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.bloques.Fuegos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.Entity;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * Los efectos de las armas (parte 13a5; el formulario de los enemigos: "ocho efectos: sangre, fuego, escarcha, veneno, sagrado,
 * almas, aturdir y magia arcana"), en el servidor. Unos se acumulan golpe a golpe ({@link Efecto#acumula}: sangre, veneno,
 * escarcha y aturdir: cuando lo acumulado llega a la resistencia de quien los recibe, {@link #RESISTENCIA}, saltan y se vacian;
 * lo acumulado baja solo si no se acumula mas en un rato) y otros dan algo mas en cada golpe (fuego, sagrado, almas y la magia
 * arcana: un poco mas de dano, y el fuego, de vez en cuando, quema unos segundos). Lo que pasa al saltar:
 * <ul>
 * <li><b>Sangre</b> (la hemorragia): de golpe, el 10 % de la vida que puede tener mas 6, y un chorro de sangre.</li>
 * <li><b>Veneno</b>: medio corazon cada segundo durante 12 s (con el veneno verde que sale de el).</li>
 * <li><b>Escarcha</b> (la congelacion): el 8 % de la vida mas 4 y, 10 s, va mas despacio y recibe un 20 % mas.</li>
 * <li><b>Aturdir</b>: se queda aturdido 1,5 s ({@link Postura}).</li>
 * <li><b>Fuego</b>: una de cada cuatro veces, quema 4 s (medio corazon cada 0,5 s, con sus llamas); la antorcha de los aldeanos
 * enloquecidos (parte 13d2), siempre ({@link #quemar}). El agua y la lluvia lo apagan.</li>
 * </ul>
 * Las particulas son las del fuego de cada color de Dark Craft ({@link Fuegos}) y la sangre del combate; los danos, los de Dark
 * Craft ({@code darkcraft:hemorragia}, {@code veneno}, {@code congelacion} y {@code quemadura}: no los para la armadura y el
 * mensaje de muerte dice quien fue).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class Estados {
    private Estados() {}

    /** Los efectos: si se acumulan (y cuanto por golpe lo dice el arma) o dan dano de mas en cada golpe (la fraccion). */
    public enum Efecto {
        SANGRE(true, "sangre"), VENENO(true, "veneno"), ESCARCHA(true, "escarcha"), ATURDIR(true, "natural"),
        FUEGO(false, "natural"), SAGRADO(false, "sagrado"), ALMAS(false, "almas"), ARCANA(false, "arcano");

        public final boolean acumula;
        /** El color de sus llamas y chispas ({@link Fuegos}). */
        public final String color;

        Efecto(boolean acumula, String color) {
            this.acumula = acumula;
            this.color = color;
        }
    }

    /** Lo que aguanta cualquiera antes de que salte (los enemigos de Dark Craft tendran la suya). */
    public static final float RESISTENCIA = 100F;
    /** Lo acumulado baja esto por segundo si en 3 s no se acumula mas. */
    public static final float BAJA = 12F;

    private static final class Cuenta {
        final EnumMap<Efecto, Float> acumulado = new EnumMap<>(Efecto.class);
        final EnumMap<Efecto, Long> ultimo = new EnumMap<>(Efecto.class);
        /** Hasta cuando (ticks) dura cada efecto que hace algo con el tiempo (veneno, fuego, escarcha). */
        final EnumMap<Efecto, Long> hasta = new EnumMap<>(Efecto.class);
        /** Quien se lo hizo (para el mensaje de muerte). */
        WeakReference<Entity> quien = new WeakReference<>(null);
    }

    public static final ResourceKey<DamageType> HEMORRAGIA = tipo("hemorragia"), VENENO = tipo("veneno"),
            CONGELACION = tipo("congelacion"), QUEMADURA = tipo("quemadura");

    private static ResourceKey<DamageType> tipo(String n) {
        return ResourceKey.create(Registries.DAMAGE_TYPE, new ResourceLocation(DarkCraftMod.MODID, n));
    }

    static DamageSource dano(ServerLevel sl, ResourceKey<DamageType> t, Entity quien) {
        var h = sl.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(t);
        return quien != null ? new DamageSource(h, quien) : new DamageSource(h);
    }

    private static final Map<LivingEntity, Cuenta> CUENTAS = new WeakHashMap<>();
    /** Para la prueba: cuantas veces ha saltado cada efecto. */
    public static final EnumMap<Efecto, Integer> SALTOS = new EnumMap<>(Efecto.class);

    private static synchronized Cuenta de(LivingEntity e) {
        return CUENTAS.computeIfAbsent(e, k -> new Cuenta());
    }

    /** Lo acumulado de un efecto (para la prueba y, despues, la barra). */
    public static synchronized float acumulado(LivingEntity e, Efecto f) {
        Cuenta c = CUENTAS.get(e);
        return c == null ? 0F : c.acumulado.getOrDefault(f, 0F);
    }

    /** Olvida lo acumulado y lo que dura de alguien (para la prueba; despues, los puntos de descanso). */
    public static synchronized void olvidar(LivingEntity e) {
        CUENTAS.remove(e);
    }

    /** Si un efecto que dura le esta haciendo algo ahora. */
    public static synchronized boolean activo(LivingEntity e, Efecto f) {
        Cuenta c = CUENTAS.get(e);
        return c != null && c.hasta.getOrDefault(f, 0L) > e.level().getGameTime();
    }

    /**
     * Despues del golpe de un arma con efecto: acumula (y, si llega, salta) o, los que dan dano de mas (eso ya va en el golpe:
     * {@code Combate.dar}), sus chispas y, el fuego, a veces la quemadura. Devuelve lo de mas que daria (para la prueba).
     */
    public static float golpe(ServerLevel sl, LivingEntity s, Arma a, float dano, Entity quien) {
        if (a.efecto == null || !s.isAlive()) return 0F;
        Efecto f = a.efecto;
        long ahora = sl.getGameTime();
        if (!f.acumula) {
            chispas(sl, s, f, 8);
            if (f == Efecto.FUEGO && sl.random.nextFloat() < 0.25F) {
                synchronized (Estados.class) {
                    Cuenta c = de(s);
                    c.hasta.put(Efecto.FUEGO, ahora + 80);
                    c.quien = new WeakReference<>(quien);
                }
                SALTOS.merge(f, 1, Integer::sum);
            }
            return dano * a.acumula;
        }
        acumular(sl, s, f, a.acumula, quien);
        return 0F;
    }

    /**
     * Acumula `cuanto` de un efecto que se acumula en s (y, si llega a la resistencia, salta), sin arma: los mordiscos de los
     * perros de guerra, que envenenan (parte 13g2).
     */
    public static void acumular(ServerLevel sl, LivingEntity s, Efecto f, float cuanto, Entity quien) {
        if (!f.acumula || !s.isAlive()) return;
        long ahora = sl.getGameTime();
        boolean salta;
        synchronized (Estados.class) {
            Cuenta c = de(s);
            c.quien = new WeakReference<>(quien);
            float v = c.acumulado.getOrDefault(f, 0F) + cuanto;
            c.ultimo.put(f, ahora);
            salta = v >= RESISTENCIA;
            c.acumulado.put(f, salta ? 0F : v);
        }
        chispas(sl, s, f, 3);
        if (salta) saltar(sl, s, f, quien);
    }

    private static void saltar(ServerLevel sl, LivingEntity s, Efecto f, Entity quien) {
        SALTOS.merge(f, 1, Integer::sum);
        long ahora = sl.getGameTime();
        switch (f) {
            case SANGRE -> {
                s.invulnerableTime = 0;
                s.hurt(dano(sl, HEMORRAGIA, quien), s.getMaxHealth() * 0.10F + 6F);
                double y = s.getY() + s.getBbHeight() * 0.6;
                for (int i = 0; i < 46; i++) {
                    double vx = (sl.random.nextDouble() - 0.5) * 0.5, vz = (sl.random.nextDouble() - 0.5) * 0.5;
                    sl.sendParticles(Particulas.SANGRE.get(), s.getX(), y, s.getZ(), 0, vx, 0.1 + sl.random.nextDouble() * 0.3, vz, 1.0);
                }
                sl.playSound(null, s.getX(), y, s.getZ(), Armas.SANGRADO.get(), SoundSource.PLAYERS, 1.0F, 0.9F + sl.random.nextFloat() * 0.2F);
            }
            case VENENO -> {
                synchronized (Estados.class) {
                    de(s).hasta.put(Efecto.VENENO, ahora + 240);
                }
                sl.playSound(null, s.getX(), s.getY() + 1, s.getZ(), Armas.VENENO.get(), SoundSource.PLAYERS, 0.9F, 1.0F);
                chispas(sl, s, f, 24);
            }
            case ESCARCHA -> {
                s.invulnerableTime = 0;
                s.hurt(dano(sl, CONGELACION, quien), s.getMaxHealth() * 0.08F + 4F);
                synchronized (Estados.class) {
                    de(s).hasta.put(Efecto.ESCARCHA, ahora + 200);
                }
                s.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 200, 1, false, false, false));
                chispas(sl, s, f, 30);
            }
            case ATURDIR -> {
                Postura.aturdir(s, 30);
                chispas(sl, s, f, 20);
                // (el jugador aturdido por un enemigo, parte 13d2: se tambalea fuerte)
                if (s instanceof net.minecraft.server.level.ServerPlayer p) Defensa.tambaleo(p, Combate.de(p), "tambaleo_fuerte", ahora);
            }
            default -> {
            }
        }
    }

    /**
     * Le prende fuego (la antorcha de los aldeanos, parte 13d2): quema {@code ticks} (o lo que le quedaba, si es mas), medio
     * corazon cada 0,5 s con sus llamas; el agua y la lluvia lo apagan. Al prenderse, el sonido y una llamarada.
     */
    public static void quemar(ServerLevel sl, LivingEntity s, int ticks, Entity quien) {
        if (!s.isAlive() || s.isInWaterRainOrBubble()) return;
        long ahora = sl.getGameTime();
        boolean ya;
        synchronized (Estados.class) {
            Cuenta c = de(s);
            long hasta = c.hasta.getOrDefault(Efecto.FUEGO, 0L);
            ya = hasta > ahora;
            c.hasta.put(Efecto.FUEGO, Math.max(hasta, ahora + ticks));
            c.quien = new WeakReference<>(quien);
        }
        SALTOS.merge(Efecto.FUEGO, 1, Integer::sum);
        if (!ya) sl.playSound(null, s.getX(), s.getY() + 1, s.getZ(), Armas.QUEMADURA.get(), SoundSource.HOSTILE, 0.9F,
                0.9F + sl.random.nextFloat() * 0.2F);
        chispas(sl, s, Efecto.FUEGO, ya ? 6 : 16);
    }

    /** Las chispas o llamas del color del efecto alrededor de quien lo recibe. */
    static void chispas(ServerLevel sl, LivingEntity s, Efecto f, int n) {
        ParticleOptions p = switch (f) {
            case SANGRE -> Particulas.SANGRE.get();
            case VENENO, FUEGO, ALMAS, ARCANA -> Fuegos.llama(f.color);
            default -> Fuegos.chispa(f.color);
        };
        for (int i = 0; i < n; i++) {
            double x = s.getX() + (sl.random.nextDouble() - 0.5) * s.getBbWidth() * 1.2;
            double y = s.getY() + sl.random.nextDouble() * s.getBbHeight();
            double z = s.getZ() + (sl.random.nextDouble() - 0.5) * s.getBbWidth() * 1.2;
            sl.sendParticles(p, x, y, z, 0, 0, 0.02 + sl.random.nextDouble() * 0.04, 0, 1.0);
        }
    }

    /** Cada tick del servidor: lo acumulado que baja y lo que hacen los efectos que duran (veneno, fuego). */
    @SubscribeEvent
    public static void alTick(TickEvent.ServerTickEvent ev) {
        if (ev.phase != TickEvent.Phase.END) return;
        // (lo que hay que hacer se apunta y se hace fuera: hacer dano puede tocar las cuentas)
        List<Runnable> hacer = new ArrayList<>();
        synchronized (Estados.class) {
            Iterator<Map.Entry<LivingEntity, Cuenta>> it = CUENTAS.entrySet().iterator();
            while (it.hasNext()) {
                Map.Entry<LivingEntity, Cuenta> en = it.next();
                LivingEntity s = en.getKey();
                Cuenta c = en.getValue();
                if (s == null || !s.isAlive() || s.isRemoved()) {
                    it.remove();
                    continue;
                }
                long ahora = s.level().getGameTime();
                for (Map.Entry<Efecto, Float> a : c.acumulado.entrySet()) {
                    if (a.getValue() > 0F && ahora - c.ultimo.getOrDefault(a.getKey(), 0L) > 60)
                        a.setValue(Math.max(0F, a.getValue() - BAJA / 20F));
                }
                if (!(s.level() instanceof ServerLevel sl)) continue;
                Entity quien = c.quien.get();
                if (c.hasta.getOrDefault(Efecto.VENENO, 0L) > ahora && ahora % 20 == 0)
                    hacer.add(() -> {
                        s.invulnerableTime = 0;
                        s.hurt(dano(sl, VENENO, quien), 1F);
                        chispas(sl, s, Efecto.VENENO, 3);
                    });
                // (el agua y la lluvia apagan el fuego)
                if (c.hasta.getOrDefault(Efecto.FUEGO, 0L) > ahora && s.isInWaterRainOrBubble()) {
                    c.hasta.remove(Efecto.FUEGO);
                    hacer.add(() -> sl.playSound(null, s.getX(), s.getY() + 1, s.getZ(),
                            net.minecraft.sounds.SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 0.5F, 1.4F));
                }
                if (c.hasta.getOrDefault(Efecto.FUEGO, 0L) > ahora && ahora % 10 == 0)
                    hacer.add(() -> {
                        s.invulnerableTime = 0;
                        s.hurt(dano(sl, QUEMADURA, quien), 1F);
                        chispas(sl, s, Efecto.FUEGO, 4);
                    });
                // (y entre medias, las llamas: que se vea que arde)
                else if (c.hasta.getOrDefault(Efecto.FUEGO, 0L) > ahora && ahora % 3 == 0)
                    hacer.add(() -> chispas(sl, s, Efecto.FUEGO, 2));
                if (c.hasta.getOrDefault(Efecto.ESCARCHA, 0L) > ahora && ahora % 10 == 0)
                    hacer.add(() -> chispas(sl, s, Efecto.ESCARCHA, 2));
            }
        }
        hacer.forEach(Runnable::run);
    }

    /** Congelado: recibe un 20 % mas. */
    @SubscribeEvent
    public static void alHerir(LivingHurtEvent ev) {
        if (activo(ev.getEntity(), Efecto.ESCARCHA)) ev.setAmount(ev.getAmount() * 1.2F);
    }
}
