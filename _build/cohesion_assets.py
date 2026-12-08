# -*- coding: utf-8 -*-
"""
Assemble _build/cohesion-products.json, the product pictures, the logo and the
data sheets for the Cohesion Biosciences pages.

  python _build/cohesion_assets.py <raw-dir>        (run from site/)

<raw-dir> holds the working material read off Cohesion's public product pages
(cohesion-raw.json: text and specifications, prices never recorded) and the
pictures and data sheets downloaded with it. It is not kept in the repo; what
this writes is.

Writes:
  assets/cohesion-logo.webp            the logo, transparent, for the light plates
  assets/cohesion-<slug>-main.webp     4:3 product-page picture on a white plate
  assets/cohesion-<slug>-card.webp     3:2 card picture on a white plate
  assets/cohesion-<slug>-tile.webp     hero-row tile on a white plate
  assets/docs/cohesion/<SKU>.pdf       Cohesion's data sheet / technical manual
  _build/cohesion-products.json

Ampbio's status (distribution agreement, 4 Dec 2026): exclusive distributor in
India for Cohesion's peptides, authorised (non-exclusive) for antibodies and
kits. Where Cohesion's web page and its own data sheet disagree, the data sheet wins
and the choice is noted here: CAK1065 reads at 620 nm (data sheet, materials
list and standard-curve axis), not the 420 nm on the web page.
"""
import io, json, os, re, shutil, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
ASSETS = os.path.join(SITE, "assets")
DOCS = os.path.join(ASSETS, "docs", "cohesion")

PEP = "Peptides"
KIT = "Assay Kits"
AB = "Antibodies"

SPECIES = {"H": "Human", "M": "Mouse", "R": "Rat", "Mk": "Monkey"}
APPS = {"E": "ELISA", "WB": "Western blot", "IH": "Immunohistochemistry",
        "IF": "Immunofluorescence", "FC": "Flow cytometry", "IC": "Immunocytochemistry",
        "IF/IC": "Immunofluorescence / immunocytochemistry"}

# slug, SKU, category, picture file in <raw-dir>, picture caption
PRODUCTS = [
    ("beta-amyloid-1-42-human", "CCP1100", PEP, "CCP1100_1_hires.png", "Chemical structure"),
    ("substance-p", "CCP1434", PEP, "CCP1434_1.jpg", "Chemical structure"),
    ("bradykinin", "CCP1122", PEP, "CCP1122_1.jpg", "Chemical structure"),
    ("angiotensin-ii-human", "CCP1078", PEP, "CCP1078_1.jpg", "Chemical structure"),
    ("glp-1-7-36-amide", "CCP1238", PEP, "CCP1238_1_hires.png", "Chemical structure"),
    ("oxytocin", "CCP1365", PEP, "CCP1365_1.jpg", "Chemical structure"),
    # the web image is a blank blue rectangle; this is the data sheet's drawing
    ("exendin-4", "CCP1201", PEP, "CCP1201_1_hires.png", "Chemical structure"),
    ("neuropeptide-y-13-36-human", "CCP1339", PEP, "CCP1339_1.jpg", "Chemical structure"),
    ("ghrelin-human", "CCP1228", PEP, "CCP1228_1.jpg", "Chemical structure"),
    ("leuprolide", "CCP1287", PEP, "CCP1287_1.jpg", "Chemical structure"),
    ("galanin-human", "CCP1214", PEP, "CCP1214_1_hires.png", "Chemical structure"),
    ("magainin-2", "CCP1299", PEP, "CCP1299_1_hires.png", "Chemical structure"),
    ("neurotensin", "CCP1343", PEP, "CCP1343_1_hires.png", "Chemical structure"),
    ("endothelin-1-human", "CCP1190", PEP, "CCP1190_1.jpg", "Chemical structure"),
    ("kisspeptin-10", "CCP2548", PEP, "CCP2548_1.jpg", "Chemical structure"),
    ("glucagon-human", "CCP1243", PEP, "CCP1243_1_hires.png", "Chemical structure"),
    ("pyruvate-carboxylase-activity-assay-kit", "CAK1262", KIT, "CAK1262_1_hires.png",
     "Representative standard curve"),
    ("glutamine-synthetase-activity-assay-kit", "CAK1021", KIT, "CAK1021_2_hires.png",
     "Positive control in a 96-well plate assay"),
    ("glutaminase-activity-assay-kit", "CAK1065", KIT, "CAK1065_1_hires.png",
     "Representative standard curve"),
    ("anti-bcl2-rabbit-mab", "CMA1199", AB, "CMA1199_3.jpg",
     "Immunofluorescence of BCL2 in HepG2 cells"),
    ("anti-netrin-1-antibody", "CPA2389", AB, "CPA2389_2.jpg",
     "Immunohistochemistry of Netrin 1 in human brain"),
    ("mouse-anti-human-igg-fab-af647", "CSA3835", AB, "CSA3835_1.png",
     "AcalephFluor dye family emission spectra"),
]

# The peptides fill the homepage hero row.
FEATURED = [p[0] for p in PRODUCTS if p[2] == PEP]

