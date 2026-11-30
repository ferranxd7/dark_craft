#if !defined INCLUDE_VELO_GRIETA
#define INCLUDE_VELO_GRIETA

/*
--------------------------------------------------------------------------------

  Luz Aurea (Dark Craft), a partir de Photon de SixthSurge. Fichero nuevo de Luz
  Aurea (30-11-2026, parte 10g).

  include/velo/grieta.glsl:
  La bruma de la Grieta de Nevermar (en las Cumbres de Nevermar): una grieta de
  unos 100 bloques de ancho que baja hasta casi el fondo del mundo. "Que no se
  vea el fondo": lo que queda hondo dentro de ella (de 150 a 600 bloques por
  debajo de su borde) se pierde en una bruma oscura y azulada; lo de cerca de la
  camara, no (si se baja dentro, las paredes de al lado se siguen viendo).

  El eje sale del juego (mapa/Grieta.java: ProbarTerreno grieta_eje): x, z y la
  altura de su borde mas bajo, cada 150 bloques. Si cambia la grieta, copiarlo.

--------------------------------------------------------------------------------
*/

const int VELO_GRIETA_N = 20;
const vec3 velo_grieta_eje[VELO_GRIETA_N] = vec3[](
    vec3(1000.0, -9300.0, 1366.1),
    vec3(1149.0, -9330.1, 1272.4),
    vec3(1294.2, -9358.5, 1207.3),
    vec3(1444.1, -9384.1, 1148.2),
    vec3(1590.7, -9404.2, 1109.2),
    vec3(1741.7, -9421.6, 1088.5),
    vec3(1889.0, -9435.3, 1132.5),
    vec3(2040.6, -9446.4, 1178.6),
    vec3(2188.4, -9455.1, 1274.8),
    vec3(2340.3, -9460.9, 1442.4),
    vec3(2488.2, -9462.1, 1389.5),
    vec3(2640.2, -9457.4, 1197.0),
    vec3(2787.9, -9448.1, 1108.1),
    vec3(2939.3, -9435.4, 985.6),
    vec3(3086.7, -9421.3, 948.2),
    vec3(3237.5, -9402.2, 962.7),
    vec3(3383.8, -9380.1, 1091.7),
    vec3(3534.1, -9357.2, 1199.4),
    vec3(3680.1, -9333.3, 1174.3),
    vec3(3699.8, -9330.0, 1160.5)
);

// Lo que hay de bruma en un punto del mundo que se ve a dist bloques (0 nada, 1 del todo)
float velo_grieta(vec3 pos_world, float dist) {
    if (pos_world.x < 860.0 || pos_world.x > 3840.0 || pos_world.z < -9610.0 || pos_world.z > -9170.0
        || pos_world.y > 1300.0) return 0.0;
    float mejor = 1e9;
    float ref = 0.0;
    for (int i = 0; i < VELO_GRIETA_N - 1; i++) {
        vec2 a = velo_grieta_eje[i].xy;
        vec2 v = velo_grieta_eje[i + 1].xy - a;
        vec2 p = pos_world.xz - a;
        float t = clamp(dot(p, v) / dot(v, v), 0.0, 1.0);
        float d = length(p - v * t);
        if (d < mejor) {
            mejor = d;
            ref = mix(velo_grieta_eje[i].z, velo_grieta_eje[i + 1].z, t);
        }
    }
    float dentro = 1.0 - smoothstep(100.0, 135.0, mejor);
    float hondo = smoothstep(ref - 150.0, ref - 600.0, pos_world.y);
    float lejos = smoothstep(30.0, 140.0, dist);
    return dentro * hondo * lejos;
}

#endif
