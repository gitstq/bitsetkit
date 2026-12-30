# BitsetKit

零依赖 Python 3 位集工具：固定/动态位集、置位/清位/翻转、与或非异或、位计数与首个置位查找、区间操作、迭代置位下标、字节/整数/字符串互转，以及命令行界面。位下标 0 为最低位。

## 安装

无需安装，克隆后在项目根目录直接使用（Python 3.8+，仅标准库）：

```bash
python3 -m bitsetkit count 1011   # 3
```

或把 `bitsetkit/` 目录复制到你的项目中 `import bitsetkit`。

## 用法

```python
from bitsetkit import BitSet

bs = BitSet(size=8)          # 固定大小；BitSet() 为动态大小，按需增长
bs.set(3).set_range(5, 7)    # 置位与区间置位 [5, 7)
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

## 命令行

```bash
python3 -m bitsetkit and 1100 1010      # 1000
python3 -m bitsetkit or 1100 1010       # 1110
python3 -m bitsetkit not 1100           # 0011
python3 -m bitsetkit indices 1010       # 1 3
python3 -m bitsetkit from-int 5 --size 4  # 0101
python3 -m bitsetkit shift 0001 2       # 0100
```

子命令：`and` / `or` / `xor` / `diff` / `not` / `count` / `first` / `indices` / `to-int` / `from-int` / `shift`。

## 测试

```bash
python3 -m unittest discover -s tests
```

## 许可证

MIT
