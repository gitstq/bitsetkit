import unittest

from bitsetkit import BitSet
from bitsetkit.cli import main


class TestBasic(unittest.TestCase):
    def test_set_and_test(self):
        bs = BitSet(size=8)
        bs.set(3)
        self.assertTrue(bs.test(3))
        self.assertFalse(bs.test(2))
        self.assertTrue(bs[3])

    def test_clear_and_flip(self):
        bs = BitSet.from_indices([1, 2], size=8)
        bs.clear(1)
        self.assertEqual(bs.indices(), [2])
        bs.flip(2).flip(5)
        self.assertEqual(bs.indices(), [5])

    def test_set_value_false(self):
        bs = BitSet.from_indices([0], size=4)
        bs.set(0, False)
        self.assertTrue(bs.none())

    def test_setitem_contains(self):
        bs = BitSet(size=4)
        bs[2] = True
        self.assertIn(2, bs)
        self.assertNotIn(1, bs)
        self.assertNotIn(99, bs)

    def test_fixed_out_of_range(self):
        bs = BitSet(size=4)
        with self.assertRaises(IndexError):
            bs.set(4)
        with self.assertRaises(IndexError):
            bs.test(-1)

    def test_dynamic_grows(self):
        bs = BitSet()
        bs.set(100)
        self.assertEqual(len(bs), 101)
        self.assertEqual(bs.count(), 1)

    def test_invalid_constructor(self):
        with self.assertRaises(ValueError):
            BitSet(size=-1)
        with self.assertRaises(ValueError):
            BitSet(size=2, bits=4)
        with self.assertRaises(ValueError):
            BitSet(bits=-1)

    def test_copy_independent(self):
        bs = BitSet.from_indices([1], size=8)
        cp = bs.copy()
        cp.set(2)
        self.assertEqual(bs.indices(), [1])

    def test_resize(self):
        bs = BitSet.from_indices([1], size=8)
        self.assertEqual(bs.resize(16).size, 16)
        self.assertIsNone(bs.resize(None).size)
        with self.assertRaises(ValueError):
            bs.resize(1)


class TestRanges(unittest.TestCase):
    def test_set_range(self):
        bs = BitSet(size=10)
        bs.set_range(2, 5)
        self.assertEqual(bs.indices(), [2, 3, 4])

    def test_clear_and_flip_range(self):
        bs = BitSet.all_set(6)
        bs.clear_range(1, 3)
        self.assertEqual(bs.indices(), [0, 3, 4, 5])
        bs.flip_range(0, 6)
        self.assertEqual(bs.indices(), [1, 2])

    def test_empty_range(self):
        bs = BitSet(size=4)
        bs.set_range(2, 2)
        self.assertTrue(bs.none())

    def test_range_errors(self):
        bs = BitSet(size=4)
        with self.assertRaises(IndexError):
            bs.set_range(0, 5)
        with self.assertRaises(ValueError):
            bs.set_range(3, 2)

    def test_count_range(self):
        bs = BitSet.from_indices([0, 2, 4, 6], size=8)
        self.assertEqual(bs.count_range(2, 6), 2)

    def test_set_clear_flip_all(self):
        bs = BitSet(size=5)
        bs.set_all()
        self.assertTrue(bs.all())
        bs.flip_all()
        self.assertTrue(bs.none())
        bs.set_all().clear_all()
        self.assertEqual(bs.count(), 0)

    def test_all_dynamic_raises(self):
        with self.assertRaises(ValueError):
            BitSet().set_all()
        with self.assertRaises(ValueError):
            BitSet().all()


class TestQueries(unittest.TestCase):
    def test_count_any_none(self):
        bs = BitSet.from_indices([0, 3, 7], size=8)
        self.assertEqual(bs.count(), 3)
        self.assertTrue(bs.any())
        self.assertFalse(bs.none())
        self.assertTrue(bool(bs))

    def test_first_next_last(self):
        bs = BitSet.from_indices([2, 5, 9], size=16)
        self.assertEqual(bs.first_set(), 2)
        self.assertEqual(bs.first_set(3), 5)
        self.assertEqual(bs.next_set(5), 9)
        self.assertEqual(bs.next_set(9), -1)
        self.assertEqual(bs.last_set(), 9)

    def test_first_set_empty(self):
        self.assertEqual(BitSet(size=8).first_set(), -1)
        self.assertEqual(BitSet(size=8).last_set(), -1)

    def test_first_clear(self):
        bs = BitSet.from_indices([0, 1, 3], size=8)
        self.assertEqual(bs.first_clear(), 2)
        self.assertEqual(BitSet.all_set(4).first_clear(), -1)
        self.assertEqual(BitSet.from_indices([0]).first_clear(), 1)

    def test_iter_indices(self):
        bs = BitSet.from_indices([9, 1, 4], size=16)
        self.assertEqual(list(bs), [1, 4, 9])


