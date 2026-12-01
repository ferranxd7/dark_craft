#if !defined INCLUDE_WEATHER_FOG
#define INCLUDE_WEATHER_FOG

#include "/include/fog/overworld/parameters.glsl"
#include "/include/utility/color.glsl"
#include "/include/weather/core.glsl"

uniform float biome_pale_garden;

#include "/include/velo/cielos.glsl"

OverworldFogParameters get_fog_parameters(Weather weather) {
    OverworldFogParameters params;

    // Rayleigh coefficient

    const vec3 rayleigh_normal
        = from_srgb(
              vec3(AIR_FOG_RAYLEIGH_R, AIR_FOG_RAYLEIGH_G, AIR_FOG_RAYLEIGH_B)
          )
        * AIR_FOG_RAYLEIGH_DENSITY;
    const vec3 rayleigh_rain
        = from_srgb(vec3(
              AIR_FOG_RAYLEIGH_R_RAIN,
              AIR_FOG_RAYLEIGH_G_RAIN,
              AIR_FOG_RAYLEIGH_B_RAIN
          ))
        * AIR_FOG_RAYLEIGH_DENSITY_RAIN;
    const vec3 rayleigh_arid
        = from_srgb(vec3(
              AIR_FOG_RAYLEIGH_R_ARID,
              AIR_FOG_RAYLEIGH_G_ARID,
              AIR_FOG_RAYLEIGH_B_ARID
          ))
        * AIR_FOG_RAYLEIGH_DENSITY_ARID;
    const vec3 rayleigh_snowy
        = from_srgb(vec3(
              AIR_FOG_RAYLEIGH_R_SNOWY,
              AIR_FOG_RAYLEIGH_G_SNOWY,
              AIR_FOG_RAYLEIGH_B_SNOWY
          ))
        * AIR_FOG_RAYLEIGH_DENSITY_SNOWY;
    const vec3 rayleigh_taiga
        = from_srgb(vec3(
              AIR_FOG_RAYLEIGH_R_TAIGA,
              AIR_FOG_RAYLEIGH_G_TAIGA,
              AIR_FOG_RAYLEIGH_B_TAIGA
          ))
        * AIR_FOG_RAYLEIGH_DENSITY_TAIGA;
    const vec3 rayleigh_jungle
        = from_srgb(vec3(
              AIR_FOG_RAYLEIGH_R_JUNGLE,
              AIR_FOG_RAYLEIGH_G_JUNGLE,
              AIR_FOG_RAYLEIGH_B_JUNGLE
          ))
        * AIR_FOG_RAYLEIGH_DENSITY_JUNGLE;
    const vec3 rayleigh_swamp
        = from_srgb(vec3(
              AIR_FOG_RAYLEIGH_R_SWAMP,
              AIR_FOG_RAYLEIGH_G_SWAMP,
              AIR_FOG_RAYLEIGH_B_SWAMP
          ))
        * AIR_FOG_RAYLEIGH_DENSITY_SWAMP;
    const vec3 rayleigh_pale_garden
        = from_srgb(vec3(
              AIR_FOG_RAYLEIGH_R_PALE_GARDEN,
              AIR_FOG_RAYLEIGH_G_PALE_GARDEN,
              AIR_FOG_RAYLEIGH_B_PALE_GARDEN
          ))
        * AIR_FOG_RAYLEIGH_DENSITY_PALE_GARDEN;

    params.rayleigh_scattering_coeff = rayleigh_normal * biome_temperate
        + rayleigh_arid * biome_arid + rayleigh_snowy * biome_snowy
        + rayleigh_taiga * biome_taiga + rayleigh_jungle * biome_jungle
        + rayleigh_swamp * biome_swamp
        + rayleigh_pale_garden * biome_pale_garden;

    // rain
    params.rayleigh_scattering_coeff = mix(
        params.rayleigh_scattering_coeff
            * (1.0 + weather.humidity * weather.temperature),
        rayleigh_rain,
        rainStrength * biome_may_rain
    );

    // Mie coefficient

    // Increased mie density and scattering strength during late sunset / blue
    // hour
    float blue_hour
        = linear_step(0.05, 1.0, exp(-190.0 * sqr(sun_dir.y + 0.07283)));

    float mie = AIR_FOG_MIE_DENSITY_MORNING * time_sunrise
        + AIR_FOG_MIE_DENSITY_NOON * time_noon
        + AIR_FOG_MIE_DENSITY_EVENING * time_sunset
        + AIR_FOG_MIE_DENSITY_MIDNIGHT * time_midnight
        + AIR_FOG_MIE_DENSITY_BLUE_HOUR * blue_hour;

    // Luz Aurea: la niebla de los valles es de la manana (por la tarde y de noche, poca) y la cienaga tiene la suya,
    // baja, todo el dia (30-11-2026: "menos espesa", de 0,011 a 0,005)
    float velo_peso = velo_cuanto();
    // (en la tormenta violeta siempre es por la manana: ahi, la niebla de la manana mas floja)
    vec4 velo_a, velo_b;
    velo_pesos(velo_a, velo_b);
    mie = mix(mie,
        AIR_FOG_MIE_DENSITY_MORNING * time_sunrise * (1.0 - 0.6 * (velo_a.x + velo_b.w))
            + AIR_FOG_MIE_DENSITY_NOON * (time_noon + 0.6 * time_sunset + time_midnight)
            + 0.15 * AIR_FOG_MIE_DENSITY_BLUE_HOUR * blue_hour,
        velo_peso);
    mie += 0.005 * velo_niebla_cienaga();
    // la calima del Yermo de Arena (parte 10h: "el calor a lo lejos, que se note bien"): de dia, el aire caliente y con polvo
    // hace que lo de lejos se pierda en una bruma clara y dorada (la de la luz del sol)
    mie += 0.0032 * velo_desierto() * velo_dia_desierto();
    // y la del mar (30-11-2026: "niebla espesa siempre sobre el mar"): baja, sobre el agua
    mie += 0.004 * velo_mar();

    // (parte 10o: en la Ciudad Portuaria, "limpio hasta el horizonte, sin niebla": casi nada de la de por la manana y de la
    // del dia)
    mie *= 1.0 - 0.7 * velo_puerto();

    // Weather influence
    // (Luz Aurea: con el cielo cubierto de la tormenta violeta, la niebla de la humedad mucho mas floja: si no, todo blanco;
    // en la Ciudad Portuaria, casi nada: la humedad es la de sus cumulos)
    mie = mix(
        mie
            + 8.0 * AIR_FOG_MIE_DENSITY_NOON
                * sqr(clamp01(weather.humidity * rcp(0.8))) * (1.0 - 0.8 * velo_cubierto()) * (1.0 - 0.9 * velo_puerto()),
        AIR_FOG_MIE_DENSITY_RAIN,
        rainStrength * biome_may_rain
    );
    mie = mix(mie, AIR_FOG_MIE_DENSITY_SNOW, rainStrength * biome_may_snow);

    float mie_albedo = mix(0.9, 0.5, rainStrength * biome_may_rain);
    // Luz Aurea: bajo el cielo cubierto, la niebla mas gris (le llega menos luz)
    mie_albedo *= 1.0 - 0.35 * velo_cubierto();
    params.mie_scattering_coeff = vec3(mie_albedo * mie);
    params.mie_extinction_coeff = vec3(mie);

    // Luz Aurea: la tormenta de arena del Yermo de Ceniza (30-11-2026, "que no sea muy densa": algo menos de la quinta parte
    // de la de Photon) y de ceniza gris parda, casi neutra (con la de Photon, que deja pasar mucho mas el rojo, y la luz roja
    // del humo del Yermo, todo salia naranja: la build 50)
    {
        float velo_tormenta = velo_arena();
        if (velo_tormenta > 0.001) {
            const float densidad = 0.035;
            params.mie_scattering_coeff += velo_tormenta * densidad * 0.46;
            // (parte 10h: la arena es dorada: deja pasar algo mas el rojo que el azul)
            params.mie_extinction_coeff += velo_tormenta * densidad * vec3(0.27, 0.31, 0.38);
        }
    }

#ifdef DESERT_SANDSTORM
    const float desert_sandstorm_density = 0.2;
    const float desert_sandstorm_scattering = desert_sandstorm_density * 0.5;
    const vec3 desert_sandstorm_extinction
        = desert_sandstorm_density * vec3(0.2, 0.27, 0.45);

    params.mie_scattering_coeff
        += desert_sandstorm * desert_sandstorm_scattering;
    params.mie_extinction_coeff
        += desert_sandstorm * desert_sandstorm_extinction;
#endif

    return params;
}

#endif // INCLUDE_WEATHER_FOG
