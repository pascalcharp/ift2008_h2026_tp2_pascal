import unittest
from trie import TrieNode


class MyTestCase(unittest.TestCase):
    def test_some_kwargs(self):
        node = TrieNode(Opt=2)
        self.assertFalse(node.is_word())
        self.assertEqual(2, node.get_data().get('Opt'))

    def test_set_as_word(self):
        node = TrieNode(Opt=2)
        node.set_as_word()
        self.assertTrue(node.is_word())

    def test_no_kwargs(self):
        node = TrieNode()
        self.assertEqual({}, node.get_data())

    def test_set_data_field(self):
        node = TrieNode()
        node.set_data_field('Opt', 2)
        self.assertEqual(2, node.get_data().get('Opt'))

    def test_get_data_field(self):
        node = TrieNode()
        node.set_data_field('Opt', 2)
        self.assertEqual(2, node.get_data_field('Opt'))


if __name__ == '__main__':
    unittest.main()
