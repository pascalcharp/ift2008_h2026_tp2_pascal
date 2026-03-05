
class Node:
    def __init__(self, sequence):
        self.sequence = sequence
        self.children = {}

    def get_sequence(self):
        return self.sequence

    def get_children(self):
        return self.children

    def add_child(self, node, overlap: int):
        self.children[node] = overlap

class Graph:
    def __init__(self):
        self.nodes = set()

    def insert(self, node: Node):
        self.nodes.add(node)

    @staticmethod
    def overlap(node1: Node, node2: Node):
        str1 = node1.get_sequence()
        str2 = node2.get_sequence()

        max_length = min(len(str1), len(str2))

        max_overlap = 0
        for i in range(1, max_length + 1):
            if str1[-i:] == str2[:i]:
                max_overlap = i
        return max_overlap

    def build_graph(self, min_length=3):
        for node1 in self.nodes:
            for node2 in self.nodes:
                if node1 != node2:
                    overlap = self.overlap(node1, node2)
                    if overlap >= min_length:
                        node1.add_child(node2, overlap)

    def get_graph_statistics(self):
        graph_stats = {}
        no_nodes = 0
        no_edges = 0
        no_outgoing_nodes = 0

        for node in self.nodes:
            no_nodes += 1
            edges = len(node.get_children())
            if edges > 0:
                no_edges += edges
                no_outgoing_nodes += 1

        graph_stats['no_nodes'] = no_nodes
        graph_stats['no_edges'] = no_edges
        graph_stats['no_outgoing_nodes'] = no_outgoing_nodes
        return graph_stats

    @classmethod
    def from_fasta(cls, fasta_file):
        graph = cls()
        with open(fasta_file, 'r') as f:
            for line in f:
                if line.startswith('>'):
                    continue
                word = line.strip()
                graph.insert(Node(word))
        return graph

if __name__ == "__main__":
    my_graph = Graph.from_fasta('input_reads.fa')
    my_graph.build_graph(3)
    print(my_graph.get_graph_statistics())