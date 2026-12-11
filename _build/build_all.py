# -*- coding: utf-8 -*-
"""
Rebuild every generated part of the site, in the one order that works.

  python -B _build/build_all.py             (run from the site/ directory)

The order matters:
  1. the range builders write their pages and their blocks on index.html and
     products.html (Virongy also writes the sitemap, reading the other ranges'
     folders, so it is re-run once they exist);
  2. build_partners writes the partners band and the hero distributor line;
  3. build_menu wires the Products menu into the header of EVERY page - a range
     builder run after it writes its pages afresh and leaves them unwired;
  4. version_assets stamps the asset links last, after every page is final.
Run this rather than a single builder, so no step is left out of date.
"""
import os, runpy, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ["build_virongy", "build_sepflow", "build_cohesion", "build_jena", "build_fujirebio",
         "build_virongy",  # sitemap again, now every range folder exists
         "build_partners", "build_menu", "version_assets"]


def main():
    sys.path.insert(0, HERE)
    for step in STEPS:
        print("== %s" % step)
        runpy.run_path(os.path.join(HERE, step + ".py"), run_name="__main__")


if __name__ == "__main__":
    main()
