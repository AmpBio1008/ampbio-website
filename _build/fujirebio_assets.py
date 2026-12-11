# -*- coding: utf-8 -*-
"""
Assemble _build/fujirebio-products.json, the product pictures and the logo for
the Fujirebio pages.

  python _build/fujirebio_assets.py <raw-dir>       (run from site/)

<raw-dir> holds what was read off Fujirebio's public product page (Dec 2026):
800-092.png (the product photograph) and logo.svg (Fujirebio's logo, dark
artwork for a light plate). It is not kept in the repo; what this writes is.

Writes:
  assets/fujirebio-logo.svg                       the logo
  assets/fujirebio-<slug>-main.webp               4:3 product-page picture
  assets/fujirebio-<slug>-card.webp               3:2 card picture
  _build/fujirebio-products.json

Ampbio's status (authorisation letter, Fujirebio Diagnostics AB, Molndal,
Sweden, 9 Dec 2026, valid to 31 Dec 2027): authorised to promote and sell on
Fujirebio's behalf, on a NON-exclusive basis, in India, the product listed
there - FITC Anti-Rabies, product number 800-092. Add products here only when
a letter covers them.

The text is Fujirebio's own: the intended-use sentence on its product page, and
the pack contents and warning as printed on the box in its product photograph.
Fujirebio's instructions for use sit behind a member login, so no data sheet is
published here.
"""
import io, json, os, shutil, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
ASSETS = os.path.join(SITE, "assets")

SLUG = "fitc-anti-rabies-monoclonal-globulin"

PRODUCTS = [{
    "slug": SLUG,
    "sku": "800-092",
    "name": "FITC Anti-Rabies Monoclonal Globulin",
    "category": "Immunofluorescence Reagents",
    "summary": ("FITC Anti-Rabies Monoclonal Globulin is used in the direct fluorescent "
                "antibody procedure for the in vitro detection of rabies in brains and "
                "submaxillary glands."),
    "features": [],
    "applications": ["Direct fluorescent antibody (DFA) procedure",
                     "In vitro detection of rabies in brains and submaxillary glands"],
    "ligands": [],
    "contents": ["1 vial FITC Anti-Rabies Monoclonal Globulin (conjugate), lyophilised",
                 "Reconstitute with 5.0 mL distilled water",
                 "Instructions for use"],
    "options": [],
    "specs": [{"group": "Product data", "rows": [
        ["Product number", "800-092"],
        ["Conjugate", "FITC (fluorescein isothiocyanate)"],
        ["Antibody", "Monoclonal"],
        ["Format", "Lyophilised, 1 vial"],
        ["Intended use", "For in vitro diagnostic use"],
        ["Warning", "Contains sodium azide"],
        ["Manufacturer", "Fujirebio"],
    ]}],
    "docs": [],
    "doc_count": 0,
    "image": "assets/fujirebio-%s-card.webp" % SLUG,
    "hero_image": "assets/fujirebio-%s-main.webp" % SLUG,
}]

# The photograph is 1000x673 with the kit in the lower middle; these crops keep
# the box, the vial and the insert, and lose empty backdrop.
CROPS = {"main": (135, 43, 975, 673), "card": (135, 113, 975, 673)}
SIZES = {"main": (1200, 900), "card": (900, 600)}


def main():
    raw = sys.argv[1]
    shutil.copyfile(os.path.join(raw, "logo.svg"), os.path.join(ASSETS, "fujirebio-logo.svg"))
    photo = Image.open(os.path.join(raw, "800-092.png")).convert("RGB")
    for kind, box in CROPS.items():
        im = photo.crop(box).resize(SIZES[kind], Image.LANCZOS)
        im.save(os.path.join(ASSETS, "fujirebio-%s-%s.webp" % (SLUG, kind)), "WEBP",
                quality=86, method=6)
    data = {
        "source": "fujirebio.com product page and product photograph, read Dec 2026",
        "categories": ["Immunofluorescence Reagents"],
        "featured": [],
        "lead": ("Ampbio is an authorised distributor in India for Fujirebio. We supply "
                 "Fujirebio's FITC Anti-Rabies Monoclonal Globulin, the conjugate for the "
                 "direct fluorescent antibody test for rabies."),
        "hero": {"image": "assets/plat-vaccine.webp", "alt": "Virus particle",
                 "position": "70% center"},
        "products": PRODUCTS,
    }
    io.open(os.path.join(HERE, "fujirebio-products.json"), "w", encoding="utf-8").write(
        json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print("fujirebio-products.json  %d product(s)" % len(PRODUCTS))


if __name__ == "__main__":
    main()
