import osmnx as ox
from pathlib import Path

out_dir = Path("data/geo")
out_dir.mkdir(parents=True, exist_ok=True)

gdf = ox.geocode_to_gdf("Strogino District, Moscow, Russia")
gdf.to_file(out_dir / "strogino_boundary.geojson", driver="GeoJSON")

print("Saved:", out_dir / "strogino_boundary.geojson")