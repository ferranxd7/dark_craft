/*
--------------------------------------------------------------------------------

  Photon Shader by SixthSurge

  program/c1_blend_layers
  Combine:
   - Solid layer
   - Translucent layer
   - Fog
   - Clouds in front of translucents
   - LoD water
   - Rainbow

--------------------------------------------------------------------------------
*/

#include "/include/global.glsl"

layout(location = 0) out vec3 fragment_color;

/* RENDERTARGETS: 0 */

#ifdef BLOOMY_FOG
layout(location = 1) out float bloomy_fog;

/* RENDERTARGETS: 0,3 */
#endif

in vec2 uv;

flat in vec3 ambient_color;
flat in vec3 light_color;

#ifdef WORLD_OVERWORLD
#include "/include/fog/overworld/parameters.glsl"
flat in OverworldFogParameters fog_params;
#endif

// ------------
//   Uniforms
// ------------

uniform sampler2D noisetex;

uniform sampler2D colortex0; // scene color
uniform sampler2D colortex3; // refraction data
uniform sampler2D colortex4; // sky map
uniform sampler2D colortex5; // scene history
uniform sampler2D colortex6; // volumetric fog scattering
uniform sampler2D colortex7; // volumetric fog transmittance
uniform sampler2D colortex11; // clouds history
uniform sampler2D colortex12; // clouds data
uniform sampler2D colortex13; // rendered translucent layer

#ifdef SHADOW
#ifdef AIR_FOG_COLORED_LIGHT_SHAFTS
uniform sampler2D shadowcolor0;
uniform sampler2D shadowtex0;
#endif
uniform sampler2D shadowtex1;
#endif

#ifdef DISTANT_HORIZONS
uniform sampler2D colortex1; // distant water gbuffer
#endif

#ifdef VOXY
uniform sampler2D colortex16; // distant water gbuffer 0
#endif

uniform sampler2D depthtex0;
uniform sampler2D depthtex1;

uniform mat4 gbufferModelView;
uniform mat4 gbufferModelViewInverse;
uniform mat4 gbufferProjection;
uniform mat4 gbufferProjectionInverse;

uniform mat4 gbufferPreviousModelView;
uniform mat4 gbufferPreviousProjection;

uniform mat4 shadowModelView;
uniform mat4 shadowProjection;

uniform vec3 cameraPosition;
uniform vec3 previousCameraPosition;

uniform float near;
uniform float far;

uniform float frameTimeCounter;
uniform float sunAngle;
uniform float rainStrength;
uniform float wetness;

uniform int worldTime;
uniform int moonPhase;
uniform int frameCounter;

uniform int isEyeInWater;
uniform float eyeAltitude;
uniform float blindness;
uniform float nightVision;
uniform float darknessFactor;

uniform vec3 light_dir;
uniform vec3 sun_dir;
uniform vec3 moon_dir;

uniform vec2 view_res;
uniform vec2 view_pixel_size;
uniform vec2 taa_offset;

uniform float eye_skylight;

uniform float biome_cave;
uniform float biome_may_rain;
uniform float biome_may_snow;

uniform float time_sunrise;
uniform float time_noon;
uniform float time_sunset;
uniform float time_midnight;

// ------------
//   Includes
// ------------

#define SSRT_LOD
#define TEMPORAL_REPROJECTION

#include "/include/fog/simple_fog.glsl"
#if defined WORLD_OVERWORLD
// Luz Aurea: la niebla del mar de lejos y el horizonte mas oscuro sobre el mar
#include "/include/velo/cielos.glsl"
#endif
#include "/include/misc/lightning_flash.glsl"
#include "/include/misc/lod_mod_support.glsl"
#include "/include/misc/material_masks.glsl"
#include "/include/utility/color.glsl"
#include "/include/utility/encoding.glsl"
#include "/include/utility/fast_math.glsl"
#include "/include/utility/space_conversion.glsl"

