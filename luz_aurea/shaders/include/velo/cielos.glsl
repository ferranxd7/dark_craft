#if !defined INCLUDE_VELO_CIELOS
#define INCLUDE_VELO_CIELOS

/*
--------------------------------------------------------------------------------

  Luz Aurea (Dark Craft), a partir de Photon de SixthSurge. Fichero nuevo de Luz
  Aurea (29-11-2026).

  include/velo/cielos.glsl:
  Los cielos de cada region de las Tierras Veladas, como en Elden Ring. Velo (el
  motor de shaders de Dark Craft) pasa los pesos de los ocho estilos alrededor de
  la camara (velo_cielo_a / velo_cielo_b, se mezclan a unos 200 bloques) y aqui
  se decide como es cada uno: el color del cielo de dia y de noche, la luz del
  sol y de la luna, si es siempre de noche o siempre al anochecer, las
  estrellas y el tiempo de las nubes.

  0 tormenta violeta con luz dorada (Prados, Hondaraiz, Aurelia, los Ecos y casi
    todo lo demas: la primera imagen del usuario)
  1 aureo, dorado y verde (el Corazon Aureo: la segunda)
  2 carmesi, rojo suave con nubes que giran, siempre a mediodia (el Paramo: la tercera)
  3 noche azul con estrellas, siempre (Cumbres, Escarcha y Dientes: la cuarta)
  4 anochecer violeta eterno (Vael)
  5 humo rojo y negro (Fragua; hasta la parte 10h, tambien el Yermo)
  6 verde turbio con niebla (la Cienaga)
  7 el mar
  8 el desierto (el Yermo de Arena; parte 10h: lo del humo que es del Yermo)
  9 la Ciudad Portuaria y el mar de delante (parte 10o: lo del humo que es de la
    ciudad; despejado hasta la parte 12e, desde entonces cubierto de nubes gris
    oscuro de tormenta)

  Desde la parte 12f (Velo 3), cada region de las Tierras Veladas tiene el
  suyo (los once que compartian la tormenta violeta, cada uno el suyo: la
  tarde dorada de los Prados, la manana verde de Hondaraiz...): la tabla esta
  en Dark Craft (CielosRegion), que los mezcla alrededor de la camara y los
  pasa ya mezclados (velo_estilo_0 a velo_estilo_11, con la hora del cielo
  ya mezclada en Velo); la tabla de aqui queda para un Velo de antes.

  Sin Velo (otro Iris u Oculus) o fuera de las Tierras Veladas, el cielo de
  Photon sin tocar.

--------------------------------------------------------------------------------
*/

#include "/include/utility/color.glsl"

#ifdef VELO
uniform int velo_activo;
uniform vec4 velo_cielo_a;
uniform vec4 velo_cielo_b;
uniform vec4 velo_datos_a; // x: el fondo del valle, y: el suelo bajo la camara, z: en las Simas, w: el relampago
uniform vec4 velo_datos_b; // xyz: hacia donde esta el relampago
uniform vec4 velo_datos_c; // x: lo oscuro del cielo de la isla de Carcava (0-1; hasta la parte 12f, tambien los Prados), y: la tormenta de arena del Yermo,
                           // z: el brillo de la estrella fugaz (0: ninguna), w: su color (0 dorada, 1 azul, 2 violeta)
uniform vec4 velo_datos_d; // la estrella fugaz: xy la cabeza y zw la cola (acimut y altura, en radianes)
uniform vec4 velo_datos_e; // (Velo 2, parte 10h) x: lo del Yermo de Arena alrededor (0-1), y: lo de dia que es (0-1),
                           // (parte 10o) z: lo de la Ciudad Portuaria alrededor (0-1)
#if VELO >= 3
// (Velo 3, parte 12f) el estilo de cielo de alrededor ya mezclado por Dark Craft (cada region con el suyo: CieloVelo); lo que
// va en cada numero, en velo_estilo_actual
uniform vec4 velo_estilo_0;
uniform vec4 velo_estilo_1;
uniform vec4 velo_estilo_2;
uniform vec4 velo_estilo_3;
uniform vec4 velo_estilo_4;
uniform vec4 velo_estilo_5;
uniform vec4 velo_estilo_6;
uniform vec4 velo_estilo_7;
uniform vec4 velo_estilo_8;
uniform vec4 velo_estilo_9;
uniform vec4 velo_estilo_10;
uniform vec4 velo_estilo_11;
#endif
#endif

// (Velo 3: el estilo ya mezclado; con el, la tabla de los estilos de abajo no se compila)
#ifdef VELO
#if VELO >= 3
#define VELO_3
#endif
#endif

// (Velo 3) si Dark Craft pasa el estilo ya mezclado
bool velo_v3() {
#ifdef VELO_3
    return velo_activo != 0 && velo_estilo_11.w > 0.5;
#else
    return false;
#endif
}

// El Yermo de Arena (parte 10h): cuanto hay alrededor de la camara (lo pasa Dark Craft en velo_datos_e.x; Velo 1 no lo tiene:
// entonces, 0) y lo de dia que es (velo_datos_e.y)
float velo_desierto() {
#ifdef VELO
    if (velo_activo != 0) return clamp01(velo_datos_e.x);
#endif
    return 0.0;
}

// La Ciudad Portuaria (parte 10o): cuanto hay alrededor de la camara (lo pasa Dark Craft en velo_datos_e.z; con un Dark Craft
// de antes, 0)
float velo_puerto() {
#ifdef VELO
    if (velo_activo != 0) return clamp01(velo_datos_e.z);
#endif
    return 0.0;
}

float velo_dia_desierto() {
#ifdef VELO
    if (velo_activo != 0) return clamp01(velo_datos_e.y);
#endif
    return 0.0;
}

// La tormenta de arena del Yermo de Arena (30-11-2026: "no muy densa"; entra poco a poco en unos 200 bloques y viene con
// rachas; desde la parte 10h, solo a ratos): lo fuerte que es alrededor de la camara, de 0 a 1 (velo_datos_c.y)
float velo_arena() {
#ifdef VELO
    if (velo_activo != 0) return clamp01(velo_datos_c.y);
#endif
    return 0.0;
}

