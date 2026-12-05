"""The first tool: find earthquakes in the snapshot.

A tool is a normal function that the model may ask the code to run. The model never reads the CSV file. It can only
ask for `find_quakes(6.0, 5)`, and the code sends back what the function returns. No model takes part yet.
"""

import csv
import logging
from operator import itemgetter
from pathlib import Path

log = logging.getLogger(__name__)

# The committed snapshot of the USGS feed. scripts/fetch_snapshot.py writes it.
SNAPSHOT = Path(__file__).resolve().parents[2] / "data" / "quakes.csv"


def find_quakes(min_magnitude: float, limit: int = 10) -> list[dict]:
    """The earthquakes of magnitude `min_magnitude` or more, largest first, at most `limit` of them."""
    matches = []
    with SNAPSHOT.open(newline="") as file:
        for row in csv.DictReader(file):
            row["magnitude"] = float(row["magnitude"])
            if row["magnitude"] >= min_magnitude:
                matches.append(row)
    log.info("find_quakes: %d earthquakes of magnitude %s or more in the snapshot", len(matches), min_magnitude)
    matches.sort(key=itemgetter("magnitude"), reverse=True)  # equal magnitudes keep the file's order: newest first
    log.info("find_quakes: returning the %d largest", min(limit, len(matches)))
    return matches[:limit]
