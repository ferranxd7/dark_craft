package net.irisshaders.iris.velo;

/*
 * Velo, el motor de shaders de Dark Craft. Fichero nuevo de Velo (29-11-2026), no de Oculus ni de Iris; como el resto de
 * Velo, con la licencia GNU LGPL-3.0 (ver LICENSE y LEEME.md en la carpeta velo/ del repositorio de Dark Craft).
 */

/**
 * Lo que el juego le cuenta a los shaders de cada fotograma, ademas de lo que ya les da Iris (las uniforms {@code velo_*},
 * ver {@link VeloUniforms}). Lo rellena Dark Craft desde el cliente por reflexion (asi Dark Craft no depende de Velo para
 * compilar, y Velo funciona igual sin Dark Craft: todo a 0 y {@link #activo} a false); los shaders lo leen si estan en Velo
 * ({@code #ifdef VELO}).
 */
public final class Velo {
	private Velo() {}

	/** La version de lo que se pasa (si cambia lo que significa cada numero, sube). */
	public static final int VERSION = 3;

	/**
	 * Los pesos de los estilos de cielo alrededor de la camara (de 0 a 1; suman 1), mezclados a unos 200 bloques y cambiando
	 * despacio. Los pone Dark Craft; que estilo es cada uno lo dice el shader (Luz Aurea: 0 tormenta violeta con luz dorada,
	 * 1 aureo, 2 carmesi, 3 noche azul, 4 anochecer violeta, 5 humo rojo, 6 verde turbio, 7 el mar).
	 */
	public static final float[] CIELO = new float[8];

	/**
	 * Lo demas (24 numeros, de 4 en 4: {@code velo_datos_a} a {@code velo_datos_f}; hasta la version 1, 16): lo que significa
	 * cada uno lo deciden Dark Craft y su shader (ver {@code LEEME.md} de Luz Aurea).
	 */
	public static final float[] DATOS = new float[24];

	/**
	 * La hora del cielo de cada estilo (como {@code ClientLevel#getTimeOfDay}: 0 mediodia, 0,25 puesta del sol, 0,5
	 * medianoche), o NaN si ese estilo sigue el reloj del mundo. El sol, la luna y las sombras van de la hora del reloj
	 * hacia la de cada estilo con su peso ({@link #CIELO}): asi una region puede tener el anochecer o la noche siempre,
	 * con su luz y sus sombras de verdad, y al ir de una region a otra el sol se mueve poco a poco. Lo que no es el cielo
	 * (la luz de los bloques, los monstruos, el reloj) sigue con la hora del mundo. Lo pone Dark Craft.
	 */
	public static final float[] HORA = new float[8];

	static {
		java.util.Arrays.fill(HORA, Float.NaN);
	}

	/**
	 * (version 3, 3-12-2026) El estilo de cielo de alrededor ya mezclado (48 numeros, de 4 en 4: {@code velo_estilo_0} a
	 * {@code velo_estilo_11}): cada region de Dark Craft tiene el suyo y Dark Craft los mezcla con sus pesos; lo que significa
	 * cada numero lo dicen Dark Craft y su shader (ver {@code LEEME.md} de Luz Aurea). Todo 0 si no lo escribe nadie.
	 */
	public static final float[] ESTILO = new float[48];

	/**
	 * (version 3) La hora del cielo de alrededor ya mezclada (como {@link #HORA}; NaN: la del reloj) y cuanto pesa (0 a 1): si
	 * Dark Craft la pone, va en lugar de la de cada estilo ({@link #HORA}).
	 */
	public static volatile float HORA_FIJA = Float.NaN, PESO_HORA = 0;

	/** Si Dark Craft ha escrito algo (los shaders lo ven como {@code velo_activo}). */
	public static volatile boolean activo;

	/**
	 * El angulo del cielo que ven los shaders: el del reloj ({@code real}, de 0 a 1) llevado hacia la hora de cada estilo
	 * por el camino mas corto, con su peso. Sin Dark Craft (o sin horas), el del reloj.
	 */
	public static float anguloCielo(float real) {
		if (!activo) return real;
		float hf = HORA_FIJA, pf = PESO_HORA;
		if (!Float.isNaN(hf) && pf > 0) {
			// (version 3) la hora ya mezclada: por el camino mas corto, con su peso
			float d = hf - real;
			d -= Math.round(d);
			float a = real + d * Math.min(pf, 1);
			return a - (float) Math.floor(a);
		}
		float a = real;
		for (int i = 0; i < HORA.length; i++) {
			float h = HORA[i], w = CIELO[i];
			if (Float.isNaN(h) || !(w > 0)) continue;
			float d = h - real;
			d -= Math.round(d);
			a += d * Math.min(w, 1);
		}
		return a - (float) Math.floor(a);
	}
}