// La altura en la que se apoya la niebla: el fondo del valle de alrededor (Velo, velo_datos_a.x); sin Velo, el mar. Con la
// tormenta de arena, el suelo bajo la camara (velo_datos_a.y): el polvo va a ras de las dunas, tambien en lo alto
float velo_base_niebla() {
#ifdef VELO
    if (velo_activo != 0) {
        float base = max(velo_datos_a.x, float(SEA_LEVEL));
        return mix(base, max(base, velo_datos_a.y - 6.0), velo_arena());
    }
#endif
    return float(SEA_LEVEL);
}

// Los pesos de los ocho estilos; todo 0 sin Velo (entonces no se cambia nada)
void velo_pesos(out vec4 a, out vec4 b) {
#ifdef VELO
    if (velo_activo != 0) {
        a = velo_cielo_a;
        b = velo_cielo_b;
        return;
    }
#endif
    a = vec4(0.0);
    b = vec4(0.0);
}

// Lo oscuro del cielo de la isla de Carcava (30-11-2026, el formulario: "bastante mas oscuro, solo en los Prados y en la isla";
// desde la parte 12f, los Prados tienen su tarde dorada): lo pasa Dark Craft ya mezclado alrededor de la camara (velo_datos_c.x)
float velo_oscuro_region() {
#ifdef VELO
    if (velo_activo != 0) return clamp01(velo_datos_c.x);
#endif
    return 0.0;
}

float velo_cuanto() {
    if (velo_v3()) return 1.0;
    vec4 a, b;
    velo_pesos(a, b);
    return clamp01(dot(a, vec4(1.0)) + dot(b, vec4(1.0)));
}

// Lo de cada estilo (colores en sRGB; la luz se multiplica)
struct Estilo {
    vec3 cenit;            // el cielo arriba, de dia
    vec3 horizonte;        // abajo, de dia
    vec3 halo;             // alrededor del sol
    vec3 cenit_noche;
    vec3 horizonte_noche;
    vec3 sol;              // el tinte de la luz del sol
    vec3 luna;             // el tinte de la luz de la luna
    float brillo_sol;      // cuanta luz da el sol (1 = la de Photon)
    float brillo_luna;
    float noche;           // 1: siempre de noche
    float ocaso;           // 1: siempre al anochecer
    float estrellas;       // estrellas aunque haya sol (0-1)
    float fuerza;          // cuanto se cambia el color del cielo de Photon (0-1)
    float brillo_noche;    // lo claro que queda el cielo de noche (1 = el de Photon)
    float brillo_dia;      // lo claro que queda el cielo de dia (1 = el de Photon; menos, mas oscuro y con mas color)
    float halo_fuerza;     // lo fuerte del halo alrededor del sol (0,35 normal)
    float nubes;           // cuanto se tinen las nubes (0 nada)
    vec3 nubes_color;      // el color de las nubes (gris con algo de morado en la tormenta)
    float nubes_oscuro;    // lo oscuras que quedan (1 = las de Photon)
    float cubierto;        // 1: el cielo cubierto del todo (las nubes lo tapan todo, mas espesas; la luna y las estrellas, a traves)
    float estrellas_dia;   // estrellas encima del cielo de dia (0 ninguna)
    float luna_dia;        // la luna palida en el cielo de dia (0 no)
    vec3 tiempo;           // el tiempo para las nubes: temperatura, humedad, viento (0-1)
    // (parte 12f; antes salian de los pesos de los estilos)
    float tinte_suelo;     // cuanto menos se tine la luz del suelo con el color del cielo (la tormenta: 0,7)
    float niebla_manana;   // cuanto menos niebla de la manana (la tormenta y el mar: 0,6)
    float remolino;        // el remolino de nubes del Paramo (0-1)
    float mar;             // lo del mar (la niebla baja y el fondo mas oscuro)
    float cienaga;         // la niebla baja de la cienaga
};

