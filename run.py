import pandas as pd
import orca
import matplotlib.pyplot as plt
from pathlib import Path
import geopandas as gpd
import contextily as cx


def main():
    output_dir = Path("output")
    tables_dir = output_dir / "tables"
    figures_dir = output_dir / "figures"
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    orca.add_table("parcels", pd.read_csv("data/parcels.csv", index_col="parcel_id"))
    orca.add_table("buildings", pd.read_csv("data/buildings.csv", index_col="building_id"))
    orca.add_table("households", pd.read_csv("data/households.csv", index_col="household_id"))
    orca.add_table("zones", pd.read_csv("data/zones.csv", index_col="zone_id"))

    import models.location_choice
    import models.development

    years = range(2025, 2036)

    orca.run(
        ["simple_developer", "household_location_choice"],
        iter_vars=years
    )

    buildings = orca.get_table("buildings")
    households = orca.get_table("households")

    hh_count = (
        households
        .groupby("building_id")
        .size()
        .reindex(buildings.index, fill_value=0)
        .reset_index()
    )
    hh_count.columns = ["building_id", "number_of_hh"]

    print("=== Buildings ===")
    print(buildings)
    print()
    print("=== Households ===")
    print(households)
    print()
    print("=== HH count by building ===")
    print(hh_count.to_string(index=False))

    buildings.reset_index().to_csv(tables_dir / "buildings.csv", index=False)
    households.reset_index().to_csv(tables_dir / "households.csv", index=False)
    hh_count.to_csv(tables_dir / "hh_count_by_building.csv", index=False)

    plot_years = list(range(2025, 2035))
    counts = (
        buildings[buildings["year_built"].isin(plot_years)]
        ["year_built"]
        .value_counts()
        .reindex(plot_years, fill_value=0)
        .sort_index()
    )

    plt.bar(counts.index, counts.values)
    plt.title("New buildings by year")
    plt.xlabel("Year")
    plt.ylabel("Number of buildings")
    plt.xticks(counts.index)
    plt.yticks(range(0, int(counts.max()) + 1))
    plt.tight_layout()
    plt.savefig(figures_dir / "new_buildings_by_year.png", dpi=300)
    plt.show()
    plt.close()

    boundary = gpd.read_file("data/geo/strogino_boundary.geojson").to_crs(epsg=3857)
    bld = gpd.read_file("data/geo/strogino_buildings.geojson").to_crs(epsg=3857)

    ax = boundary.plot(
    figsize=(10, 10),
    facecolor="none",
    edgecolor="crimson",
    linewidth=2
)
    bld.plot(
    ax=ax,
    linewidth=0.2,
    alpha=0.35,
    color="steelblue"
)

    cx.add_basemap(ax, source=cx.providers.OpenStreetMap.Mapnik)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(figures_dir / "strogino_osm_buildings.png", dpi=300)
    plt.show()
    plt.close()


if __name__ == "__main__":
    main()