#ifdef WORLD_OVERWORLD
#include "/include/fog/overworld/analytic.glsl"
#include "/include/sky/clouds/sampling.glsl"

#ifdef LOD_MOD_ACTIVE
uniform sampler2D colortex8;
uniform mat4 shadowModelViewInverse;

#include "/include/lighting/cloud_shadows.glsl"
#endif
#endif

#ifdef LOD_MOD_ACTIVE
#include "/include/misc/distant_water.glsl"
#endif

#if defined WORLD_OVERWORLD && defined VELO
// Luz Aurea: los rayos de luz del arbol aureo que pasan entre lo que lo tapa
#include "/include/utility/dithering.glsl"
#include "/include/velo/arbol.glsl"

// La distancia a lo que se ve en un sitio de la pantalla (1e6 si es cielo)
float velo_distancia_en(vec2 p) {
    ivec2 t = ivec2(clamp(p, vec2(0.0), vec2(0.9999)) * view_res * taau_render_scale);
    float z = texelFetch(depthtex1, t, 0).x;
    if (z < 1.0) return -screen_to_view_space_depth(gbufferProjectionInverse, z);
#ifdef LOD_MOD_ACTIVE
    float zl = texelFetch(lod_depth_tex_solid, t, 0).x;
    if (zl < 1.0) return -screen_to_view_space_depth(lod_projection_matrix_inverse, zl);
#endif
    return 1e6;
}

// La luz de los rayos que llega a este pixel: desde el pixel hacia la copa, cuanto de lo que hay por el camino es el
// arbol o lo de detras (mas lejos que el arbol: da luz) y cuanto lo tapa (mas cerca: hace sombra)
vec3 velo_rayos_arbol(vec2 p_uv) {
    if (velo_cuanto() < 0.001) return vec3(0.0);
    vec3 copa = velo_arbol_copa_escena(cameraPosition);
    float d_copa = length(copa);
    vec4 clip = gbufferProjection * (gbufferModelView * vec4(copa, 1.0));
    if (clip.w <= 1.0) return vec3(0.0);
    vec2 copa_uv = clip.xy / clip.w * 0.5 + 0.5;
    // el radio aparente de la copa (en uv, a lo alto) y el aspecto de la pantalla
    float radio_uv = velo_arbol_radio_copa / clip.w * gbufferProjection[1][1] * 0.5;
    float aspecto = view_res.x / view_res.y;

    // cuanto mira la camara hacia el arbol: con el arbol fuera de la pantalla, se apagan
    vec2 fuera = max(abs(copa_uv - 0.5) - 0.5, 0.0);
    float mira = exp(-3.0 * length(fuera * vec2(aspecto, 1.0)));
    if (mira < 0.01) return vec3(0.0);

    vec2 delta = copa_uv - p_uv;
    float largo = length(delta * vec2(aspecto, 1.0));
    // hasta 0,9 de la pantalla hacia la copa
    float hasta = min(1.0, 0.9 / max(largo, 1e-4));
    vec2 paso = delta * hasta / float(VELO_RAYOS_PASOS);
    float dither = interleaved_gradient_noise(gl_FragCoord.xy, frameCounter);
    float cerca = d_copa * 0.8; // lo que esta mas cerca que esto tapa el arbol

    float luz = 0.0, peso = 1.0, suma_pesos = 0.0;
    vec2 q = p_uv + paso * dither;
    for (int i = 0; i < VELO_RAYOS_PASOS; ++i) {
        float x = length((q - copa_uv) * vec2(aspecto, 1.0)) / max(radio_uv, 1e-4);
        float fuente = velo_arbol_halo(x);
        float libre = step(cerca, velo_distancia_en(q));
        luz += fuente * libre * peso;
        suma_pesos += peso;
        peso *= 0.96;
        q += paso;
    }
    luz /= max(suma_pesos, 1e-4);

    float dia = smoothstep(-0.10, 0.22, sun_dir.y);
    // de cerca (bajo la copa) la copa lo llena todo: mas flojos
    float fuerza = velo_arbol_fuerza(ambient_color, dia) * velo_arbol_lejos(length(copa.xz)) * mira
        * mix(0.35, 1.0, smoothstep(700.0, 2600.0, length(copa.xz)));
    return from_srgb(velo_arbol_oro) * luz * fuerza * 0.9;
}
#endif