# Summaries: Cohesion's own wording where it has a paragraph, otherwise the facts
# from its specification rows, nothing added.
SUMMARY = {
    "CCP1339": ("Neuropeptide Y (13-36), human, is a synthetic C-terminal fragment of "
                "neuropeptide Y, residues 13 to 36, supplied as a lyophilised powder of "
                "> 95% purity."),
    # Cohesion's one sentence, with the spec facts it needs to stand alone.
    "CCP1343": ("Neurotensin, pGlu-Leu-Tyr-Glu-Asn-Lys-Pro-Arg-Arg-Pro-Tyr-Ile-Leu-OH, is a "
                "tridecapeptide with a wide spectrum of pharmacological effects, supplied as a "
                "synthetic lyophilised powder of > 95% purity."),
    # Cohesion's opening sentences; the rest of its paragraph names reviewers
    # without references (CCP1190) or has a typo, "glucacon" (CCP1243).
    "CCP1190": ("Endothelin-1, a 21-amino acid peptide from vascular endothelial cells of "
                "different mammalian species, is one of the most potent vasoconstrictors. "
                "ET-1 exerts a wide variety of effects on both vascular and non-vascular "
                "(e.g. heart, lung, brain) tissues."),
    "CCP1243": ("Glucagon is a 29 amino acid containing peptide hormone processed from "
                "proglucagon. As a counterregulatory hormone for insulin, glucagon plays a "
                "critical role in maintaining glucose homeostasis in vivo in both animals and "
                "humans. Not surprisingly, glucagon and glucagon receptor have been pursued "
                "extensively as potential targets for the therapeutic treatment of diabetes."),
    # No Application text on Cohesion's page or data sheet: spec facts only.
    "CCP2548": ("Kisspeptin-10, Tyr-Asn-Trp-Asn-Ser-Phe-Gly-Leu-Arg-Phe-NH2, is a synthetic "
                "C-terminally amidated peptide supplied as a lyophilised powder of > 95% "
                "purity."),
    "CMA1199": ("Recombinant rabbit monoclonal antibody to BCL2 (apoptosis regulator Bcl-2). "
                "It recognises endogenous levels of BCL2 protein in human, mouse and rat "
                "samples and is validated for western blot, immunohistochemistry and "
                "immunofluorescence / immunocytochemistry."),
    "CPA2389": ("Rabbit polyclonal antibody to Netrin 1, raised against a synthetic peptide "
                "from the C-terminal region of human Netrin 1 and purified by immunogen "
                "affinity chromatography. It recognises endogenous levels of Netrin 1 in "
                "human, mouse and monkey samples, for western blot and immunohistochemistry."),
    "CSA3835": ("Mouse monoclonal secondary antibody to human IgG Fab, labelled with "
                "AcalephFluor647 (Ex/Em 650/665 nm). It reacts specifically with human IgG1 "
                "Fab and not with IgM, IgA or IgE, for ELISA, immunohistochemistry, "
                "immunofluorescence and flow cytometry."),
}

# Spec rows that repeat the summary or the page heading are left out.
SKIP_ROWS = {"Description", "Application"}


def plate(src, w, h, path, fill=0.84, cap=2.4):
    """The picture centred on white, at most `fill` of the plate either way."""
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, "white")
        bg.alpha_composite(im)
        im = bg
    im = im.convert("RGB")
    s = min(w * fill / im.width, h * fill / im.height, cap)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    out = Image.new("RGB", (w, h), "white")
    out.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    out.save(path, "WEBP", quality=88, method=6)


def logo(raw):
    im = Image.open(os.path.join(raw, "logo.png")).convert("RGBA")
    im = im.crop(im.getbbox())
    h = 120
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    im.save(os.path.join(ASSETS, "cohesion-logo.webp"), "WEBP", quality=92, method=6,
            lossless=False)


def spec_group(name, rows):
    rows = [[k, v] for k, v in rows if v]
    return {"group": name, "rows": rows} if rows else None


def expand(codes, table):
    return ", ".join(table.get(c.strip(), c.strip()) for c in codes.split(",")) if codes else ""