#ifndef VELO_3
Estilo velo_estilo(int i) {
    Estilo e;
    if (i == 0) {
        // tormenta violeta (desde el 29-11-2026 por la noche, el formulario del cielo: "bastante mas oscuro, un dia de
        // tormenta; cubierto del todo; nubes grises oscuras con tinte morado; el sol tapado, solo se nota su luz; la luna y
        // las estrellas a traves de las nubes; la luz del suelo mas apagada y fria"): siempre de manana (Velo)
        e.cenit = vec3(0.30, 0.27, 0.44);
        e.horizonte = vec3(0.40, 0.37, 0.49);
        e.halo = vec3(0.92, 0.88, 0.84);
        e.cenit_noche = vec3(0.10, 0.08, 0.20);
        e.horizonte_noche = vec3(0.22, 0.16, 0.30);
        e.sol = vec3(0.80, 0.84, 1.00);
        e.luna = vec3(0.78, 0.70, 1.12);
        e.brillo_sol = 0.85;
        e.brillo_luna = 0.8;
        e.noche = 0.0;
        e.ocaso = 0.0;
        e.estrellas = 0.4;
        e.fuerza = 1.0;
        e.brillo_dia = 0.85;
        e.brillo_noche = 0.9;
        e.halo_fuerza = 0.12;
        e.nubes = 1.0;
        e.nubes_color = vec3(0.42, 0.38, 0.52);
        e.nubes_oscuro = 1.0;
        e.cubierto = 1.0;
        e.estrellas_dia = 0.45;
        e.luna_dia = 1.0;
        e.tiempo = vec3(0.45, 0.80, 0.45);
    } else if (i == 1) {
        // aureo: dorado y verde, el arbol lo ilumina todo
        e.cenit = vec3(0.40, 0.58, 0.34);
        e.horizonte = vec3(1.00, 0.79, 0.34);
        e.halo = vec3(1.00, 0.74, 0.28);
        e.cenit_noche = vec3(0.10, 0.10, 0.05);
        e.horizonte_noche = vec3(0.30, 0.22, 0.08);
        e.sol = vec3(1.12, 0.96, 0.62);
        e.luna = vec3(1.05, 0.92, 0.62);
        e.brillo_sol = 1.08;
        e.brillo_luna = 1.6;
        e.noche = 0.0;
        e.ocaso = 0.0;
        e.estrellas = 0.0;
        e.fuerza = 0.9;
        e.brillo_dia = 0.92;
        e.brillo_noche = 2.4;
        e.halo_fuerza = 0.35;
        e.nubes = 0.0;
        e.estrellas_dia = 0.0;
        e.luna_dia = 0.0;
        e.nubes_color = vec3(0.5);
        e.nubes_oscuro = 1.0;
        e.cubierto = 0.0;
        e.tiempo = vec3(0.75, 0.50, 0.35);
    } else if (i == 2) {
        // carmesi: el cielo de herida (parte 10m, 1-12-2026: "la luz roja mucho menos intensa", el cielo "rojo mas suave",
        // "un poco mas claro" y "nada de noche": Velo lo deja siempre a mediodia; la luz del sol, rojiza suave)
        e.cenit = vec3(0.50, 0.20, 0.18);
        e.horizonte = vec3(0.84, 0.44, 0.32);
        e.halo = vec3(1.00, 0.62, 0.42);
        e.cenit_noche = vec3(0.16, 0.05, 0.05);
        e.horizonte_noche = vec3(0.34, 0.12, 0.09);
        e.sol = vec3(1.12, 0.84, 0.72);
        e.luna = vec3(1.20, 0.70, 0.62);
        e.brillo_sol = 1.0;
        e.brillo_luna = 1.8;
        e.noche = 0.0;
        e.ocaso = 0.0;
        e.estrellas = 0.0;
        e.fuerza = 0.9;
        e.brillo_dia = 0.80;
        e.brillo_noche = 3.0;
        e.halo_fuerza = 0.35;
        e.nubes = 0.0;
        e.estrellas_dia = 0.0;
        e.luna_dia = 0.0;
        e.nubes_color = vec3(0.5);
        e.nubes_oscuro = 1.0;
        e.cubierto = 0.0;
        // (parte 10m: "la niebla menos espesa": menos humedad)
        e.tiempo = vec3(0.80, 0.55, 0.80);
    } else if (i == 3) {
        // noche azul con estrellas, siempre: Velo pone la hora del cielo de noche (la luna alta, 0,40) y aqui solo el
        // color: el azul hondo de la cuarta imagen y la luna que ilumina la nieve
        e.cenit = vec3(0.04, 0.07, 0.18);
        e.horizonte = vec3(0.12, 0.20, 0.38);
        e.halo = vec3(0.30, 0.42, 0.70);
        e.cenit_noche = vec3(0.02, 0.05, 0.15);
        e.horizonte_noche = vec3(0.08, 0.15, 0.32);
        e.sol = vec3(0.45, 0.58, 1.00);
        e.luna = vec3(0.72, 0.86, 1.15);
        e.brillo_sol = 1.0;
        e.brillo_luna = 1.7;
        e.noche = 0.0;
        e.ocaso = 0.0;
        e.estrellas = 1.0;
        e.fuerza = 1.0;
        e.brillo_dia = 1.0;
        e.brillo_noche = 2.2;
        e.halo_fuerza = 0.35;
        e.nubes = 0.0;
        e.estrellas_dia = 0.0;
        e.luna_dia = 0.0;
        e.nubes_color = vec3(0.5);
        e.nubes_oscuro = 1.0;
        e.cubierto = 0.0;
        e.tiempo = vec3(0.15, 0.35, 0.40);
    } else if (i == 4) {
        // anochecer violeta eterno (Vael): Velo pone la hora del cielo con el sol recien puesto (0,254) y aqui el color:
        // el cenit violeta, el horizonte rosa y el resplandor del ocaso; mas claro que un anochecer de verdad (que se vea)
        e.cenit = vec3(0.18, 0.11, 0.42);
        e.horizonte = vec3(0.92, 0.46, 0.52);
        e.halo = vec3(1.00, 0.55, 0.42);
        e.cenit_noche = vec3(0.16, 0.09, 0.46);
        e.horizonte_noche = vec3(0.60, 0.30, 0.64);
        e.sol = vec3(0.90, 0.56, 1.00);
        e.luna = vec3(0.86, 0.66, 1.10);
        e.brillo_sol = 1.0;
        e.brillo_luna = 2.6;
        e.noche = 0.0;
        e.ocaso = 0.0;
        e.estrellas = 0.65;
        e.fuerza = 1.0;
        e.brillo_dia = 1.0;
        e.brillo_noche = 4.2;
        e.halo_fuerza = 0.35;
        e.nubes = 0.0;
        e.estrellas_dia = 0.0;
        e.luna_dia = 0.0;
        e.nubes_color = vec3(0.5);
        e.nubes_oscuro = 1.0;
        e.cubierto = 0.0;
        e.tiempo = vec3(0.50, 0.45, 0.30);
    } else if (i == 5) {
        // humo rojo y negro: el volcan tapa el cielo y lo enciende desde abajo
        e.cenit = vec3(0.08, 0.05, 0.05);
        e.horizonte = vec3(0.70, 0.17, 0.06);
        e.halo = vec3(1.00, 0.42, 0.16);
        e.cenit_noche = vec3(0.07, 0.03, 0.03);
        e.horizonte_noche = vec3(0.38, 0.09, 0.03);
        e.sol = vec3(1.18, 0.46, 0.25);
        e.luna = vec3(1.20, 0.50, 0.30);
        e.brillo_sol = 0.55;
        e.brillo_luna = 2.0;
        e.noche = 0.0;
        e.ocaso = 0.0;
        e.estrellas = 0.0;
        e.fuerza = 1.0;
        e.brillo_dia = 0.5;
        e.brillo_noche = 2.6;
        e.halo_fuerza = 0.35;
        e.nubes = 0.0;
        e.estrellas_dia = 0.0;
        e.luna_dia = 0.0;
        e.nubes_color = vec3(0.5);
        e.nubes_oscuro = 1.0;
        e.cubierto = 0.0;
        e.tiempo = vec3(0.95, 1.00, 0.55);
    } else if (i == 6) {
        // verde turbio: la cienaga, cielo bajo y verdoso (30-11-2026, el formulario de la cienaga: "bastante mas clara": el
        // sol con toda su luz y menos verde, el cielo mas claro y la noche algo menos oscura)
        e.cenit = vec3(0.46, 0.53, 0.42);
        e.horizonte = vec3(0.72, 0.77, 0.62);
        e.halo = vec3(0.94, 0.94, 0.72);
        e.cenit_noche = vec3(0.07, 0.10, 0.08);
        e.horizonte_noche = vec3(0.15, 0.20, 0.14);
        e.sol = vec3(0.95, 1.00, 0.86);
        e.luna = vec3(0.86, 1.00, 0.88);
        e.brillo_sol = 1.0;
        e.brillo_luna = 1.6;
        e.noche = 0.0;
        e.ocaso = 0.0;
        e.estrellas = 0.0;
        e.fuerza = 0.85;
        e.brillo_dia = 1.0;
        e.brillo_noche = 1.6;
        e.halo_fuerza = 0.35;
        e.nubes = 0.0;
        e.estrellas_dia = 0.0;
        e.luna_dia = 0.0;
        e.nubes_color = vec3(0.5);
        e.nubes_oscuro = 1.0;
        e.cubierto = 0.0;
        // (parte 10n: con los muros y los pilares, "niebla suave": la humedad de 0,95 a 0,72, la niebla del aire mas o menos
        // la mitad; con la de antes, el muro a 150 bloques era una sombra)
        e.tiempo = vec3(0.70, 0.72, 0.20);
    } else if (i == 8) {
        // el Yermo de Arena (parte 10h: "el cielo como ahora pero con mucha luz, sin pasarse", con su dia y su noche y la
        // calima): el calor del de antes (el horizonte naranja dorado) pero claro, con el cenit de un azul blanquecino de
        // desierto, un sol grande y blanco dorado que da mucha luz, y de noche muchas estrellas
        e.cenit = vec3(0.42, 0.52, 0.68);
        e.horizonte = vec3(0.98, 0.80, 0.52);
        e.halo = vec3(1.00, 0.88, 0.62);
        e.cenit_noche = vec3(0.05, 0.06, 0.13);
        e.horizonte_noche = vec3(0.17, 0.13, 0.11);
        e.sol = vec3(1.16, 1.04, 0.86);
        e.luna = vec3(1.02, 0.97, 0.90);
        e.brillo_sol = 1.3;
        e.brillo_luna = 1.25;
        e.noche = 0.0;
        e.ocaso = 0.0;
        e.estrellas = 0.0;
        e.fuerza = 0.85;
        e.brillo_dia = 1.25;
        e.brillo_noche = 1.25;
        e.halo_fuerza = 0.55;
        e.nubes = 0.0;
        e.estrellas_dia = 0.0;
        e.luna_dia = 0.0;
        e.nubes_color = vec3(0.5);
        e.nubes_oscuro = 1.0;
        e.cubierto = 0.0;
        e.tiempo = vec3(1.00, 0.02, 0.45);
    } else if (i == 9) {
        // la Ciudad Portuaria y su mar (parte 12e, 3-12-2026, el formulario de 60: "nubes gris oscuro de tormenta", "llovizna
        // fina la mitad del rato", "sin niebla"; antes, parte 10o, despejado y azul): cubierto del todo (Dark Craft lo pasa en
        // velo_datos_b.w), las nubes de un gris oscuro de tormenta sin nada morado, el sol tapado (solo se nota su luz), la luz
        // del suelo apagada y fria; con su dia y su noche (de noche, casi negro, sin estrellas ni luna). La llovizna la pinta
        // Dark Craft (con su hora propia) y la niebla sigue quitada (weather/fog.glsl)
        e.cenit = vec3(0.29, 0.31, 0.35);
        e.horizonte = vec3(0.41, 0.43, 0.46);
        e.halo = vec3(0.84, 0.85, 0.86);
        e.cenit_noche = vec3(0.045, 0.05, 0.065);
        e.horizonte_noche = vec3(0.09, 0.10, 0.12);
        e.sol = vec3(0.84, 0.88, 0.97);
        e.luna = vec3(0.78, 0.82, 0.94);
        e.brillo_sol = 0.78;
        e.brillo_luna = 0.55;
        e.noche = 0.0;
        e.ocaso = 0.0;
        e.estrellas = 0.0;
        e.fuerza = 1.0;
        e.brillo_dia = 0.78;
        e.brillo_noche = 0.75;
        e.halo_fuerza = 0.08;
        e.nubes = 1.0;
        e.nubes_color = vec3(0.40, 0.42, 0.45);
        e.nubes_oscuro = 0.78;
        e.cubierto = 1.0;
        e.estrellas_dia = 0.0;
        e.luna_dia = 0.0;
        // (fresco, humedo y con viento: nubes bajas de tormenta; la niebla de la humedad, quitada en la ciudad)
        e.tiempo = vec3(0.45, 0.82, 0.60);
    } else {
        // el mar: la misma tormenta, cubierta y oscura (la isla de la prision y su puente quedan entre el mar y los Prados)
        e.cenit = vec3(0.30, 0.28, 0.44);
        e.horizonte = vec3(0.40, 0.38, 0.49);
        e.halo = vec3(0.92, 0.88, 0.84);
        e.cenit_noche = vec3(0.07, 0.08, 0.18);
        e.horizonte_noche = vec3(0.16, 0.17, 0.28);
        e.sol = vec3(0.80, 0.85, 1.00);
        e.luna = vec3(0.86, 0.90, 1.05);
        e.brillo_sol = 0.85;
        e.brillo_luna = 1.1;
        e.noche = 0.0;
        e.ocaso = 0.0;
        e.estrellas = 0.4;
        e.fuerza = 0.9;
        e.brillo_dia = 0.85;
        e.brillo_noche = 0.9;
        e.halo_fuerza = 0.12;
        e.nubes = 1.0;
        e.nubes_color = vec3(0.42, 0.39, 0.52);
        e.nubes_oscuro = 1.0;
        e.cubierto = 1.0;
        e.estrellas_dia = 0.45;
        e.luna_dia = 1.0;
        e.tiempo = vec3(0.45, 0.80, 0.50);
    }
    return e;
}

