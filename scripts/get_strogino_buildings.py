import geopandas as gpd
import osmnx as ox
from pathlib import Path

out_dir = Path("data/geo")
out_dir.mkdir(parents=True, exist_ok=True)

boundary = gpd.read_file(out_dir / "strogino_boundary.geojson").to_crs(epsg=4326)
poly = boundary.geometry.iloc[0]

gdf = ox.features_from_polygon(poly, tags={"building": True})
gdf = gdf[gdf.geometry.notnull()]
gdf = gdf[gdf.geometry.geom_type.isin(["Polygon", "MultiPolygon"])]

gdf = gdf.reset_index()
gdf.to_file(out_dir / "strogino_buildings.geojson", driver="GeoJSON")

print("Saved:", out_dir / "strogino_buildings.geojson")
print("Buildings:", len(gdf))