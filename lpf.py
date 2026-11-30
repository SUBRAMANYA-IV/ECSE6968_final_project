import os
from pathlib import Path
import numpy as np

import keysight.ads.de as de
from keysight.ads.de import db_uu as db, workspace_is_open
from keysight.edatoolbox import util

# basic setup for the final project.
# structured as
# -workspace: rf_frontend
#   - Library: lib
#       - cell: IF_filter
#           - view: schematic
#       - cell: Mixer
#           - view: schematic
#       - cell: LNA
#           - view: schematic
#       - cell: top_level
#           - view: schematic
C_L = 1 / (2 * np.pi * 2 * 10**9 * 40)
PROJECT_NAME = "rf_frontend"
CUR_DIR = Path.cwd()
PROJECT_DIR = CUR_DIR / PROJECT_NAME
OUTPUT_PATH = CUR_DIR / PROJECT_NAME / "outputs"
LIB_DIR = PROJECT_DIR / "lib"

workspace = None
if Path.exists(PROJECT_DIR):
    print("project already exists")
    workspace = de.open_workspace(PROJECT_DIR)
    workspace = de.active_workspace()
else:
    print("project doesn't exist: creating project...")
    workspace = de.create_workspace(PROJECT_DIR)

util.safe_makedirs(str(OUTPUT_PATH))
library = None
if not Path.exists(LIB_DIR):
    print("library doesn't exist: creating library...")
    library = de.create_new_library("lib", LIB_DIR)

workspace.add_library("lib", LIB_DIR, de.LibraryMode.NON_SHARED)

# create the schematic
# recall hierarchy of library->cell->view
design = db.create_schematic("lib:lpf:schematic")

# define views of components we're gonna use so its easy to create them
resistor = de.CellviewRef("ads_rflib", "R", "symbol")
capacitor = de.CellviewRef("ads_rflib", "C", "symbol")
inductor = de.CellviewRef("ads_rflib", "L", "symbol")

# create the required components
# first check whats actually inside of ads_rflib
