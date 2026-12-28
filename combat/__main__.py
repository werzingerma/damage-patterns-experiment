import argparse

from .bus import BY_NAME, dispatch
from .model import Hit

parser = argparse.ArgumentParser(description="Run the five callbacks in a specified order.")
parser.add_argument("--base", type=int, default=12)
parser.add_argument("--armor", type=int, default=5)
parser.add_argument("--limit", type=int, default=16)
parser.add_argument("--normal", action="store_true")
parser.add_argument("--order", default=",".join(BY_NAME))
args = parser.parse_args()
names = args.order.split(",")
if sorted(names) != sorted(BY_NAME):
    parser.error("Pass each callback exactly once: " + ",".join(BY_NAME))
if min(args.base, args.armor) < 0 or args.limit < 1:
    parser.error("Use nonnegative base and armor and a positive limit.")
hit = Hit(args.base, args.armor, args.limit, not args.normal)
trace = []
result = dispatch(hit, tuple(BY_NAME[name] for name in names), trace)
print(hit)
for name, value in trace:
    print(name, value)
print(result)
