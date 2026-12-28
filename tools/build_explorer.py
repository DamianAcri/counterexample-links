"""Build a standalone HTML file from the two verified leaf tables."""
import argparse
import csv
import json
from pathlib import Path

if __package__:
    from . import check_case, two_patterns
else:
    import check_case
    import two_patterns

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "docs" / "leaf.html"


def load_data(directory):
    with (directory / "leaf_cases.csv").open(newline="", encoding="utf-8") as file:
        nodes = {}
        for row in csv.DictReader(file):
            u = list(map(int, row.pop("unobserved_U").split()))
            values = {k: int(v) for k, v in row.items()}
            shape = tuple(values.pop(k) for k in "abc")
            points = two_patterns.vertices(shape)
            core = (2, 8, 10) if shape[1] >= 8 else (4, 6, 10)
            shared = [points.index(v) for v in two_patterns.PATTERNS[core]]
            check_case.require(check_case.valid(shape, tuple(shared)), f"bad pattern in {shape}")
            nodes[shape] = dict(values, shape=shape, u=u, shared=shared, core=core, cuts={})
    with (directory / "leaf_steps.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            parent = tuple(int(row["parent_" + k]) for k in "abc")
            child = tuple(int(row["child_" + k]) for k in "abc")
            arm = next(i for i in range(3) if child[i] < parent[i])
            nodes[parent]["cuts"]["ABC"[arm]] = ",".join(map(str, child))
    return {",".join(map(str, k)): v for k, v in nodes.items()}


def render(directory=ROOT / "data"):
    for name, expected in check_case.outputs(proof_only=True).items():
        check_case.require((directory / name).read_text(encoding="utf-8") == expected,
                           f"mismatch in {name}")
    data = json.dumps(load_data(directory), separators=(",", ":"))
    template = Path(__file__).with_name("leaf.template.html").read_text(encoding="utf-8")
    check_case.require(template.count("/*DATA*/") == 1, "missing or duplicated data slot")
    return template.replace("/*DATA*/", data).encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    args = parser.parse_args()
    result = render()
    if args.check:
        check_case.require(PAGE.read_bytes() == result, "rebuild docs/leaf.html")
        print("Verified docs/leaf.html against its template and data.")
    else:
        PAGE.write_bytes(result)
        print("Built docs/leaf.html")