void velo_sumar(inout Estilo t, Estilo e, float w) {
    t.cenit += e.cenit * w;
    t.horizonte += e.horizonte * w;
    t.halo += e.halo * w;
    t.cenit_noche += e.cenit_noche * w;
    t.horizonte_noche += e.horizonte_noche * w;
    t.sol += e.sol * w;
    t.luna += e.luna * w;
    t.brillo_sol += e.brillo_sol * w;
    t.brillo_luna += e.brillo_luna * w;
    t.noche += e.noche * w;
    t.ocaso += e.ocaso * w;
    t.estrellas += e.estrellas * w;
    t.fuerza += e.fuerza * w;
    t.brillo_noche += e.brillo_noche * w;
    t.brillo_dia += e.brillo_dia * w;
    t.halo_fuerza += e.halo_fuerza * w;
    t.nubes += e.nubes * w;
    // el color y lo oscuro de las nubes, con el peso de cuanto tine cada estilo (asi, partido por t.nubes, es la media de
    // los que las tinen)
    t.nubes_color += e.nubes_color * (e.nubes * w);
    t.nubes_oscuro += e.nubes_oscuro * (e.nubes * w);
    t.cubierto += e.cubierto * w;
    t.estrellas_dia += e.estrellas_dia * w;
    t.luna_dia += e.luna_dia * w;
    t.tiempo += e.tiempo * w;
}
#endif // VELO_3

