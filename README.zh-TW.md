# BitsetKit

零依賴 Python 3 位元集工具：固定/動態位元集、置位/清位/翻轉、AND/OR/NOT/XOR、位元計數與首個置位查找、區間操作、迭代置位下標、位元組/整數/字串互轉，以及命令列介面。位元下標 0 為最低位。

## 安裝

無需安裝，複製後在專案根目錄直接使用（Python 3.8+，僅標準庫）：

```bash
python3 -m bitsetkit count 1011   # 3
```

或把 `bitsetkit/` 目錄複製到你的專案中 `import bitsetkit`。

## 用法

```python
from bitsetkit import BitSet

bs = BitSet(size=8)          # 固定大小；BitSet() 為動態大小，按需增長
bs.set(3).set_range(5, 7)    # 置位與區間置位 [5, 7)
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

## 命令列

```bash
python3 -m bitsetkit and 1100 1010      # 1000
python3 -m bitsetkit or 1100 1010       # 1110
python3 -m bitsetkit not 1100           # 0011
python3 -m bitsetkit indices 1010       # 1 3
python3 -m bitsetkit from-int 5 --size 4  # 0101
python3 -m bitsetkit shift 0001 2       # 0100
```

子命令：`and` / `or` / `xor` / `diff` / `not` / `count` / `first` / `indices` / `to-int` / `from-int` / `shift`。

## 測試

```bash
python3 -m unittest discover -s tests
```

## 授權

MIT
