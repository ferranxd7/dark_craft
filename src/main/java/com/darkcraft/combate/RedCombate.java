package com.darkcraft.combate;

import com.darkcraft.DarkCraftMod;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;

import java.util.Optional;
import java.util.function.Supplier;

/**
 * Lo que se dicen el cliente y el servidor del combate (parte 13a3): el jugador pide un golpe ({@link Pide}: ligero, corriendo,
 * cargar el fuerte o soltarlo, hacia donde y si va corriendo) y el servidor, si lo hace, se lo cuenta a todos los que lo ven y al
 * jugador ({@link Empieza}: quien, que animacion, a que hora del mundo, hacia donde y lo cargado).
 */
public final class RedCombate {
    private RedCombate() {}

    private static final String VERSION = "1";
    public static final SimpleChannel CANAL = NetworkRegistry.newSimpleChannel(new ResourceLocation(DarkCraftMod.MODID, "combate"),
            () -> VERSION, VERSION::equals, VERSION::equals);

    public static void registrar() {
        CANAL.registerMessage(0, Pide.class, Pide::escribir, Pide::leer, Pide::manejar, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CANAL.registerMessage(1, Empieza.class, Empieza::escribir, Empieza::leer, Empieza::manejar,
                Optional.of(NetworkDirection.PLAY_TO_CLIENT));
    }

    public record Pide(Combate.Peticion peticion, float yaw, boolean corriendo) {
        void escribir(FriendlyByteBuf b) {
            b.writeByte(peticion.ordinal());
            b.writeFloat(yaw);
            b.writeBoolean(corriendo);
        }

        static Pide leer(FriendlyByteBuf b) {
            int i = b.readByte();
            Combate.Peticion[] ps = Combate.Peticion.values();
            return new Pide(ps[Math.max(0, Math.min(ps.length - 1, i))], b.readFloat(), b.readBoolean());
        }

        void manejar(Supplier<NetworkEvent.Context> ctx) {
            ServerPlayer p = ctx.get().getSender();
            ctx.get().enqueueWork(() -> {
                if (p != null) CombateServidor.pide(p, this);
            });
            ctx.get().setPacketHandled(true);
        }
    }

    public record Empieza(int entidad, String clip, double inicio, float yaw, float carga) {
        void escribir(FriendlyByteBuf b) {
            b.writeVarInt(entidad);
            b.writeUtf(clip == null ? "" : clip, 64);
            b.writeDouble(inicio);
            b.writeFloat(yaw);
            b.writeFloat(carga);
        }

        static Empieza leer(FriendlyByteBuf b) {
            int e = b.readVarInt();
            String c = b.readUtf(64);
            return new Empieza(e, c.isEmpty() ? null : c, b.readDouble(), b.readFloat(), b.readFloat());
        }

        void manejar(Supplier<NetworkEvent.Context> ctx) {
            ctx.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT,
                    () -> () -> com.darkcraft.client.combate.RedCliente.empieza(this)));
            ctx.get().setPacketHandled(true);
        }
    }

    /** Cuenta a todos los que ven al jugador (y a el) lo que empieza. */
    public static void contar(ServerPlayer p, Combate.Estado e) {
        CANAL.send(PacketDistributor.TRACKING_ENTITY_AND_SELF.with(() -> p), new Empieza(p.getId(), e.clip, e.inicio, e.yaw, e.carga));
    }
}