// El estilo de ahora: la mezcla de los de alrededor (sin Velo, todo a 0: el cielo de Photon). Con Velo 3 (parte 12f), el que
// pasa Dark Craft ya mezclado: cada region de las Tierras Veladas con el suyo
Estilo velo_estilo_actual() {
    Estilo t;
#ifdef VELO_3
    if (velo_v3()) {
        t.cenit = velo_estilo_0.xyz;
        t.brillo_sol = velo_estilo_0.w;
        t.horizonte = velo_estilo_1.xyz;
        t.brillo_luna = velo_estilo_1.w;
        t.halo = velo_estilo_2.xyz;
        t.noche = velo_estilo_2.w;
        t.cenit_noche = velo_estilo_3.xyz;
        t.ocaso = velo_estilo_3.w;
        t.horizonte_noche = velo_estilo_4.xyz;
        t.estrellas = velo_estilo_4.w;
        t.sol = velo_estilo_5.xyz;
        t.fuerza = velo_estilo_5.w;
        t.luna = velo_estilo_6.xyz;
        t.brillo_noche = velo_estilo_6.w;
        t.nubes_color = velo_estilo_7.xyz;
        t.brillo_dia = velo_estilo_7.w;
        t.tiempo = velo_estilo_8.xyz;
        t.halo_fuerza = velo_estilo_8.w;
        t.nubes = velo_estilo_9.x;
        t.nubes_oscuro = velo_estilo_9.y;
        t.cubierto = velo_estilo_9.z;
        t.estrellas_dia = velo_estilo_9.w;
        t.luna_dia = velo_estilo_10.x;
        t.tinte_suelo = velo_estilo_10.y;
        t.niebla_manana = velo_estilo_10.z;
        t.remolino = velo_estilo_10.w;
        t.mar = velo_estilo_11.x;
        t.cienaga = velo_estilo_11.y;
        return t;
    }
    // sin Dark Craft (o fuera de las Tierras Veladas): el cielo de Photon, sin cambios
    t.cenit = t.horizonte = t.halo = t.cenit_noche = t.horizonte_noche = vec3(0.0);
    t.sol = t.luna = vec3(1.0);
    t.tiempo = vec3(0.5);
    t.nubes_color = vec3(0.0);
    t.brillo_sol = t.brillo_luna = t.brillo_noche = t.brillo_dia = 1.0;
    t.noche = t.ocaso = t.estrellas = t.fuerza = 0.0;
    t.halo_fuerza = 0.35;
    t.nubes = t.nubes_oscuro = t.cubierto = t.estrellas_dia = t.luna_dia = 0.0;
    t.tinte_suelo = t.niebla_manana = t.remolino = t.mar = t.cienaga = 0.0;
    return t;
#else
    vec4 a, b;
    velo_pesos(a, b);
    t.cenit = t.horizonte = t.halo = t.cenit_noche = t.horizonte_noche = vec3(0.0);
    t.sol = t.luna = t.tiempo = vec3(0.0);
    t.brillo_sol = t.brillo_luna = t.noche = t.ocaso = t.estrellas = t.fuerza = t.brillo_noche = t.brillo_dia = 0.0;
    t.halo_fuerza = t.nubes = t.estrellas_dia = t.luna_dia = 0.0;
    t.nubes_color = vec3(0.0);
    t.nubes_oscuro = t.cubierto = 0.0;
    t.tinte_suelo = 0.7 * (a.x + 0.6 * b.w);
    t.niebla_manana = 0.6 * (a.x + b.w);
    t.remolino = a.z;
    t.mar = b.w;
    t.cienaga = b.z;
    if (a.x > 0.001) velo_sumar(t, velo_estilo(0), a.x);
    if (a.y > 0.001) velo_sumar(t, velo_estilo(1), a.y);
    if (a.z > 0.001) velo_sumar(t, velo_estilo(2), a.z);
    if (a.w > 0.001) velo_sumar(t, velo_estilo(3), a.w);
    if (b.x > 0.001) velo_sumar(t, velo_estilo(4), b.x);
    // (parte 10h: lo del humo que es del Yermo de Arena va a su estilo, el 8; parte 10o: y lo de la Ciudad Portuaria, al 9)
    float desierto = min(b.y, velo_desierto());
    float puerto = min(b.y - desierto, velo_puerto());
    if (b.y - desierto - puerto > 0.001) velo_sumar(t, velo_estilo(5), b.y - desierto - puerto);
    if (desierto > 0.001) velo_sumar(t, velo_estilo(8), desierto);
    if (puerto > 0.001) velo_sumar(t, velo_estilo(9), puerto);
    if (b.z > 0.001) velo_sumar(t, velo_estilo(6), b.z);
    if (b.w > 0.001) velo_sumar(t, velo_estilo(7), b.w);
    float total = dot(a, vec4(1.0)) + dot(b, vec4(1.0));
    // lo que falte hasta 1 (sin Velo, todo), sin cambios
    float resto = clamp01(1.0 - total);
    t.sol += vec3(resto);
    t.luna += vec3(resto);
    t.brillo_sol += resto;
    t.brillo_luna += resto;
    t.brillo_noche += resto;
    t.brillo_dia += resto;
    t.halo_fuerza += 0.35 * resto;
    t.tiempo += vec3(0.5) * resto;
    return t;
#endif
}

