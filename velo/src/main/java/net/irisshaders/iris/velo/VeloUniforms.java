package net.irisshaders.iris.velo;

/*
 * Velo, el motor de shaders de Dark Craft. Fichero nuevo de Velo (29-11-2026), no de Oculus ni de Iris; como el resto de
 * Velo, con la licencia GNU LGPL-3.0 (ver LICENSE y LEEME.md en la carpeta velo/ del repositorio de Dark Craft).
 */

import net.irisshaders.iris.gl.uniform.UniformHolder;
import net.irisshaders.iris.gl.uniform.UniformUpdateFrequency;
import org.joml.Vector4f;

/**
 * Las uniforms propias de Velo (las lee cualquier shader que las declare; las demas packs no se enteran): {@code velo_activo}
 * (1 si Dark Craft esta pasando datos), {@code velo_cielo_a} y {@code velo_cielo_b} (los pesos de los ocho estilos de cielo,
 * {@link Velo#CIELO}), {@code velo_datos_a} a {@code velo_datos_f} ({@link Velo#DATOS}) y, desde la version 3,
 * {@code velo_estilo_0} a {@code velo_estilo_11} (el estilo de cielo ya mezclado, {@link Velo#ESTILO}).
 */
public final class VeloUniforms {
	private VeloUniforms() {}

	public static void add(UniformHolder uniforms) {
		uniforms.uniform1i(UniformUpdateFrequency.PER_FRAME, "velo_activo", () -> Velo.activo ? 1 : 0);
		uniforms.uniform4f(UniformUpdateFrequency.PER_FRAME, "velo_cielo_a", () -> cuatro(Velo.CIELO, 0));
		uniforms.uniform4f(UniformUpdateFrequency.PER_FRAME, "velo_cielo_b", () -> cuatro(Velo.CIELO, 4));
		uniforms.uniform4f(UniformUpdateFrequency.PER_FRAME, "velo_datos_a", () -> cuatro(Velo.DATOS, 0));
		uniforms.uniform4f(UniformUpdateFrequency.PER_FRAME, "velo_datos_b", () -> cuatro(Velo.DATOS, 4));
		uniforms.uniform4f(UniformUpdateFrequency.PER_FRAME, "velo_datos_c", () -> cuatro(Velo.DATOS, 8));
		uniforms.uniform4f(UniformUpdateFrequency.PER_FRAME, "velo_datos_d", () -> cuatro(Velo.DATOS, 12));
		// (30-11-2026, parte 10h de Dark Craft: dos mas)
		uniforms.uniform4f(UniformUpdateFrequency.PER_FRAME, "velo_datos_e", () -> cuatro(Velo.DATOS, 16));
		uniforms.uniform4f(UniformUpdateFrequency.PER_FRAME, "velo_datos_f", () -> cuatro(Velo.DATOS, 20));
		// (3-12-2026, parte 12f de Dark Craft, version 3: el estilo de cielo ya mezclado, doce mas)
		for (int i = 0; i < 12; i++) {
			final int k = 4 * i;
			uniforms.uniform4f(UniformUpdateFrequency.PER_FRAME, "velo_estilo_" + i, () -> cuatro(Velo.ESTILO, k));
		}
	}

	private static Vector4f cuatro(float[] a, int i) {
		return new Vector4f(a[i], a[i + 1], a[i + 2], a[i + 3]);
	}
}
