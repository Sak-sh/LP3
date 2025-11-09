import java.util.*;

// Node class representing a character and its frequency
class Node {
    char ch;
    int freq;
    Node left, right;

    Node(char ch, int freq) {
        this.ch = ch;
        this.freq = freq;
        this.left = this.right = null;
    }
}

// Comparator for PriorityQueue (min-heap based on frequency)
class CompareNodes implements Comparator<Node> {
    public int compare(Node a, Node b) {
        return a.freq - b.freq;
    }
}

public class HuffmanEncoding {

    // Recursive function to print Huffman codes
    static void printCodes(Node root, String code) {
        if (root == null) return;

        // If it's a leaf node, print character and its code
        if (root.left == null && root.right == null && root.ch != '$') {
            System.out.println("  " + root.ch + "  :  " + code);
            return;
        }

        printCodes(root.left, code + "0");
        printCodes(root.right, code + "1");
    }

    static void huffmanEncoding(char[] characters, int[] frequency) {
        // Step 1: Create a min-heap (priority queue)
        PriorityQueue<Node> minHeap = new PriorityQueue<>(new CompareNodes());

        // Step 2: Add all characters to the heap
        for (int i = 0; i < characters.length; i++) {
            minHeap.add(new Node(characters[i], frequency[i]));
        }

        // Step 3: Combine two smallest nodes until one remains
        while (minHeap.size() > 1) {
            Node left = minHeap.poll();
            Node right = minHeap.poll();

            // Create new internal node
            Node newNode = new Node('$', left.freq + right.freq);
            newNode.left = left;
            newNode.right = right;

            minHeap.add(newNode);
        }

        // Step 4: Root of the heap is the root of Huffman Tree
        Node root = minHeap.peek();

        System.out.println("\nHuffman Codes:");
        System.out.println("--------------------");
        printCodes(root, "");
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);

        System.out.print("Enter number of characters: ");
        int n = sc.nextInt();

        char[] characters = new char[n];
        int[] frequency = new int[n];

        System.out.println("Enter characters:");
        for (int i = 0; i < n; i++) {
            characters[i] = sc.next().charAt(0);
        }

        System.out.println("Enter corresponding frequencies:");
        for (int i = 0; i < n; i++) {
            frequency[i] = sc.nextInt();
        }

        // Call Huffman Encoding
        huffmanEncoding(characters, frequency);

        sc.close();
    }
}