def build_product(slug, sku, cat, pic, caption, r):
    sr = dict(r["spec_rows"])
    if sku == "CAK1065":
        sr["Platform"] = "Microplate reader 620 nm"
    summary = (SUMMARY.get(sku) or r.get("background_from_datasheet")
               or sr.get("Application") or r["description"])
    p = {"slug": slug, "name": r["name"], "sku": sku, "category": cat, "summary": summary,
         "features": [], "applications": [], "contents": [], "specs": [], "options": [],
         "publications": [], "picture_caption": caption}

    p["options"].append({"label": "Pack sizes", "values": r["pack_sizes"]})
    head = r.get("header") or {}
    if cat == PEP:
        rows = [("Catalogue number", sku), ("Source", head.get("Source"))]
        rows += [(k, v) for k, v in sr.items() if k not in SKIP_ROWS and k != "Storage/Stability"]
        p["specs"].append(spec_group("Product data", rows))
        p["specs"].append(spec_group("Shipping and storage", [
            ("Storage", sr.get("Storage/Stability")), ("Intended use", "For research use only")]))
    elif cat == KIT:
        rows = [("Catalogue number", sku)]
        rows += [(k, v) for k, v in sr.items() if k not in SKIP_ROWS and k != "Storage/Stability"]
        p["specs"].append(spec_group("Assay data", rows))
        kc = r.get("kit_components") or {}
        p["contents"] = ["%s – %s%s" % (c["component"], c["volume"],
                                              (" (store at %s)" % c["storage"]) if c["storage"] else "")
                         for c in kc.get("rows", [])]
        p["specs"].append(spec_group("Also required (not supplied)",
                                     [("Equipment and materials",
                                       "; ".join(kc.get("materials_required_not_provided", [])))]))
        p["specs"].append(spec_group("Shipping and storage", [
            ("Storage", sr.get("Storage/Stability")), ("Intended use", "For research use only")]))
    else:
        rows = [("Catalogue number", sku), ("Host", head.get("Source")),
                ("Reactivity", expand(head.get("Reactivity"), SPECIES)),
                ("Applications", expand(head.get("Applications"), APPS))]
        ids = [(k, v) for k, v in sr.items() if k.startswith(("Entrez", "SwissProt", "Gene"))]
        rows += [(k, v) for k, v in sr.items() if k not in SKIP_ROWS and k != "Storage/Stability"
                 and (k, v) not in ids]
        p["specs"].append(spec_group("Antibody data", rows))
        if ids:
            p["specs"].append(spec_group("Gene and protein IDs", ids))
        p["specs"].append(spec_group("Shipping and storage", [
            ("Storage", sr.get("Storage/Stability")), ("Intended use", "For research use only")]))
    p["specs"] = [g for g in p["specs"] if g]

    seen = set()
    for pub in r.get("publications", []):
        key = re.sub(r"\W+", "", pub["title"].lower())
        if not pub.get("pmid") or key in seen:
            continue
        seen.add(key)
        p["publications"].append({"title": pub["title"], "pmid": pub["pmid"]})

    os.makedirs(DOCS, exist_ok=True)
    ds = r.get("datasheet") or {}
    if ds.get("downloaded"):
        dst = os.path.join(DOCS, "%s.pdf" % sku)
        shutil.copyfile(os.path.join(RAW, ds["file"]), dst)
        p["docs"] = [{"label": "Technical manual" if cat == KIT else "Data sheet",
                      "path": "assets/docs/cohesion/%s.pdf" % sku}]
    else:
        p["docs"] = []

    src = os.path.join(RAW, pic)
    plate(src, 1200, 900, os.path.join(ASSETS, "cohesion-%s-main.webp" % slug))
    plate(src, 660, 440, os.path.join(ASSETS, "cohesion-%s-card.webp" % slug))
    plate(src, 660, 444, os.path.join(ASSETS, "cohesion-%s-tile.webp" % slug), fill=0.9)
    p["image"] = "assets/cohesion-%s-card.webp" % slug
    p["hero_image"] = "assets/cohesion-%s-main.webp" % slug
    p["tile_image"] = "assets/cohesion-%s-tile.webp" % slug
    return p


def main(raw):
    global RAW
    RAW = raw
    src = json.load(io.open(os.path.join(raw, "cohesion-raw.json"), encoding="utf-8"))
    by = {r["sku"]: r for r in src["products"] + src["peptides"] + src["peptide_alternates"]}
    logo(raw)
    products = [build_product(slug, sku, cat, pic, cap, by[sku])
                for slug, sku, cat, pic, cap in PRODUCTS]
    n = len(products)
    data = {
        "source": "cohesionbio.com product pages and data sheets, read Dec 2026",
        "categories": [PEP, KIT, AB],
        "featured": FEATURED,
        # Status per the distribution agreement of 4 Dec 2026: exclusive for
        # peptides, non-exclusive (authorised) for antibodies and kits.
        "lead": ("Ampbio is the exclusive distributor in India for Cohesion Biosciences "
                 "peptides, and an authorised distributor for its antibodies and assay kits. "
                 "This range opens with catalogue peptides, microplate activity assay kits "
                 "and primary and secondary antibodies, from a catalogue that also covers "
                 "ELISA kits, siRNA, recombinant proteins and custom peptide synthesis."),
        "meta_description": ("Exclusive distributor in India for Cohesion Biosciences "
                             "peptides, and authorised distributor for its antibodies and "
                             "colorimetric activity assay kits."),
        "banner_text": ("Ampbio is the exclusive distributor in India for Cohesion "
                        "Biosciences peptides, and an authorised distributor for its "
                        "antibodies and assay kits. %d products across catalogue peptides, "
                        "microplate activity assay kits and primary and secondary "
                        "antibodies." % n),
        "hero": {"image": "assets/plat-consumables.webp", "alt": "Reagent tubes",
                 "position": "70% center"},
        "products": products,
    }
    with io.open(os.path.join(HERE, "cohesion-products.json"), "w", encoding="utf-8",
                 newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("cohesion-products.json  %d products, %d featured" % (n, len(FEATURED)))


if __name__ == "__main__":
    main(sys.argv[1])
