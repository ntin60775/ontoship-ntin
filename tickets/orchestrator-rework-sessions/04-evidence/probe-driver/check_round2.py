import sys
sys.path.insert(0, "/tmp/ors04-probe")
from tags import normalize_tags
got = normalize_tags("a, b, a")
assert got == ["a", "b"], f"expected deduplicated tags, got {got!r}"
print("OK", got)
