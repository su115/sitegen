from unittest import TestCase

from sitegen.core.site import Block, BlockHandler

PATH = "sitegen.core.site"


class BlockHandlerTest(TestCase):
    def test_empty(self):
        with self.assertRaises(ValueError):
            BlockHandler.setup_blocks([])

    def test_same_block_names(self):
        blocks = [Block("templ", "aa", []), Block("templ", "aa", [])]
        with self.assertRaises(ValueError):
            BlockHandler.setup_blocks(blocks)

    def test_block_order(self):
        blocks = [
            Block("t", "aa", ["ee"]),
            Block("t", "bb", []),
            Block("t", "cc", ["dd", "bb"]),
            Block("t", "dd", []),
            Block("t", "ee", []),
            Block("t", "main", ["aa", "bb", "cc"]),
        ]
        expected_order = ["ee", "aa", "bb", "dd", "bb", "cc", "main"]

        r_blocks = BlockHandler.setup_blocks(blocks)

        result = [b.block_name for b in r_blocks]
        self.assertEqual(expected_order, result)

    def test_entry_point_exists(self):
        blocks = [
            Block("t", "aa", ["ee"]),
            Block("t", "bb", []),
            Block("t", "cc", ["dd", "bb"]),
            Block("t", "dd", []),
            Block("t", "ee", []),
        ]
        with self.assertRaises(ValueError):
            BlockHandler.setup_blocks(blocks)

    def test_cycle(self):
        blocks = [
            Block("t", "aa", ["ee"]),
            Block("t", "bb", ["cc"]),
            Block("t", "cc", ["dd", "bb"]),
            Block("t", "dd", []),
            Block("t", "ee", []),
            Block("t", "main", ["aa", "bb", "cc"]),
        ]
        with self.assertRaises(ValueError):
            BlockHandler.setup_blocks(blocks)

    def test_not_part_of_tree(self):
        blocks = [
            Block("t", "aa", ["e1111111"]),
            Block("t", "bb", []),
            Block("t", "cc", ["dd", "bb"]),
            Block("t", "dd", []),
            Block("t", "ee", []),
            Block("t", "main", ["aa", "bb", "cc"]),
        ]
        with self.assertRaises(ValueError):
            BlockHandler.setup_blocks(blocks)
