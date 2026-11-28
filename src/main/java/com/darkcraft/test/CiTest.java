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
            log.println("Dark Craft (empezado de cero: solo los bloques). Altura del mundo: " + lvl.getMinBuildHeight() + " .. "
                    + lvl.getMaxBuildHeight());
            try {
                bloques8b(server, lvl, log);
            } catch (Throwable t) {
                log.println("Bloques 8b: ERROR " + t);
                DarkCraftMod.LOGGER.error("[CI] bloques 8b", t);
            }
            log.println("Tiempo total: " + (System.currentTimeMillis() - t0) / 1000 + " s");
            log.println("OK");
        } catch (Throwable t) {
            DarkCraftMod.LOGGER.error("[CI] fallo en la prueba", t);
        } finally {
            server.halt(false);
        }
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
