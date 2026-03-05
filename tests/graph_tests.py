import unittest
from graph import Node, Graph

class MyTestCase(unittest.TestCase):
    def test_overlap(self):
        node1 = Node('ACGCCAT')
        node2 = Node('CATTTGC')
        self.assertEqual(3, Graph.overlap(node1, node2))


if __name__ == '__main__':
    unittest.main()
