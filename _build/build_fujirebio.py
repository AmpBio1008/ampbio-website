# -*- coding: utf-8 -*-
"""
Generate the Fujirebio range page, its product page and its card on
products.html, from _build/fujirebio-products.json.

  python _build/build_fujirebio.py          (run from the site/ directory)

Writes:
  fujirebio.html                                  range page
  fujirebio/<slug>.html                           one page per product
  products.html  between FUJIREBIO-BANNER markers distributor card

Ampbio is an AUTHORISED (non-exclusive) distributor in India for Fujirebio,
for the product its letter names (see _build/fujirebio_assets.py). One product
cannot fill a scrolling row, so Fujirebio has no row in the homepage hero; it
is named in the hero distributor line and the partners band
(build_partners.py) and in the Products menu (build_menu.py). Same page
template as the other partners (pages.py). Nothing links to fujirebio.com and
no prices are shown.
"""
import io, json, os, sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pages
from build_virongy import (HERE, SITE, AMBER, F_HEAD, F_MONO, esc, reroot, read, write,
                           replace_block, _chrome, check)
from build_sepflow import promo_banner
from build_jena import detail_html

CATALOGUE = os.path.join(HERE, "fujirebio-products.json")
DISTRIBUTOR_LINE = "Authorised Distributor in India"

PARTNER = {
    "name": "Fujirebio",
    "short": "Fujirebio",
    "dir": "fujirebio",
    "index": "fujirebio.html",
    "media_note": pages.status_note("Authorised", "Fujirebio")
                  + " &middot; For in vitro diagnostic use",
    "manufacturer_url": None,
    "quote_lead": "Tell us the product, product number and quantity you need. We will "
                  "confirm availability, lead time and pricing for delivery in India.",
}


def badge(height, margin, rel=""):
    """Same light logo plate as the other partners' badges."""
    pv, ph = int(round(height * 0.38)), int(round(height * 0.58))
    return ('<span class="amp-vlogo" style="display:inline-block;'
            'background:linear-gradient(158deg,#f7fafd 0%%,#dfe7f1 100%%);'
            'border-radius:14px;padding:%dpx %dpx;margin:%s;'
            'box-shadow:0 0 0 1px rgba(253,157,5,0.42),0 16px 40px rgba(0,0,0,0.45)">'
            '<img src="%sassets/fujirebio-logo.svg" alt="Fujirebio" '
            'style="height:%dpx;width:auto;display:block"></span>'
            % (pv, ph, margin, rel, height))


def index_body(data, cats, counts):
    hero = data["hero"]
    body = (
        '\n  <!-- ================= HERO ================= -->\n'
        '  <section class="amp-hero" style="position:relative;overflow:hidden;min-height:560px;'
        'padding-top:76px;display:flex;align-items:center">\n'
        '    <img src="%(img)s" alt="%(alt)s" style="position:absolute;inset:0;width:100%%;'
        'height:100%%;object-fit:cover;object-position:%(pos)s;display:block;z-index:0">\n'
        '    <div style="position:absolute;inset:0;z-index:1;background:linear-gradient(90deg,'
        'rgba(8,17,29,0.97) 0%%,rgba(8,17,29,0.92) 34%%,rgba(8,17,29,0.5) 68%%,'
        'rgba(8,17,29,0.18) 100%%)"></div>\n'
        '    <div style="position:absolute;inset:0;z-index:1;background:linear-gradient(0deg,'
        'rgba(8,17,29,0.6) 0%%,rgba(8,17,29,0) 42%%)"></div>\n'
        '    <div style="position:relative;z-index:2;max-width:1240px;margin:0 auto;'
        'padding:52px 32px;width:100%%">\n'
        '      <div style="max-width:720px">\n'
        '        <div style="font-family:%(fm)s;font-size:0.78rem;letter-spacing:0.24em;'
        'color:%(amber)s;text-transform:uppercase;margin-bottom:20px">%(dline)s</div>\n'
        '        %(logo)s\n'
        '        <h1 class="amp-h1" style="font-family:%(fh)s;font-weight:800;'
        'font-size:clamp(2rem,3.9vw,3.3rem);line-height:1.05;letter-spacing:-0.01em;'
        'text-transform:uppercase;margin:0 0 20px">'
        '<span style="color:#fff">Fujirebio </span>'
        '<span style="color:%(amber)s">in India.</span></h1>\n'
        '        <p style="color:#c4cede;font-size:1.1rem;line-height:1.62;margin:0 0 28px;'
        'max-width:620px">%(lead)s</p>\n'
        '        %(nav)s\n'
        '      </div>\n'
        '    </div>\n'
        '  </section>\n' % {
            "img": esc(hero["image"]), "alt": esc(hero["alt"]), "pos": hero["position"],
            "fm": F_MONO, "fh": F_HEAD, "amber": AMBER, "dline": DISTRIBUTOR_LINE,
            "logo": badge(40, "0 0 26px"), "lead": esc(data["lead"]),
            "nav": pages.category_nav(cats, counts)})
    body += pages.catbar(cats, counts, {})
    products = data["products"]
    body += "".join(
        pages.index_section(c, [p for p in products if p["category"] == c], i % 2 == 1,
                            PARTNER)
        for i, c in enumerate(cats))
    body += pages.enquiry_band("", PARTNER)
    body += pages.back_to_top()
    return body


