"""Single source of truth for pipeline paths.

Everything resolves relative to the project root (the parent of scripts/),
so collect.py and store.py work from any working directory.
"""

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")          # raw store (exactly as fetched)
CLEAN_DIR = os.path.join(ROOT, "clean_finsa")  # clean store (engine reads only this)


# Dated outright contracts that have EXPIRED (register 144; DATA.md
# "Dated-contract lifecycle"): slug -> first UTC date on which a bar from
# its instrument id would mean the provider RECYCLED the id for another
# contract (scenario B). The collector drops and shouts about any such
# bar instead of union-merging two contracts into one file; the store's
# staleness warning skips these slugs (an archive is not stale).
ARCHIVED_CONTRACTS = {"uk100sep26": "2026-09-19"}
