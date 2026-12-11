# -*- coding: utf-8 -*-
"""
"Our Partners" band directly under the homepage hero: one card per partner
with its logo, Ampbio's status (exclusive / authorised distributor in India),
what the range covers, and a link to it.

  python _build/build_partners.py           (run from the site/ directory)

Writes index.html between the PARTNERS-BAND markers. Product counts are read
from the catalogues, so they stay right as ranges grow. Run after the three
range builders.
"""
import io, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_virongy import (HERE, AMBER, NAVY, CARD, HAIRLINE, F_HEAD, F_MONO, esc, read,
                           write, replace_block)

# In the order of the hero rows: the exclusive ranges first, then Jena.
# Status comes from the agreements. Each partner lists (kind, scope, link):
# scope None means the whole range. Cohesion's agreement (4 Dec 2026) splits
# it: exclusive for peptides, authorised (non-exclusive) for antibodies and
# kits, so it appears in both groups of the hero line with its scope named.
PARTNERS = [
    ("virongy-products.json", "Virongy Biosciences", "USA", "assets/virongy-logo.webp",
     [("Exclusive", None, "virongy.html")],
     "Pseudoviruses, neutralization assay kits, viral protein expression vectors and "
     "transduction reagents.", "virongy.html"),
    ("sepflow-products.json", "Sepflow", "China", "assets/sepflow-logo.webp",
     [("Exclusive", None, "sepflow.html")],
     "Chromatography and protein purification systems, ChromX software, pumps and "
     "valve modules.", "sepflow.html"),
    ("cohesion-products.json", "Cohesion Biosciences", "Singapore", "assets/cohesion-logo.webp",
     [("Exclusive", "Peptides", "cohesion.html#peptides"),
      ("Authorised", "Antibodies & kits", "cohesion.html#assay-kits")],
     "Catalogue peptides, colorimetric activity assay kits and primary and secondary "
     "antibodies.", "cohesion.html"),
    ("jena-products.json", "Jena Bioscience", "Germany", "assets/jena-logo.svg",
     [("Authorised", None, "jena.html")],
     "Nucleotides, click-chemistry nucleosides, dNTPs and Quantifoil® cryo-EM grids.",
     "jena.html"),
    # authorisation letter of 9 Dec 2026: non-exclusive, one product
    ("fujirebio-products.json", "Fujirebio", "Sweden", "assets/fujirebio-logo.svg",
     [("Authorised", None, "fujirebio.html")],
     "FITC anti-rabies monoclonal globulin for the direct fluorescent antibody test for "
     "rabies.", "fujirebio.html"),
]


def status_lines(status):
    """The card's status: one block per (kind, scope), the scope after a dot.
    Exclusive in amber, authorised in grey, as in the hero line and the menu."""
    return "".join(
        '<span style="display:block;%scolor:%s">%s Distributor %s</span>'
        % ("margin-top:6px;" if i else "", AMBER if kind == "Exclusive" else "#c4cede", kind,
           ('<span class="amp-nw" style="white-space:nowrap">in India &middot; %s</span>' % esc(scope))
           if scope else "in India")
        for i, (kind, scope, _h) in enumerate(status))


def card(name, country, logo, status, blurb, href, n, span=None):
    return (
        '\n        <a class="amp-platform amp-partner" href="%(href)s" style="%(span)sdisplay:flex;'
        'flex-direction:column;align-items:flex-start;gap:14px;background:%(card)s;'
        'border:1px solid %(hair)s;border-radius:15px;padding:24px 26px 22px;'
        'text-decoration:none">\n'
        '          <span style="display:inline-flex;align-items:center;padding:9px 14px;'
        'border-radius:10px;background:linear-gradient(158deg,#f7fafd 0%%,#dfe7f1 100%%);'
        'box-shadow:0 0 0 1px rgba(253,157,5,0.42)"><img src="%(logo)s" alt="%(name)s" '
        'style="height:30px;width:auto;display:block"></span>\n'
        '          <span class="amp-partner-status" style="font-family:%(fm)s;font-size:0.72rem;letter-spacing:0.16em;'
        'text-transform:uppercase;color:%(amber)s;line-height:1.5">%(status)s</span>\n'
        '          <span style="color:#9fabbd;font-size:0.95rem;line-height:1.6">'
        '<span style="color:#fff;font-weight:700">%(name)s</span>, %(country)s. '
        '%(blurb)s</span>\n'
        '          <span style="margin-top:auto;color:%(amber)s;font-weight:700;'
        'font-size:0.9rem">View %(n)d product%(s)s <span class="amp-arrow">&rarr;</span></span>\n'
        '        </a>' % {
            "href": href, "card": CARD, "hair": HAIRLINE, "logo": logo, "name": esc(name),
            "fm": F_MONO, "amber": AMBER, "status": status_lines(status), "country": country,
            "blurb": esc(blurb), "n": n, "s": "" if n == 1 else "s",
            "span": ("grid-column:span %d;" % span) if span else ""})


