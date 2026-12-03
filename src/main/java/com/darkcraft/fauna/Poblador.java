package com.darkcraft.fauna;

import com.darkcraft.mapa.GeneradorContinente;
import com.darkcraft.mapa.ObrasDatos;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;

/**
 * Pone los animales alrededor de los jugadores que estan en la Ciudad Portuaria o cerca (parte 11h: "solo en esa region"): cada
 * 2 segundos, por cada jugador, si hay menos de los que tocan a menos de 112 bloques, prueba un sitio al azar que sea de la
 * region y, desde la parte 12d, de cada animal (respuestas 52 y 53; regla 8 de las notas: "los animales, solo por la orilla y
 * el bosque", nunca en el castillo ni en la ciudad): gaviotas (de 1 a 3, volando) sobre el mar de delante de la costa y los
 * muelles ({@link Gaviota#zona}), un aguila delante de los acantilados del norte y del sur (como mucho 2 a menos de 160;
 * {@link Aguila#acantilado}) y un grupo de jabalies en un bosque ({@link #bosque}: los bosquetes de los campos), sobre tierra o
 * hierba y fuera de las obras (una hembra con sus rayones, unos adultos, un macho solo o un viejo). Se van solos cuando quedan
 * lejos ({@code removeWhenFarAway}). Solo en el mundo de las Tierras Veladas y con {@code doMobSpawning}.
 */
public final class Poblador {
    private Poblador() {}

    public static final int MAX_GAVIOTAS = 14, MAX_AGUILAS = 2, MAX_JABALIES = 9;
    /** En la prueba del servidor (sin jugadores, ningun chunk mueve sus seres): vale cualquier chunk cargado. */
    public static boolean prueba;
    private static int reloj;
    private static final double[] FRENTE = new double[6];

