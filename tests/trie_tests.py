import unittest
from trie import Trie


class TrieTests(unittest.TestCase):
    def setUp(self):
        self.trie = Trie()

        self.big_trie = Trie()
        self.big_words = {
            'ACGGTACGTT',
            'GTTAGGCTAG',
            'CTAGCTAGCA',
            'GCAAGCTAGC',
            'TAGCTAGCAG',
            'CAGCTAGAAG',
            'AAGCTAGCAC',
        }
        for word in self.big_words:
            self.big_trie.insert(word)

        self.small_trie = Trie()
        self.small_words = {'AAAC', 'ACGT', 'GTTA', 'TAAA'}
        for word in self.small_words:
            self.small_trie.insert(word)

        self.simple_seq_trie = Trie()
        self.simple_seq_words = {'ACGT', 'GTCC', 'CCTA', 'TAAA'}
        for word in self.simple_seq_words:
            self.simple_seq_trie.insert(word, name=word)


    def test_iterate_empty_trie(self):
        obtained = set()
        for word in self.trie:
            obtained.add(word)
        self.assertEqual(set(), obtained)

    def test_insert_A(self):
        self.trie.insert('A')
        obtained = set()
        for word in self.trie:
            obtained.add(word)
        self.assertEqual({'A'}, obtained)

    def test_insert_AA(self):
        self.trie.insert('AA')
        obtained = set()
        for word in self.trie:
            obtained.add(word)
        self.assertEqual({'AA'}, obtained)

    def test_insert_A_C(self):
        self.trie.insert('A')
        self.trie.insert('C')
        obtained = set()
        for word in self.trie:
            obtained.add(word)
        self.assertEqual({'A', 'C'}, obtained)

    def test_insert_multiple_words(self):
        obtained = set()
        for word in self.big_trie:
            obtained.add(word)
        self.assertEqual(self.big_words, obtained)

    def test_insert_multiple_words_and_iterate(self):
        words = set()
        sample_words = {'A', 'AAAAT', 'AAAAA', 'ACGTACGTT', 'AGGT', 'TTTGTTT', 'TATT', 'TTTT', 'TATTT', 'CCCGTACG', 'CCCGT', 'CCCGTTTA', 'CCCGTAT', 'CCCGTATT', 'GCCGCTCCA', 'GCCGT', 'GCCGTT', 'GCCGTTT'}
        for word in sample_words:
            self.trie.insert(word)
        for word in self.trie:
            words.add(word)
        self.assertEqual(sample_words, words)

    def test_get_matching_nodes_for_suffix_in_big_trie_GTT(self):
        nodes = self.big_trie.get_matching_nodes_for_suffix('GTT')
        self.assertEqual(1, len(nodes))
        for node in nodes:
            self.assertEqual('GTTAGGCTAG', node.get_data_field('original_word'))

    def test_get_matching_nodes_for_suffix_in_big_trie_GGC(self):
        nodes = self.big_trie.get_matching_nodes_for_suffix('GGC')
        self.assertEqual(0, len(nodes))

    def test_get_matching_nodes_for_suffix_in_small_trie_CA(self):
        nodes = self.big_trie.get_matching_nodes_for_suffix('CA')
        self.assertEqual(1, len(nodes))
        for node in nodes:
            self.assertEqual('CAGCTAGAAG', node.get_data_field('original_word'))

    def test_build_graph_small_trie(self):
        self.small_trie.build_graph(min_length=2)
        res = self.small_trie.get_graph_statistics()
        print(self.small_trie.get_graph_representation())
        self.assertEqual(4, res['no_nodes'])
        self.assertEqual(4, res['no_edges'])

    def test_build_graph_big_trie_min_length_2(self):
        self.big_trie.build_graph(min_length=2)
        res = self.big_trie.get_graph_statistics()
        print(self.big_trie.get_graph_representation())
        self.assertEqual(7, res['no_nodes'])
        self.assertEqual(12, res['no_edges'])

    def test_build_sequence_from_nodes(self):
        self.simple_seq_trie.build_graph(min_length=2)
        seq = self.simple_seq_trie.build_node_sequence(start_node=self.simple_seq_trie.index['ACGT'])
        self.assertEqual(['ACGT', 'GTCC', 'CCTA', 'TAAA'],  [w.get_data_field('original_word') for w in seq])

    def test_build_sequence(self):
        self.simple_seq_trie.build_graph(min_length=2)
        seq = self.simple_seq_trie.build_sequence('ACGT')
        self.assertEqual("ACGTCCTAAA", seq)




if __name__ == '__main__':
    unittest.main()