// La luz del sol y de la luna de la region (multiplican la de Photon)
vec3 velo_tinte_sol() {
    Estilo e = velo_estilo_actual();
    return e.sol * e.brillo_sol * (1.0 - 0.3 * velo_oscuro_region());
}

vec3 velo_tinte_luna() {
    Estilo e = velo_estilo_actual();
    return e.luna * e.brillo_luna * (1.0 - 0.3 * velo_oscuro_region());
}

// Cuanto se ven las estrellas aunque sea de dia (noche azul, Vael...)
float velo_estrellas() { return clamp01(velo_estilo_actual().estrellas); }

// Cuanto se ve el disco del sol (en la noche azul y en Vael, no se ve)
float velo_sol_visible() {
    Estilo e = velo_estilo_actual();
    return clamp01(1.0 - e.noche - e.ocaso);
}

// La luz de referencia (la del sol de Photon sin la hora)
float velo_exposicion() { return 7.0 * SUN_I; }

// La direccion del ocaso eterno de Vael: al oeste, un poco por debajo del horizonte
const vec3 velo_dir_ocaso = vec3(-0.966, -0.035, 0.256);

/*
 * El color del cielo de la region a partir del de Photon (la atmosfera de
 * verdad, con su luz): se queda con lo claro que es en cada sitio (el sol, el
 * horizonte, la noche) y le cambia el color por el de la region; los estilos
 * de siempre de noche o al anochecer ponen su propia luz.
 */
vec3 velo_cielo(vec3 atmosfera, vec3 ray_dir, vec3 sun_dir) {
    Estilo e = velo_estilo_actual();
#if defined PROGRAM_DEFERRED0
    e.fuerza -= e.tinte_suelo;
#endif
    if (e.fuerza < 0.001) return atmosfera;

    float L = dot(atmosfera, luminance_weights_rec2020);
    float alto = pow(clamp01(ray_dir.y), 0.45);
    float dia = smoothstep(-0.10, 0.22, sun_dir.y);
    float nu = dot(ray_dir, sun_dir);

    // el color del cielo de la region (de luminancia 1)
    vec3 c_dia = mix(from_srgb(e.horizonte), from_srgb(e.cenit), alto);
    vec3 c_noche = mix(from_srgb(e.horizonte_noche), from_srgb(e.cenit_noche), alto);
    vec3 c = mix(c_noche, c_dia, dia);
    c /= max(dot(c, luminance_weights_rec2020), 1e-4);
    float contraste = mix(1.15, 0.85, alto);
    // con el cielo cubierto, parejo (sin la franja clara del horizonte bajo las nubes)
    contraste = mix(contraste, 0.8, clamp01(e.cubierto));

    // lo claro que es: el de Photon; de noche, algo mas (cada region mantiene su color); en la isla de Carcava, mas oscuro
    float claro = L * mix(e.brillo_noche, e.brillo_dia, dia) * contraste * (1.0 - 0.4 * velo_oscuro_region());

    // siempre de noche: el dia se apaga hasta parecer de noche (con su azul)
    float noche_dia = e.noche * dia;
    claro *= mix(1.0, 0.07, noche_dia);

    // siempre al anochecer: el cielo de un ocaso al oeste, sea la hora que sea
    vec3 ocaso = vec3(0.0);
    if (e.ocaso > 0.001) {
        float hacia = clamp01(dot(ray_dir, velo_dir_ocaso) * 0.5 + 0.5);
        float banda = exp(-6.0 * clamp01(ray_dir.y));
        vec3 brillo_ocaso = from_srgb(e.halo) * (0.6 * pow(hacia, 3.0) + 1.6 * pow(hacia, 12.0)) * banda
            + from_srgb(e.horizonte) * 0.35 * banda;
        // la luz de un ocaso (la de Photon con el sol a -3 grados, mas o menos): parecida de dia y de noche
        float L_ocaso = 0.035 * velo_exposicion();
        ocaso = (brillo_ocaso + from_srgb(e.cenit) * 0.25) * L_ocaso * e.ocaso;
        claro *= 1.0 - e.ocaso * mix(0.75, 0.0, 1.0 - dia);
    }

    // el halo alrededor del sol (de dia)
    vec3 halo = from_srgb(e.halo) * (e.halo_fuerza * pow(clamp01(nu * 0.5 + 0.5), 10.0)) * L * dia
        * (1.0 - e.noche) * (1.0 - e.ocaso);

    vec3 region = c * claro + halo + ocaso;
    return mix(atmosfera, region, clamp01(e.fuerza));
}

// El remolino del Paramo (la tercera imagen, el cielo de Caelid): las nubes giran alrededor de lo que hay sobre la
// cabeza, mas cuanto mas cerca del centro (brazos en espiral), y todo el remolino da vueltas despacio. pos: la posicion
// de la nube respecto de la camara (en horizontal, en metros); tiempo: world_age (segundos)
vec2 velo_remolino(vec2 pos, float tiempo) {
    float w = velo_estilo_actual().remolino;
    if (w < 0.01) return pos;
    float r = length(pos);
    float giro = w * (2.8 * exp(-r / 8000.0) + 0.010 * tiempo);
    float c = cos(giro), s = sin(giro);
    return mat2(c, -s, s, c) * pos;
}

// Lo cubierto que esta el cielo (1: las nubes lo tapan todo; la tormenta violeta y el mar)
// (lo cubierto lo pasa Dark Craft ya mezclado, en velo_datos_b.w: asi no se mezclan los ocho estilos en cada pixel de la niebla
// y de las nubes; con tanto codigo, llvmpipe —el dibujante por software de la prueba— se caia)
float velo_cubierto() {
#ifdef VELO
    if (velo_activo != 0) return clamp01(velo_datos_b.w);
#endif
    return 0.0;
}

