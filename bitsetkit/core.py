"""BitSet implementation backed by a Python int.

Bit index 0 is the least-significant bit.  A BitSet may be fixed-size
(operations outside ``size`` raise IndexError) or dynamic (``size=None``,
it grows on demand).  Binary operations require equal fixed sizes when
both operands are fixed; a dynamic operand adopts the other's size.
"""
from __future__ import annotations


class BitSet:
    __slots__ = ("_bits", "_size")

    def __init__(self, size=None, bits=0):
        if size is not None:
            if not isinstance(size, int) or isinstance(size, bool) or size < 0:
                raise ValueError("size must be a non-negative int or None")
        if not isinstance(bits, int) or isinstance(bits, bool) or bits < 0:
            raise ValueError("bits must be a non-negative int")
        if size is not None and bits >> size:
            raise ValueError("bits do not fit in size")
        self._size = size
        self._bits = bits

    # -- constructors -------------------------------------------------
    @classmethod
    def from_int(cls, value, size=None):
        return cls(size=size, bits=value)

    @classmethod
    def from_indices(cls, indices, size=None):
        bs = cls(size=size)
        for i in indices:
            bs.set(i)
        return bs

    @classmethod
    def from_string(cls, text, size=None):
        """Parse a '0'/'1' string; leftmost char is the highest bit.

        Underscores and spaces are ignored.  When size is None the size
        is the number of bit characters.
        """
        if not isinstance(text, str):
            raise TypeError("text must be str")
        cleaned = text.replace("_", "").replace(" ", "")
        if cleaned == "":
            return cls(size=0 if size is None else size)
        if any(c not in "01" for c in cleaned):
            raise ValueError("bit string may only contain 0/1, '_' and spaces")
        value = int(cleaned, 2)
        return cls(size=len(cleaned) if size is None else size, bits=value)

    @classmethod
    def from_bytes(cls, data, size=None, byteorder="little"):
        if byteorder not in ("little", "big"):
            raise ValueError("byteorder must be 'little' or 'big'")
        value = int.from_bytes(bytes(data), byteorder)
        if size is None:
            size = len(data) * 8
        return cls(size=size, bits=value)

    @classmethod
    def all_set(cls, size):
        return cls(size=size, bits=(1 << size) - 1 if size else 0)

    # -- basic properties ---------------------------------------------
    @property
    def size(self):
        return self._size

    @property
    def is_dynamic(self):
        return self._size is None

    def __len__(self):
        if self._size is not None:
            return self._size
        return self._bits.bit_length()

    def copy(self):
        return BitSet(size=self._size, bits=self._bits)

    def resize(self, size):
        """Return a copy with new fixed size (None = dynamic).

        Raises ValueError if set bits would be truncated.
        """
        return BitSet(size=size, bits=self._bits)

    def _check(self, index, grow=False):
        if not isinstance(index, int) or isinstance(index, bool):
            raise TypeError("index must be int")
        if index < 0:
            raise IndexError("index out of range")
        if self._size is not None and index >= self._size:
            raise IndexError("index out of range")

    # -- single-bit operations ----------------------------------------
    def set(self, index, value=True):
        self._check(index)
        if value:
            self._bits |= 1 << index
        else:
            self._bits &= ~(1 << index)
        return self

    def clear(self, index):
        return self.set(index, False)

    def flip(self, index):
        self._check(index)
        self._bits ^= 1 << index
        return self

    def test(self, index):
        self._check(index)
        return bool(self._bits >> index & 1)

    __getitem__ = test

    def __setitem__(self, index, value):
        self.set(index, bool(value))

    def __contains__(self, index):
        try:
            return self.test(index)
        except (IndexError, TypeError):
            return False

    # -- range operations ---------------------------------------------
    def _range_mask(self, start, stop):
        if start < 0 or stop < start:
            raise ValueError("require 0 <= start <= stop")
        if self._size is not None and stop > self._size:
            raise IndexError("range out of bounds")
        if stop == start:
            return 0
        return ((1 << (stop - start)) - 1) << start

    def set_range(self, start, stop, value=True):
        mask = self._range_mask(start, stop)
        if value:
            self._bits |= mask
        else:
            self._bits &= ~mask
        return self

    def clear_range(self, start, stop):
        return self.set_range(start, stop, False)

    def flip_range(self, start, stop):
        self._bits ^= self._range_mask(start, stop)
        return self

    def count_range(self, start, stop):
        return bin(self._bits & self._range_mask(start, stop)).count("1")

    def set_all(self):
        if self._size is None:
            raise ValueError("set_all requires a fixed size")
        self._bits = (1 << self._size) - 1 if self._size else 0
        return self

    def clear_all(self):
        self._bits = 0
        return self

    def flip_all(self):
        if self._size is None:
            raise ValueError("flip_all requires a fixed size")
        self._bits ^= (1 << self._size) - 1 if self._size else 0
        return self

    # -- queries --------------------------------------------------------
    def count(self):
        return bin(self._bits).count("1")

    def any(self):
        return self._bits != 0

    def none(self):
        return self._bits == 0

    def all(self):
        if self._size is None:
            raise ValueError("all() requires a fixed size")
        return self.count() == self._size

    def first_set(self, start=0):
        """Smallest set index >= start, or -1 if none."""
        if start < 0:
            raise ValueError("start must be >= 0")
        shifted = self._bits >> start
        if shifted == 0:
            return -1
        return start + (shifted & -shifted).bit_length() - 1

    def next_set(self, index):
        return self.first_set(index + 1)

    def last_set(self):
        if self._bits == 0:
            return -1
        return self._bits.bit_length() - 1

    def first_clear(self, start=0):
        """Smallest clear index >= start; -1 if fixed size and none."""
        if start < 0:
            raise ValueError("start must be >= 0")
        limit = self._size
        i = start
        while limit is None or i < limit:
            if not (self._bits >> i & 1):
                return i
            i += 1
        return -1

    def indices(self):
        result, bits = [], self._bits
        while bits:
            low = bits & -bits
            result.append(low.bit_length() - 1)
            bits ^= low
        return result

    def __iter__(self):
        return iter(self.indices())

    # -- set / bitwise operations ---------------------------------------
    def _result_size(self, other):
        if not isinstance(other, BitSet):
            raise TypeError("operand must be BitSet")
        if self._size is not None and other._size is not None:
            if self._size != other._size:
                raise ValueError("fixed sizes differ")
            return self._size
        return self._size if self._size is not None else other._size

    def __and__(self, other):
        size = self._result_size(other)
        return BitSet(size=size, bits=self._bits & other._bits)

    def __or__(self, other):
        size = self._result_size(other)
        return BitSet(size=size, bits=self._bits | other._bits)

    def __xor__(self, other):
        size = self._result_size(other)
        return BitSet(size=size, bits=self._bits ^ other._bits)

    def __sub__(self, other):  # difference: in self, not in other
        size = self._result_size(other)
        return BitSet(size=size, bits=self._bits & ~other._bits)

    def __invert__(self):
        if self._size is None:
            raise ValueError("~ requires a fixed size")
        mask = (1 << self._size) - 1 if self._size else 0
        return BitSet(size=self._size, bits=self._bits ^ mask)

    def is_subset(self, other):
        self._result_size(other)
        return self._bits & ~other._bits == 0

    def is_superset(self, other):
        self._result_size(other)
        return other._bits & ~self._bits == 0

    def intersects(self, other):
        self._result_size(other)
        return bool(self._bits & other._bits)

    def jaccard(self, other):
        self._result_size(other)
        union = bin(self._bits | other._bits).count("1")
        if union == 0:
            return 1.0
        return bin(self._bits & other._bits).count("1") / union

    # -- shifts ---------------------------------------------------------
    def __lshift__(self, n):
        if not isinstance(n, int) or n < 0:
            raise ValueError("shift must be a non-negative int")
        bits = self._bits << n
        if self._size is not None:
            bits &= (1 << self._size) - 1 if self._size else 0
        return BitSet(size=self._size, bits=bits)

    def __rshift__(self, n):
        if not isinstance(n, int) or n < 0:
            raise ValueError("shift must be a non-negative int")
        return BitSet(size=self._size, bits=self._bits >> n)

    # -- conversions ------------------------------------------------------
    def to_int(self):
        return self._bits

    def to_string(self, group=None):
        """Bit string, highest bit first, padded to size if fixed."""
        width = self._size if self._size is not None else max(1, self._bits.bit_length())
        text = format(self._bits, "0{}b".format(width)) if width else ""
        if group:
            if group <= 0:
                raise ValueError("group must be positive")
            parts = []
            while text:
                parts.append(text[-group:])
                text = text[:-group]
            text = "_".join(reversed(parts))
        return text

    def to_bytes(self, byteorder="little", length=None):
        if byteorder not in ("little", "big"):
            raise ValueError("byteorder must be 'little' or 'big'")
        if length is None:
            if self._size is not None:
                length = (self._size + 7) // 8
            else:
                length = max(1, (self._bits.bit_length() + 7) // 8)
        return self._bits.to_bytes(length, byteorder)

    def to_list(self):
        """List of bool, index 0 first."""
        return [bool(self._bits >> i & 1) for i in range(len(self))]

    # -- dunder -----------------------------------------------------------
    def __eq__(self, other):
        if not isinstance(other, BitSet):
            return NotImplemented
        return self._bits == other._bits and self._size == other._size

    def __hash__(self):
        return hash((self._bits, self._size))

    def __bool__(self):
        return self._bits != 0

    def __repr__(self):
        return "BitSet(size={!r}, bits={!r})".format(self._size, self._bits)

    def __str__(self):
        return self.to_string()