    public static void alTick(TickEvent.LevelTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.level instanceof ServerLevel nivel) || nivel.dimension() != Level.OVERWORLD) return;
        if (++reloj % 40 != 0) return;
        if (!(nivel.getChunkSource().getGenerator() instanceof GeneradorContinente)) return;
        if (!nivel.getGameRules().getBoolean(GameRules.RULE_DOMOBSPAWNING)) return;
        for (ServerPlayer p : nivel.players()) {
            if (p.isSpectator() || !cerca(nivel, p)) continue;
            try {
                poblar(nivel, p.position(), nivel.random);
            } catch (RuntimeException ex) {
                com.darkcraft.DarkCraftMod.LOGGER.warn("[fauna] no se han podido poner animales junto a {}", p.getName().getString(), ex);
            }
        }
    }

    /** Si el jugador esta en la region o a menos de 100 de ella (el bioma de su sitio o de cuatro de alrededor). */
    static boolean cerca(ServerLevel n, ServerPlayer p) {
        BlockPos b = p.blockPosition();
        if (Fauna.enLaRegion(n, b)) return true;
        for (int[] d : new int[][]{{100, 0}, {-100, 0}, {0, 100}, {0, -100}}) {
            BlockPos q = b.offset(d[0], 0, d[1]);
            if (n.hasChunk(q.getX() >> 4, q.getZ() >> 4) && Fauna.enLaRegion(n, q)) return true;
        }
        return false;
    }

    /** Una tanda alrededor de un sitio (el del jugador). Devuelve cuantos animales ha puesto. */
    public static int poblar(ServerLevel n, Vec3 junto, RandomSource r) {
        AABB caja = new AABB(junto, junto).inflate(112, 160, 112);
        int puestos = 0;
        if (n.getEntitiesOfClass(Gaviota.class, caja).size() < MAX_GAVIOTAS && r.nextFloat() < 0.5F)
            puestos += gaviotas(n, junto, r);
        if (n.getEntitiesOfClass(Aguila.class, caja.inflate(48, 40, 48)).size() < MAX_AGUILAS && r.nextFloat() < 0.08F)
            puestos += aguila(n, junto, r);
        if (n.getEntitiesOfClass(Jabali.class, caja).size() < MAX_JABALIES && r.nextFloat() < 0.12F)
            puestos += jabalies(n, junto, r);
        return puestos;
    }

    /** Un sitio al azar a entre dmin y dmax: el bloque de aire de encima de lo que para (o null si no vale o no esta cargado). */
    static BlockPos sitio(ServerLevel n, Vec3 junto, RandomSource r, double dmin, double dmax) {
        double a = r.nextDouble() * Math.PI * 2, d = dmin + r.nextDouble() * (dmax - dmin);
        int x = Mth.floor(junto.x + Math.cos(a) * d), z = Mth.floor(junto.z + Math.sin(a) * d);
        BlockPos b = new BlockPos(x, 0, z);
        if (!n.hasChunk(x >> 4, z >> 4) || !prueba && !n.isPositionEntityTicking(b)) return null;
        int y = n.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
        BlockPos s = new BlockPos(x, y, z);
        return Fauna.enLaRegion(n, s) ? s : null;
    }

    /** De 1 a 3 gaviotas volando, sobre el mar de delante de la costa o los muelles (parte 12d: nunca tierra adentro). */
    public static int gaviotas(ServerLevel n, Vec3 junto, RandomSource r) {
        BlockPos s = sitio(n, junto, r, 24, 90);
        if (s == null || !Gaviota.zona(s.getX() + 0.5, s.getZ() + 0.5)) return 0;
        int cuantas = 1 + r.nextInt(3), puestas = 0;
        for (int i = 0; i < cuantas; i++) {
            Gaviota g = Fauna.GAVIOTA.get().create(n);
            if (g == null) continue;
            Vec3 v = new Vec3(s.getX() + 0.5 + r.nextGaussian() * 3, s.getY() + 6 + r.nextDouble() * 14, s.getZ() + 0.5 + r.nextGaussian() * 3);
            g.nacer(v, false);
            g.finalizeSpawn(n, n.getCurrentDifficultyAt(s), MobSpawnType.NATURAL, null, null);
            if (n.noCollision(g)) {
                n.addFreshEntity(g);
                puestas++;
            }
        }
        return puestas;
    }

    /** Un aguila delante de un acantilado (parte 12d): sobre el mar, a entre 20 y 70 del pie de la pared y de 50 a 190 por
     * encima del agua. */
    public static int aguila(ServerLevel n, Vec3 junto, RandomSource r) {
        BlockPos s = sitio(n, junto, r, 40, 120);
        if (s == null || !com.darkcraft.mapa.Puerto.frente(s.getX(), s.getZ(), 400, FRENTE) || !Aguila.acantilado(FRENTE[2])) return 0;
        double lejos = 20 + r.nextDouble() * 50;
        int x = Mth.floor(FRENTE[3] - FRENTE[4] * lejos), z = Mth.floor(FRENTE[2] - FRENTE[5] * lejos);
        if (!n.hasChunk(x >> 4, z >> 4)) return 0;
        BlockPos sup = new BlockPos(x, n.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z), z);
        if (!n.getFluidState(sup.below()).is(FluidTags.WATER) || !Fauna.enLaRegion(n, sup)) return 0;
        Aguila a = Fauna.AGUILA.get().create(n);
        if (a == null) return 0;
        double y = Math.min(sup.getY() + 50 + r.nextDouble() * 140, n.getMaxBuildHeight() - 10);
        a.nacer(new Vec3(x + 0.5, y, z + 0.5), false);
        a.finalizeSpawn(n, n.getCurrentDifficultyAt(sup), MobSpawnType.NATURAL, null, null);
        if (!n.noCollision(a)) return 0;
        n.addFreshEntity(a);
        return 1;
    }

    /** Un grupo de jabalies en un bosque (parte 12d), sobre tierra o hierba, fuera de las obras y lejos del jugador. */
    public static int jabalies(ServerLevel n, Vec3 junto, RandomSource r) {
        BlockPos s = sitio(n, junto, r, 30, 70);
        if (s == null) return 0;
        s = bajoLasCopas(n, s.getX(), s.getZ());
        if (s == null || !sueloDeJabali(n, s) || !bosque(n, s, r)) return 0;
        if (ObrasDatos.enCaja(s.getX(), s.getZ(), 6)) return 0;
        if (n.getNearestPlayer(s.getX(), s.getY(), s.getZ(), 24, false) != null) return 0;
        float u = r.nextFloat();
        int[] tipos;      // los tipos del grupo; -1 = un rayon
        if (u < 0.55F) {
            int crias = 1 + r.nextInt(4);
            tipos = new int[1 + crias];
            tipos[0] = Jabali.HEMBRA;
            for (int i = 1; i < tipos.length; i++) tipos[i] = -1;
        } else if (u < 0.8F) {
            tipos = new int[2 + r.nextInt(2)];
            for (int i = 0; i < tipos.length; i++) tipos[i] = r.nextFloat() < 0.6F ? Jabali.HEMBRA : Jabali.MACHO;
        } else if (u < 0.92F) tipos = new int[]{Jabali.MACHO};
        else tipos = new int[]{Jabali.VIEJO};
        return grupo(n, s, tipos, r);
    }

    /** Pone un grupo alrededor de s (cada uno en el suelo de su sitio). */
    public static int grupo(ServerLevel n, BlockPos s, int[] tipos, RandomSource r) {
        int puestos = 0;
        for (int t : tipos) {
            for (int intento = 0; intento < 6; intento++) {
                int x = s.getX() + r.nextInt(7) - 3, z = s.getZ() + r.nextInt(7) - 3;
                if (!n.hasChunk(x >> 4, z >> 4)) continue;
                BlockPos p = bajoLasCopas(n, x, z);
                if (p == null || !sueloDeJabali(n, p)) continue;
                Jabali j = Fauna.JABALI.get().create(n);
                if (j == null) break;
                j.moveTo(x + 0.5, p.getY(), z + 0.5, r.nextFloat() * 360F, 0F);
                j.finalizeSpawn(n, n.getCurrentDifficultyAt(p), MobSpawnType.NATURAL, null, null);
                if (t < 0) {
                    j.setBaby(true);
                    j.ponerTipo(r.nextBoolean() ? Jabali.HEMBRA : Jabali.MACHO);
                } else {
                    j.setBaby(false);
                    j.ponerTipo(t);
                }
                if (!n.noCollision(j)) continue;
                n.addFreshEntity(j);
                puestos++;
                break;
            }
        }
        return puestos;
    }

    /**
     * El suelo de la columna (x, z) por debajo de las copas de los arboles: el primer aire encima de lo que para, bajando desde
     * lo alto por las hojas, los troncos y las plantas (como mucho 40); null si no esta cargado.
     */
    public static BlockPos bajoLasCopas(ServerLevel n, int x, int z) {
        if (!n.hasChunk(x >> 4, z >> 4)) return null;
        int y = n.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(x, y - 1, z);
        for (int i = 0; i < 40; i++) {
            BlockState st = n.getBlockState(p);
            if (!(st.is(BlockTags.LEAVES) || st.is(BlockTags.LOGS) || st.getCollisionShape(n, p).isEmpty())) break;
            p.move(0, -1, 0);
        }
        return p.above().immutable();
    }

    /**
     * (parte 12d) Si alrededor de un sitio hay bosque ("los jabalies en los bosques"): de 32 columnas al azar a menos de 10,
     * por lo menos un cuarto con la copa de un arbol encima (hojas arriba del todo).
     */
    public static boolean bosque(ServerLevel n, BlockPos s, RandomSource r) {
        int copas = 0, vistas = 0;
        for (int i = 0; i < 32; i++) {
            int x = s.getX() + r.nextInt(21) - 10, z = s.getZ() + r.nextInt(21) - 10;
            if (!n.hasChunk(x >> 4, z >> 4)) continue;
            vistas++;
            BlockPos top = new BlockPos(x, n.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z) - 1, z);
            if (n.getBlockState(top).is(BlockTags.LEAVES)) copas++;
        }
        return vistas >= 16 && copas * 4 >= vistas;
    }

    /** Tierra o hierba (las del mod estan en minecraft:dirt), sin agua. */
    public static boolean sueloDeJabali(ServerLevel n, BlockPos encima) {
        BlockState st = n.getBlockState(encima.below());
        return st.is(BlockTags.DIRT) && !n.getFluidState(encima).is(FluidTags.WATER);
    }
}
