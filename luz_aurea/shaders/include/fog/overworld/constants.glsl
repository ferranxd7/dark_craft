#if !defined INCLUDE_FOG_OVERWORLD_CONSTANTS
#define INCLUDE_FOG_OVERWORLD_CONSTANTS

#include "/include/velo/cielos.glsl"

const uint air_fog_min_step_count = 8;
const uint air_fog_max_step_count = 25;
const float air_fog_step_count_growth = 0.1;
// Luz Aurea: la niebla se apoya en el fondo del valle de alrededor (lo pasa Velo: las Tierras Veladas van del mar a 2.000
// de alto), no en el nivel del mar; sin Velo, en el mar como en Photon
#define air_fog_base velo_base_niebla()
// (parte 10n: en la Cienaga de Morvos, mas alto, por la bruma de lo alto de sus muros: hasta unos 410)
#define air_fog_volume_top (air_fog_base + 256.0 + 90.0 * velo_niebla_cienaga())
#define air_fog_volume_bottom (air_fog_base - 24.0)
#define air_fog_falloff_start \
    (vec2(AIR_FOG_RAYLEIGH_FALLOFF_START, AIR_FOG_MIE_FALLOFF_START) + air_fog_base)
const vec2 air_fog_falloff_half_life
    = vec2(AIR_FOG_RAYLEIGH_FALLOFF_HALF_LIFE, AIR_FOG_MIE_FALLOFF_HALF_LIFE);

#endif // INCLUDE_FOG_OVERWORLD_CONSTANTS
