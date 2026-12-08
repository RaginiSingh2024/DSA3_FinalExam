/**
 * Main.java
 * ------------------------------------------------------------------
 * Case Study 104 : Inversion Analysis for Rankings
 * Subject        : Data Structures and Algorithm - III (CO4)
 * Student        : Ragini Singh (150096724023)
 *
 * Problem
 * -------
 * Given a ranking sequence arr[0..n-1], count how many pairs of indices
 * (i, j) satisfy i < j and arr[i] > arr[j]. Such a pair is called an
 * inversion. Equal values are NOT inversions.
 *
 * Approach
 * --------
 * 1. Coordinate compression turns any integers (negative, zero, huge,
 *    duplicated) into compact ranks 1..k.
 * 2. A Fenwick Tree stores how many times each rank has been seen.
 * 3. Scan right to left: for the current rank r, query(r - 1) returns
 *    how many already-seen (i.e. to the right) values are strictly
 *    smaller. Each of them forms one inversion with the current value.
 * 4. Update the tree at rank r, then continue.
 *
 * Time  : O(n log n)      Space : O(n)
 * ------------------------------------------------------------------
 */

import java.util.Arrays;
import java.util.Scanner;

public class Main {

    /* ===================== Console formatting helpers ===================== */

    private static final String LINE =
            "--------------------------------------------------------------";

    private static void printBanner() {
        System.out.println("==============================================================");
        System.out.println("   DSA III - CASE STUDY 104 : INVERSION ANALYSIS FOR RANKINGS");
        System.out.println("   Data Structure : Fenwick Tree (Binary Indexed Tree)");
        System.out.println("   Student        : Ragini Singh  (150096724023)");
        System.out.println("==============================================================");
    }

    /* ============================== main ================================= */

    public static void main(String[] args) {
        boolean trace = args.length > 0 && args[0].equalsIgnoreCase("--trace");

        printBanner();

        Scanner scanner = new Scanner(System.in);

        int n = readCount(scanner);
        if (n == -1) {
            System.out.println("\nNo input received. Program terminated.");
            scanner.close();
            return;
        }

        int[] ranking = readArray(scanner, n);

        System.out.println("\nInput ranking array : " + formatArray(ranking));

        // ---- Empty array is supported: there are no pairs at all. ----
        if (n == 0) {
            System.out.println("Inversion count     : 0");
            System.out.println("\nTotal number of inversions = 0");
            System.out.println("(An empty ranking has no pairs, so it has no inversions.)");
            scanner.close();
            return;
        }

        long inversions = countInversions(ranking, trace);

        System.out.println(LINE);
        System.out.println("Total number of inversions = " + inversions);
        System.out.println(LINE);

        scanner.close();
    }