// El destello de un relampago dentro de las nubes: lo decide Dark Craft cuando llueve en la tormenta violeta
// (velo_datos_a.w, la fuerza; velo_datos_b.xyz, hacia donde): fuerte hacia alli y algo en todo el cielo
float velo_relampago(vec3 ray_dir) {
#ifdef VELO
    if (velo_activo != 0 && velo_datos_a.w > 0.001) {
        vec3 d = velo_datos_b.xyz;
        d = dot(d, d) > 1e-4 ? normalize(d) : vec3(0.0, 1.0, 0.0);
        float c = clamp01(dot(ray_dir, d));
        return velo_datos_a.w * (0.22 + 1.4 * pow(c, 6.0) + 2.6 * pow(c, 48.0));
    }
#endif
    return 0.0;
}

// Las nubes de la tormenta violeta: grises oscuras con algo de morado (nubes_color, nubes_oscuro); hacia el sol, algo mas
// claras (el sol, tapado: solo se nota su luz detras); y los destellos de los relampagos. nubes: la luz que dan
// (premultiplicada); t: lo que dejan pasar; atmosfera: el cielo de detras
vec3 velo_nubes(vec3 nubes, float t, vec3 ray_dir, vec3 sun_dir, vec3 atmosfera) {
    Estilo e = velo_estilo_actual();
    float w = clamp01(e.nubes);
    float cobertura = 1.0 - t;
    if (cobertura < 0.002) return nubes;
    float L_cielo = dot(atmosfera, luminance_weights_rec2020);

    // el relampago: luz blanca azulada desde dentro de la nube
    vec3 rayo = vec3(0.0);
    float f_rayo = velo_relampago(ray_dir);
    if (f_rayo > 0.0) {
        rayo = from_srgb(vec3(0.82, 0.80, 1.00)) * (f_rayo * cobertura * max(L_cielo, 0.004 * velo_exposicion()) * 3.0);
#if defined PROGRAM_DEFERRED0
        rayo *= 0.5; // en la luz del suelo, mas flojo
#endif
    }
    if (w < 0.01) return nubes + rayo;

    float L = dot(nubes, luminance_weights_rec2020);
    float dia = smoothstep(-0.10, 0.22, sun_dir.y);
    float cerca_sol = pow(clamp01(dot(ray_dir, sun_dir) * 0.5 + 0.5), 6.0) * dia;
    vec3 gris = from_srgb(e.nubes_color / max(w, 1e-3));
    gris /= max(dot(gris, luminance_weights_rec2020), 1e-4);
    vec3 luz_sol = from_srgb(vec3(0.96, 0.93, 0.88));
    luz_sol /= dot(luz_sol, luminance_weights_rec2020);
    vec3 color = mix(gris, luz_sol, 0.45 * cerca_sol);
#if defined PROGRAM_DEFERRED0
    // la luz del suelo: fria (gris azulada, casi sin morado), igual de apagada
    vec3 frio = from_srgb(vec3(0.80, 0.86, 1.00));
    frio /= dot(frio, luminance_weights_rec2020);
    color = mix(color, frio, 0.7);
#endif
    float oscuro = (e.nubes_oscuro / max(w, 1e-3)) * (1.0 + 0.35 * cerca_sol);
    // en la isla de Carcava, las nubes bastante mas oscuras (y con ellas la luz que dan al suelo)
    oscuro *= 1.0 - 0.38 * velo_oscuro_region();
#if defined PROGRAM_DEFERRED0
    oscuro *= 1.5; // con todo cubierto, casi toda la luz del suelo es la de las nubes: algo mas clara que como se ven
#endif
    // (parte 12f) de noche con el cielo cubierto (la Ciudad Portuaria, que tiene su dia y su noche: build 133), lo espeso de
    // las nubes casi tan claro como el cielo de detras: si no, manchas negras por todo el cielo de la noche
    float velo_noche_cub = velo_cubierto() * (1.0 - dia);
    L = mix(L, max(L, 0.92 * L_cielo / max(oscuro, 0.2)), velo_noche_cub);
    return mix(nubes, color * L * oscuro, w) + rayo;
}

// Cuantas estrellas se ven de dia (la tormenta violeta: "algunas estrellas y la luna aunque sea de dia")
float velo_estrellas_dia() { return clamp01(velo_estilo_actual().estrellas_dia); }

// La luna de dia: palida, alta al oeste (el sol de la manana sale por el este), con manchas; se suma encima del cielo a su
// escala (L_cielo: lo claro del cielo en esa direccion)
const vec3 velo_luna_dia_dir = vec3(-0.70, 0.60, 0.38);

float velo_ruido2(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5453);
    float b = fract(sin(dot(i + vec2(1.0, 0.0), vec2(127.1, 311.7))) * 43758.5453);
    float c = fract(sin(dot(i + vec2(0.0, 1.0), vec2(127.1, 311.7))) * 43758.5453);
    float d = fract(sin(dot(i + vec2(1.0, 1.0), vec2(127.1, 311.7))) * 43758.5453);
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

vec3 velo_luna_de_dia(vec3 ray_dir, float L_cielo) {
    float w = clamp01(velo_estilo_actual().luna_dia);
    if (w < 0.01) return vec3(0.0);
    vec3 d = normalize(velo_luna_dia_dir);
    float c = dot(ray_dir, d);
    if (c < 0.98) return vec3(0.0);
    const float radio = 0.042; // unos 2,4 grados: grande, como en las fantasias
    float ang = fast_acos(clamp(c, -1.0, 1.0));
    float disco = 1.0 - smoothstep(radio * 0.93, radio, ang);
    float halo = exp(-max(ang - radio, 0.0) * 40.0) * 0.28;
    // manchas: un ruido en el plano de la luna
    vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), d));
    vec3 b2 = cross(d, t);
    vec2 q = vec2(dot(ray_dir - d, t), dot(ray_dir - d, b2)) / radio;
    float manchas = 0.72 + 0.28 * velo_ruido2(q * 3.0 + 7.0) - 0.22 * velo_ruido2(q * 7.0 + 2.0);
    // un poco en sombra por un lado (fase)
    float fase = smoothstep(-1.1, 0.4, q.x);
    vec3 color = from_srgb(vec3(0.92, 0.90, 1.00));
    return color * L_cielo * (disco * manchas * mix(0.35, 1.0, fase) * 1.5 + halo) * w;
}

