import csv
import pandas as pd
import os
from pathlib import Path

# filters and prints specs from the csv
# lib->cell->view/param

CUR_DIR = Path.cwd()
CSV_DIR = CUR_DIR / "impedence_matching" / "outputs" / "library_dump.csv"

# filters based on provided arguments
df = pd.read_csv(CSV_DIR)
print(df.head())
while True:
    filt_vals = df

    lib = input("lib:")
    if lib != "":
        filt_vals = filt_vals[(filt_vals["library"] == lib)]
        print(filt_vals)

    cell = input("cell:")
    if cell != "":
        filt_vals = filt_vals[(filt_vals["cell"] == cell)]
        print(filt_vals)

    view = input("view:")
    if view != "":
        filt_vals = filt_vals[(filt_vals["view"] == view)]
        print(filt_vals)

    param = input("param:")
    if param != "":
        filt_vals = filt_vals[(filt_vals["value"] == param)]
        print(filt_vals)

    print(filt_vals.to_string())
    pass
