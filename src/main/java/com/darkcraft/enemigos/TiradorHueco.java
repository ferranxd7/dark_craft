package com.darkcraft.enemigos;

import com.darkcraft.combate.Postura;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

import java.util.EnumSet;

/**
 * Los tiradores huecos (parte 13e1; el formulario de los enemigos de la Ciudad Portuaria: "ballesteros y arqueros"): los de la
 * guarnicion del castillo que tiran desde lejos, huecos como el soldado (la misma cara seca con los ojos que brillan), con el
 * gambeson acolchado de lino; el ballestero ({@link BallesteroHueco}) con la brigantina, la cofia de malla y el bacinete, y el
 * arquero ({@link ArqueroHueco}) con la capucha verde. Su cuerpo sale de {@code tools/enemigos/tirador.py} (con el esqueleto del
 * soldado: valen sus reacciones, su muerte en ceniza y los criticos que recibe; lo de cada uno son grupos de la malla), sus
 * animaciones de {@code tirador_mov.py} (el ballestero sin prefijo; el arquero, "arco_") y lo dibuja
 * {@code client/enemigos/DibujoHueco} como al soldado.
 *
 * <p>Su pelea ({@link Tirar}): al ver a alguien (mas lejos que el soldado) se pone alerta y busca la distancia de tirar: ni mas
 * cerca de {@link #CERCA} (se aparta, de cara a el) ni mas lejos de {@link #LEJOS} (se acerca en guardia; muy lejos, corre), y
 * entre medias se mueve de lado, apuntandole. Los disparos (la flecha y el virote, armar la ballesta, tensar el arco), en la parte
 * 13e2: hasta entonces no ataca.
 */
public abstract class TiradorHueco extends SoldadoHueco {
    public static final double VIDA = 22.0;
    /** Lo que ve (mas lejos que el soldado: tira desde lejos) y hasta donde le sigue. */
    public static final double VE_T = 22.0, ESCAPA_T = 34.0;
    /** La distancia que busca (de centro a centro): se aparta si esta mas cerca de CERCA; se acerca si mas lejos de LEJOS y
     * corre si mas lejos de CORRE. */
    public static final double CERCA = 7.0, LEJOS = 16.0, CORRE = 24.0;
    public static final int RUNAS_T = 30, RUNAS_T_MAS = 14;

    protected TiradorHueco(EntityType<? extends TiradorHueco> t, Level l) {
        super(t, l);
    }

    public static AttributeSupplier.Builder atributos(double armadura) {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, VIDA).add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 4.0).add(Attributes.FOLLOW_RANGE, 40.0).add(Attributes.ARMOR, armadura)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.05);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new Tirar());
        goalSelector.addGoal(5, new Ronda());
        goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 8F));
        goalSelector.addGoal(7, new RandomLookAroundGoal(this));
    }

    @Override
    public String cuerpo() {
        return "tirador_hueco";
    }

    /** Sus disparos, en la parte 13e2. */
    @Override
    protected boolean ataca() {
        return false;
    }

    @Override
    protected int elegirVariante() {
        return 0;
    }

    @Override
    protected int runas() {
        return RUNAS_T + random.nextInt(RUNAS_T_MAS + 1);
    }

    /** De momento no suelta su arma (el jugador aun no las puede usar). */
    @Override
    protected void dropCustomDeathLoot(DamageSource fuente, int saqueo, boolean jugador) {
    }

    /** Los pasos: el del suelo, flojo (el gambeson no suena). */
    @Override
    protected void playStepSound(BlockPos sitio, BlockState estado) {
        var s = estado.getSoundType(level(), sitio, this);
        playSound(s.getStepSound(), s.getVolume() * 0.15F, s.getPitch());
    }

    /** Para la prueba: la distancia que tenia con su enemigo la ultima vez (de centro a centro). */
    public double distanciaEnemigo = -1;

    /**
     * La pelea de los tiradores: al ver a alguien (o avisado por otro), alerta y a buscar su distancia: lejos, se acerca (en
     * guardia; muy lejos, corriendo); demasiado cerca, se aparta (de cara a el); entre medias, de lado, apuntandole (cambia de lado
     * de vez en cuando). Siempre vuelto hacia el.
     */
    final class Tirar extends Goal {
        private LivingEntity obj;
        private int sinVerle, rodeo, recalcular;
        private float lado = 1F;
        private double velocidad;

        Tirar() {
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            LivingEntity a = tomarAviso();
            if (valido(a) && distanceToSqr(a) < ESCAPA_T * ESCAPA_T) {
                obj = a;
                return true;
            }
            Player p = level().getNearestPlayer(TiradorHueco.this, VE_T);
            if (p == null || !loVe(p, VE_T)) return false;
            obj = p;
            return true;
        }

        @Override
        public boolean canContinueToUse() {
            return obj != null && valido(obj) && distanceToSqr(obj) < ESCAPA_T * ESCAPA_T && sinVerle < 160;
        }

        @Override
        public void start() {
            sinVerle = 0;
            rodeo = 0;
            velocidad = 0;
            setTarget(obj);
            alertar(obj);
        }

        @Override
        public void stop() {
            obj = null;
            setTarget(null);
            calmar();
            getNavigation().stop();
            distanciaEnemigo = -1;
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        private void ir(double v) {
            if (velocidad != v || recalcular-- <= 0 || getNavigation().isDone()) {
                getNavigation().moveTo(obj, v);
                velocidad = v;
                recalcular = 10;
            }
        }

        private void parar() {
            if (velocidad != 0) {
                getNavigation().stop();
                velocidad = 0;
            }
        }

        @Override
        public void tick() {
            if (obj == null) return;
            sinVerle = hasLineOfSight(obj) ? 0 : sinVerle + 1;
            getLookControl().setLookAt(obj, 30F, 30F);
            double d = distanciaA(obj);
            distanciaEnemigo = d;
            if (ocupado() || Postura.aturdido(TiradorHueco.this)) {
                velocidad = 0;
                return;
            }
            setYRot(Mth.approachDegrees(getYRot(), yawHacia(obj), 15F));
            yBodyRot = getYRot();
            yawAccion(getYRot());
            // muy lejos o sin verle: corre (o se acerca en guardia) hasta tenerle a tiro y a la vista
            if (d > CORRE) {
                ir(velCorrer());
                return;
            }
            if (d > LEJOS || sinVerle > 20) {
                ir(velGuardia());
                return;
            }
            parar();
            // a su distancia: de lado (y cambia de lado de vez en cuando, o si topa con algo: otro, una pared); demasiado cerca, se
            // aparta de cara a el (en la build 194, en fila con otros, se quedaba quieto topando con el de al lado)
            if (horizontalCollision && rodeo > 0 && rodeo < 90) {
                lado = -lado;
                rodeo = 40 + random.nextInt(40);
            }
            if (rodeo <= 0) {
                rodeo = 40 + random.nextInt(60);
                lado = random.nextBoolean() ? 1F : -1F;
            }
            rodeo--;
            float adelante = d < CERCA ? -0.45F : d > LEJOS - 2.0 ? 0.25F : 0F;
            float deLado = d < CERCA ? lado * 0.15F : lado * 0.28F;
            getMoveControl().strafe(adelante, deLado);
        }
    }
}
