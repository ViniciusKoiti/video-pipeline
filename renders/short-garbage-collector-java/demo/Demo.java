import com.sun.management.OperatingSystemMXBean;
import java.lang.management.ManagementFactory;
import java.util.Arrays;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.atomic.AtomicReferenceArray;
import java.util.concurrent.locks.LockSupport;

/**
 * Short "como funciona o garbage collector": um servico sintetico que monta respostas com objetos de vida curta e
 * mantem um cache grande em memoria, rodado com G1 e com ZGC no mesmo heap.
 * Uso: java -Xms1g -Xmx1g -XX:+UseG1GC|-XX:+UseZGC -Xlog:gc,gc+phases=info:... Demo.java <rotulo>
 *  - cache: 300.000 entradas de 1 KB que ficam vivas o tempo todo; cada requisicao troca 4 delas (a antiga vira lixo)
 *  - requisicao: aloca 200 blocos de 1 KB que morrem ao fim dela e le 20 entradas do cache
 *  - carga aberta: 2.000 requisicoes por segundo em 4 threads, com horario marcado; a latencia conta do horario
 *    marcado ate o fim, entao a espera causada por uma parada entra na medida
 *  - 5 s de aquecimento fora da medida e 15 s medidos
 * Nao ha rede, banco nem framework: e uma carga em memoria. Os numeros da tela saem so do resultado.txt.
 */
public class Demo {
    static final int ENTRADAS = 300_000;
    static final int BYTES = 1024;
    static final int BLOCOS = 200;
    static final int LEITURAS = 20;
    static final int TROCAS = 4;
    static final int THREADS = 4;
    static final int POR_SEGUNDO = 2_000;
    static final int AQUECIMENTO_S = 5;
    static final int MEDICAO_S = 15;

    static final AtomicReferenceArray<byte[]> cache = new AtomicReferenceArray<>(ENTRADAS);
    static volatile long sumidouro;

    // Uma requisicao: monta a resposta (objetos novos), le o cache e troca algumas entradas dele.
    static long atender(ThreadLocalRandom r) {
        byte[][] resposta = new byte[BLOCOS][];
        long soma = 0;
        for (int i = 0; i < BLOCOS; i++) {
            resposta[i] = new byte[BYTES];
            resposta[i][i % BYTES] = (byte) i;
        }
        for (int i = 0; i < LEITURAS; i++) {
            byte[] entrada = cache.get(r.nextInt(ENTRADAS));
            for (int j = 0; j < entrada.length; j += 64) {
                soma += entrada[j];
            }
        }
        for (int i = 0; i < TROCAS; i++) {
            cache.set(r.nextInt(ENTRADAS), new byte[BYTES]);
        }
        for (byte[] bloco : resposta) {
            soma += bloco[0] + bloco[bloco.length - 1];
        }
        return soma;
    }

    static void esperarAte(long instante) {
        long falta;
        while ((falta = instante - System.nanoTime()) > 0) {
            LockSupport.parkNanos(falta);
        }
    }

    static double ms(long ns) {
        return ns / 1_000_000.0;
    }

    static double percentil(long[] ordenadas, double p) {
        return ms(ordenadas[(int) Math.ceil(ordenadas.length * p) - 1]);
    }

    public static void main(String[] args) throws Exception {
        String rotulo = args.length > 0 ? args[0] : "padrao";
        for (int i = 0; i < ENTRADAS; i++) {
            cache.set(i, new byte[BYTES]);
        }

        int aquecimento = AQUECIMENTO_S * POR_SEGUNDO;
        int total = (AQUECIMENTO_S + MEDICAO_S) * POR_SEGUNDO;
        long intervalo = 1_000_000_000L / POR_SEGUNDO;
        long[] latencias = new long[total - aquecimento];

        long uptime0 = ManagementFactory.getRuntimeMXBean().getUptime();
        long nano0 = System.nanoTime();
        long largada = nano0 + 100_000_000L;
        long inicioMedida = largada + aquecimento * intervalo;
        long fimMedida = largada + total * intervalo;

        Thread[] trabalhadores = new Thread[THREADS];
        for (int w = 0; w < THREADS; w++) {
            int primeiro = w;
            trabalhadores[w] = new Thread(() -> {
                ThreadLocalRandom r = ThreadLocalRandom.current();
                long soma = 0;
                for (int i = primeiro; i < total; i += THREADS) {
                    long marcado = largada + i * intervalo;
                    esperarAte(marcado);
                    soma += atender(r);
                    if (i >= aquecimento) {
                        latencias[i - aquecimento] = System.nanoTime() - marcado;
                    }
                }
                sumidouro += soma;
            });
            trabalhadores[w].start();
        }

        OperatingSystemMXBean so = (OperatingSystemMXBean) ManagementFactory.getOperatingSystemMXBean();
        esperarAte(inicioMedida);
        long cpuInicio = so.getProcessCpuTime();
        esperarAte(fimMedida);
        long cpuFim = so.getProcessCpuTime();
        for (Thread t : trabalhadores) {
            t.join();
        }
        long ultimo = System.nanoTime();

        Arrays.sort(latencias);
        double inicioS = (uptime0 + ms(inicioMedida - nano0)) / 1000.0;
        double fimS = (uptime0 + ms(ultimo - nano0)) / 1000.0;
        System.out.printf(java.util.Locale.ROOT,
                "coletor=%s requisicoes=%d mediana_ms=%.3f p99_ms=%.3f p999_ms=%.3f maximo_ms=%.3f cpu_s=%.2f "
                        + "inicio_s=%.3f fim_s=%.3f%n",
                rotulo, latencias.length, percentil(latencias, 0.50), percentil(latencias, 0.99),
                percentil(latencias, 0.999), percentil(latencias, 1.0), (cpuFim - cpuInicio) / 1e9, inicioS, fimS);
    }
}
