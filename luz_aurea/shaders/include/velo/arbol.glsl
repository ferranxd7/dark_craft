#if !defined INCLUDE_VELO_ARBOL
#define INCLUDE_VELO_ARBOL

/*
--------------------------------------------------------------------------------

  Luz Aurea (Dark Craft), a partir de Photon de SixthSurge. Fichero nuevo de Luz
  Aurea (29-11-2026).

  include/velo/arbol.glsl:
  El arbol aureo de las Tierras Veladas visto desde cualquier sitio del mapa
  (como el Arbol Hacia de Elden Ring):
  - su silueta en el cielo cuando queda mas lejos de lo que se dibuja (la misma
    que pinta Dark Craft sin shaders: image/velo/arbol_lejos.png),
  - su resplandor dorado alrededor de la copa y los rayos que salen de ella por
    el cielo (draw_sky, en deferred4),
  - y los rayos de luz que pasan entre lo que tapa el arbol (montes, bosques,
    casas: velo_rayos_arbol, en composite1).
  Solo con Velo en las Tierras Veladas (velo_cuanto() > 0); si no, nada.

  Lo que mide el arbol sale de Dark Craft (DatosContinente.ARBOL_X / ARBOL_Z y
  Cielo.java: la silueta va de x - 860 a x + 860 y de 489 a 2028 de alto; la
  copa, a unos 1700).

--------------------------------------------------------------------------------
*/

#include "/include/velo/cielos.glsl"
#include "/include/utility/random.glsl"

const vec3 velo_arbol_pie = vec3(600.5, 0.0, -1799.5);
const float velo_arbol_medio_ancho = 860.0;
const float velo_arbol_abajo = 489.0;
const float velo_arbol_arriba = 2028.0;
const float velo_arbol_copa = 1700.0;
const float velo_arbol_radio_copa = 900.0;
const vec3 velo_arbol_oro = vec3(1.00, 0.74, 0.30); // sRGB

// Donde esta la copa respecto de la camara (en el espacio de la escena)
vec3 velo_arbol_copa_escena(vec3 camara) {
    return vec3(velo_arbol_pie.x, velo_arbol_copa, velo_arbol_pie.z) - camara;
}

// Lo que se apaga la luz del arbol con la distancia: de lejos menos, pero se ve desde todo el mapa
float velo_arbol_lejos(float d) {
    return mix(1.0, 0.45, smoothstep(2500.0, 16000.0, d));
}

// Cuanta luz da el arbol (en la escala del cielo de ahora: la luz del cielo del sitio, mas de noche, asi se ve igual con
// la exposicion automatica): ambiente = el ambient_color de Photon (2 pi por la luz del cielo, mas o menos)
float velo_arbol_fuerza(vec3 ambiente, float dia) {
    float cielo = dot(ambiente, luminance_weights_rec2020) / 7.1;
    return cielo * mix(3.4, 1.4, dia) * velo_cuanto();
}

// El resplandor de la copa: x = el angulo a su centro partido por su radio aparente
float velo_arbol_halo(float x) {
    return 0.55 * exp(-0.7 * x * x) + 0.22 * exp(-0.9 * x) + 0.05 * exp(-0.18 * x);
}

#if defined PROGRAM_DEFERRED4
/*
 * El arbol en el cielo (para los pixeles de cielo de deferred4): la silueta, el
 * resplandor y los rayos. cielo = el color del cielo ya hecho (con las nubes).
 * vista = hasta donde se dibuja el mundo (bloques). nubes_t = la transparencia
 * de las nubes en esa direccion y nubes_d su distancia.
 */
uniform sampler2D velo_arbol; // customTexture.velo_arbol (shaders.properties)

