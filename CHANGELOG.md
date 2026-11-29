# Changelog

## v2.1.0 - 2026-11-29 (revision of November 2026)

**Name.** From this version the tool is called NESTOR (Neighbourhood Energy
Systems Tool for prOspective assessment and Ranking); versions up to 2.0.1 were
released as pLCA-NEST. Package names, file names and the `(pLCA-NEST)` suffix of
the activities written to the brightway databases are unchanged.

**Results change** for every scenario with a boiler (natural gas, biomethane,
LPG or hydrogen) and for every scenario with hydrogen as a fuel. Scenarios
without boilers (electric heat pumps only) are unchanged by these, but every
scenario with a heat pump changes through the refrigerant fix below.

### Bug fixes

- `energy_systems/electric_heat_pump.py`, `gas_engine_heat_pump.py`, refrigerant
  leakage: the inventory inherited from LCA4DHC emitted pentafluoroethane (R-125)
  and difluoromethane (R-32), each at the full leaked mass, whatever the gas
  chosen in the workbook ('Refrigerant gas' only switched leakage off for R290,
  and not in every row). The leaked mass (B1 2 %/a, gas engine 3 %/a; B6 4 %/a,
  rates unchanged) is now split by the mass composition of the gas
  (`energy_systems/refrigerant.py`: R32 all R-32, R410a half R-125 and half R-32,
  R290 not inventoried in any row; any other gas stops the run). New B1 exchange
  `<prefix>_MaintenanceMethaneDifluoro` (difluoromethane). The gas engine heat
  pump has no gas column and uses R32 (`refrigerant.DEFAULT_GAS`). For R32 heat
  pumps the leakage climate change falls to about one fifth (B1) and one sixth
  (B6); other categories are unchanged.

- `energy_systems/boiler.py`, combustion emissions: the inventory inherited two
  sets of emission factors, the natural-gas factors per MJ of fuel and a set of
  flue-gas components ("H": water vapour, nitrogen, oxygen, NOx, condensate)
  that corresponds to the combustion of 1 kg of hydrogen. Both were applied to
  every fuel. Natural gas, biomethane and LPG boilers therefore carried 2.83 g of
  NOx and about 9 m3 of water per MJ of fuel, which inflated Acidification,
  Eutrophication (marine, terrestrial), Photochemical Oxidant Formation,
  Particulate Matter and Water Use. The natural-gas factors now apply to the
  gaseous fuels only and the "H" set to hydrogen only, with its water converted
  from kg to m3.
- `energy_systems/boiler.py`: the CO2 and CH4 from burning biomethane (and the
  biomethane share of the gas blend) are booked as non-fossil
  (`Boiler_CarbonDioxideNonFossil`, `Boiler_MethaneNonFossil`). Climate Change:
  Total is unchanged; its fossil and biogenic components are corrected.
- Hydrogen supply: hydrogen is no longer modelled as 37.04 kWh of photovoltaic
  electricity per kg (120 MJ/kg / 3.6 / 0.9, with no electrolyser). It is the
  premise dataset of PEM electrolysis powered by open-ground photovoltaics, in kg
  (`config.H2_DATASET`, `ecoinvent_datasets._hydrogen()`; 54 kWh/kg in the 2030
  databases). Affects `boiler.py`, `gas_engine_heat_pump.py` and the CHP modules.

### New

- `config.ELECTRICITY_LV_IT`, set from the environment variable
  `PLCA_ELECTRICITY_LV_IT`: the name of an alternative Italian low-voltage
  electricity activity of the background database, used by every foreground
  electricity input (national-mix sensitivity).
- `config.H2_DATASET` can be set from the environment variable
  `PLCA_H2_DATASET`: the name of another hydrogen activity of the background
  database (electrolyser-hours sensitivity).
- README sheet in `blank_inputs/DataInput_blank.xlsm`,
  `Examples/S14_2030/DataInput_S14.xlsm` and `EndOfLifeInputParameters.xlsx`,
  with the attribution to LCA4DHC (derivation note, copyright, Apache License
  2.0, Zenodo DOI); the "EliminaFogliCreati" macro keeps it.
- Examples regenerated with this version (S14_2030 and MCDA_2030_SSP2-1000).

## v2.0.1 - 2026-10

Attribution release; no change to the code or to the results.

