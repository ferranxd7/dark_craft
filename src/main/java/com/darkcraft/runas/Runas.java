package com.darkcraft.runas;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.bloques.Fuegos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;

import java.util.Optional;
import java.util.function.Supplier;

/**
 * Las runas, la moneda de Dark Craft (parte 13b2; el formulario de los enemigos: lo que sueltan, "runas (la moneda) y a veces
 * objetos"): las que lleva cada jugador (en sus datos que no se pierden al morir: {@link Player#PERSISTED_NBT_TAG}), las que le
 * da un enemigo al morir ({@link #dar}: la cuenta sube y del cuerpo salen hacia el las chispas doradas) y lo que se le cuenta a
 * su cliente ({@link Cuenta}: las que lleva y las que acaba de ganar; las dibuja {@code client/runas/HudRunas}). De momento no se
 * pierden al morir (lo de recuperarlas donde se murio va con los puntos de descanso, mas adelante).
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class Runas {
    private Runas() {}

    private static final String CLAVE = "darkcraft_runas";
    private static final String VERSION = "1";
    public static final SimpleChannel CANAL = NetworkRegistry.newSimpleChannel(new ResourceLocation(DarkCraftMod.MODID, "runas"),
            () -> VERSION, VERSION::equals, VERSION::equals);

    /** Para la prueba: las runas dadas desde que arranco el servidor. */
    public static int dadas;

    public static void registrar() {
        CANAL.registerMessage(0, Cuenta.class, Cuenta::escribir, Cuenta::leer, Cuenta::manejar, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
    }

    private static CompoundTag datos(Player p) {
        CompoundTag t = p.getPersistentData();
        if (!t.contains(Player.PERSISTED_NBT_TAG)) t.put(Player.PERSISTED_NBT_TAG, new CompoundTag());
        return t.getCompound(Player.PERSISTED_NBT_TAG);
    }

    /** Las runas que lleva (en el servidor). */
    public static int de(Player p) {
        return datos(p).getInt(CLAVE);
    }

    /** Le da {@code n} runas (y las chispas doradas desde {@code desde} hacia el, si no es null) y se lo cuenta. */
    public static void dar(ServerPlayer p, int n, Vec3 desde) {
        if (n <= 0) return;
        long total = Math.min(999_999_999L, (long) de(p) + n);
        datos(p).putInt(CLAVE, (int) total);
        dadas += n;
        contar(p, n);
        if (desde != null && p.level() instanceof ServerLevel sl) {
            Vec3 a = p.position().add(0, 1.0, 0);
            for (int i = 0; i < 18; i++) {
                Vec3 o = desde.add((sl.random.nextDouble() - 0.5) * 0.7, sl.random.nextDouble() * 0.6, (sl.random.nextDouble() - 0.5) * 0.7);
                // (van hacia el: en lo que dura la chispa, mas o menos lo que hay hasta el)
                Vec3 v = a.subtract(o).scale(0.045 + sl.random.nextDouble() * 0.02);
                sl.sendParticles(Fuegos.chispa("sagrado"), o.x, o.y, o.z, 0, v.x, v.y + 0.02, v.z, 1.0);
            }
        }
    }

    /** Le pone las runas (para la prueba). */
    public static void poner(ServerPlayer p, int n) {
        datos(p).putInt(CLAVE, Math.max(0, n));
        contar(p, 0);
    }

    static void contar(ServerPlayer p, int ganadas) {
        CANAL.send(PacketDistributor.PLAYER.with(() -> p), new Cuenta(de(p), ganadas));
    }

    @SubscribeEvent
    public static void alEntrar(PlayerEvent.PlayerLoggedInEvent e) {
        if (e.getEntity() instanceof ServerPlayer p) contar(p, 0);
    }

    @SubscribeEvent
    public static void alVolver(PlayerEvent.PlayerRespawnEvent e) {
        if (e.getEntity() instanceof ServerPlayer p) contar(p, 0);
    }

    @SubscribeEvent
    public static void alCambiarDeMundo(PlayerEvent.PlayerChangedDimensionEvent e) {
        if (e.getEntity() instanceof ServerPlayer p) contar(p, 0);
    }

    /** Las runas que lleva y las que acaba de ganar (0: solo la cuenta). */
    public record Cuenta(int total, int ganadas) {
        void escribir(FriendlyByteBuf b) {
            b.writeVarInt(total);
            b.writeVarInt(ganadas);
        }

        static Cuenta leer(FriendlyByteBuf b) {
            return new Cuenta(b.readVarInt(), b.readVarInt());
        }

        void manejar(Supplier<NetworkEvent.Context> ctx) {
            ctx.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT,
                    () -> () -> com.darkcraft.client.runas.HudRunas.cuenta(total, ganadas)));
            ctx.get().setPacketHandled(true);
        }
    }
}