def build_index(data):
    header, footer = _chrome()
    products = data["products"]
    counts = {c: sum(1 for p in products if p["category"] == c) for c in data["categories"]}
    cats = [c for c in data["categories"] if counts.get(c)]
    title = "Fujirebio — Authorised Distributor for India | Ampbio"
    desc = ("Authorised distributor in India for Fujirebio: FITC Anti-Rabies Monoclonal "
            "Globulin for the direct fluorescent antibody test for rabies.")
    return pages.shell(title, desc, "https://amps.bio/fujirebio.html",
                       index_body(data, cats, counts), "", header, footer)


def build_product(p, data):
    header, footer = _chrome()
    rel = "../"
    header, footer = reroot(header, rel), reroot(footer, rel)
    siblings = [q for q in data["products"] if q["category"] == p["category"]]
    i = siblings.index(p)
    prev = siblings[i - 1] if i else None
    nxt = siblings[i + 1] if i + 1 < len(siblings) else None
    others = [q for q in data["products"] if q is not p][:4]

    url = "https://amps.bio/fujirebio/%s.html" % p["slug"]
    page_p = dict(p, image=p["hero_image"])
    body = pages.product_body(
        page_p, detail_html(p, rel), pages.breadcrumb(p, rel, PARTNER),
        pages.prev_next(prev, nxt), rel,
        "%sconnect.html?product=%s" % (rel, quote("%s (%s)" % (p["name"], p["sku"]))), PARTNER)
    body += pages.related(others, p["category"], PARTNER)
    body += pages.enquiry_band(rel, PARTNER)
    return pages.shell(
        "%s | Fujirebio — Ampbio India" % p["name"],
        pages.meta_description(page_p, partner=PARTNER), url, body, rel, header, footer,
        extra_head=pages.product_jsonld(page_p, url, PARTNER))


def build_banner(data):
    """Distributor card on products.html, after Jena's."""
    hero = data["hero"]
    n = len(data["products"])
    text = ("Ampbio is an authorised distributor in India for Fujirebio. %s for the direct "
            "fluorescent antibody test for rabies."
            % ("FITC Anti-Rabies Monoclonal Globulin" if n == 1 else "%d products" % n))
    return promo_banner("fujirebio.html", DISTRIBUTOR_LINE, badge(36, "0 0 18px"),
                        hero["image"], hero["alt"], hero["position"], text,
                        "Fujirebio – Rabies Diagnostics")


def check_fujirebio(path):
    s = read(path)
    for bad in ("fujirebio.com", "$", "€", "USD", "Add to cart", "Exclusive Distributor"):
        if bad in s and not (bad == "Exclusive Distributor" and path == "index.html"):
            raise SystemExit("%s FAILED: %r must not appear" % (path, bad))
    check(path)


def main():
    data = json.load(io.open(CATALOGUE, encoding="utf-8"))
    products = data["products"]
    os.makedirs(os.path.join(SITE, "fujirebio"), exist_ok=True)
    write("fujirebio.html", build_index(data))
    for p in products:
        write("fujirebio/%s.html" % p["slug"], build_product(p, data))
    write("products.html", replace_block(read("products.html"), "FUJIREBIO-BANNER",
                                         build_banner(data)))
    for page in ["fujirebio.html"] + ["fujirebio/%s.html" % p["slug"] for p in products]:
        check_fujirebio(page)
    print("fujirebio.html    range page, %d product(s)" % len(products))
    print("products.html     Fujirebio distributor card")


if __name__ == "__main__":
    main()
