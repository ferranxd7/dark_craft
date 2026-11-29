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
	public static final int VERSION = 1;

	/**
	 * Los pesos de los estilos de cielo alrededor de la camara (de 0 a 1; suman 1), mezclados a unos 200 bloques y cambiando
	 * despacio. Los pone Dark Craft; que estilo es cada uno lo dice el shader (Luz Aurea: 0 tormenta violeta con luz dorada,
	 * 1 aureo, 2 carmesi, 3 noche azul, 4 anochecer violeta, 5 humo rojo, 6 verde turbio, 7 el mar).
	 */
	public static final float[] CIELO = new float[8];

	/**
	 * Lo demas (16 numeros, de 4 en 4: {@code velo_datos_a} a {@code velo_datos_d}): lo que significa cada uno lo deciden
	 * Dark Craft y su shader (ver {@code LEEME.md} de Luz Aurea).
	 */
	public static final float[] DATOS = new float[16];

	/** Si Dark Craft ha escrito algo (los shaders lo ven como {@code velo_activo}). */
	public static volatile boolean activo;
}
