import orca
import numpy as np
import pandas as pd


@orca.step("household_location_choice")
def household_location_choice(households, buildings, parcels, zones):
    hh = households.to_frame()
    bld = buildings.to_frame()
    par = parcels.to_frame()
    zn = zones.to_frame()

    relocation_rate = 0.9
    n_move = int(len(hh) * relocation_rate)
    movers = np.random.choice(hh.index, size=n_move, replace=False)

    occ = hh["building_id"].value_counts().reindex(bld.index).fillna(0).astype(int)
    free_units = (bld["residential_units"] - occ).clip(lower=0).astype(int)

    b = bld.join(par[["zone_id"]], on="parcel_id").join(zn[["avg_price", "accessibility"]], on="zone_id")

    for hid in movers:
        candidates = free_units[free_units > 0].index
        if len(candidates) == 0:
            break

        c = b.loc[candidates].copy()

        income = float(hh.loc[hid, "income"])
        affordability = income / (c["avg_price"].astype(float) + 1.0)

        beta_access = 2.0
        beta_price = 1.0
        utility = beta_access * c["accessibility"].astype(float) + beta_price * np.log(affordability + 1e-9)

        u = utility.to_numpy()
        u = u - np.max(u)
        p = np.exp(u)
        p = p / p.sum()

        chosen = np.random.choice(candidates.to_numpy(), p=p)
        hh.loc[hid, "building_id"] = int(chosen)
        free_units.loc[chosen] -= 1

    orca.add_table("households", hh)