    /**
     * Prints short arrays in full, but abbreviates very long ones so the
     * console stays readable (the algorithm still uses every element).
     */
    private static String formatArray(int[] arr) {
        final int FULL = 30;   // show everything up to this many values
        if (arr.length <= FULL) {
            return Arrays.toString(arr);
        }
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < 8; i++) {
            if (i > 0) sb.append(", ");
            sb.append(arr[i]);
        }
        sb.append(", ... , ");
        for (int i = arr.length - 3; i < arr.length; i++) {
            if (i > arr.length - 3) sb.append(", ");
            sb.append(arr[i]);
        }
        sb.append("]  (").append(arr.length).append(" values)");
        return sb.toString();
    }

    /* ============================ input layer ============================ */

    /**
     * Reads the number of ranking entries. Keeps asking until a valid
     * non-negative integer is typed, so a wrong key press cannot crash
     * the program. Returns -1 when the input stream ends.
     */
    private static int readCount(Scanner scanner) {
        while (true) {
            System.out.print("\nEnter number of ranking entries (n >= 0): ");
            if (!scanner.hasNext()) {
                return -1;
            }
            if (!scanner.hasNextInt()) {
                String bad = scanner.next();
                System.out.println("  [!] \"" + bad + "\" is not an integer. Please try again.");
                continue;
            }
            int n = scanner.nextInt();
            if (n < 0) {
                System.out.println("  [!] n cannot be negative. Please try again.");
                continue;
            }
            if (n > 1_000_000) {
                System.out.println("  [!] Please keep n <= 1,000,000 for a console run.");
                continue;
            }
            return n;
        }
    }

    /**
     * Reads exactly n integers. Values may be negative, zero, duplicated
     * or very large; every int value is accepted.
     */
    private static int[] readArray(Scanner scanner, int n) {
        int[] arr = new int[n];
        if (n == 0) {
            System.out.println("\nEmpty array accepted (n = 0).");
            return arr;
        }

        System.out.println("\nEnter " + n + " ranking values (space or Enter separated).");
        System.out.println("Negative numbers, zero and duplicates are all allowed.");

        // For short arrays we prompt once per value (clearer for a viva
        // demo). For large arrays a single prompt avoids thousands of
        // echoed prompt lines in the console.
        boolean perValuePrompt = n <= 20;
        if (!perValuePrompt) {
            System.out.print("  values: ");
        }

        int filled = 0;
        while (filled < n) {
            if (perValuePrompt) {
                System.out.print("  value " + (filled + 1) + " of " + n + " : ");
            }
            if (!scanner.hasNext()) {
                System.out.println("\n  [!] Input ended early (" + filled + " of " + n
                        + " values read). Program terminated.");
                return Arrays.copyOf(arr, filled);
            }
            if (!scanner.hasNextInt()) {
                String bad = scanner.next();
                System.out.println("  [!] \"" + bad + "\" is not an integer. Please retype it.");
                continue;
            }
            arr[filled] = scanner.nextInt();
            filled++;
        }
        return arr;
    }

    /* ========================== core algorithm =========================== */

    /**
     * Counts inversions with coordinate compression + a Fenwick Tree.
     *
     * @param arr   ranking values (may contain duplicates and negatives)
     * @param trace when true, prints the per-iteration table used in the
     *              manual dry run of the report
     * @return number of pairs (i, j) with i < j and arr[i] > arr[j]
     */
    public static long countInversions(int[] arr, boolean trace) {
        int n = arr.length;

        // ---- Step 1 : coordinate compression -------------------------
        int[] sorted = arr.clone();
        Arrays.sort(sorted);

        // Remove duplicates in place so equal values share one rank.
        int uniqueCount = 0;
        for (int i = 0; i < sorted.length; i++) {
            if (i == 0 || sorted[i] != sorted[i - 1]) {
                sorted[uniqueCount++] = sorted[i];
            }
        }
        int[] distinct = Arrays.copyOf(sorted, uniqueCount);

        int[] rank = new int[n];
        for (int i = 0; i < n; i++) {
            // binarySearch returns a 0-based position; ranks are 1-based.
            rank[i] = Arrays.binarySearch(distinct, arr[i]) + 1;
        }

        if (trace) {
            System.out.println("\nDistinct sorted values : " + Arrays.toString(distinct));
            System.out.println("Compressed ranks       : " + Arrays.toString(rank));
            System.out.println("\n" + LINE);
            System.out.println("DRY RUN TRACE (scanning right to left, query(rank - 1))");
            System.out.println(LINE);
            System.out.printf("%-4s %-8s %-7s %-9s %-10s %-14s%n",
                    "i", "arr[i]", "rank", "query", "inversions", "update");
        }

        // ---- Step 2 : Fenwick Tree over ranks 1..uniqueCount ----------
        FenwickTree tree = new FenwickTree(uniqueCount);
        long inversions = 0L;

        // ---- Step 3 : traverse right to left --------------------------
        for (int i = n - 1; i >= 0; i--) {
            int r = rank[i];

            // Only ranks strictly below r can be smaller than arr[i],
            // so equal values are never counted as inversions.
            long smallerOnRight = tree.query(r - 1);
            inversions += smallerOnRight;

            tree.update(r, 1);

            if (trace) {
                System.out.printf("%-4d %-8d %-7d %-9d %-10d update(%d, 1)%n",
                        i, arr[i], r, smallerOnRight, inversions, r);
                System.out.println("     " + tree);
            }
        }

        if (trace) {
            System.out.println(LINE);
        }
        return inversions;
    }
}
