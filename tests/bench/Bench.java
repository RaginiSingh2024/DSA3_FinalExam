import java.util.*;

public class Bench {
    static long brute(int[] a) {
        long c = 0;
        for (int i = 0; i < a.length; i++)
            for (int j = i + 1; j < a.length; j++)
                if (a[i] > a[j]) c++;
        return c;
    }

    static int[] make(int n, long seed) {
        Random r = new Random(seed);
        int[] a = new int[n];
        for (int i = 0; i < n; i++) a[i] = r.nextInt(2_000_000_001) - 1_000_000_000;
        return a;
    }

    public static void main(String[] args) {
        // warm-up
        for (int w = 0; w < 3; w++) {
            int[] a = make(200_000, 1 + w);
            Main.countInversions(a, false);
            brute(make(4000, 99 + w));
        }
        System.out.println("n,fenwick_ms,brute_ms,inversions");
        int[] fen = {16_000, 32_000, 50_000, 100_000, 200_000, 400_000, 800_000, 1_000_000};
        for (int n : fen) {
            int[] a = make(n, 11 + n);
            long t0 = System.nanoTime();
            long inv = Main.countInversions(a, false);
            long t1 = System.nanoTime();
            System.out.printf("%d,%.1f,-,%d%n", n, (t1 - t0) / 1e6, inv);
        }
        int[] br = {2_000, 4_000, 8_000, 16_000, 32_000};
        for (int n : br) {
            int[] a = make(n, 22 + n);
            long t0 = System.nanoTime();
            long inv = brute(a);
            long t1 = System.nanoTime();
            System.out.printf("%d,-,%.1f,%d%n", n, (t1 - t0) / 1e6, inv);
        }
    }
}
