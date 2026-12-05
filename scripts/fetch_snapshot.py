"""Take a snapshot of real earthquakes from the public USGS feed, and write it to data/quakes.csv.

The feed lists every earthquake of magnitude 4.5 or more in the past 30 days, as GeoJSON. The repo commits one
snapshot, so the tests and the answers stay the same. Run this script again only to take a new one.
"""

import csv
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

FEED = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_month.geojson"
SNAPSHOT = Path(__file__).resolve().parent.parent / "data" / "quakes.csv"
COLUMNS = ["id", "time_utc", "magnitude", "place", "latitude", "longitude", "depth_km"]

log = logging.getLogger("fetch_snapshot")


def utc(milliseconds: int) -> str:
    """The feed gives times in ms since 1970-01-01 UTC. The CSV keeps them readable."""
    return datetime.fromtimestamp(milliseconds / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(relativeCreated)7.0fms  %(message)s")
    with urlopen(FEED) as response:
        feed = json.load(response)
    log.info("%s: %d earthquakes, generated at %s", feed["metadata"]["title"], len(feed["features"]),
             utc(feed["metadata"]["generated"]))
    rows = []
    for quake in feed["features"]:
        longitude, latitude, depth_km = quake["geometry"]["coordinates"]  # GeoJSON puts longitude first
        # 4 decimals of a degree is about 11 m. Most networks report that; a few report 12 or 13 decimals.
        rows.append({"id": quake["id"], "time_utc": utc(quake["properties"]["time"]),
                     "magnitude": quake["properties"]["mag"], "place": quake["properties"]["place"],
                     "latitude": round(latitude, 4), "longitude": round(longitude, 4), "depth_km": depth_km})
    SNAPSHOT.parent.mkdir(exist_ok=True)
    with SNAPSHOT.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    log.info("wrote %d rows to %s", len(rows), SNAPSHOT.relative_to(SNAPSHOT.parent.parent))


if __name__ == "__main__":
    main()