vec3 blend_layers_with_fog(
    vec3 background_color,
    vec4 translucent_color,
    vec3 front_position_world,
    vec3 back_position_world,
    bool is_translucent,
    bool is_sky,
    bool front_is_hand,
    bool back_is_hand
) {
    if (back_is_hand) {
        return background_color * (1.0 - translucent_color.a)
            + translucent_color.rgb;
    }

    // Apply analytic fog behind translucents

#if defined WORLD_OVERWORLD
    if (is_translucent) {
        mat2x3 analytic_fog = air_fog_analytic(
            front_position_world,
            back_position_world,
            is_sky,
            eye_skylight,
            1.0
        );

        background_color = background_color * analytic_fog[1] + analytic_fog[0];
    }
#endif

    return background_color * (1.0 - translucent_color.a)
        + translucent_color.rgb;
}

// https://iquilezles.org/www/articles/texture/texture.htm
vec4 smooth_filter(sampler2D sampler, vec2 coord) {
    vec2 res = vec2(textureSize(sampler, 0));

    coord = coord * res + 0.5;

    vec2 i, f = modf(coord, i);
    f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    coord = i + f;

    coord = (coord - 0.5) / res;
    return texture(sampler, coord);
}

void main() {
    ivec2 texel = ivec2(gl_FragCoord.xy);

    // Sample textures

    float front_depth = texelFetch(depthtex0, texel, 0).x;
    float back_depth = texelFetch(depthtex1, texel, 0).x;

    vec4 refraction_data = texelFetch(colortex3, texel, 0);
    vec4 translucent_color = texelFetch(colortex13, texel, 0);

#if defined VL || defined LPV_VL
    vec3 fog_transmittance = smooth_filter(colortex6, uv).rgb;
    vec3 fog_scattering = smooth_filter(colortex7, uv).rgb;
#endif

    // LoD mod support

#ifdef LOD_MOD_ACTIVE
    float front_depth_lod = texelFetch(lod_depth_tex, texel, 0).x;
    float back_depth_lod = texelFetch(lod_depth_tex_solid, texel, 0).x;

    bool front_is_lod_terrain = is_lod_terrain(front_depth, front_depth_lod);
    bool back_is_lod_terrain = is_lod_terrain(back_depth, back_depth_lod);

    bool is_translucent_lod = front_depth_lod != back_depth_lod;
#else
#define front_depth_lod front_depth
#define back_depth_lod back_depth
#define front_is_lod_terrain false
#define back_is_lod_terrain false
#define is_translucent_lod false
#endif

    bool is_translucent = front_depth != back_depth;
    bool is_sky = back_depth == 1.0 && back_depth_lod == 1.0;

    // Space conversions

    bool front_is_hand;
    bool back_is_hand;
    fix_hand_depth(front_depth, front_is_hand);
    fix_hand_depth(back_depth, back_is_hand);

    vec3 front_position_screen
        = vec3(uv, front_is_lod_terrain ? front_depth_lod : front_depth);
    vec3 front_position_view = screen_to_view_space(
        front_position_screen,
        true,
        front_is_lod_terrain
    );
    vec3 front_position_scene = view_to_scene_space(front_position_view);
    vec3 front_position_world = front_position_scene + cameraPosition;

    vec3 back_position_screen
        = vec3(uv, back_is_lod_terrain ? back_depth_lod : back_depth);
    vec3 back_position_view
        = screen_to_view_space(back_position_screen, true, back_is_lod_terrain);
    vec3 back_position_world
        = view_to_scene_space(back_position_view) + cameraPosition;

    vec3 direction_world;
    float view_distance;
    length_normalize(
        front_position_scene - gbufferModelViewInverse[3].xyz,
        direction_world,
        view_distance
    );

    // Refraction

    vec2 refracted_uv = uv;
    float layer_dist = abs(view_distance - length(back_position_view));

#if REFRACTION != REFRACTION_OFF
    if (is_translucent && refraction_data != vec4(0.0)) {
        vec2 normal_tangent = vec2(
            unsplit_2x8(refraction_data.xy) * 2.0 - 1.0,
            unsplit_2x8(refraction_data.zw) * 2.0 - 1.0
        );

        refracted_uv = uv
            + normal_tangent.xy * rcp(max(view_distance, 1.0))
                * min(layer_dist, 8.0) * (0.1 * REFRACTION_INTENSITY);

        // Make sure the refracted fragment is behind the fragment position
        float depth_refracted = texture(depthtex1, refracted_uv).x;
        refracted_uv
            = mix(refracted_uv, uv, float(depth_refracted < front_depth));
    }
#endif

    fragment_color = texture(colortex0, refracted_uv * taau_render_scale).rgb;
    vec3 original_color = fragment_color;

    // Draw LoD water

#if defined LOD_MOD_ACTIVE
    if (front_depth_lod != back_depth_lod) {
        // if there is a layer of LoD water behind the translucent layer, these
        // will store the position of that layer
        vec3 lod_position_screen = front_position_screen;
        vec3 lod_position_view = front_position_view;
        vec3 lod_position_world = front_position_world;

        // detect whether translucent LoD terrain may be behind the translucent
        // layer
        float z_mc
            = screen_to_view_space_depth(gbufferProjectionInverse, front_depth);
        float z_lod = screen_to_view_space_depth(
            lod_projection_matrix_inverse,
            front_depth_lod
        );

        const float error_margin = 1.0;
        bool lod_behind_translucent
            = z_lod > z_mc + error_margin && back_depth == 1.0;

        if (front_is_lod_terrain || lod_behind_translucent) {
            if (lod_behind_translucent) {
                lod_position_screen = vec3(uv, front_depth_lod);
                lod_position_view = screen_to_view_space(
                    lod_projection_matrix_inverse,
                    lod_position_screen,
                    true
                );
                lod_position_world
                    = view_to_scene_space(lod_position_view) + cameraPosition;
            }

            // Unpack gbuffer data

#ifdef VOXY
            vec4 gbuffer_data = texelFetch(colortex16, texel, 0);
            bool is_water = min_of(gbuffer_data) > eps;
#else
            vec4 gbuffer_data = texelFetch(colortex1, texel, 0);
#endif

            mat4x2 data = mat4x2(
                unpack_unorm_2x8(gbuffer_data.x),
                unpack_unorm_2x8(gbuffer_data.y),
                unpack_unorm_2x8(gbuffer_data.z),
                unpack_unorm_2x8(gbuffer_data.w)
            );

            vec3 tint = vec3(data[0], data[1].x);
            vec3 flat_normal = decode_unit_vector(data[2]);
            vec2 light_levels = data[3];

#ifdef DISTANT_HORIZONS
            uint material_mask = uint(255.0 * data[1].y);
            bool is_water = material_mask == MATERIAL_WATER;
#else
            float water_alpha = data[1].y;
#endif

            if (is_water) { // Water
                vec4 water_color = draw_distant_water(
                    lod_position_screen,
                    lod_position_view,
                    lod_position_world,
                    direction_world,
                    flat_normal,
                    tint,
                    light_levels,
                    length_knowing_direction(
                        cameraPosition - lod_position_world,
                        direction_world
                    ),
                    length_knowing_direction(
                        lod_position_world - back_position_world,
                        direction_world
                    )
                );

#ifdef VOXY
                // Account for darkening by alpha of water surface
                // water_color *= 8.0;
#endif

                fragment_color
                    = fragment_color * (1.0 - water_color.a) + water_color.rgb;
            }

            back_position_world = lod_behind_translucent
                ? lod_position_world
                : back_position_world;
        }
    }
#endif

    // Blend layers

    fragment_color = blend_layers_with_fog(
        fragment_color,
        translucent_color,
        front_position_world,
        back_position_world,
        is_translucent,
        is_sky,
        front_is_hand,
        back_is_hand
    );

    // Border fog

#ifdef BORDER_FOG
    fragment_color = mix(
        original_color,
        fragment_color,
        border_fog(front_position_scene, direction_world)
#if defined WORLD_OVERWORLD
            // Luz Aurea: la niebla del mar de lejos (el agua se pierde en lo de detras, ya con su niebla)
            * velo_niebla_mar_lejos(front_position_scene, front_position_world.y)
#endif
    );
#endif

    // Blend clouds in front of translucents

#if defined WORLD_OVERWORLD
    float clouds_apparent_distance;
    vec4 clouds_and_aurora
        = read_clouds_and_aurora(refracted_uv, clouds_apparent_distance);

    if (is_translucent || is_translucent_lod) {
        if (clouds_apparent_distance < view_distance) {
            fragment_color
                = fragment_color * clouds_and_aurora.w + clouds_and_aurora.xyz;
        }
    }
#endif

    // Blend fog

#if defined VL || defined LPV_VL
    // Volumetric fog

    fragment_color = fragment_color * fog_transmittance + fog_scattering;

#ifdef BLOOMY_FOG
    bloomy_fog
        = clamp01(dot(fog_transmittance, vec3(luminance_weights_rec2020)));
    bloomy_fog = isEyeInWater == 1.0 ? sqrt(bloomy_fog) : bloomy_fog;
#endif
#endif

#if !defined VL
    // Analytic fog

    if (isEyeInWater == 1) {
        // Underwater fog
        float LoV = dot(direction_world, light_dir);

        mat2x3 analytic_fog = water_fog_simple(
            light_color,
            ambient_color,
            water_absorption_coeff,
            vec2(0.0, eye_skylight),
            view_distance,
            LoV,
            15.0 * eye_skylight
        );

        fragment_color *= analytic_fog[1];
        fragment_color += analytic_fog[0];

#ifdef BLOOMY_FOG
        bloomy_fog = sqrt(clamp01(dot(analytic_fog[1], vec3(0.33))));
#endif
    } else {
#if defined WORLD_OVERWORLD
        // Overworld fog

        mat2x3 analytic_fog = air_fog_analytic(
            cameraPosition,
            front_position_world,
            is_sky,
            eye_skylight,
            1.0
        );

        fragment_color *= analytic_fog[1];
        fragment_color += analytic_fog[0];

#ifdef BLOOMY_FOG
        bloomy_fog
            = clamp01(dot(fog_transmittance, vec3(luminance_weights_rec2020)));
        bloomy_fog = isEyeInWater == 1.0 ? sqrt(bloomy_fog) : bloomy_fog;
#endif
#else
#ifdef BLOOMY_FOG
        bloomy_fog = 1.0;
#endif
#endif
    }
#endif

#if defined WORLD_OVERWORLD && defined VELO
    // Luz Aurea: los rayos del arbol aureo (encima de todo, como la luz que se ve en el aire)
    if (isEyeInWater == 0) fragment_color += velo_rayos_arbol(uv);
#endif

#ifdef BLOOMY_FOG
#if defined WORLD_NETHER
    bloomy_fog
        = spherical_fog(
              view_distance,
              nether_fog_start,
              nether_bloomy_fog_density
          ) * 0.33
        + 0.67;
#elif defined WORLD_END
    bloomy_fog = bloomy_fog * 0.5 + 0.5;
#endif
#endif
}
