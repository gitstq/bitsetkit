"""Command-line interface: python -m bitsetkit <command> ..."""
import argparse
import sys

from .core import BitSet


def _parse(text):
    return BitSet.from_string(text)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="bitsetkit", description="Bitset tools")
    sub = parser.add_subparsers(dest="command", required=True)

    for name in ("and", "or", "xor", "diff"):
        p = sub.add_parser(name, help="bitwise %s of two bit strings" % name)
        p.add_argument("a")
        p.add_argument("b")
    p = sub.add_parser("not", help="bitwise NOT")
    p.add_argument("a")
    p = sub.add_parser("count", help="count set bits")
    p.add_argument("a")
    p = sub.add_parser("first", help="first set bit index (-1 if none)")
    p.add_argument("a")
    p = sub.add_parser("indices", help="list set bit indices")
    p.add_argument("a")
    p = sub.add_parser("to-int", help="bit string to integer")
    p.add_argument("a")
    p = sub.add_parser("from-int", help="integer to bit string")
    p.add_argument("value", type=int)
    p.add_argument("--size", type=int, default=None)
    p = sub.add_parser("shift", help="shift left (positive) or right (negative)")
    p.add_argument("a")
    p.add_argument("n", type=int)

    args = parser.parse_args(argv)
    try:
        if args.command in ("and", "or", "xor", "diff"):
            a, b = _parse(args.a), _parse(args.b)
            # pad shorter to the longer fixed size for CLI convenience
            size = max(a.size, b.size)
            a, b = a.resize(size), b.resize(size)
            result = {"and": a & b, "or": a | b, "xor": a ^ b, "diff": a - b}[args.command]
            print(result.to_string())
        elif args.command == "not":
            print((~_parse(args.a)).to_string())
        elif args.command == "count":
            print(_parse(args.a).count())
        elif args.command == "first":
            print(_parse(args.a).first_set())
        elif args.command == "indices":
            print(" ".join(str(i) for i in _parse(args.a).indices()))
        elif args.command == "to-int":
            print(_parse(args.a).to_int())
        elif args.command == "from-int":
            print(BitSet.from_int(args.value, size=args.size).to_string())
        elif args.command == "shift":
            a = _parse(args.a)
            result = a << args.n if args.n >= 0 else a >> (-args.n)
            print(result.to_string())
    except (ValueError, IndexError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
