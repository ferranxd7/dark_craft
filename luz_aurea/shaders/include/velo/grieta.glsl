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

// La Herida del Paramo Carmesi (30-11-2026, parte 10j): otra grieta, de decoracion, mas estrecha (unos 70) y menos honda
// (hasta unos 220 bajo su borde: la bruma de 70 a 240). Su eje, como el de la de Nevermar (ProbarTerreno grieta_eje 1).
const int VELO_HERIDA_N = 17;
const vec3 velo_herida_eje[VELO_HERIDA_N] = vec3[](
    vec3(4300.0, 1900.0, 174.6),
    vec3(4414.9, 1800.5, 174.7),
    vec3(4526.8, 1703.6, 173.5),
    vec3(4643.0, 1605.7, 174.5),
    vec3(4758.7, 1513.4, 180.0),
    vec3(4882.3, 1424.9, 184.4),
    vec3(5005.6, 1343.0, 184.4),
    vec3(5131.9, 1258.4, 184.4),
    vec3(5251.9, 1171.8, 182.6),
    vec3(5373.5, 1080.7, 183.9),
    vec3(5490.5, 990.1, 184.2),
    vec3(5608.7, 894.5, 182.5),
    vec3(5721.2, 798.4, 178.9),
    vec3(5834.1, 696.6, 173.3),
    vec3(5942.9, 596.2, 170.8),
    vec3(6054.0, 492.5, 169.5),
    vec3(6100.0, 450.0, 169.8)
);

float velo_herida(vec3 pos_world, float dist) {
    if (pos_world.x < 4180.0 || pos_world.x > 6220.0 || pos_world.z < 330.0 || pos_world.z > 2020.0
        || pos_world.y > 200.0) return 0.0;
    float mejor = 1e9;
    float ref = 0.0;
    for (int i = 0; i < VELO_HERIDA_N - 1; i++) {
        vec2 a = velo_herida_eje[i].xy;
        vec2 v = velo_herida_eje[i + 1].xy - a;
        vec2 p = pos_world.xz - a;
        float t = clamp(dot(p, v) / dot(v, v), 0.0, 1.0);
        float d = length(p - v * t);
        if (d < mejor) {
            mejor = d;
            ref = mix(velo_herida_eje[i].z, velo_herida_eje[i + 1].z, t);
        }
    }
    float dentro = 1.0 - smoothstep(70.0, 95.0, mejor);
    float hondo = smoothstep(ref - 70.0, ref - 240.0, pos_world.y);
    float lejos = smoothstep(25.0, 110.0, dist);
    return dentro * hondo * lejos;
}

// La de Nevermar
float velo_grieta_nevermar(vec3 pos_world, float dist) {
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

// Lo que hay de bruma en un punto del mundo que se ve a dist bloques (0 nada, 1 del todo): la de las dos grietas
float velo_grieta(vec3 pos_world, float dist) {
    return max(velo_grieta_nevermar(pos_world, dist), velo_herida(pos_world, dist));
}

#endif