class TestOps(unittest.TestCase):
    def setUp(self):
        self.a = BitSet.from_string("1100")
        self.b = BitSet.from_string("1010")

    def test_and_or_xor(self):
        self.assertEqual((self.a & self.b).to_string(), "1000")
        self.assertEqual((self.a | self.b).to_string(), "1110")
        self.assertEqual((self.a ^ self.b).to_string(), "0110")

    def test_diff_and_not(self):
        self.assertEqual((self.a - self.b).to_string(), "0100")
        self.assertEqual((~self.a).to_string(), "0011")

    def test_not_dynamic_raises(self):
        with self.assertRaises(ValueError):
            ~BitSet.from_indices([0])

    def test_size_mismatch(self):
        with self.assertRaises(ValueError):
            BitSet(size=4) & BitSet(size=8)

    def test_dynamic_adopts_size(self):
        result = BitSet.from_indices([1]) | BitSet(size=8)
        self.assertEqual(result.size, 8)

    def test_subset_superset_intersects(self):
        small = BitSet.from_indices([1], size=8)
        big = BitSet.from_indices([1, 2], size=8)
        self.assertTrue(small.is_subset(big))
        self.assertTrue(big.is_superset(small))
        self.assertTrue(small.intersects(big))
        self.assertFalse(BitSet.from_indices([3], size=8).intersects(big))

    def test_jaccard(self):
        self.assertAlmostEqual(self.a.jaccard(self.b), 1 / 3)
        self.assertEqual(BitSet(size=4).jaccard(BitSet(size=4)), 1.0)

    def test_shifts(self):
        bs = BitSet.from_string("0001")
        self.assertEqual((bs << 2).to_string(), "0100")
        self.assertEqual((BitSet.from_string("1000") >> 3).to_string(), "0001")
        # fixed size truncates overflow
        self.assertEqual((BitSet.from_string("1000") << 1).to_string(), "0000")
        with self.assertRaises(ValueError):
            bs << -1

    def test_equality_hash(self):
        self.assertEqual(BitSet.from_string("101"), BitSet.from_string("101"))
        self.assertNotEqual(BitSet.from_string("101"), BitSet.from_string("0101"))
        self.assertEqual(len({BitSet(size=4), BitSet(size=4)}), 1)


class TestConversions(unittest.TestCase):
    def test_from_string(self):
        bs = BitSet.from_string("1010")
        self.assertEqual(bs.indices(), [1, 3])
        self.assertEqual(bs.size, 4)
        self.assertEqual(BitSet.from_string("1010_1100").size, 8)
        with self.assertRaises(ValueError):
            BitSet.from_string("102")

    def test_to_string_group(self):
        bs = BitSet.from_string("10101100")
        self.assertEqual(bs.to_string(), "10101100")
        self.assertEqual(bs.to_string(group=4), "1010_1100")
        self.assertEqual(str(BitSet(size=0)), "")

    def test_int_roundtrip(self):
        bs = BitSet.from_int(0b1011, size=8)
        self.assertEqual(bs.to_int(), 11)
        self.assertEqual(bs.to_string(), "00001011")

    def test_bytes_roundtrip_little(self):
        bs = BitSet.from_indices([0, 8], size=16)
        data = bs.to_bytes()
        self.assertEqual(data, b"\x01\x01")
        self.assertEqual(BitSet.from_bytes(data), bs)

    def test_bytes_big(self):
        bs = BitSet.from_bytes(b"\x01\x00", byteorder="big")
        self.assertEqual(bs.indices(), [8])
        self.assertEqual(bs.to_bytes(byteorder="big"), b"\x01\x00")
        with self.assertRaises(ValueError):
            bs.to_bytes(byteorder="middle")

    def test_to_list(self):
        self.assertEqual(BitSet.from_string("101").to_list(), [True, False, True])

    def test_all_set(self):
        self.assertEqual(BitSet.all_set(4).to_string(), "1111")
        self.assertEqual(BitSet.all_set(0).count(), 0)

    def test_repr(self):
        self.assertIn("BitSet(size=4", repr(BitSet(size=4)))


class TestCli(unittest.TestCase):
    def test_cli_and_count(self):
        import contextlib
        import io

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = main(["and", "1100", "1010"])
        self.assertEqual(rc, 0)
        self.assertEqual(out.getvalue().strip(), "1000")

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(["count", "1011"])
        self.assertEqual(out.getvalue().strip(), "3")

    def test_cli_from_int_and_error(self):
        import contextlib
        import io

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(["from-int", "5", "--size", "4"])
        self.assertEqual(out.getvalue().strip(), "0101")
        self.assertEqual(main(["count", "102"]), 2)


if __name__ == "__main__":
    unittest.main()
