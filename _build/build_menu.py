# -*- coding: utf-8 -*-
"""
Write menu.html (the shared Virongy browse panel) and wire the header of every
page to it.

  python _build/build_menu.py            (run from the site/ directory)

The panel markup is ~41 KB. Inlining it into seven pages, twice over so the
mobile drawer has its own copy, would add over half a megabyte of HTML to the
site for a menu most visitors never open - so it lives in one file that app.js
fetches the first time someone opens the menu, and the browser then caches it
for every other page.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import menu  # noqa: E402

ROOT_PAGES = ["index.html", "products.html", "scientific-platforms.html",
              "support-training.html", "about.html", "connect.html", "virongy.html",
              "sepflow.html", "cohesion.html", "jena.html", "fujirebio.html",
              "privacy-policy.html", "terms-of-use.html", "disclaimer.html"]


def all_pages():
    """Root pages plus every generated product page under virongy/ and sepflow/."""
    out = [p for p in ROOT_PAGES if os.path.exists(os.path.join(SITE, p))]
    for folder in ("virongy", "sepflow", "cohesion", "jena", "fujirebio"):
        d = os.path.join(SITE, folder)
        if os.path.isdir(d):
            out += [folder + "/" + f for f in sorted(os.listdir(d)) if f.endswith(".html")]
    return out

# The desktop nav's Products link, on the active page and on the others.
DESKTOP = re.compile(
    r'(<a(?:\s+data-navlink)?\s+href="(?:\.\./)?products\.html"[^>]*>Products</a>)')
# The mobile drawer's Products link. The "padding:12px 0" is what distinguishes
# it from the desktop link, which on products.html itself carries the same
# amber colour and would otherwise match first.
MOBILE = re.compile(
    r'(<a href="(?:\.\./)?products\.html" style="color:#(?:FD9D05|eef2f8)[^"]*'
    r'padding:12px 0[^"]*">Products</a>)')


def read(p):
    return io.open(os.path.join(SITE, p), encoding="utf-8").read()


def write(p, s):
    io.open(os.path.join(SITE, p), "w", encoding="utf-8", newline="").write(s)


def main():
    data = json.load(io.open(os.path.join(HERE, "virongy-products.json"),
                             encoding="utf-8"))
    bad, unfiled = menu.check(data["products"])
    if bad:
        raise SystemExit("taxonomy errors:\n  " + "\n  ".join(bad))

    # Further partners, in the order of the homepage hero rows: the exclusive
    # Sepflow and Cohesion ranges straight under Virongy's, then Jena.
    partners = [
        ("sepflow-products.json", "Sepflow",
         "Sepflow &ndash; Chromatography and Protein Purification Systems", "sepflow",
         "sepflow.html", "View the full Sepflow range", "Exclusive"),
        ("cohesion-products.json", "Cohesion Biosciences",
         "Cohesion Biosciences &ndash; Peptides, Assay Kits and Antibodies", "cohesion",
         "cohesion.html", "View the full Cohesion range",
         # agreement of 4 Dec 2026: exclusive for peptides only
         [("Exclusive", "Peptides"), ("Authorised", "Antibodies & kits")]),
        ("jena-products.json", "Jena Bioscience",
         "Jena Bioscience &ndash; Nucleotides, Nucleosides and Cryo-EM Grids", "jena",
         "jena.html", "View the full Jena Bioscience range", "Authorised"),
        ("fujirebio-products.json", "Fujirebio",
         "Fujirebio &ndash; Rabies Diagnostics", "fujirebio",
         "fujirebio.html", "View the Fujirebio range", "Authorised"),
    ]
    rows = []
    for fname, label, title, folder, index, range_label, status in partners:
        path = os.path.join(HERE, fname)
        if os.path.exists(path):
            cat = json.load(io.open(path, encoding="utf-8"))
            rows.append(menu.partner_branch(label, title, cat["products"], cat["categories"],
                                            folder, index, range_label, status))
    extra = (menu.partners_divider() + "".join(rows)) if rows else ""
    panel = menu.build(data["products"], data["categories"], extra)
    write("menu.html", panel + "\n")
    print("menu.html          %.1f KB, %d product links, %d branches"
          % (len(panel) / 1024.0, panel.count("virongy.html#"),
             panel.count("amp-mm-has")))

    for page in all_pages():
        s = read(page)
        # Unwire first, so re-running is idempotent no matter what a previous
        # (or buggier) run left behind.
        s = re.sub(r'<span class="amp-mm">(.*?)<span class="amp-mm-mount"[^>]*>'
                   r'</span></span>', r"\1", s, flags=re.S)
        s = s.replace('<a class="amp-mm-m" ', '<a ')
        m = DESKTOP.search(s)
        if not m:
            print("  SKIP (no desktop Products link): %s" % page)
            continue
        s = s[:m.start()] + menu.nav_item(m.group(1)) + s[m.end():]

        mm = MOBILE.search(s)
        if mm:
            link = mm.group(1).replace("<a ", '<a class="amp-mm-m" ', 1)
            s = s[:mm.start()] + link + s[mm.end():]
        write(page, s)
        print("  wired %s" % page)

    print("\n%d products filed under a virus family, %d type-only"
          % (len(data["products"]) - len(unfiled), len(unfiled)))


if __name__ == "__main__":
    main()
