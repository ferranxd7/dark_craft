package com.darkcraft.fauna;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.Vec3;

/**
 * Un ave de la Ciudad Portuaria (parte 11h): vuela en circulos (el centro, el radio, la altura y el sentido cambian de vez en
 * cuando; desde la parte 12d, cada una en su sitio: {@link #ajustarCentro}), aletea al subir y planea el resto, se posa (donde
 * diga {@link #valorPosadero}: la gaviota, solo en los muelles y los barcos; el aguila, nunca) y se va volando si alguien se
 * acerca o le hacen dano. El vuelo no usa el camino del juego: cada tick se le da la
 * velocidad hacia un punto del circulo un poco por delante (con un giro maximo: asi traza curvas suaves) y el juego la mueve
 * (con sus choques). Posada, cae con la gravedad y anda un poco. Lo que hace va al cliente ({@link #estado()}) para las
 * animaciones; las que van sueltas (el grito, el picoteo o las garras) con los eventos {@link #EV_GRITO} y {@link #EV_OTRO}.
 */
public abstract class Ave extends PathfinderMob {
    /** Lo que hace: vuela aleteando, planea, esta posada, flota en el agua o cae en picado. */
    public static final int VUELA = 0, PLANEA = 1, POSADA = 2, NADA = 3, PICADO = 4;
    private static final EntityDataAccessor<Byte> ESTADO = SynchedEntityData.defineId(Ave.class, EntityDataSerializers.BYTE);
    public static final byte EV_GRITO = 60, EV_OTRO = 61;

    // ---- en el servidor: el vuelo
    /** Donde vive (donde salio): no se aleja mucho. */
    protected Vec3 casa;
    protected Vec3 centro;
    protected double radio = 12, angulo, alto;
    protected int sentido = 1;
    /** Lo que falta para pensar otra cosa (ticks). */
    protected int espera = 200;
    /** Ticks de aletear antes de volver a planear. */
    protected int aleteos;
    /** Donde va a posarse (el bloque de encima del que se posa) y a que altura queda. */
    protected BlockPos posadero;
    protected double posaderoY;
    protected Vec3 vel = Vec3.ZERO;
    private int choque;
    private final double onda;

    // ---- en el cliente: las animaciones
    /** El peso de cada animacion de fondo (lo pone cada tick {@link #tick()} hacia la que toca). */
    public final float[] pesos = new float[5];
    /** Lo ladeada que va en los giros y lo que sube o baja el pico (grados). */
    public float alabeo, alabeoO, cabeceo, cabeceoO;
    /** Cuando empezaron el grito y lo otro (el tick del cliente). */
    public int inicioGrito = -10000, inicioOtro = -10000;
    /** Un desfase de las animaciones (para que no aleteen todas a la vez). */
    public final float fase;

    protected Ave(EntityType<? extends Ave> tipo, Level nivel) {
        super(tipo, nivel);
        fase = random.nextFloat() * 400F;
        onda = random.nextDouble() * Math.PI * 2;
        pesos[0] = 1;
    }

    // ------------------------------------------------------------------ lo de cada ave

    /** La velocidad del vuelo (bloques por tick) y lo deprisa que gira (0..1). */
    protected abstract double velocidad();

    protected abstract double giro();

    /** Lo minimo por encima del suelo al volar y el alto del vuelo (sobre el suelo) para un circulo nuevo. */
    protected abstract double minimoSobreSuelo();

    protected abstract double altoNuevo();

    protected abstract double radioNuevo();

    /** Cuantos ticks se queda posada. */
    protected abstract int tiempoPosada();

    /** Lo que vale un sitio para posarse (o NaN si no vale): donde esta, el bloque de arriba, su altura y si es agua. */
    protected abstract double valorPosadero(BlockPos donde, BlockState st, int y, boolean agua);

    /**
     * (parte 12d) Donde puede ir el centro de un circulo de radio {@code radio} (cada ave vuela en su sitio: la gaviota sobre la
     * orilla, los muelles y los barcos; el aguila delante de los acantilados): el centro movido hasta alli (o {@code casa}).
     */
    protected Vec3 ajustarCentro(Vec3 c, double radio) {
        return c;
    }

    /** Cuantos sitios al azar mira al buscar donde posarse. */
    protected int muestrasPosadero() {
        return 20;
    }

    /** Lo que piensa en el aire de vez en cuando (posarse, otro circulo, cazar...). */
    protected abstract void pensarEnVuelo();

