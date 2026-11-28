package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.ContainerOpenersCounter;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Lo de dentro de un arcon (parte 8l): 27 casillas, con su botin al azar si se le pone una tabla (las estructuras lo haran:
 * {@code RandomizableContainerBlockEntity.setLootTable}). Lleva la cuenta de quien lo tiene abierto, como el barril del
 * juego: con alguien dentro la tapa esta levantada ({@link Arcon#ABIERTO}) y suena al abrir y al cerrar.
 */
public class ArconEntidad extends RandomizableContainerBlockEntity {
    private NonNullList<ItemStack> cosas = NonNullList.withSize(27, ItemStack.EMPTY);

    private final ContainerOpenersCounter abiertos = new ContainerOpenersCounter() {
        @Override
        protected void onOpen(Level l, BlockPos p, BlockState st) {
            sonar(st, SoundEvents.CHEST_OPEN);
            tapa(st, true);
        }

        @Override
        protected void onClose(Level l, BlockPos p, BlockState st) {
            sonar(st, SoundEvents.CHEST_CLOSE);
            tapa(st, false);
        }

        @Override
        protected void openerCountChanged(Level l, BlockPos p, BlockState st, int antes, int ahora) {}

        @Override
        protected boolean isOwnContainer(Player pl) {
            return pl.containerMenu instanceof ChestMenu m && m.getContainer() == ArconEntidad.this;
        }
    };

    public ArconEntidad(BlockPos pos, BlockState st) {
        super(Contenedores.ARCON.get(), pos, st);
    }

    @Override
    protected void saveAdditional(CompoundTag t) {
        super.saveAdditional(t);
        if (!trySaveLootTable(t)) ContainerHelper.saveAllItems(t, cosas);
    }

    @Override
    public void load(CompoundTag t) {
        super.load(t);
        cosas = NonNullList.withSize(getContainerSize(), ItemStack.EMPTY);
        if (!tryLoadLootTable(t)) ContainerHelper.loadAllItems(t, cosas);
    }

    @Override
    public int getContainerSize() {
        return 27;
    }

    @Override
    protected NonNullList<ItemStack> getItems() {
        return cosas;
    }

    @Override
    protected void setItems(NonNullList<ItemStack> l) {
        cosas = l;
    }

    @Override
    protected Component getDefaultName() {
        return Component.translatable(getBlockState().getBlock().getDescriptionId());
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inv) {
        return new ChestMenu(Contenedores.MENU_ARCON.get(), id, inv, this, 3);
    }

    @Override
    public void startOpen(Player pl) {
        if (!remove && !pl.isSpectator()) abiertos.incrementOpeners(pl, getLevel(), getBlockPos(), getBlockState());
    }

    @Override
    public void stopOpen(Player pl) {
        if (!remove && !pl.isSpectator()) abiertos.decrementOpeners(pl, getLevel(), getBlockPos(), getBlockState());
    }

    /** Vuelve a contar quien lo tiene abierto (por si alguien se fue sin cerrarlo): lo llama el tick del bloque. */
    public void recontar() {
        if (!remove) abiertos.recheckOpeners(getLevel(), getBlockPos(), getBlockState());
    }

    private void tapa(BlockState st, boolean abierto) {
        if (level != null && st.hasProperty(Arcon.ABIERTO)) level.setBlock(getBlockPos(), st.setValue(Arcon.ABIERTO, abierto), 3);
    }

    private void sonar(BlockState st, SoundEvent s) {
        if (level == null) return;
        BlockPos p = getBlockPos();
        level.playSound(null, p.getX() + 0.5, p.getY() + 0.5, p.getZ() + 0.5, s, SoundSource.BLOCKS, 0.5F,
                level.random.nextFloat() * 0.1F + 0.85F);
    }
}
