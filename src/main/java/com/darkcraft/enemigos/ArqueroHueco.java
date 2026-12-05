package com.darkcraft.enemigos;

import com.darkcraft.combate.Armas;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/**
 * El arquero hueco (parte 13e1; ver {@link TiradorHueco}): el gambeson acolchado, la capucha de lana verde con su esclavina a
 * picos y la aljaba de las flechas a la espalda (asoma sobre el hombro derecho, con su correa por el pecho); el arco largo de
 * tejo en la mano izquierda (la derecha, libre o en la cuerda). Sus animaciones llevan el prefijo "arco_".
 */
public class ArqueroHueco extends TiradorHueco {
    public ArqueroHueco(EntityType<? extends ArqueroHueco> t, Level l) {
        super(t, l);
    }

    public static net.minecraft.world.entity.ai.attributes.AttributeSupplier.Builder atributos() {
        return TiradorHueco.atributos(1.0);
    }

    @Override
    public String textura() {
        return "darkcraft:entity/tirador_hueco_arquero";
    }

    @Override
    public boolean lleva(String grupo) {
        return switch (grupo) {
            case "capucha", "aljaba_flechas" -> true;
            default -> false;
        };
    }

    @Override
    public String casco() {
        return "capucha";
    }

    @Override
    public String estilo() {
        return "arco_";
    }

    /** El arco en la mano izquierda; la derecha, libre (para la cuerda). */
    @Override
    protected void armar(int v) {
        setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
        setItemSlot(EquipmentSlot.OFFHAND, new ItemStack(Armas.ARCO_LARGO.get()));
    }
}
