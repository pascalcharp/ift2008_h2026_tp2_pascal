import uuid

ALPHABET = {'A', 'T', 'G', 'C', 'N'}


class TrieNode:
    """
    Un node du trie.

    Attributs:

    children: nodes enfants
    terminal: true si le node correspond à une séquence complète dans le trie
    additional_data: méta données, par-exemple les nodes adjacents pour le graphe de recouvrement.
    """
    def __init__(self, terminal=False, **kwargs):
        self.children = {'A': None, 'T': None, 'G': None, 'C': None, 'N': None}
        self.terminal = terminal
        self.additional_data = kwargs

    def set_as_word(self):
        self.terminal = True

    def is_word(self):
        return self.terminal

    def get_data(self):
        return self.additional_data

    def set_data_field(self, key, value):
        self.additional_data[key] = value

    def get_data_field(self, key):
        return self.additional_data[key]


class Trie:
    """
    Classe implantant un arbre de préfixes contenant des séquences d'adn.  Un graphe de recouvrement
    préfixe-suffixe peut ensuite être construit, et la séquence originale peut être déduite d'après
    ce graphe avec un circuit hamiltonien.

    Attributs:
    index: un dict dont les clés sont des noms de séquences et les valeurs sont les nodes correspondants.
    epsilon: node root du trie correspondant à la séquence vide.
    """

    def __init__(self):
        """
        Constructeur: initialise le node root, ou epsilon de l'arbre à préfixe, et l'index contenant
        la liste des nodes par nom.
        """
        self.epsilon = TrieNode()
        self.index = {}

    def aux_insert(self, node, word, original_word=None):
        """
        Méthode auxiliaire d'insertion d'un nouveau mot dans le trie.
        :param node: Node root du sous-arbre où on insère
        :param word: Mot à insérer
        :param original_word: Mot original dont word est un suffixe
        :return: une référence au node inséré
        """
        if not word:
            node.set_as_word()
            node.set_data_field('original_word', original_word)
            return node
        else:
            symbol = word[0]
            suffix = word[1:]
            if node.children[symbol] is None:
                node.children[symbol] = TrieNode()
            return self.aux_insert(node.children[symbol], suffix, original_word)

    def insert(self, word, name=None):
        """
        Insérer une nouvelle séquence dans le trie.
        :param word: Séquence à insérer
        :param name: Nom de la séquence
        :return: None
        """
        if name is None:
            name = str(uuid.uuid4())
        self.index[name] = self.aux_insert(self.epsilon, word, word)

    def get_word_nodes_from_starting_node(self, node):
        """
        Retourne l'ensemble de tous les nodes séquence d'un sous-arbre (donc les nodes représentant une
        séquence complète)
        :param node: root du sous-arbre
        :return: l'ensemble des nodes séquences
        """
        return set(self.aux_iter_nodes(node))

    def __iter__(self):
        """
        Itérateur retournant les séquences du trie
        :return:
        """
        return self.aux_iter(self.epsilon, [])

    def aux_iter(self, node, current_word):
        """
        Méthode récursive permettant de retourner toutes les séquences du trie
        :param node: root node du sous-arbre
        :param current_word: préfixe allant jusqu'au root node
        :return: la prochaine séquence stockée dans le trie
        """
        if node.is_word():
            yield ''.join(current_word)
        for symbol, child_node in node.children.items():
            if child_node is not None:
                current_word.append(symbol)
                yield from self.aux_iter(child_node, current_word)
                current_word.pop()

    def iterate_nodes(self):
        """
        Itérateur retournant des références aux nodes-séquences
        :return:
        """
        return self.aux_iter_nodes(self.epsilon)

    def aux_iter_nodes(self, node):
        """
        Méthode récursive permettant d'itérer sur les nodes-séquences
        :param node: root node de la récursion
        :return: le prochain node-séquence
        """
        if node.is_word():
            yield node
        for child_node in node.children.values():
            if child_node is not None:
                yield from self.aux_iter_nodes(child_node)

    def get_overlapping_nodes_for_node(self, node, min_length=3):
        """
        Poour un node séquence cible donné, explore tous les autres nodes séquences et génère l'ensemble des
        nodes dont le préfixe correspond à un suffixe du node cible, avec un recouvrement d'au-moins min-length
        caractères.
        :param node: node séquence cible
        :param min_length: longueur minimale acceptée pour le recouvrement
        :return: un dict dont les clés sont les nodes dont le préfixe est un suffixe du node cible et
        les valeurs sont la longueur de recouvrement.
        """
        overlapping_nodes = {}
        sequence = node.get_data_field('original_word')
        for i in range(min_length, len(sequence)):
            suffix = sequence[-i:]
            matching_nodes = self.get_matching_nodes_for_suffix(suffix)
            for match_node, overlap_length in matching_nodes.items():
                if match_node != node:
                    overlapping_nodes[match_node] = overlap_length
        return overlapping_nodes

    def get_matching_nodes_for_suffix(self, suffix):
        """
        Trouve tous les nodes séquences dont le préfixe est le suffixe indiqué.
        :param suffix: suffixe qui doit être un préfixe des nodes trouvés
        :return: un dict dont les clés sont les nodes et les valeurs sont la longueur du suffixe
        """
        matching_nodes = {}
        length = len(suffix)

        current_node = self.epsilon
        for symbol in suffix:
            if current_node.children[symbol] is not None:
                current_node = current_node.children[symbol]
            else:
                current_node = None
                break
        if current_node is not None:
            matching_nodes.update({node: length for node in self.get_word_nodes_from_starting_node(current_node)})
        return matching_nodes

    def build_graph(self, min_length=3):
        """
        Une fois le trie construit, construit un graphe de recouvrement préfixe-suffixe des séquences
        stockées, si le recouvrement est d'au-moins min_length
        :param min_length: recouvrement minimal accepté
        :return: None
        """
        for node in self.iterate_nodes():
            neighbors = self.get_overlapping_nodes_for_node(node, min_length)
            node.set_data_field('adjacent_nodes', neighbors)

    def get_graph_statistics(self):
        """
        Génère des informations sur le graphe construit
        :return: Un string contenant le nombre de nodes, le nombre d'arêtes et le nombre de nodes avec
        des arêtes sortantes.
        """
        graph_stats = {}
        no_nodes = 0
        no_edges = 0
        no_outgoing_nodes = 0

        for node in self.iterate_nodes():
            no_nodes += 1
            edges = len(node.get_data_field('adjacent_nodes'))
            if edges > 0:
                no_edges += edges
                no_outgoing_nodes += 1

        graph_stats['no_nodes'] = no_nodes
        graph_stats['no_edges'] = no_edges
        graph_stats['no_outgoing_nodes'] = no_outgoing_nodes
        return graph_stats

    def get_graph_representation(self):
        """
        Génère une représentation textuelle du graphe construit sous forme de liste d'adjacence
        :return: string
        """
        graph_representation = {}
        for node in self.iterate_nodes():
            key = node.get_data_field('original_word')
            val = {n.get_data_field('original_word'): d for (n, d) in node.get_data_field('adjacent_nodes').items()}
            graph_representation[key] = val
        return graph_representation

    def clear_graph(self):
        for node in self.iterate_nodes():
            node.set_data_field('adjacent_nodes', {})

    def find_best_match_for_node(self, node, used_nodes):
        """
        Pour un node séquence donné, retourne le node ayant le plus grand recouvrement, ne se trouvant pas
        dans l'ensemble used_nodes
        :param node: node cible
        :param used_nodes: nodes déjà évalués
        :return: un tuple (node, int)
        """
        best_match = None
        best_match_length = 0
        for match_node, overlap_length in node.get_data_field('adjacent_nodes').items():
            if match_node not in used_nodes and overlap_length > best_match_length:
                best_match = match_node
                best_match_length = overlap_length
        return best_match, best_match_length

    def build_node_sequence(self, start_node):
        """
        Génère une suite de node constituant un circuit hamiltonien du graphe, en utilisant un algorithme
        greedy.
        :param start_node: Node de départ
        :return: Liste des nodes constituant un circuit hamiltonien ou None si c'est impossible
        """
        sequence = [start_node]
        used = {start_node}
        current_node = start_node
        while len(used) < len(self.index):
            best_node, best_length = self.find_best_match_for_node(current_node, used)
            if best_node is not None:
                sequence.append(best_node)
                used.add(best_node)
                current_node = best_node
            else:
                return None
        return sequence

    def build_sequence(self, start_node_name):
        """
        Reconstruit la séquence originale d'une série de lectures, à partir d'un node de départ
        :param start_node_name: (string) nom de la séquence de départ
        :return: La séquence reconstruite ou None
        """
        sequence = self.build_node_sequence(self.index[start_node_name])
        if sequence is None:
            return None

        text = sequence[0].get_data_field('original_word')
        previous_node = sequence[0]
        for node in sequence[1:]:
            overlap_length = previous_node.get_data_field('adjacent_nodes')[node]
            text += node.get_data_field('original_word')[overlap_length:]
            previous_node = node
        return text


    @staticmethod
    def validate_sequence(sequence):
        """
        Vériife que la séquence est valide.
        :param sequence: (string) séquence d'adn
        :return: False si un caractère autre que ACGTN s'y trouve
        """
        for symbol in sequence:
            if symbol not in ALPHABET:
                return False
        return True

    @classmethod
    def from_fasta(cls, fasta_file):
        """
        Construit un trie d'après un fichier fasta
        :param fasta_file: fichier fasta
        :return: un trie
        """
        trie = cls()
        with open(fasta_file, 'r') as f:
            for line in f:
                if line.startswith('>'):
                    name = line[1:].strip()
                    continue
                word = line.strip()
                if not cls.validate_sequence(word):
                    raise ValueError(f"Invalid sequence: {word}")
                trie.insert(word, name)
        return trie


if __name__ == "__main__":
    # Exemple de programme driver pour la classe Trie
    # 1. Construire le trie
    # 2. build_graph avec le recouvrement minimal voulu
    # 3. build_sequence
    # 4. clear_graph rinse and repeat

    def run_experiment(n, trie, control):
        print("Génération du graphe\n")
        trie.build_graph(n)
        print("Génération complète\n")

        print(f"Experiment {n}:\n {trie.get_graph_statistics()}")

        print("Génération  de la séquence:\n")
        seq = trie.build_sequence('seq1')
        if seq is None:
            print("Échec de la génération\n")
        else:
            print("Génération réussie!\n")
            if (seq == control[:-1]):
                print("Séquence reconstruite valide!\n")
            else:
                print("Séquence reconstruite erronée...\n")
        trie.clear_graph()



    my_trie = Trie.from_fasta('input_reads.fa')
    control = ""
    with open('NC_012920.1.fa', 'r') as f:
        for line in f:
            if line.startswith('>'):
                continue
            control += line.strip()

    for i in range(2, 50):
        run_experiment(i, my_trie, control)