    /** Lo que la asusta estando posada (o null). */
    protected abstract Entity susto();

    // ------------------------------------------------------------------ el estado

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(ESTADO, (byte) VUELA);
    }

    public int estado() {
        return entityData.get(ESTADO);
    }

    protected void ponerEstado(int e) {
        if (estado() != e) entityData.set(ESTADO, (byte) e);
    }

    public boolean volando() {
        int e = estado();
        return e == VUELA || e == PLANEA || e == PICADO;
    }

    public boolean posada() {
        int e = estado();
        return e == POSADA || e == NADA;
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(1, new LookAtPlayerGoal(this, Player.class, 10F) {
            @Override
            public boolean canUse() {
                return posada() && super.canUse();
            }

            @Override
            public boolean canContinueToUse() {
                return posada() && super.canContinueToUse();
            }
        });
        goalSelector.addGoal(2, new RandomLookAroundGoal(this) {
            @Override
            public boolean canUse() {
                return posada() && super.canUse();
            }

            @Override
            public boolean canContinueToUse() {
                return posada() && super.canContinueToUse();
            }
        });
    }

    @Override
    public boolean causeFallDamage(float distancia, float multiplicador, DamageSource fuente) {
        return false;
    }

    @Override
    protected void checkFallDamage(double y, boolean suelo, BlockState st, BlockPos p) {
    }

    /** Se va cuando no hay nadie cerca (a mas de 96 bloques; el {@link Poblador} pone otras). */
    @Override
    public boolean removeWhenFarAway(double d2) {
        return d2 > 96 * 96;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putByte("Estado", (byte) estado());
        if (casa != null) {
            tag.putDouble("CasaX", casa.x);
            tag.putDouble("CasaY", casa.y);
            tag.putDouble("CasaZ", casa.z);
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        ponerEstado(tag.getByte("Estado"));
        if (tag.contains("CasaX")) casa = new Vec3(tag.getDouble("CasaX"), tag.getDouble("CasaY"), tag.getDouble("CasaZ"));
        setNoGravity(volando() || estado() == NADA);
    }

    /** Al ponerla en el mundo: alli vive y empieza volando (o posada, si se pide: en el agua, flotando). */
    public void nacer(Vec3 donde, boolean posadaYa) {
        moveTo(donde.x, donde.y, donde.z, random.nextFloat() * 360F, 0F);
        casa = donde;
        if (posadaYa) {
            boolean agua = level().getFluidState(BlockPos.containing(donde.x, donde.y - 0.3, donde.z)).is(FluidTags.WATER);
            ponerEstado(agua ? NADA : POSADA);
            setNoGravity(agua);
            espera = tiempoPosada();
        } else {
            ponerEstado(PLANEA);
            setNoGravity(true);
            nuevoCirculo(donde, true);
            double a = random.nextDouble() * Math.PI * 2;
            vel = new Vec3(Math.cos(a) * velocidad(), 0, Math.sin(a) * velocidad());
            espera = 200 + random.nextInt(400);
        }
    }

    /** Para las pruebas: un circulo fijo (el centro a su altura, el radio y el sentido) del que no se va en un buen rato. */
    public void circuloFijo(Vec3 c, double r, int sentido) {
        casa = c;
        centro = c;
        radio = r;
        alto = c.y;
        this.sentido = sentido;
        espera = 6000;
        posadero = null;
        ponerEstado(PLANEA);
        setNoGravity(true);
        angulo = Math.atan2(getZ() - c.z, getX() - c.x);
    }

    /** Para las pruebas: que busque donde posarse (a menos de r) ya. */
    public boolean posarseCerca(int r) {
        if (!volando()) return false;
        return buscarPosadero(r);
    }

    // ------------------------------------------------------------------ cada tick

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) animar();
    }

    /** En el cliente: los pesos de las animaciones y lo ladeado. */
    private void animar() {
        int e = estado();
        double dh = Math.sqrt((getX() - xo) * (getX() - xo) + (getZ() - zo) * (getZ() - zo));
        int obj = switch (e) {
            case VUELA -> 0;
            case PLANEA -> 1;
            case PICADO -> 4;
            case POSADA -> dh > 0.012 && onGround() ? 3 : 2;
            default -> 2;
        };
        for (int i = 0; i < pesos.length; i++) pesos[i] += ((i == obj ? 1F : 0F) - pesos[i]) * 0.22F;
        alabeoO = alabeo;
        cabeceoO = cabeceo;
        if (volando()) {
            float giro = Mth.wrapDegrees(yBodyRot - yBodyRotO);
            float ob = Mth.clamp(-giro * 9F, -38F, 38F);
            alabeo += (ob - alabeo) * 0.12F;
            float oc = (float) Mth.clamp(Math.toDegrees(Math.atan2(getY() - yo, Math.max(dh, 0.08))), -65, 40) * 0.75F;
            cabeceo += (oc - cabeceo) * 0.18F;
        } else {
            alabeo *= 0.75F;
            cabeceo *= 0.75F;
        }
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id == EV_GRITO) inicioGrito = tickCount;
        else if (id == EV_OTRO) inicioOtro = tickCount;
        else super.handleEntityEvent(id);
    }

    /** El grito (el sonido y, en el cliente, la animacion). */
    public void gritar() {
        if (level().isClientSide) return;
        playSound(getAmbientSound(), getSoundVolume(), getVoicePitch());
        level().broadcastEntityEvent(this, EV_GRITO);
    }

    @Override
    public void playAmbientSound() {
        super.playAmbientSound();
        if (!level().isClientSide) level().broadcastEntityEvent(this, EV_GRITO);
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (casa == null) casa = position();
        switch (estado()) {
            case POSADA -> enTierra();
            case NADA -> enElAgua();
            default -> {
                if (posadero != null) bajar();
                else enElAire();
            }
        }
    }

    // ------------------------------------------------------------------ el vuelo

    /** Lo alto del suelo (o del agua) en (x, z): el primer bloque de aire encima de lo que para; MIN_VALUE si no esta cargado. */
    protected int sueloEn(double x, double z) {
        int bx = Mth.floor(x), bz = Mth.floor(z);
        if (!level().hasChunk(bx >> 4, bz >> 4)) return Integer.MIN_VALUE;
        return level().getHeight(Heightmap.Types.MOTION_BLOCKING, bx, bz);
    }

    /** Un circulo nuevo alrededor de un sitio (si {@code aqui}, alrededor de el; si no, de un sitio de cerca de casa). */
    protected void nuevoCirculo(Vec3 junto, boolean aqui) {
        Vec3 c = junto;
        if (!aqui) {
            double a = random.nextDouble() * Math.PI * 2, d = random.nextDouble() * 36;
            c = casa.add(Math.cos(a) * d, 0, Math.sin(a) * d);
        }
        radio = radioNuevo();
        Vec3 aj = ajustarCentro(c, radio);
        c = aj != null ? aj : casa;
        int s = sueloEn(c.x, c.z);
        if (s == Integer.MIN_VALUE) {
            c = casa;
            s = sueloEn(c.x, c.z);
        }
        sentido = random.nextBoolean() ? 1 : -1;
        alto = (s == Integer.MIN_VALUE ? junto.y : s + altoNuevo());
        centro = new Vec3(c.x, alto, c.z);
        angulo = Math.atan2(getZ() - c.z, getX() - c.x);
    }

    /** Hacia un punto: la velocidad deseada (sin pasarse) y la de ahora se acercan con el giro; mira hacia donde va. */
    protected void volarHacia(Vec3 obj, double v, double g) {
        Vec3 d = obj.subtract(position());
        double largo = d.length();
        Vec3 deseo = largo < 1e-4 ? Vec3.ZERO : d.scale(Math.min(v, largo) / largo);
        vel = vel.add(deseo.subtract(vel).scale(g));
        if (horizontalCollision) vel = vel.multiply(0.3, 1, 0.3).add(0, 0.05, 0);
        setDeltaMovement(vel);
        if (vel.horizontalDistanceSqr() > 1e-5) {
            float yaw = (float) (Mth.atan2(vel.z, vel.x) * Mth.RAD_TO_DEG) - 90F;
            setYRot(Mth.approachDegrees(getYRot(), yaw, 10F));
            yBodyRot = getYRot();
            yHeadRot = getYRot();
        }
        setXRot(0F);
    }

    /** En el aire: sigue su circulo, aletea al subir o a ratos y planea el resto. */
    protected void enElAire() {
        setNoGravity(true);
        if (centro == null) nuevoCirculo(position(), true);
        double v = velocidad();
        angulo += sentido * v / Math.max(radio, 4);
        double a = angulo + sentido * 0.4;
        double y = alto + Math.sin(angulo * 2 + onda) * 1.5;
        double ox = centro.x + Math.cos(a) * radio, oz = centro.z + Math.sin(a) * radio;
        int s = sueloEn(ox, oz);
        if (s == Integer.MIN_VALUE) {
            // lo de delante no esta cargado: vuelta a casa
            centro = new Vec3(casa.x, alto, casa.z);
            radio = Math.max(8, radioNuevo() * 0.6);
        } else if (y < s + minimoSobreSuelo()) {
            alto = s + minimoSobreSuelo() + 2;
            y = alto;
        }
        volarHacia(new Vec3(ox, y, oz), v, giro());
        if (choque > 0) choque--;
        else if (horizontalCollision) {
            // contra algo: mas alto y hacia el otro lado
            alto += 4;
            centro = new Vec3(centro.x, alto, centro.z);
            sentido = -sentido;
            choque = 30;
        }
        if (aleteos > 0) aleteos--;
        else if (random.nextInt(110) == 0) aleteos = 16 + random.nextInt(30);
        ponerEstado(vel.y > 0.04 || aleteos > 0 ? VUELA : PLANEA);
        // no se aleja de casa
        if (centro.distanceToSqr(casa.x, centro.y, casa.z) > 56 * 56) nuevoCirculo(casa, true);
        if (--espera <= 0) pensarEnVuelo();
    }

    /** Busca donde posarse a menos de {@code r}: el sitio que mas vale (de unos cuantos al azar). */
    protected boolean buscarPosadero(int r) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        BlockPos mejor = null;
        double mejorV = Double.NEGATIVE_INFINITY, mejorY = 0;
        for (int i = 0, n = muestrasPosadero(); i < n; i++) {
            int x = Mth.floor(getX()) + random.nextInt(2 * r + 1) - r, z = Mth.floor(getZ()) + random.nextInt(2 * r + 1) - r;
            int y = sueloEn(x, z);
            if (y == Integer.MIN_VALUE) continue;
            p.set(x, y - 1, z);
            BlockState st = level().getBlockState(p);
            FluidState fl = st.getFluidState();
            boolean agua = fl.is(FluidTags.WATER) && fl.isSource();
            double encima;
            if (agua) encima = y - 1 + fl.getHeight(level(), p) - 0.12;
            else {
                if (st.is(BlockTags.LEAVES) || !fl.isEmpty()) continue;
                var forma = st.getCollisionShape(level(), p);
                if (forma.isEmpty()) continue;
                encima = y - 1 + forma.max(net.minecraft.core.Direction.Axis.Y);
            }
            // sitio para ella encima
            p.set(x, Mth.floor(encima + 0.01), z);
            if (!level().getBlockState(p).getCollisionShape(level(), p).isEmpty()) continue;
            p.set(x, Mth.floor(encima + 1.01), z);
            if (!level().getBlockState(p).getCollisionShape(level(), p).isEmpty()) continue;
            if (!Fauna.enLaRegion(level(), p)) continue;
            double v = valorPosadero(new BlockPos(x, y - 1, z), st, y, agua);
            if (Double.isNaN(v)) continue;
            if (v > mejorV) {
                mejorV = v;
                mejor = new BlockPos(x, y - 1, z);
                mejorY = encima;
            }
        }
        if (mejor == null) return false;
        posadero = mejor;
        posaderoY = mejorY;
        espera = 400;
        return true;
    }

    /** Baja a posarse: primero a un punto por encima y despues encima del sitio, cada vez mas despacio, aleteando al final. */
    protected void bajar() {
        Vec3 obj = new Vec3(posadero.getX() + 0.5, posaderoY, posadero.getZ() + 0.5);
        double dist = obj.distanceTo(position());
        Vec3 meta = dist > 5 ? obj.add(0, Math.min(dist * 0.3, 7), 0) : obj;
        volarHacia(meta, Mth.clamp(dist * 0.09, 0.05, velocidad()), dist < 6 ? 0.25 : giro() * 1.6);
        ponerEstado(dist < 9 || vel.y > 0.03 ? VUELA : PLANEA);
        if (dist < 0.45) posarse();
        else if (--espera < 0 || (horizontalCollision && dist < 3)) {
            posadero = null;
            espera = 60;
        }
    }

    protected void posarse() {
        boolean agua = level().getFluidState(posadero).is(FluidTags.WATER);
        setPos(posadero.getX() + 0.5, posaderoY, posadero.getZ() + 0.5);
        vel = Vec3.ZERO;
        setDeltaMovement(Vec3.ZERO);
        ponerEstado(agua ? NADA : POSADA);
        setNoGravity(agua);
        espera = tiempoPosada();
        posadero = null;
    }

    /** Se va volando (lejos de {@code de}, si lo hay): da un salto, aletea y hace un circulo nuevo un poco mas alla. */
    public void despegar(Entity de) {
        Vec3 p = position();
        Vec3 lejos;
        if (de != null && de.position().distanceToSqr(p) > 1e-4) lejos = p.subtract(de.position()).multiply(1, 0, 1).normalize();
        else {
            double a = random.nextDouble() * Math.PI * 2;
            lejos = new Vec3(Math.cos(a), 0, Math.sin(a));
        }
        setNoGravity(true);
        ponerEstado(VUELA);
        getNavigation().stop();
        posadero = null;
        vel = new Vec3(lejos.x * 0.18, 0.36, lejos.z * 0.18);
        setDeltaMovement(vel);
        aleteos = 30;
        nuevoCirculo(p.add(lejos.scale(radioNuevo() + 6)), true);
        alto = Math.max(alto, p.y + 6);
        centro = new Vec3(centro.x, alto, centro.z);
        espera = 200 + random.nextInt(400);
        playSound(Fauna.ALETEO.get(), 0.7F, 0.9F + random.nextFloat() * 0.25F);
    }

    /** Posada en algo firme: anda un poco a veces; se va si se asusta, si cae o cuando se cansa. */
    protected void enTierra() {
        setNoGravity(false);
        vel = Vec3.ZERO;
        Entity s = tickCount % 5 == 0 ? susto() : null;
        if (s != null) {
            despegar(s);
            return;
        }
        if (fallDistance > 1.5F || isInWater() && !onGround()) {
            despegar(null);
            return;
        }
        if (onGround() && getNavigation().isDone() && random.nextInt(260) == 0) {
            double x = getX() + random.nextInt(7) - 3, z = getZ() + random.nextInt(7) - 3;
            getNavigation().moveTo(x, getY(), z, 0.8);
        }
        if (--espera <= 0) despegar(null);
    }

    /** Flotando en el agua: sube y baja con las olas, se deja llevar un poco y se va si se asusta o se cansa. */
    protected void enElAgua() {
        setNoGravity(true);
        BlockPos b = BlockPos.containing(getX(), getY() + 0.5, getZ());
        double sup = Double.NaN;
        for (int dy = 1; dy >= -2; dy--) {
            BlockPos q = b.offset(0, dy, 0);
            FluidState fl = level().getFluidState(q);
            if (fl.is(FluidTags.WATER)) {
                sup = q.getY() + fl.getHeight(level(), q);
                break;
            }
        }
        Entity s = tickCount % 5 == 0 ? susto() : null;
        if (Double.isNaN(sup) || s != null || --espera <= 0) {
            despegar(s);
            return;
        }
        double y = sup - 0.12 + 0.04 * Math.sin(tickCount * 0.11 + onda);
        vel = new Vec3(vel.x * 0.92 + (random.nextDouble() - 0.5) * 0.003, 0, vel.z * 0.92 + (random.nextDouble() - 0.5) * 0.003);
        setDeltaMovement(vel.x, (y - getY()) * 0.3, vel.z);
    }

    // ------------------------------------------------------------------ el dano

    @Override
    public boolean hurt(DamageSource fuente, float cuanto) {
        boolean r = super.hurt(fuente, cuanto);
        if (r && !level().isClientSide && isAlive()) alHerir(fuente.getEntity());
        return r;
    }

    /** Al hacerle dano: se va volando. */
    protected void alHerir(Entity quien) {
        despegar(quien);
    }

    @Override
    public void die(DamageSource fuente) {
        setNoGravity(false);
        super.die(fuente);
    }

    /** Hasta donde se dibuja (con la distancia de las entidades de las opciones): las aves se ven de lejos, en el cielo. */
    protected abstract double distanciaDibujo();

    @Override
    public boolean shouldRenderAtSqrDistance(double d2) {
        double r = distanciaDibujo() * getViewScale();
        return d2 < r * r;
    }

    @Override
    public boolean isPushable() {
        return !volando();
    }

    @Override
    protected void pushEntities() {
        if (!volando()) super.pushEntities();
    }
}
