"""Optional browser test. Requires Playwright and a Chromium browser."""
import csv
import os
from itertools import product
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def visit(page, width):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((ROOT / "docs" / "leaf.html").as_uri())
    assert page.locator("[data-key]").count() == 20
    for row in rows("leaf_cases.csv"):
        key = ",".join(row[x] for x in "abc")
        page.locator(f'[data-key="{key}"]').click()
        assert page.locator("#shape").inner_text() == "T(" + key.replace(",", ", ") + ")"
        assert page.locator("[data-vertex]").count() == int(row["n"])
        assert page.locator("#set").inner_text() == "U = {" + row["unobserved_U"].replace(" ", ", ") + "}"
        for mode in ("shared", "u"):
            page.locator("#placement").select_option(mode)
            assert page.locator("#pair option").count() == 21
            page.locator("#pair").select_option("20")
            assert "from both" in page.locator("#answer").inner_text()
            assert page.evaluate("document.documentElement.scrollWidth") <= width
    if width == 1280:
        walk(page)
    assert not errors, errors
    print(f"Explorer at {width}px passed")


def walk(page):
    seen = set()
    tied = set()
    current = page.locator('[aria-current=true]')
    for choices in product("ABC", repeat=3):
        page.locator("#reset").click()
        sizes = [5, 9, 14]
        history = []
        for depth, arm in enumerate(choices, 1):
            parent = current.get_attribute("data-key")
            history.append(parent)
            page.locator(f"[data-arm={arm}]").click()
            sizes["ABC".index(arm)] -= 1
            child = current.get_attribute("data-key")
            assert child == ",".join(map(str, sizes))
            seen.add((parent, child))
            assert page.locator("#score").inner_text() == ["21 > 20", "20 > 19", "19 = 19"][depth-1]
            if depth == 3:
                tied.add((parent, child))
        assert page.locator("#cuts button:disabled").count() == 3
        if choices == tuple("ABC"):
            assert page.locator("#routes button").count() == 6
        for parent in reversed(history):
            page.locator("#undo").click()
            assert current.get_attribute("data-key") == parent
        assert page.locator("#undo").is_disabled()
        if choices != tuple("CCC"):
            page.locator("[data-arm=A]").click()  # exercise reset on the next pass
    assert len(seen) == 30 and len(tied) == 18
    for i, parent in enumerate(["4,9,14", "5,8,14"]):
        page.locator("#routes button").nth(i).click()
        assert current.get_attribute("data-key") == "4,8,14"
        page.locator("#undo").click()
        assert current.get_attribute("data-key") == parent
        page.locator("#reset").click()
    print("All 27 orders, 30 links and 18 transitions to ties passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or shutil.which("chromium"))
        for size in (320, 390, 1280):
            tab = browser.new_page(viewport={"width": size, "height": 900}, offline=True)
            visit(tab, size)
            tab.close()
        browser.close()
