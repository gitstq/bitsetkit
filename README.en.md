# BitsetKit

Zero-dependency Python 3 bitset tools: fixed/dynamic bitsets, set/clear/flip, AND/OR/NOT/XOR, popcount and first-set lookup, range operations, iterating set indices, bytes/int/string conversion, and a CLI. Bit index 0 is the least-significant bit.

## Install

No installation needed; run from the project root (Python 3.8+, standard library only):

```bash
python3 -m bitsetkit count 1011   # 3
```

Or copy the `bitsetkit/` directory into your project and `import bitsetkit`.

## Usage

```python
from bitsetkit import BitSet

bs = BitSet(size=8)          # fixed size; BitSet() is dynamic and grows on demand
bs.set(3).set_range(5, 7)    # set a bit and a range [5, 7)
bs.flip(3); bs.clear(5)
print(bs.indices())          # [6]
print(bs.count(), bs.first_set(), bs.last_set())

a = BitSet.from_string("1100")
b = BitSet.from_string("1010")
print((a & b).to_string(), (a | b).to_string(), (a ^ b).to_string(), (~a).to_string())
print(a.is_subset(a | b), a.jaccard(b))

print(BitSet.from_int(11, size=8).to_string())        # 00001011
print(BitSet.from_bytes(b"\x01\x01").indices())       # [0, 8]
print(BitSet.from_indices([0, 8], size=16).to_bytes())  # b'\x01\x01'
```

## CLI

```bash
python3 -m bitsetkit and 1100 1010      # 1000
python3 -m bitsetkit or 1100 1010       # 1110
python3 -m bitsetkit not 1100           # 0011
python3 -m bitsetkit indices 1010       # 1 3
python3 -m bitsetkit from-int 5 --size 4  # 0101
python3 -m bitsetkit shift 0001 2       # 0100
```

Subcommands: `and` / `or` / `xor` / `diff` / `not` / `count` / `first` / `indices` / `to-int` / `from-int` / `shift`.

## Tests

```bash
python3 -m unittest discover -s tests
```

## License

MIT