- New `NOTICE` file stating that portions of pLCA-NEST are derived from LCA4DHC
  (Autelitano and Famiglietti, 2026, Apache License 2.0,
  https://doi.org/10.5281/zenodo.18302949), with the list of derived files.
- Each derived module, and `RUN_pLCA.ipynb`, now starts with a note naming its
  LCA4DHC source and how it was modified; `RUN_pLCA.ipynb` also carries
  LCA4DHC's original licence header.
- README: licence and attribution paragraph; LCA4DHC listed under third-party
  software. `CITATION.cff` cites LCA4DHC as a reference.

## v2.0 - 2026-10

v2.0 is a rewrite of the v1.0 notebooks into a Python package, followed by a
systematic review of the inventories and the calculation chain. Input files from
v1.0 work unchanged. **Results differ from v1.0**, by an amount that depends on
the technology mix of each scenario (see *Bug fixes* below). Results from the two
versions should not be compared or combined.

### Structure

- The calculation moved from 25+ notebooks run with `%run` into three packages:
  - `plca/` - project setup, background databases, scenario input, LCA model,
    results aggregation and export;
  - `energy_systems/` - one module per technology (22 technologies), computing
    the inventory of each life cycle module;
  - `mcda/` - the multi-criteria ranking.
- `RUN_pLCA.ipynb` and `RUN_MCDA.ipynb` are now short drivers: they call the
  packages in order and hold no formulas. `RUN_MCDM.ipynb` is renamed
  `RUN_MCDA.ipynb`; `Libraries_pd.ipynb`, `ImportEcoinventDatasets_pd.ipynb` and
  the `Energy_systems_pd/` folder are replaced by the packages.
- The run-time questions can be answered in advance in the notebook's first
  cell, so a scenario can run unattended. **`batch_run.py`** (new) runs
  `RUN_pLCA.ipynb` once per prepared scenario.
- Credentials (ecoinvent login, premise key) are asked for at run time and are
  never stored in the notebook.
- Lower memory use and faster runs: on a 19-building test scenario, peak memory
  fell from 8.5 GB to 0.7 GB and run time from 560 s to 256 s; a 300-building
  scenario that v1.0 could not complete on a 16 GB machine now runs in 3 GB.

### New results

- **The neighbourhood total is now area-weighted:** sum(x_i * a_i) / sum(a_i),
  i.e. the impact of the whole neighbourhood per square metre of its total
  useful floor area. v1.0 summed the per-square-metre results of the buildings,
  which is not a per-square-metre figure.
- The neighbourhood workbook (`<scenario>_LCA_results_wholeneighbourhood.xlsx`)
  now also reports every life cycle module (A1-3 to D3), not only the whole life
  cycle, and two new sheets with the whole-life-cycle totals kept separate for
  heating, cooling and appliances (`WLC by Function (hood)`,
  `WLC no D by Function (hood)`).

### Input validation

- The DataInput workbook is checked when it is loaded. A missing sheet, column
  or value raises an error naming the sheet, the building and the column,
  instead of failing later inside Brightway.

### Bug fixes

More than 70 issues in the v1.0 inventories and calculation chain were fixed. They
fall into four groups:

- **Scaling and totals applied to the wrong quantity.** For example: each
  building was scaled by another building's lifetime factor in some systems;
  the heating B1 total was summed from the B2 results; the "no D" whole life
  cycle total left out the appliances.
- **Quantities in the wrong unit or charged to the wrong dataset.** For example:
  wastewater charged in cubic metres from kilogram amounts (x1000); module D3
  electricity credits in MJ charged to a dataset in kWh (x3.6); the boiler's
  combustion nitrogen wired to the NOx flow; reinforcing steel charged as
  generic steel in four systems.
- **Arithmetic that had drifted from the source inventories.** For example: the
  gas blend charged each machine's whole fuel demand three times (as natural
  gas, biomethane and hydrogen); the gas boiler fuel rows divided by the
  efficiency twice; the gas engine heat pump fuel rows used kWh where MJ were
  needed (x3.6); the biomass boiler above 500 kW used the natural gas boiler's
  mass curve; the number of replacements is now pro-rated over the study period
  instead of rounded up.
- **Dead, duplicated or silently failing code**, including in the MCDA: the
  thresholds are now derived from the parsed decision matrix, and a mismatch
  between the criterion names and the expert panel raises an error instead of
  silently giving neutral weights.

The size of each fix depends on the scenario. On two 300-building test
scenarios, the neighbourhood climate change result moved by +23% (all electric
heat pumps) and -95% (all gas boilers).

### Known issues

- `energy_systems/auxiliaries.py` (district network pipes and substations) is
  disabled, as in v1.0: its inputs have no worksheet yet. Its docstring lists
  what to fix before enabling it.
- Hydrogen in the gas blend: the blend's hydrogen share is 0 by default
  (`plca/config.py`, `GAS_BLEND`). Before using a non-zero share, check the
  hydrogen row of the boiler and of the gas engine heat pump, which use the
  natural gas conversion factor.

## v1.0 - 2026-04-01

First public release.