vec3 velo_arbol_en_cielo(
    vec3 cielo,
    vec3 ray_dir,
    vec3 camara,
    float vista,
    float nubes_t,
    float nubes_d,
    vec3 ambiente,
    vec3 luz,
    float dia,
    float tiempo
) {
    if (velo_cuanto() < 0.001) return cielo;

    vec3 copa = velo_arbol_copa_escena(camara);
    float d_copa = length(copa);
    vec2 d2 = velo_arbol_pie.xz - camara.xz;
    float d = length(d2);
    if (d < 1.0) return cielo;

    float fuerza = velo_arbol_fuerza(ambiente, dia) * velo_arbol_lejos(d);
    vec3 oro = from_srgb(velo_arbol_oro);

    // 1) la silueta, cuando el arbol de verdad no se dibuja (mas lejos que la vista)
    float entra = clamp01((d - vista * 0.75) / max(vista * 0.2, 1.0));
    vec2 n = d2 / d;
    float den = dot(ray_dir.xz, n);
    if (entra > 0.0 && den > 1e-3) {
        float t = d / den;
        vec3 p = camara + ray_dir * t;
        vec2 r = vec2(-n.y, n.x);
        float u = dot(p.xz - velo_arbol_pie.xz, r) / (2.0 * velo_arbol_medio_ancho) + 0.5;
        float v = (velo_arbol_arriba - p.y) / (velo_arbol_arriba - velo_arbol_abajo);
        if (u > 0.0 && u < 1.0 && v > 0.0 && v < 1.0) {
            vec4 tex = texture(velo_arbol, vec2(u, v));
            if (tex.a > 0.004) {
                vec3 albedo = from_srgb(tex.rgb);
                // la luz del sitio (cielo y sol) y el oro de la copa, que reluce mas cuanto mas arriba
                float relu = smoothstep(0.75, 0.15, v);
                vec3 color = albedo * (ambiente * 0.32 + luz * 0.18)
                    + albedo * oro * fuerza * (0.35 + 0.9 * relu);
                // la bruma de la distancia: de lejos se funde con el cielo
                float bruma = clamp01(1.0 - exp(-max(d - 1500.0, 0.0) / 11000.0)) * 0.72;
                color = mix(color, cielo, bruma);
                // las nubes que queden delante
                float alfa = tex.a * entra * mix(1.0, nubes_t, step(nubes_d, t));
                cielo = mix(cielo, color, alfa);
            }
        }
    }

    // 2) el resplandor dorado alrededor de la copa
    vec3 hacia = copa / d_copa;
    float coseno = dot(ray_dir, hacia);
    float radio = atan(velo_arbol_radio_copa, d_copa);
    float ang = fast_acos(clamp(coseno, -1.0, 1.0));
    float x = ang / max(radio, 1e-3);
    float halo = velo_arbol_halo(x);

    // 3) los rayos que salen de la copa por el cielo: rayas finas alrededor, que giran muy despacio
    vec3 eje_t = normalize(cross(vec3(0.0, 1.0, 0.0), hacia) + vec3(1e-4, 0.0, 0.0));
    vec3 eje_b = cross(hacia, eje_t);
    float phi = atan(dot(ray_dir, eje_b), dot(ray_dir, eje_t));
    float g = phi * 9.0 / 3.14159265 + tiempo * 0.004;
    float rayas = noise_1d(g * 2.0) * 0.6 + noise_1d(g * 5.3 + 31.0) * 0.4;
    rayas = pow(clamp01(rayas * 1.25 - 0.18), 3.0);
    float largo = exp(-0.11 * max(x - 0.8, 0.0)) * smoothstep(0.6, 1.4, x) * step(0.0, coseno);
    float rayos = rayas * largo * 0.42;

    // las nubes de delante lo tapan un poco
    float tapa = mix(1.0, nubes_t, 0.5);
    cielo += oro * fuerza * (halo + rayos) * tapa;
    return cielo;
}
#endif

/*
 * Los rayos de luz del arbol que pasan entre lo que tiene delante (para
 * composite1): se marcha por la pantalla desde el pixel hacia donde esta la
 * copa y se cuenta cuanto de lo que hay por el camino es el arbol o el cielo de
 * detras (lo que esta mas lejos que el arbol) y cuanto lo tapa (lo que esta mas
 * cerca). Devuelve la luz que se suma.
 *  copa_uv: donde cae la copa en la pantalla (si esta detras de la camara, nada)
 *  radio_uv: el radio aparente de la copa en la pantalla (en uv, a lo alto)
 *  distancia_de(uv): la distancia a lo que se ve en ese sitio (1e6 el cielo)
 */
#define VELO_RAYOS_PASOS 24

#endif // INCLUDE_VELO_ARBOL
