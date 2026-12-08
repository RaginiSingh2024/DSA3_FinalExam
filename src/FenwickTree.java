/**
 * FenwickTree.java
 * ------------------------------------------------------------------
 * Case Study 104 : Inversion Analysis for Rankings
 * Subject        : Data Structures and Algorithm - III (CO4)
 *
 * A Fenwick Tree (also called a Binary Indexed Tree or BIT) maintains
 * prefix sums of an array of counters in O(log n) time per operation.
 *
 * Internally the tree stores partial sums. The position of the lowest
 * set bit of an index decides which range of the original array that
 * cell is responsible for. Two small bit tricks drive everything:
 *
 *   parent/next index  : index + (index & -index)   -> used by update()
 *   previous block     : index - (index & -index)   -> used by query()
 *
 * Here the "array" we keep sums of is an array of frequencies: after
 * we process a value we add 1 at its compressed rank, so a prefix sum
 * tells us "how many already-seen values have rank <= k".
 *
 * This class is 1-indexed on purpose: index 0 is never used, which
 * makes the two bit tricks above work without special cases.
 * ------------------------------------------------------------------
 */
public class FenwickTree {

    /** tree[i] holds the sum of a block of frequencies ending at i. */
    private final int[] tree;

    /** Highest valid 1-based index (the number of ranks we support). */
    private final int size;

    /**
     * Creates an empty Fenwick Tree that can store frequencies for
     * ranks 1 .. size.
     *
     * @param size number of distinct ranks (must be >= 0)
     */
    public FenwickTree(int size) {
        if (size < 0) {
            throw new IllegalArgumentException("Fenwick Tree size cannot be negative");
        }
        this.size = size;
        // Java already fills a new int[] with zeroes, so the tree starts empty.
        this.tree = new int[size + 1];
    }

    /**
     * update() - adds "delta" to the frequency stored at position index
     * and refreshes every block sum that contains that position.
     *
     * Time complexity: O(log n), because each step removes the lowest
     * set bit, so at most log2(n) cells are touched.
     *
     * @param index 1-based rank to modify
     * @param delta amount to add (normally +1 when a value is seen)
     */
    public void update(int index, int delta) {
        if (index < 1 || index > size) {
            throw new IndexOutOfBoundsException(
                    "update() index " + index + " is outside 1.." + size);
        }
        // Jump to the next index whose block also covers this position.
        for (int i = index; i <= size; i += i & -i) {
            tree[i] += delta;
        }
    }

    /**
     * query() - returns the prefix sum of frequencies for positions
     * 1 .. index, i.e. how many already-seen values have rank <= index.
     *
     * Time complexity: O(log n). Each step strips the lowest set bit,
     * so the answer is assembled from at most log2(n) block sums.
     *
     * @param index 1-based rank (0 is allowed and returns 0)
     * @return sum of frequencies at ranks 1..index
     */
    public long query(int index) {
        // Asking for "ranks below 1" is a valid question: the answer is 0.
        if (index <= 0) {
            return 0L;
        }
        if (index > size) {
            index = size; // clamp, so callers cannot overflow the tree
        }
        long sum = 0L;
        // Walk backwards through the blocks that cover 1..index.
        for (int i = index; i > 0; i -= i & -i) {
            sum += tree[i];
        }
        return sum;
    }

    /** Number of ranks (distinct values) this tree was built for. */
    public int size() {
        return size;
    }

    /**
     * Returns a readable copy of the internal tree array, used by the
     * dry-run trace so the report can show the BIT state after each
     * update. Index 0 of the copy is always 0 (unused).
     */
    public int[] snapshot() {
        int[] copy = new int[tree.length];
        System.arraycopy(tree, 0, copy, 0, tree.length);
        return copy;
    }

    /**
     * Formats the tree as "BIT = [0, t1, t2, ...]" for the dry run.
     */
    @Override
    public String toString() {
        StringBuilder sb = new StringBuilder("BIT = [");
        for (int i = 0; i < tree.length; i++) {
            sb.append(tree[i]);
            if (i < tree.length - 1) {
                sb.append(", ");
            }
        }
        return sb.append(']').toString();
    }
}
