import orca
import numpy as np
import pandas as pd

@orca.step("simple_developer")
def simple_developer(buildings, parcels, year=None):
    b = buildings.to_frame()
    p = parcels.to_frame()

    #количество новых зданий в год
    n_new = np.random.randint(1, 21)  

    for _ in range(n_new):
        if len(b) == 0:
            new_id = 1
        else:
            new_id = int(b.index.max()) + 1

        parcel_id = int(p.sample(1).index[0])

        b.loc[new_id] = {
            "parcel_id": parcel_id,
            "residential_units": 50,
            "year_built": int(year)
        }

    orca.add_table("buildings", b)

