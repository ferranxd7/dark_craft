package com.darkcraft.client.bloques;

import com.darkcraft.DarkCraftMod;
import com.darkcraft.bloques.Barco;
import com.darkcraft.bloques.BarcoNavegante;
import com.darkcraft.bloques.Barcos;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Los barcos que navegan en el cliente (parte 11a): cada segundo, por cada ancla de {@link Barcos#ANCLAS_NAVEGAN} que este
 * cargada (y sea un barco con ruta), un {@link BarcoNavegante} solo del cliente en el centro de su ruta; si el ancla se
 * descarga, se quita. Su dibujante ({@link Dibujo}) llama a {@link RenderBarco#dibujarNavegante}.
 */
@Mod.EventBusSubscriber(modid = DarkCraftMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class ClienteBarcos {
    private ClienteBarcos() {}

    private static final BarcoNavegante[] PUESTOS = new BarcoNavegante[Barcos.ANCLAS_NAVEGAN.length];
    private static ClientLevel nivelDe;

    @SubscribeEvent
    public static void alTick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        ClientLevel nivel = Minecraft.getInstance().level;
        if (nivel != nivelDe) {
            java.util.Arrays.fill(PUESTOS, null);
            nivelDe = nivel;
        }
        if (nivel == null || nivel.getGameTime() % 20 != 7) return;
        for (int i = 0; i < PUESTOS.length; i++) {
            BlockPos a = Barcos.ANCLAS_NAVEGAN[i];
            BarcoNavegante bn = PUESTOS[i];
            boolean cargada = nivel.getChunkSource().hasChunk(a.getX() >> 4, a.getZ() >> 4);
            BlockState st = cargada ? nivel.getBlockState(a) : null;
            int ruta = st != null && st.getBlock() instanceof Barco ? st.getValue(Barco.RUTA) : 0;
            if (ruta <= 0 || ruta >= Barcos.RUTAS.length) {
                if (bn != null) {
                    nivel.removeEntity(bn.getId(), Entity.RemovalReason.DISCARDED);
                    PUESTOS[i] = null;
                }
                continue;
            }
            if (bn != null && !bn.isRemoved()) continue;
            bn = new BarcoNavegante(Barcos.NAVEGANTE.get(), nivel);
            bn.ancla = a;
            bn.ruta = ruta;
            bn.diseno = st.getValue(Barco.DISENO);
            Barcos.Ruta r = Barcos.RUTAS[ruta];
            bn.moveTo(r.cx(), Barcos.AGUA, r.cz(), 0F, 0F);
            nivel.putNonPlayerEntity(-0x5A0000 - i, bn);
            PUESTOS[i] = bn;
        }
    }

    /** El dibujante del barco que navega. */
    public static final class Dibujo extends EntityRenderer<BarcoNavegante> {
        public Dibujo(EntityRendererProvider.Context ctx) {
            super(ctx);
            shadowRadius = 0F;
        }

        @Override
        public void render(BarcoNavegante bn, float giro, float parcial, PoseStack ps, MultiBufferSource buf, int luz) {
            RenderBarco.dibujarNavegante(bn, parcial, ps, buf);
        }

        @Override
        public ResourceLocation getTextureLocation(BarcoNavegante bn) {
            return InventoryMenu.BLOCK_ATLAS;
        }
    }
}