// Cuanto se abren las nubes alrededor de la luna de dia (0 nada, 1 del todo): con las nubes de la tormenta casi siempre
// la tapaban; ahora se aclaran a su alrededor, con el borde roto por un ruido (no un circulo)
float velo_claro_luna(vec3 ray_dir) {
    Estilo e = velo_estilo_actual();
    float w = clamp01(e.luna_dia) * (1.0 - clamp01(e.cubierto));
    if (w < 0.01) return 0.0;
    vec3 d = normalize(velo_luna_dia_dir);
    float c = dot(ray_dir, d);
    if (c < 0.96) return 0.0; // mas de unos 16 grados
    float r = fast_acos(clamp(c, -1.0, 1.0)) / 0.042; // en radios de la luna
    vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), d));
    vec3 b2 = cross(d, t);
    vec2 q = vec2(dot(ray_dir - d, t), dot(ray_dir - d, b2));
    float n = 0.6 * velo_ruido2(q * 38.0 + 3.0) + 0.4 * velo_ruido2(q * 105.0 + 9.0);
    return w * 0.88 * (1.0 - smoothstep(1.5 + 1.3 * n, 4.0 + 2.2 * n, r));
}

// Las estrellas fugaces (parte 10e: muy de vez en cuando en los Prados, la nieve y Vael, del color de cada sitio): las decide
// Dark Craft y las pasa por Velo. Una estela que engorda y brilla hacia la cabeza y el resplandor de la cabeza, a la escala del
// cielo de esa direccion (L_cielo: de dia tambien se ven); sky.glsl la suma detras de las nubes y, con el cielo cubierto de los
// Prados, tambien a traves de ellas
vec3 velo_dir_ang(float az, float el) {
    float c = cos(el);
    return vec3(c * cos(az), sin(el), c * sin(az));
}

vec3 velo_meteoro(vec3 ray_dir, float L_cielo) {
#ifdef VELO
    if (velo_activo == 0 || velo_datos_c.z < 0.002) return vec3(0.0);
    vec3 h = velo_dir_ang(velo_datos_d.x, velo_datos_d.y);
    vec3 t = velo_dir_ang(velo_datos_d.z, velo_datos_d.w);
    // lejos de la cabeza (mas que el arco y un poco), nada
    float ch = dot(ray_dir, h);
    float ct = dot(t, h);
    if (ch < ct - 0.01) return vec3(0.0);
    float ah = fast_acos(clamp(ch, -1.0, 1.0));
    // la cabeza: un punto blanco y su resplandor
    float cabeza = exp(-sqr(ah / 0.0035)) * 1.6 + exp(-ah / 0.012) * 0.2;
    // la estela: lo cerca que pasa el rayo del arco de la cola a la cabeza y por donde del arco cae
    float estela = 0.0;
    vec3 n = cross(t, h);
    float ln = length(n);
    if (ln > 1e-5) {
        n /= ln;
        float arco = atan(ln, ct);
        vec3 w = cross(n, t);
        float dn = dot(ray_dir, n);
        vec3 r = ray_dir - dn * n;
        float s = atan(dot(r, w), dot(r, t)) / max(arco, 1e-4);
        if (s > 0.0 && s < 1.0) {
            float d = abs(dn);
            float ancho = mix(0.0012, 0.0035, s); // de un pixel a tres y pico (a 1080p)
            estela = pow(s, 1.6) * exp(-sqr(d / ancho));
        }
    }
    float k = velo_datos_c.z * (estela + cabeza);
    if (k < 1e-4) return vec3(0.0);
    vec3 color = velo_datos_c.w < 0.5 ? vec3(1.00, 0.84, 0.48)
        : velo_datos_c.w < 1.5 ? vec3(0.64, 0.82, 1.00)
        : vec3(0.86, 0.60, 1.00);
    color = from_srgb(mix(color, vec3(1.0), clamp01(cabeza * 0.45)));
    return color * k * (2.0 + 3.0 * L_cielo);
#else
    return vec3(0.0);
#endif
}

// Cuanto mar hay alrededor de la camara (el peso del estilo 7; con Velo 3, lo del mar del estilo mezclado)
float velo_mar() {
    return velo_estilo_actual().mar;
}

// El mar mas oscuro hacia el fondo (30-11-2026, el formulario del mar: "al fondo, niebla y el mar mas oscuro, para que no se
// vea la linea del final"): lo que se oscurece el cielo junto al horizonte y por debajo, y con la misma cuenta la niebla del
// fondo (la del borde de lo que se ve): asi el mar que se pierde en la niebla y el cielo de detras casan, sin raya
float velo_oscuro_horizonte(vec3 dir) {
    return 1.0 - 0.3 * velo_mar() * (1.0 - smoothstep(-0.01, 0.05, dir.y));
}

// La niebla del mar de lejos: lo bajo (el agua, el fondo del mar, las playas: hasta unos 10 bloques por encima del mar) se
// pierde en la niebla de 1 a 2,5 km (lo que deja ver, de 1 a 0); asi el mar acaba en la niebla y no en una raya (el final de
// la lejania o del mundo). Lo alto (las islas, los acantilados, el arbol) sale por encima. scene_pos: respecto de la camara;
// y: la altura en el mundo
float velo_niebla_mar_lejos(vec3 scene_pos, float y) {
#ifdef VELO
    if (velo_activo == 0) return 1.0;
    float bajo = 1.0 - smoothstep(SEA_LEVEL + 1.0, SEA_LEVEL + 12.0, y);
    if (bajo < 0.001) return 1.0;
    float k = max0(length(scene_pos.xz) - 150.0) / 850.0;
    return mix(1.0, exp2(-k * k), bajo);
#else
    return 1.0;
#endif
}

// La niebla baja de la cienaga (todo el dia): lo que se suma a la densidad de la niebla de Mie
float velo_niebla_cienaga() {
    return velo_estilo_actual().cienaga;
}

// Cuanto menos niebla de la manana (la tormenta violeta y el mar: siempre es por la manana)
float velo_niebla_manana() {
    return velo_estilo_actual().niebla_manana;
}

// El tiempo de la region para las nubes (temperatura, humedad, viento), y cuanto pesa sobre el de Photon
vec3 velo_tiempo_nubes(out float peso) {
    Estilo e = velo_estilo_actual();
    peso = velo_cuanto();
    return e.tiempo;
}

#endif // INCLUDE_VELO_CIELOS
