import com.darkcraft.mapa.DibujoMapa;
import com.darkcraft.mapa.Mapa;
import com.darkcraft.mapa.Terreno;

import javax.imageio.ImageIO;
import java.io.BufferedOutputStream;
import java.io.DataOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.util.Locale;

/**
 * Prueba del terreno FUERA del juego (fase 2): usa las mismas clases que el generador ({@code com.darkcraft.mapa}, solo
 * Java). Desde la raiz del repositorio:
 *
 * <pre>
 *   javac -d /tmp/pt src/main/java/com/darkcraft/mapa/{Ruido,Mapa,Lineas,Terreno,DatosContinente,DibujoMapa,ArbolAureo}.java tools/mapa/java/ProbarTerreno.java
 *   java -cp /tmp/pt ProbarTerreno general salida.png [pixeles_por_bloque]   el continente entero desde arriba (0,05)
 *   java -cp /tmp/pt ProbarTerreno trozo salida.png x z lado                 un trozo bloque a bloque
 *   java -cp /tmp/pt ProbarTerreno alturas salida.bin x z lado [paso]        alturas y colores (para vista_juego.py)
 *   java -cp /tmp/pt ProbarTerreno tiempo                                    lo que tarda un chunk
 * </pre>
 */
public final class ProbarTerreno {
    static Terreno T;
    static DibujoMapa D;

    public static void main(String[] a) throws Exception {
        Locale.setDefault(Locale.ROOT);
        long t0 = System.currentTimeMillis();
        Mapa m = new Mapa(new FileInputStream("src/main/resources/darkcraft/mapa/continente.bin"));
        Mapa.usar(m);
        T = new Terreno(m);
        D = new DibujoMapa(T, "src/main/resources/assets/darkcraft/textures/block");
        System.out.println("mapa leido en " + (System.currentTimeMillis() - t0) + " ms");
        t0 = System.currentTimeMillis();
        switch (a[0]) {
            case "general" -> ImageIO.write(D.general(a.length > 2 ? Double.parseDouble(a[2]) : 0.05), "png", new File(a[1]));
            case "trozo" -> ImageIO.write(D.trozo(Integer.parseInt(a[2]), Integer.parseInt(a[3]), Integer.parseInt(a[4])), "png",
                    new File(a[1]));
            case "alturas" -> alturas(a[1], Integer.parseInt(a[2]), Integer.parseInt(a[3]), Integer.parseInt(a[4]),
                    a.length > 5 ? Integer.parseInt(a[5]) : 1);
            case "tiempo" -> tiempo();
            default -> System.out.println("?");
        }
        System.out.println(a[0] + ": " + (System.currentTimeMillis() - t0) + " ms");
    }

    /** Alturas (float) y colores (int RGB) de un trozo para dibujarlo en perspectiva: int n, x0, z0, paso y n*n pares. */
    static void alturas(String salida, int x0, int z0, int lado, int paso) throws Exception {
        int n = lado / paso;
        if (paso > 1) {
            // fila a fila (sin guardar las columnas: no caben)
            try (DataOutputStream o = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(salida), 1 << 16))) {
                o.writeInt(n);
                o.writeInt(x0);
                o.writeInt(z0);
                o.writeInt(paso);
                for (int i = 0; i < n; i++)
                    for (int j = 0; j < n; j++) {
                        Terreno.Columna c = T.columna(x0 + j * paso, z0 + i * paso);
                        o.writeFloat(Terreno.cima(c) + 1);
                        o.writeInt(D.pixel(c, 1.0));
                    }
            }
            return;
        }
        Terreno.Columna[] todo = new Terreno.Columna[n * n];
        if (paso == 1) {
            for (int cz = Math.floorDiv(z0, 16); cz <= Math.floorDiv(z0 + n - 1, 16); cz++)
                for (int cx = Math.floorDiv(x0, 16); cx <= Math.floorDiv(x0 + n - 1, 16); cx++) {
                    Terreno.Columna[] buf = new Terreno.Columna[256];
                    T.chunk(cx, cz, buf);
                    for (int k = 0; k < 256; k++) {
                        int x = cx * 16 + (k & 15) - x0, z = cz * 16 + (k >> 4) - z0;
                        if (x >= 0 && z >= 0 && x < n && z < n) todo[z * n + x] = buf[k];
                    }
                }
        } else {
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++) todo[i * n + j] = T.columna(x0 + j * paso, z0 + i * paso);
        }
        try (DataOutputStream o = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(salida), 1 << 16))) {
            o.writeInt(n);
            o.writeInt(x0);
            o.writeInt(z0);
            o.writeInt(paso);
            for (Terreno.Columna c : todo) {
                o.writeFloat(Terreno.cima(c) + 1);
                o.writeInt(D.pixel(c, 1.0));
            }
        }
    }

    static void tiempo() {
        int[][] sitios = {{-7600, 7600}, {2600, -7400}, {-6000, -7600}, {7600, -3600}, {-4600, -2200}, {7400, 6800}};
        for (int[] s : sitios) {
            int cx = s[0] >> 4, cz = s[1] >> 4;
            Terreno.Columna[] buf = new Terreno.Columna[256];
            for (int k = 0; k < 5; k++) T.chunk(cx + k, cz, buf);
            long t0 = System.nanoTime();
            int n = 40;
            for (int k = 0; k < n; k++) T.chunk(cx + 10 + k, cz + 3, buf);
            System.out.printf("%s: %.2f ms por chunk%n", T.describir(s[0], s[1]), (System.nanoTime() - t0) / 1e6 / n);
        }
    }
}
