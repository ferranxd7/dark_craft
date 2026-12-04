"""Los bloques nuevos de Dark Craft (la gran reforma, parte 8b y siguientes): el catalogo, sus texturas de N x N (128) y todo
lo que necesita el juego (estados, modelos, modelos de objeto, etiquetas, nombres y la lista de Java).

Uso:
    python3 tools/bloques/bloques.py            # escribe texturas, JSON, CatalogoBloques.java y los nombres (lang)
    python3 tools/bloques/bloques.py --vista /tmp/vb   # ademas, hojas para revisar (cada textura repetida y un cubo)

Cada material tiene sus formas: B bloque, E escalera, L losa, M muro, C columna (con lado y tapa; un tronco lleva por
los lados las variantes de su corteza), V valla, P cancela (la puerta de la valla), D puerta, T trampilla; y sin sufijo
en el id: X planta, N capas de nieve, H hielo, R rama (Q ramita, U rama gruesa), O hojas, K racimo de hojas, G musgo que
cuelga, Y liana y A alfombra (hojarasca); ~ lo que flota en el agua (parte 8m).
Los ids: <id>, <id>_escalera, <id>_losa, <id>_muro, <id>_valla, <id>_cancela, <id>_puerta, <id>_trampilla.
"""
import json
import os
import sys
import zlib

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pintor as P  # noqa: E402
import madera as W  # noqa: E402
import terreno as T  # noqa: E402
import arboles as A  # noqa: E402
import metal as Me  # noqa: E402
import fuego as F  # noqa: E402
import muebles as Mu  # noqa: E402
import decoracion as De  # noqa: E402
import agua as Ag  # noqa: E402
import vivos as Vi  # noqa: E402
import obras as O  # noqa: E402
import regiones as Rg  # noqa: E402
import especies as Es  # noqa: E402
import adornos as Ad  # noqa: E402
import gotico as Go  # noqa: E402
import acantilado as Ac  # noqa: E402
import desierto as Ds  # noqa: E402
import ciudad as Ci  # noqa: E402
import casas as Cs  # noqa: E402
import atarazana as At  # noqa: E402
import rustico as Ru  # noqa: E402
import tejados as Tj  # noqa: E402
import math  # noqa: E402

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(RAIZ, "src", "main", "resources")
ASSETS = os.path.join(RES, "assets", "darkcraft")
DATA = os.path.join(RES, "data")
JAVA = os.path.join(RAIZ, "src", "main", "java", "com", "darkcraft", "bloques", "CatalogoBloques.java")

# ------------------------------------------------------------------ las rampas (de lo oscuro a lo claro)

R = {
    "granito": ["#1f1d1c", "#2c2a28", "#3a3734", "#48443f", "#56524c", "#645f58", "#726c64", "#817a70", "#90897e", "#a0988c",
                "#b1a99c", "#c3bbae"],
    "caliza": ["#3b352b", "#4d4538", "#605745", "#736853", "#867a62", "#988c73", "#a99d84", "#b8ad95", "#c6bca5", "#d3cab5",
               "#e0d8c5", "#ece6d6"],
    "basalto": ["#0c0b0e", "#141318", "#1c1b21", "#24232a", "#2d2c34", "#36353e", "#403f48", "#4a4952", "#55545e", "#61606a",
                "#6e6d77", "#7c7b85"],
    "frio": ["#1e2228", "#2a2f36", "#363c44", "#434952", "#505760", "#5d656e", "#6b737c", "#79818a", "#878f98", "#959da6",
             "#a4acb4", "#b3bbc2"],
    "pantano": ["#151a14", "#1e241c", "#272e24", "#30382d", "#3a4336", "#444e3f", "#4f5949", "#5a6453", "#666f5e", "#727b69",
                "#7f8775", "#8c9481"],
    "marmol": ["#8e8a84", "#a19d96", "#b3afa8", "#c3bfb8", "#d1cdc6", "#dcd8d1", "#e5e1da", "#ece9e3", "#f3f0eb", "#f9f7f3"],
    "marmol_negro": ["#08070a", "#0f0e12", "#16151a", "#1d1c22", "#24232a", "#2c2b33", "#35343d", "#3f3e48", "#4a4954"],
    "arenisca": ["#2a130c", "#3a1b11", "#4b2416", "#5c2e1c", "#6e3922", "#804429", "#924f30", "#a35b38", "#b36841", "#c2764b",
                 "#cf8556", "#db9462"],
    "ladrillo": ["#2e140e", "#401c13", "#522418", "#642c1d", "#763422", "#883c28", "#9a452e", "#ab5034", "#ba5c3c", "#c86a46",
                 "#d47a54"],
    "ladrillo_oscuro": ["#140f0f", "#1d1616", "#271e1e", "#312626", "#3b2f2e", "#463837", "#514140", "#5c4b49", "#685553",
                        "#745f5c"],
    "canto": ["#1f1c19", "#2b2723", "#38332d", "#453f38", "#524b43", "#5f574e", "#6c645a", "#7a7166", "#887f73", "#978d80",
              "#a69c8e"],
    "losa": ["#24221f", "#312e2a", "#3f3b36", "#4d4943", "#5b5650", "#69645d", "#77716a", "#867f77", "#958e85", "#a59d93",
             "#b5ada2"],
    # capas de encima y juntas
    "musgo": ["#1c2410", "#283318", "#344220", "#405128", "#4d6030", "#5a6f38", "#687d42", "#778c4e"],
    "escarcha": ["#9fb3c4", "#b4c6d4", "#c8d8e3", "#dbe7ef", "#ebf3f8", "#f7fbfd"],
    "verdin": ["#18240f", "#223316", "#2c421d", "#375224", "#43632c", "#4f7334", "#5c833e", "#6a9349"],
    "vena_gris": ["#6f6b66", "#7d7974", "#8c8882", "#9b9790", "#aaa69f", "#b8b4ad"],
    "vena_clara": ["#c9c5be", "#d3cfc8", "#dcd8d2"],
    "vena_plata": ["#4d4c55", "#5c5b65", "#6c6b75", "#7d7c86"],
    "vena_oro": ["#5a4318", "#7a5c22", "#9a752e", "#b88f3c", "#d2a94e", "#e8c467"],
    "cal": ["#4a453d", "#5d574d", "#716a5e", "#857d6f", "#999181", "#ada593", "#bfb7a5"],
    "tierra": ["#1d1610", "#272016", "#31291d", "#3c3324", "#473d2c"],
    "junta_oscura": ["#0e0c0c", "#161313", "#1f1b1b", "#282323"],
    # maderas (parte 8c)
    "m_negra": ["#08070a", "#0f0c0b", "#17120f", "#1f1813", "#271f18", "#30261d", "#3a2e23", "#453629", "#513f30", "#5d4837"],
    "m_roble": ["#1a0f08", "#24160c", "#2f1d10", "#3b2514", "#472d19", "#54361e", "#613f24", "#6e492a", "#7c5331", "#8a5e39",
                "#986942"],
    "m_gris": ["#151413", "#1f1d1b", "#2a2724", "#36322e", "#423d38", "#4e4842", "#5b544d", "#686058", "#766d64", "#847a70",
               "#93887d"],
    "m_ceniza": ["#2e2924", "#3c362f", "#4b443b", "#5a5247", "#6a6154", "#7a7061", "#8a806f", "#9b907e", "#aca08e",
                 "#bdb19f", "#cdc2b0"],
    "m_podrida": ["#0c0d08", "#13140c", "#1b1b11", "#232315", "#2c2b1a", "#35331f", "#3f3c25", "#49452b", "#544f31", "#5f5938"],
    "m_quemada": ["#040404", "#090808", "#0f0d0c", "#161311", "#1d1916", "#251f1b", "#2e2620", "#382e26"],
    "m_caoba": ["#150605", "#200a07", "#2b0f0a", "#36140d", "#421a10", "#4f2014", "#5c2718", "#692e1c", "#773521", "#853d26"],
    # las maderas pintadas de la ciudad baja (parte 10q: puertas, postigos y barandillas), la pintura gastada
    "m_azul": ["#0b121c", "#111b29", "#172537", "#1e3045", "#263c54", "#2f4863", "#395572", "#446281", "#506f8f", "#5d7c9c",
               "#6b8aa8"],
    "m_verde": ["#0b140f", "#112016", "#172b1d", "#1e3725", "#26432d", "#2e4f35", "#375c3e", "#416948", "#4b7652", "#56835c",
                "#629066"],
    "m_rojo": ["#1a0806", "#270c09", "#35110c", "#43160f", "#521c13", "#612217", "#70291b", "#7f3020", "#8e3826", "#9c412c",
               "#a94b33"],
    "hierro": ["#0b0b0d", "#141417", "#1e1e22", "#29292e", "#35353b", "#424249", "#505058", "#5f5f68", "#707079"],
    "enlucido": ["#5b564c", "#6a6458", "#797265", "#888172", "#978f80", "#a69e8e", "#b4ac9c", "#c2baaa", "#cec7b8", "#d9d3c5"],
    "pizarra": ["#0b0c0f", "#121418", "#1a1d22", "#22262c", "#2b3037", "#353a42", "#3f454e", "#4a505a", "#565d67", "#626974"],
    "pizarra_azul": ["#0a0c12", "#10141c", "#171c26", "#1f2531", "#272e3c", "#303848", "#3a4254", "#454d60", "#50596c"],
    "teja": ["#200b06", "#2e1009", "#3d150c", "#4c1b0f", "#5b2112", "#6b2816", "#7a2f1a", "#8a371f", "#994026", "#a84a2e",
             "#b65537"],
    "liquen": ["#6e6a4c", "#7f7a57", "#908a62", "#a29b6e"],
    # terreno (parte 8d)
    "tierra": ["#130d09", "#1c140e", "#261b13", "#302218", "#3a2a1e", "#453224", "#503b2a", "#5c4431", "#684e38", "#755841"],
    "tierra_seca": ["#2c2319", "#3a2f22", "#48392b", "#574535", "#665140", "#755e4b", "#846b57", "#937963", "#a2876f"],
    "barro_t": ["#0e0b08", "#16110c", "#1e1810", "#271f15", "#30261a", "#3a2e20", "#443626", "#4f3f2d", "#a08f78"],
    "turba": ["#0b0a07", "#12100b", "#19160f", "#211d14", "#2a2419", "#332b1e", "#3d3324", "#473b2a"],
    "ceniza": ["#2a2826", "#3a3734", "#4b4743", "#5c5853", "#6e6964", "#807a75", "#928c86", "#a59f99", "#b8b2ab", "#cbc5be"],
    "grava": ["#121110", "#1e1c1a", "#2b2825", "#383430", "#46413c", "#544e48", "#625b54", "#716962", "#80776f", "#90867d"],
    "arena": ["#4a4232", "#5c523e", "#6f634b", "#827458", "#958666", "#a69774", "#b6a783", "#c5b692", "#d3c4a2"],
    "arena_gris": ["#2d2c2a", "#3c3a37", "#4b4945", "#5b5853", "#6b6862", "#7c7872", "#8d8983", "#9e9a94"],
    "arena_negra": ["#08080a", "#0f0f12", "#17171b", "#1f1f24", "#28282e", "#323239", "#3c3c44", "#47474f"],
    "nieve": ["#7c8796", "#8d98a6", "#9fa9b6", "#b1bac5", "#c3cbd4", "#d4dbe2", "#e3e8ee", "#f0f3f6", "#fafcfd"],
    "hielo": ["#3f5f7a", "#4d6f8b", "#5c809c", "#6c91ad", "#7ea2bc", "#91b3ca", "#a6c4d7", "#bbd4e3", "#d1e4ee", "#e8f2f7"],
    "musgo_s": ["#141c0c", "#1c2711", "#243216", "#2d3e1b", "#364a21", "#405727", "#4b642e", "#567136", "#62803f"],
    "h_palida": ["#2a2a1a", "#3a3923", "#4b492d", "#5c5a37", "#6d6a42", "#7e7b4d", "#8f8b59", "#a09c66", "#b1ac74", "#c1bc83"],
    "h_verde": ["#0d1a0c", "#132411", "#1a2f16", "#213a1b", "#294621", "#315227", "#3a5f2e", "#446c35", "#4e793d", "#598745"],
    "h_marchita": ["#1d190e", "#2a2413", "#372f19", "#453a1f", "#534526", "#61512d", "#6f5d35", "#7e6a3e", "#8c7747"],
    "h_pantano": ["#10140b", "#171c0f", "#1f2514", "#272e19", "#30381e", "#3a4224", "#444c2a", "#4f5731", "#5a6238"],
    "roca": ["#1a1918", "#252422", "#312f2c", "#3d3a37", "#4a4642", "#57534e", "#64605a", "#726d67", "#807a74", "#8f8982",
             "#9e9790"],
    "roca_oscura": ["#09090b", "#111114", "#19191d", "#222226", "#2b2b30", "#35353a", "#3f3f45", "#4a4a51", "#56565d"],
    "caliza_n": ["#3c362d", "#4d463b", "#5f564a", "#71675a", "#83786a", "#95897a", "#a69a8b", "#b7ab9c", "#c7bcad", "#d6ccbe"],
    "pizarra_n": ["#0e1012", "#16191c", "#1f2226", "#282c31", "#32363c", "#3c4148", "#474c54", "#525861", "#5e646e"],
    "arenisca_n": ["#2f170e", "#3f2014", "#50291a", "#623321", "#743d28", "#86482f", "#985437", "#a96040", "#b96d4a", "#c87b55"],
    "toba": ["#1e1a17", "#2b2622", "#38322d", "#463f39", "#544c45", "#635a52", "#72685f", "#81776d"],
    # plantas
    "p_palida": ["#3a3620", "#545030", "#6e6941", "#888252", "#a29b64", "#bab278", "#cfc78d"],
    "p_verde": ["#13240f", "#1d3416", "#28451e", "#345627", "#406830", "#4d7a3a", "#5a8c45"],
    "p_marchita": ["#2a2010", "#3d2f18", "#504020", "#64502a", "#786134", "#8b723f", "#9e844b"],
    "p_helecho": ["#10200e", "#183015", "#21411d", "#2b5226", "#36642f", "#42763a", "#4f8946"],
    "p_seco": ["#1f1712", "#2e231a", "#3d2f23", "#4d3c2d", "#5e4a38", "#6f5944", "#816950"],
    "f_blanca": ["#8c8a86", "#b4b1ab", "#d6d3cc", "#f0eee8"],
    "f_roja": ["#3e0a0a", "#6b1212", "#981c1a", "#c42e26"],
    "f_azul": ["#1e2a4e", "#2e4274", "#4762a0", "#6a8cc8"],
    "f_centro": ["#6b5a1c", "#a8902e", "#d8c048"],
    "hongo_rojo": ["#2a0907", "#4a120d", "#6b1c14", "#8e281c", "#b03826", "#c95436"],
    "hongo_palido": ["#4e463c", "#6a6052", "#877b6a", "#a49783", "#c0b49e"],
    "pie_hongo": ["#5a5248", "#7a7064", "#9a8f81", "#bab0a1"],
    "junco": ["#1a2410", "#263318", "#334320", "#41542a", "#4f6534", "#5e763f"],
    "espiga": ["#1e120a", "#2e1c10", "#3f2716", "#51331e"],
    # arboles (parte 8e): cortezas, maderas de dentro, hojas
    "c_roble": ["#120e0b", "#1a1510", "#231c16", "#2c241c", "#352c23", "#3f352a", "#4a3e31", "#554839", "#615241", "#6d5c4a",
                "#7a6754"],
    "c_ceniza": ["#2a2826", "#3b3835", "#4e4a46", "#625d58", "#77716b", "#8b857e", "#9e9891", "#b0aaa3", "#c1bbb4", "#d0cbc4",
                 "#ddd8d2"],
    "c_muerto": ["#1c1b1a", "#2a2826", "#393633", "#494541", "#5a5650", "#6b6660", "#7d7770", "#8f8981", "#a19a92", "#b2aba3"],
    "c_pantano": ["#0b0c08", "#12130d", "#191b12", "#212318", "#292b1e", "#323425", "#3b3d2c", "#454634", "#4f503c", "#595a44"],
    "c_sangre": ["#0d0505", "#160808", "#200b0b", "#2a0f0e", "#351312", "#401716", "#4c1c1a", "#58211e", "#652723", "#722d28"],
    "c_pino": ["#140b07", "#1d110b", "#27170f", "#311e14", "#3c2519", "#472c1e", "#533424", "#5f3c2a", "#6b4531", "#784e38",
               "#855840"],
    "m_pino": ["#2e2213", "#3d2e1a", "#4d3a21", "#5d4729", "#6d5432", "#7d613b", "#8d6f45", "#9c7d50", "#ab8b5b", "#ba9a67"],
    "o_roble": ["#0a1407", "#0f1c0b", "#15250f", "#1b2f13", "#223918", "#29431d", "#314e23", "#39592a", "#426431", "#4c7039",
                "#567c42"],
    "o_otono": ["#1f0b04", "#2e1206", "#3e1a08", "#4f230b", "#602d0e", "#713812", "#824417", "#93501d", "#a35d24", "#b26b2d",
                "#c07936"],
    "o_ceniza": ["#2a2a18", "#383820", "#474629", "#575532", "#67643c", "#777447", "#878352", "#97925e", "#a6a16b", "#b5b079",
                 "#c3be88"],
    "o_pantano": ["#0b0f07", "#10150a", "#161c0e", "#1c2312", "#232b16", "#2a331b", "#323b20", "#3a4426", "#434d2c", "#4c5633"],
    "o_sangre": ["#1a0405", "#280607", "#37090a", "#470c0d", "#580f10", "#691314", "#7a1819", "#8b1e1e", "#9c2524", "#ad2d2b"],
    "o_pino": ["#060d0b", "#0a1410", "#0e1b16", "#13231c", "#182b22", "#1e3329", "#243c30", "#2b4537", "#334e3f", "#3b5847"],
    "colgante": ["#1b2112", "#262e19", "#323b21", "#3e4829", "#4a5532", "#57623c", "#647046", "#717e51"],
    "barba": ["#2b2d29", "#3b3e39", "#4c4f49", "#5d605a", "#6f726b", "#81847d", "#93968f"],
    "t_liana": ["#141a0c", "#1d2611", "#263217", "#30401d"],
    "t_liana_seca": ["#1a120c", "#261b12", "#332419", "#402e20"],
    "pinocha": ["#2a160b", "#3c2010", "#4f2b16", "#62371c", "#754423", "#88512b"],
    # metal y vidrio (parte 8f)
    "hierro_n": ["#08090b", "#101216", "#181b20", "#21252b", "#2b3037", "#363b43", "#424851", "#4f565f", "#5e656e", "#6e757e",
                 "#80878f"],
    "oxido": ["#2a1206", "#3e1a08", "#55230b", "#6c2e0f", "#843a14", "#9a4719", "#ad5620", "#bd6629"],
    "oro": ["#2b1d08", "#40290b", "#57380f", "#6e4913", "#875b18", "#a06f1e", "#b98526", "#cf9b30", "#e2b13f", "#f0c652",
            "#f8db74"],
    "bronce": ["#180f09", "#24180e", "#322113", "#412b18", "#50361e", "#604124", "#704d2b", "#815a33", "#92673c"],
    "verdin_b": ["#2d4a3e", "#3a5e4f", "#4a7362", "#5b8875", "#6d9d89", "#82b29d", "#98c5b1"],
    "v_rojo": ["#3a0608", "#560a0c", "#741012", "#921818", "#ad2420", "#c4352a", "#d64b37"],
    "v_oro": ["#5a3006", "#7d460a", "#a05f10", "#c27a18", "#dc9626", "#eeb33c"],
    "v_blanco": ["#8a8f86", "#a8aca2", "#c4c7bd", "#dcdfd6"],
    "v_azul": ["#06103a", "#0a1a58", "#102778", "#183696", "#2447b0", "#355ac6", "#4a70d8"],
    "v_verde": ["#06280e", "#0a3a16", "#104f1f", "#18652a", "#227b36", "#2f9244", "#40a855"],
    "v_violeta": ["#22063a", "#320a54", "#441070", "#58188c", "#6c24a6", "#8135bc", "#9649ce"],
    # el fuego de siete colores (parte 8g) y las velas
    "f_natural": ["#3a0a02", "#6a1504", "#9a2606", "#c73d08", "#e85c0c", "#f8821a", "#ffa832", "#ffc957", "#ffe48a", "#fff6cf"],
    "f_almas": ["#06123a", "#0a2466", "#123a94", "#1d58bd", "#2f7ad8", "#4a9de8", "#6fbff2", "#9adcf8", "#c8f0fc", "#f0fcff"],
    "f_veneno": ["#0b2a06", "#14460a", "#1f6410", "#2c8418", "#3ca322", "#55c032", "#7ad84c", "#a6ec76", "#d2f8b0", "#f4fee8"],
    "f_arcano": ["#22063a", "#3a0a62", "#55128c", "#7420b4", "#9334d2", "#ae52e6", "#c678f2", "#dca2f8", "#eecbfc", "#faf0ff"],
    "f_sangre": ["#2a0204", "#4c0408", "#70080e", "#960e16", "#b81a1e", "#d42e26", "#e84a36", "#f47456", "#fca48a", "#ffd8cc"],
    "f_sagrado": ["#4a2a04", "#7a4806", "#a8680a", "#cf8a10", "#eaaa1e", "#f8c63a", "#ffdc62", "#ffec96", "#fff6c8", "#fffcf0"],
    "f_escarcha": ["#1a2a3a", "#2a4458", "#3e6078", "#58809a", "#78a2b8", "#9cc2d2", "#bedbe6", "#dcedf3", "#f0f8fb", "#ffffff"],
    "cera_blanca": ["#6e6656", "#8a8270", "#a69e8a", "#c0b9a4", "#d6d0bc", "#e8e3d2", "#f4f1e6"],
    "cera_negra": ["#08080a", "#111114", "#1a1a1f", "#24242a", "#2f2f36", "#3b3b43", "#484851"],
    "cera_roja": ["#2a0606", "#460a0a", "#621010", "#7e1816", "#98221e", "#b02e28", "#c43c34"],
    "trapo": ["#0a0806", "#14100b", "#1e1810", "#2a2116", "#372b1d", "#453624"],
    # telas y hueso (parte 8i)
    "t_rojo": ["#2a0606", "#460a0a", "#621010", "#7e1816", "#98221e", "#b02e28", "#c43c34"],
    "t_negro": ["#08080a", "#111114", "#1a1a1f", "#24242a", "#2f2f36", "#3b3b43"],
    "t_azul": ["#06103a", "#0a1a58", "#102778", "#183696", "#2447b0", "#355ac6"],
    "t_verde": ["#0a2214", "#12341e", "#1c4a2a", "#286238", "#347a46"],
    "t_gris": ["#2b2d29", "#3b3e39", "#4c4f49", "#5d605a", "#6f726b"],
    "hueso": ["#3e3528", "#5a4e3c", "#776a52", "#958769", "#b0a280", "#c8bb98", "#ddd2b2"],
    # lo vivo y lo que se rompe (parte 8k)
    "carne": ["#2a0608", "#4a0c10", "#6c1418", "#8c2026", "#a8343a", "#c04c50", "#d46a6a", "#e48c88"],
    "venas": ["#1a0204", "#30060a", "#4a0c12", "#62141c"],
    "raiz": ["#120a06", "#1e120a", "#2c1b0f", "#3c2614", "#4e321a", "#624021", "#784f2a", "#8e6036", "#a37446"],
    "raiz_colgante": ["#140d08", "#1f150c", "#2b1d11", "#382616", "#46301c", "#553a22"],
    "barro_cocido": ["#3a1a0c", "#552612", "#70341a", "#8a4424", "#a2562e", "#b86a3c", "#c8804e"],
    "cristal_blanco": ["#5a6470", "#7a8692", "#9aa6b2", "#bcc6d0", "#dce4ea", "#f4f8fb"],
    # lo que faltaba (parte 8l)
    "cuerda": ["#2e2112", "#45331d", "#5e4829", "#7a6138", "#957a4a", "#ae935e", "#c6ac76"],
    # las regiones del mapa (parte 8m): hierbas, suelos, rocas, menas y plantas
    "h_dorada": ["#2a1e0c", "#3a2a10", "#4c3714", "#5f4518", "#73541c", "#876421", "#9b7527", "#ae872e", "#c09a37", "#d0ad42"],
    "h_roja": ["#1c0606", "#2a0a09", "#3a0e0c", "#4b1310", "#5c1814", "#6e1d18", "#80231c", "#922a21", "#a33227"],
    "h_penumbra": ["#0c0a16", "#13101f", "#1a1629", "#221c34", "#2a223f", "#33294a", "#3c3056", "#463862", "#50406e"],
    "h_brezal": ["#17120d", "#221a12", "#2e2318", "#3a2c1e", "#463625", "#52402c", "#5f4a34", "#6c553c", "#79603f"],
    "h_tundra": ["#1a1d18", "#252923", "#31362e", "#3d4339", "#4a5045", "#575e52", "#656c5f", "#737a6d", "#81887b"],
    "h_salina": ["#0d1a16", "#13241f", "#192f28", "#203a32", "#27463c", "#2f5246", "#385e51", "#416a5c", "#4b7767"],
    "tierra_roja": ["#1a0806", "#260c08", "#33110b", "#40160e", "#4d1b12", "#5b2116", "#69271b", "#772e20", "#853626"],
    "tierra_umbria": ["#07070a", "#0d0d12", "#13131a", "#1a1a22", "#21212b", "#292935", "#31313f", "#3a3a4a"],
    "tierra_helada": ["#1e2226", "#2a2f34", "#363c42", "#434a51", "#505860", "#5e666e", "#6c757d", "#7b848c"],
    "hifas": ["#1a3a4a", "#2a5a6a", "#3e7a8a", "#56a0aa", "#7ec4c6"],
    "arcilla": ["#3a220e", "#4c2e13", "#5f3b19", "#72481f", "#865626", "#99652e", "#ab7437", "#bc8441", "#cb944c"],
    "arena_blanca": ["#6e6a5e", "#828074", "#97948a", "#aba99f", "#bebcb3", "#d0cfc6", "#e0e0d8", "#eeeee8"],
    "concha": ["#8a7a6a", "#b0a090", "#d4c6b6", "#efe4d8", "#fbf4ec"],
    "arena_roja": ["#3a160a", "#4e1f0e", "#632913", "#783418", "#8c3f1e", "#9f4b25", "#b0582d", "#c06636"],
    "lodo": ["#060504", "#0c0a08", "#13100c", "#1a1610", "#221c15", "#2a231a", "#332a1f", "#3c3125", "#8a7e6a"],
    "ceniza_v": ["#0c0b0b", "#161414", "#201d1c", "#2b2725", "#36312f", "#423c39", "#4e4744", "#5a5350"],
    "neviza": ["#6f7d90", "#8090a2", "#92a2b3", "#a5b4c4", "#b8c6d4", "#cbd7e2", "#dde6ee", "#ecf2f7", "#f8fbfd"],
    "marina": ["#1d2124", "#282d31", "#343a3e", "#40474c", "#4d555a", "#5b6368", "#697277", "#788186", "#879095", "#979fa3"],
    "sal": ["#a8aaa4", "#bec0ba", "#d2d4ce", "#e4e6e0", "#f2f3ef"],
    "bellota": ["#3e3a34", "#5a554c", "#787264", "#968f7e", "#b2ab98", "#ccc5b2"],
    "estrato_rojo": ["#2a0e08", "#3c150b", "#4f1c0f", "#622413", "#752c18", "#88351d", "#9a3f23", "#ab4a2a", "#bb5632", "#c9633b"],
    "estrato_ocre": ["#3a240c", "#4e3210", "#634115", "#78511b", "#8d6122", "#a1722a", "#b38333", "#c4943e", "#d3a54a"],
    "estrato_crema": ["#4a4030", "#5e533f", "#73674f", "#887b60", "#9c8f72", "#b0a385", "#c2b698", "#d2c8ab", "#e0d7bd"],
    "escoria": ["#0a0606", "#140c0b", "#1e1210", "#291815", "#341e1a", "#40251f", "#4c2c24", "#58332a", "#643a30"],
    "escoria_roja": ["#1a0604", "#2c0c07", "#40130b", "#541a0f", "#682214", "#7c2b1a", "#903520", "#a24027"],
    "obsidiana": ["#030205", "#07060b", "#0c0a12", "#120f1a", "#191522", "#211c2c", "#2a2437", "#352e44", "#433a54", "#56497a",
                  "#7a6aa8"],
    "lava_costra": ["#060404", "#0e0908", "#170e0c", "#201410", "#2a1a14", "#352119", "#40281e", "#4c3024"],
    "ferrosa": ["#141516", "#1e2021", "#292b2c", "#343637", "#404243", "#4c4e4f", "#595b5c", "#666868", "#747575", "#838383"],
    "helada": ["#1a222c", "#232d39", "#2d3946", "#384554", "#445262", "#516070", "#5f6e7e", "#6e7d8c", "#7e8c9a", "#8f9ca8"],
    "blanca": ["#6a665e", "#7c776e", "#8e897f", "#a09b90", "#b2ada2", "#c3beb3", "#d3cfc4", "#e1ded4", "#eeebe3"],
    "pedernal": ["#141416", "#222226", "#323238", "#44444c", "#5a5a64", "#727280"],
    "carmesi": ["#120505", "#1c0807", "#270b0a", "#320f0d", "#3e1311", "#4a1815", "#561d1a", "#62221f", "#6e2824", "#7b2f2a"],
    "umbria": ["#06070b", "#0b0d13", "#10131b", "#161a23", "#1c212c", "#232935", "#2b313f", "#333a49", "#3c4454", "#8fa6c2"],
    "liquen_am": ["#4a4a18", "#5e5e20", "#76762a", "#929236", "#acac44", "#c4c45a"],
    "liquen_bl": ["#6a706a", "#8a8f88", "#a6aba3", "#c0c4bc", "#d6d9d2"],
    "liquen_na": ["#5a2e0c", "#6a3a10", "#8a4e16", "#aa641e", "#c47c2a", "#d8963e"],
    "glaciar": ["#0c2a44", "#123656", "#1a4468", "#23537a", "#2e628a", "#3b729a", "#4a82a8", "#5b93b6", "#6ea4c3", "#84b6d0",
                "#9cc8dc", "#bcdcea"],
    "mena_hierro": ["#2a120a", "#3a1a0c", "#5a2a12", "#7a3c1a", "#985024", "#b06a36", "#c48a5a", "#d8b08a"],
    "carbon": ["#020203", "#070709", "#0d0d10", "#141418", "#1d1d23", "#2a2a33", "#3c3c48", "#585868"],
    "p_dorada": ["#3a2a0c", "#55400f", "#715714", "#8c6e1b", "#a68623", "#bd9d2e", "#d1b33c"],
    "p_roja": ["#2a0606", "#430b0a", "#5e110e", "#781814", "#91201a", "#a82a22", "#bc372c"],
    "p_penumbra": ["#14102a", "#1f193e", "#2b2352", "#382e66", "#463a7a", "#55488e", "#6558a2"],
    "p_brezo": ["#162012", "#1f2c18", "#2a381f", "#354526", "#41522e"],
    "f_brezo": ["#2a1030", "#45194c", "#622468", "#7f3284", "#9a46a0", "#b462ba"],
    "p_aulaga": ["#0e1c0c", "#152612", "#1d3118", "#263d1f", "#2f4926", "#39562e"],
    "f_aulaga": ["#5a4108", "#84600c", "#ad8212", "#d4a61e", "#f0c637", "#fbe07a"],
    "p_espino": ["#120c0a", "#1c1410", "#271c16", "#33251d", "#3f2e24", "#4c382c"],
    "p_tundra": ["#3a0c06", "#561408", "#721e0c", "#8c2c12", "#a43e1a", "#ba5426"],
    "f_oro": ["#5a3a06", "#8a5c0a", "#b88210", "#dcaa22", "#f2cc4a", "#fbe58e"],
    "f_luna": ["#3a4a6a", "#5a74a0", "#86a6d0", "#b8d4f0", "#e8f4ff"],
    "f_luna_c": ["#6a8ab0", "#a6c8ea", "#e6f6ff"],
    "f_cardo": ["#3a1440", "#5a2262", "#7c3486", "#9e4aa8", "#be66c6", "#d68ad8"],
    "p_cardo": ["#16241c", "#203428", "#2b4534", "#375741", "#44694e", "#527b5c"],
    "hongo_luz": ["#06303a", "#0a4a56", "#106874", "#1a8a94", "#2eaeb2", "#58d0cc", "#96ecdf", "#d4fff4"],
    "pie_luz": ["#1e3a3a", "#2e5858", "#467a78", "#6a9e9a", "#9ac6c0"],
    "hongo_carmesi": ["#2a0404", "#480808", "#680d0c", "#881512", "#a41f18", "#bc2e22", "#d04636"],
    "hongo_cienaga": ["#1e1a0c", "#2e2812", "#40381a", "#534a23", "#665c2e", "#7a6f3a", "#8e8248"],
    "pie_cienaga": ["#3a3628", "#524c3a", "#6c654e", "#878064", "#a29b7e"],
    "trebol": ["#0f2410", "#173418", "#204620", "#2a582a", "#356a34", "#417c3f", "#78a874"],
    "espiga_trigo": ["#4a3410", "#6a4c16", "#8c661e", "#ae8228", "#cc9e36", "#e2b84a", "#f0d27a"],
    "p_costa": ["#0e2420", "#16342e", "#1f463d", "#29584c", "#346a5c", "#407c6c", "#4e8e7c"],
    "enea": ["#1e0f08", "#2e170c", "#3f2012", "#512a18", "#63341f", "#753f26"],
    "nenufar": ["#0a1c0a", "#10280f", "#163414", "#1d421a", "#255020", "#2e5e27", "#386c2f", "#447a38", "#9cc29a"],
    "f_nenufar": ["#8a6a72", "#b48e96", "#d8b4ba", "#f0d6da", "#fcf0f2"],
    "lenteja": ["#14300c", "#1c4010", "#265216", "#30641c", "#3c7624", "#4a882e", "#5c9a3a"],
    "espeleotema": ["#2a241e", "#3a3229", "#4c4235", "#5e5242", "#716350", "#84755f", "#97876f", "#aa9a80"],
    "raiz_luz": ["#0e1a1c", "#15292c", "#1c3a3e", "#245052", "#2e6a6a", "#3a8a86", "#52aca4", "#7ccfc2"],
    # los arboles nuevos (parte 8n)
    "c_sauce": ["#14110e", "#1e1a15", "#29241d", "#342e26", "#40392f", "#4c4438", "#595042", "#665c4c", "#736857", "#807462"],
    "m_sauce": ["#2a2620", "#38332b", "#474036", "#564e42", "#665d4f", "#766c5d", "#867b6b", "#968b7a", "#a69b8a", "#b5ab9a"],
    "o_sauce": ["#0e140c", "#141c10", "#1b2615", "#23301b", "#2c3b22", "#36472a", "#415333", "#4d603d", "#5a6d48", "#687b55",
                "#7d8f6c"],
    "c_alamo": ["#3a3833", "#55524a", "#706c63", "#8a867c", "#a4a095", "#bab6ab", "#cdc9bf", "#dddad1", "#eae8e1", "#f4f3ee"],
    "m_alamo": ["#3a3428", "#4c4536", "#5f5745", "#726955", "#857c66", "#988f78", "#aaa18a", "#bcb39c", "#cdc5af", "#ddd6c2"],
    "o_alamo": ["#2a1804", "#3e2406", "#543208", "#6a420b", "#81530f", "#986514", "#ae781b", "#c28c24", "#d4a030", "#e2b440",
                "#eec65a"],
    "c_penumbra": ["#06050a", "#0b0a12", "#110f1a", "#171522", "#1e1b2b", "#252134", "#2d283e", "#352f48", "#3e3753"],
    "m_penumbra": ["#0c0a14", "#14111f", "#1c182a", "#252036", "#2e2842", "#38314f", "#423a5c", "#4d4469", "#584e76"],
    "o_penumbra": ["#0a0716", "#100b21", "#16102c", "#1d1538", "#251b45", "#2e2252", "#38295f", "#43316d", "#4f3a7b", "#5c448a"],
    "vena_penumbra": ["#1e1640", "#2a2058", "#382c72", "#46388a", "#5646a0"],
    "c_petrificado": ["#2a2826", "#3a3734", "#4b4743", "#5c5853", "#6e6964", "#807a75", "#928c86", "#a59f99", "#b8b2ab"],
    "agata": ["#241c18", "#34281f", "#463628", "#584432", "#6a523c", "#7c6248", "#8e7256", "#a08466", "#b29878", "#c4ac8e",
              "#d4c2a8", "#e6dccb"],
    "c_aureo": ["#2e2416", "#43361f", "#5a4a2a", "#715e36", "#887344", "#9e8854", "#b29c66", "#c4b07c", "#d4c496", "#e2d6b2"],
    "m_aureo": ["#4a3a1c", "#62502a", "#7a6638", "#927e48", "#aa965a", "#c0ae6e", "#d4c486", "#e4d8a0", "#f0e8bc"],
    "vena_aurea": ["#c08410", "#dca01c", "#f0bc30", "#fad458", "#fee88e", "#fff6c8"],
    "o_aureo": ["#5a3a06", "#76500a", "#94680e", "#b28214", "#cc9c1e", "#e0b42c", "#eec840", "#f6d85c", "#fbe684", "#fef2b4"],
    "c_anciano": ["#0a0908", "#110f0d", "#181512", "#201c18", "#28231e", "#302a24", "#39322b", "#423a32", "#4c4339"],
    "o_anciano": ["#060c05", "#0a1208", "#0e190b", "#13200f", "#182813", "#1e3018", "#25391d", "#2c4223", "#344c29", "#3d5630"],
    "seta": ["#06202a", "#0a2e3c", "#0e3c4e", "#144c60", "#1a5c72", "#226c82", "#2c7c92", "#388ca0"],
    "seta_luz": ["#2a8aa0", "#46a8b8", "#6cc6cc", "#98e0dc", "#c8f4ec", "#f0fffa"],
    "pie_seta": ["#4a4e4c", "#626866", "#7c8280", "#969c98", "#b0b4ae", "#c8cac2", "#dcddd4", "#ecece4"],
    "laminas": ["#1c2a2e", "#2a3c40", "#3a4e52", "#4c6266", "#60767a", "#748a8c", "#8a9ea0"],
    # la construccion y la decoracion (parte 8o)
    "acero": ["#2a2e33", "#3a3f45", "#4b5158", "#5d646b", "#70777e", "#848b92", "#999fa5", "#aeb3b8", "#c3c7cb", "#d8dbde",
              "#eceef0"],
    "cuero": ["#1e120a", "#2c1a0f", "#3b2314", "#4a2d1a", "#5a3720", "#6a4227", "#7b4e2f", "#8c5a38", "#a06a44"],
    "terciopelo_rojo": ["#1e0306", "#32050a", "#48080e", "#5e0c14", "#76121a", "#8e1a22", "#a6242c", "#bc3238"],
    "terciopelo_azul": ["#04081e", "#060e32", "#0a1648", "#10205e", "#182c76", "#22388e", "#2e46a4", "#4058b8"],
    "pergamino": ["#5a4a30", "#7a6844", "#9a8858", "#b8a670", "#d0c08a", "#e2d4a4", "#efe4bc"],
    "espejo": ["#3a4450", "#56626e", "#76828e", "#98a4ae", "#bcc6ce", "#dfe6ea", "#f6f9fa"],
    "agua_pila": ["#0a2a3a", "#10384c", "#17485e", "#205a72", "#2b6c86", "#3a809a", "#5096ae", "#7cb6c8", "#c0e2ea"],
    "liquido_verde": ["#0c2a06", "#14420a", "#1e5e10", "#2c7a18", "#3e9822", "#58b432", "#80cc52", "#b8e690"],
    "liquido_rojo": ["#2a0206", "#44040c", "#600812", "#7e0e1a", "#9a1824", "#b42430", "#cc3a44", "#e06a6a"],
    "liquido_azul": ["#060c3a", "#0a1658", "#102278", "#183296", "#2446b0", "#3a5cc6", "#5a7ad8", "#8aa4ea"],
    "saco": ["#3a2c1a", "#4e3c24", "#63502f", "#78643a", "#8c7846", "#a08c54", "#b2a064"],
    "mimbre": ["#3a2810", "#523a18", "#6c4e22", "#86632e", "#9e793c", "#b48e4c", "#c6a25e"],
    "manzana": ["#3a0606", "#5a0c0a", "#7a1410", "#9a1e16", "#b82a1e", "#d23e2a", "#e86a4a", "#f6b49a"],
    "pluma": ["#6a6a66", "#8a8a84", "#aaa9a2", "#c8c7c0", "#e2e1da", "#f4f3ee"],
    "pelaje": ["#140c08", "#22150e", "#311f14", "#40291b", "#503422", "#61402a", "#734c33", "#86593c"],
    "cielo": ["#2a3a5a", "#3e5276", "#566c92", "#7488aa", "#98a2b6", "#c0b4a8", "#e0c49a", "#f2d6a4"],
    "monte": ["#1a1e2a", "#262c3c", "#343c4e", "#444e60", "#566072", "#6a7486"],
    "prado": ["#14240e", "#1e3414", "#2a461a", "#365822", "#446a2a", "#527a34"],
    "fondo_cuadro": ["#0a0806", "#16110c", "#241c14", "#33281c", "#443626", "#584834", "#6c5a44"],
    "serpentina": ["#08140e", "#0e2016", "#142c1e", "#1c3a27", "#244830", "#2e563a", "#3a6646", "#487654", "#588662"],
    "paja_t": ["#2a2010", "#3e3018", "#544222", "#6a552c", "#806838", "#967c46", "#aa9056", "#bca468"],
    "cobre": ["#1e0e08", "#2e160c", "#401f10", "#542a15", "#68361b", "#7c4322", "#90512a", "#a46034"],
}
RAMPAS = {k: P.Rampa(v) for k, v in R.items()}


def con_junta(L, piedra, junta=None, tramado=0.7):
    """Las piedras con su rampa y las juntas con la suya (o con la misma, si no hay)."""
    rgb = RAMPAS[piedra].pintar(L.v, tramado)
    if junta:
        jv = np.clip((L.v - 0.04) / 0.86, 0, 1) if junta == "cal" else np.clip(L.v * 3.0, 0, 1)
        rj = RAMPAS[junta].pintar(jv, tramado)
        m = (L.piedra < 0)[..., None]
        rgb = np.where(m, rj, rgb)
    return rgb


def capa(rgb, rampa, mascara, luz, tramado=0.8):
    """Una capa (vetas...) encima, a pixeles enteros: su rampa con la luz dada, donde dice la mascara."""
    m = P.dura(mascara, tramado)
    encima = RAMPAS[rampa].pintar(np.clip(luz, 0, 1), 0.5)
    return np.where(m[..., None], encima, rgb)


def capa_bultos(rgb, rampa, mascara, s, base=0.45, sombra=0.22, tramado=0.8):
    """Una capa con cuerpo (musgo, nieve): bultitos, el borde de arriba claro y el de abajo oscuro, y la sombra que echa
    sobre la piedra de debajo."""
    m = P.dura(mascara, tramado)
    bulto = P.ruido(s + 31, base=32, octavas=1)
    arriba = m & ~np.roll(m, 1, axis=0)
    abajo = m & ~np.roll(m, -1, axis=0)
    luz = base + 0.34 * (bulto - 0.5) + 0.22 * arriba - 0.20 * abajo
    encima = RAMPAS[rampa].pintar(np.clip(luz, 0, 1), 0.5)
    if sombra:
        bajo = np.roll(m, 1, axis=0) & ~m
        rgb = np.where(bajo[..., None], rgb * (1 - sombra), rgb)
    return np.where(m[..., None], encima, rgb)


# ------------------------------------------------------------------ las recetas de las texturas (s: la de la variante,
# b: la comun a todas las variantes del bloque)

def t_sillar_gris(s, b):
    return con_junta(P.sillares(s, granos=0.05, borde=b), "granito")


def t_sillar_palido(s, b):
    L = P.sillares(s, hiladas=(21, 21, 22), anchos=(22, 44), base=0.60, granos=0.01, grietas=0.2, borde=b)
    return con_junta(L, "caliza")


def t_sillar_oscuro(s, b):
    L = P.sillares(s, anchos=(20, 34), base=0.55, granos=0.03, desconchones=0.6, grietas=0.35, picado=0.01, borde=b)
    return con_junta(L, "basalto")


def t_sillar_musgoso(s, b):
    L = P.sillares(s, granos=0.04, desconchones=0.7, borde=b)
    rgb = con_junta(L, "granito")
    return capa_bultos(rgb, "musgo", P.musgo(L, s, cuanto=0.8, borde=b), s, base=0.42)


def t_sillar_agrietado(s, b):
    L = P.sillares(s, granos=0.04, desconchones=0.9, grietas=1.0, manchas=0.9, picado=0.012, borde=b)
    rng = np.random.default_rng(s + 5)
    for _ in range(2):
        x, y = int(rng.integers(14, 40)) * P.E, int(rng.integers(14, 40)) * P.E
        P.grieta(L, rng, x, y, 12 * P.E, 12 * P.E, largo=20 * P.E, cruza=True, hondo=0.07)
    return con_junta(L, "granito")


def t_sillar_nevado(s, b):
    L = P.sillares(s, granos=0.05, desconchones=0.4, borde=b)
    rgb = con_junta(L, "frio")
    return capa_bultos(rgb, "escarcha", P.escarcha(L, s, cuanto=0.6, borde=b), s, base=0.62, sombra=0.12)


def t_sillar_verdin(s, b):
    L = P.sillares(s, anchos=(16, 32), base=0.50, desconchones=0.6, manchas=1.0, borde=b)
    rgb = con_junta(L, "pantano")
    m = P.verdin(L, s) * 0.85
    return capa(rgb, "verdin", m, 0.25 + 0.6 * P.ruido(s + 23, base=12, octavas=2))


def t_marmol_blanco(s, b):
    L = P.marmol(s, vetas=1, base=0.70)
    rgb = RAMPAS["marmol"].pintar(L.v, 0.5)
    rgb = capa(rgb, "vena_gris", L.vena, 0.25 + 0.7 * P.ruido(s + 24, base=8, octavas=2), tramado=0.2)
    return capa(rgb, "vena_clara", L.vena2, 0.2 + 0.6 * P.ruido(s + 26, base=8, octavas=2), tramado=0.2)


def t_marmol_negro(s, b):
    L = P.marmol(s, vetas=1, base=0.55)
    rgb = RAMPAS["marmol_negro"].pintar(L.v, 0.5)
    rgb = capa(rgb, "vena_oro", L.vena, 0.25 + 0.7 * P.ruido(s + 25, base=8, octavas=2), tramado=0.2)
    return capa(rgb, "vena_plata", L.vena2, 0.2 + 0.6 * P.ruido(s + 27, base=8, octavas=2), tramado=0.2)


def t_sillar_rojo(s, b):
    L = P.sillares(s, anchos=(20, 40), base=0.58, granos=0.02, grietas=0.25, borde=b)
    bandas = (0.05 * np.sin(np.arange(P.N) * 2 * np.pi / (8 * P.E)))[:, None]
    L.v = np.where(L.piedra >= 0, L.v + bandas, L.v)
    return con_junta(L, "arenisca")


def t_ladrillo_viejo(s, b):
    return con_junta(P.ladrillos(s, borde=b), "ladrillo", "cal")


def t_ladrillo_oscuro(s, b):
    L = P.ladrillos(s, base=0.52, varia=0.07, quemados=0.2, borde=b)
    L.v = np.where(L.piedra < 0, 0.12, L.v)
    return con_junta(L, "ladrillo_oscuro", "junta_oscura")


def t_adoquin(s, b):
    L = P.cantos(s, cuantos=26, junta=0.95, redondez=4.5, borde=b)
    return con_junta(L, "canto", "tierra")


def t_enlosado(s, b):
    return con_junta(P.losas(s, borde=b), "losa")


def t_piedra_tallada(s, b):
    return con_junta(P.tallado(s), "caliza")


def t_mamposteria(s, b):
    L = P.cantos(s, cuantos=14, junta=2.0, redondez=5.0, varia=0.12, base=0.54, borde=b)
    L.v = np.where(L.piedra < 0, 0.55 + 0.25 * P.ruido(b + 30, base=16, octavas=2), L.v)
    return con_junta(L, "canto", "cal")


def t_col_lado(rampa, base):
    return lambda s: RAMPAS[rampa].pintar(P.columna_lado(s, base=base).v, 0.5)


def t_col_tapa(rampa, base):
    return lambda s: RAMPAS[rampa].pintar(P.columna_tapa(s, base=base).v, 0.5)


# ------------------------------------------------------------------ la madera, los entramados y los tejados (parte 8c)

def t_tablas(rampa, **kw):
    """Tablones del material (las variantes casan por `borde`)."""
    return lambda s, b: RAMPAS[rampa].pintar(W.tablones(s, borde=b, **kw).v, 0.6)


def t_viga_lado(rampa, base=0.55):
    return lambda s: RAMPAS[rampa].pintar(W.viga_lado(s, base=base).v, 0.6)


def t_viga_tapa(rampa, base=0.55):
    return lambda s: RAMPAS[rampa].pintar(W.viga_tapa(s, base=base).v, 0.6)


def _herraje(rgb, hierro, s, hueco=None):
    """Pinta el hierro (con su filo de luz arriba y su sombra abajo, y los remaches) sobre la madera; el hueco, transparente."""
    h = hierro.astype(float)
    luz = 0.42 + 0.30 * np.clip(P.relieve(h), -1, 1) + 0.10 * (P.ruido(s + 51, base=16, octavas=2) - 0.5)
    rem = W.remaches(hierro)
    luz = np.where(rem, 0.95, luz)
    luz = np.where(np.roll(rem, -1, axis=0) | np.roll(rem, -1, axis=1), np.maximum(luz - 0.25, 0.1), luz)
    met = RAMPAS["hierro"].pintar(np.clip(luz, 0, 1), 0.5)
    sombra = (~hierro) & np.roll(hierro, P.E, axis=0)
    rgb = np.where(sombra[..., None], rgb * 0.72, rgb)
    rgb = np.where(hierro[..., None], met, rgb)
    alfa = None
    if hueco is not None:
        alfa = np.where(hueco, 0, 255)
    return rgb, alfa


def extra_madera(rampa, base=0.55, puerta=True, trampilla=True, valla=False, agujeros=0.0, cuarteado=0.0):
    """Las texturas de la puerta (abajo, arriba y su dibujo de objeto) y de la trampilla de una madera; con `valla`, la de los
    postes y largueros de su valla y su cancela (parte 12g: `<id>_poste`, la veta a lo largo y sin aristas, y
    `<id>_poste_tapa`, la testa)."""
    def f(m):
        s = m["semilla"] + 500
        out = {}
        if valla:
            out[m["id"] + "_poste"] = P.imagen(RAMPAS[rampa].pintar(
                W.viga_lado(s + 400, base=base, aristas=False, azuela=False, agujeros=agujeros, cuarteado=cuarteado).v, 0.6))
            out[m["id"] + "_poste_tapa"] = P.imagen(RAMPAS[rampa].pintar(
                W.viga_tapa(s + 401, base=base, grieta=base - 0.22, grietas=2).v, 0.6))
        if puerta:
            mitades = W.puerta(s, base=base)
            imgs = []
            for nombre, (L, hierro, hueco) in zip(("_puerta_abajo", "_puerta_arriba"), mitades):
                rgb = RAMPAS[rampa].pintar(L.v, 0.6)
                rgb, alfa = _herraje(rgb, hierro, s, hueco if hueco.any() else None)
                img = P.imagen(rgb, alfa)
                out[m["id"] + nombre] = img
                imgs.append(img)
            # el objeto: la puerta entera reducida a la mitad, en el centro de N x N
            n = P.N
            entera = Image.new("RGBA", (n, 2 * n))
            entera.paste(imgs[1], (0, 0))
            entera.paste(imgs[0], (0, n))
            peq = entera.resize((n // 2, n), Image.BOX)
            obj = Image.new("RGBA", (n, n))
            obj.paste(peq, (n // 4, 0))
            out["item/" + m["id"] + "_puerta"] = obj
        if trampilla:
            L, hierro = W.trampilla(s + 7, base=base)
            rgb = RAMPAS[rampa].pintar(L.v, 0.6)
            rgb, _ = _herraje(rgb, hierro, s + 7)
            out[m["id"] + "_trampilla"] = P.imagen(rgb)
        return out
    return f


def t_entramado(figura, viga="m_negra"):
    def f(s, b):
        E, V, mascara = W.entramado(s, figura, ladrillo=1.0 if (s - b) // 1000 == 2 else 0.0)
        cal = RAMPAS["enlucido"].pintar(E.v, 0.6)
        if E.ladrillo.any():
            lad = con_junta(P.ladrillos(s + 5, alto=4, anchos=(7, 9)), "ladrillo", "cal")
            cal = np.where(E.ladrillo[..., None], lad, cal)
        madera = RAMPAS[viga].pintar(V.v, 0.6)
        return np.where(mascara[..., None], madera, cal)
    return f


def t_enlucido(s, b):
    # solo la tercera variante (la rara: pesos 4, 4, 1) deja ver el ladrillo
    E = W.enlucido(s, ladrillo=1.0 if (s - b) // 1000 == 2 else 0.0)
    cal = RAMPAS["enlucido"].pintar(E.v, 0.6)
    if E.ladrillo.any():
        lad = con_junta(P.ladrillos(s + 5, alto=4, anchos=(7, 9)), "ladrillo", "cal")
        cal = np.where(E.ladrillo[..., None], lad, cal)
    return cal


def t_pizarra(s, b):
    return con_junta(W.pizarra(s, borde=b), "pizarra")


def t_escamas(s, b):
    return con_junta(W.pizarra(s, alto=8, anchos=(8, 8), escamas=True, base=0.52, borde=b), "pizarra_azul")


def t_barro(s, b):
    L = W.barro(s, borde=b)
    rgb = con_junta(L, "teja")
    lq = np.clip((P.ruido(s + 61, base=16, octavas=2) - 0.80) * 6, 0, 1)
    return capa(rgb, "liquen", lq, 0.3 + 0.5 * P.ruido(s + 62, base=16, octavas=2))


def t_barro_musgo(s, b):
    L = W.barro(s, borde=b)
    rgb = con_junta(L, "teja")
    abajo = np.tile(((np.arange(P.N) % (16 * P.E)) >= 9 * P.E).astype(float)[:, None], (1, P.N))
    m = 0.55 * P.ruido(b + 63, base=4, octavas=4) + 0.25 * P.ruido(s + 64, base=16, octavas=2) + 0.25 * L.canal + 0.15 * abajo
    return capa_bultos(rgb, "musgo", np.clip((m - 0.62) * 6, 0, 1), s, base=0.42)


def t_tejamanil(s, b):
    return con_junta(W.tejamanil(s, borde=b), "m_gris")


# ------------------------------------------------------------------ el terreno (parte 8d)

def t_suelo(funcion, rampa, tramado=0.6, **kw):
    return lambda s, b: RAMPAS[rampa].pintar(funcion(s, **kw).v, tramado)


def t_arena(rampa):
    return lambda s, b: RAMPAS[rampa].pintar(T.arena(s, borde=b).v, 0.6)


def t_grava(s, b):
    return RAMPAS["grava"].pintar(T.grava(s, borde=b).v, 0.6)


def t_ceniza(s, b):
    L = T.ceniza(s)
    rgb = RAMPAS["ceniza"].pintar(L.v, 0.6)
    brasa = np.array([150.0, 52.0, 20.0])
    return np.where(L.brasas[..., None], brasa, rgb)


def t_hielo(s, b):
    L = T.hielo(s)
    rgb = RAMPAS["hielo"].pintar(L.v, 0.4)
    return np.dstack([rgb, L.alfa])


def t_hierba(rampa, base=0.42, tierra="tierra", nevada=False, motas=None):
    """Las dos caras de un bloque de hierba: arriba (briznas o nieve) y el lado (tierra con el fleco). `motas`: (rampa,
    cuantas) florecillas o liquenes sueltos por encima y por el fleco (el brezal, la tundra)."""
    def f(s, b):
        if nevada:
            arriba = RAMPAS["nieve"].pintar(T.nieve(s).v, 0.6)
        else:
            arriba = RAMPAS[rampa].pintar(T.hierba_arriba(s, base=base).v, 0.5)
        tl = T.tierra(s + 3)
        G, mascara = T.hierba_lado(s, b, tl, base=0.62 if nevada else 0.55)
        lado_t = RAMPAS[tierra].pintar(tl.v, 0.6)
        lado_h = RAMPAS["nieve" if nevada else rampa].pintar(G.v, 0.5)
        lado = np.where(mascara[..., None], lado_h, lado_t)
        if motas:
            arriba = _motas(arriba, s, motas[0], motas[1])
            lado = _motas(lado, s + 1, motas[0], motas[1] // 4, mascara)
        return {"arriba": arriba, "lado": lado}
    return f


def _motas(rgb, s, rampa, cuantas, mascara=None):
    """Motitas de un pixel de diseno (florecillas, liquen) con su sombra debajo; si hay mascara, solo donde dice."""
    rng = np.random.default_rng(s + 91)
    n, e = rgb.shape[0], P.E
    rgb = rgb.copy()
    for _ in range(cuantas):
        x, y = int(rng.integers(0, n - e)), int(rng.integers(0, n - 2 * e))
        if mascara is not None and not mascara[y, x]:
            continue
        c = RAMPAS[rampa].pintar(np.array([[rng.uniform(0.45, 0.95)]]), 0)[0, 0]
        rgb[y:y + e, x:x + e] = c
        if rng.random() < 0.6:
            rgb[y + e:y + 2 * e, x:x + e] = rgb[y + e:y + 2 * e, x:x + e] * 0.72
        if rng.random() < 0.35 and x + 2 * e <= n:
            rgb[y:y + e, x + e:x + 2 * e] = c * 0.85
    return rgb


def t_roca(rampa, **kw):
    return lambda s, b: con_junta(T.roca(s, borde=b, **kw), rampa)


def t_roca_musgosa(s, b):
    L = T.roca(s, borde=b, base=0.5)
    rgb = con_junta(L, "roca")
    m = np.clip((0.65 * P.ruido(b + 81, base=4, octavas=4) + 0.35 * P.ruido(s + 82, base=16, octavas=2) - 0.5) * 6, 0, 1)
    return capa_bultos(rgb, "musgo", m, s, base=0.42)


def t_pizarra_n(s, b):
    return RAMPAS["pizarra_n"].pintar(T.pizarra_natural(s, borde=b).v, 0.6)


def t_pedregal(s, b):
    L = P.cantos(s, cuantos=18, junta=1.2, redondez=5.0, varia=0.12, base=0.5, borde=b)
    return con_junta(L, "roca", "tierra")


def t_planta(funcion, *rampas, **kw):
    """Una planta (con transparencia): rgba de N x N."""
    return lambda s, b: funcion(s, *[RAMPAS[r] for r in rampas], **kw)


# ------------------------------------------------------------------ las regiones del mapa (parte 8m)

def t_estratos(rampa, base=0.55):
    return lambda s, b: RAMPAS[rampa].pintar(Rg.estratos(s, borde=b, base=base).v, 0.6)


def t_roca_marina(s, b):
    L = T.roca(s, borde=b, base=0.5, grietas=0.3, poros=0.25)
    m = Rg.bellotas(L, s, borde=b)
    rgb = con_junta(L, "marina")
    rgb = np.where(m[..., None], RAMPAS["bellota"].pintar(L.v, 0.5), rgb)
    return capa_bultos(rgb, "sal", Rg.costra(s, borde=b, cuanto=0.24) * ~m, s, base=0.6, sombra=0.10)


def t_escoria(s, b):
    L = Rg.escoria(s, borde=b)
    rgb = RAMPAS["escoria"].pintar(L.v, 0.6)
    return np.where(P.dura(L.roja)[..., None], RAMPAS["escoria_roja"].pintar(L.v, 0.6), rgb)


def t_obsidiana(s, b):
    return RAMPAS["obsidiana"].pintar(Rg.obsidiana(s, borde=b).v, 0.4)


def t_ferrosa(s, b):
    L = T.roca(s, borde=b, base=0.5, grietas=0.4, estratos=0.02)
    rgb = con_junta(L, "ferrosa")
    return capa(rgb, "oxido", P.verdin(L, s, cuanto=0.7) * 0.8, 0.25 + 0.55 * P.ruido(s + 29, base=12, octavas=2))


def t_helada(s, b):
    L = T.roca(s, borde=b, base=0.52, grietas=0.35)
    rgb = con_junta(L, "helada")
    # la escarcha: en trozos de las grietas, unos cristalitos y alguna mancha
    grieta = L.piedra < 0
    m = (grieta & (P.ruido(b + 6, base=8, octavas=2) > 0.55)) | Rg.cristalitos(s, 6)
    m |= P.ruido(b + 7, base=8, octavas=3) > 0.9
    return capa_bultos(rgb, "escarcha", m.astype(float), s, base=0.62, sombra=0.10)


def t_roca_blanca(s, b):
    L = T.roca(s, borde=b, base=0.6, varia=0.04, grietas=0.25, poros=0.15)
    rgb = con_junta(L, "blanca")
    m, luz = Rg.nodulos(s, cuantos=3, radio=(1.6, 3.2))
    return capa(rgb, "pedernal", m.astype(float), luz)


def t_carmesi(s, b):
    return con_junta(T.roca(s, borde=b, base=0.5, grietas=0.45, estratos=0.03), "carmesi")


def t_umbria(s, b):
    L = T.roca(s, borde=b, base=0.48, grietas=0.35, poros=0.35)
    rgb = con_junta(L, "umbria")
    # la roca mojada: brillos sueltos donde la luz da de cara
    brillo = (P.luz_de(P.ruido(b + 8, base=8, octavas=2)) > 0.03) & (P.ruido(s + 9, base=32, octavas=1) > 0.9)
    return np.where(brillo[..., None], RAMPAS["umbria"].c[-2], rgb)


def t_roca_liquen(s, b):
    L = T.roca(s, borde=b, base=0.52, grietas=0.3)
    rgb = con_junta(L, "roca")
    cual, luz = Rg.liquenes(s, borde=b)
    for k, rp in enumerate(("liquen_am", "liquen_bl", "liquen_na")):
        rgb = capa(rgb, rp, (cual == k).astype(float), luz, tramado=0.3)
    return rgb


def t_glaciar(s, b):
    return RAMPAS["glaciar"].pintar(Rg.glaciar(s, borde=b).v, 0.5)


def t_mena(roca, tipo):
    """Una mena dentro de una roca del catalogo (`roca`): la roca se pinta con el borde de esa roca, asi casa con ella; la
    mena solo dentro. hierro: nodulos pardos de oxido con puntos de brillo; oro: vetas finas y pepitas; carbon: terrones
    negros con brillo."""
    def f(s, b):
        r = POR_ID[roca]
        rgb = r["receta"](s, r["semilla"])
        rng = np.random.default_rng(s + 3)
        if tipo == "oro":
            m = Rg.vetas_mena(s, cuantas=3)
            pep, luz_p = Rg.nodulos(s + 5, cuantos=4, radio=(0.8, 1.6))
            luz = np.where(pep, luz_p, 0.5 + 0.4 * P.ruido(s + 4, base=16, octavas=1))
            rgb = capa(rgb, "oro", (m | pep).astype(float), luz, tramado=0.3)
            brillo = (m | pep) & (rng.random(m.shape) < 0.05)
            return np.where(brillo[..., None], RAMPAS["oro"].c[-1], rgb)
        m, luz = Rg.nodulos(s, cuantos=6 if tipo == "hierro" else 7, radio=(1.6, 3.4) if tipo == "hierro" else (1.8, 3.8))
        rgb = capa(rgb, "mena_hierro" if tipo == "hierro" else "carbon", m.astype(float), luz, tramado=0.4)
        brillo = m & (luz > 0.6) & (rng.random(m.shape) < (0.06 if tipo == "hierro" else 0.04))
        return np.where(brillo[..., None], RAMPAS["hierro_n" if tipo == "hierro" else "frio"].c[-1], rgb)
    return f


def t_tierra_umbria(s, b):
    rgb = RAMPAS["tierra_umbria"].pintar(T.tierra(s, base=0.45).v, 0.6)
    return capa(rgb, "hifas", Rg.hifas(s, cuantas=6).astype(float), 0.1 + 0.35 * P.ruido(s + 3, base=16, octavas=1),
                tramado=0.2)


def t_tierra_helada(s, b):
    rgb = RAMPAS["tierra_helada"].pintar(T.tierra(s, base=0.5).v, 0.6)
    return capa(rgb, "escarcha", Rg.cristalitos(s, 16).astype(float), 0.3 + 0.4 * P.ruido(s + 4, base=16, octavas=1),
                tramado=0.2)


def t_arcilla(s, b):
    return RAMPAS["arcilla"].pintar(Rg.arcilla(s).v, 0.6)


def t_arena_blanca(s, b):
    rgb = RAMPAS["arena_blanca"].pintar(T.arena(s, base=0.62, borde=b).v, 0.6)
    m, luz = Rg.conchas(s)
    return capa(rgb, "concha", m.astype(float), luz, tramado=0.2)


def t_lodo(s, b):
    L = T.barro(s, base=0.36)
    Rg.burbujas(L, s)
    return RAMPAS["lodo"].pintar(L.v, 0.6)


def t_ceniza_volcanica(s, b):
    L = T.ceniza(s, base=0.5)
    rgb = RAMPAS["ceniza_v"].pintar(L.v, 0.6)
    return np.where(L.brasas[..., None], np.array([170.0, 58.0, 18.0]), rgb)


def t_neviza(s, b):
    return RAMPAS["neviza"].pintar(Rg.neviza(s, borde=b).v, 0.6)


def t_conos(rampa, anillos=False):
    """Lo que cuelga en punta (carambanos, estalactitas): el de en medio y la punta."""
    return lambda s, b: {"": Rg.conos(s, RAMPAS[rampa], anillos=anillos),
                         "punta": Rg.conos(s, RAMPAS[rampa], punta=True, anillos=anillos)}


def t_sillar_de(rampa, junta=None, **kw):
    """Un sillar de construccion de la parte 8o: hiladas de sillares de una piedra con su junta."""
    return lambda s, b: con_junta(P.sillares(s, borde=b, **kw), rampa, junta)


def t_sillar_verde(s, b):
    L = P.sillares(s, anchos=(20, 38), base=0.5, granos=0.02, grietas=0.2, borde=b)
    rgb = con_junta(L, "serpentina")
    vena = np.abs(P.ruido(b + 71, base=4, octavas=3) - 0.5) < 0.006
    return capa(rgb, "vena_clara", (vena & (L.piedra >= 0)).astype(float), 0.4 + 0.4 * P.ruido(s + 72, base=8, octavas=2),
                tramado=0.2)


def t_adobe(s, b):
    L = P.ladrillos(s, alto=10, anchos=(22, 26), base=0.55, quemados=0.0, borde=b)
    rgb = con_junta(L, "arcilla", "tierra")
    rng = np.random.default_rng(s + 5)
    for _ in range(60 * P.E):
        x, y = int(rng.integers(0, P.N - 3 * P.E)), int(rng.integers(0, P.N))
        if L.piedra[y, x] >= 0:
            rgb[y, x:x + int(rng.integers(2, 4)) * P.E] = RAMPAS["paja_t"].c[-2]
    return rgb


def t_osario(s, b):
    return RAMPAS["hueso"].pintar(Ad.osario(s, borde=b), 0.5)


def t_mosaico(fondo, dibujo, borde):
    return lambda s, b: Ad.mosaico(s, [RAMPAS[fondo], RAMPAS[dibujo], RAMPAS[borde]])


def t_ajedrez(s, b):
    return Ad.ajedrez(s, RAMPAS["marmol"], RAMPAS["marmol_negro"])


def t_tejado_paja(s, b):
    return RAMPAS["paja_t"].pintar(Ad.tejado_paja(s, borde=b), 0.5)


def t_tejado_cobre(s, b):
    L = W.pizarra(s, alto=8, anchos=(8, 8), escamas=True, base=0.55, borde=b)
    rgb = con_junta(L, "cobre")
    m = np.clip((0.7 * P.ruido(b + 73, base=4, octavas=3) + 0.3 * P.ruido(s + 74, base=16, octavas=2) - 0.6) * 4, 0, 1)
    return capa(rgb, "verdin_b", m, 0.3 + 0.5 * P.ruido(s + 75, base=8, octavas=2))


def t_tejado_oro(s, b):
    return con_junta(W.pizarra(s, alto=8, anchos=(8, 8), escamas=True, base=0.58, borde=b), "oro")


def t_lloron(rama, hoja):
    """Las ramas que cuelgan del sauce: el de en medio y la punta."""
    return lambda s, b: {"": Es.lloron(s, RAMPAS[rama], RAMPAS[hoja]), "punta": Es.lloron(s, RAMPAS[rama], RAMPAS[hoja], punta=True)}


def t_agata(s, b):
    return RAMPAS["agata"].pintar(Es.agata(s, borde=b).v, 0.5)


def t_testa_petrificada(s):
    L, cris, luz = Es.testa_petrificada(s)
    rgb = RAMPAS["agata"].pintar(L.v, 0.6)
    rgb = np.where(L.corteza[..., None], RAMPAS["c_petrificado"].pintar(L.v, 0.6), rgb)
    return capa(rgb, "cristal_blanco", cris.astype(float), luz, tramado=0.2)


def t_matorral_flor(rampa, flor, centro=None, cuantas=40, alto=0.75):
    return lambda s, b: Rg.flores_en_matorral(s, T.matorral(s, RAMPAS[rampa]), RAMPAS[flor],
                                              RAMPAS[centro] if centro else None, cuantas=cuantas, alto=alto)


# ------------------------------------------------------------------ los arboles (parte 8e)

def t_corteza(tipo, rampa, base=0.5, musgo=0.0, vena=None, chispas=0):
    """Una corteza (las variantes casan entre si); `musgo`: cuanto musgo lleva (mas en los surcos y abajo a la
    izquierda), tambien con lo comun en los bordes; `vena`: la rampa de las venas que relucen en los surcos (el arbol
    aureo, la penumbra); `chispas`: puntitos de cuarzo (la corteza de piedra)."""
    def f(s, b):
        L = A.corteza(s, tipo, base=base, borde=b)
        rgb = RAMPAS[rampa].pintar(L.v, 0.6)
        if vena:
            m = Es.vena(L, b)
            rgb = capa(rgb, vena, m.astype(float), 0.35 + 0.6 * P.ruido(b + 53, base=8, octavas=2), tramado=0.3)
        if chispas:
            rng = np.random.default_rng(s + 57)
            for _ in range(chispas):
                x, y = int(rng.integers(3 * P.E, P.N - 3 * P.E)), int(rng.integers(3 * P.E, P.N - 3 * P.E))
                rgb[y, x] = RAMPAS["cristal_blanco"].c[-1]
        if musgo:
            # como capa_bultos, pero con el ruido comun en los bordes (asi casan las variantes; 3 pixeles: el borde de
            # arriba y de abajo de cada mancha mira al pixel de al lado)
            w = A._peso(m0=3.0, m1=8.0)
            r = P.ruido(b + 61, base=4, octavas=4) * (1 - w) + P.ruido(s + 61, base=4, octavas=4) * w
            m = P.dura(np.clip((r + 0.25 * L.surco - (1 - musgo)) * 5, 0, 1), 0.8)
            bulto = P.ruido(b + 31, base=32, octavas=1) * (1 - w) + P.ruido(s + 31, base=32, octavas=1) * w
            arriba = m & ~np.roll(m, 1, axis=0)
            abajo = m & ~np.roll(m, -1, axis=0)
            luz = 0.40 + 0.34 * (bulto - 0.5) + 0.22 * arriba - 0.20 * abajo
            encima = RAMPAS["musgo"].pintar(np.clip(luz, 0, 1), 0.5)
            bajo = np.roll(m, 1, axis=0) & ~m
            rgb = np.where(bajo[..., None], rgb * 0.82, rgb)
            rgb = np.where(m[..., None], encima, rgb)
        return rgb
    return f


def t_testa(madera, corteza, base=0.55):
    def f(s):
        L = A.testa(s, base=base)
        rgb = RAMPAS[madera].pintar(L.v, 0.6)
        return np.where(L.corteza[..., None], RAMPAS[corteza].pintar(L.v, 0.6), rgb)
    return f


def t_hojas(rampa, **kw):
    return lambda s, b: A.hojas(s, RAMPAS[rampa], borde=b, **_con_nieve(kw))


def t_hojas_velo(rampa, **kw):
    """Las hojas de luz de los arboles aureos pequenos (parte 10l: "con su toque de transparencia"): las de la copa con algo
    mas de la mitad de opacas y mas claras; van en un bloque de vidrio (translucido; entre dos iguales no se ve la cara)."""
    base = t_hojas(rampa, **kw)

    def f(s, b):
        r = np.asarray(base(s, b), dtype=float).copy()
        r[..., 3] = np.where(r[..., 3] > 0, np.maximum(90, r[..., 3] * 0.66), 0)
        r[..., :3] = r[..., :3] * 1.15 + 16
        r[..., 0] += 18
        r[..., 1] += 6
        r[..., 2] -= 10
        r[..., :3] = np.clip(r[..., :3], 0, 255)
        return r
    return f


def _con_nieve(kw):
    kw = dict(kw)
    if kw.pop("nevada", False):
        kw["nieve"] = RAMPAS["nieve"]
    if "chispas" in kw:
        kw["chispas"] = (RAMPAS[kw["chispas"][0]], kw["chispas"][1])
    return kw


def t_colgante(rampa):
    return lambda s, b: {"": A.colgante(s, RAMPAS[rampa]), "punta": A.colgante(s, RAMPAS[rampa], punta=True)}


def t_liana(tallo, hoja, flor=None):
    return lambda s, b: A.liana(s, RAMPAS[tallo], RAMPAS[hoja], RAMPAS[flor] if flor else None)


def t_hojarasca(*rampas, agujas=False):
    return lambda s, b: A.hojarasca(s, [RAMPAS[r] for r in rampas], agujas=agujas,
                                    cuantas=260 if agujas else 150)


# ------------------------------------------------------------------ el metal y el vidrio (parte 8f)

def t_planchas(rampa, cols=2, filas=2, base=0.5, remaches=True, capa=None, cuanto=0.45, oro=False):
    """Planchas de metal; `capa`: la rampa del oxido o del verdin que lleva encima (manchas, juntas y chorretones);
    `oro`: el oro gastado (deslustrado en los huecos del ruido)."""
    def f(s, b):
        L = Me.planchas(s, cols, filas, base=base, remaches=remaches)
        v = L.v - (0.12 * (P.ruido(s + 9, base=4, octavas=3) < 0.35) if oro else 0)
        rgb = RAMPAS[rampa].pintar(v, 0.6)
        if capa:
            m = Me.oxido(L, s, cuanto)
            encima = RAMPAS[capa].pintar(np.clip(0.3 + 0.5 * m + 0.2 * (L.v - 0.5), 0, 1), 0.6)
            rgb = np.where(P.dura(m, 0.8)[..., None], encima, rgb)
        return rgb
    return f


def t_labrado(rampa):
    return lambda s, b: RAMPAS[rampa].pintar(Me.labrado(s), 0.5)


def t_reja(rampa, **kw):
    kw = dict(kw)
    if "oxido_rampa" in kw:
        kw["oxido_rampa"] = RAMPAS[kw["oxido_rampa"]]
    return lambda s, b: Me.barrotes(s, RAMPAS[rampa], **kw)


def t_cadena(rampa):
    return lambda s, b: {"": Me.cadena(s, RAMPAS[rampa]), "item/": Me.cadena_objeto(s, RAMPAS[rampa])}


def t_vidrio(color, alfa, tipo, borde):
    """Vidrio: la textura y la del canto del panel (`borde`: (r, g, b, a))."""
    def f(s, b):
        canto = np.zeros((P.N, P.N, 4))
        canto[:] = borde
        canto[..., :3] *= (0.9 + 0.2 * P.ruido(s + 5, base=16, octavas=1))[..., None]
        return {"": Me.vidrio(s, color, alfa, tipo), "borde": canto}
    return f


def t_vidriera(principal, acento, claro):
    def f(s, b):
        canto = np.zeros((P.N, P.N, 4))
        canto[:] = (34, 33, 36, 255)
        return {"": Me.vidriera(s, RAMPAS[principal], RAMPAS[acento], RAMPAS[claro]), "borde": canto}
    return f


# ------------------------------------------------------------------ las luces y el fuego (parte 8g)

COLORES = ("natural", "almas", "veneno", "arcano", "sangre", "sagrado", "escarcha")
ANIM = {}   # texturas animadas: nombre -> ticks por fotograma (se escribe su .mcmeta)


def _fuego_id(base, color):
    return base if color == "natural" else f"{base}_{color}"


def sueltas():
    """Las texturas que no son de un material (las comparten varios): las llamitas, las brasas, la cera, el palo y el
    trapo de las antorchas, y los dibujos de las particulas (llama, chispa y humo; en textures/particle)."""
    out = {}
    for c in ("natural", "almas"):
        out[f"llamita_{c}"] = F.llamita(700 + COLORES.index(c), RAMPAS["f_" + c])
        ANIM[f"llamita_{c}"] = 2
    for i, c in enumerate(COLORES):
        out[f"brasas_{c}"] = F.brasas(720 + i, RAMPAS["f_" + c])
        for k in range(4):
            out[f"particle/llama_{c}_{k}"] = F.sprite_llama(740 + i, RAMPAS["f_" + c], k)
        for k in range(2):
            out[f"particle/chispa_{c}_{k}"] = F.sprite_chispa(RAMPAS["f_" + c], k)
    for k in range(4):
        out[f"particle/humo_{k}"] = F.sprite_humo(760, k)
    for cera in ("blanca", "negra", "roja"):
        out[f"cera_{cera}"] = F.cera(770 + len(cera), RAMPAS["cera_" + cera])
    out["antorcha_palo"] = F.palo(780, RAMPAS["m_roble"])
    out["antorcha_trapo"] = F.trapo(781, RAMPAS["trapo"])
    # la lamina de agua del suelo encharcado (parte 9k): la comparten todos
    out["lamina_agua"] = Ag.lamina(955)
    ANIM["lamina_agua"] = 3
    # el chorro de la fuente de la isla de Carcava (30-11-2026): la ranura 9 de las tallas de Carcava
    out["chorro_agua"] = Ag.chorro(957)
    ANIM["chorro_agua"] = 2
    return out


def particulas_json():
    """Los ficheros de las particulas (assets/darkcraft/particles): que dibujos usa cada una."""
    d = os.path.join(ASSETS, "particles")
    for c in COLORES:
        j(os.path.join(d, f"llama_{c}.json"), {"textures": [f"darkcraft:llama_{c}_{k}" for k in range(4)]})
        j(os.path.join(d, f"chispa_{c}.json"), {"textures": [f"darkcraft:chispa_{c}_{k}" for k in range(2)]})
    j(os.path.join(d, "humo.json"), {"textures": [f"darkcraft:humo_{k}" for k in range(4)]})
    j(os.path.join(d, "humo_chimenea.json"), {"textures": [f"darkcraft:humo_{k}" for k in range(4)]})
    j(os.path.join(d, "gota_sangre.json"), {"textures": ["darkcraft:gota_sangre"]})


def FUEGO(color, es, en, mapa, semilla):
    """El fuego de un color: el bloque de fuego (en el suelo, como el del juego: cuatro planos que se inclinan hacia
    dentro), con dos animaciones al azar."""
    return M(_fuego_id("fuego", color), es, en, None, formas="f", sonido="WOOL", mapa=mapa, semilla=semilla, dureza=0.0,
             variantes=1, color=color)


def BRASERO(color, es, en, mapa, semilla):
    return M(_fuego_id("brasero", color), es, en, None, formas="s", sonido="METAL", mapa=mapa, semilla=semilla, dureza=3.0,
             variantes=1, color=color)


def VELA(id, es, en, cera, semilla):
    return M(id, es, en, None, formas="v", sonido="CANDLE", mapa="SAND", semilla=semilla, dureza=0.1, herramienta="hoe",
             variantes=1, cera=cera, color="natural")


def CANDELABRO(id, es, en, forma, metal, cadena, mapa, semilla):
    """Un candelabro: `c` de pie (tres velas), `p` de pared (una) o `a` arana (colgada, ocho velas y cadenas)."""
    return M(id, es, en, None, formas=forma, sonido="METAL", mapa=mapa, semilla=semilla, dureza=2.0, variantes=1,
             metal=metal, cadena=cadena, color="natural")


def FAROL(id, es, en, color, semilla):
    return M(id, es, en, None, formas="l", sonido="LANTERN", mapa="METAL", semilla=semilla, dureza=2.0, variantes=1,
             color=color)


def ANTORCHA(id, es, en, color, semilla):
    """Una antorcha de pie y de pared (`<id>_pared`, sin objeto: la pone el objeto de la antorcha contra una pared)."""
    return M(id, es, en, None, formas="t", sonido="WOOD", mapa="WOOD", semilla=semilla, dureza=0.0, herramienta="axe",
             variantes=1, color=color)


# ------------------------------------------------------------------ los muebles (parte 8h)

MADERAS_MUEBLE = {"roble": ("madera_roble", "m_roble"), "negra": ("madera_negra", "m_negra"), "caoba": ("madera_caoba", "m_caoba")}


def sueltas_muebles():
    """Las texturas de los muebles que no salen de un material: las estanterias (tres de cada madera), los frentes de las
    alacenas, la paja y el lino del jergon y las tapas y hojas de los libros."""
    out = {}
    for i, (k, (tex, rp)) in enumerate(MADERAS_MUEBLE.items()):
        for v in range(3):
            out[f"estanteria_{k}" + ("" if v == 0 else f"_{v + 1}")] = Mu.libros(800 + 10 * i + v, RAMPAS[rp])
        out[f"alacena_{k}"] = Mu.alacena(830 + i, RAMPAS[rp], RAMPAS["hierro_n"])
    out["estanteria_vacia"] = Mu.libros(840, RAMPAS["m_roble"], vacia=True)
    out["estanteria_polvo"] = Mu.libros(841, RAMPAS["m_gris"], polvo=True)
    out["paja"] = Mu.paja(842)
    out["lino"] = Mu.lino(843, RAMPAS["cera_blanca"])
    out["libro_tapa"] = Mu.libro_tapa(844)
    out["libro_hojas"] = Mu.libro_hojas(845)
    return out


def sueltas_adornos():
    """Las texturas de los adornos de la parte 8o (las que no salen de un material)."""
    out = {}
    out["acero"] = RAMPAS["acero"].pintar(Ad.acero(1501), 0.5)
    out["hierro_forjado"] = RAMPAS["hierro_n"].pintar(Ad.acero(1502) * 0.85, 0.5)
    out["oro_liso"] = RAMPAS["oro"].pintar(Ad.acero(1503), 0.5)
    out["bronce_liso"] = RAMPAS["bronce"].pintar(Ad.acero(1528), 0.5)
    out["cuero"] = RAMPAS["cuero"].pintar(Ad.cuero(1504), 0.6)
    out["terciopelo_rojo"] = RAMPAS["terciopelo_rojo"].pintar(Ad.terciopelo(1505), 0.5)
    out["terciopelo_azul"] = RAMPAS["terciopelo_azul"].pintar(Ad.terciopelo(1506), 0.5)
    out["pergamino"] = RAMPAS["pergamino"].pintar(Ad.pergamino(1507), 0.4)
    out["espejo"] = RAMPAS["espejo"].pintar(Ad.espejo(1508), 0.4)
    out["agua_pila"] = RAMPAS["agua_pila"].pintar(Ad.agua_pila(1509), 0.5)
    out["monedas"] = Ad.monedas(1510, RAMPAS["oro"])
    for i, k in enumerate(("verde", "rojo", "azul")):
        out["liquido_" + k] = RAMPAS["liquido_" + k].pintar(Ad.liquido(1511 + i), 0.5)
    out["saco"] = RAMPAS["saco"].pintar(Ad.saco(1514), 0.5)
    out["mimbre"] = RAMPAS["mimbre"].pintar(Ad.mimbre(1515), 0.5)
    out["manzana"] = RAMPAS["manzana"].pintar(Ad.manzana(1516), 0.4)
    out["pluma"] = Ad.pluma(1517, RAMPAS["pluma"])
    out["pelaje"] = RAMPAS["pelaje"].pintar(Ad.pelaje(1518), 0.5)
    out["muela"] = RAMPAS["granito"].pintar(Ad.muela(1519), 0.5)
    out["escudo_armas"] = Ad.escudo_armas(1520, RAMPAS["t_rojo"], RAMPAS["oro"])
    out["cuadro_paisaje"] = Ad.cuadro(1521, "paisaje", {"cielo": RAMPAS["cielo"], "monte": RAMPAS["monte"],
                                                        "prado": RAMPAS["prado"], "oro": RAMPAS["o_aureo"],
                                                        "agua": RAMPAS["agua_pila"]})
    out["cuadro_bodegon"] = Ad.cuadro(1522, "bodegon", {"fondo": RAMPAS["fondo_cuadro"], "mesa": RAMPAS["m_caoba"],
                                                        "jarra": RAMPAS["barro_cocido"], "fruta": RAMPAS["manzana"],
                                                        "cera": RAMPAS["cera_blanca"], "llama": RAMPAS["f_natural"]})
    out["runica_base"] = RAMPAS["granito"].pintar(Ad.runica_base(1523), 0.5)
    out["runas"] = Ad.runas(1524, RAMPAS["f_almas"])
    out["tapiz_cortina_roja"] = RAMPAS["t_rojo"].pintar(Ad.cortina(1525), 0.5)
    out["tapiz_cortina_verde"] = RAMPAS["t_verde"].pintar(Ad.cortina(1526), 0.5)
    out["cuerda_lado"] = RAMPAS["cuerda"].pintar(Ad.cortina(1527) * 0.9, 0.5)
    return out


def ADORNO(id, es, en, semilla, mapa="WOOD", sonido="WOOD", herramienta="axe", dureza=1.5, **kw):
    """Un adorno con modelo propio (parte 8o, forma %): su modelo y su forma estan en `adornos.modelos()`."""
    return M(id, es, en, None, formas="%", sonido=sonido, mapa=mapa, semilla=semilla, dureza=dureza, herramienta=herramienta,
             variantes=1, **kw)


def DOBLE(id, es, en, semilla, mapa="WOOD", sonido="WOOD", herramienta="axe", dureza=1.5, **kw):
    """Lo que ocupa dos bloques tumbado (forma $: camas y el sarcofago), como la cama del juego: los pies donde se pone y la
    cabecera en el bloque de delante."""
    return M(id, es, en, None, formas="$", sonido=sonido, mapa=mapa, semilla=semilla, dureza=dureza, herramienta=herramienta,
             variantes=1, **kw)


class _Ayudas:
    """Las ayudas de modelo que usa `adornos.py` (cajas, velas y llamas)."""
    @staticmethod
    def caja(*a, **k):
        return _caja(*a, **k)

    @staticmethod
    def vela(*a, **k):
        return _vela(*a, **k)

    @staticmethod
    def llama(*a, **k):
        return _llama(*a, **k)


_ADORNOS = {}
_DOBLES = {}


def adornos():
    if not _ADORNOS:
        _ADORNOS.update(Ad.modelos(_Ayudas))
        _ADORNOS.update(Ci.modelos(_Ayudas))
        _ADORNOS.update(Cs.modelos(_Ayudas))
        _ADORNOS.update(Ru.modelos(_Ayudas))
        _DOBLES.update(Ad.dobles(_Ayudas))
        _DOBLES.update(Ru.dobles(_Ayudas))
    return _ADORNOS, _DOBLES


def _item_display(alto=False, ancho=16.0):
    """Como se ve un adorno en la mano y en el inventario (los de dos de alto, mas pequenos; los anchos, como la arana grande
    de tres bloques, mas pequenos todavia)."""
    k = 0.42 if alto else 0.625
    if ancho > 24:
        k = min(k, 0.625 * 16.0 / ancho)
    return {"gui": {"rotation": [30, 225, 0], "translation": [0, -3 if alto else 0, 0], "scale": [k, k, k]},
            "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.25, 0.25, 0.25]},
            "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.5, 0.5, 0.5]},
            "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
            "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]}}


# ------------------------------------------------------------------ las vallas hechas en Blender (parte 12g)
VALLAS_BLENDER = os.path.join(RAIZ, "tools", "blender", "vallas")
_VALLAS = {}
_CORTE_OPUESTO = {"north": "south", "south": "north", "east": "west", "west": "east"}
# como se ven en la mano y en el inventario: como las del juego (`fence_inventory` y `template_fence_gate`)
DISPLAY_VALLA = {"gui": {"rotation": [30, 135, 0], "translation": [0, 0, 0], "scale": [0.625, 0.625, 0.625]},
                 "fixed": {"rotation": [0, 90, 0], "translation": [0, 0, 0], "scale": [0.5, 0.5, 0.5]}}
DISPLAY_CANCELA = {"gui": {"rotation": [30, 45, 0], "translation": [0, -1, 0], "scale": [0.8, 0.8, 0.8]},
                   "head": {"rotation": [0, 0, 0], "translation": [0, -3, -6], "scale": [1, 1, 1]}}


def valla_caras(nombre, lado=False):
    """Las caras de un modelo de las vallas hecho en Blender (`tools/blender/vallas3d.py --guardar`: `vallas/<nombre>.json`).
    Con `lado`, sin las caras de corte de los lados (las puntas de las varas y largueros en el borde del bloque: con una
    valla de otra forma al lado —la de troncos junto a una de tablas— el juego las quitaria y quedaria un agujero; asi solo
    se quitan las de arriba y abajo)."""
    if nombre not in _VALLAS:
        with open(os.path.join(VALLAS_BLENDER, nombre + ".json")) as f:
            _VALLAS[nombre] = json.load(f)["caras"]
    caras = _VALLAS[nombre]
    if lado:
        caras = [{k: v for k, v in c.items() if k != "c" or v in ("up", "down")} for c in caras]
    return caras


def media_vuelta(caras):
    """Las caras giradas media vuelta alrededor del eje vertical del bloque (el lado del norte hecho el del sur)."""
    out = []
    for c in caras:
        d = {"t": c["t"], "p": [[round(16 - x, 4), y, round(16 - z, 4)] for x, y, z in c["p"]], "uv": c["uv"],
             "n": [-c["n"][0], c["n"][1], -c["n"][2]]}
        if "c" in c:
            d["c"] = _CORTE_OPUESTO.get(c["c"], c["c"])
        out.append(d)
    return out


def modelo_poligonos(caras, texturas, render="minecraft:solid", display=None):
    """Un modelo del cargador `darkcraft:poligonos` (caras sueltas: `client/bloques/ModeloPoligonos`)."""
    m = {"parent": "minecraft:block/block", "loader": "darkcraft:poligonos", "render_type": render, "textures": texturas,
         "caras": caras}
    if display:
        m["display"] = display
    return m


def estado_valla_blender(id, postes, lados):
    """Los estados de una valla de modelos de Blender: el poste (uno de `postes` al azar) y cada lado unido (uno de `lados`,
    (sufijo, peso), al azar), girados como los de la valla del juego (el lado se escribe mirando al norte)."""
    B_ = "darkcraft:block/"
    partes = [{"apply": [{"model": B_ + f"{id}{suf}"} for suf in postes]}]
    for lado, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
        a = [dict({"model": B_ + f"{id}{suf}", "weight": w}, **({"y": y} if y else {})) for suf, w in lados]
        partes.append({"when": {lado: "true"}, "apply": a})
    return {"multipart": partes}


def escribir_valla_troncos(m):
    """La valla de troncos (parte 11b, forma `(`: una `FenceBlock`; desde la 12g, hecha en Blender —`vallas3d.py`—): el
    poste (tres troncos torcidos al azar) y cada lado (tres al azar: dos varas atadas, con una tabla clavada o con una tabla
    rota), girados como los de la valla del juego; el objeto, el poste con dos lados."""
    bid = m["id"]
    corteza, tapa, tabla = [v[1:] for v in Ru.VALLAS if v[0] == bid][0]
    B_ = "darkcraft:block/"
    t = {"corteza": B_ + corteza, "tapa": B_ + tapa, "tabla": B_ + tabla, "cuerda": B_ + "cuerda_trenzada",
         "clavo": B_ + "hierro_forjado", "particle": B_ + corteza}
    mb = os.path.join(ASSETS, "models", "block")
    for k in range(3):
        j(os.path.join(mb, f"{bid}_poste_{k}.json"), modelo_poligonos(valla_caras(f"troncos_poste_{k}"), t))
        j(os.path.join(mb, f"{bid}_lado_{k}.json"), modelo_poligonos(valla_caras(f"troncos_lado_{k}", lado=True), t))
    lado = valla_caras("troncos_lado_0", lado=True)
    j(os.path.join(mb, bid + "_inventario.json"),
      modelo_poligonos(valla_caras("troncos_poste_0") + lado + media_vuelta(lado), t, display=DISPLAY_VALLA))
    j(os.path.join(ASSETS, "blockstates", bid + ".json"),
      estado_valla_blender(bid, ["_poste_0", "_poste_1", "_poste_2"], [("_lado_0", 5), ("_lado_1", 3), ("_lado_2", 2)]))
    j(os.path.join(ASSETS, "models", "item", bid + ".json"), {"parent": B_ + bid + "_inventario"})
    return [bid]


def escribir_puerta_herrada(m):
    """La puerta herrada (parte 11b, forma `)`: una `DoorBlock`): las ocho mitades con los herrajes en relieve de
    `rustico.modelos_puerta()` (como las del juego: la hoja de x 0 a 3; los estados, los de las puertas del mod) y su dibujo en
    el inventario."""
    bid = m["id"]
    tex, igl = [(t_, g) for (b, t_, g) in Ru.PUERTAS if b == bid][0]
    B_ = "darkcraft:block/"
    t = {"tablas": B_ + tex, "tallada": B_ + tex, "canto": B_ + ("madera_negra" if igl or "negra" in bid else "madera_roble"),
         "tablas_dentro": B_ + ("madera_negra" if igl or "negra" in bid else "madera_roble"),
         "hierro": B_ + "hierro_forjado", "ojo": B_ + "cera_negra", "particle": B_ + tex}
    mb = os.path.join(ASSETS, "models", "block")
    for suf, els in Ru.modelos_puerta(igl).items():
        j(os.path.join(mb, bid + suf + ".json"), {"parent": "minecraft:block/block", "ambientocclusion": False,
                                                 "textures": t, "elements": els})
    j(os.path.join(ASSETS, "blockstates", bid + ".json"), estado_puerta(bid))
    j(os.path.join(ASSETS, "models", "item", bid + ".json"), {"parent": "minecraft:item/generated",
                                                             "textures": {"layer0": f"darkcraft:item/{bid}"}})
    return [bid]


def escribir_copia(m):
    """La pared ilusoria y la puerta del atajo (parte 12h4, formas ? y |): el estado y el objeto, los mismos que los del bloque
    del que toman el aspecto (las opciones: la piedra o la puerta); sus modelos y texturas son los de ese."""
    bid, base = m["id"], m["opciones"]
    for sub in ("blockstates", os.path.join("models", "item")):
        with open(os.path.join(ASSETS, sub, base + ".json"), encoding="utf-8") as f:
            j(os.path.join(ASSETS, sub, bid + ".json"), json.load(f))
    return [bid]


def escribir_adorno(m):
    """Un adorno de la parte 8o: su modelo (de `adornos.modelos()`, mirando al norte), su estado (girado si mira a quien lo
    pone o si es de pared) y su objeto."""
    bid = m["id"]
    A_, _ = adornos()
    d = A_[bid]
    B_ = "darkcraft:block/"
    mod = {"parent": "minecraft:block/block", "render_type": d.get("render", "minecraft:cutout"),
           "textures": {k: B_ + v for k, v in d["t"].items()}, "elements": d["els"]}
    if d.get("caras"):
        # (parte 11b: los de caras sueltas, como la telarana del rincon: cargador darkcraft:poligonos)
        mod = {"parent": "minecraft:block/block", "loader": "darkcraft:poligonos", "render_type": d.get("render", "minecraft:cutout"),
               "textures": {k: B_ + v for k, v in d["t"].items()}, "caras": d["caras"]}
    j(os.path.join(ASSETS, "models", "block", bid + ".json"), mod)
    if "v" in d["opc"]:
        # la ventana que se enciende de noche (parte 10q): el mismo modelo con el vidrio encendido, a plena luz
        tl = dict(d["t"], **d.get("luz_t", {}))
        els = json.loads(json.dumps(d["els"]))
        for e in els:
            if any(f.get("texture") == "#vidrio" for f in e["faces"].values()):
                e["forge_data"] = {"block_light": 15, "sky_light": 15, "ambient_occlusion": False}
                e["shade"] = False
        j(os.path.join(ASSETS, "models", "block", bid + "_encendida.json"),
          dict(mod, textures={k: B_ + v for k, v in tl.items()}, elements=els))
        giro = {"north": 0, "east": 90, "south": 180, "west": 270}
        j(os.path.join(ASSETS, "blockstates", bid + ".json"),
          {"variants": {f"encendida={e},facing={f}": dict({"model": B_ + bid + ("_encendida" if e == "true" else "")},
                                                          **({"y": y} if y else {}))
                        for f, y in giro.items() for e in ("false", "true")}})
    elif "g" in d["opc"] or "p" in d["opc"]:
        j(os.path.join(ASSETS, "blockstates", bid + ".json"), _girado(bid, B_ + bid))
    else:
        j(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": {"": {"model": B_ + bid}}})
    alto = max([e["to"][1] for e in d["els"]] or [0]) > 20
    ancho = 16.0
    if d.get("caras"):
        # (parte 12h5: los de Blender, por lo que miden sus caras)
        pts = [q for c in d["caras"] for q in c["p"]]
        alto = alto or max(q[1] for q in pts) > 20
        ancho = max(max(q[0] for q in pts) - min(q[0] for q in pts), max(q[2] for q in pts) - min(q[2] for q in pts))
    j(os.path.join(ASSETS, "models", "item", bid + ".json"), {"parent": B_ + bid, "display": _item_display(alto, ancho)})
    return [bid]


def escribir_doble(m):
    """Lo de dos bloques tumbado: un modelo para los pies y otro para la cabecera (mirando al norte: la cabecera al norte de
    los pies) y el estado con `facing` (hacia la cabecera) y `part`."""
    bid = m["id"]
    _, D_ = adornos()
    d = D_[bid]
    B_ = "darkcraft:block/"
    t = {k: B_ + v for k, v in d["t"].items()}
    for parte in ("pies", "cabecera"):
        j(os.path.join(ASSETS, "models", "block", f"{bid}_{parte}.json"), {"parent": "minecraft:block/block", "textures": t,
                                                                          "elements": d[parte]})
    giro = {"north": 0, "east": 90, "south": 180, "west": 270}
    v = {}
    for f, y in giro.items():
        for parte, nombre in (("foot", "pies"), ("head", "cabecera")):
            v[f"facing={f},part={parte}"] = dict({"model": B_ + f"{bid}_{nombre}"}, **({"y": y} if y else {}))
    j(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": v})
    # el objeto: los dos bloques juntos, mas pequeno (la cabecera, un bloque al norte)
    els = [dict(e) for e in d["pies"]]
    for e in d["cabecera"]:
        e2 = json.loads(json.dumps(e))
        e2["from"][2] -= 16
        e2["to"][2] -= 16
        if "rotation" in e2:
            e2["rotation"]["origin"][2] -= 16
        els.append(e2)
    # (el juego no deja que nada pase de -16 ni de 32: las cortinas de la cama con dosel salian 0,3 por delante de la cabecera y
    # su objeto no se cargaba; hasta la build 149)
    for e in els:
        for k in ("from", "to"):
            e[k] = [v if -16 <= v <= 32 else min(32.0, max(-16.0, v)) for v in e[k]]
    j(os.path.join(ASSETS, "models", "item", bid + ".json"), {"parent": "minecraft:block/block", "textures": t, "elements": els,
                                                             "display": _item_display(True)})
    return [bid]


def MUEBLE(id, es, en, forma, madera, semilla, mapa="WOOD"):
    """Un mueble de una madera (`roble`, `negra`, `caoba`): m mesa, h silla, b banco, k taburete, o alacena, e
    estanteria; o de los de una sola: j jergon, i pila de libros, r atril."""
    return M(id, es, en, None, formas=forma, sonido="WOOD", mapa=mapa, semilla=semilla, dureza=2.0, herramienta="axe",
             variantes=1, madera_mueble=madera)


# ------------------------------------------------------------------ la decoracion (parte 8i)

ESTANDARTES = {"valdrenn": ("t_rojo", "oro", "oro", "corona", False), "sombra": ("t_negro", "t_rojo", "t_rojo", "ojo", False),
               "almas": ("t_azul", "v_blanco", "v_blanco", "llama", False), "hueso": ("hueso", "t_negro", "t_negro", "calavera", False),
               "roto": ("t_gris", "t_negro", "t_negro", "corona", True)}
TAPICES = {"rojo": ("t_rojo", "oro"), "verde": ("t_verde", "oro"), "azul": ("t_azul", "v_blanco"), "negro": ("t_negro", "t_rojo"),
           "dorado": ("oro", "t_rojo")}
ALFOMBRAS = {"roja": ("t_rojo", "t_azul", "oro"), "azul": ("t_azul", "t_rojo", "v_blanco"), "raida": ("t_gris", "t_rojo", "hueso"),
             "verde": ("t_verde", "oro", "t_negro"), "dorada": ("oro", "t_rojo", "t_negro")}


def sueltas_decoracion():
    """Las texturas de la decoracion: los panos de los estandartes (mitad de arriba y de abajo), los tapices, las alfombras,
    el hueso, la cara de la calavera, la telarana y la lapida."""
    out = {}
    for i, (k, (campo, cen, emb, tipo, roto)) in enumerate(ESTANDARTES.items()):
        a, b = De.estandarte(900 + i, RAMPAS[campo], RAMPAS[cen], RAMPAS[emb], tipo, roto)
        out[f"estandarte_{k}_arriba"], out[f"estandarte_{k}_abajo"] = a, b
    for i, (k, (fondo, dib)) in enumerate(TAPICES.items()):
        out[f"tapiz_{k}"] = De.tapiz(910 + i, RAMPAS[fondo], RAMPAS[dib])
    for i, (k, (fondo, dib, rib)) in enumerate(ALFOMBRAS.items()):
        out[f"alfombra_{k}"] = De.alfombra(920 + i, RAMPAS[fondo], RAMPAS[dib], RAMPAS[rib])
    out["hueso"] = De.hueso(930, RAMPAS["hueso"])
    out["calavera_cara"] = De.calavera_cara(931, RAMPAS["hueso"])
    out["telarana"] = De.telarana(932)
    out["lapida"] = De.lapida(933, RAMPAS["granito"], RAMPAS["liquen"])
    return out


def DECO(id, es, en, forma, semilla, mapa="STONE", sonido="STONE", herramienta="pickaxe", dureza=1.5, **kw):
    """Una pieza de decoracion: d estandarte, g tapiz, n calavera, q monton de huesos, u telarana, w lapida, x cruz de
    piedra, y ataud, z gargola, S busto y F jaula colgante."""
    return M(id, es, en, None, formas=forma, sonido=sonido, mapa=mapa, semilla=semilla, dureza=dureza, herramienta=herramienta,
             variantes=1, **kw)


# ------------------------------------------------------------------ lo vivo y lo que se rompe (parte 8k)
# (ya no quedan letras: estas formas son cifras) 1 raices vivas, 2 pared con ojos, 3 carne, 4 racimo de cristal, 5 roca con
# vetas de cristal, 6 piedra sangrante, 7 charco de sangre y 8 lo que se rompe (jarrones y urnas)

VIVOS = ("1", "2", "3", "4", "5", "6", "7", "8")
CRISTALES = {"azul": "f_almas", "violeta": "f_arcano", "rojo": "f_sangre", "blanco": "cristal_blanco",
             "ambar": "f_sagrado", "verde": "f_veneno"}
ROMPIBLES = {"jarron": ("barro_cocido", "t_negro"), "jarron_grande": ("barro_cocido", "t_rojo"), "urna_huesos": ("hueso", "t_negro")}


def sueltas_vivos():
    """Las texturas de lo vivo (las animadas, con su .mcmeta) y de lo que se rompe."""
    out = {}
    out["raices_vivas"] = Vi.raices(961, RAMPAS["raiz"], RAMPAS["tierra"])
    ANIM["raices_vivas"] = 3
    out["ojos"] = Vi.ojos(962)
    ANIM["ojos"] = 2
    out["carne"] = Vi.carne(963, RAMPAS["carne"], RAMPAS["venas"])
    ANIM["carne"] = 3
    for i, (k, rp) in enumerate(CRISTALES.items()):
        out[f"cristal_{k}"] = Vi.cristal(964 + i, RAMPAS[rp])
    out["vetas_cristal"] = Vi.vetas(970, RAMPAS["f_arcano"])
    # las setas gigantes (parte 8n): el sombrero y sus motas que relucen, las laminas y lo que reluce entre ellas
    out["seta_sombrero"] = RAMPAS["seta"].pintar(Es.seta_sombrero(976).v, 0.6)
    out["seta_motas"] = Es.seta_motas(976, RAMPAS["seta_luz"])
    out["seta_laminas"] = RAMPAS["laminas"].pintar(Es.seta_laminas(977).v, 0.5)
    out["seta_laminas_luz"] = Es.seta_laminas_luz(977, RAMPAS["seta_luz"])
    # la lava enfriada (parte 8m): la costra y lo que brilla entre las placas
    out["lava_costra"] = RAMPAS["lava_costra"].pintar(Rg.costra_lava(975)[0].v, 0.6)
    out["vetas_lava"] = Rg.vetas_lava(975, RAMPAS["f_natural"])
    out["sangre"] = Vi.sangre(971)
    out["charco_sangre"] = Vi.charco(972)
    ANIM["charco_sangre"] = 4
    for i, (k, (rp, banda)) in enumerate(ROMPIBLES.items()):
        out[k + "_barro"] = Vi.barro_cocido(980 + i, RAMPAS[rp], RAMPAS[banda])
    gota = Ag.gota("fall")
    gota[..., 0] = np.where(gota[..., 3] > 0, 150, 0)
    gota[..., 1] = np.where(gota[..., 3] > 0, 14, 0)
    gota[..., 2] = np.where(gota[..., 3] > 0, 12, 0)
    out["particle/gota_sangre"] = gota
    return out


def VIVO(id, es, en, forma, semilla, mapa="COLOR_RED", sonido="STONE", herramienta="pickaxe", dureza=1.5, **kw):
    return M(id, es, en, None, formas=forma, sonido=sonido, mapa=mapa, semilla=semilla, dureza=dureza, herramienta=herramienta,
             variantes=1, **kw)


def escribir_vivo(m):
    """Lo vivo: cubos animados, cubos con encima un dibujo que brilla (los ojos, las vetas, la sangre), racimos de cristal
    (planos en cruz que brillan), el charco y los jarrones (que se rompen a golpes)."""
    bid, f = m["id"], m["formas"]
    bs = os.path.join(ASSETS, "blockstates")
    mb = os.path.join(ASSETS, "models", "block")
    mi = os.path.join(ASSETS, "models", "item")
    B_ = "darkcraft:block/"
    caras = ("down", "up", "north", "south", "west", "east")

    def cubo_con_brillo(base, encima, brilla=True, donde=caras):
        el_base = {"from": [0, 0, 0], "to": [16, 16, 16], "faces": {c: {"uv": [0, 0, 16, 16], "texture": "#base", "cullface": c}
                                                                 for c in caras}}
        el_enc = {"from": [0, 0, 0], "to": [16, 16, 16], "faces": {c: {"uv": [0, 0, 16, 16], "texture": "#encima", "cullface": c}
                                                                for c in donde}}
        if brilla:
            el_enc["shade"] = False
            el_enc["forge_data"] = {"block_light": 15, "sky_light": 15, "ambient_occlusion": False}
        return {"parent": "minecraft:block/block", "render_type": "minecraft:cutout",
                "textures": {"particle": B_ + base, "base": B_ + base, "encima": B_ + encima}, "elements": [el_base, el_enc]}

    if f in ("1", "3"):
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/cube_all", "textures": {"all": B_ + bid}})
    elif f == "2":
        j(os.path.join(mb, bid + ".json"), cubo_con_brillo("sillar_oscuro", "ojos"))
    elif f == "5":
        j(os.path.join(mb, bid + ".json"), cubo_con_brillo(m.get("base_tex", "roca_oscura"), m.get("vetas_tex", "vetas_cristal")))
    elif f == "6":
        j(os.path.join(mb, bid + ".json"), cubo_con_brillo("sillar_gris", "sangre", brilla=False, donde=caras[2:]))
    elif f == "4":
        # planos en cruz, cada uno con un trozo del dibujo sin estirarlo (todo el alto; de ancho, lo que toca)
        k = m["cristal"]
        els = []
        for (cx, cz, ancho, alto, ang, corre) in ((8, 8, 9, 14, 45, 0), (8, 8, 9, 12, -45, 1.5), (4.5, 11, 5, 8, 45, -2.5),
                                                   (11.5, 5, 5, 9, -45, 2.5), (5, 5, 4, 6, -45, -3), (11, 11, 4, 7, 45, 3)):
            wu = min(16.0, ancho * 16.0 / alto)
            u0 = min(16.0 - wu, max(0.0, 8 - wu / 2 + corre))
            uv = [round(u0, 2), 0, round(u0 + wu, 2), 16]
            els.append({"from": [cx - ancho / 2, 0, cz], "to": [cx + ancho / 2, alto, cz], "shade": False,
                        "rotation": {"origin": [cx, 0, cz], "axis": "y", "angle": ang},
                        "forge_data": {"block_light": 15, "sky_light": 15, "ambient_occlusion": False},
                        "faces": {"north": {"uv": uv, "texture": "#cristal"},
                                  "south": {"uv": uv, "texture": "#cristal"}}})
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/block", "render_type": "minecraft:cutout",
                                           "textures": {"cristal": B_ + f"cristal_{k}", "particle": B_ + f"cristal_{k}"},
                                           "elements": els})
    elif f == "7":
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/carpet", "render_type": "minecraft:cutout",
                                           "textures": {"wool": B_ + "charco_sangre", "particle": B_ + "charco_sangre"}})
    elif f == "8":
        t = {"barro": B_ + bid + "_barro", "particle": B_ + bid + "_barro"}
        if bid == "jarron":
            perfil = [(0, 1, 4), (1, 7, 5), (7, 9, 4), (9, 10, 2.5), (10, 11, 3)]
        elif bid == "jarron_grande":
            perfil = [(0, 1, 3), (1, 4, 5), (4, 11, 6), (11, 13, 4.5), (13, 15, 2.5), (15, 16, 3.5)]
        else:
            perfil = [(0, 1, 3.5), (1, 8, 5), (8, 9, 4), (9, 10, 4.5), (10, 11, 2)]
        els = [_caja((8 - r, y0, 8 - r), (8 + r, y1, 8 + r), "#barro") for (y0, y1, r) in perfil]
        # las asas del anfora
        if bid == "jarron_grande":
            els += [_caja((1.5, 9, 7.5), (2.5, 14, 8.5), "#barro"), _caja((13.5, 9, 7.5), (14.5, 14, 8.5), "#barro"),
                    _caja((2, 13.5, 7.5), (5.5, 14.5, 8.5), "#barro"), _caja((10.5, 13.5, 7.5), (14, 14.5, 8.5), "#barro")]
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/block", "textures": t, "elements": els})
    if f == "4":
        # como el racimo de amatista del juego: crece hacia donde mira (arriba, abajo o a un lado)
        mod = f"darkcraft:block/{bid}"
        j(os.path.join(bs, bid + ".json"), {"variants": {
            "facing=up": {"model": mod}, "facing=down": {"model": mod, "x": 180},
            "facing=north": {"model": mod, "x": 90}, "facing=south": {"model": mod, "x": 90, "y": 180},
            "facing=west": {"model": mod, "x": 90, "y": 270}, "facing=east": {"model": mod, "x": 90, "y": 90}}})
    elif f == "7":
        j(os.path.join(bs, bid + ".json"), {"variants": {"": [dict({"model": f"darkcraft:block/{bid}"}, **({"y": g} if g else {}))
                                                              for g in (0, 90, 180, 270)]}})
    else:
        j(os.path.join(bs, bid + ".json"), {"variants": {"": {"model": f"darkcraft:block/{bid}"}}})
    if f == "4":
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": B_ + f"cristal_{m['cristal']}"}})
    else:
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
    return [bid]


def botin_rompibles():
    """Lo que sueltan los jarrones y las urnas al romperse: muchas veces nada; flechas o huesos (de momento, objetos del
    juego: cuando el mod tenga los suyos —frutos, piedras de forja...— van aqui)."""
    d = os.path.join(DATA, "darkcraft", "loot_tables", "blocks")
    for bid in ROMPIBLES:
        huesos = 40 if bid == "urna_huesos" else 12
        entradas = [{"type": "minecraft:empty", "weight": 60},
                    {"type": "minecraft:item", "name": "minecraft:arrow", "weight": 25,
                     "functions": [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 1, "max": 4}}]},
                    {"type": "minecraft:item", "name": "minecraft:bone", "weight": huesos,
                     "functions": [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 1, "max": 2}}]}]
        j(os.path.join(d, bid + ".json"), {"type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0, "entries": entradas}],
                                          "random_sequence": "darkcraft:blocks/" + bid})


# ------------------------------------------------------------------ lo que faltaba (parte 8l)
# ya no quedan letras ni cifras para las formas: # arcon (con su pantalla), ! escalera de mano, + puerta especial (la reja
# y el porton, que se abren a mano) y & estatua; y, en las piedras de PIEDRAS_ARCO, ^ arco y = cornisa (con sufijo)

OBRAS = ("#", "!", "+", "&")
ARCONES = {"arcon_roble": ("roble", "m_roble", "hierro"), "arcon_hierro": ("hierro", "hierro_n", "hierro"),
           "arcon_oro": ("oro", "m_negra", "oro")}
ESCALERAS_MANO = {"escalera_mano_roble": "madera", "escalera_mano_hierro": "hierro", "escalera_cuerda": "cuerda"}
PUERTAS_ESP = ("puerta_reja", "porton_hierro")
PIEDRAS_ESTATUA = {"estatua_caliza": ("caliza", None), "estatua_marmol": ("marmol", 1), "estatua_basalto": ("basalto", None)}
ESTATUAS = {"estatua_caballero": "estatua_caliza", "estatua_orante": "estatua_marmol", "estatua_doliente": "estatua_basalto"}
PIEDRAS_ARCO = ("sillar_gris", "sillar_palido", "sillar_oscuro", "sillar_rojo", "marmol_blanco", "marmol_negro",
                "sillar_aureo", "sillar_serpentina", "sillar_carmesi", "sillar_obsidiana", "sillar_blanco", "carcava",
                "carcava_lisa", "sillar_puerto", "sillar_puerto_liso")


def sueltas_obras():
    """Las texturas de los arcones (y su pantalla), las escaleras de mano, las puertas especiales y la piedra de las
    estatuas."""
    out = {}
    for i, (bid, (tipo, cuerpo, herraje)) in enumerate(ARCONES.items()):
        r = {"cuerpo": RAMPAS[cuerpo], "herraje": RAMPAS[herraje]}
        sem = 1101 + 10 * i
        out[bid + "_lado"] = O.arcon_lado(sem, tipo, r)
        out[bid + "_frente"] = O.arcon_frente(sem, tipo, r)
        out[bid + "_tapa"] = O.arcon_tapa(sem, tipo, r)
    out["arcon_dentro"] = O.arcon_dentro(1199, RAMPAS["m_roble"])
    out["gui/arcon"] = O.pantalla_arcon()
    rampas_esc = {"madera": {"madera": RAMPAS["m_roble"], "hierro": RAMPAS["hierro"]}, "hierro": {"hierro": RAMPAS["hierro_n"]},
                  "cuerda": {"madera": RAMPAS["m_roble"], "cuerda": RAMPAS["cuerda"], "hierro": RAMPAS["hierro"]}}
    for i, (bid, tipo) in enumerate(ESCALERAS_MANO.items()):
        out[bid] = O.escalera_mano(1130 + i, tipo, rampas_esc[tipo])
    for bid, mitades in (("puerta_reja", O.puerta_reja(1140, RAMPAS["hierro_n"])),
                         ("porton_hierro", O.porton(1141, RAMPAS["hierro_n"], RAMPAS["oxido"]))):
        imgs = []
        for suf, (rgb, alfa) in zip(("_abajo", "_arriba"), mitades):
            img = P.imagen(rgb, alfa)
            out[bid + suf] = img
            imgs.append(img)
        n = P.N
        entera = Image.new("RGBA", (n, 2 * n))
        entera.paste(imgs[1], (0, 0))
        entera.paste(imgs[0], (0, n))
        obj = Image.new("RGBA", (n, n))
        obj.paste(entera.resize((n // 2, n), Image.BOX), (n // 4, 0))
        out["item/" + bid] = obj
    for i, (nombre, (rampa, vetas)) in enumerate(PIEDRAS_ESTATUA.items()):
        out[nombre] = O.piedra_lisa(1150 + i, RAMPAS[rampa], vetas)
    return out


def OBRA(id, es, en, forma, semilla, mapa="STONE", sonido="STONE", herramienta="pickaxe", dureza=1.5, **kw):
    return M(id, es, en, None, formas=forma, sonido=sonido, mapa=mapa, semilla=semilla, dureza=dureza, herramienta=herramienta,
             variantes=1, **kw)


def altura_arco(i):
    """Donde empieza la piedra en la columna i (de 1 pixel) de un arco apuntado de un bloque de ancho: dos arcos de radio
    12 que nacen en los bordes (y 0) y se cortan en el medio a 11,3; redondeado a medio pixel. Lo mismo en Java (Arco)."""
    x = i + 0.5
    c = 12 if x <= 8 else 4
    return round(math.sqrt(max(0.0, 144 - (x - c) ** 2)) * 2) / 2


def fondo_cornisa(k):
    """Lo que sobresale de la pared el escalon k (0 abajo .. 6) de una cornisa: de 4 a 16 en curva de S (cimacio); el de
    arriba del todo (y 14 a 16), entero. Lo mismo en Java (Cornisa)."""
    t = k / 6
    return round((4 + 12 * t * t * (3 - 2 * t)) * 2) / 2


def modelo_arco(tex):
    els = [_caja((0, 12, 0), (16, 16, 16), "#all")]
    for i in range(16):
        h = altura_arco(i)
        if h < 12:
            els.append(_caja((i, h, 0), (i + 1, 12, 16), "#all", caras=("north", "south", "east", "west", "down")))
    return {"parent": "minecraft:block/block", "textures": {"all": tex, "particle": tex}, "elements": els}


def modelo_cornisa(tex):
    els = []
    for k in range(7):
        w = fondo_cornisa(k)
        els.append(_caja((0, 2 * k, 16 - w), (16, 2 * k + 2, 16), "#all", caras=("north", "south", "east", "west", "down")))
    els.append(_caja((0, 14, 0), (16, 16, 16), "#all"))
    return {"parent": "minecraft:block/block", "textures": {"all": tex, "particle": tex}, "elements": els}


def _estatua(tipo):
    """Los elementos de una estatua de dos bloques de alto (mira al norte): un pedestal y la figura."""
    pie = [_caja((2, 0, 2), (14, 2.5, 14), "#p"), _caja((2.5, 2.5, 2.5), (13.5, 3.5, 13.5), "#p")]
    if tipo == "estatua_caballero":
        # un caballero con la espada clavada delante y las manos en el pomo
        cuello = {"origin": [8, 23, 8], "axis": "y", "angle": 0}
        return pie + [
            _caja((5, 3.5, 6.5), (7.5, 13, 9.5), "#p"), _caja((8.5, 3.5, 6.5), (11, 13, 9.5), "#p"),
            _caja((4.6, 3.5, 5.6), (7.8, 5, 9.8), "#p"), _caja((8.2, 3.5, 5.6), (11.4, 5, 9.8), "#p"),
            _caja((4.5, 12, 6), (11.5, 16, 10), "#p"), _caja((4.5, 16, 6), (11.5, 23, 10), "#p"),
            _caja((5, 17, 5.4), (11, 22.5, 6), "#p"),
            _caja((2.8, 20.5, 5.5), (5, 24, 10.5), "#p"), _caja((11, 20.5, 5.5), (13.2, 24, 10.5), "#p"),
            _caja((3.2, 17, 6.5), (5, 21.5, 9.5), "#p"), _caja((11, 17, 6.5), (12.8, 21.5, 9.5), "#p"),
            _caja((4.5, 16.8, 5.5), (6.8, 18.4, 8.5), "#p"), _caja((9.2, 16.8, 5.5), (11.5, 18.4, 8.5), "#p"),
            _caja((7.45, 3.5, 5.6), (8.55, 15.6, 6.2), "#p"), _caja((5.6, 15.6, 5.4), (10.4, 16.4, 6.4), "#p"),
            _caja((7.6, 16.4, 5.5), (8.4, 18.4, 6.3), "#p"), _caja((6.6, 16.6, 4.9), (9.4, 18.8, 6.9), "#p"),
            _caja((7.3, 18.8, 5.5), (8.7, 19.8, 6.5), "#p"),
            _caja((5.5, 23, 6), (10.5, 28.5, 10.5), "#p", rot=cuello), _caja((7.6, 28.5, 6.2), (8.4, 30.2, 10.2), "#p"),
            _caja((5.2, 25.4, 5.6), (10.8, 26, 6), "#p"),
            _caja((4, 6, 10), (12, 23, 11), "#p")]
    cabeza = {"origin": [8, 21.5, 8], "axis": "x", "angle": 22.5}
    if tipo == "estatua_orante":
        # una mujer con velo que reza, la cabeza inclinada
        return pie + [
            _caja((4, 3.5, 4.5), (12, 10, 11.5), "#p"), _caja((4.5, 10, 5), (11.5, 16, 11), "#p"),
            _caja((5, 16, 5.5), (11, 21.5, 10.5), "#p"),
            _caja((3.8, 15.5, 6), (5, 21, 9.5), "#p"), _caja((11, 15.5, 6), (12.2, 21, 9.5), "#p"),
            _caja((5, 15.5, 4.5), (7.2, 17.5, 7), "#p"), _caja((8.8, 15.5, 4.5), (11, 17.5, 7), "#p"),
            _caja((7, 16, 3.8), (9, 20, 5), "#p"),
            _caja((6, 21.5, 6), (10, 26, 10), "#p", rot=cabeza), _caja((5.6, 21.8, 6.4), (10.4, 26.6, 10.6), "#p", rot=cabeza),
            _caja((5.2, 13, 9.8), (10.8, 23, 11.2), "#p"),
            _caja((5, 3.5, 4.2), (6, 10, 4.5), "#p"), _caja((7.5, 3.5, 4.2), (8.5, 10, 4.5), "#p"),
            _caja((10, 3.5, 4.2), (11, 10, 4.5), "#p")]
    # la doliente: encapuchada, la cabeza baja y las manos en la cara
    cabeza = {"origin": [8, 22, 8], "axis": "x", "angle": 22.5}
    return pie + [
        _caja((4, 3.5, 4.5), (12, 12, 11.5), "#p"), _caja((4.5, 12, 5), (11.5, 18, 11), "#p"),
        _caja((5, 18, 5.5), (11, 22, 10.5), "#p"),
        _caja((3.8, 16, 6), (5.2, 21.5, 9.5), "#p"), _caja((10.8, 16, 6), (12.2, 21.5, 9.5), "#p"),
        _caja((5.2, 19, 4.6), (7.6, 22.5, 6.6), "#p"), _caja((8.4, 19, 4.6), (10.8, 22.5, 6.6), "#p"),
        _caja((5.3, 22, 5.8), (10.7, 27.5, 11), "#p", rot=cabeza), _caja((6, 22.6, 4.8), (10, 25.4, 6), "#p", rot=cabeza),
        _caja((5, 3.5, 4.2), (6, 12, 4.5), "#p"), _caja((7.5, 3.5, 4.2), (8.5, 12, 4.5), "#p"),
        _caja((10, 3.5, 4.2), (11, 12, 4.5), "#p"), _caja((4.2, 8, 11.5), (11.8, 18, 12), "#p")]


def escribir_obra(m):
    """Los arcones (cerrado y abierto, cuatro giros), las escaleras de mano (como la del juego), las puertas especiales y
    las estatuas."""
    bid, f = m["id"], m["formas"]
    bs = os.path.join(ASSETS, "blockstates")
    mb = os.path.join(ASSETS, "models", "block")
    mi = os.path.join(ASSETS, "models", "item")
    B_ = "darkcraft:block/"
    giro = {"north": 0, "east": 90, "south": 180, "west": 270}
    if f == "#":
        t = {"lado": B_ + bid + "_lado", "frente": B_ + bid + "_frente", "tapa": B_ + bid + "_tapa",
             "dentro": B_ + "arcon_dentro", "particle": B_ + bid + "_lado"}

        def caja_arcon(y0, y1, v0, v1, arriba, abajo, rot=None):
            e = {"from": [1, y0, 1], "to": [15, y1, 15], "faces": {
                "north": {"uv": [1, v0, 15, v1], "texture": "#frente"},
                "south": {"uv": [1, v0, 15, v1], "texture": "#lado"},
                "east": {"uv": [1, v0, 15, v1], "texture": "#lado"},
                "west": {"uv": [1, v0, 15, v1], "texture": "#lado"},
                "up": {"uv": [1, 1, 15, 15], "texture": arriba},
                "down": {"uv": [1, 1, 15, 15], "texture": abajo}}}
            if rot:
                e["rotation"] = rot
            return e
        cofre = caja_arcon(0, 10, 6, 16, "#dentro", "#tapa")
        tapa = caja_arcon(10, 14, 2, 6, "#tapa", "#dentro")
        tapa_abierta = caja_arcon(10, 14, 2, 6, "#tapa", "#dentro", rot={"origin": [8, 10, 15], "axis": "x", "angle": 45})
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/block", "textures": t, "elements": [cofre, tapa]})
        j(os.path.join(mb, bid + "_abierto.json"), {"parent": "minecraft:block/block", "textures": t, "elements": [cofre, tapa_abierta]})
        v = {}
        for d, y in giro.items():
            for ab in ("false", "true"):
                for br in ("false", "true"):
                    v[f"abierto={ab},brilla={br},facing={d}"] = dict({"model": B_ + bid + ("_abierto" if ab == "true" else "")},
                                                                    **({"y": y} if y else {}))
        j(os.path.join(bs, bid + ".json"), {"variants": v})
        j(os.path.join(mi, bid + ".json"), {"parent": B_ + bid})
    elif f == "!":
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/ladder", "render_type": "minecraft:cutout",
                                           "textures": {"particle": B_ + bid, "texture": B_ + bid}})
        j(os.path.join(bs, bid + ".json"), _girado(bid, B_ + bid))
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": B_ + bid}})
    elif f == "+":
        t = {"bottom": B_ + bid + "_abajo", "top": B_ + bid + "_arriba"}
        for mitad, en in (("abajo", "bottom"), ("arriba", "top")):
            for lado, en_l in (("izq", "left"), ("der", "right")):
                for suf in ("", "_abierta"):
                    padre = f"minecraft:block/door_{en}_{en_l}" + ("_open" if suf else "")
                    j(os.path.join(mb, f"{bid}_{mitad}_{lado}{suf}.json"), {"parent": padre, "textures": t,
                                                                            "render_type": "minecraft:cutout"})
        j(os.path.join(bs, bid + ".json"), estado_puerta(bid))
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": f"darkcraft:item/{bid}"}})
    elif f == "&":
        piedra = B_ + ESTATUAS[bid]
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/block", "textures": {"p": piedra, "particle": piedra},
                                           "elements": _estatua(bid)})
        j(os.path.join(bs, bid + ".json"), _girado(bid, B_ + bid))
        j(os.path.join(mi, bid + ".json"), {"parent": B_ + bid, "display": {
            "gui": {"rotation": [30, 225, 0], "translation": [0, -3, 0], "scale": [0.42, 0.42, 0.42]},
            "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.25, 0.25, 0.25]},
            "fixed": {"rotation": [0, 0, 0], "translation": [0, -2, 0], "scale": [0.4, 0.4, 0.4]},
            "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.3, 0.3, 0.3]},
            "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.3, 0.3, 0.3]}}})
    return [bid]


# ------------------------------------------------------------------ el catalogo

def M(id, es, en, receta, formas="BELM", sonido="STONE", mapa="STONE", semilla=None, variantes=3, dureza=1.5,
      herramienta="pickaxe", juego="STONE", madera="OAK", extra=None, **kw):
    """Un material. sonido: una constante de SoundType; mapa: una de MapColor; juego: una de BlockSetType (puertas y
    trampillas); madera: una de WoodType (cancelas) —las comprueba el compilador de Java—; herramienta: pickaxe o axe;
    extra(m): texturas de mas (puerta, trampilla; las que empiezan por "item/" van a las de los objetos)."""
    return dict(id=id, es=es, en=en, receta=receta, formas=formas, sonido=sonido, mapa=mapa,
                semilla=semilla or zlib.crc32(id.encode()) % 10000, variantes=variantes, dureza=dureza,
                herramienta=herramienta, juego=juego, madera=madera, extra=extra, **kw)


def MADERA(id, es, en, rampa, mapa, juego, madera, semilla, base=0.55, formas="BELVPDT", **kw):
    """Una madera: tablones (con escalera, losa, valla, cancela, puerta y trampilla)."""
    return M(id, es, en, t_tablas(rampa, base=base, **kw), formas=formas, sonido="WOOD", mapa=mapa, semilla=semilla,
             dureza=2.0, herramienta="axe", juego=juego, madera=madera,
             extra=extra_madera(rampa, base=base, puerta="D" in formas, trampilla="T" in formas,
                                valla="V" in formas or "P" in formas, agujeros=kw.get("agujeros", 0.0),
                                cuarteado=kw.get("cuarteado", 0.0)))


def SUELO(id, es, en, receta, mapa, sonido, semilla, herramienta="shovel", girar=True, **kw):
    """Un suelo: bloque y losa (para suavizar el terreno), cuatro variantes (giradas al azar, si no tiene nada que siga de
    un bloque al otro)."""
    return M(id, es, en, receta, formas="BL", sonido=sonido, mapa=mapa, semilla=semilla, dureza=0.6, herramienta=herramienta,
             variantes=4, girar=girar, **kw)


def HIERBA(id, es, en, receta, mapa, semilla, sonido="GRASS", abajo=None):
    """Un bloque de hierba: arriba, lado (con el fleco) y abajo la tierra (`abajo`: la textura de debajo); bloque y losa."""
    return M(id, es, en, receta, formas="BL", sonido=sonido, mapa=mapa, semilla=semilla, dureza=0.6, herramienta="shovel",
             variantes=4, girar=True, caras=True, abajo=abajo or ("tierra" if id != "hierba_pantano" else "turba"),
             etiquetas=("dirt",))


def ROCA(id, es, en, receta, mapa, sonido, semilla, dureza=1.5):
    """Roca natural: bloque, escalera, losa y muro; cuatro variantes que casan entre si (no se giran: los estratos y las
    caras siguen de un bloque al otro)."""
    return M(id, es, en, receta, formas="BELM", sonido=sonido, mapa=mapa, semilla=semilla, dureza=dureza, variantes=4)


def PLANTA(id, es, en, receta, semilla, mapa="PLANT", sonido="GRASS", **kw):
    """Una planta en cruz (con transparencia), sin choque. `luz` (0-15) y `brilla` (se ve a plena luz: lo que reluce)."""
    return M(id, es, en, receta, formas="X", sonido=sonido, mapa=mapa, semilla=semilla, dureza=0.0, herramienta="hoe",
             variantes=1, **kw)


def AGUA(id, es, en, receta, semilla, mapa="PLANT"):
    """Lo que flota en el agua (nenufares, lenteja de agua): se pone sobre el agua, como el nenufar del juego; una lamina
    a ras del agua, girada al azar."""
    return M(id, es, en, receta, formas="~", sonido="LILY_PAD", mapa=mapa, semilla=semilla, dureza=0.0, herramienta="hoe",
             variantes=1)


def CORTEZA(id, es, en, tipo, rampa, mapa, semilla, base=0.5, musgo=0.0, vena=None, chispas=0, sonido="WOOD",
            herramienta="axe", dureza=2.0):
    """La corteza de un arbol: bloque (corteza por todas las caras: los troncos gordos se hacen de piezas), escalera, losa y
    muro (para redondearlos, raices y ramas gruesas); tres variantes que casan entre si (no se giran: la veta va de arriba
    abajo)."""
    return M(id, es, en, t_corteza(tipo, rampa, base, musgo, vena, chispas), formas="BELM", sonido=sonido, mapa=mapa,
             semilla=semilla, dureza=dureza, herramienta=herramienta, etiquetas=("logs",))


def TRONCO(id, es, en, corteza, madera, rampa_c, mapa, semilla, base=0.55, tapa=None, sonido="WOOD", herramienta="axe",
           dureza=2.0):
    """El tronco (con eje): por los lados la corteza (las variantes de `corteza`, al azar) y la testa arriba y abajo."""
    return M(id, es, en, None, formas="C", sonido=sonido, mapa=mapa, semilla=semilla, dureza=dureza, herramienta=herramienta,
             lado_de=corteza, tapa=tapa or t_testa(madera, rampa_c, base), etiquetas=("logs",))


GRUESOS = {"Q": 2, "R": 4, "U": 6}   # medio grueso (en dieciseisavos) de cada forma de rama: 4, 8 y 12 pixeles


def RAMA(id, es, en, corteza, mapa, semilla, forma="R", sonido="WOOD", herramienta="axe"):
    """Una rama: un palo (Q ramita de 4 pixeles, R rama de 8, U rama gruesa de 12) que se une a lo que tiene alrededor por
    sus seis caras, con la corteza de su arbol (la veta va a lo largo de cada brazo) y la testa en las puntas."""
    return M(id, es, en, None, formas=forma, sonido=sonido, mapa=mapa, semilla=semilla, dureza=1.5, herramienta=herramienta,
             lado_de=corteza, etiquetas=("logs",))


def RACIMO(id, es, en, hojas, mapa, semilla, sonido="AZALEA_LEAVES", **kw):
    """Un racimo de hojas: tres o cuatro bultos de hojas de distinto tamano (no un cubo) con la textura de sus hojas, para
    las puntas de las ramas y el borde de las copas."""
    return M(id, es, en, None, formas="K", sonido=sonido, mapa=mapa, semilla=semilla, dureza=0.2, herramienta="hoe",
             lado_de=hojas, etiquetas=("leaves",), **kw)


def HOJAS(id, es, en, receta, mapa, semilla, sonido="AZALEA_LEAVES", **kw):
    """Hojas: un cubo con huecos (se ven las hojas de detras y el cielo); tres variantes. No se caen solas."""
    return M(id, es, en, receta, formas="O", sonido=sonido, mapa=mapa, semilla=semilla, dureza=0.2, herramienta="hoe",
             variantes=3, etiquetas=("leaves",), **kw)


def COLGANTE(id, es, en, rampa, mapa, semilla):
    """Musgo que cuelga (de una cara de abajo firme, de hojas, de ramas o de otro igual); el de abajo del todo, la punta."""
    return M(id, es, en, t_colgante(rampa), formas="G", sonido="HANGING_ROOTS", mapa=mapa, semilla=semilla, dureza=0.0,
             herramienta="hoe", variantes=1)


def LIANA(id, es, en, receta, mapa, semilla):
    """Una liana: se pega a las caras de los bloques de al lado (y de arriba), como la enredadera; se trepa."""
    return M(id, es, en, receta, formas="Y", sonido="VINE", mapa=mapa, semilla=semilla, dureza=0.2, herramienta="hoe",
             variantes=1, etiquetas=("climbable",))


def HOJARASCA(id, es, en, receta, mapa, semilla, sonido="AZALEA_LEAVES"):
    """Hojas caidas: una alfombra de un pixel con huecos (se ve el suelo de debajo)."""
    return M(id, es, en, receta, formas="A", sonido=sonido, mapa=mapa, semilla=semilla, dureza=0.1, herramienta="hoe",
             variantes=1)


def ENCHARCADO(id, es, en, base, mapa, semilla):
    """Un suelo encharcado (parte 9k, la cienaga): el bloque `base` (con sus variantes y sus giros) y encima una lamina de agua
    de un pixel (translucida, animada, del color del agua del bioma): parece agua y se anda como suelo. Sin texturas propias:
    el estado es un multipart con los modelos de `base` y el de la lamina."""
    return M(id, es, en, None, formas="@", sonido="MUD", mapa=mapa, semilla=semilla, dureza=0.6, herramienta="shovel",
             variantes=1, base=base, etiquetas=("dirt",))


def METAL(id, es, en, receta, mapa, semilla, sonido="METAL", variantes=3):
    """Un metal: bloque, escalera, losa y muro (con pico)."""
    return M(id, es, en, receta, formas="BELM", sonido=sonido, mapa=mapa, semilla=semilla, dureza=4.0, variantes=variantes)


def REJA(id, es, en, receta, mapa, semilla):
    """Una reja: barrotes que se unen a los de al lado y a las caras firmes (como los barrotes del juego)."""
    return M(id, es, en, receta, formas="I", sonido="METAL", mapa=mapa, semilla=semilla, dureza=5.0, variantes=1)


def CADENA(id, es, en, receta, mapa, semilla):
    """Una cadena (con eje: de pie, o tumbada a lo largo o a lo ancho)."""
    return M(id, es, en, receta, formas="Z", sonido="CHAIN", mapa=mapa, semilla=semilla, dureza=5.0, variantes=1)


def VIDRIO(id, es, en, receta, mapa, semilla):
    """Vidrio: el bloque (translucido; entre dos iguales no se ve la cara de en medio) y su panel."""
    return M(id, es, en, receta, formas="WJ", sonido="GLASS", mapa=mapa, semilla=semilla, dureza=0.3, variantes=1)


def VIGA(id, es, en, rampa, mapa, semilla, base=0.55):
    return M(id, es, en, None, formas="C", sonido="WOOD", mapa=mapa, semilla=semilla, dureza=2.0, herramienta="axe",
             lado=t_viga_lado(rampa, base), tapa=t_viga_tapa(rampa, base))


MATERIALES = [
    M("sillar_gris", "Sillar de granito", "Granite Ashlar", t_sillar_gris, sonido="STONE", mapa="STONE", semilla=101),
    M("sillar_palido", "Sillar de caliza", "Limestone Ashlar", t_sillar_palido, sonido="TUFF", mapa="SAND", semilla=102),
    M("sillar_oscuro", "Sillar de basalto", "Basalt Ashlar", t_sillar_oscuro, sonido="DEEPSLATE_BRICKS", mapa="COLOR_BLACK", semilla=103, dureza=2.0),
    M("sillar_musgoso", "Sillar musgoso", "Mossy Ashlar", t_sillar_musgoso, sonido="STONE", mapa="COLOR_GREEN", semilla=104),
    M("sillar_agrietado", "Sillar agrietado", "Cracked Ashlar", t_sillar_agrietado, sonido="STONE", mapa="STONE", semilla=105),
    M("sillar_nevado", "Sillar escarchado", "Frosted Ashlar", t_sillar_nevado, sonido="STONE", mapa="ICE", semilla=106),
    M("sillar_verdin", "Sillar con verdín", "Slimed Ashlar", t_sillar_verdin, sonido="MUD_BRICKS", mapa="COLOR_GREEN", semilla=107),
    M("marmol_blanco", "Mármol blanco", "White Marble", t_marmol_blanco, sonido="CALCITE", mapa="QUARTZ", semilla=108),
    M("marmol_negro", "Mármol negro", "Black Marble", t_marmol_negro, sonido="POLISHED_DEEPSLATE", mapa="COLOR_BLACK", semilla=109, dureza=2.0),
    M("sillar_rojo", "Sillar de arenisca roja", "Red Sandstone Ashlar", t_sillar_rojo, sonido="STONE", mapa="COLOR_RED", semilla=110),
    M("ladrillo_viejo", "Ladrillo viejo", "Old Brick", t_ladrillo_viejo, sonido="MUD_BRICKS", mapa="COLOR_RED", semilla=111),
    M("ladrillo_oscuro", "Ladrillo oscuro", "Dark Brick", t_ladrillo_oscuro, sonido="NETHER_BRICKS", mapa="COLOR_BROWN", semilla=112),
    M("adoquin", "Adoquín", "Cobbled Paving", t_adoquin, sonido="STONE", mapa="STONE", semilla=113),
    M("enlosado", "Enlosado", "Flagstones", t_enlosado, sonido="STONE", mapa="STONE", semilla=114),
    M("piedra_tallada", "Piedra tallada", "Carved Stone", t_piedra_tallada, sonido="STONE", mapa="SAND", semilla=115, variantes=1),
    M("mamposteria", "Mampostería", "Rubble Masonry", t_mamposteria, sonido="STONE", mapa="STONE", semilla=116),
    M("columna_gris", "Columna de granito", "Granite Column", None, formas="C", sonido="STONE", mapa="STONE", semilla=121,
      lado=t_col_lado("granito", 0.58), tapa=t_col_tapa("granito", 0.58)),
    M("columna_palida", "Columna de caliza", "Limestone Column", None, formas="C", sonido="STONE", mapa="SAND", semilla=122,
      lado=t_col_lado("caliza", 0.62), tapa=t_col_tapa("caliza", 0.62)),
    M("columna_marmol", "Columna de mármol", "Marble Column", None, formas="C", sonido="CALCITE", mapa="QUARTZ", semilla=123,
      lado=t_col_lado("marmol", 0.66), tapa=t_col_tapa("marmol", 0.66)),
    M("columna_oscura", "Columna de basalto", "Basalt Column", None, formas="C", sonido="DEEPSLATE_BRICKS", mapa="COLOR_BLACK",
      semilla=124, lado=t_col_lado("basalto", 0.58), tapa=t_col_tapa("basalto", 0.58)),
    # ---- parte 8c: la madera, los entramados y los tejados
    MADERA("madera_negra", "Madera negra", "Blackwood", "m_negra", "COLOR_BLACK", "DARK_OAK", "DARK_OAK", 201, base=0.58),
    MADERA("madera_roble", "Roble viejo", "Old Oak", "m_roble", "WOOD", "OAK", "OAK", 202),
    MADERA("madera_gris", "Madera gris", "Greywood", "m_gris", "COLOR_GRAY", "SPRUCE", "SPRUCE", 203, nudos=0.6),
    MADERA("madera_ceniza", "Madera de ceniza", "Ashwood", "m_ceniza", "SAND", "BIRCH", "BIRCH", 204, nudos=0.3),
    MADERA("madera_podrida", "Madera podrida", "Rotten Wood", "m_podrida", "COLOR_GREEN", "MANGROVE", "MANGROVE", 205,
           agujeros=0.5, base=0.6),
    MADERA("madera_quemada", "Madera carbonizada", "Charred Wood", "m_quemada", "COLOR_BLACK", "CRIMSON", "CRIMSON", 206,
           cuarteado=1.0, base=0.62, clavos=False, formas="BELVP"),
    MADERA("madera_caoba", "Caoba", "Mahogany", "m_caoba", "COLOR_RED", "JUNGLE", "JUNGLE", 207, base=0.6),
    VIGA("viga_negra", "Viga de madera negra", "Blackwood Beam", "m_negra", "COLOR_BLACK", 211, base=0.58),
    VIGA("viga_roble", "Viga de roble viejo", "Old Oak Beam", "m_roble", "WOOD", 212),
    VIGA("viga_gris", "Viga de madera gris", "Greywood Beam", "m_gris", "COLOR_GRAY", 213),
    VIGA("viga_podrida", "Viga podrida", "Rotten Beam", "m_podrida", "COLOR_GREEN", 214, base=0.6),
    M("entramado", "Entramado", "Timber Frame", t_entramado("marco"), formas="B", sonido="WOOD", mapa="TERRACOTTA_WHITE",
      semilla=221, herramienta="axe", pesos=[4, 4, 1]),
    M("entramado_cruz", "Entramado en aspa", "Crossed Timber Frame", t_entramado("cruz"), formas="B", sonido="WOOD",
      mapa="TERRACOTTA_WHITE", semilla=222, herramienta="axe",
      pesos=[4, 4, 1]),
    M("entramado_diagonal", "Entramado en diagonal", "Diagonal Timber Frame", t_entramado("diagonal"), formas="B",
      sonido="WOOD", mapa="TERRACOTTA_WHITE", semilla=223, herramienta="axe",
      pesos=[4, 4, 1]),
    M("entramado_contra", "Entramado en contradiagonal", "Counter-Diagonal Timber Frame", t_entramado("contra"), formas="B",
      sonido="WOOD", mapa="TERRACOTTA_WHITE", semilla=224, herramienta="axe",
      pesos=[4, 4, 1]),
    M("entramado_poste", "Entramado con poste", "Posted Timber Frame", t_entramado("poste"), formas="B", sonido="WOOD",
      mapa="TERRACOTTA_WHITE", semilla=225, herramienta="axe",
      pesos=[4, 4, 1]),
    M("entramado_travesano", "Entramado con travesaño", "Railed Timber Frame", t_entramado("travesano"), formas="B",
      sonido="WOOD", mapa="TERRACOTTA_WHITE", semilla=226, herramienta="axe",
      pesos=[4, 4, 1]),
    M("enlucido", "Enlucido", "Plaster", t_enlucido, formas="BELM", sonido="STONE", mapa="TERRACOTTA_WHITE", semilla=227,
      pesos=[4, 4, 1]),
    M("tejado_pizarra", "Tejado de pizarra", "Slate Roof", t_pizarra, formas="BEL", sonido="DEEPSLATE_TILES",
      mapa="COLOR_GRAY", semilla=231),
    M("tejado_escamas", "Tejado de escamas", "Scaled Slate Roof", t_escamas, formas="BEL", sonido="DEEPSLATE_TILES",
      mapa="COLOR_BLUE", semilla=232),
    M("tejado_barro", "Tejado de barro", "Clay Tile Roof", t_barro, formas="BEL", sonido="STONE", mapa="TERRACOTTA_RED",
      semilla=233),
    M("tejado_musgo", "Tejado de barro musgoso", "Mossy Clay Tile Roof", t_barro_musgo, formas="BEL", sonido="STONE",
      mapa="COLOR_GREEN", semilla=234),
    M("tejado_tejamanil", "Tejado de tejamanil", "Wooden Shingle Roof", t_tejamanil, formas="BEL", sonido="WOOD",
      mapa="COLOR_GRAY", semilla=235, herramienta="axe"),
    # ---- parte 8d: el terreno
    SUELO("tierra", "Tierra", "Soil", t_suelo(T.tierra, "tierra"), "DIRT", "GRAVEL", 301, etiquetas=("dirt",)),
    SUELO("tierra_seca", "Tierra cuarteada", "Cracked Earth", lambda s, b: RAMPAS["tierra_seca"].pintar(T.tierra_seca(s, borde=b).v, 0.6),
          "DIRT", "GRAVEL", 302, etiquetas=("dirt",), girar=False),
    SUELO("barro", "Barro", "Mud", t_suelo(T.barro, "barro_t"), "COLOR_BROWN", "MUD", 303, etiquetas=("dirt",)),
    SUELO("turba", "Turba", "Peat", t_suelo(T.turba, "turba"), "COLOR_BROWN", "MUD", 304, etiquetas=("dirt",)),
    SUELO("ceniza", "Ceniza", "Ash", t_ceniza, "COLOR_LIGHT_GRAY", "SAND", 305, etiquetas=("sand",)),
    SUELO("grava", "Grava", "Gravel", t_grava, "STONE", "GRAVEL", 306),
    SUELO("arena_palida", "Arena pálida", "Pale Sand", t_arena("arena"), "SAND", "SAND", 307, etiquetas=("sand",), girar=False),
    SUELO("arena_gris", "Arena gris", "Grey Sand", t_arena("arena_gris"), "COLOR_GRAY", "SAND", 308, etiquetas=("sand",),
          girar=False),
    SUELO("arena_negra", "Arena negra", "Black Sand", t_arena("arena_negra"), "COLOR_BLACK", "SAND", 309, etiquetas=("sand",),
          girar=False),
    SUELO("nieve", "Nieve", "Snow", t_suelo(T.nieve, "nieve"), "SNOW", "SNOW", 310, etiquetas=("snow",)),
    SUELO("musgo", "Manto de musgo", "Moss Mat", t_suelo(T.musgo_suelo, "musgo_s"), "COLOR_GREEN", "MOSS", 311,
          herramienta="hoe", etiquetas=("dirt",)),
    M("nieve_capa", "Capa de nieve", "Snow Layer", None, formas="N", sonido="SNOW", mapa="SNOW", semilla=312,
      herramienta="shovel", textura="nieve"),
    M("hielo", "Hielo", "Ice", t_hielo, formas="H", sonido="GLASS", mapa="ICE", semilla=313, dureza=0.5, variantes=2,
      girar=True, etiquetas=("ice",)),
    HIERBA("hierba_palida", "Hierba pálida", "Pale Grass", t_hierba("h_palida", base=0.46), "SAND", 321),
    HIERBA("hierba_verde", "Hierba verde", "Green Grass", t_hierba("h_verde"), "GRASS", 322),
    HIERBA("hierba_marchita", "Hierba marchita", "Withered Grass", t_hierba("h_marchita"), "COLOR_BROWN", 323),
    HIERBA("hierba_pantano", "Hierba de pantano", "Swamp Grass", t_hierba("h_pantano", tierra="turba"), "COLOR_GREEN", 324),
    HIERBA("hierba_nevada", "Hierba nevada", "Snowy Grass", t_hierba("nieve", nevada=True), "SNOW", 325, sonido="SNOW"),
    ROCA("roca_gris", "Roca gris", "Grey Rock", t_roca("roca", base=0.52), "STONE", "STONE", 331),
    ROCA("roca_oscura", "Roca oscura", "Dark Rock", t_roca("roca_oscura", base=0.5, poros=0.4), "COLOR_BLACK", "BASALT", 332,
         dureza=2.0),
    ROCA("roca_caliza", "Roca caliza", "Limestone Rock", t_roca("caliza_n", base=0.58, estratos=0.05), "SAND", "TUFF", 333),
    ROCA("roca_pizarra", "Roca de pizarra", "Slate Rock", t_pizarra_n, "COLOR_GRAY", "DEEPSLATE", 334, dureza=2.0),
    ROCA("roca_arenisca", "Roca arenisca", "Sandstone Rock", t_roca("arenisca_n", base=0.55, estratos=0.06), "COLOR_ORANGE",
         "STONE", 335),
    ROCA("roca_toba", "Toba volcánica", "Volcanic Tuff", t_roca("toba", base=0.5, poros=1.0, grietas=0.2), "COLOR_BROWN",
         "TUFF", 336),
    ROCA("roca_musgosa", "Roca musgosa", "Mossy Rock", t_roca_musgosa, "COLOR_GREEN", "STONE", 337),
    ROCA("pedregal", "Pedregal", "Scree", t_pedregal, "STONE", "STONE", 338),
    PLANTA("hierba_alta_palida", "Hierba alta pálida", "Tall Pale Grass", t_planta(T.hierba_alta, "p_palida"), 341),
    PLANTA("hierba_alta_verde", "Hierba alta verde", "Tall Green Grass", t_planta(T.hierba_alta, "p_verde"), 342),
    PLANTA("hierba_alta_marchita", "Hierba alta marchita", "Tall Withered Grass", t_planta(T.hierba_alta, "p_marchita"), 343),
    PLANTA("helecho", "Helecho", "Fern", t_planta(T.helecho, "p_helecho"), 344),
    PLANTA("matorral_seco", "Matorral seco", "Dry Shrub", t_planta(T.matorral, "p_seco"), 345, mapa="COLOR_BROWN"),
    PLANTA("flores_ceniza", "Flores de ceniza", "Ash Flowers", t_planta(T.flores, "p_palida", "f_blanca", "f_centro"), 346),
    PLANTA("flores_sangre", "Flores de sangre", "Blood Flowers", t_planta(T.flores, "p_marchita", "f_roja", "f_centro"), 347,
           mapa="COLOR_RED"),
    PLANTA("flores_azules", "Flores de escarcha", "Frost Flowers", t_planta(T.flores, "p_verde", "f_azul", "f_centro"), 348,
           mapa="COLOR_BLUE"),
    PLANTA("hongos_rojos", "Hongos rojos", "Red Toadstools", t_planta(T.hongos, "hongo_rojo", "pie_hongo"), 349,
           mapa="COLOR_RED", sonido="FUNGUS"),
    PLANTA("hongos_palidos", "Hongos pálidos", "Pale Toadstools", t_planta(T.hongos, "hongo_palido", "pie_hongo"), 350,
           mapa="SAND", sonido="FUNGUS"),
    PLANTA("juncos", "Juncos", "Reeds", t_planta(T.juncos, "junco", "espiga"), 351),
    # ---- parte 8e: los arboles (cortezas, troncos, ramas, hojas, musgo que cuelga, lianas y hojarasca)
    CORTEZA("corteza_roble", "Corteza de roble", "Oak Bark", "surcos", "c_roble", "COLOR_BROWN", 401, base=0.52),
    TRONCO("tronco_roble", "Tronco de roble", "Oak Log", "corteza_roble", "m_roble", "c_roble", "COLOR_BROWN", 402),
    RAMA("rama_roble", "Rama de roble", "Oak Branch", "corteza_roble", "COLOR_BROWN", 403),
    RAMA("ramita_roble", "Ramita de roble", "Oak Twig", "corteza_roble", "COLOR_BROWN", 406, forma="Q"),
    RAMA("rama_gruesa_roble", "Rama gruesa de roble", "Thick Oak Branch", "corteza_roble", "COLOR_BROWN", 407,
         forma="U"),
    HOJAS("hojas_roble", "Hojas de roble", "Oak Leaves", t_hojas("o_roble"), "PLANT", 404),
    RACIMO("racimo_roble", "Racimo de hojas de roble", "Oak Leaf Cluster", "hojas_roble", "PLANT", 408),
    HOJAS("hojas_otono", "Hojas de roble otoñal", "Autumn Oak Leaves", t_hojas("o_otono"), "COLOR_ORANGE", 405),
    RACIMO("racimo_otono", "Racimo de hojas otoñales", "Autumn Leaf Cluster", "hojas_otono", "COLOR_ORANGE", 409),
    CORTEZA("corteza_ceniza", "Corteza de fresno pálido", "Pale Ash Bark", "lisa", "c_ceniza", "QUARTZ", 411, base=0.62),
    TRONCO("tronco_ceniza", "Tronco de fresno pálido", "Pale Ash Log", "corteza_ceniza", "m_ceniza", "c_ceniza", "QUARTZ", 412),
    RAMA("rama_ceniza", "Rama de fresno pálido", "Pale Ash Branch", "corteza_ceniza", "QUARTZ", 413),
    RAMA("ramita_ceniza", "Ramita de fresno pálido", "Pale Ash Twig", "corteza_ceniza", "QUARTZ", 416, forma="Q"),
    RAMA("rama_gruesa_ceniza", "Rama gruesa de fresno pálido", "Thick Pale Ash Branch", "corteza_ceniza", "QUARTZ", 417,
         forma="U"),
    HOJAS("hojas_ceniza", "Hojas de fresno pálido", "Pale Ash Leaves", t_hojas("o_ceniza"), "SAND", 414),
    RACIMO("racimo_ceniza", "Racimo de hojas de fresno", "Pale Ash Leaf Cluster", "hojas_ceniza", "SAND", 418),
    CORTEZA("corteza_muerto", "Madera muerta", "Deadwood", "seca", "c_muerto", "COLOR_LIGHT_GRAY", 421, base=0.55),
    TRONCO("tronco_muerto", "Tronco muerto", "Dead Log", "corteza_muerto", "m_gris", "c_muerto", "COLOR_LIGHT_GRAY", 422),
    RAMA("rama_muerto", "Rama muerta", "Dead Branch", "corteza_muerto", "COLOR_LIGHT_GRAY", 423),
    RAMA("ramita_muerto", "Ramita muerta", "Dead Twig", "corteza_muerto", "COLOR_LIGHT_GRAY", 426, forma="Q"),
    RAMA("rama_gruesa_muerto", "Rama gruesa muerta", "Thick Dead Branch", "corteza_muerto", "COLOR_LIGHT_GRAY", 427,
         forma="U"),
    CORTEZA("corteza_pantano", "Corteza de ciprés musgoso", "Mossy Cypress Bark", "musgosa", "c_pantano", "COLOR_GREEN", 431,
            base=0.55, musgo=0.42),
    TRONCO("tronco_pantano", "Tronco de ciprés musgoso", "Mossy Cypress Log", "corteza_pantano", "m_podrida", "c_pantano",
           "COLOR_GREEN", 432),
    RAMA("rama_pantano", "Rama de ciprés musgoso", "Mossy Cypress Branch", "corteza_pantano", "COLOR_GREEN", 433),
    RAMA("ramita_pantano", "Ramita de ciprés musgoso", "Mossy Cypress Twig", "corteza_pantano", "COLOR_GREEN", 436,
         forma="Q"),
    RAMA("rama_gruesa_pantano", "Rama gruesa de ciprés musgoso", "Thick Mossy Cypress Branch", "corteza_pantano",
         "COLOR_GREEN", 437, forma="U"),
    HOJAS("hojas_pantano", "Hojas de ciprés musgoso", "Mossy Cypress Leaves", t_hojas("o_pantano"), "COLOR_GREEN", 434),
    RACIMO("racimo_pantano", "Racimo de hojas de ciprés", "Mossy Cypress Leaf Cluster", "hojas_pantano", "COLOR_GREEN",
           438),
    CORTEZA("corteza_sangre", "Corteza de sanguino", "Bloodwood Bark", "surcos", "c_sangre", "COLOR_RED", 441, base=0.55),
    TRONCO("tronco_sangre", "Tronco de sanguino", "Bloodwood Log", "corteza_sangre", "m_caoba", "c_sangre", "COLOR_RED", 442),
    RAMA("rama_sangre", "Rama de sanguino", "Bloodwood Branch", "corteza_sangre", "COLOR_RED", 443),
    RAMA("ramita_sangre", "Ramita de sanguino", "Bloodwood Twig", "corteza_sangre", "COLOR_RED", 446, forma="Q"),
    RAMA("rama_gruesa_sangre", "Rama gruesa de sanguino", "Thick Bloodwood Branch", "corteza_sangre", "COLOR_RED", 447,
         forma="U"),
    HOJAS("hojas_sangre", "Hojas de sanguino", "Bloodwood Leaves", t_hojas("o_sangre"), "COLOR_RED", 444),
    RACIMO("racimo_sangre", "Racimo de hojas de sanguino", "Bloodwood Leaf Cluster", "hojas_sangre", "COLOR_RED", 448),
    CORTEZA("corteza_pino", "Corteza de pino negro", "Black Pine Bark", "placas", "c_pino", "PODZOL", 451, base=0.55),
    TRONCO("tronco_pino", "Tronco de pino negro", "Black Pine Log", "corteza_pino", "m_pino", "c_pino", "PODZOL", 452),
    RAMA("rama_pino", "Rama de pino negro", "Black Pine Branch", "corteza_pino", "PODZOL", 453),
    RAMA("ramita_pino", "Ramita de pino negro", "Black Pine Twig", "corteza_pino", "PODZOL", 456, forma="Q"),
    RAMA("rama_gruesa_pino", "Rama gruesa de pino negro", "Thick Black Pine Branch", "corteza_pino", "PODZOL", 457,
         forma="U"),
    HOJAS("hojas_pino", "Agujas de pino negro", "Black Pine Needles", t_hojas("o_pino", agujas=True, huecos=0.40, cuantas=300),
          "COLOR_GREEN", 454, sonido="GRASS"),
    RACIMO("racimo_pino", "Racimo de agujas de pino", "Black Pine Needle Cluster", "hojas_pino", "COLOR_GREEN", 458,
           sonido="GRASS"),
    HOJAS("hojas_pino_nevado", "Agujas nevadas", "Snowy Pine Needles",
          t_hojas("o_pino", agujas=True, huecos=0.40, cuantas=300, nevada=True), "SNOW", 455, sonido="GRASS"),
    RACIMO("racimo_pino_nevado", "Racimo de agujas nevadas", "Snowy Pine Needle Cluster", "hojas_pino_nevado", "SNOW", 459,
           sonido="GRASS"),
    COLGANTE("musgo_colgante", "Musgo colgante", "Hanging Moss", "colgante", "COLOR_GREEN", 461),
    COLGANTE("barba_gris", "Barba de viejo", "Old Man's Beard", "barba", "COLOR_LIGHT_GRAY", 462),
    LIANA("liana", "Liana", "Liana", t_liana("t_liana", "p_verde"), "PLANT", 463),
    LIANA("liana_seca", "Liana seca", "Dry Liana", t_liana("t_liana_seca", "p_marchita"), "COLOR_BROWN", 464),
    HOJARASCA("hojarasca_roble", "Hojarasca de roble", "Oak Leaf Litter", t_hojarasca("o_otono", "p_marchita", "p_seco"),
              "COLOR_ORANGE", 471),
    HOJARASCA("hojarasca_ceniza", "Hojarasca de fresno", "Pale Ash Leaf Litter", t_hojarasca("o_ceniza", "p_palida"),
              "SAND", 472),
    HOJARASCA("hojarasca_sangre", "Hojarasca de sanguino", "Bloodwood Leaf Litter", t_hojarasca("o_sangre", "p_marchita"),
              "COLOR_RED", 473),
    HOJARASCA("pinocha", "Pinocha", "Pine Needle Litter", t_hojarasca("pinocha", agujas=True), "PODZOL", 474, sonido="GRASS"),
    # ---- parte 8f: el metal y el vidrio
    # (no "hierro_negro": ese id ya es el bloque del marco del portal de la fortaleza, parte 5e-1)
    METAL("planchas_hierro", "Planchas de hierro negro", "Black Iron Plates", t_planchas("hierro_n"), "COLOR_BLACK", 501),
    METAL("hierro_remachado", "Hierro remachado", "Riveted Iron", t_planchas("hierro_n", cols=1, filas=2), "COLOR_BLACK", 502),
    METAL("hierro_oxidado", "Hierro oxidado", "Rusted Iron", t_planchas("hierro_n", base=0.48, capa="oxido"),
          "TERRACOTTA_ORANGE", 503),
    METAL("oro_gastado", "Oro gastado", "Worn Gold", t_planchas("oro", base=0.55, remaches=False, oro=True), "GOLD", 504),
    METAL("oro_labrado", "Oro labrado", "Engraved Gold", t_labrado("oro"), "GOLD", 505, variantes=1),
    METAL("bronce", "Bronce con verdín", "Verdigris Bronze", t_planchas("bronce", capa="verdin_b", cuanto=0.38),
          "TERRACOTTA_CYAN", 506, sonido="COPPER"),
    REJA("barrotes", "Barrotes de hierro negro", "Black Iron Bars", t_reja("hierro_n"), "COLOR_BLACK", 511),
    REJA("reja_forjada", "Reja forjada", "Wrought Grille", t_reja("hierro_n", forjada=True), "COLOR_BLACK", 512),
    REJA("reja_oxidada", "Barrotes oxidados", "Rusted Bars", t_reja("hierro_n", oxido_rampa="oxido"), "TERRACOTTA_ORANGE",
         513),
    CADENA("cadena_hierro", "Cadena de hierro negro", "Black Iron Chain", t_cadena("hierro_n"), "COLOR_BLACK", 521),
    CADENA("cadena_oro", "Cadena dorada", "Gilded Chain", t_cadena("oro"), "GOLD", 522),
    CADENA("cadena_oxidada", "Cadena oxidada", "Rusted Chain", t_cadena("oxido"), "TERRACOTTA_ORANGE", 523),
    VIDRIO("vidrio_viejo", "Vidrio viejo", "Old Glass", t_vidrio((150, 175, 160), 0.38, "viejo", (130, 160, 145, 210)),
           "NONE", 531),
    VIDRIO("vidrio_sucio", "Vidrio sucio", "Grimy Glass", t_vidrio((140, 150, 135), 0.45, "sucio", (95, 98, 85, 230)),
           "NONE", 532),
    VIDRIO("vidrio_emplomado", "Vidrio emplomado", "Leaded Glass", t_vidrio((175, 190, 180), 0.40, "emplomado",
                                                                          (40, 40, 44, 255)), "NONE", 533),
    VIDRIO("vidriera_roja", "Vidriera roja", "Red Stained Glass", t_vidriera("v_rojo", "v_oro", "v_blanco"), "COLOR_RED", 534),
    VIDRIO("vidriera_azul", "Vidriera azul", "Blue Stained Glass", t_vidriera("v_azul", "v_rojo", "v_blanco"), "COLOR_BLUE",
           535),
    VIDRIO("vidriera_ambar", "Vidriera ámbar", "Amber Stained Glass", t_vidriera("v_oro", "v_verde", "v_blanco"),
           "COLOR_ORANGE", 536),
    VIDRIO("vidriera_verde", "Vidriera verde", "Green Stained Glass", t_vidriera("v_verde", "v_oro", "v_blanco"),
           "COLOR_GREEN", 537),
    VIDRIO("vidriera_violeta", "Vidriera violeta", "Violet Stained Glass", t_vidriera("v_violeta", "v_oro", "v_azul"),
           "COLOR_PURPLE", 538),
    # ---- parte 8g: las luces y el fuego
    FUEGO("natural", "Fuego", "Fire", "COLOR_ORANGE", 601),
    FUEGO("almas", "Fuego de almas", "Soul Fire", "COLOR_LIGHT_BLUE", 602),
    FUEGO("veneno", "Fuego de veneno", "Poison Fire", "COLOR_LIGHT_GREEN", 603),
    FUEGO("arcano", "Fuego arcano", "Arcane Fire", "COLOR_MAGENTA", 604),
    FUEGO("sangre", "Fuego de sangre", "Blood Fire", "COLOR_RED", 605),
    FUEGO("sagrado", "Fuego sagrado", "Holy Fire", "GOLD", 606),
    FUEGO("escarcha", "Fuego de escarcha", "Frost Fire", "SNOW", 607),
    BRASERO("natural", "Brasero", "Brazier", "COLOR_ORANGE", 611),
    BRASERO("almas", "Brasero de almas", "Soul Brazier", "COLOR_LIGHT_BLUE", 612),
    BRASERO("veneno", "Brasero de veneno", "Poison Brazier", "COLOR_LIGHT_GREEN", 613),
    BRASERO("arcano", "Brasero arcano", "Arcane Brazier", "COLOR_MAGENTA", 614),
    BRASERO("sangre", "Brasero de sangre", "Blood Brazier", "COLOR_RED", 615),
    BRASERO("sagrado", "Brasero sagrado", "Holy Brazier", "GOLD", 616),
    BRASERO("escarcha", "Brasero de escarcha", "Frost Brazier", "SNOW", 617),
    VELA("vela_blanca", "Velas blancas", "White Candles", "blanca", 621),
    VELA("vela_negra", "Velas negras", "Black Candles", "negra", 622),
    VELA("vela_roja", "Velas rojas", "Red Candles", "roja", 623),
    CANDELABRO("candelabro", "Candelabro de hierro", "Iron Candelabrum", "c", "planchas_hierro", "cadena_hierro", "COLOR_BLACK", 631),
    CANDELABRO("candelabro_oro", "Candelabro dorado", "Gilded Candelabrum", "c", "oro_gastado", "cadena_oro", "GOLD", 632),
    CANDELABRO("aplique", "Aplique de hierro", "Iron Wall Sconce", "p", "planchas_hierro", "cadena_hierro", "COLOR_BLACK", 633),
    CANDELABRO("aplique_oro", "Aplique dorado", "Gilded Wall Sconce", "p", "oro_gastado", "cadena_oro", "GOLD", 634),
    CANDELABRO("arana", "Araña de hierro", "Iron Chandelier", "a", "planchas_hierro", "cadena_hierro", "COLOR_BLACK", 635),
    CANDELABRO("arana_oro", "Araña dorada", "Gilded Chandelier", "a", "oro_gastado", "cadena_oro", "GOLD", 636),
    FAROL("farol", "Farol", "Lantern", "natural", 641),
    FAROL("farol_almas", "Farol de almas", "Soul Lantern", "almas", 642),
    ANTORCHA("antorcha", "Antorcha", "Torch", "natural", 651),
    ANTORCHA("antorcha_almas", "Antorcha de almas", "Soul Torch", "almas", 652),    # ---- parte 8h: los muebles
    MUEBLE("mesa_roble", "Mesa de roble viejo", "Old Oak Table", "m", "roble", 701, mapa="WOOD"),
    MUEBLE("silla_roble", "Silla de roble viejo", "Old Oak Chair", "h", "roble", 702, mapa="WOOD"),
    MUEBLE("banco_roble", "Banco de roble viejo", "Old Oak Bench", "b", "roble", 703, mapa="WOOD"),
    MUEBLE("taburete_roble", "Taburete de roble viejo", "Old Oak Stool", "k", "roble", 704, mapa="WOOD"),
    MUEBLE("alacena_roble", "Alacena de roble viejo", "Old Oak Cupboard", "o", "roble", 705, mapa="WOOD"),
    MUEBLE("estanteria_roble", "Estantería de roble viejo", "Old Oak Bookshelf", "e", "roble", 706, mapa="WOOD"),
    MUEBLE("mesa_negra", "Mesa de madera negra", "Blackwood Table", "m", "negra", 707, mapa="COLOR_BLACK"),
    MUEBLE("silla_negra", "Silla de madera negra", "Blackwood Chair", "h", "negra", 708, mapa="COLOR_BLACK"),
    MUEBLE("banco_negra", "Banco de madera negra", "Blackwood Bench", "b", "negra", 709, mapa="COLOR_BLACK"),
    MUEBLE("taburete_negra", "Taburete de madera negra", "Blackwood Stool", "k", "negra", 710, mapa="COLOR_BLACK"),
    MUEBLE("alacena_negra", "Alacena de madera negra", "Blackwood Cupboard", "o", "negra", 711, mapa="COLOR_BLACK"),
    MUEBLE("estanteria_negra", "Estantería de madera negra", "Blackwood Bookshelf", "e", "negra", 712, mapa="COLOR_BLACK"),
    MUEBLE("mesa_caoba", "Mesa de caoba", "Mahogany Table", "m", "caoba", 713, mapa="COLOR_RED"),
    MUEBLE("silla_caoba", "Silla de caoba", "Mahogany Chair", "h", "caoba", 714, mapa="COLOR_RED"),
    MUEBLE("banco_caoba", "Banco de caoba", "Mahogany Bench", "b", "caoba", 715, mapa="COLOR_RED"),
    MUEBLE("taburete_caoba", "Taburete de caoba", "Mahogany Stool", "k", "caoba", 716, mapa="COLOR_RED"),
    MUEBLE("alacena_caoba", "Alacena de caoba", "Mahogany Cupboard", "o", "caoba", 717, mapa="COLOR_RED"),
    MUEBLE("estanteria_caoba", "Estantería de caoba", "Mahogany Bookshelf", "e", "caoba", 718, mapa="COLOR_RED"),
    MUEBLE("estanteria_vacia", "Estantería medio vacía", "Half-Empty Bookshelf", "e", "roble", 731),
    MUEBLE("estanteria_polvo", "Estantería polvorienta", "Dusty Bookshelf", "e", "gris", 732, mapa="COLOR_GRAY"),
    M("barril", "Barril", "Barrel", None, formas="C", sonido="WOOD", mapa="WOOD", semilla=733, dureza=2.0, herramienta="axe",
      lado=lambda s: Mu.barril_lado(s, RAMPAS["m_roble"], RAMPAS["hierro_n"]),
      tapa=lambda s: Mu.barril_tapa(s, RAMPAS["m_roble"], RAMPAS["hierro_n"])),
    M("barril_viejo", "Barril viejo", "Old Barrel", None, formas="C", sonido="WOOD", mapa="COLOR_GRAY", semilla=734, dureza=2.0,
      herramienta="axe", lado=lambda s: Mu.barril_lado(s, RAMPAS["m_gris"], RAMPAS["oxido"]),
      tapa=lambda s: Mu.barril_tapa(s, RAMPAS["m_gris"], RAMPAS["oxido"])),
    M("caja", "Caja de madera", "Wooden Crate", lambda s, b: Mu.caja(s, RAMPAS["m_roble"], RAMPAS["hierro_n"]), formas="B",
      sonido="WOOD", mapa="WOOD", semilla=735, dureza=2.0, herramienta="axe", variantes=1),
    M("caja_vieja", "Caja vieja", "Old Crate", lambda s, b: Mu.caja(s, RAMPAS["m_gris"], RAMPAS["oxido"]), formas="B",
      sonido="WOOD", mapa="COLOR_GRAY", semilla=736, dureza=2.0, herramienta="axe", variantes=1),
    MUEBLE("jergon", "Jergón de paja", "Straw Pallet", "j", "roble", 737, mapa="SAND"),
    MUEBLE("libros", "Pila de libros", "Pile of Books", "i", "roble", 738, mapa="COLOR_RED"),
    MUEBLE("atril", "Atril de roble viejo", "Old Oak Lectern", "r", "roble", 739),
    # ---- parte 8i: la decoracion
    DECO("estandarte_valdrenn", "Estandarte de Valdrenn", "Valdrenn Banner", "d", 801, mapa="COLOR_RED", sonido="WOOL",
         herramienta="axe", dureza=1.0, diseno="valdrenn"),
    DECO("estandarte_sombra", "Estandarte de la Sombra", "Banner of the Shadow", "d", 802, mapa="COLOR_BLACK", sonido="WOOL",
         herramienta="axe", dureza=1.0, diseno="sombra"),
    DECO("estandarte_almas", "Estandarte de las almas", "Soul Banner", "d", 803, mapa="COLOR_BLUE", sonido="WOOL",
         herramienta="axe", dureza=1.0, diseno="almas"),
    DECO("estandarte_hueso", "Estandarte del hueso", "Bone Banner", "d", 804, mapa="SAND", sonido="WOOL", herramienta="axe",
         dureza=1.0, diseno="hueso"),
    DECO("estandarte_roto", "Estandarte desgarrado", "Tattered Banner", "d", 805, mapa="COLOR_GRAY", sonido="WOOL",
         herramienta="axe", dureza=1.0, diseno="roto"),
    DECO("tapiz_rojo", "Tapiz carmesí", "Crimson Tapestry", "g", 811, mapa="COLOR_RED", sonido="WOOL", herramienta="axe",
         dureza=0.8, diseno="rojo"),
    DECO("tapiz_verde", "Tapiz verde", "Green Tapestry", "g", 812, mapa="COLOR_GREEN", sonido="WOOL", herramienta="axe",
         dureza=0.8, diseno="verde"),
    DECO("tapiz_azul", "Tapiz azul", "Blue Tapestry", "g", 813, mapa="COLOR_BLUE", sonido="WOOL", herramienta="axe",
         dureza=0.8, diseno="azul"),
    DECO("tapiz_negro", "Tapiz negro", "Black Tapestry", "g", 814, mapa="COLOR_BLACK", sonido="WOOL", herramienta="axe",
         dureza=0.8, diseno="negro"),
    M("alfombra_roja", "Alfombra roja", "Red Carpet", None, formas="A", sonido="WOOL", mapa="COLOR_RED", semilla=821, dureza=0.1,
      herramienta="hoe", variantes=1, textura="alfombra_roja"),
    M("alfombra_azul", "Alfombra azul", "Blue Carpet", None, formas="A", sonido="WOOL", mapa="COLOR_BLUE", semilla=822, dureza=0.1,
      herramienta="hoe", variantes=1, textura="alfombra_azul"),
    M("alfombra_raida", "Alfombra raída", "Worn Carpet", None, formas="A", sonido="WOOL", mapa="COLOR_GRAY", semilla=823,
      dureza=0.1, herramienta="hoe", variantes=1, textura="alfombra_raida"),
    DECO("calavera", "Calavera", "Skull", "n", 831, mapa="SAND", sonido="BONE_BLOCK", dureza=1.0),
    DECO("monton_huesos", "Montón de huesos", "Pile of Bones", "q", 832, mapa="SAND", sonido="BONE_BLOCK", dureza=1.0),
    DECO("telarana", "Telaraña", "Cobweb", "u", 833, mapa="WOOL", sonido="WOOL", herramienta="hoe", dureza=4.0),
    DECO("lapida", "Lápida", "Gravestone", "w", 834, dureza=2.0),
    DECO("cruz_piedra", "Cruz de piedra", "Stone Cross", "x", 835, dureza=2.0),
    DECO("ataud", "Ataúd", "Coffin", "y", 836, mapa="COLOR_BLACK", sonido="WOOD", herramienta="axe", dureza=2.0),
    DECO("gargola_piedra", "Gárgola de piedra", "Stone Gargoyle", "z", 837, mapa="COLOR_BLACK", dureza=3.0),
    DECO("busto", "Busto de mármol", "Marble Bust", "S", 838, mapa="QUARTZ", sonido="CALCITE", dureza=2.0),
    DECO("jaula", "Jaula colgante", "Hanging Cage", "F", 839, mapa="COLOR_BLACK", sonido="CHAIN", dureza=3.0),
    # ---- parte 8k: lo vivo y lo que se rompe
    VIVO("raices_vivas", "Raíces vivas", "Living Roots", "1", 851, mapa="COLOR_BROWN", sonido="ROOTS", herramienta="axe"),
    COLGANTE("raices_colgantes", "Raíces colgantes", "Hanging Roots", "raiz_colgante", "COLOR_BROWN", 852),
    VIVO("pared_ojos", "Pared con ojos", "Wall of Eyes", "2", 853, mapa="COLOR_BLACK", sonido="DEEPSLATE_BRICKS", dureza=2.0),
    VIVO("carne", "Carne viva", "Living Flesh", "3", 854, sonido="SLIME_BLOCK", herramienta="hoe", dureza=1.0),
    VIVO("cristal_azul", "Cristal azul", "Blue Crystal Cluster", "4", 855, mapa="COLOR_LIGHT_BLUE", sonido="AMETHYST_CLUSTER",
         cristal="azul"),
    VIVO("cristal_violeta", "Cristal violeta", "Violet Crystal Cluster", "4", 856, mapa="COLOR_PURPLE",
         sonido="AMETHYST_CLUSTER", cristal="violeta"),
    VIVO("cristal_rojo", "Cristal rojo", "Red Crystal Cluster", "4", 857, sonido="AMETHYST_CLUSTER", cristal="rojo"),
    VIVO("cristal_blanco", "Cristal blanco", "White Crystal Cluster", "4", 858, mapa="SNOW", sonido="AMETHYST_CLUSTER",
         cristal="blanco"),
    VIVO("roca_cristal", "Roca con vetas de cristal", "Crystal-Veined Rock", "5", 859, mapa="COLOR_BLACK", sonido="AMETHYST",
         dureza=2.0),
    VIVO("piedra_sangrante", "Piedra sangrante", "Bleeding Stone", "6", 860, sonido="STONE", dureza=1.5),
    VIVO("charco_sangre", "Charco de sangre", "Pool of Blood", "7", 861, sonido="SLIME_BLOCK", herramienta="hoe", dureza=0.1),
    VIVO("jarron", "Jarrón", "Clay Pot", "8", 862, mapa="TERRACOTTA_ORANGE", sonido="DECORATED_POT", dureza=0.5),
    VIVO("jarron_grande", "Ánfora", "Amphora", "8", 863, mapa="TERRACOTTA_ORANGE", sonido="DECORATED_POT", dureza=0.5),
    VIVO("urna_huesos", "Urna de huesos", "Bone Urn", "8", 864, mapa="SAND", sonido="DECORATED_POT", dureza=0.5),
    # ---- parte 8l: lo que faltaba
    OBRA("arcon_roble", "Arcón de roble", "Oak Chest", "#", 871, mapa="WOOD", sonido="WOOD", herramienta="axe", dureza=2.5),
    OBRA("arcon_hierro", "Arcón de hierro", "Iron Chest", "#", 872, mapa="METAL", sonido="METAL", dureza=4.0),
    OBRA("arcon_oro", "Arcón del tesoro", "Treasure Chest", "#", 873, mapa="GOLD", sonido="WOOD", herramienta="axe", dureza=3.0),
    OBRA("escalera_mano_roble", "Escalera de mano de roble", "Oak Ladder", "!", 874, mapa="WOOD", sonido="LADDER",
         herramienta="axe", dureza=0.4),
    OBRA("escalera_mano_hierro", "Escalera de mano de hierro", "Iron Ladder", "!", 875, mapa="METAL", sonido="METAL", dureza=1.0),
    OBRA("escalera_cuerda", "Escalera de cuerda", "Rope Ladder", "!", 876, mapa="WOOD", sonido="WOOL", herramienta="axe",
         dureza=0.4),
    OBRA("puerta_reja", "Reja de hierro", "Iron Gate", "+", 877, mapa="METAL", sonido="METAL", dureza=4.0),
    OBRA("porton_hierro", "Portón de hierro", "Iron Portal", "+", 878, mapa="METAL", sonido="METAL", dureza=5.0),
    OBRA("estatua_caballero", "Estatua de caballero", "Knight Statue", "&", 879, mapa="SAND", dureza=3.0),
    OBRA("estatua_orante", "Estatua orante", "Praying Statue", "&", 880, mapa="QUARTZ", dureza=3.0),
    OBRA("estatua_doliente", "Estatua doliente", "Mourning Statue", "&", 881, mapa="COLOR_BLACK", dureza=3.0),
    # ---- parte 8m: el terreno de cada region de las Tierras Veladas
    # hierbas (bloque y losa): el altiplano dorado, el paramo carmesi, la penumbra de Vael, el brezal, la tundra y la costa
    HIERBA("hierba_dorada", "Hierba dorada", "Golden Grass", t_hierba("h_dorada", base=0.46), "COLOR_YELLOW", 1301),
    HIERBA("hierba_roja", "Hierba carmesí", "Crimson Grass", t_hierba("h_roja", tierra="tierra_roja"), "COLOR_RED", 1302,
           abajo="tierra_roja"),
    HIERBA("hierba_penumbra", "Hierba de penumbra", "Twilight Grass", t_hierba("h_penumbra", tierra="tierra_umbria"),
           "COLOR_PURPLE", 1303, abajo="tierra_umbria"),
    HIERBA("hierba_brezal", "Hierba de brezal", "Heath Grass", t_hierba("h_brezal", motas=("f_brezo", 70)), "COLOR_BROWN",
           1304),
    HIERBA("hierba_tundra", "Hierba de la tundra", "Tundra Grass", t_hierba("h_tundra", tierra="tierra_helada",
                                                                            motas=("liquen_bl", 50)),
           "COLOR_LIGHT_GRAY", 1305, abajo="tierra_helada"),
    HIERBA("hierba_salina", "Hierba salina", "Salt Grass", t_hierba("h_salina", tierra="arena_blanca"), "COLOR_CYAN", 1306,
           abajo="arena_blanca"),
    # suelos (bloque y losa)
    SUELO("tierra_roja", "Tierra roja", "Red Earth", t_suelo(T.tierra, "tierra_roja"), "COLOR_RED", "GRAVEL", 1311,
          etiquetas=("dirt",)),
    SUELO("arcilla_ocre", "Arcilla ocre", "Ochre Clay", t_arcilla, "TERRACOTTA_ORANGE", "GRAVEL", 1312, etiquetas=("dirt",)),
    SUELO("arena_blanca", "Arena blanca", "White Sand", t_arena_blanca, "QUARTZ", "SAND", 1313, etiquetas=("sand",),
          girar=False),
    SUELO("arena_roja", "Arena roja", "Red Sand", t_arena("arena_roja"), "COLOR_ORANGE", "SAND", 1314, etiquetas=("sand",),
          girar=False),
    SUELO("lodo", "Lodo", "Bog Mud", t_lodo, "COLOR_BLACK", "MUD", 1315, etiquetas=("dirt",)),
    SUELO("ceniza_volcanica", "Ceniza volcánica", "Volcanic Ash", t_ceniza_volcanica, "COLOR_BLACK", "SAND", 1316,
          etiquetas=("sand",)),
    SUELO("neviza", "Nieve dura", "Wind-Packed Snow", t_neviza, "SNOW", "SNOW", 1317, etiquetas=("snow",), girar=False),
    SUELO("tierra_helada", "Tierra helada", "Frozen Earth", t_tierra_helada, "COLOR_LIGHT_GRAY", "GRAVEL", 1318,
          etiquetas=("dirt",)),
    SUELO("tierra_umbria", "Tierra umbría", "Umbral Earth", t_tierra_umbria, "COLOR_BLACK", "GRAVEL", 1319,
          etiquetas=("dirt",)),
    M("ceniza_capa", "Capa de ceniza", "Ash Layer", None, formas="N", sonido="SAND", mapa="COLOR_LIGHT_GRAY", semilla=1320,
      herramienta="shovel", textura="ceniza"),
    # rocas (bloque, escalera, losa y muro)
    ROCA("roca_marina", "Roca marina", "Sea Rock", t_roca_marina, "COLOR_LIGHT_GRAY", "STONE", 1331),
    ROCA("estrato_rojo", "Estrato rojo", "Red Stratum", t_estratos("estrato_rojo"), "TERRACOTTA_RED", "STONE", 1332),
    ROCA("estrato_ocre", "Estrato ocre", "Ochre Stratum", t_estratos("estrato_ocre"), "TERRACOTTA_ORANGE", "STONE", 1333),
    ROCA("estrato_crema", "Estrato crema", "Cream Stratum", t_estratos("estrato_crema", base=0.6), "TERRACOTTA_WHITE",
         "STONE", 1334),
    ROCA("escoria", "Escoria volcánica", "Volcanic Scoria", t_escoria, "COLOR_BLACK", "BASALT", 1335),
    ROCA("obsidiana", "Obsidiana", "Obsidian", t_obsidiana, "COLOR_BLACK", "STONE", 1336, dureza=3.0),
    ROCA("roca_ferrosa", "Roca ferrosa", "Ferrous Rock", t_ferrosa, "COLOR_GRAY", "STONE", 1337, dureza=2.0),
    ROCA("roca_helada", "Roca helada", "Frozen Rock", t_helada, "ICE", "STONE", 1338),
    ROCA("roca_blanca", "Roca blanca", "White Rock", t_roca_blanca, "QUARTZ", "CALCITE", 1339),
    ROCA("roca_carmesi", "Roca carmesí", "Crimson Rock", t_carmesi, "COLOR_RED", "STONE", 1340),
    ROCA("roca_umbria", "Roca umbría", "Umbral Rock", t_umbria, "COLOR_BLACK", "DEEPSLATE", 1341, dureza=2.0),
    ROCA("roca_liquen", "Roca con líquenes", "Lichen Rock", t_roca_liquen, "COLOR_LIGHT_GRAY", "STONE", 1342),
    ROCA("hielo_glaciar", "Hielo de glaciar", "Glacier Ice", t_glaciar, "ICE", "GLASS", 1343, dureza=1.0),
    VIVO("roca_lava", "Lava enfriada", "Cooling Lava", "5", 1344, mapa="COLOR_BLACK", sonido="BASALT", dureza=2.0,
         base_tex="lava_costra", vetas_tex="vetas_lava", luz=9),
    # menas (dentro de su roca: casan con ella)
    M("veta_hierro", "Veta de hierro", "Iron Vein", t_mena("roca_ferrosa", "hierro"), formas="B", sonido="STONE",
      mapa="COLOR_GRAY", semilla=1345, dureza=3.0),
    M("veta_oro", "Veta de oro", "Gold Vein", t_mena("roca_gris", "oro"), formas="B", sonido="STONE", mapa="GOLD",
      semilla=1346, dureza=3.0),
    M("veta_carbon", "Veta de carbón", "Coal Vein", t_mena("roca_gris", "carbon"), formas="B", sonido="STONE",
      mapa="COLOR_BLACK", semilla=1347, dureza=3.0),
    # plantas
    PLANTA("hierba_alta_dorada", "Hierba alta dorada", "Tall Golden Grass", t_planta(T.hierba_alta, "p_dorada"), 1351,
           mapa="COLOR_YELLOW"),
    PLANTA("hierba_alta_roja", "Hierba alta carmesí", "Tall Crimson Grass", t_planta(T.hierba_alta, "p_roja"), 1352,
           mapa="COLOR_RED"),
    PLANTA("hierba_alta_penumbra", "Hierba alta de penumbra", "Tall Twilight Grass", t_planta(T.hierba_alta, "p_penumbra"),
           1353, mapa="COLOR_PURPLE"),
    PLANTA("hierba_costa", "Hierba de la costa", "Shore Grass",
           lambda s, b: T.hierba_alta(s, RAMPAS["p_costa"], briznas=44, alto=(16, 50)), 1354, mapa="COLOR_CYAN"),
    PLANTA("brezo", "Brezo", "Heather", t_planta(Rg.brezo, "p_seco", "p_brezo", "f_brezo"), 1355, mapa="COLOR_PURPLE"),
    PLANTA("aulaga", "Aulaga", "Gorse", t_matorral_flor("p_aulaga", "f_aulaga", cuantas=55), 1356, mapa="COLOR_YELLOW"),
    PLANTA("espino", "Espino en flor", "Flowering Hawthorn", t_matorral_flor("p_espino", "f_blanca", "f_centro", cuantas=36),
           1357, mapa="SNOW"),
    PLANTA("arbusto_tundra", "Arbusto de la tundra", "Tundra Shrub", t_matorral_flor("p_seco", "p_tundra", cuantas=70,
                                                                                     alto=0.95), 1358, mapa="COLOR_RED"),
    PLANTA("trebol", "Trébol", "Clover", t_planta(Rg.trebol, "trebol", "f_blanca"), 1359),
    PLANTA("flores_prado", "Flores de prado", "Meadow Flowers",
           lambda s, b: Rg.prado(s, RAMPAS["p_verde"], [RAMPAS["f_blanca"], RAMPAS["f_aulaga"], RAMPAS["f_azul"]],
                                 RAMPAS["f_centro"]), 1360),
    PLANTA("flores_oro", "Flores doradas", "Golden Flowers", t_planta(T.flores, "p_dorada", "f_oro", "f_centro"), 1361,
           mapa="GOLD"),
    PLANTA("flores_luna", "Flores de luna", "Moon Flowers", t_planta(T.flores, "p_penumbra", "f_luna", "f_luna_c"), 1362,
           mapa="COLOR_LIGHT_BLUE", luz=5, brilla=True),
    PLANTA("espigas", "Espigas silvestres", "Wild Grain", t_planta(Rg.espigas, "p_dorada", "espiga_trigo"), 1363,
           mapa="COLOR_YELLOW"),
    PLANTA("cardo", "Cardo", "Thistle", t_planta(Rg.cardo, "p_cardo", "f_cardo"), 1364, mapa="COLOR_PURPLE"),
    PLANTA("eneas", "Eneas", "Cattails", t_planta(Rg.eneas, "junco", "enea"), 1365),
    PLANTA("helecho_penumbra", "Helecho de penumbra", "Twilight Fern", t_planta(T.helecho, "p_penumbra"), 1366,
           mapa="COLOR_PURPLE"),
    PLANTA("hongos_luz", "Hongos luminosos", "Glowing Mushrooms", t_planta(T.hongos, "hongo_luz", "pie_luz"), 1367,
           mapa="COLOR_CYAN", sonido="FUNGUS", luz=7, brilla=True),
    PLANTA("hongos_carmesi", "Hongos carmesí", "Crimson Toadstools", t_planta(T.hongos, "hongo_carmesi", "pie_hongo"), 1368,
           mapa="COLOR_RED", sonido="FUNGUS"),
    PLANTA("hongos_cienaga", "Hongos de ciénaga", "Bog Mushrooms", t_planta(T.hongos, "hongo_cienaga", "pie_cienaga"), 1369,
           mapa="COLOR_BROWN", sonido="FUNGUS"),
    # lo que flota en el agua
    AGUA("nenufares", "Nenúfares", "Water Lilies", lambda s, b: Rg.nenufares(s, RAMPAS["nenufar"]), 1371),
    AGUA("nenufares_flor", "Nenúfares en flor", "Flowering Water Lilies",
         lambda s, b: Rg.nenufares(s, RAMPAS["nenufar"], RAMPAS["f_nenufar"], RAMPAS["f_centro"]), 1372),
    AGUA("lenteja_agua", "Lenteja de agua", "Duckweed", lambda s, b: Rg.lenteja(s, RAMPAS["lenteja"]), 1373),
    # lo que cuelga
    M("carambanos", "Carámbanos", "Icicles", t_conos("hielo"), formas="G", sonido="GLASS", mapa="ICE", semilla=1381,
      dureza=0.0, variantes=1),
    M("estalactitas", "Estalactitas", "Stalactites", t_conos("espeleotema", anillos=True), formas="G",
      sonido="POINTED_DRIPSTONE", mapa="TERRACOTTA_BROWN", semilla=1382, dureza=0.0, variantes=1),
    M("raices_luz", "Raíces luminosas", "Glowing Roots", t_colgante("raiz_luz"), formas="G", sonido="HANGING_ROOTS",
      mapa="COLOR_CYAN", semilla=1383, dureza=0.0, herramienta="hoe", variantes=1, luz=6, brilla=True),
    # cristales
    VIVO("cristal_ambar", "Cristal ámbar", "Amber Crystal Cluster", "4", 1391, mapa="COLOR_ORANGE",
         sonido="AMETHYST_CLUSTER", cristal="ambar"),
    VIVO("cristal_verde", "Cristal verde", "Green Crystal Cluster", "4", 1392, mapa="COLOR_LIGHT_GREEN",
         sonido="AMETHYST_CLUSTER", cristal="verde"),
    # ---- parte 8n: los arboles nuevos (las piezas: corteza, tronco, ramas, hojas, racimos, hojarasca, lo que cuelga, madera)
    # el sauce (Riberas de Sauceluto): hojas estrechas y las ramas que lloran sobre el agua
    CORTEZA("corteza_sauce", "Corteza de sauce", "Willow Bark", "surcos", "c_sauce", "COLOR_BROWN", 1401, base=0.5),
    TRONCO("tronco_sauce", "Tronco de sauce", "Willow Log", "corteza_sauce", "m_sauce", "c_sauce", "COLOR_BROWN", 1402),
    RAMA("rama_sauce", "Rama de sauce", "Willow Branch", "corteza_sauce", "COLOR_BROWN", 1403),
    RAMA("ramita_sauce", "Ramita de sauce", "Willow Twig", "corteza_sauce", "COLOR_BROWN", 1404, forma="Q"),
    RAMA("rama_gruesa_sauce", "Rama gruesa de sauce", "Thick Willow Branch", "corteza_sauce", "COLOR_BROWN", 1405, forma="U"),
    HOJAS("hojas_sauce", "Hojas de sauce", "Willow Leaves", t_hojas("o_sauce", tam=(4.5, 7.0), ancho=(0.7, 1.1), cuantas=720,
                                                                    huecos=0.40), "COLOR_LIGHT_GREEN", 1406),
    RACIMO("racimo_sauce", "Racimo de hojas de sauce", "Willow Leaf Cluster", "hojas_sauce", "COLOR_LIGHT_GREEN", 1407),
    M("lloros_sauce", "Ramas lloronas de sauce", "Weeping Willow Strands", t_lloron("c_sauce", "o_sauce"), formas="G",
      sonido="VINE", mapa="COLOR_LIGHT_GREEN", semilla=1408, dureza=0.0, herramienta="hoe", variantes=1),
    HOJARASCA("hojarasca_sauce", "Hojarasca de sauce", "Willow Leaf Litter", t_hojarasca("o_sauce", "p_marchita"),
              "COLOR_LIGHT_GREEN", 1409),
    MADERA("madera_sauce", "Madera de sauce", "Willowwood", "m_sauce", "COLOR_LIGHT_GRAY", "MANGROVE", "MANGROVE", 1410),
    # el alamo dorado (Altiplano de Orvanne): corteza blanca con ojos negros y hoja redonda de oro
    CORTEZA("corteza_alamo", "Corteza de álamo dorado", "Golden Poplar Bark", "lisa", "c_alamo", "QUARTZ", 1411, base=0.62),
    TRONCO("tronco_alamo", "Tronco de álamo dorado", "Golden Poplar Log", "corteza_alamo", "m_alamo", "c_alamo", "QUARTZ", 1412),
    RAMA("rama_alamo", "Rama de álamo dorado", "Golden Poplar Branch", "corteza_alamo", "QUARTZ", 1413),
    RAMA("ramita_alamo", "Ramita de álamo dorado", "Golden Poplar Twig", "corteza_alamo", "QUARTZ", 1414, forma="Q"),
    RAMA("rama_gruesa_alamo", "Rama gruesa de álamo dorado", "Thick Golden Poplar Branch", "corteza_alamo", "QUARTZ", 1415,
         forma="U"),
    HOJAS("hojas_alamo", "Hojas de álamo dorado", "Golden Poplar Leaves", t_hojas("o_alamo", tam=(2.4, 3.4), ancho=(2.0, 2.8)),
          "GOLD", 1416),
    RACIMO("racimo_alamo", "Racimo de hojas doradas", "Golden Leaf Cluster", "hojas_alamo", "GOLD", 1417),
    HOJARASCA("hojarasca_alamo", "Hojarasca dorada", "Golden Leaf Litter", t_hojarasca("o_alamo", "o_otono"), "GOLD", 1418),
    MADERA("madera_alamo", "Madera de álamo", "Poplar Wood", "m_alamo", "SAND", "BIRCH", "BIRCH", 1419, base=0.58, nudos=0.4),
    # el arbol de penumbra (Penumbra de Vael): corteza de placas negras con venas violetas y hojas de anochecer con chispas
    CORTEZA("corteza_penumbra", "Corteza de penumbra", "Twilight Bark", "placas", "c_penumbra", "COLOR_PURPLE", 1421,
            base=0.5, vena="vena_penumbra"),
    TRONCO("tronco_penumbra", "Tronco de penumbra", "Twilight Log", "corteza_penumbra", "m_penumbra", "c_penumbra",
           "COLOR_PURPLE", 1422),
    RAMA("rama_penumbra", "Rama de penumbra", "Twilight Branch", "corteza_penumbra", "COLOR_PURPLE", 1423),
    RAMA("ramita_penumbra", "Ramita de penumbra", "Twilight Twig", "corteza_penumbra", "COLOR_PURPLE", 1424, forma="Q"),
    RAMA("rama_gruesa_penumbra", "Rama gruesa de penumbra", "Thick Twilight Branch", "corteza_penumbra", "COLOR_PURPLE", 1425,
         forma="U"),
    HOJAS("hojas_penumbra", "Hojas de penumbra", "Twilight Leaves", t_hojas("o_penumbra", chispas=("f_luna", 60)),
          "COLOR_PURPLE", 1426),
    RACIMO("racimo_penumbra", "Racimo de hojas de penumbra", "Twilight Leaf Cluster", "hojas_penumbra", "COLOR_PURPLE", 1427),
    HOJARASCA("hojarasca_penumbra", "Hojarasca de penumbra", "Twilight Leaf Litter", t_hojarasca("o_penumbra", "p_penumbra"),
              "COLOR_PURPLE", 1428),
    MADERA("madera_penumbra", "Madera de penumbra", "Twilight Wood", "m_penumbra", "COLOR_PURPLE", "WARPED", "WARPED", 1429),
    # el arbol petrificado (Bosque de Lithar): todo de piedra, sin hojas
    CORTEZA("corteza_petrificado", "Corteza petrificada", "Petrified Bark", "surcos", "c_petrificado", "COLOR_LIGHT_GRAY",
            1431, base=0.55, chispas=26, sonido="STONE", herramienta="pickaxe", dureza=2.5),
    TRONCO("tronco_petrificado", "Tronco petrificado", "Petrified Log", "corteza_petrificado", None, None, "COLOR_LIGHT_GRAY",
           1432, tapa=t_testa_petrificada, sonido="STONE", herramienta="pickaxe", dureza=2.5),
    RAMA("rama_petrificado", "Rama petrificada", "Petrified Branch", "corteza_petrificado", "COLOR_LIGHT_GRAY", 1433,
         sonido="STONE", herramienta="pickaxe"),
    RAMA("ramita_petrificado", "Ramita petrificada", "Petrified Twig", "corteza_petrificado", "COLOR_LIGHT_GRAY", 1434,
         forma="Q", sonido="STONE", herramienta="pickaxe"),
    RAMA("rama_gruesa_petrificado", "Rama gruesa petrificada", "Thick Petrified Branch", "corteza_petrificado",
         "COLOR_LIGHT_GRAY", 1435, forma="U", sonido="STONE", herramienta="pickaxe"),
    M("madera_petrificada", "Madera petrificada pulida", "Polished Petrified Wood", t_agata, formas="BELM", sonido="STONE",
      mapa="TERRACOTTA_ORANGE", semilla=1436, dureza=2.0),
    # el arbol aureo (Corazon Aureo): corteza clara con venas de oro y hojas de oro que dan luz
    CORTEZA("corteza_aureo", "Corteza áurea", "Aureate Bark", "surcos", "c_aureo", "GOLD", 1441, base=0.55,
            vena="vena_aurea"),
    TRONCO("tronco_aureo", "Tronco áureo", "Aureate Log", "corteza_aureo", "m_aureo", "c_aureo", "GOLD", 1442),
    RAMA("rama_aureo", "Rama áurea", "Aureate Branch", "corteza_aureo", "GOLD", 1443),
    RAMA("ramita_aureo", "Ramita áurea", "Aureate Twig", "corteza_aureo", "GOLD", 1444, forma="Q"),
    RAMA("rama_gruesa_aureo", "Rama gruesa áurea", "Thick Aureate Branch", "corteza_aureo", "GOLD", 1445, forma="U"),
    HOJAS("hojas_aureo", "Hojas áureas", "Aureate Leaves", t_hojas("o_aureo", tam=(2.8, 4.2), chispas=("vena_aurea", 50)),
          "GOLD", 1446, luz=6),
    RACIMO("racimo_aureo", "Racimo de hojas áureas", "Aureate Leaf Cluster", "hojas_aureo", "GOLD", 1447, luz=6),
    HOJARASCA("hojarasca_aureo", "Hojarasca áurea", "Aureate Leaf Litter", t_hojarasca("o_aureo", "o_alamo"), "GOLD", 1448),
    # el roble anciano (Bosque de Hondaraiz): corteza honda con musgo y hojas grandes y oscuras
    CORTEZA("corteza_anciano", "Corteza de roble anciano", "Ancient Oak Bark", "musgosa", "c_anciano", "COLOR_BROWN", 1451,
            base=0.5, musgo=0.3),
    TRONCO("tronco_anciano", "Tronco de roble anciano", "Ancient Oak Log", "corteza_anciano", "m_roble", "c_anciano",
           "COLOR_BROWN", 1452),
    RAMA("rama_anciano", "Rama de roble anciano", "Ancient Oak Branch", "corteza_anciano", "COLOR_BROWN", 1453),
    RAMA("ramita_anciano", "Ramita de roble anciano", "Ancient Oak Twig", "corteza_anciano", "COLOR_BROWN", 1454, forma="Q"),
    RAMA("rama_gruesa_anciano", "Rama gruesa de roble anciano", "Thick Ancient Oak Branch", "corteza_anciano", "COLOR_BROWN",
         1455, forma="U"),
    HOJAS("hojas_anciano", "Hojas de roble anciano", "Ancient Oak Leaves", t_hojas("o_anciano", tam=(4.0, 6.0),
                                                                                   ancho=(2.2, 3.0), cuantas=460),
          "COLOR_GREEN", 1456),
    RACIMO("racimo_anciano", "Racimo de hojas de roble anciano", "Ancient Oak Leaf Cluster", "hojas_anciano", "COLOR_GREEN",
           1457),
    # las setas gigantes (Simas de Umbria): el sombrero con motas que relucen, el pie y las laminas
    VIVO("sombrero_seta", "Sombrero de seta gigante", "Giant Mushroom Cap", "5", 1461, mapa="COLOR_CYAN", sonido="SHROOMLIGHT",
         herramienta="axe", dureza=0.8, base_tex="seta_sombrero", vetas_tex="seta_motas", luz=10),
    M("pie_seta", "Pie de seta gigante", "Giant Mushroom Stem", None, formas="C", sonido="STEM", mapa="SNOW", semilla=1462,
      dureza=0.8, herramienta="axe", lado=lambda s: RAMPAS["pie_seta"].pintar(Es.seta_pie_lado(s).v, 0.6),
      tapa=lambda s: RAMPAS["pie_seta"].pintar(Es.seta_pie_tapa(s).v, 0.6)),
    VIVO("laminas_seta", "Láminas de seta gigante", "Giant Mushroom Gills", "5", 1463, mapa="COLOR_CYAN", sonido="WART_BLOCK",
         herramienta="axe", dureza=0.8, base_tex="seta_laminas", vetas_tex="seta_laminas_luz", luz=6),
    # ---- parte 8o: la construccion y la decoracion
    # piedras de construccion (los sillares nuevos, con arco y cornisa: PIEDRAS_ARCO)
    M("sillar_aureo", "Sillar áureo", "Aureate Ashlar", t_sillar_de("marmol", "oro", anchos=(22, 40), base=0.66, granos=0.01,
                                                                       grietas=0.1), sonido="CALCITE", mapa="QUARTZ", semilla=1601),
    M("sillar_serpentina", "Sillar de serpentina", "Serpentine Ashlar", t_sillar_verde, sonido="STONE", mapa="COLOR_GREEN",
      semilla=1602),
    M("sillar_carmesi", "Sillar carmesí", "Crimson Ashlar", t_sillar_de("carmesi", anchos=(18, 36), base=0.55, granos=0.03,
                                                                         grietas=0.3), sonido="STONE", mapa="COLOR_RED",
      semilla=1603),
    M("sillar_obsidiana", "Sillar de obsidiana", "Obsidian Ashlar", t_sillar_de("obsidiana", "escoria_roja", anchos=(18, 34),
                                                                                base=0.45, granos=0.0, grietas=0.15,
                                                                                desconchones=0.3),
      sonido="STONE", mapa="COLOR_BLACK", semilla=1604, dureza=3.0),
    M("sillar_blanco", "Sillar de roca blanca", "White Rock Ashlar", t_sillar_de("blanca", "cal", anchos=(20, 42), base=0.6,
                                                                                 granos=0.02),
      sonido="CALCITE", mapa="QUARTZ", semilla=1605),
    M("sillar_umbrio", "Sillar umbrío", "Umbral Ashlar", t_sillar_de("umbria", "junta_oscura", anchos=(16, 30), base=0.52,
                                                                     granos=0.03, grietas=0.35),
      sonido="DEEPSLATE_BRICKS", mapa="COLOR_BLACK", semilla=1606, dureza=2.0),
    M("adobe", "Adobe", "Adobe", t_adobe, sonido="MUD_BRICKS", mapa="TERRACOTTA_ORANGE", semilla=1607),
    M("ladrillo_cocido", "Ladrillo cocido", "Fired Brick",
      lambda s, b: con_junta(P.ladrillos(s, base=0.62, quemados=0.04, borde=b), "ladrillo", "cal"), sonido="MUD_BRICKS",
      mapa="COLOR_RED", semilla=1608),
    M("piedra_rio", "Piedra de río", "River Stone",
      lambda s, b: con_junta(P.cantos(s, cuantos=16, junta=2.0, redondez=6.0, base=0.55, borde=b), "canto", "cal"),
      sonido="STONE", mapa="STONE", semilla=1609),
    M("losas_pizarra", "Losas de pizarra", "Slate Flagstones", lambda s, b: con_junta(P.losas(s, base=0.5, borde=b), "pizarra"),
      sonido="DEEPSLATE_TILES", mapa="COLOR_GRAY", semilla=1610),
    M("mosaico_rojo", "Mosaico rojo", "Red Mosaic", t_mosaico("barro_cocido", "v_blanco", "t_negro"), formas="BL",
      sonido="STONE", mapa="TERRACOTTA_RED", semilla=1611, variantes=1),
    M("mosaico_azul", "Mosaico azul", "Blue Mosaic", t_mosaico("v_azul", "oro", "v_blanco"), formas="BL", sonido="STONE",
      mapa="COLOR_BLUE", semilla=1612, variantes=1),
    M("suelo_ajedrez", "Suelo ajedrezado", "Checkered Floor", t_ajedrez, formas="BL", sonido="CALCITE", mapa="QUARTZ",
      semilla=1613, variantes=1),
    M("osario", "Osario", "Ossuary Wall", t_osario, formas="B", sonido="BONE_BLOCK", mapa="SAND", semilla=1614),
    # tejados
    M("tejado_cobre", "Tejado de cobre", "Copper Roof", t_tejado_cobre, formas="BEL", sonido="COPPER", mapa="TERRACOTTA_CYAN",
      semilla=1621),
    M("tejado_paja", "Tejado de paja", "Thatched Roof", t_tejado_paja, formas="BEL", sonido="GRASS", mapa="COLOR_YELLOW",
      semilla=1622, herramienta="hoe", dureza=0.5),
    M("tejado_oro", "Tejado dorado", "Gilded Roof", t_tejado_oro, formas="BEL", sonido="METAL", mapa="GOLD", semilla=1623),
    # la lena, el fardo, la piedra runica, la piel, las alfombras, el tapiz y las cortinas
    M("lena", "Leña apilada", "Stacked Firewood", None, formas="C", sonido="WOOD", mapa="WOOD", semilla=1631, dureza=2.0,
      herramienta="axe", lado=lambda s: Ad.lena_lado(s, RAMPAS["c_roble"]),
      tapa=lambda s: Ad.lena_tapa(s, RAMPAS["m_roble"], RAMPAS["c_roble"])),
    M("fardo_paja", "Fardo de paja", "Straw Bale", None, formas="C", sonido="GRASS", mapa="COLOR_YELLOW", semilla=1632,
      dureza=0.5, herramienta="hoe", lado=lambda s: RAMPAS["paja_t"].pintar(Ad.fardo_lado(s), 0.5),
      tapa=lambda s: RAMPAS["paja_t"].pintar(Ad.fardo_tapa(s), 0.5)),
    VIVO("piedra_runica", "Piedra rúnica", "Runestone", "5", 1633, mapa="COLOR_GRAY", sonido="STONE", dureza=3.0,
         base_tex="runica_base", vetas_tex="runas", luz=5),
    M("piel_oso", "Piel de oso", "Bear Pelt Rug", lambda s, b: RAMPAS["pelaje"].pintar(Ad.pelaje(s), 0.5), formas="A",
      sonido="WOOL", mapa="COLOR_BROWN", semilla=1634, dureza=0.1, herramienta="hoe", variantes=1),
    M("alfombra_verde", "Alfombra verde", "Green Carpet", None, formas="A", sonido="WOOL", mapa="COLOR_GREEN", semilla=1635,
      dureza=0.1, herramienta="hoe", variantes=1, textura="alfombra_verde"),
    M("alfombra_dorada", "Alfombra dorada", "Golden Carpet", None, formas="A", sonido="WOOL", mapa="GOLD", semilla=1636,
      dureza=0.1, herramienta="hoe", variantes=1, textura="alfombra_dorada"),
    DECO("tapiz_dorado", "Tapiz dorado", "Golden Tapestry", "g", 1637, mapa="GOLD", sonido="WOOL", herramienta="axe", dureza=0.8,
         diseno="dorado"),
    DECO("cortina_roja", "Cortina roja", "Red Curtain", "g", 1638, mapa="COLOR_RED", sonido="WOOL", herramienta="axe",
         dureza=0.8, diseno="cortina_roja"),
    DECO("cortina_verde", "Cortina verde", "Green Curtain", "g", 1639, mapa="COLOR_GREEN", sonido="WOOL", herramienta="axe",
         dureza=0.8, diseno="cortina_verde"),
    # los adornos con modelo propio (forma %: adornos.modelos)
    ADORNO("trono_piedra", "Trono de piedra", "Stone Throne", 1641, mapa="COLOR_BLACK", sonido="STONE", herramienta="pickaxe",
           dureza=3.0),
    ADORNO("trono_oro", "Trono dorado", "Gilded Throne", 1642, mapa="GOLD", sonido="METAL", herramienta="pickaxe", dureza=3.0),
    ADORNO("altar_piedra", "Altar de piedra", "Stone Altar", 1643, mapa="SAND", sonido="STONE", herramienta="pickaxe",
           dureza=3.0, luz=9),
    ADORNO("altar_oro", "Altar dorado", "Gilded Altar", 1644, mapa="GOLD", sonido="STONE", herramienta="pickaxe", dureza=3.0,
           luz=9),
    ADORNO("espadas_pared", "Espadas cruzadas", "Crossed Swords", 1645, mapa="METAL", sonido="METAL", herramienta="pickaxe",
           dureza=2.0),
    ADORNO("escudo_pared", "Escudo de armas", "Coat of Arms", 1646, mapa="COLOR_RED"),
    ADORNO("armero", "Armero", "Weapon Rack", 1647),
    ADORNO("armadura", "Armadura", "Suit of Armor", 1648, mapa="METAL", sonido="METAL", herramienta="pickaxe", dureza=3.0),
    ADORNO("yunque", "Yunque", "Anvil", 1649, mapa="METAL", sonido="ANVIL", herramienta="pickaxe", dureza=5.0),
    ADORNO("caldero", "Caldero", "Cauldron", 1650, mapa="COLOR_BLACK", sonido="METAL", herramienta="pickaxe", dureza=2.0, luz=6),
    ADORNO("mesa_alquimia", "Mesa de alquimia", "Alchemy Table", 1651, mapa="COLOR_BLACK"),
    ADORNO("frascos", "Frascos", "Flasks", 1652, mapa="NONE", sonido="GLASS", herramienta="hoe", dureza=0.3),
    ADORNO("sacos", "Sacos de grano", "Grain Sacks", 1653, mapa="COLOR_BROWN", sonido="WOOL", herramienta="hoe", dureza=0.8),
    ADORNO("cesta", "Cesta de manzanas", "Basket of Apples", 1654, mapa="COLOR_BROWN", dureza=0.8),
    ADORNO("hoguera", "Hoguera", "Campfire", 1655, mapa="COLOR_ORANGE", dureza=2.0, luz=15),
    ADORNO("fuente", "Fuente de piedra", "Stone Fountain", 1656, mapa="QUARTZ", sonido="CALCITE", herramienta="pickaxe",
           dureza=3.0),
    ADORNO("pila_agua", "Pila de agua bendita", "Holy Water Font", 1657, mapa="QUARTZ", sonido="CALCITE", herramienta="pickaxe",
           dureza=2.0),
    ADORNO("campana", "Campana", "Bell", 1658, mapa="TERRACOTTA_CYAN", sonido="METAL", herramienta="pickaxe", dureza=3.0),
    ADORNO("reloj_arena", "Reloj de arena", "Hourglass", 1659, mapa="COLOR_BROWN", sonido="GLASS", herramienta="hoe",
           dureza=0.5),
    ADORNO("cuadro_paisaje", "Cuadro de paisaje", "Landscape Painting", 1660, mapa="GOLD", dureza=1.0),
    ADORNO("cuadro_bodegon", "Bodegón", "Still Life Painting", 1661, mapa="COLOR_BROWN", dureza=1.0),
    ADORNO("espejo", "Espejo", "Mirror", 1662, mapa="GOLD", sonido="GLASS", herramienta="hoe", dureza=0.5),
    ADORNO("cojin", "Cojín", "Cushion", 1663, mapa="COLOR_RED", sonido="WOOL", herramienta="hoe", dureza=0.4),
    ADORNO("relicario", "Relicario", "Reliquary", 1664, mapa="GOLD", sonido="METAL", herramienta="hoe", dureza=1.0),
    ADORNO("caliz", "Cáliz", "Chalice", 1665, mapa="GOLD", sonido="METAL", herramienta="hoe", dureza=0.5),
    ADORNO("incensario", "Incensario", "Censer", 1666, mapa="TERRACOTTA_CYAN", sonido="CHAIN", herramienta="hoe", dureza=1.0,
           luz=4),
    ADORNO("monedas", "Montón de monedas", "Pile of Coins", 1667, mapa="GOLD", sonido="METAL", herramienta="hoe", dureza=0.5),
    ADORNO("lingotes", "Lingotes de oro", "Gold Ingots", 1668, mapa="GOLD", sonido="METAL", herramienta="pickaxe", dureza=2.0),
    ADORNO("corona", "Corona sobre cojín", "Crown on a Cushion", 1669, mapa="GOLD", sonido="METAL", herramienta="hoe",
           dureza=0.5),
    ADORNO("menhir", "Menhir", "Standing Stone", 1670, mapa="STONE", sonido="STONE", herramienta="pickaxe", dureza=3.0),
    ADORNO("poste_camino", "Poste del camino", "Signpost", 1671),
    ADORNO("farola", "Farola", "Street Lamp", 1672, mapa="METAL", sonido="LANTERN", herramienta="pickaxe", dureza=2.0, luz=15),
    ADORNO("picota", "Cepo", "Stocks", 1673, mapa="COLOR_GRAY"),
    ADORNO("rueda_molino", "Rueda de molino", "Millstone", 1674, mapa="STONE", sonido="STONE", herramienta="pickaxe",
           dureza=3.0),
    ADORNO("ancla", "Ancla", "Anchor", 1675, mapa="METAL", sonido="CHAIN", herramienta="pickaxe", dureza=3.0),
    ADORNO("pergaminos", "Pergaminos", "Scrolls", 1676, mapa="SAND", sonido="WOOL", herramienta="hoe", dureza=0.2),
    ADORNO("tintero", "Tintero y pluma", "Inkwell and Quill", 1677, mapa="SAND", sonido="GLASS", herramienta="hoe", dureza=0.2),
    ADORNO("trofeo", "Trofeo de ciervo", "Stag Trophy", 1678, mapa="COLOR_BROWN", dureza=1.0),
    ADORNO("vela_calavera", "Calavera con vela", "Skull Candle", 1679, mapa="SAND", sonido="BONE_BLOCK", herramienta="pickaxe",
           dureza=1.0, luz=7),
    ADORNO("espada_clavada", "Espada clavada", "Sword in the Ground", 1680, mapa="METAL", sonido="METAL",
           herramienta="pickaxe", dureza=2.0),
    ADORNO("yelmo_suelo", "Yelmo caído", "Fallen Helm", 1681, mapa="METAL", sonido="METAL", herramienta="pickaxe", dureza=1.5),
    ADORNO("escudo_roto", "Escudo roto", "Broken Shield", 1682, dureza=1.0),
    ADORNO("lanza_clavada", "Lanza clavada", "Spear in the Ground", 1683),
    ADORNO("flechas_clavadas", "Flechas clavadas", "Arrows in the Ground", 1684, herramienta="hoe", dureza=0.2),
    # lo de dos bloques tumbado (forma $): las camas y el sarcofago
    DOBLE("cama_roble", "Cama de roble", "Oak Bed", 1691, mapa="COLOR_RED", dureza=1.0),
    DOBLE("cama_negra", "Cama de madera negra", "Blackwood Bed", 1692, mapa="COLOR_BLUE", dureza=1.0),
    DOBLE("sarcofago", "Sarcófago", "Sarcophagus", 1693, mapa="SAND", sonido="STONE", herramienta="pickaxe", dureza=3.0),
    # ---- parte 9a (el mapa): el fondo del mundo, que no se rompe (dureza -1: en Java, como la roca madre del juego)
    M("roca_fondo", "Roca del abismo", "Abyssal Rock", t_roca("roca_oscura", base=0.32, poros=0.9, grietas=0.5),
      formas="B", sonido="DEEPSLATE", mapa="COLOR_BLACK", semilla=1701, dureza=-1.0, variantes=4),
    # ---- parte 9c (el arbol aureo): las hojas de su copa (como las aureas, pero sin luz y dejando pasar la del cielo: la
    # copa es enorme y debajo no puede quedar a oscuras)
    HOJAS("hojas_aureo_copa", "Hojas de la copa áurea", "Aureate Canopy Leaves",
          t_hojas("o_aureo", tam=(2.8, 4.2), chispas=("vena_aurea", 50)), "GOLD", 1702, opciones="c"),
    # ---- parte 9k (la cienaga sin agua quieta): el suelo encharcado, con una lamina de agua de un pixel encima
    ENCHARCADO("lodo_encharcado", "Lodo encharcado", "Flooded Bog Mud", "lodo", "COLOR_BLACK", 1711),
    ENCHARCADO("barro_encharcado", "Barro encharcado", "Flooded Mud", "barro", "COLOR_BROWN", 1712),
    ENCHARCADO("turba_encharcada", "Turba encharcada", "Flooded Peat", "turba", "COLOR_BROWN", 1713),
    ENCHARCADO("hierba_pantano_encharcada", "Hierba de pantano encharcada", "Flooded Swamp Grass", "hierba_pantano",
               "COLOR_GREEN", 1714),
    # ---- fase 3 (la Prision de Carcava; respuestas 22-25 del formulario de la prision): la piedra de Carcava, gris clara y
    # gastada, pintada con color continuo (`gotico.py`: "lo mas realista posible"), con sus formas; la labrada (la de las
    # tallas), con musgo, sucia y la de las estatuas
    M("carcava", "Sillar de Cárcava", "Carcava Ashlar", Go.t_carcava, sonido="STONE", mapa="STONE", semilla=1801),
    M("carcava_lisa", "Piedra labrada de Cárcava", "Dressed Carcava Stone", Go.t_carcava_lisa, sonido="STONE", mapa="STONE",
      semilla=1802),
    M("carcava_musgosa", "Sillar de Cárcava musgoso", "Mossy Carcava Ashlar", Go.t_carcava_musgosa, sonido="STONE",
      mapa="COLOR_GREEN", semilla=1803),
    M("carcava_sucia", "Sillar de Cárcava ennegrecido", "Grimy Carcava Ashlar", Go.t_carcava_sucia, sonido="STONE",
      mapa="COLOR_GRAY", semilla=1804),
    M("carcava_musgo", "Piedra de Cárcava con musgo", "Moss-Covered Carcava Stone", Go.t_carcava_musgo, formas="BL",
      sonido="MOSS", mapa="COLOR_GREEN", semilla=1805),
    M("estatua_carcava", "Piedra de las estatuas de Cárcava", "Carcava Statue Stone", Go.t_estatua_carcava, formas="B",
      sonido="STONE", mapa="STONE", semilla=1806),
    LIANA("hiedra", "Hiedra", "Ivy", Go.t_hiedra, "PLANT", 1808),
    # la piedra tallada pixel a pixel de la Prision de Carcava (forma *: sus piezas las escribe tools/estructuras/catedral.py;
    # las ranuras de textura, las de `talla.FAMILIAS`)
    M("talla_carcava", "Talla de Cárcava", "Carcava Carving", None, formas="*", sonido="STONE", mapa="STONE", semilla=1807,
      variantes=1, ranuras={1: "carcava_lisa", 2: "carcava", 3: "carcava_musgo", 4: "tejado_pizarra", 5: "planchas_hierro",
                            6: "carcava_sucia", 7: "estatua_carcava", 8: "bronce", 9: "chorro_agua"}),
    # ---- parte 10h (el Yermo de Arena; respuestas 18 a 20 del formulario de 40 preguntas: arena dorada, detallada y realista):
    # pintadas con color continuo como la piedra de Carcava (`desierto.py`). La dorada, con las ondas del viento arriba (siguen de
    # un bloque al otro: no se gira) y la arena lisa por los lados; la lisa, para las laderas de las dunas; y la arenisca dorada
    M("arena_dorada", "Arena dorada", "Golden Sand", Ds.t_arena_dorada, formas="BL", sonido="SAND", mapa="SAND", semilla=1901,
      dureza=0.6, herramienta="shovel", variantes=4, girar=False, caras=True, abajo="arena_dorada_lisa", etiquetas=("sand",)),
    SUELO("arena_dorada_lisa", "Arena dorada lisa", "Smooth Golden Sand", Ds.t_arena_dorada_lisa, "SAND", "SAND", 1902,
          etiquetas=("sand",)),
    ROCA("arenisca_dorada", "Arenisca dorada", "Golden Sandstone", Ds.t_arenisca_dorada, "SAND", "STONE", 1903, dureza=1.2),
    # ---- parte 10i (los huesos gigantes del Yermo y el oasis; respuestas 20, 25 y 26): el hueso (con eje: la veta a lo largo; el
    # bloque de hueso, por todas las caras) y la palmera datilera (tronco, hojas y racimos de datiles)
    M("hueso_gigante", "Bloque de hueso", "Giant Bone Block", Ds.t_hueso_gigante, formas="BELM", sonido="BONE_BLOCK",
      mapa="SAND", semilla=1911, dureza=2.0, variantes=3),
    TRONCO("hueso", "Hueso gigante", "Giant Bone", "hueso_gigante", None, None, "SAND", 1912, tapa=Ds.t_hueso_tapa,
           sonido="BONE_BLOCK", herramienta="pickaxe"),
    CORTEZA("corteza_palmera", "Corteza de palmera", "Palm Bark", None, None, "COLOR_BROWN", 1913),
    TRONCO("tronco_palmera", "Tronco de palmera", "Palm Trunk", "corteza_palmera", None, None, "COLOR_BROWN", 1914,
           tapa=Ds.t_palmera_tapa),
    HOJAS("hojas_palmera", "Hojas de palmera", "Palm Fronds", Ds.t_hojas_palmera, "PLANT", 1915),
    M("datiles", "Racimo de dátiles", "Date Cluster", Ds.t_datiles, formas="G", sonido="HANGING_ROOTS", mapa="COLOR_ORANGE",
      semilla=1916, dureza=0.0, herramienta="hoe", variantes=1),
    # ---- parte 10k (el Paramo Carmesi; respuesta 30 del formulario de 40 preguntas: "muchos y variados", "montones de
    # piedras con detalles pixel a pixel"): las piedras redondas talladas pixel a pixel (forma *: sus piezas las escribe
    # tools/estructuras/rocas.py; cada una, lo que queda dentro de un bloque segun cuales de sus esquinas estan dentro de la
    # piedra); las pone mapa/Rocas. El objeto, la pieza de siete esquinas
    M("talla_roca", "Piedras del Páramo", "Moor Stones", None, formas="*", sonido="STONE", mapa="COLOR_RED", semilla=1921,
      variantes=1, ranuras={1: "roca_carmesi", 2: "roca_arenisca"}, muestra=126),
    # ---- parte 10l (los arboles aureos pequenos; respuestas 34 a 36: "con su toque de transparencia", "dan luz de noche"): las
    # hojas de luz de la capa de fuera de sus copas, translucidas (un vidrio: se ve lo de dentro) y que dan luz
    M("hojas_aureo_velo", "Hojas áureas de luz", "Luminous Aureate Leaves",
      t_hojas_velo("o_aureo", tam=(2.8, 4.2), chispas=("vena_aurea", 60)), formas="W", sonido="AZALEA_LEAVES", mapa="GOLD",
      semilla=1941, dureza=0.2, herramienta="hoe", variantes=1, luz=9),
    # ---- parte 10o (la Ciudad Portuaria; respuestas 24 y 29 del formulario de 50: "los acantilados, de unos 200", "los colores
    # como la imagen", piedra clara): la caliza clara de los acantilados, rota en facetas (pintada con color continuo,
    # `acantilado.py`), la de las vetas de pedernal (las capas finas), la verde (matas de musgo por las grietas) y la gris (por
    # donde baja el agua)
    ROCA("caliza_acantilado", "Caliza del acantilado", "Cliff Limestone", Ac.t_caliza_acantilado, "TERRACOTTA_WHITE", "STONE",
         1951),
    ROCA("caliza_acantilado_veta", "Caliza con pedernal", "Flint-Banded Limestone", Ac.t_caliza_acantilado_veta,
         "TERRACOTTA_WHITE", "STONE", 1952),
    ROCA("caliza_acantilado_verde", "Caliza con musgo", "Mossy Cliff Limestone", Ac.t_caliza_acantilado_verde, "COLOR_GREEN",
         "STONE", 1953),
    ROCA("caliza_acantilado_gris", "Caliza gris del acantilado", "Weathered Cliff Limestone", Ac.t_caliza_acantilado_gris,
         "STONE", "STONE", 1954),
    # ---- parte 10p (la Ciudad Portuaria: el puerto; respuestas 25, 29, 30, 31 y 32 del formulario de 50: "el puerto y el
    # mercado", "los colores como la imagen: piedra clara y pizarra azul", el arbol aureo en azul, banderas que ondean, toldos,
    # cuerdas, redes y cajas de pescado): la piedra clara de la ciudad, el adoquinado, la pizarra azul, el entramado de cal y
    # roble y lo del muelle y del mercado (pintado con color continuo: `ciudad.py`)
    M("sillar_puerto", "Sillar de la ciudad", "City Ashlar", Ci.t_sillar_puerto, formas="BELM", sonido="STONE", mapa="SAND",
      semilla=1961),
    M("sillar_puerto_musgoso", "Sillar de la ciudad musgoso", "Mossy City Ashlar", Ci.t_sillar_puerto_musgoso, formas="BELM",
      sonido="STONE", mapa="SAND", semilla=1962),
    M("losas_puerto", "Losas del muelle", "Quay Flagstones", Ci.t_losas_puerto, formas="BEL", sonido="STONE", mapa="STONE",
      semilla=1963),
    M("adoquin_puerto", "Adoquinado de la ciudad", "City Cobbles", Ci.t_adoquin_puerto, formas="BEL", sonido="STONE",
      mapa="STONE", semilla=1964),
    M("pizarra_azul", "Tejado de pizarra azul", "Blue Slate Roof", Ci.t_pizarra_azul, formas="BEL<>", sonido="DEEPSLATE_TILES",
      mapa="COLOR_BLUE", semilla=1965),
    M("enlucido_puerto", "Enlucido de cal", "Lime Plaster", Ci.t_enlucido_puerto, formas="BELM", sonido="STONE",
      mapa="TERRACOTTA_WHITE", semilla=1966),
    M("entramado_puerto", "Entramado de cal", "Lime Timber Frame", Ci.t_entramado_puerto("marco"), formas="B", sonido="WOOD",
      mapa="TERRACOTTA_WHITE", semilla=1967, herramienta="axe"),
    M("entramado_puerto_cruz", "Entramado de cal en aspa", "Crossed Lime Timber Frame", Ci.t_entramado_puerto("cruz"),
      formas="B", sonido="WOOD", mapa="TERRACOTTA_WHITE", semilla=1968, herramienta="axe"),
    M("entramado_puerto_diagonal", "Entramado de cal en diagonal", "Diagonal Lime Timber Frame",
      Ci.t_entramado_puerto("diagonal"), formas="B", sonido="WOOD", mapa="TERRACOTTA_WHITE", semilla=1969, herramienta="axe"),
    M("entramado_puerto_poste", "Entramado de cal con poste", "Posted Lime Timber Frame", Ci.t_entramado_puerto("poste"),
      formas="B", sonido="WOOD", mapa="TERRACOTTA_WHITE", semilla=1970, herramienta="axe"),
    M("entramado_puerto_travesano", "Entramado de cal con travesaño", "Railed Lime Timber Frame",
      Ci.t_entramado_puerto("travesano"), formas="B", sonido="WOOD", mapa="TERRACOTTA_WHITE", semilla=1971, herramienta="axe"),
    DECO("estandarte_puerto", "Estandarte de la Ciudad Portuaria", "Banner of the Port City", "d", 1972, mapa="COLOR_BLUE",
         sonido="WOOL", herramienta="axe", dureza=1.0, diseno="puerto"),
    ADORNO("toldo_rojo", "Toldo rojo", "Red Awning", 1973, mapa="COLOR_RED", sonido="WOOL", herramienta="axe", dureza=0.5),
    ADORNO("toldo_azul", "Toldo azul", "Blue Awning", 1974, mapa="COLOR_BLUE", sonido="WOOL", herramienta="axe", dureza=0.5),
    ADORNO("toldo_verde", "Toldo verde", "Green Awning", 1975, mapa="COLOR_GREEN", sonido="WOOL", herramienta="axe", dureza=0.5),
    ADORNO("toldo_ocre", "Toldo ocre", "Ochre Awning", 1976, mapa="COLOR_ORANGE", sonido="WOOL", herramienta="axe", dureza=0.5),
    ADORNO("toldo_pared_rojo", "Toldo de pared rojo", "Red Wall Awning", 1977, mapa="COLOR_RED", sonido="WOOL",
           herramienta="axe", dureza=0.5),
    ADORNO("toldo_pared_azul", "Toldo de pared azul", "Blue Wall Awning", 1978, mapa="COLOR_BLUE", sonido="WOOL",
           herramienta="axe", dureza=0.5),
    ADORNO("toldo_pared_verde", "Toldo de pared verde", "Green Wall Awning", 1979, mapa="COLOR_GREEN", sonido="WOOL",
           herramienta="axe", dureza=0.5),
    ADORNO("toldo_pared_ocre", "Toldo de pared ocre", "Ochre Wall Awning", 1980, mapa="COLOR_ORANGE", sonido="WOOL",
           herramienta="axe", dureza=0.5),
    ADORNO("noray", "Noray", "Mooring Bollard", 1991, mapa="COLOR_BLACK", sonido="METAL", herramienta="pickaxe", dureza=3.0),
    ADORNO("rollo_cuerda", "Rollo de cuerda", "Coil of Rope", 1992, mapa="COLOR_BROWN", sonido="WOOL", herramienta="axe",
           dureza=0.5),
    ADORNO("red_colgada", "Red de pesca", "Fishing Net", 1993, mapa="COLOR_BROWN", sonido="WOOL", herramienta="axe",
           dureza=0.5),
    ADORNO("caja_pescado", "Caja de pescado", "Crate of Fish", 1994, mapa="WOOD", sonido="WOOD", herramienta="axe", dureza=1.0),
    ADORNO("gallardete", "Gallardete", "Pennant", 1995, mapa="COLOR_BLUE", sonido="WOOD", herramienta="axe", dureza=1.0),
    # ---- parte 10q (la Ciudad Portuaria: la ciudad baja; respuestas 25, 27, 32 y 45 del formulario de 50: "casas de entramado
    # amuebladas", "glicinias y flores en las ventanas", "chimeneas con humo", "faroles y ventanas encendidas de noche"):
    # las maderas pintadas (puertas, postigos y barandillas), el entramado con la tornapunta al otro lado, la ventana
    # emplomada que se enciende de noche, las jardineras, la glicinia, el remate de las chimeneas (echa humo), el farol de
    # pared y los letreros de las tiendas (`casas.py`)
    MADERA("madera_azul", "Madera pintada de azul", "Blue-Painted Wood", "m_azul", "COLOR_BLUE", "OAK", "OAK", 2011,
           formas="BELVDT"),
    MADERA("madera_verde", "Madera pintada de verde", "Green-Painted Wood", "m_verde", "COLOR_GREEN", "OAK", "OAK", 2012,
           formas="BELVDT"),
    MADERA("madera_roja", "Madera pintada de rojo", "Red-Painted Wood", "m_rojo", "COLOR_RED", "OAK", "OAK", 2013,
           formas="BELVDT"),
    M("entramado_puerto_contra", "Entramado de cal en contradiagonal", "Counter-Diagonal Lime Timber Frame",
      Ci.t_entramado_puerto("contra"), formas="B", sonido="WOOD", mapa="TERRACOTTA_WHITE", semilla=2014, herramienta="axe"),
    ADORNO("ventana_puerto", "Ventana emplomada", "Leaded Window", 2015, mapa="WOOD", sonido="GLASS", dureza=0.8),
    ADORNO("jardinera_geranios", "Jardinera de geranios", "Geranium Window Box", 2016, mapa="COLOR_RED", dureza=0.6),
    ADORNO("jardinera_petunias", "Jardinera de petunias", "Petunia Window Box", 2017, mapa="COLOR_PINK", dureza=0.6),
    M("glicinia", "Glicinia", "Wisteria", Cs.t_glicinia, formas="G", sonido="AZALEA_LEAVES", mapa="COLOR_PURPLE",
      semilla=2018, dureza=0.0, herramienta="hoe", variantes=1),
    HOJAS("hojas_glicinia", "Hojas de glicinia", "Wisteria Leaves", Cs.t_hojas_glicinia, "COLOR_PURPLE", 2019),
    LIANA("glicinia_pared", "Glicinia trepadora", "Climbing Wisteria", Cs.t_glicinia_pared, "COLOR_PURPLE", 2020),
    ADORNO("remate_chimenea", "Remate de chimenea", "Chimney Pots", 2021, mapa="TERRACOTTA_ORANGE", sonido="STONE",
           herramienta="pickaxe", dureza=2.0),
    ADORNO("farol_pared", "Farol de pared", "Wall Lantern", 2022, mapa="METAL", sonido="LANTERN", herramienta="pickaxe",
           dureza=2.0, luz=14),
    ADORNO("letrero_taberna", "Letrero de la taberna", "Tavern Sign", 2023, mapa="COLOR_RED", dureza=1.0),
    ADORNO("letrero_pescaderia", "Letrero de la pescadería", "Fishmonger's Sign", 2024, mapa="COLOR_BLUE", dureza=1.0),
    ADORNO("letrero_panaderia", "Letrero de la panadería", "Bakery Sign", 2025, mapa="COLOR_GREEN", dureza=1.0),
    ADORNO("letrero_herreria", "Letrero de la herrería", "Smithy Sign", 2026, mapa="COLOR_BLACK", dureza=1.0),
    # ---- parte 10t (la Ciudad Portuaria: la catedral; respuestas 25 y 26 del formulario de 50: "la catedral, la ciudad alta de
    # piedra", y "con un nivel de detalle extremo"): la piedra labrada de la ciudad (la de las tallas, sin juntas: `ciudad.py`)
    # y la piedra tallada pixel a pixel de la catedral (forma *: sus piezas las escribe tools/estructuras/catedral_puerto.py),
    # con las vidrieras de sus ventanas y de su roseton (las ranuras 10 a 14, translucidas: van en su propia capa)
    M("sillar_puerto_liso", "Piedra labrada de la ciudad", "Dressed City Stone", Ci.t_sillar_puerto_liso, formas="BELM",
      sonido="STONE", mapa="SAND", semilla=2031),
    M("talla_puerto", "Talla de la catedral", "Cathedral Carving", None, formas="*", sonido="STONE", mapa="SAND", semilla=2032,
      variantes=1, ranuras={1: "sillar_puerto_liso", 2: "sillar_puerto", 3: "sillar_puerto_musgoso", 4: "pizarra_azul",
                            5: "planchas_hierro", 6: "oro_gastado", 7: "estatua_marmol", 8: "bronce", 10: "vidriera_azul",
                            11: "vidriera_roja", 12: "vidriera_ambar", 13: "vidriera_violeta", 14: "vidriera_verde"},
      translucidas=(10, 11, 12, 13, 14)),
    # ---- parte 10x (la Ciudad Portuaria: el astillero; respuesta 26 del formulario de 50: "el astillero", y "con un nivel de
    # detalle extremo"): la cuerda tendida (la cordeleria, las gruas y los andamios), el serrin del suelo de las naves, la lona
    # extendida de la veleria y las pilas de tablones del patio de la madera (`atarazana.py`)
    M("cuerda_tendida", "Cuerda tendida", "Stretched Rope",
      lambda s, b: {"": At.cuerda_tendida(s), "item/": At.cuerda_tendida_objeto(s)}, formas="Z", sonido="WOOL",
      mapa="COLOR_BROWN", semilla=2041, dureza=0.8, herramienta="axe", variantes=1),
    M("serrin", "Serrín", "Sawdust", lambda s, b: At.serrin(s, b), formas="A", sonido="SAND", mapa="SAND", semilla=2042,
      dureza=0.1, herramienta="hoe", variantes=1),
    M("lona", "Lona extendida", "Spread Sailcloth", lambda s, b: At.lona(s, b), formas="A", sonido="WOOL",
      mapa="TERRACOTTA_WHITE", semilla=2043, dureza=0.1, herramienta="hoe", variantes=1),
    M("tablones", "Pila de tablones", "Stack of Planks", None, formas="C", sonido="WOOD", mapa="WOOD", semilla=2044,
      dureza=2.0, herramienta="axe", lado=lambda s: RAMPAS["m_roble"].pintar(At.tablones_lado(s), 0.6),
      tapa=lambda s: RAMPAS["m_roble"].pintar(At.tablones_tapa(s), 0.6)),
    # ---- parte 11b (la Ciudad Portuaria rehecha; el formulario de 40 del 2-12-2026: vallas de troncos torcidos con cuerdas,
    # clavos y tablas rotas; puertas de madera gruesa con herrajes y la de la iglesia de madera oscura tallada; ventanas
    # emplomadas con su marco de piedra y contraventanas, y altas con parteluz y arco; muebles nuevos: `rustico.py`)
    M("valla_troncos", "Valla de troncos", "Log Fence", None, formas="(", sonido="WOOD", mapa="WOOD", semilla=2101,
      dureza=2.0, herramienta="axe", variantes=1),
    M("valla_troncos_muerta", "Valla de troncos muertos", "Dead Log Fence", None, formas="(", sonido="WOOD",
      mapa="COLOR_GRAY", semilla=2102, dureza=2.0, herramienta="axe", variantes=1),
    M("puerta_herrada", "Puerta herrada de roble", "Iron-Bound Oak Door", None, formas=")", sonido="WOOD", mapa="WOOD",
      semilla=2103, dureza=3.0, herramienta="axe", juego="OAK", variantes=1),
    M("puerta_herrada_negra", "Puerta herrada negra", "Iron-Bound Dark Door", None, formas=")", sonido="WOOD",
      mapa="COLOR_BLACK", semilla=2104, dureza=3.0, herramienta="axe", juego="DARK_OAK", variantes=1),
    M("puerta_herrada_verde", "Puerta herrada verde", "Iron-Bound Green Door", None, formas=")", sonido="WOOD",
      mapa="COLOR_GREEN", semilla=2105, dureza=3.0, herramienta="axe", juego="OAK", variantes=1),
    M("puerta_iglesia", "Puerta tallada de iglesia", "Carved Church Door", None, formas=")", sonido="WOOD",
      mapa="COLOR_BLACK", semilla=2106, dureza=4.0, herramienta="axe", juego="DARK_OAK", variantes=1),
    ADORNO("ventana_rombos", "Ventana emplomada de piedra", "Stone Leaded Window", 2107, mapa="SAND", sonido="STONE",
           herramienta="pickaxe", dureza=1.5),
    ADORNO("ventana_rombos_verde", "Ventana emplomada con postigos verdes", "Leaded Window with Green Shutters", 2108,
           mapa="SAND", sonido="STONE", herramienta="pickaxe", dureza=1.5),
    ADORNO("ventana_rombos_azul", "Ventana emplomada con postigos azules", "Leaded Window with Blue Shutters", 2109,
           mapa="SAND", sonido="STONE", herramienta="pickaxe", dureza=1.5),
    ADORNO("ventana_rombos_roja", "Ventana emplomada con postigos rojos", "Leaded Window with Red Shutters", 2110,
           mapa="SAND", sonido="STONE", herramienta="pickaxe", dureza=1.5),
    ADORNO("ventana_alta_abajo", "Ventana alta con parteluz (abajo)", "Tall Mullioned Window (Bottom)", 2111, mapa="SAND",
           sonido="STONE", herramienta="pickaxe", dureza=1.5),
    ADORNO("ventana_alta_arriba", "Ventana alta con parteluz (arco)", "Tall Mullioned Window (Arch)", 2112, mapa="SAND",
           sonido="STONE", herramienta="pickaxe", dureza=1.5),
    ADORNO("silla_alta", "Silla de respaldo alto", "High-Backed Chair", 2113, mapa="COLOR_BLACK", dureza=1.5),
    ADORNO("escritorio", "Escritorio", "Writing Desk", 2114, dureza=2.0, luz=7),
    ADORNO("velas_derretidas", "Velas derretidas", "Melted Candles", 2115, mapa="WOOL", sonido="CANDLE", dureza=0.3, luz=10),
    ADORNO("candelabro_mesa", "Candelabro de mesa", "Table Candelabrum", 2116, mapa="GOLD", sonido="METAL", dureza=0.8,
           luz=12),
    ADORNO("libros_mesa", "Libros sobre la mesa", "Books on a Table", 2117, mapa="COLOR_BROWN", dureza=0.4),
    ADORNO("mapa_mesa", "Mapa desplegado", "Unrolled Map", 2118, mapa="SAND", sonido="WOOL", dureza=0.2),
    ADORNO("comida_mesa", "Pan y queso", "Bread and Cheese", 2119, mapa="COLOR_ORANGE", sonido="WOOL", dureza=0.2),
    ADORNO("jarra_copas", "Jarra y copas", "Jug and Goblets", 2120, mapa="TERRACOTTA_ORANGE", sonido="STONE", dureza=0.3),
    ADORNO("estante_pared", "Estante de pared", "Wall Shelf", 2121, dureza=1.0),
    ADORNO("vasijas", "Vasijas de barro", "Clay Jars", 2122, mapa="TERRACOTTA_ORANGE", sonido="STONE", herramienta="pickaxe",
           dureza=0.6),
    ADORNO("barril_tumbado", "Barril en su burro", "Barrel on a Rack", 2123, dureza=2.0),
    ADORNO("armas_pared", "Soporte de armas", "Weapon Rack", 2124, mapa="METAL", dureza=1.5),
    # (parte 12h5) los muebles del castillo hechos en Blender (`tools/blender/muebles3d.py`): el trono real, la arana grande
    # (tres bloques de ancho), el candelabro de pie (dos de alto) y la esfera armilar
    ADORNO("trono_real", "Trono real", "Royal Throne", 2150, mapa="GOLD", sonido="METAL", dureza=3.0),
    ADORNO("arana_grande", "Araña grande de hierro", "Great Iron Chandelier", 2151, mapa="METAL", sonido="CHAIN",
           herramienta="pickaxe", dureza=1.5, luz=15),
    ADORNO("arana_grande_oro", "Araña grande dorada", "Great Golden Chandelier", 2152, mapa="GOLD", sonido="CHAIN",
           herramienta="pickaxe", dureza=1.5, luz=15),
    ADORNO("candelabro_pie", "Candelabro de pie de hierro", "Iron Standing Candelabrum", 2153, mapa="METAL", sonido="METAL",
           herramienta="pickaxe", dureza=1.5, luz=13),
    ADORNO("candelabro_pie_oro", "Candelabro de pie dorado", "Golden Standing Candelabrum", 2154, mapa="GOLD",
           sonido="METAL", herramienta="pickaxe", dureza=1.5, luz=13),
    ADORNO("esfera_armilar", "Esfera armilar", "Armillary Sphere", 2155, mapa="GOLD", sonido="METAL", dureza=1.0),
    DOBLE("cama_dosel_roja", "Cama con dosel roja", "Red Canopy Bed", 2125, mapa="COLOR_RED", dureza=1.0),
    DOBLE("cama_dosel_azul", "Cama con dosel azul", "Blue Canopy Bed", 2126, mapa="COLOR_BLUE", dureza=1.0),
    # lo de las casas abandonadas (respuesta 20: "abandonadas, con polvo y telaranas") y el carro de las calles (respuesta 10)
    ADORNO("telarana_rincon", "Telaraña de rincón", "Corner Cobweb", 2129, mapa="WOOL", sonido="WOOL", dureza=0.1,
           herramienta="hoe"),
    ADORNO("telarana_colgante", "Telarañas colgantes", "Hanging Cobwebs", 2130, mapa="WOOL", sonido="WOOL", dureza=0.1,
           herramienta="hoe"),
    M("polvo", "Polvo", "Dust", None, formas="A", sonido="SAND", mapa="COLOR_LIGHT_GRAY", semilla=2131, dureza=0.1,
      herramienta="hoe", variantes=1, fina=True),
    DOBLE("carro", "Carro", "Cart", 2132, mapa="WOOD", dureza=2.0),
    # los tejados lisos (respuesta 17: "lisos, sin escalones"): la pizarra negra y la vieja con musgo, con su tejado liso
    # (forma <) y, la negra, su chapitel (forma >); la azul de la parte 10p tambien los tiene (`tejados.py`)
    M("pizarra_negra", "Tejado de pizarra negra", "Black Slate Roof", Tj.t_pizarra_negra, formas="BEL<>",
      sonido="DEEPSLATE_TILES", mapa="COLOR_BLACK", semilla=2127),
    M("pizarra_musgo", "Tejado de pizarra con musgo", "Mossy Slate Roof", Tj.t_pizarra_musgo, formas="BEL<",
      sonido="DEEPSLATE_TILES", mapa="TERRACOTTA_CYAN", semilla=2128),
    # ---- parte 11d (la Ciudad Portuaria rehecha: las casas goticas, tools/estructuras/gotica.py): la piedra tallada de sus
    # arcos de las puertas, de las bovedas de los pasadizos y de lo roto (forma *: sus piezas las escribe
    # tools/estructuras/ciudad_gotica.py), en las piedras de sus muros
    M("talla_casas", "Talla de las casas", "House Carving", None, formas="*", sonido="STONE", mapa="STONE", semilla=2133,
      variantes=1, ranuras={1: "carcava_lisa", 2: "carcava", 3: "carcava_musgosa", 4: "sillar_puerto_liso", 5: "sillar_puerto",
                            6: "sillar_puerto_musgoso", 7: "sillar_oscuro", 8: "carcava_sucia", 9: "madera_negra",
                            10: "sillar_gris"}),
]
# ---- parte 12h4 (el castillo de la Ciudad Portuaria por debajo): los pasadizos secretos y los atajos. La pared ilusoria (forma
# ?, `bloques/ParedIlusoria`): se ve como su piedra (sus estados y su objeto son los de esa piedra: `opciones`) y se desvanece
# de un golpe, como las de Elden Ring; y la puerta del atajo (forma |, `bloques/PuertaAtajo`): la reja o la puerta herrada (sus
# modelos, los de la puerta de `opciones`) que solo se abre desde un lado y, abierta, ya no se cierra
for _base, _sem in (("sillar_puerto", 2140), ("sillar_puerto_musgoso", 2141), ("carcava", 2142), ("carcava_sucia", 2143),
                    ("sillar_puerto_liso", 2146), ("sillar_gris", 2147)):
    _b = next(_m for _m in MATERIALES if _m["id"] == _base)
    MATERIALES.append(M("pared_ilusoria_" + _base, "Pared ilusoria de " + _b["es"][0].lower() + _b["es"][1:],
                        "Illusory " + _b["en"], None, formas="?", sonido=_b["sonido"], mapa=_b["mapa"], semilla=_sem,
                        dureza=_b["dureza"], variantes=1, opciones=_base))
MATERIALES.append(OBRA("puerta_atajo_reja", "Reja del atajo", "Shortcut Gate", "|", 2144, mapa="METAL", sonido="METAL",
                       dureza=4.0, opciones="puerta_reja"))
MATERIALES.append(M("puerta_atajo_negra", "Puerta del atajo", "Shortcut Door", None, formas="|", sonido="WOOD",
                    mapa="COLOR_BLACK", semilla=2145, dureza=3.0, herramienta="axe", juego="DARK_OAK", variantes=1,
                    opciones="puerta_herrada_negra"))
# (la corteza de la palmera, pintada a mano: no la de las especies de la parte 8e)
POR_ID_10I = {m["id"]: m for m in MATERIALES}
POR_ID_10I["corteza_palmera"]["receta"] = Ds.t_corteza_palmera
for _m in MATERIALES:
    if _m["id"] in PIEDRAS_ARCO:
        _m["formas"] += "^="
# las rampas (parte 10a, forma /) y las escaleras de tierra (29-11-2026 por la noche, respuestas 46-50 del formulario de la
# Prision de Carcava: "las dos cosas", solo de 45 grados, con esquinas, de las hierbas de cada region, las tierras, las
# arenas, la nieve y las rocas; ni el barro ni la turba ni el lodo, que no se pidieron)
RAMPAS_DE = (
    # las hierbas de cada region
    "hierba_palida", "hierba_verde", "hierba_marchita", "hierba_pantano", "hierba_nevada", "hierba_dorada", "hierba_roja",
    "hierba_penumbra", "hierba_brezal", "hierba_tundra", "hierba_salina",
    # las tierras
    "tierra", "tierra_seca", "ceniza", "grava", "tierra_roja", "arcilla_ocre", "ceniza_volcanica", "tierra_helada",
    "tierra_umbria",
    # las arenas y la nieve
    "arena_palida", "arena_gris", "arena_negra", "arena_blanca", "arena_roja", "nieve", "neviza",
    # (parte 10h: las del Yermo de Arena)
    "arena_dorada", "arena_dorada_lisa", "arenisca_dorada",
    # las rocas
    "roca_gris", "roca_oscura", "roca_caliza", "roca_pizarra", "roca_arenisca", "roca_toba", "roca_musgosa", "pedregal",
    "roca_marina", "estrato_rojo", "estrato_ocre", "estrato_crema", "escoria", "obsidiana", "roca_ferrosa", "roca_helada",
    "roca_blanca", "roca_carmesi", "roca_umbria", "roca_liquen", "hielo_glaciar",
    # (fase 3: la piedra de Carcava, para los taludes y las albardillas)
    "carcava", "carcava_lisa", "carcava_musgosa",
    # (parte 10o: la caliza de los acantilados de la Ciudad Portuaria)
    "caliza_acantilado", "caliza_acantilado_veta", "caliza_acantilado_verde", "caliza_acantilado_gris")
for _m in MATERIALES:
    if _m["id"] in RAMPAS_DE:
        if "E" not in _m["formas"]:
            _m["formas"] = _m["formas"].replace("B", "BE", 1)
        _m["formas"] += "/"
POR_ID = {m["id"]: m for m in MATERIALES}
assert all(i in POR_ID for i in RAMPAS_DE), [i for i in RAMPAS_DE if i not in POR_ID]

FORMAS = {"B": "", "E": "_escalera", "L": "_losa", "M": "_muro", "V": "_valla", "P": "_cancela", "D": "_puerta",
          "T": "_trampilla", "J": "_panel", "^": "_arco", "=": "_cornisa", "/": "_rampa", "<": "_tejado", ">": "_chapitel"}
# las formas que son el material entero (sin sufijo en el id): columna, planta, capas de nieve, hielo, ramas (de 8, 4 y
# 12 pixeles), hojas, racimo, musgo que cuelga, liana, alfombra (hojarasca), vidrio, reja y cadena; y las luces (parte
# 8g): f fuego, s brasero, v velas, c candelabro, p aplique, a arana, l farol y t antorcha (con su `_pared`); y los muebles
# (parte 8h): m mesa, h silla, b banco, k taburete, o alacena, e estanteria, j jergon, i pila de libros y r atril; y la
# decoracion (parte 8i): d estandarte, g tapiz, n calavera, q monton de huesos, u telarana, w lapida, x cruz de piedra,
# y ataud, z gargola, S busto y F jaula colgante
SIN_SUFIJO = ("C", "X", "N", "H", "R", "Q", "U", "O", "K", "G", "Y", "A", "W", "I", "Z", "f", "s", "v", "c", "p", "a", "l", "t",
              "m", "h", "b", "k", "o", "e", "j", "i", "r", "d", "g", "n", "q", "u", "w", "x", "y", "z", "S", "F",
              "1", "2", "3", "4", "5", "6", "7", "8", "#", "!", "+", "&", "~", "%", "$", "@", "*", "(", ")", "?", "|")
NOMBRE_FORMA_ES = {"B": "{}", "E": "Escalera de {}", "L": "Losa de {}", "M": "Muro de {}", "V": "Valla de {}",
                   "P": "Cancela de {}", "D": "Puerta de {}", "T": "Trampilla de {}", "J": "Panel de {}", "^": "Arco de {}",
                   "=": "Cornisa de {}", "/": "Rampa de {}", "<": "{} (liso)", ">": "{} (chapitel)"}
NOMBRE_FORMA_EN = {"B": "{}", "E": "{} Stairs", "L": "{} Slab", "M": "{} Wall", "V": "{} Fence", "P": "{} Fence Gate",
                   "D": "{} Door", "T": "{} Trapdoor", "J": "{} Pane", "^": "{} Arch",
                   "=": "{} Cornice", "/": "{} Ramp", "<": "{} (Smooth)", ">": "{} (Spire)"}


def minus(es):
    return es[0].lower() + es[1:]


# ------------------------------------------------------------------ texturas

def nombres(m):
    """Los nombres de las texturas de cada variante de un material de bloque entero: id, id_2, id_3..."""
    return [m["id"] if v == 0 else f'{m["id"]}_{v + 1}' for v in range(m["variantes"])]


_CACHE = {}


def texturas(m):
    """Las texturas de un material: {nombre de fichero: imagen}."""
    if m["id"] in _CACHE:
        return _CACHE[m["id"]]
    s = m["semilla"]
    out = {}
    if "C" in m["formas"]:
        if m.get("lado_de"):
            out = {m["id"] + "_tapa": P.imagen(m["tapa"](s + 1))}
        else:
            out = {m["id"] + "_lado": P.imagen(m["lado"](s)), m["id"] + "_tapa": P.imagen(m["tapa"](s + 1))}
    elif m["formas"] == "R":
        # la corteza de su arbol tumbada (la veta de lado, para los lados de los brazos; la usan tambien la ramita y la
        # rama gruesa de su especie)
        c = POR_ID[m["lado_de"]]
        rgb = c["receta"](c["semilla"], c["semilla"])
        out = {m["id"] + "_h": _img(np.ascontiguousarray(np.rot90(rgb)))}
    elif m["formas"] in ("Q", "U", "K"):
        out = {}
    elif m["formas"] == "f":
        c = m["color"]
        for k in range(2):
            out[f"fuego_{c}_{k}"] = _img(F.llamas(s + 37 * k, RAMPAS["f_" + c]))
            ANIM[f"fuego_{c}_{k}"] = 1
    elif m["formas"] in ("s", "v", "c", "p", "a", "l", "t", "m", "h", "b", "k", "o", "e", "j", "i", "r", "%", "$", "@", "*", "(", ")",
                         "?", "|") + DECORACION + VIVOS + OBRAS:
        out = {}
    elif m["receta"] is None and "N" not in m["formas"]:
        out = {}   # (sus texturas son de las sueltas: las alfombras de la parte 8i)
    elif "N" not in m["formas"]:
        for v, n in enumerate(nombres(m)):
            r = m["receta"](s + 1000 * v, s)
            if isinstance(r, dict):
                for cara, rgb in r.items():
                    if cara.startswith("item/"):
                        out["item/" + n + cara[5:]] = _img(rgb)
                    else:
                        out[n + ("_" + cara if cara else "")] = _img(rgb)
            else:
                out[n] = _img(r)
        if m.get("extra"):
            out.update(m["extra"](m))
        if "/" in m["formas"] and m.get("caras"):
            for n in nombres(m):
                out[n + "_rampa"] = rampa_lado(out[n + "_lado"])
        if "<" in m["formas"] or ">" in m["formas"]:
            # (parte 11b: el canto de la placa de los tejados lisos, de su pizarra)
            out[m["id"] + "_canto"] = _img(Tj.canto(np.asarray(out[m["id"]].convert("RGB")).astype(float)))
    _CACHE[m["id"]] = out
    return out


def rampa_lado(img):
    """El lado en triangulo de una rampa de hierba (parte 10a): el lado del bloque con su fleco bajado columna a columna
    para que siga la cuesta: lo alto a la izquierda (arriba del todo) y lo bajo a la derecha; se ve lo de debajo de la
    diagonal (fila >= columna). Lo de encima no se ve (se deja la tierra)."""
    a = np.asarray(img.convert("RGB")).astype(np.uint8)
    n = a.shape[0]
    out = a.copy()
    for x in range(n):
        out[x:, x] = a[:n - x, x]
    return Image.fromarray(out)


def _img(r):
    """rgb (alto, ancho, 3) o rgba (alto, ancho, 4) a imagen."""
    if r.shape[2] == 4:
        return P.imagen(r[..., :3], r[..., 3])
    return P.imagen(r)


# ------------------------------------------------------------------ JSON del juego

def uv_auto(cara, a, b):
    """La uv que pone el juego a una cara sin uv (BlockElement.uvsByFace)."""
    x0, y0, z0 = a
    x1, y1, z1 = b
    return {"down": [x0, 16 - z1, x1, 16 - z0], "up": [x0, z0, x1, z1],
            "north": [16 - x1, 16 - y1, 16 - x0, 16 - y0], "south": [x0, 16 - y1, x1, 16 - y0],
            "west": [z0, 16 - y1, z1, 16 - y0], "east": [16 - z1, 16 - y1, 16 - z0, 16 - y0]}[cara]


def _par_dentro(lo, hi):
    """Un tramo de uv metido en 0..16 sin estirarlo (si cabe)."""
    if 0 <= lo <= 16 and 0 <= hi <= 16:
        return lo, hi
    largo = hi - lo
    if abs(largo) >= 16:
        return (0, 16) if largo > 0 else (16, 0)
    a = min(lo, hi) % 16
    a = min(a, 16 - abs(largo))
    return (a, a + largo) if largo >= 0 else (a - largo, a)


def uv_dentro(modelo):
    """Las caras de los elementos que salen del bloque (estatuas, ataudes...) sin uv cogerian trozos de otras texturas del
    atlas (se veian rojas y negras): se les pone una uv que cae dentro de 0..16."""
    for el in modelo.get("elements", []):
        for cara, f in el.get("faces", {}).items():
            u0, v0, u1, v1 = f.get("uv") or uv_auto(cara, el["from"], el["to"])
            nu = _par_dentro(u0, u1)
            nv = _par_dentro(v0, v1)
            if "uv" in f or (nu, nv) != ((u0, u1), (v0, v1)):
                if (nu, nv) != ((u0, u1), (v0, v1)) or "uv" not in f:
                    f["uv"] = [round(nu[0], 4), round(nv[0], 4), round(nu[1], 4), round(nv[1], 4)]
    return modelo


def j(ruta, obj):
    if isinstance(obj, dict) and "elements" in obj:
        uv_dentro(obj)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def estado_escalera(modelo):
    giro = {"east": 0, "south": 90, "west": 180, "north": 270}
    v = {}
    for facing, y in giro.items():
        for half in ("bottom", "top"):
            for shape in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                md = modelo + ("_interior" if shape.startswith("inner") else "_exterior" if shape.startswith("outer") else "")
                yy = y
                if half == "bottom" and shape in ("inner_left", "outer_left"):
                    yy = y - 90
                if half == "top" and shape in ("inner_right", "outer_right"):
                    yy = y + 90
                yy %= 360
                e = {"model": md}
                if half == "top":
                    e["x"] = 180
                if yy:
                    e["y"] = yy
                if half == "top" or yy:
                    e["uvlock"] = True
                v[f"facing={facing},half={half},shape={shape}"] = e
    return {"variants": v}


def escribir_tejado(m):
    """Los tejados lisos (parte 11b, forma <: `<id>_tejado`) y los chapiteles (forma >: `<id>_chapitel`) de una pizarra: un
    modelo por estado (ya girado) del cargador darkcraft:poligonos, con las caras de `tejados.py`. Propiedades: facing
    (hacia donde sube), forma (recta, interior, exterior), nivel (la celda de la columna: 0, 1, 2 en el tejado —k = -1, 0,
    1— y 0 a 3 en el chapitel) y, en el tejado, relleno (no: la placa con el envigado debajo; macizo; o el muro de debajo:
    carcava, sillar, cal, madera)."""
    bid = m["id"]
    mb = os.path.join(ASSETS, "models", "block")
    bs = os.path.join(ASSETS, "blockstates")
    mi = os.path.join(ASSETS, "models", "item")
    tex = f"darkcraft:block/{bid}"
    base_t = {"arriba": tex, "canto": tex + "_canto", "abajo": "darkcraft:block/tejado_envigado", "particle": tex}
    out = []
    if "<" in m["formas"]:
        r = bid + "_tejado"
        v = {}
        for facing in Tj.FACINGS:
            for forma in Tj.FORMAS_TEJADO:
                for n, k in enumerate(Tj.NIVELES_TEJADO):
                    for rell in Tj.RELLENOS:
                        nombre = f"{r}/{forma}_{n}_{rell}_{facing}"
                        t = dict(base_t)
                        if rell in Tj.TEX_RELLENO:
                            t["relleno"] = Tj.TEX_RELLENO[rell]
                        j(os.path.join(mb, nombre + ".json"),
                          Tj.modelo(Tj.S_TEJADO, Tj.T_TEJADO, forma, k, rell, facing, t))
                        v[f"facing={facing},forma={forma},nivel={n},relleno={rell}"] = {"model": f"darkcraft:block/{nombre}"}
        j(os.path.join(bs, r + ".json"), {"variants": v})
        j(os.path.join(mi, r + ".json"), {"parent": f"darkcraft:block/{r}/recta_1_macizo_east"})
        out.append(r)
    if ">" in m["formas"]:
        r = bid + "_chapitel"
        v = {}
        for facing in Tj.FACINGS:
            for forma in Tj.FORMAS_TEJADO:
                for n, k in enumerate(Tj.NIVELES_CHAPITEL):
                    nombre = f"{r}/{forma}_{n}_{facing}"
                    j(os.path.join(mb, nombre + ".json"), Tj.modelo(Tj.S_CHAPITEL, 0.0, forma, k, "macizo", facing, base_t))
                    v[f"facing={facing},forma={forma},nivel={n}"] = {"model": f"darkcraft:block/{nombre}"}
        j(os.path.join(bs, r + ".json"), {"variants": v})
        j(os.path.join(mi, r + ".json"), {"parent": f"darkcraft:block/{r}/recta_1_east"})
        out.append(r)
    return out


def estado_rampa(bases):
    """El estado de una rampa (parte 10a): el de la escalera (los mismos giros), con una lista de modelos (las variantes,
    al azar en cada sitio) en cada estado; sin uvlock (las uv las pone el modelo segun donde queda cada punto)."""
    v = {}
    for clave, e in estado_escalera("X")["variants"].items():
        suf = e["model"][1:]
        lista = []
        for b in bases:
            d = {"model": b + suf}
            if "x" in e:
                d["x"] = e["x"]
            if "y" in e:
                d["y"] = e["y"]
            lista.append(d)
        v[clave] = lista if len(lista) > 1 else lista[0]
    return {"variants": v}


def escaleras_caras(t):
    """Los tres modelos de una escalera de hierba (recta, interior y exterior, como los del juego: lo alto al este): arriba
    la hierba, abajo la tierra y todos los lados con la mitad de arriba de su textura (el fleco debajo de cada escalon)."""
    def caja(x0, y0, z0, x1, y1, z1, abajo=False):
        f = {}
        f["up"] = {"uv": [x0, z0, x1, z1], "texture": "#top"}
        if y1 == 16:
            f["up"]["cullface"] = "up"
        if abajo:
            f["down"] = {"uv": [x0, 16 - z1, x1, 16 - z0], "texture": "#bottom", "cullface": "down"}
        alto = y1 - y0
        lados = {"north": ([16 - x1, 0, 16 - x0, alto], z0 == 0), "south": ([x0, 0, x1, alto], z1 == 16),
                 "west": ([z0, 0, z1, alto], x0 == 0), "east": ([16 - z1, 0, 16 - z0, alto], x1 == 16)}
        for cara, (uv, borde) in lados.items():
            f[cara] = {"uv": uv, "texture": "#side"}
            if borde:
                f[cara]["cullface"] = cara
        return {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": f}
    base = caja(0, 0, 0, 16, 8, 16, abajo=True)
    texturas = dict(t, particle=t["side"])
    return {
        "": {"parent": "minecraft:block/block", "textures": texturas,
             "elements": [base, caja(8, 8, 0, 16, 16, 16)]},
        "_interior": {"parent": "minecraft:block/block", "textures": texturas,
                      "elements": [base, caja(8, 8, 0, 16, 16, 16), caja(0, 8, 8, 8, 16, 16)]},
        "_exterior": {"parent": "minecraft:block/block", "textures": texturas,
                      "elements": [base, caja(8, 8, 8, 16, 16, 16)]},
    }


def estado_muro(id):
    partes = [{"when": {"up": "true"}, "apply": {"model": f"darkcraft:block/{id}_poste"}}]
    for lado, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
        for alto, md in (("low", "_lado"), ("tall", "_lado_alto")):
            a = {"model": f"darkcraft:block/{id}{md}", "uvlock": True}
            if y:
                a["y"] = y
            partes.append({"when": {lado: alto}, "apply": a})
    return {"multipart": partes}


def estado_cancela(id):
    giro = {"south": 0, "west": 90, "north": 180, "east": 270}
    v = {}
    for facing, y in giro.items():
        for en_muro in ("false", "true"):
            for abierta in ("false", "true"):
                md = f"darkcraft:block/{id}" + ("_muro" if en_muro == "true" else "") + ("_abierta" if abierta == "true" else "")
                e = {"model": md}     # (parte 12g: sin uvlock; las uv son las del modelo de Blender)
                if y:
                    e["y"] = y
                v[f"facing={facing},in_wall={en_muro},open={abierta}"] = e
    return {"variants": v}


def estado_puerta(id):
    giro = {"east": 0, "south": 90, "west": 180, "north": 270}
    v = {}
    for facing, y in giro.items():
        for half, mitad in (("lower", "abajo"), ("upper", "arriba")):
            for hinge, lado in (("left", "izq"), ("right", "der")):
                for abierta in ("false", "true"):
                    md = f"darkcraft:block/{id}_{mitad}_{lado}" + ("_abierta" if abierta == "true" else "")
                    yy = y
                    if abierta == "true":
                        yy = y + (90 if hinge == "left" else 270)
                    yy %= 360
                    e = {"model": md}
                    if yy:
                        e["y"] = yy
                    v[f"facing={facing},half={half},hinge={hinge},open={abierta}"] = e
    return {"variants": v}


def estado_trampilla(id):
    giro = {"north": 0, "east": 90, "south": 180, "west": 270}
    v = {}
    for facing, y in giro.items():
        for half, mitad in (("bottom", "abajo"), ("top", "arriba")):
            for abierta in ("false", "true"):
                if abierta == "true":
                    e = {"model": f"darkcraft:block/{id}_abierta"}
                    if y:
                        e["y"] = y
                else:
                    e = {"model": f"darkcraft:block/{id}_{mitad}"}
                v[f"facing={facing},half={half},open={abierta}"] = e
    return {"variants": v}


def losa_caras(t, y0):
    """Una losa de hierba (abajo o arriba): el lado coge la MITAD DE ARRIBA de su textura (asi se ve el fleco)."""
    lados = {c: {"uv": [0, 0, 16, 8], "texture": "#side", "cullface": c} for c in ("north", "south", "west", "east")}
    caras = dict(lados)
    caras["up"] = {"uv": [0, 0, 16, 16], "texture": "#top"} if y0 == 0 else {"uv": [0, 0, 16, 16], "texture": "#top", "cullface": "up"}
    caras["down"] = {"uv": [0, 0, 16, 16], "texture": "#bottom", "cullface": "down"} if y0 == 0 else {"uv": [0, 0, 16, 16], "texture": "#bottom"}
    return {"parent": "minecraft:block/block", "textures": dict(t, particle=t["side"]),
            "elements": [{"from": [0, y0, 0], "to": [16, y0 + 8, 16], "faces": caras}]}


def escribir_capa(m):
    """Las capas de nieve (1-8): la textura del material `textura`; la de 8 es el bloque entero."""
    bid = m["id"]
    tex = f"darkcraft:block/{m['textura']}"
    mb = os.path.join(ASSETS, "models", "block")
    v = {}
    for capas in range(1, 9):
        h = capas * 2
        if capas == 8:
            v["layers=8"] = {"model": f"darkcraft:block/{m['textura']}"}
            continue
        lados = {c: {"uv": [0, 16 - h, 16, 16], "texture": "#texture", "cullface": c} for c in ("north", "south", "west", "east")}
        caras = dict(lados, up={"uv": [0, 0, 16, 16], "texture": "#texture"},
                     down={"uv": [0, 0, 16, 16], "texture": "#texture", "cullface": "down"})
        j(os.path.join(mb, f"{bid}_{h}.json"), {"parent": "minecraft:block/thin_block" if capas == 1 else "minecraft:block/block",
                                               "textures": {"particle": tex, "texture": tex},
                                               "elements": [{"from": [0, 0, 0], "to": [16, h, 16], "faces": caras}]})
        v[f"layers={capas}"] = {"model": f"darkcraft:block/{bid}_{h}"}
    j(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": v})
    j(os.path.join(ASSETS, "models", "item", bid + ".json"), {"parent": f"darkcraft:block/{bid}_2"})
    return [bid]


def cruz(tex, brilla=False):
    """El modelo de una planta en cruz; si brilla (hongos luminosos, raices que relucen), con los dos planos a plena luz y
    sin sombra (como el del juego, pero suyo: el del juego no deja poner la luz)."""
    if not brilla:
        return {"parent": "minecraft:block/cross", "textures": {"cross": tex}, "render_type": "minecraft:cutout"}
    luz = {"block_light": 15, "sky_light": 15, "ambient_occlusion": False}
    els = []
    for a, b, caras in (((0.8, 0, 8), (15.2, 16, 8), ("north", "south")), ((8, 0, 0.8), (8, 16, 15.2), ("west", "east"))):
        els.append({"from": list(a), "to": list(b), "shade": False, "forge_data": dict(luz),
                    "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45, "rescale": True},
                    "faces": {c: {"uv": [0, 0, 16, 16], "texture": "#cross"} for c in caras}})
    return {"ambientocclusion": False, "render_type": "minecraft:cutout", "textures": {"particle": tex, "cross": tex},
            "elements": els}


def cruz_pisada(tex, brilla=False):
    """La planta pisada (respuesta 25: "se dobla y se aplasta al pasar"): los dos planos tumbados 45 grados hacia fuera
    desde la base (uno hacia el sur y otro hacia el oeste; el estado la gira al azar). Si brilla, a plena luz."""
    luz = {"block_light": 15, "sky_light": 15, "ambient_occlusion": False}
    els = []
    for a, b, caras, eje, ang in (((0.8, 0, 8), (15.2, 16, 8), ("north", "south"), "x", 45),
                                  ((8, 0, 0.8), (8, 16, 15.2), ("west", "east"), "z", 45)):
        e = {"from": list(a), "to": list(b), "shade": False,
             "rotation": {"origin": [8, 0, 8], "axis": eje, "angle": ang, "rescale": False},
             "faces": {c: {"uv": [0, 0, 16, 16], "texture": "#cross"} for c in caras}}
        if brilla:
            e["forge_data"] = dict(luz)
        els.append(e)
    return {"ambientocclusion": False, "render_type": "minecraft:cutout", "textures": {"particle": tex, "cross": tex},
            "elements": els}


def estado_liana(modelo):
    """Como la enredadera del juego: un panel en cada cara pegada (y arriba); sin ninguna, en todas."""
    nada = {"east": "false", "north": "false", "south": "false", "up": "false", "west": "false"}
    partes = []
    for lado, rot in (("north", {}), ("east", {"y": 90}), ("south", {"y": 180}), ("west", {"y": 270}), ("up", {"x": 270})):
        a = dict({"model": modelo}, **rot)
        if rot:
            a["uvlock"] = True
        partes.append({"when": {lado: "true"}, "apply": a})
        partes.append({"when": dict(nada), "apply": dict(a)})
    return {"multipart": partes}


def _caja(a, b, tex, caras=("north", "south", "east", "west", "up", "down"), uv=None, rot=None, sombra=True):
    """Un elemento de modelo: una caja de `a` a `b` con la misma textura en las caras dadas."""
    e = {"from": list(a), "to": list(b), "faces": {}}
    for c in caras:
        f = {"texture": tex}
        if uv:
            f["uv"] = uv
        e["faces"][c] = f
    if rot:
        e["rotation"] = rot
    if not sombra:
        e["shade"] = False
    return e


def _llama(cx, y0, cz, ancho, alto, tex="#llama", cruzada=True, rot=None):
    """Una llama: dos planos que se cruzan (en diagonal, o en cruz si `cruzada` es falso), con la textura entera."""
    out = []
    w = ancho / 2
    if cruzada:
        for ang in (45, -45):
            out.append({"from": [cx - w, y0, cz], "to": [cx + w, y0 + alto, cz], "shade": False,
                        "rotation": {"origin": [cx, y0, cz], "axis": "y", "angle": ang},
                        "faces": {"north": {"uv": [0, 0, 16, 16], "texture": tex}, "south": {"uv": [0, 0, 16, 16], "texture": tex}}})
    else:
        a = {"from": [cx - w, y0, cz], "to": [cx + w, y0 + alto, cz], "shade": False,
             "faces": {"north": {"uv": [0, 0, 16, 16], "texture": tex}, "south": {"uv": [0, 0, 16, 16], "texture": tex}}}
        b = {"from": [cx, y0, cz - w], "to": [cx, y0 + alto, cz + w], "shade": False,
             "faces": {"east": {"uv": [0, 0, 16, 16], "texture": tex}, "west": {"uv": [0, 0, 16, 16], "texture": tex}}}
        if rot:
            a["rotation"] = dict(rot)
            b["rotation"] = dict(rot)
        out += [a, b]
    return out


def _vela(x, z, alto, y0=0.0, grueso=2.0):
    """Una vela de pie en (x, z) (la esquina), con su mecha y su llama."""
    g = grueso
    els = [_caja((x, y0, z), (x + g, y0 + alto, z + g), "#cera", uv=[0, 0, g, alto])]
    els.append(_caja((x + g / 2 - 0.25, y0 + alto, z + g / 2 - 0.25), (x + g / 2 + 0.25, y0 + alto + 1, z + g / 2 + 0.25),
                     "#mecha", caras=("north", "south", "east", "west")))
    els += _llama(x + g / 2, y0 + alto + 0.3, z + g / 2, 3.0, 4.5)
    return els


# las velas de cada cuenta (como las del juego): esquina x, z y alto
VELAS = {1: [(7, 7, 7)], 2: [(5, 7, 7), (9, 6, 5)], 3: [(7, 4, 7), (4, 9, 5), (10, 9, 6)],
         4: [(4, 4, 7), (10, 4, 6), (4, 10, 5), (10, 10, 8)]}


def escribir_luz(m):
    """Las luces de la parte 8g: fuego, brasero, velas, candelabros (de pie, de pared y arana), farol y antorcha. Modelos
    escritos caja a caja; la llama de las velas, faroles y antorchas es la `llamita` animada (de su color) en dos planos
    cruzados."""
    bid, f = m["id"], m["formas"]
    bs = os.path.join(ASSETS, "blockstates")
    mb = os.path.join(ASSETS, "models", "block")
    mi = os.path.join(ASSETS, "models", "item")
    c = m.get("color", "natural")
    llamita = f"darkcraft:block/llamita_{'almas' if c == 'almas' else 'natural'}"
    if f == "f":
        for k in range(2):
            j(os.path.join(mb, f"{bid}_{k}.json"), {"parent": "minecraft:block/template_fire_floor",
                                                    "textures": {"fire": f"darkcraft:block/fuego_{c}_{k}"},
                                                    "render_type": "minecraft:cutout"})
        j(os.path.join(bs, bid + ".json"), {"variants": {"": [{"model": f"darkcraft:block/{bid}_0"},
                                                              {"model": f"darkcraft:block/{bid}_1"}]}})
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated",
                                           "textures": {"layer0": f"darkcraft:block/fuego_{c}_0"}})
        return [bid]
    if f == "s":
        t = {"hierro": "darkcraft:block/planchas_hierro", "brasas": f"darkcraft:block/brasas_{c}",
             "fuego": f"darkcraft:block/fuego_{c}_0", "particle": "darkcraft:block/planchas_hierro"}
        els = [_caja(a, b, "#hierro") for a, b in (
            ((2, 0, 2), (4, 9, 4)), ((12, 0, 2), (14, 9, 4)), ((2, 0, 12), (4, 9, 14)), ((12, 0, 12), (14, 9, 14)),
            ((2, 9, 2), (14, 10, 14)), ((1, 9, 1), (15, 13, 2)), ((1, 9, 14), (15, 13, 15)), ((1, 9, 2), (2, 13, 14)),
            ((14, 9, 2), (15, 13, 14)), ((3, 3, 3), (13, 4, 4)), ((3, 3, 12), (13, 4, 13)))]
        els.append(_caja((2, 10, 2), (14, 12, 14), "#brasas", caras=("up",)))
        # el fuego: cuatro planos que se inclinan hacia dentro (como el fuego del juego), dentro del cuenco
        for (eje, pos, ang, cara) in (("x", 9.5, -22.5, "south"), ("x", 6.5, 22.5, "north"),
                                      ("z", 9.5, -22.5, "west"), ("z", 6.5, 22.5, "east")):
            if eje == "x":
                e = {"from": [2, 11.5, pos], "to": [14, 27.5, pos]}
            else:
                e = {"from": [pos, 11.5, 2], "to": [pos, 27.5, 14]}
            e.update({"rotation": {"origin": [8, 11.5, 8], "axis": eje, "angle": ang, "rescale": True}, "shade": False,
                      "faces": {cara: {"uv": [0, 0, 16, 16], "texture": "#fuego"}}})
            els.append(e)
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/block", "textures": t, "elements": els,
                                           "render_type": "minecraft:cutout"})
        j(os.path.join(bs, bid + ".json"), {"variants": {"": {"model": f"darkcraft:block/{bid}"}}})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
        return [bid]
    if f == "v":
        t = {"cera": f"darkcraft:block/cera_{m['cera']}", "mecha": "darkcraft:block/cera_negra", "llama": llamita,
             "particle": f"darkcraft:block/cera_{m['cera']}"}
        v = {}
        for k, velas in VELAS.items():
            els = []
            for (x, z, h) in velas:
                els += _vela(x, z, h)
            j(os.path.join(mb, f"{bid}_{k}.json"), {"parent": "minecraft:block/block", "textures": t, "elements": els,
                                                    "render_type": "minecraft:cutout"})
            v[f"velas={k}"] = {"model": f"darkcraft:block/{bid}_{k}"}
        j(os.path.join(bs, bid + ".json"), {"variants": v})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}_1"})
        return [bid]
    t = {"metal": f"darkcraft:block/{m.get('metal', 'planchas_hierro')}", "cera": "darkcraft:block/cera_blanca",
         "mecha": "darkcraft:block/cera_negra", "llama": llamita, "cadena": f"darkcraft:block/{m.get('cadena', 'cadena_hierro')}",
         "particle": f"darkcraft:block/{m.get('metal', 'planchas_hierro')}"}
    if f == "c":
        els = [_caja(a, b, "#metal") for a, b in (
            ((5, 0, 5), (11, 1, 11)), ((6, 1, 6), (10, 2, 10)), ((7, 2, 7), (9, 11, 9)), ((6.5, 6, 6.5), (9.5, 7, 9.5)),
            ((2, 10, 7.5), (14, 11, 8.5)), ((1.5, 11, 7), (3.5, 12, 9)), ((12.5, 11, 7), (14.5, 12, 9)), ((6.5, 11, 6.5), (9.5, 12, 9.5)))]
        els += _vela(1.75, 7.25, 4, y0=12, grueso=1.5) + _vela(12.75, 7.25, 4, y0=12, grueso=1.5) + _vela(7.25, 7.25, 5, y0=12, grueso=1.5)
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/block", "textures": t, "elements": els,
                                           "render_type": "minecraft:cutout"})
        giro = {"north": 0, "east": 90, "south": 180, "west": 270}
        j(os.path.join(bs, bid + ".json"), {"variants": {f"facing={d}": dict({"model": f"darkcraft:block/{bid}"}, **({"y": y} if y else {}))
                                                         for d, y in giro.items()}})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
        return [bid]
    if f == "p":
        # mirando al norte: la placa contra la pared del sur (z 16)
        els = [_caja(a, b, "#metal") for a, b in (
            ((6, 3, 15), (10, 11, 16)), ((7.5, 5, 10), (8.5, 6, 15)), ((7.5, 5, 10), (8.5, 7, 11)), ((6, 7, 8.5), (10, 8, 12.5)))]
        els += _vela(7.25, 9.75, 5, y0=8, grueso=1.5)
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/block", "textures": t, "elements": els,
                                           "render_type": "minecraft:cutout"})
        giro = {"north": 0, "east": 90, "south": 180, "west": 270}
        j(os.path.join(bs, bid + ".json"), {"variants": {f"facing={d}": dict({"model": f"darkcraft:block/{bid}"}, **({"y": y} if y else {}))
                                                         for d, y in giro.items()}})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
        return [bid]
    if f == "a":
        els = [_caja(a, b, "#metal") for a, b in (
            ((2, 4, 2), (14, 5, 3)), ((2, 4, 13), (14, 5, 14)), ((2, 4, 3), (3, 5, 13)), ((13, 4, 3), (14, 5, 13)),
            ((3, 4, 7.5), (13, 5, 8.5)), ((7.5, 4, 3), (8.5, 5, 13)), ((7, 3, 7), (9, 6, 9)))]
        for (x, z) in ((2.25, 2.25), (12.25, 2.25), (2.25, 12.25), (12.25, 12.25), (7.25, 2.25), (7.25, 12.25),
                       (2.25, 7.25), (12.25, 7.25)):
            els += _vela(x, z, 3, y0=5, grueso=1.5)
        # las cadenas: dos planos cruzados del centro al techo (como la cadena del juego)
        for ang in (45, -45):
            els.append({"from": [6.5, 6, 8], "to": [9.5, 16, 8], "shade": False,
                        "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": ang},
                        "faces": {"north": {"uv": [3, 0, 0, 10], "texture": "#cadena"}, "south": {"uv": [0, 0, 3, 10], "texture": "#cadena"}}})
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/block", "textures": t, "elements": els,
                                           "render_type": "minecraft:cutout"})
        j(os.path.join(bs, bid + ".json"), {"variants": {"": {"model": f"darkcraft:block/{bid}"}}})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
        return [bid]
    if f == "l":
        def farol(dy):
            els = [_caja(a, b, "#metal") for a, b in (
                ((5, dy, 5), (11, dy + 1, 11)), ((5, dy + 1, 5), (6, dy + 7, 6)), ((10, dy + 1, 5), (11, dy + 7, 6)),
                ((5, dy + 1, 10), (6, dy + 7, 11)), ((10, dy + 1, 10), (11, dy + 7, 11)), ((5, dy + 7, 5), (11, dy + 8, 11)),
                ((6, dy + 8, 6), (10, dy + 9, 10)), ((7, dy + 9, 7), (9, dy + 10, 9)),
                ((7.5, dy + 1, 5), (8.5, dy + 7, 5.5)), ((7.5, dy + 1, 10.5), (8.5, dy + 7, 11)),
                ((5, dy + 1, 7.5), (5.5, dy + 7, 8.5)), ((10.5, dy + 1, 7.5), (11, dy + 7, 8.5)))]
            els.append(_caja((7, dy + 1, 7), (9, dy + 3, 9), "#cera"))
            els += _llama(8, dy + 3, 8, 3.5, 4.5)
            return els
        t["cera"] = "darkcraft:block/cera_blanca"
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/block", "textures": t, "elements": farol(0),
                                           "render_type": "minecraft:cutout"})
        colgado = farol(1)
        for ang in (45, -45):
            colgado.append({"from": [6.5, 11, 8], "to": [9.5, 16, 8], "shade": False,
                            "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": ang},
                            "faces": {"north": {"uv": [3, 0, 0, 5], "texture": "#cadena"}, "south": {"uv": [0, 0, 3, 5], "texture": "#cadena"}}})
        j(os.path.join(mb, bid + "_colgado.json"), {"parent": "minecraft:block/block", "textures": t, "elements": colgado,
                                                    "render_type": "minecraft:cutout"})
        v = {}
        for colg in ("false", "true"):
            for agua in ("false", "true"):
                v[f"hanging={colg},waterlogged={agua}"] = {"model": f"darkcraft:block/{bid}" + ("_colgado" if colg == "true" else "")}
        j(os.path.join(bs, bid + ".json"), {"variants": v})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
        return [bid]
    if f == "t":
        t = {"palo": "darkcraft:block/antorcha_palo", "trapo": "darkcraft:block/antorcha_trapo", "llama": llamita,
             "particle": "darkcraft:block/antorcha_palo"}
        de_pie = [_caja((7, 0, 7), (9, 9, 9), "#palo"), _caja((6.5, 8, 6.5), (9.5, 11, 9.5), "#trapo")]
        de_pie += _llama(8, 10.5, 8, 5, 7, cruzada=False)
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/block", "textures": t, "elements": de_pie,
                                           "render_type": "minecraft:cutout", "ambientocclusion": False})
        # de pared (mirando al este: pegada a la pared del oeste, inclinada hacia fuera como la del juego)
        rot = {"origin": [0, 3.5, 8], "axis": "z", "angle": -22.5}
        pared = [_caja((-1, 3.5, 7), (1, 12.5, 9), "#palo", rot=rot), _caja((-1.5, 11.5, 6.5), (1.5, 14.5, 9.5), "#trapo", rot=rot)]
        pared += _llama(0, 14, 8, 5, 7, cruzada=False, rot=rot)
        j(os.path.join(mb, bid + "_pared.json"), {"parent": "minecraft:block/block", "textures": t, "elements": pared,
                                                  "render_type": "minecraft:cutout", "ambientocclusion": False})
        j(os.path.join(bs, bid + ".json"), {"variants": {"": {"model": f"darkcraft:block/{bid}"}}})
        giro = {"east": 0, "south": 90, "west": 180, "north": 270}
        j(os.path.join(bs, bid + "_pared.json"), {"variants": {
            f"facing={d}": dict({"model": f"darkcraft:block/{bid}_pared"}, **({"y": y} if y else {})) for d, y in giro.items()}})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
        return [bid, bid + "_pared"]
    raise ValueError(f)


def _girado(bid, modelo, facing_y=None):
    """El estado de un mueble que mira a un lado (el modelo mira al norte)."""
    giro = facing_y or {"north": 0, "east": 90, "south": 180, "west": 270}
    return {"variants": {f"facing={d}": dict({"model": modelo}, **({"y": y} if y else {})) for d, y in giro.items()}}


# las pilas de libros: cada libro (desde, hasta, giro en y, franja de la tapa)
LIBROS = [((4, 0, 3), (12, 2, 13), 0, 0), ((5, 2, 4), (11, 4, 12), 22.5, 1), ((4, 4, 3), (12, 6, 13), 0, 2),
          ((6, 6, 5), (10, 8, 11), -22.5, 3)]


def escribir_mueble(m):
    """Los muebles de la parte 8h, caja a caja (las texturas de madera son las tablas de la parte 8c)."""
    bid, f = m["id"], m["formas"]
    bs = os.path.join(ASSETS, "blockstates")
    mb = os.path.join(ASSETS, "models", "block")
    mi = os.path.join(ASSETS, "models", "item")
    k = m.get("madera_mueble", "roble")
    tex_madera = f"darkcraft:block/{MADERAS_MUEBLE.get(k, ('madera_gris', ''))[0]}"
    t = {"madera": tex_madera, "particle": tex_madera}

    def modelo(nombre, els, textos=None):
        j(os.path.join(mb, nombre + ".json"), {"parent": "minecraft:block/block", "textures": textos or t, "elements": els})

    if f == "m":
        els = [_caja(a, b, "#madera") for a, b in (
            ((0, 13, 0), (16, 16, 16)), ((1, 0, 1), (3, 13, 3)), ((13, 0, 1), (15, 13, 3)), ((1, 0, 13), (3, 13, 15)),
            ((13, 0, 13), (15, 13, 15)), ((3, 11, 1.5), (13, 13, 2.5)), ((3, 11, 13.5), (13, 13, 14.5)),
            ((1.5, 11, 3), (2.5, 13, 13)), ((13.5, 11, 3), (14.5, 13, 13)))]
        modelo(bid, els)
        j(os.path.join(bs, bid + ".json"), {"variants": {"": {"model": f"darkcraft:block/{bid}"}}})
    elif f == "h":
        els = [_caja(a, b, "#madera") for a, b in (
            ((3, 7, 3), (13, 9, 13)), ((3, 0, 3), (5, 7, 5)), ((11, 0, 3), (13, 7, 5)), ((3, 0, 11), (5, 7, 13)),
            ((11, 0, 11), (13, 7, 13)), ((3, 9, 11), (5, 22, 13)), ((11, 9, 11), (13, 22, 13)),
            ((5, 12, 11.5), (11, 14, 12.5)), ((5, 16, 11.5), (11, 18, 12.5)), ((4.5, 20, 11), (11.5, 22, 13)),
            ((5, 2, 3.5), (11, 3, 4.5)))]
        modelo(bid, els)
        j(os.path.join(bs, bid + ".json"), _girado(bid, f"darkcraft:block/{bid}"))
    elif f == "b":
        els = [_caja(a, b, "#madera") for a, b in (
            ((0, 6, 4), (16, 8, 12)), ((2, 0, 5), (4, 6, 11)), ((12, 0, 5), (14, 6, 11)), ((1.5, 0, 4.5), (4.5, 1, 11.5)),
            ((11.5, 0, 4.5), (14.5, 1, 11.5)), ((4, 2, 7), (12, 3, 9)))]
        modelo(bid, els)
        j(os.path.join(bs, bid + ".json"), _girado(bid, f"darkcraft:block/{bid}"))
    elif f == "k":
        els = [_caja(a, b, "#madera") for a, b in (
            ((4, 8, 4), (12, 10, 12)), ((4.5, 0, 4.5), (6, 8, 6)), ((10, 0, 4.5), (11.5, 8, 6)), ((4.5, 0, 10), (6, 8, 11.5)),
            ((10, 0, 10), (11.5, 8, 11.5)), ((6, 3, 5), (10, 4, 5.5)), ((6, 3, 10.5), (10, 4, 11)))]
        modelo(bid, els)
        j(os.path.join(bs, bid + ".json"), {"variants": {"": {"model": f"darkcraft:block/{bid}"}}})
    elif f == "o":
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/orientable", "textures": {
            "front": f"darkcraft:block/alacena_{k}", "side": tex_madera, "top": tex_madera}})
        j(os.path.join(bs, bid + ".json"), _girado(bid, f"darkcraft:block/{bid}"))
    elif f == "e":
        lados = ["estanteria_vacia"] if bid == "estanteria_vacia" else ["estanteria_polvo"] if bid == "estanteria_polvo" else \
            [f"estanteria_{k}", f"estanteria_{k}_2", f"estanteria_{k}_3"]
        estados = []
        for i, lado in enumerate(lados):
            nm = bid if i == 0 else f"{bid}_{i + 1}"
            j(os.path.join(mb, nm + ".json"), {"parent": "minecraft:block/cube_column",
                                              "textures": {"end": tex_madera, "side": f"darkcraft:block/{lado}"}})
            estados.append({"model": f"darkcraft:block/{nm}"})
        j(os.path.join(bs, bid + ".json"), {"variants": {"": estados if len(estados) > 1 else estados[0]}})
    elif f == "j":
        tl = {"lino": "darkcraft:block/lino", "paja": "darkcraft:block/paja", "particle": "darkcraft:block/paja"}
        els = [_caja((0, 0, 1), (16, 4, 15), "#lino"), _caja((1, 4, 10.5), (15, 6, 14.5), "#lino")]
        els.append(_caja((1, 3.9, 2), (15, 4.1, 9), "#paja", caras=("up",)))
        modelo(bid, els, tl)
        j(os.path.join(bs, bid + ".json"), _girado(bid, f"darkcraft:block/{bid}"))
    elif f == "i":
        tl = {"tapa": "darkcraft:block/libro_tapa", "hojas": "darkcraft:block/libro_hojas", "particle": "darkcraft:block/libro_tapa"}
        v = {}
        for cuantos in range(1, 5):
            els = []
            for (a, b, giro, franja) in LIBROS[:cuantos]:
                uv = [0, 4 * franja, 16, 4 * franja + 4]
                e = {"from": list(a), "to": list(b), "faces": {
                    "up": {"texture": "#tapa", "uv": [0, 4 * franja, 16, 4 * franja + 4]},
                    "down": {"texture": "#tapa", "uv": [0, 4 * franja, 16, 4 * franja + 4]},
                    "west": {"texture": "#tapa", "uv": uv}, "east": {"texture": "#hojas"},
                    "north": {"texture": "#hojas"}, "south": {"texture": "#hojas"}}}
                if giro:
                    e["rotation"] = {"origin": [8, a[1] + 1, 8], "axis": "y", "angle": giro}
                els.append(e)
            modelo(f"{bid}_{cuantos}", els, tl)
            v[f"cuantos={cuantos}"] = {"model": f"darkcraft:block/{bid}_{cuantos}"}
        j(os.path.join(bs, bid + ".json"), {"variants": v})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}_2"})
        return [bid]
    elif f == "r":
        tl = dict(t, hojas="darkcraft:block/libro_hojas", tapa="darkcraft:block/libro_tapa")
        rot = {"origin": [8, 13, 8], "axis": "x", "angle": -22.5}
        els = [_caja(a, b, "#madera") for a, b in (((3, 0, 3), (13, 2, 13)), ((6, 2, 6), (10, 12, 10)), ((5, 11, 5), (11, 12, 11)))]
        els.append(_caja((2, 12, 3), (14, 13.5, 13), "#madera", rot=rot))
        els.append(_caja((1.5, 13.5, 2.5), (14.5, 14.5, 3.5), "#madera", rot=rot))
        libro = _caja((3, 13.5, 4), (13, 14.5, 12), "#hojas", rot=rot)
        libro["faces"]["up"] = {"texture": "#hojas", "uv": [0, 0, 16, 8]}
        els.append(libro)
        els.append(_caja((7.75, 14.5, 4), (8.25, 14.6, 12), "#tapa", caras=("up",), rot=rot))
        modelo(bid, els, tl)
        j(os.path.join(bs, bid + ".json"), _girado(bid, f"darkcraft:block/{bid}"))
    j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
    return [bid]


DECORACION = ("d", "g", "n", "q", "u", "w", "x", "y", "z", "S", "F")


def escribir_deco(m):
    """La decoracion de la parte 8i, caja a caja (lo que mira a un lado se escribe mirando al norte)."""
    bid, f = m["id"], m["formas"]
    bs = os.path.join(ASSETS, "blockstates")
    mb = os.path.join(ASSETS, "models", "block")
    mi = os.path.join(ASSETS, "models", "item")
    B_ = "darkcraft:block/"
    girado = True

    def modelo(els, t, render="minecraft:cutout"):
        d = {"parent": "minecraft:block/block", "textures": t, "elements": els}
        if render:
            d["render_type"] = render
        j(os.path.join(mb, bid + ".json"), d)

    if f == "d":
        k = m["diseno"]
        t = {"arriba": B_ + f"estandarte_{k}_arriba", "abajo": B_ + f"estandarte_{k}_abajo", "barra": B_ + "madera_negra",
             "metal": B_ + "oro_gastado", "particle": B_ + f"estandarte_{k}_arriba"}
        els = [_caja((0.5, 14, 13.5), (15.5, 15, 14.5), "#barra"), _caja((-0.5, 13.5, 13), (1, 15.5, 15), "#metal"),
               _caja((15, 13.5, 13), (16.5, 15.5, 15), "#metal"), _caja((7.5, 14.5, 14.5), (8.5, 16, 16), "#barra")]
        for (y0, y1, tex, uv) in ((0, 14, "#arriba", [0, 2, 16, 16]), (-16, 0, "#abajo", [0, 0, 16, 16])):
            els.append({"from": [1, y0, 14.2], "to": [15, y1, 14.2], "shade": True,
                        "faces": {"north": {"uv": uv, "texture": tex}, "south": {"uv": [uv[2], uv[1], uv[0], uv[3]], "texture": tex}}})
        modelo(els, t)
    elif f == "g":
        k = m["diseno"]
        t = {"tapiz": B_ + f"tapiz_{k}", "particle": B_ + f"tapiz_{k}"}
        els = [{"from": [0, 0, 15.2], "to": [16, 16, 16], "faces": {
            "north": {"texture": "#tapiz"}, "up": {"texture": "#tapiz", "uv": [0, 0, 16, 1]},
            "down": {"texture": "#tapiz", "uv": [0, 15, 16, 16]}, "east": {"texture": "#tapiz", "uv": [0, 0, 1, 16]},
            "west": {"texture": "#tapiz", "uv": [15, 0, 16, 16]}}}]
        modelo(els, t, None)
    elif f == "n":
        t = {"hueso": B_ + "hueso", "cara": B_ + "calavera_cara", "particle": B_ + "hueso"}
        craneo = _caja((4.5, 1.5, 5), (11.5, 7.5, 11.5), "#hueso")
        craneo["faces"]["north"] = {"texture": "#cara"}
        els = [craneo, _caja((5.5, 0, 5.2), (10.5, 1.5, 9.5), "#hueso")]
        mand = _caja((5.5, 0, 5), (10.5, 1.5, 5.6), "#cara", caras=("north",), uv=[3, 13, 13, 16])
        els.append(mand)
        modelo(els, t, None)
    elif f == "q":
        girado = False
        t = {"hueso": B_ + "hueso", "cara": B_ + "calavera_cara", "particle": B_ + "hueso"}
        els = []
        for (a, b, ang) in (((2, 0, 4), (13, 1.2, 5.2), 22.5), ((3, 0, 10), (14, 1.2, 11.2), -22.5), ((7, 1, 2), (8.2, 2.2, 14), 45),
                            ((4, 1.2, 6), (12, 2.4, 7.2), -45), ((2, 0, 7), (10, 1, 8), 0), ((9, 0.5, 3), (10.2, 1.7, 12), 22.5)):
            e = _caja(a, b, "#hueso")
            if ang:
                e["rotation"] = {"origin": [8, a[1], 8], "axis": "y", "angle": ang}
            els.append(e)
            # las cabezas del hueso (un nudo en cada punta)
        cr = _caja((9, 0, 8.5), (13, 3.6, 12.5), "#hueso")
        cr["faces"]["north"] = {"texture": "#cara"}
        cr["rotation"] = {"origin": [11, 0, 10.5], "axis": "y", "angle": 22.5}
        els.append(cr)
        modelo(els, t, None)
    elif f == "u":
        girado = False
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/cross", "textures": {"cross": B_ + "telarana"},
                                           "render_type": "minecraft:cutout"})
    elif f in ("w", "x"):
        t = {"piedra": B_ + "lapida", "base": B_ + "sillar_gris", "particle": B_ + "lapida"}
        if f == "w":
            els = [_caja((2, 0, 6), (14, 1.5, 10), "#base"), _caja((3, 1.5, 7), (13, 12, 9), "#piedra"),
                   _caja((4, 12, 7), (12, 13, 9), "#piedra"), _caja((5.5, 13, 7), (10.5, 14, 9), "#piedra")]
            els[1]["faces"]["north"] = {"texture": "#piedra", "uv": [2, 4, 14, 16]}
            els[1]["faces"]["south"] = {"texture": "#piedra", "uv": [2, 4, 14, 16]}
        else:
            els = [_caja((4, 0, 5), (12, 1.5, 11), "#base"), _caja((6.5, 1.5, 7), (9.5, 16, 9), "#piedra"),
                   _caja((3, 9, 7), (13, 12, 9), "#piedra"), _caja((5, 13, 6.5), (11, 14, 9.5), "#piedra", caras=("up", "down"))]
        modelo(els, t, None)
    elif f == "y":
        t = {"madera": B_ + "madera_negra", "hierro": B_ + "planchas_hierro", "particle": B_ + "madera_negra"}
        els = [_caja((3.5, 0, 10), (12.5, 18, 15), "#madera"), _caja((2.5, 18, 10), (13.5, 26, 15), "#madera"),
               _caja((4, 26, 10), (12, 30, 15), "#madera"), _caja((7, 6, 9.5), (9, 24, 10), "#hierro"),
               _caja((4.5, 17, 9.5), (11.5, 19, 10), "#hierro")]
        for (a, b) in (((3, 4, 9.6), (4.5, 5.5, 10)), ((11.5, 4, 9.6), (13, 5.5, 10)), ((2, 22, 9.6), (3.5, 23.5, 10)),
                       ((12.5, 22, 9.6), (14, 23.5, 10))):
            els.append(_caja(a, b, "#hierro"))
        modelo(els, t, None)
    elif f == "z":
        t = {"piedra": B_ + "roca_oscura", "ojo": B_ + "brasas_sangre", "particle": B_ + "roca_oscura"}
        els = [_caja((3, 0, 5), (13, 2, 15), "#piedra"), _caja((4, 2, 5.5), (6.5, 6.5, 9), "#piedra"),
               _caja((9.5, 2, 5.5), (12, 6.5, 9), "#piedra"),
               _caja((5, 3, 8), (11, 11, 14.5), "#piedra", rot={"origin": [8, 3, 11], "axis": "x", "angle": 22.5}),
               _caja((5.5, 8, 3), (10.5, 13, 8), "#piedra"), _caja((6.5, 8, 2), (9.5, 10.5, 3), "#piedra"),
               _caja((6, 13, 5), (7, 15, 6), "#piedra"), _caja((9, 13, 5), (10, 15, 6), "#piedra"),
               _caja((1.5, 6, 10), (5, 15, 14), "#piedra", rot={"origin": [5, 6, 12], "axis": "z", "angle": 22.5}),
               _caja((11, 6, 10), (14.5, 15, 14), "#piedra", rot={"origin": [11, 6, 12], "axis": "z", "angle": -22.5}),
               _caja((6.2, 11, 2.95), (7.4, 12, 3), "#ojo", caras=("north",)), _caja((8.6, 11, 2.95), (9.8, 12, 3), "#ojo", caras=("north",))]
        modelo(els, t, None)
    elif f == "S":
        t = {"marmol": B_ + "marmol_blanco", "base": B_ + "marmol_negro", "particle": B_ + "marmol_blanco"}
        els = [_caja((4, 0, 4), (12, 1.5, 12), "#base"), _caja((5, 1.5, 5), (11, 5, 11), "#base"), _caja((4.5, 5, 4.5), (11.5, 6, 11.5), "#base"),
               _caja((3, 6, 5.5), (13, 10, 10.5), "#marmol"), _caja((7, 10, 7), (9, 11, 9), "#marmol"),
               _caja((5.5, 11, 5.5), (10.5, 16, 10.5), "#marmol"), _caja((7.5, 12.5, 5), (8.5, 14, 5.5), "#marmol")]
        modelo(els, t, None)
    elif f == "F":
        girado = False
        t = {"barras": B_ + "barrotes", "hierro": B_ + "planchas_hierro", "cadena": B_ + "cadena_hierro", "hueso": B_ + "hueso",
             "cara": B_ + "calavera_cara", "particle": B_ + "planchas_hierro"}
        els = [_caja((3, 0.5, 3), (13, 1.5, 13), "#hierro"), _caja((3, 13, 3), (13, 14, 13), "#hierro"),
               _caja((5, 14, 5), (11, 15, 11), "#hierro")]
        for (a, b, caras) in (((3, 1.5, 3), (13, 13, 3), ("north", "south")), ((3, 1.5, 13), (13, 13, 13), ("north", "south")),
                              ((3, 1.5, 3), (3, 13, 13), ("east", "west")), ((13, 1.5, 3), (13, 13, 13), ("east", "west"))):
            els.append({"from": list(a), "to": list(b), "faces": {c: {"texture": "#barras", "uv": [0, 0, 16, 16]} for c in caras}})
        for ang in (45, -45):
            els.append({"from": [6.5, 15, 8], "to": [9.5, 16, 8], "shade": False,
                        "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": ang},
                        "faces": {"north": {"uv": [3, 0, 0, 1], "texture": "#cadena"}, "south": {"uv": [0, 0, 3, 1], "texture": "#cadena"}}})
        cr = _caja((6, 1.5, 6), (9, 4.5, 9), "#hueso")
        cr["faces"]["north"] = {"texture": "#cara"}
        els.append(cr)
        els.append(_caja((8, 1.5, 9), (12, 2.5, 10), "#hueso", rot={"origin": [10, 2, 9.5], "axis": "y", "angle": 22.5}))
        modelo(els, t)
    if girado:
        j(os.path.join(bs, bid + ".json"), _girado(bid, f"darkcraft:block/{bid}"))
    else:
        j(os.path.join(bs, bid + ".json"), {"variants": {"": {"model": f"darkcraft:block/{bid}"}}})
    if f == "u":
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": B_ + "telarana"}})
    elif f == "d":
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": B_ + f"estandarte_{m['diseno']}_arriba"}})
    else:
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
    return [bid]


def escribir_vidrio(m):
    """Vidrio: el bloque (translucido) y, si lleva J, su panel (como el panel de vidrio del juego: poste, lados y sin
    lado, con el canto `<id>_borde`)."""
    bid = m["id"]
    tex = f"darkcraft:block/{bid}"
    bs = os.path.join(ASSETS, "blockstates")
    mb = os.path.join(ASSETS, "models", "block")
    mi = os.path.join(ASSETS, "models", "item")
    j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/cube_all", "textures": {"all": tex},
                                       "render_type": "minecraft:translucent"})
    j(os.path.join(bs, bid + ".json"), {"variants": {"": {"model": f"darkcraft:block/{bid}"}}})
    j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
    ids = [bid]
    if "J" in m["formas"]:
        p = bid + "_panel"
        t = {"pane": tex, "edge": tex + "_borde"}
        for suf in ("post", "side", "side_alt", "noside", "noside_alt"):
            j(os.path.join(mb, f"{p}_{suf}.json"), {"parent": f"minecraft:block/template_glass_pane_{suf}", "textures": t,
                                                     "render_type": "minecraft:translucent"})
        md = lambda suf: f"darkcraft:block/{p}_{suf}"
        j(os.path.join(bs, p + ".json"), {"multipart": [
            {"apply": {"model": md("post")}},
            {"when": {"north": "true"}, "apply": {"model": md("side")}},
            {"when": {"east": "true"}, "apply": {"model": md("side"), "y": 90}},
            {"when": {"south": "true"}, "apply": {"model": md("side_alt")}},
            {"when": {"west": "true"}, "apply": {"model": md("side_alt"), "y": 90}},
            {"when": {"north": "false"}, "apply": {"model": md("noside")}},
            {"when": {"east": "false"}, "apply": {"model": md("noside_alt")}},
            {"when": {"south": "false"}, "apply": {"model": md("noside_alt"), "y": 90}},
            {"when": {"west": "false"}, "apply": {"model": md("noside"), "y": 270}}]})
        j(os.path.join(mi, p + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": tex}})
        ids.append(p)
    return ids


def escribir_reja(m):
    """Una reja: los modelos de los barrotes del juego con nuestra textura (barras en las columnas 2-3, 7-8 y 12-13)."""
    bid = m["id"]
    tex = f"darkcraft:block/{bid}"
    mb = os.path.join(ASSETS, "models", "block")
    for suf in ("post_ends", "post", "cap", "cap_alt", "side", "side_alt"):
        j(os.path.join(mb, f"{bid}_{suf}.json"), {"parent": f"minecraft:block/iron_bars_{suf}",
                                                   "textures": {"bars": tex, "edge": tex, "particle": tex},
                                                   "render_type": "minecraft:cutout_mipped"})
    md = lambda suf: f"darkcraft:block/{bid}_{suf}"
    nada = {"east": "false", "north": "false", "south": "false", "west": "false"}
    j(os.path.join(ASSETS, "blockstates", bid + ".json"), {"multipart": [
        {"apply": {"model": md("post_ends")}},
        {"when": dict(nada), "apply": {"model": md("post")}},
        {"when": dict(nada, north="true"), "apply": {"model": md("cap")}},
        {"when": dict(nada, east="true"), "apply": {"model": md("cap"), "y": 90}},
        {"when": dict(nada, south="true"), "apply": {"model": md("cap_alt")}},
        {"when": dict(nada, west="true"), "apply": {"model": md("cap_alt"), "y": 90}},
        {"when": {"north": "true"}, "apply": {"model": md("side")}},
        {"when": {"east": "true"}, "apply": {"model": md("side"), "y": 90}},
        {"when": {"south": "true"}, "apply": {"model": md("side_alt")}},
        {"when": {"west": "true"}, "apply": {"model": md("side_alt"), "y": 90}}]})
    j(os.path.join(ASSETS, "models", "item", bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": tex}})
    return [bid]


def escribir_tronco(m):
    """Un tronco con eje: un modelo por cada variante de su corteza (de pie, girado al azar; tumbado)."""
    bid = m["id"]
    c = POR_ID[m["lado_de"]]
    tapa = f"darkcraft:block/{bid}_tapa"
    mb = os.path.join(ASSETS, "models", "block")
    de_pie, en_z, en_x = [], [], []
    for i, n in enumerate(nombres(c)):
        nm = bid if i == 0 else f"{bid}_{i + 1}"
        t = {"end": tapa, "side": f"darkcraft:block/{n}"}
        j(os.path.join(mb, nm + ".json"), {"parent": "minecraft:block/cube_column", "textures": t})
        j(os.path.join(mb, nm + "_tumbado.json"), {"parent": "minecraft:block/cube_column_horizontal", "textures": t})
        for giro in (0, 90, 180, 270):
            e = {"model": f"darkcraft:block/{nm}"}
            if giro:
                e["y"] = giro
            de_pie.append(e)
        en_z.append({"model": f"darkcraft:block/{nm}_tumbado", "x": 90})
        en_x.append({"model": f"darkcraft:block/{nm}_tumbado", "x": 90, "y": 90})
    j(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": {"axis=y": de_pie, "axis=z": en_z, "axis=x": en_x}})
    j(os.path.join(ASSETS, "models", "item", bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
    return [bid]


# los bultos de cada modelo de racimo (en dieciseisavos)
RACIMOS = [
    [[2, 3, 2, 12, 12, 12], [6, 7, 5, 15, 15, 14], [1, 1, 7, 9, 9, 15], [7, 1, 1, 14, 7, 8]],
    [[3, 1, 3, 13, 10, 13], [1, 6, 1, 10, 15, 10], [8, 5, 7, 15, 13, 15]],
    [[4, 4, 1, 14, 13, 10], [1, 2, 6, 10, 11, 15], [6, 8, 6, 13, 15, 13], [9, 1, 9, 15, 6, 15]],
]


def escribir_racimo(m):
    """Un racimo de hojas: tres modelos de bultos (cada uno en cuatro giros), con la textura de sus hojas."""
    bid = m["id"]
    h = POR_ID[m["lado_de"]]
    tex = f"darkcraft:block/{h['id']}"
    mb = os.path.join(ASSETS, "models", "block")
    estados = []
    for i, bultos in enumerate(RACIMOS):
        nm = bid if i == 0 else f"{bid}_{i + 1}"
        elementos = [{"from": b[:3], "to": b[3:], "faces": {c: {"texture": "#hojas"} for c in
                                                             ("north", "south", "east", "west", "up", "down")}}
                     for b in bultos]
        j(os.path.join(mb, nm + ".json"), {"parent": "minecraft:block/block", "render_type": "minecraft:cutout_mipped",
                                          "textures": {"hojas": tex, "particle": tex}, "elements": elementos})
        for giro in (0, 90, 180, 270):
            e = {"model": f"darkcraft:block/{nm}"}
            if giro:
                e["y"] = giro
            estados.append(e)
    j(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": {"": estados}})
    j(os.path.join(ASSETS, "models", "item", bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
    return [bid]


def escribir_rama(m, g=4):
    """Una rama (como la planta de coro): el nudo del centro (8 x 8 x 8) siempre y un brazo hacia cada cara unida. El brazo
    se escribe mirando al norte y se gira; sus lados de la izquierda y la derecha llevan la corteza tumbada (la veta a lo
    largo del brazo) y arriba y abajo la de siempre; la testa del tronco de su arbol solo en el modelo del inventario."""
    bid = m["id"]
    sp = m["lado_de"][len("corteza_"):]
    t = {"corteza": f"darkcraft:block/{m['lado_de']}", "corteza_h": f"darkcraft:block/rama_{sp}_h",
         "testa": f"darkcraft:block/tronco_{sp}_tapa", "particle": f"darkcraft:block/{m['lado_de']}"}
    mb = os.path.join(ASSETS, "models", "block")
    a, b = 8 - g, 8 + g
    caras_centro = {c: {"texture": "#corteza"} for c in ("north", "south", "east", "west", "up", "down")}
    j(os.path.join(mb, bid + "_centro.json"), {"parent": "minecraft:block/block", "textures": t,
                                               "elements": [{"from": [a, a, a], "to": [b, b, b], "faces": caras_centro}]})
    # (la punta del brazo con corteza: solo se ve donde la rama se une a otra mas fina o a hojas: un reborde de corteza)
    brazo = {"north": {"texture": "#corteza", "uv": [a, a, b, b], "cullface": "north"},
             "east": {"texture": "#corteza_h"}, "west": {"texture": "#corteza_h"},
             "up": {"texture": "#corteza"}, "down": {"texture": "#corteza"}}
    j(os.path.join(mb, bid + "_brazo.json"), {"parent": "minecraft:block/block", "textures": t,
                                              "elements": [{"from": [a, a, 0], "to": [b, b, a], "faces": brazo}]})
    inv = {"north": {"texture": "#testa", "uv": [a, a, b, b]}, "south": {"texture": "#testa", "uv": [a, a, b, b]},
           "east": {"texture": "#corteza_h"}, "west": {"texture": "#corteza_h"},
           "up": {"texture": "#corteza"}, "down": {"texture": "#corteza"}}
    j(os.path.join(mb, bid + "_inventario.json"), {"parent": "minecraft:block/block", "textures": t,
                                                   "elements": [{"from": [a, a, 0], "to": [b, b, 16], "faces": inv}]})
    partes = [{"apply": {"model": f"darkcraft:block/{bid}_centro"}}]
    for lado, rot in (("north", {}), ("east", {"y": 90}), ("south", {"y": 180}), ("west", {"y": 270}), ("up", {"x": 270}),
                      ("down", {"x": 90})):
        partes.append({"when": {lado: "true"}, "apply": dict({"model": f"darkcraft:block/{bid}_brazo"}, **rot)})
    j(os.path.join(ASSETS, "blockstates", bid + ".json"), {"multipart": partes})
    j(os.path.join(ASSETS, "models", "item", bid + ".json"), {"parent": f"darkcraft:block/{bid}_inventario"})
    return [bid]


def escribir_material(m):
    bid = m["id"]
    tex = f"darkcraft:block/{bid}"
    bs = os.path.join(ASSETS, "blockstates")
    mb = os.path.join(ASSETS, "models", "block")
    mi = os.path.join(ASSETS, "models", "item")
    ids = []
    if "C" in m["formas"] and m.get("lado_de"):
        return escribir_tronco(m)
    if m["formas"] in ("f", "s", "v", "c", "p", "a", "l", "t"):
        return escribir_luz(m)
    if m["formas"] in ("m", "h", "b", "k", "o", "e", "j", "i", "r"):
        return escribir_mueble(m)
    if m["formas"] in DECORACION:
        return escribir_deco(m)
    if m["formas"] in VIVOS:
        return escribir_vivo(m)
    if m["formas"] in OBRAS:
        return escribir_obra(m)
    if m["formas"] == "%":
        return escribir_adorno(m)
    if m["formas"] == "(":
        return escribir_valla_troncos(m)
    if m["formas"] == ")":
        return escribir_puerta_herrada(m)
    if m["formas"] in ("?", "|"):
        return escribir_copia(m)
    if m["formas"] == "$":
        return escribir_doble(m)
    if m["formas"] == "@":
        return escribir_encharcado(m)
    if m["formas"] == "*":
        return escribir_talla(m)
    if "W" in m["formas"]:
        return escribir_vidrio(m)
    if m["formas"] == "I":
        return escribir_reja(m)
    if m["formas"] == "Z":
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/chain", "textures": {"all": tex, "particle": tex},
                                           "render_type": "minecraft:cutout"})
        j(os.path.join(bs, bid + ".json"), {"variants": {
            "axis=x": {"model": f"darkcraft:block/{bid}", "x": 90, "y": 90},
            "axis=y": {"model": f"darkcraft:block/{bid}"},
            "axis=z": {"model": f"darkcraft:block/{bid}", "x": 90}}})
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": f"darkcraft:item/{bid}"}})
        return [bid]
    if m["formas"] in GRUESOS:
        return escribir_rama(m, GRUESOS[m["formas"]])
    if m["formas"] == "K":
        return escribir_racimo(m)
    if "O" in m["formas"]:
        modelos = []
        for n in nombres(m):
            j(os.path.join(mb, n + ".json"), {"parent": "minecraft:block/cube_all", "textures": {"all": f"darkcraft:block/{n}"},
                                             "render_type": "minecraft:cutout_mipped"})
            modelos.append({"model": f"darkcraft:block/{n}"})
        j(os.path.join(bs, bid + ".json"), {"variants": {"": modelos}})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
        return [bid]
    if "G" in m["formas"]:
        for suf in ("", "_punta"):
            j(os.path.join(mb, bid + suf + ".json"), cruz(tex + suf, m.get("brilla")))
        j(os.path.join(bs, bid + ".json"), {"variants": {"punta=false": {"model": f"darkcraft:block/{bid}"},
                                                         "punta=true": {"model": f"darkcraft:block/{bid}_punta"}}})
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": tex + "_punta"}})
        return [bid]
    if "Y" in m["formas"]:
        # como la enredadera del juego (sin tinte)
        j(os.path.join(mb, bid + ".json"), {"ambientocclusion": False, "textures": {"particle": tex, "vine": tex},
                                           "render_type": "minecraft:cutout",
                                           "elements": [{"from": [0, 0, 0.8], "to": [16, 16, 0.8], "shade": False, "faces": {
                                               "north": {"uv": [16, 0, 0, 16], "texture": "#vine"},
                                               "south": {"uv": [0, 0, 16, 16], "texture": "#vine"}}}]})
        j(os.path.join(bs, bid + ".json"), estado_liana(f"darkcraft:block/{bid}"))
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": tex}})
        return [bid]
    if "A" in m["formas"] and m.get("fina"):
        # (parte 11b: el polvo: un velo translucido a ras del suelo, sin cantos)
        j(os.path.join(mb, bid + ".json"), {"ambientocclusion": False, "render_type": "minecraft:translucent",
                                           "textures": {"particle": tex, "capa": tex},
                                           "elements": [{"from": [0, 0.1, 0], "to": [16, 0.1, 16], "shade": False, "faces": {
                                               "up": {"uv": [0, 0, 16, 16], "texture": "#capa"}}}]})
        j(os.path.join(bs, bid + ".json"), {"variants": {"": [dict({"model": f"darkcraft:block/{bid}"}, **({"y": g} if g else {}))
                                                              for g in (0, 90, 180, 270)]}})
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": tex}})
        return [bid]
    if "A" in m["formas"]:
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/carpet", "textures": {"wool": tex},
                                           "render_type": "minecraft:cutout"})
        j(os.path.join(bs, bid + ".json"), {"variants": {"": [dict({"model": f"darkcraft:block/{bid}"}, **({"y": g} if g else {}))
                                                              for g in (0, 90, 180, 270)]}})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
        return [bid]
    if "C" in m["formas"]:
        lado, tapa = tex + "_lado", tex + "_tapa"
        j(os.path.join(mb, bid + ".json"), {"parent": "minecraft:block/cube_column", "textures": {"end": tapa, "side": lado}})
        j(os.path.join(mb, bid + "_tumbada.json"), {"parent": "minecraft:block/cube_column_horizontal", "textures": {"end": tapa, "side": lado}})
        j(os.path.join(bs, bid + ".json"), {"variants": {
            "axis=y": {"model": f"darkcraft:block/{bid}"},
            "axis=z": {"model": f"darkcraft:block/{bid}_tumbada", "x": 90},
            "axis=x": {"model": f"darkcraft:block/{bid}_tumbada", "x": 90, "y": 90}}})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
        return [bid]
    if "N" in m["formas"]:
        return escribir_capa(m)
    if m["formas"] == "~":
        # a ras del agua (como el nenufar del juego), por las dos caras, girado al azar
        j(os.path.join(mb, bid + ".json"), {"ambientocclusion": False, "render_type": "minecraft:cutout",
                                           "textures": {"particle": tex, "hoja": tex},
                                           "elements": [{"from": [0, 0.25, 0], "to": [16, 0.25, 16], "faces": {
                                               "up": {"uv": [0, 0, 16, 16], "texture": "#hoja"},
                                               "down": {"uv": [0, 16, 16, 0], "texture": "#hoja"}}}]})
        j(os.path.join(bs, bid + ".json"), {"variants": {"": [dict({"model": f"darkcraft:block/{bid}"}, **({"y": g} if g else {}))
                                                              for g in (0, 90, 180, 270)]}})
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": tex}})
        return [bid]
    if "X" in m["formas"]:
        j(os.path.join(mb, bid + ".json"), cruz(tex, m.get("brilla")))
        j(os.path.join(mb, bid + "_pisada.json"), cruz_pisada(tex, m.get("brilla")))
        # pisada (respuesta 25): tumbada hacia un lado al azar
        j(os.path.join(bs, bid + ".json"), {"variants": {
            "pisada=false": {"model": f"darkcraft:block/{bid}"},
            "pisada=true": [dict({"model": f"darkcraft:block/{bid}_pisada"}, **({"y": g} if g else {})) for g in (0, 90, 180, 270)]}})
        j(os.path.join(mi, bid + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": tex}})
        return [bid]
    pesos = m.get("pesos")
    enteros = []
    for i, n in enumerate(nombres(m)):
        for giro in ((0, 90, 180, 270) if m.get("girar") else (0,)):
            e = {"model": f"darkcraft:block/{n}"}
            if giro:
                e["y"] = giro
            if pesos:
                e["weight"] = pesos[i]
            enteros.append(e)
    if "B" in m["formas"] or "H" in m["formas"]:
        for n in nombres(m):
            if m.get("caras"):
                mod = {"parent": "minecraft:block/cube_bottom_top", "textures": {
                    "top": f"darkcraft:block/{n}_arriba", "side": f"darkcraft:block/{n}_lado",
                    "bottom": f"darkcraft:block/{m['abajo']}"}}
            else:
                mod = {"parent": "minecraft:block/cube_all", "textures": {"all": f"darkcraft:block/{n}"}}
            if "H" in m["formas"]:
                mod["render_type"] = "minecraft:translucent"
            j(os.path.join(mb, n + ".json"), mod)
        j(os.path.join(bs, bid + ".json"), {"variants": {"": enteros if len(enteros) > 1 else enteros[0]}})
        j(os.path.join(mi, bid + ".json"), {"parent": f"darkcraft:block/{bid}"})
        ids.append(bid)
    if "E" in m["formas"]:
        e = bid + "_escalera"
        if m.get("caras"):
            # la escalera de hierba (parte 10a): arriba la hierba, abajo la tierra y en los lados el fleco debajo de cada
            # escalon (la mitad de arriba de la textura del lado, como la losa)
            t = {"top": tex + "_arriba", "side": tex + "_lado", "bottom": f"darkcraft:block/{m['abajo']}"}
            for sufijo, modelo in escaleras_caras(t).items():
                j(os.path.join(mb, e + sufijo + ".json"), modelo)
        else:
            t = {"bottom": tex, "top": tex, "side": tex}
            j(os.path.join(mb, e + ".json"), {"parent": "minecraft:block/stairs", "textures": t})
            j(os.path.join(mb, e + "_interior.json"), {"parent": "minecraft:block/inner_stairs", "textures": t})
            j(os.path.join(mb, e + "_exterior.json"), {"parent": "minecraft:block/outer_stairs", "textures": t})
        j(os.path.join(bs, e + ".json"), estado_escalera(f"darkcraft:block/{e}"))
        j(os.path.join(mi, e + ".json"), {"parent": f"darkcraft:block/{e}"})
        ids.append(e)
    if "/" in m["formas"]:
        # la rampa (parte 10a): el modelo lo hace el cliente (ModeloRampa, cargador darkcraft:rampa) con la forma (recta,
        # interior, exterior) y sus texturas; una por variante, al azar en cada sitio
        r = bid + "_rampa"
        bases = []
        for n in nombres(m):
            if m.get("caras"):
                t = {"arriba": f"darkcraft:block/{n}_arriba", "lado": f"darkcraft:block/{n}_lado",
                     "diagonal": f"darkcraft:block/{n}_rampa", "abajo": f"darkcraft:block/{m['abajo']}",
                     "particle": f"darkcraft:block/{n}_lado"}
            else:
                t = {k: f"darkcraft:block/{n}" for k in ("arriba", "lado", "diagonal", "abajo", "particle")}
            for forma, suf in (("recta", ""), ("interior", "_interior"), ("exterior", "_exterior")):
                j(os.path.join(mb, f"{n}_rampa{suf}.json"), {"parent": "minecraft:block/block", "loader": "darkcraft:rampa",
                                                             "forma": forma, "textures": t})
            bases.append(f"darkcraft:block/{n}_rampa")
        j(os.path.join(bs, r + ".json"), estado_rampa(bases))
        j(os.path.join(mi, r + ".json"), {"parent": f"darkcraft:block/{nombres(m)[0]}_rampa"})
        ids.append(r)
    if "<" in m["formas"] or ">" in m["formas"]:
        ids += escribir_tejado(m)
    if "L" in m["formas"] and m.get("caras"):
        l = bid + "_losa"
        t = {"top": tex + "_arriba", "side": tex + "_lado", "bottom": f"darkcraft:block/{m['abajo']}"}
        j(os.path.join(mb, l + ".json"), losa_caras(t, 0))
        j(os.path.join(mb, l + "_arriba.json"), losa_caras(t, 8))
        j(os.path.join(bs, l + ".json"), {"variants": {
            "type=bottom": {"model": f"darkcraft:block/{l}"},
            "type=top": {"model": f"darkcraft:block/{l}_arriba"},
            "type=double": enteros if len(enteros) > 1 else enteros[0]}})
        j(os.path.join(mi, l + ".json"), {"parent": f"darkcraft:block/{l}"})
        ids.append(l)
    elif "L" in m["formas"]:
        l = bid + "_losa"
        t = {"bottom": tex, "top": tex, "side": tex}
        j(os.path.join(mb, l + ".json"), {"parent": "minecraft:block/slab", "textures": t})
        j(os.path.join(mb, l + "_arriba.json"), {"parent": "minecraft:block/slab_top", "textures": t})
        j(os.path.join(bs, l + ".json"), {"variants": {
            "type=bottom": {"model": f"darkcraft:block/{l}"},
            "type=top": {"model": f"darkcraft:block/{l}_arriba"},
            "type=double": enteros if len(enteros) > 1 else enteros[0]}})
        j(os.path.join(mi, l + ".json"), {"parent": f"darkcraft:block/{l}"})
        ids.append(l)
    if "M" in m["formas"]:
        w = bid + "_muro"
        t = {"wall": tex}
        j(os.path.join(mb, w + "_poste.json"), {"parent": "minecraft:block/template_wall_post", "textures": t})
        j(os.path.join(mb, w + "_lado.json"), {"parent": "minecraft:block/template_wall_side", "textures": t})
        j(os.path.join(mb, w + "_lado_alto.json"), {"parent": "minecraft:block/template_wall_side_tall", "textures": t})
        j(os.path.join(mb, w + "_inventario.json"), {"parent": "minecraft:block/wall_inventory", "textures": t})
        j(os.path.join(bs, w + ".json"), estado_muro(w))
        j(os.path.join(mi, w + ".json"), {"parent": f"darkcraft:block/{w}_inventario"})
        ids.append(w)
    # (parte 12g: la valla y la cancela de cada madera, hechas en Blender —`tools/blender/vallas3d.py`—: los postes y
    # largueros con la madera a lo largo, `<id>_poste`, y la testa, `<id>_poste_tapa`; los herrajes de hierro)
    tv = {"madera": f"darkcraft:block/{bid}_poste", "madera_tapa": f"darkcraft:block/{bid}_poste_tapa",
          "clavo": "darkcraft:block/hierro_forjado", "particle": tex}
    if "V" in m["formas"]:
        v = bid + "_valla"
        for k in range(2):
            j(os.path.join(mb, f"{v}_poste_{k}.json"), modelo_poligonos(valla_caras(f"tablas_poste_{k}"), tv))
            j(os.path.join(mb, f"{v}_lado_{k}.json"), modelo_poligonos(valla_caras(f"tablas_lado_{k}", lado=True), tv))
        lado = valla_caras("tablas_lado_0", lado=True)
        j(os.path.join(mb, v + "_inventario.json"),
          modelo_poligonos(valla_caras("tablas_poste_0") + lado + media_vuelta(lado), tv, display=DISPLAY_VALLA))
        j(os.path.join(bs, v + ".json"), estado_valla_blender(v, ["_poste_0", "_poste_1"], [("_lado_0", 3), ("_lado_1", 1)]))
        j(os.path.join(mi, v + ".json"), {"parent": f"darkcraft:block/{v}_inventario"})
        ids.append(v)
    if "P" in m["formas"]:
        c = bid + "_cancela"
        for suf in ("", "_abierta", "_muro", "_muro_abierta"):
            j(os.path.join(mb, c + suf + ".json"),
              modelo_poligonos(valla_caras("cancela" + suf), tv, display=DISPLAY_CANCELA if not suf else None))
        j(os.path.join(bs, c + ".json"), estado_cancela(c))
        j(os.path.join(mi, c + ".json"), {"parent": f"darkcraft:block/{c}"})
        ids.append(c)
    if "D" in m["formas"]:
        d = bid + "_puerta"
        t = {"bottom": tex + "_puerta_abajo", "top": tex + "_puerta_arriba"}
        for mitad, en in (("abajo", "bottom"), ("arriba", "top")):
            for lado, en_l in (("izq", "left"), ("der", "right")):
                for suf in ("", "_abierta"):
                    padre = f"minecraft:block/door_{en}_{en_l}" + ("_open" if suf else "")
                    j(os.path.join(mb, f"{d}_{mitad}_{lado}{suf}.json"), {"parent": padre, "textures": t,
                                                                          "render_type": "minecraft:cutout"})
        j(os.path.join(bs, d + ".json"), estado_puerta(d))
        j(os.path.join(mi, d + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": f"darkcraft:item/{d}"}})
        ids.append(d)
    for f, suf, modelo in (("^", "_arco", modelo_arco), ("=", "_cornisa", modelo_cornisa)):
        if f in m["formas"]:
            a = bid + suf
            j(os.path.join(mb, a + ".json"), modelo(tex))
            j(os.path.join(bs, a + ".json"), _girado(a, f"darkcraft:block/{a}"))
            j(os.path.join(mi, a + ".json"), {"parent": f"darkcraft:block/{a}"})
            ids.append(a)
    if "T" in m["formas"]:
        tr = bid + "_trampilla"
        t = {"texture": tex + "_trampilla"}
        for suf, padre in (("_abajo", "template_trapdoor_bottom"), ("_arriba", "template_trapdoor_top"),
                           ("_abierta", "template_trapdoor_open")):
            j(os.path.join(mb, tr + suf + ".json"), {"parent": "minecraft:block/" + padre, "textures": t,
                                                     "render_type": "minecraft:cutout"})
        j(os.path.join(bs, tr + ".json"), estado_trampilla(tr))
        j(os.path.join(mi, tr + ".json"), {"parent": f"darkcraft:block/{tr}_abajo"})
        ids.append(tr)
    return ids


def piezas_talla(familia):
    """Cuantas piezas tiene una familia de tallas (las escribe tools/estructuras/talla.py en darkcraft/tallas/<familia>.bin)."""
    import gzip
    import struct
    ruta = os.path.join(RAIZ, "src", "main", "resources", "darkcraft", "tallas", familia + ".bin")
    if not os.path.exists(ruta):
        return 1
    with open(ruta, "rb") as f:
        d = gzip.decompress(f.read())
    return max(1, struct.unpack(">i", d[4:8])[0])


def escribir_talla(m):
    """La piedra tallada pixel a pixel (fase 3, forma *): el estado con una variante por pieza (`pieza=N`), el modelo de
    cada una con el cargador `darkcraft:talla` (sus voxeles salen de darkcraft/tallas/<id>.bin: el modelo lo hace el juego)
    y las texturas de sus ranuras; el objeto, la pieza de muestra."""
    bid = m["id"]
    n = piezas_talla(bid)
    m["opciones"] = str(n)
    B_ = "darkcraft:block/"
    texs = {str(k): B_ + v for k, v in m["ranuras"].items()}
    texs["particle"] = B_ + m["ranuras"][1]
    mb = os.path.join(ASSETS, "models", "block", "talla")
    os.makedirs(mb, exist_ok=True)
    # (los modelos de antes de otra tanda de piezas se quitan: los escribe todos este)
    for f in os.listdir(mb):
        if f.startswith(bid + "_") and f.endswith(".json"):
            os.remove(os.path.join(mb, f))
    variantes = {}
    for i in range(n):
        modelo = {"loader": "darkcraft:talla", "familia": bid, "pieza": i, "textures": texs}
        if m.get("translucidas"):
            modelo["translucidas"] = list(m["translucidas"])
        j(os.path.join(mb, f"{bid}_{i}.json"), modelo)
        variantes[f"pieza={i}"] = {"model": f"{B_}talla/{bid}_{i}"}
    j(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": variantes})
    muestra = min(m.get("muestra", 0), n - 1)
    j(os.path.join(ASSETS, "models", "item", bid + ".json"), {"parent": f"{B_}talla/{bid}_{muestra}",
                                                              "display": _item_display(True)})
    return [bid]


def escribir_encharcado(m):
    """El suelo encharcado (parte 9k): un multipart con el bloque de debajo (sus modelos, variantes y giros: los de su
    material) y la lamina de agua encima (`lamina_agua`: un plano a un pixel por encima de la cara de arriba, translucido,
    con el tinte del agua del bioma —tintindex 0—, que no se pinta si encima hay un bloque entero). El objeto, el cubo con
    su lamina."""
    bid = m["id"]
    b = POR_ID[m["base"]]
    bs = os.path.join(ASSETS, "blockstates")
    mb = os.path.join(ASSETS, "models", "block")
    mi = os.path.join(ASSETS, "models", "item")
    abajo = []
    for n in nombres(b):
        for giro in ((0, 90, 180, 270) if b.get("girar") else (0,)):
            abajo.append(dict({"model": f"darkcraft:block/{n}"}, **({"y": giro} if giro else {})))
    lam = "darkcraft:block/lamina_agua"
    j(os.path.join(mb, "lamina_agua.json"), {
        "render_type": "minecraft:translucent", "textures": {"agua": lam, "particle": lam},
        "elements": [{"from": [0, 17, 0], "to": [16, 17, 16], "faces": {
            "up": {"uv": [0, 0, 16, 16], "texture": "#agua", "tintindex": 0, "cullface": "up"}}}]})
    j(os.path.join(bs, bid + ".json"), {"multipart": [{"apply": abajo}, {"apply": {"model": lam}}]})
    base = f"darkcraft:block/{b['id']}"
    if b.get("caras"):
        t = {"top": base + "_arriba", "side": base + "_lado", "bottom": f"darkcraft:block/{b['abajo']}"}
        caras = {"up": "#top", "down": "#bottom", "north": "#side", "south": "#side", "east": "#side", "west": "#side"}
    else:
        t = {"all": base}
        caras = {c: "#all" for c in ("up", "down", "north", "south", "east", "west")}
    t.update({"agua": lam, "particle": base + ("_arriba" if b.get("caras") else "")})
    j(os.path.join(mi, bid + ".json"), {
        "parent": "minecraft:block/block", "render_type": "minecraft:translucent", "textures": t,
        "elements": [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": {c: {"texture": v} for c, v in caras.items()}},
                     {"from": [0, 16.25, 0], "to": [16, 16.25, 16], "faces": {
                         "up": {"uv": [0, 0, 16, 16], "texture": "#agua", "tintindex": 0}}}]})
    return [bid]


def botin(ids):
    """Lo que suelta cada bloque al romperlo (en supervivencia): el mismo; la losa doble, dos."""
    d = os.path.join(DATA, "darkcraft", "loot_tables", "blocks")
    for bid in ids:
        suelta = bid
        if bid.endswith("_pared") and bid[:-6] in POR_ID and POR_ID[bid[:-6]]["formas"] == "t":
            suelta = bid[:-6]   # la antorcha de pared no tiene objeto: suelta la antorcha
        entrada = {"type": "minecraft:item", "name": "darkcraft:" + suelta}
        if bid.endswith("_losa"):
            entrada["functions"] = [{"function": "minecraft:set_count", "count": 2, "add": False, "conditions": [
                {"condition": "minecraft:block_state_property", "block": "darkcraft:" + bid, "properties": {"type": "double"}}]},
                {"function": "minecraft:explosion_decay"}]
        if bid.endswith("_puerta") or bid in PUERTAS_ESP or (bid in POR_ID and POR_ID[bid]["formas"] in (")", "|")):
            entrada["conditions"] = [{"condition": "minecraft:block_state_property", "block": "darkcraft:" + bid,
                                      "properties": {"half": "lower"}}]
        if bid in POR_ID and POR_ID[bid]["formas"] == "$":
            entrada["conditions"] = [{"condition": "minecraft:block_state_property", "block": "darkcraft:" + bid,
                                      "properties": {"part": "foot"}}]
        pool = {"rolls": 1, "bonus_rolls": 0, "entries": [entrada]}
        if not bid.endswith("_losa"):
            pool["conditions"] = [{"condition": "minecraft:survives_explosion"}]
        j(os.path.join(d, bid + ".json"), {"type": "minecraft:block", "pools": [pool], "random_sequence": "darkcraft:blocks/" + bid})


def etiquetas():
    """Las etiquetas de Minecraft que necesitan: los muros se unen entre si y las vallas de madera tambien (`fences` y
    `wooden_fences`); escaleras, losas, puertas y trampillas (las de madera, en las suyas); y con que se rompen."""
    tags = {k: [] for k in ("walls", "stairs", "slabs", "fences", "wooden_fences", "fence_gates", "doors", "wooden_doors",
                            "trapdoors", "wooden_trapdoors", "wooden_stairs", "wooden_slabs", "planks", "pickaxe", "axe",
                            "shovel", "hoe", "dirt", "sand", "snow", "ice", "logs", "leaves", "climbable")}
    for m in MATERIALES:
        b = "darkcraft:" + m["id"]
        madera = m["herramienta"] == "axe"
        for f in m["formas"]:
            bid = b + ("" if f in SIN_SUFIJO else FORMAS[f])
            tags[m["herramienta"]].append(bid)
            if f == "t":
                tags[m["herramienta"]].append(bid + "_pared")
            if f == "!":
                tags["climbable"].append(bid)
            if f == "+":
                tags["doors"].append(bid)
            if f == ")":
                tags["doors"].append(bid)
                tags["wooden_doors"].append(bid)
            if f == "|":
                tags["doors"].append(bid)
                if madera:
                    tags["wooden_doors"].append(bid)
            if f == "(":
                tags["fences"].append(bid)
                tags["wooden_fences"].append(bid)
            if f == "E":
                tags["stairs"].append(bid)
                if madera:
                    tags["wooden_stairs"].append(bid)
            elif f == "L":
                tags["slabs"].append(bid)
                if madera:
                    tags["wooden_slabs"].append(bid)
            elif f == "M":
                tags["walls"].append(bid)
            elif f == "V":
                tags["fences"].append(bid)
                tags["wooden_fences"].append(bid)
            elif f == "P":
                tags["fence_gates"].append(bid)
            elif f == "D":
                tags["doors"].append(bid)
                tags["wooden_doors"].append(bid)
            elif f == "T":
                tags["trapdoors"].append(bid)
                tags["wooden_trapdoors"].append(bid)
            elif f == "B" and "V" in m["formas"]:
                tags["planks"].append(bid)
            if f in ("B", "H", "N", "C", "R", "Q", "U", "O", "K", "Y", "@"):
                for e in m.get("etiquetas", ()):
                    tags[e].append(bid)
    t = os.path.join(DATA, "minecraft", "tags", "blocks")
    ti = os.path.join(DATA, "minecraft", "tags", "items")
    for k, v in tags.items():
        if k in ("pickaxe", "axe", "shovel", "hoe"):
            j(os.path.join(t, "mineable", k + ".json"), {"replace": False, "values": v})
            continue
        j(os.path.join(t, k + ".json"), {"replace": False, "values": v})
        if k not in ("climbable",):
            # (trepar es cosa de bloques: no hay etiqueta de objetos)
            j(os.path.join(ti, k + ".json"), {"replace": False, "values": v})


def textos():
    es, en = {}, {}
    for m in MATERIALES:
        for f in m["formas"]:
            if f in SIN_SUFIJO:
                es["block.darkcraft." + m["id"]] = m["es"]
                en["block.darkcraft." + m["id"]] = m["en"]
                if f == "t":
                    es["block.darkcraft." + m["id"] + "_pared"] = m["es"]
                    en["block.darkcraft." + m["id"] + "_pared"] = m["en"]
                continue
            bid = m["id"] + FORMAS[f]
            es["block.darkcraft." + bid] = NOMBRE_FORMA_ES[f].format(m["es"] if f in ("B", "<", ">") else minus(m["es"]))
            en["block.darkcraft." + bid] = NOMBRE_FORMA_EN[f].format(m["en"])
    es["itemGroup.darkcraft.bloques"] = "Dark Craft · Bloques"
    en["itemGroup.darkcraft.bloques"] = "Dark Craft · Blocks"
    # (parte 12h4: lo que dice la puerta del atajo desde el lado que no se abre)
    es["block.darkcraft.atajo.cerrado"] = "No se abre desde este lado"
    en["block.darkcraft.atajo.cerrado"] = "It won't open from this side"
    # los nombres de los bloques (los demas idiomas, si faltan, salen en ingles); lo que no es de los bloques (los biomas y
    # el mundo, que los escribe tools/mapa/exportar.py; las armas y los objetos, tools/combate) se queda como estaba
    for nombre, d in (("es_es", es), ("en_us", en)):
        ruta = os.path.join(ASSETS, "lang", nombre + ".json")
        otros = {}
        if os.path.exists(ruta):
            with open(ruta, encoding="utf-8") as f:
                otros = {k: v for k, v in json.load(f).items()
                         if not k.startswith(("block.darkcraft.", "itemGroup.darkcraft.bloques"))}
        otros.update(d)
        j(ruta, dict(sorted(otros.items())))


def _opciones(m):
    A_, D_ = adornos()
    return A_[m["id"]]["opc"] if m["formas"] == "%" else m.get("opciones", "")


def _cajas_java(m):
    """La forma de un adorno o de lo de dos bloques, para Java: las cajas seguidas (6 numeros cada una), o null."""
    A_, D_ = adornos()
    if m["formas"] == "%":
        cajas = A_[m["id"]]["cajas"]
    elif m["formas"] == "$":
        cajas = [D_[m["id"]]["caja"]]
    else:
        return "null"
    return "new double[]{" + ", ".join(f"{float(x)}" for caja in cajas for x in caja) + "}"


def java():
    filas = []
    for m in MATERIALES:
        filas.append(f'            new Material("{m["id"]}", "{m["formas"]}", SoundType.{m["sonido"]}, MapColor.{m["mapa"]}, {m["dureza"]}F, '
                     f'BlockSetType.{m["juego"]}, WoodType.{m["madera"]}, {"true" if m["herramienta"] == "pickaxe" else "false"}, '
                     f'{m.get("luz", 0)}, "{_opciones(m)}", {_cajas_java(m)})')
    src = """package com.darkcraft.bloques;

import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.WoodType;
import net.minecraft.world.level.material.MapColor;

/** GENERADO por tools/bloques/bloques.py: no tocar a mano. Los materiales de los bloques nuevos y sus formas. */
public final class CatalogoBloques {
    private CatalogoBloques() {}

    /** Un material: su id, sus formas (B bloque, E escalera, L losa, M muro, C columna, V valla, P cancela, D puerta,
     *  T trampilla), su sonido, su color en el mapa, lo que cuesta romperlo, los sonidos de sus puertas y trampillas
     *  (juego) y de su cancela (madera), si hace falta un pico para que suelte algo (la piedra; la madera, no) y la luz que
     *  da (0-15; la parte 8m: hongos luminosos, lava enfriada...); y, de los adornos (parte 8o), sus opciones (g mira a quien
     *  lo pone, p de pared, c cuelga, f da fuego, n sin choque) y su forma (cajas de 0 a 16 seguidas, mirando al norte). */
    public record Material(String id, String formas, SoundType sonido, MapColor mapa, float dureza, BlockSetType juego,
                           WoodType madera, boolean pico, int luz, String opciones, double[] cajas) {}

    public static final Material[] MATERIALES = {
""" + ",\n".join(filas) + """
    };
}
"""
    os.makedirs(os.path.dirname(JAVA), exist_ok=True)
    with open(JAVA, "w", encoding="utf-8") as f:
        f.write(src)


# ------------------------------------------------------------------ hojas para revisar

def cubo(top, side, s=2):
    """Un cubo en isometrica (arriba entera la luz, la cara izquierda x0,8 y la derecha x0,62), a s pixeles por texel."""
    n = top.size[0]
    t = np.asarray(top.convert("RGB"), dtype=float)
    sd = np.asarray(side.convert("RGB"), dtype=float)
    W = H = 2 * n * s
    out = np.full((H, W, 3), 30.0)
    ys, xs = np.mgrid[0:H, 0:W].astype(float) + 0.5
    u = (xs - W / 2) / s
    v = ys / s
    a, b = v + u / 2, v - u / 2
    mt = (a >= 0) & (a < n) & (b >= 0) & (b < n)
    out[mt] = t[b[mt].astype(int), a[mt].astype(int)]
    al = u + n
    cl = v - n / 2 - 0.5 * al
    ml = (al >= 0) & (al < n) & (cl >= 0) & (cl < n) & ~mt
    out[ml] = sd[cl[ml].astype(int), al[ml].astype(int)] * 0.8
    ar = u
    cr = v - n + 0.5 * ar
    mr = (ar >= 0) & (ar < n) & (cr >= 0) & (cr < n) & ~mt
    out[mr] = sd[cr[mr].astype(int), ar[mr].astype(int)] * 0.62
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def vista(carpeta, desde=0):
    """Hojas para revisar (de cuatro en cuatro materiales, desde el numero `desde` del catalogo): un muro de 4 x 4 con las
    variantes al azar, el cubo y, si tiene, la puerta entera y la trampilla."""
    os.makedirs(carpeta, exist_ok=True)
    tarjetas = []
    for m in MATERIALES[desde:]:
        if "N" in m["formas"] or m["formas"] == "@":
            continue
        tx = texturas(m)
        if "C" in m["formas"] and m.get("lado_de"):
            c = POR_ID[m["lado_de"]]
            ct = texturas(c)
            lado, tapa = ct[c["id"]], tx[m["id"] + "_tapa"]
            lista = [ct[n] for n in nombres(c)]
        elif "C" in m["formas"]:
            lado, tapa = tx[m["id"] + "_lado"], tx[m["id"] + "_tapa"]
            lista = [lado]
        elif m["formas"] in ("Q", "U", "K"):
            continue
        elif "R" in m["formas"]:
            lado = tapa = tx[m["id"] + "_h"]
            lista = [lado]
        elif m.get("caras"):
            lado, tapa = tx[m["id"] + "_lado"], tx[m["id"] + "_arriba"]
            lista = [tx[n + "_arriba"] for n in nombres(m)]
        elif any(f in m["formas"] for f in "XOGYAWIZ"):
            color = (96, 124, 160, 255) if any(f in m["formas"] for f in "OGYWIZ") else (52, 48, 44, 255)
            lista = []
            for nombre in sorted(tx):
                if nombre.startswith("item/") or nombre.endswith("_borde"):
                    continue
                fondo = Image.new("RGBA", (P.N, P.N), color)
                fondo.alpha_composite(tx[nombre])
                lista.append(fondo)
            lado = tapa = lista[0]
        else:
            lado = tapa = tx[m["id"]]
            lista = [tx[n] for n in nombres(m)]
        rng = np.random.default_rng(7)
        n = P.N
        rep = Image.new("RGBA", (4 * n, 4 * n))
        for a in range(4):
            for b in range(4):
                pieza = lista[int(rng.integers(0, len(lista)))]
                if m.get("girar"):
                    pieza = pieza.rotate(90 * int(rng.integers(0, 4)))
                rep.paste(pieza, (a * n, b * n))
        cb = cubo(tapa, lado, s=max(1, 128 // n))
        extra = []
        if m["id"] + "_puerta_abajo" in tx:
            pu = Image.new("RGBA", (n, 2 * n), (30, 30, 30, 255))
            pu.alpha_composite(tx[m["id"] + "_puerta_arriba"], (0, 0))
            pu.alpha_composite(tx[m["id"] + "_puerta_abajo"], (0, n))
            extra.append(pu.resize((256, 512), Image.NEAREST))
        if m["id"] + "_trampilla" in tx:
            extra.append(tx[m["id"] + "_trampilla"].resize((256, 256), Image.NEAREST))
        ancho = 4 * n + 8 + cb.size[0] + sum(e.size[0] + 8 for e in extra)
        t = Image.new("RGB", (ancho, max(4 * n, cb.size[1], max([e.size[1] for e in extra] + [0]))), (30, 30, 30))
        t.paste(rep.convert("RGB"), (0, 0))
        t.paste(cb, (4 * n + 8, 0))
        x = 4 * n + 8 + cb.size[0] + 8
        for e in extra:
            t.paste(e.convert("RGB"), (x, 0))
            x += e.size[0] + 8
        tarjetas.append((m["id"], t))
    for i in range(0, len(tarjetas), 4):
        grupo = tarjetas[i:i + 4]
        alto = sum(t.size[1] + 4 for _, t in grupo)
        ancho = max(t.size[0] for _, t in grupo)
        hoja = Image.new("RGB", (ancho, alto), (20, 20, 20))
        y = 0
        for _, t in grupo:
            hoja.paste(t, (0, y))
            y += t.size[1] + 4
        hoja.save(os.path.join(carpeta, f"hoja_{i // 4 + 1}.png"))
    print("hojas en", carpeta)


def agua():
    """El agua propia (parte 8j): las texturas del agua del juego (y de sus burbujas, salpicaduras y gotas) cambiadas por las
    del mod, en assets/minecraft (el bloque sigue siendo el agua del juego: se puede anegar todo y el terreno sigue igual)."""
    mc = os.path.join(RES, "assets", "minecraft", "textures")
    out = {
        ("block", "water_still"): (Ag.quieta(951), 2),
        ("block", "water_flow"): (Ag.fluye(952), 1),
        ("block", "water_overlay"): (Ag.encima(953), None),
        ("misc", "underwater"): (Ag.debajo(954), None),
        ("particle", "bubble"): (Ag.burbuja(), None),
    }
    for k in range(5):
        out[("particle", f"bubble_pop_{k}")] = (Ag.burbuja_rota(k), None)
    for k in range(4):
        out[("particle", f"splash_{k}")] = (Ag.salpicadura(k), None)
    for t in ("hang", "fall", "land"):
        out[("particle", f"drip_{t}")] = (Ag.gota(t), None)
    for (carpeta, nombre), (img, frametime) in out.items():
        d = os.path.join(mc, carpeta)
        os.makedirs(d, exist_ok=True)
        _img(img).save(os.path.join(d, nombre + ".png"))
        if frametime:
            j(os.path.join(d, nombre + ".png.mcmeta"), {"animation": {"frametime": frametime}})


def choques():
    """Los ids del catalogo que ya usa otro bloque u objeto del mod (registrado fuera del paquete `bloques`): en la 8f
    "hierro_negro" chocaba con el bloque del marco del portal (parte 5e-1) y el juego no arrancaba."""
    import re
    usados = set()
    raiz_java = os.path.join(RAIZ, "src", "main", "java")
    for d, _, fs in os.walk(raiz_java):
        if d.endswith(os.sep + "bloques"):
            continue
        for f in fs:
            if f.endswith(".java"):
                with open(os.path.join(d, f), encoding="utf-8") as fh:
                    usados |= set(re.findall(r'register\("([a-z0-9_]+)"', fh.read()))
    nuestros = set()
    for m in MATERIALES:
        for f in m["formas"]:
            bid = m["id"] + ("" if f in SIN_SUFIJO else FORMAS[f])
            nuestros |= {bid, bid + "_pared"} if f == "t" else {bid}
    return sorted(nuestros & usados)


# ------------------------------------------------------------------ las plantas al viento (parte 9i, respuesta 26)

VIENTO_FOTOGRAMAS, VIENTO_TICKS, VIENTO_AMPLITUD = 16, 3, 5


def al_viento(img, semilla):
    """La planta mecida por el viento (respuesta 26: "que se mueva con el viento", sin shaders, texturas animadas): una tira
    de VIENTO_FOTOGRAMAS en la que cada fila se va de lado tanto mas cuanto mas alta esta (la base quieta), con un vaiven y
    una racha; cada fila se mueve entera y sin re-muestrear (el pixel art sigue nitido). La fase sale de la semilla: no se
    mecen todas a la vez."""
    a = np.asarray(img.convert("RGBA"))
    alto, ancho = a.shape[:2]
    filas = np.where(a[..., 3].max(axis=1) > 0)[0]
    if len(filas) == 0:
        return img
    base = int(filas.max())
    h = alto * 0.9      # lo alto de la textura: las plantas bajas (el trebol) apenas se mueven
    fase = (semilla * 0.618034) % 1.0 * 2 * np.pi
    tiras = []
    for f in range(VIENTO_FOTOGRAMAS):
        t = 2 * np.pi * f / VIENTO_FOTOGRAMAS
        onda = 0.75 * np.sin(t + fase) + 0.25 * np.sin(2 * t + 1.7 + fase)
        out = np.zeros_like(a)
        for y in range(alto):
            k = min(1.0, max(0.0, (base - y) / h))
            dx = int(round(VIENTO_AMPLITUD * k ** 1.6 * onda))
            if dx > 0:
                out[y, dx:] = a[y, :-dx]
            elif dx < 0:
                out[y, :dx] = a[y, -dx:]
            else:
                out[y] = a[y]
        tiras.append(out)
    return Image.fromarray(np.concatenate(tiras, axis=0), "RGBA")


def se_mece(m):
    """Las plantas en cruz se mecen con el viento; los hongos no."""
    return "X" in m["formas"] and not m["id"].startswith("hongos")


def main():
    args = sys.argv[1:]
    malos = choques()
    if malos:
        sys.exit(f"estos ids ya los usa otra cosa del mod: {malos}")
    tdir = os.path.join(ASSETS, "textures", "block")
    os.makedirs(tdir, exist_ok=True)
    ids = []

    def guardar(nombre, img):
        if not hasattr(img, "save"):
            img = _img(img)
        for pre, carpeta in (("item/", "item"), ("particle/", "particle"), ("gui/", "gui")):
            if nombre.startswith(pre):
                d = os.path.join(ASSETS, "textures", carpeta)
                os.makedirs(d, exist_ok=True)
                img.save(os.path.join(d, nombre[len(pre):] + ".png"))
                return
        img.save(os.path.join(tdir, nombre + ".png"))
        if nombre in ANIM:
            j(os.path.join(tdir, nombre + ".png.mcmeta"), {"animation": {"frametime": ANIM[nombre]}})
    ciudad, ciudad_anim = Ci.sueltas()
    ANIM.update(ciudad_anim)
    casas, casas_anim = Cs.sueltas()
    ANIM.update(casas_anim)
    rustico, _ = Ru.sueltas()
    ciudad = dict(ciudad, **casas, **rustico, **Tj.sueltas())
    for nombre, img in (list(sueltas().items()) + list(sueltas_muebles().items()) + list(sueltas_decoracion().items())
                        + list(sueltas_vivos().items()) + list(sueltas_obras().items()) + list(sueltas_adornos().items())
                        + list(ciudad.items())):
        guardar(nombre, img if hasattr(img, "save") else _img(img))
    particulas_json()
    agua()
    for m in MATERIALES:
        for nombre, img in texturas(m).items():
            if se_mece(m) and nombre == m["id"]:
                img = al_viento(img if hasattr(img, "save") else _img(img), m["semilla"])
                ANIM[nombre] = VIENTO_TICKS
            guardar(nombre, img)
        ids += escribir_material(m)
    botin(ids)
    botin_rompibles()
    etiquetas()
    textos()
    java()
    print(f"{len(MATERIALES)} materiales, {len(ids)} bloques")
    if "--vista" in args:
        vista(args[args.index("--vista") + 1], int(args[args.index("--desde") + 1]) if "--desde" in args else 0)


if __name__ == "__main__":
    main()
