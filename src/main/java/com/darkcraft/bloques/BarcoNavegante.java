package com.darkcraft.bloques;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

/**
 * Un barco que navega (parte 11a; build 114: dibujado por su ancla, enterrada bajo el fondo del mar, no se veia cuando el
 * trozo del ancla no habia estado nunca a la vista: el juego solo dibuja lo de las entidades de bloque de los trozos que ya ha
 * montado). Solo existe en el cliente: lo pone y lo quita {@code client/bloques/ClienteBarcos} cuando el ancla esta cargada.
 * Se queda en el centro de su ruta (no se mueve: el dibujante calcula donde va el barco con el reloj del mundo) con una caja de
 * dibujo que cubre la ruta entera; asi lo ve el juego siempre que la ruta esta a la vista, tambien con los shaders.
 */
public class BarcoNavegante extends Entity {
    /** El ancla de la que sale (su diseno y su ruta). */
    public BlockPos ancla = BlockPos.ZERO;
    public int diseno, ruta;
    /** La luz de donde va el barco (la mira el dibujante cada segundo). */
    public int luz;
    public long luzTick = Long.MIN_VALUE;

    public BarcoNavegante(EntityType<? extends BarcoNavegante> t, Level l) {
        super(t, l);
        noPhysics = true;
        setNoGravity(true);
        setInvulnerable(true);
    }

    @Override
    protected void defineSynchedData() {
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
    }

    @Override
    public Packet<ClientGamePacketListener> getAddEntityPacket() {
        return new ClientboundAddEntityPacket(this);
    }

    @Override
    public void tick() {
        // (quieto en el centro de la ruta)
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double d) {
        return d < 760 * 760;
    }

    /** Toda la ruta (con el barco y sus palos): asi no se deja de dibujar mientras la ruta este a la vista. */
    @Override
    public AABB getBoundingBoxForCulling() {
        Barcos.Ruta r = ruta > 0 && ruta < Barcos.RUTAS.length ? Barcos.RUTAS[ruta] : null;
        if (r == null) return getBoundingBox().inflate(40);
        double m = Math.max(r.a(), r.b()) + 40;
        return new AABB(r.cx() - m, Barcos.AGUA - 20, r.cz() - m, r.cx() + m, Barcos.AGUA + 50, r.cz() + m);
    }
}