def build_hero_line():
    """One line under the homepage headline naming every partner, grouped by
    status: the exclusive ranges first in amber, then the authorised ones. A
    partner whose agreement is split appears in each group, its scope named."""
    groups = []
    for kind in ("Exclusive", "Authorised"):
        names = []
        for _f, name, _c, _l, status, _b, _h in PARTNERS:
            for k, scope, href in status:
                if k == kind:
                    label = ("%s %s" % (name.split()[0], scope.lower())) if scope else name
                    names.append((label, href))
        if not names:
            continue
        links = '<span class="amp-hd-sep" aria-hidden="true">&middot;</span> '.join(
            '<a href="%s">%s</a>' % (href, esc(label)) for label, href in names)
        groups.append('<span class="amp-hd-grp amp-hd-%s"><span class="amp-hd-kind">%s '
                      'Distributor in India</span><span class="amp-hd-names">%s</span></span>'
                      % (kind.lower(), kind, links))
    return '\n      <div class="amp-hero-dist">%s</div>\n      ' % "".join(groups)


def build_band():
    live = [p for p in PARTNERS if os.path.exists(os.path.join(HERE, p[0]))]
    # Up to four partners share one row. Beyond that the exclusive partners
    # take the first row and the authorised ones the second, each row filling
    # the width: a 6-column grid, cards spanning 6 / (cards in their row).
    exclusive = [p for p in live if p[4][0][0] == "Exclusive"]
    split = len(live) > 4 and 0 < len(exclusive) < len(live) and 6 % len(exclusive) == 0 \
        and 6 % (len(live) - len(exclusive)) == 0
    cols = 6 if split else len(live)
    cards = []
    for fname, name, country, logo, status, blurb, href in live:
        n = len(json.load(io.open(os.path.join(HERE, fname), encoding="utf-8"))["products"])
        in_row = len(exclusive) if status[0][0] == "Exclusive" else len(live) - len(exclusive)
        cards.append(card(name, country, logo, status, blurb, href, n,
                          6 // in_row if split else None))
    return (
        '\n  <section style="background:%(navy)s;padding:56px 0 60px">\n'
        '    <div style="max-width:1240px;margin:0 auto;padding:0 32px">\n'
        '      <div style="display:flex;align-items:baseline;justify-content:space-between;'
        'gap:20px;flex-wrap:wrap;margin:0 0 26px">\n'
        '        <h2 style="font-family:%(fh)s;font-weight:700;font-size:clamp(1.5rem,2.6vw,2.2rem);'
        'line-height:1.1;letter-spacing:-0.01em;text-transform:uppercase;color:#fff;margin:0">'
        'Our <span style="color:%(amber)s">partners.</span></h2>\n'
        '        <div style="font-family:%(fm)s;font-size:0.74rem;letter-spacing:0.18em;'
        'color:#8b98ab;text-transform:uppercase">Distribution in India</div>\n'
        '      </div>\n'
        '      <div class="amp-partners" style="display:grid;grid-template-columns:repeat(%(cols)d,1fr);'
        'gap:20px">%(cards)s\n'
        '      </div>\n'
        '    </div>\n'
        '  </section>\n  ' % {"navy": NAVY, "fh": F_HEAD, "fm": F_MONO, "amber": AMBER,
                              "cards": "".join(cards), "cols": cols})


def main():
    home = replace_block(read("index.html"), "PARTNERS-BAND", build_band())
    home = replace_block(home, "HERO-PARTNERS", build_hero_line())
    write("index.html", home)
    print("index.html        partners band and hero distributor line, %d partners"
          % len(PARTNERS))


if __name__ == "__main__":
    main()
