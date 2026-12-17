# Vienna Building Energy and Embodied Carbon

[**Explore the Vienna map**](https://xipeng415.github.io/vienna-building-energy/) · [Worked example](#compare-two-residential-buildings) · [Data coverage](#data-coverage) · [Run locally](#run-locally)

**Vienna, Austria · Release v79 · 20 November 2026**

How much can we learn about building energy use when open datasets disagree about the same building?

This project brings together building footprints, heights, use classifications and construction periods for **251,332 building records** across Vienna. The interactive map connects those attributes to estimates of annual energy use and the emissions associated with producing construction materials. You can explore patterns across the city, inspect a single building and download the records behind a comparison.

**Why show the gaps?** A district may appear to use less energy simply because more of its buildings lack estimates. The map lets you check coverage before comparing districts.

> **All energy values are modelled estimates.** The dataset contains no metered consumption figures. The release date identifies the dataset version.

## Explore the map

1. Set **Scope** to **Vienna citywide** for the full inventory or **City-centre study area** for a subset of 4,563 records. Use **2D / 3D** to change the view.
2. Start with **Building data**. Use **Colour** to inspect building use or height sources. Hover over a footprint to see its proposed use, then click for available attributes and sources.
3. Select **Operational energy**, **EUI** or **Embodied carbon**. For energy comparisons, set **Energy model boundary** to **Whole building** or **Lighting only**. Grey means the selected measure is unavailable under the current boundary. It never means zero consumption.
4. In **Dataset summary and building search**, enter an OpenStreetMap ID such as `way/5887599` and select **Locate**. Keep the `way/` or `relation/` prefix.
5. Open **Building detail** to inspect the area, use and material profile. **Scope overview** shows the distribution and coverage for the selected area.

The **Citywide analysis** page summarises the building inventory, including height sources, use categories and construction periods. The **Energy results** page lets you search the v79 estimates by building ID and filter by energy coverage.

## Compare two residential buildings

Which building uses more energy? The answer depends on whether you compare annual totals or energy per square metre. Search for these two IDs in **Energy results** with the **Whole-building energy** filter.

| Building ID | Modelled gross floor area | Annual energy | Energy use intensity (EUI) |
| --- | ---: | ---: | ---: |
| `way/23710047` | 1,540.24 m² | 178,768 kWh/year | 116.07 kWh/m²/year |
| `way/10120058` | 514.76 m² | 85,006 kWh/year | 165.14 kWh/m²/year |

The first building has roughly three times the floor area. Its estimated annual energy use is more than twice as high, yet its EUI is about **30% lower**. The total helps identify where demand is concentrated. EUI lets you compare demand relative to floor area. Neither figure alone establishes the quality of a building’s design or operation.

Values are rounded from the v79 records. To check the calculation, divide annual energy by the corresponding area using the full precision in the CSV.

## Data coverage

The three categories below are mutually exclusive. Each percentage uses all 251,332 source records as its denominator.

| Energy coverage | Records | Share | What the estimate covers |
| --- | ---: | ---: | --- |
| Whole building | 179,302 | 71.34% | Annual delivered energy for the modelled building |
| Lighting only | 24,829 | 9.88% | Annual lighting energy for selected structures |
| Energy unavailable | 47,201 | 18.78% | Both annual energy and EUI are missing |
| **Total** | **251,332** | **100.00%** | **All source records** |

**204,131 records (81.22%)** have an energy value. For comparisons of whole-building energy use, use the **179,302 records (71.34%)** in the first row. The release includes material-production carbon estimates for all 251,332 records, including those without an energy estimate.

Missing values also tell us where the underlying data are weak. Of the 47,201 records without an energy estimate, 39,353 carry the status `use_unknown`. When comparing areas, report how many buildings have estimates in each area. A low total may reflect limited coverage.

## Read the indicators

| Indicator | Unit | Interpretation |
| --- | --- | --- |
| Operational energy | kWh/year | Annual delivered energy within the selected model boundary |
| Whole-building EUI | kWh/m²/year | Annual whole-building energy divided by modelled gross floor area |
| Lighting-only EUI | kWh/m²/year | Annual lighting energy divided by the modelled lighting area, typically the projected footprint |
| Embodied carbon | kg CO₂e | Estimated emissions from producing construction materials for the building |

Keep the two EUI groups separate. They cover different services and use different area definitions. Comparing them directly can make structures with lighting-only estimates look unusually efficient.

Embodied carbon here covers material production only. It excludes operational emissions and does not represent a full life-cycle assessment. Construction-period evidence also cannot establish a building’s current renovation status.

## Export and reuse the results

- For **one building**, select **Download this building as JSON** in **Building detail** to keep the release identifier, results and available attributes together.
- For **a map selection**, choose **Download selected building rows as CSV** in **Scope overview**. This export follows the scope and result filters.
- For **a filtered table**, open **Energy results** and choose **Download selected rows (CSV)** to export all matching records across pages.

### Key fields in the Energy results CSV

| Field | How to use it |
| --- | --- |
| `building_id` | Join records using the full OpenStreetMap object type and ID. |
| `energy_boundary` | For whole-building analysis, keep `full_service_stock_reference` and `whole_building_comparable_scenario`. The other values are `lighting_only_reference` and `missing`. |
| `operational_energy_kwh_year`, `eui_kwh_m2_year` | Keep blank values missing when calculating statistics. |
| `energy_gfa_m2` | Check the boundary first. For lighting-only rows this field holds the lighting area. The map CSV calls this field `energy_area_m2`. |
| `embodied_carbon_kgco2e` | Use as a material-production estimate per building, without annualising it. |
| `source_use`, `enriched_use`, `status` | Inspect the original use, any additional use classification and the status of the estimate. |

## Run locally

The build reconstructs this static website from precomputed results. You can explore the map without an API key, a database or a simulation server. The research pipeline for generating new estimates is outside the scope of this release.

Use Git and Python 3.10 or later. The build uses only the Python standard library.

```sh
git clone https://github.com/XiPeng415/vienna-building-energy.git
cd vienna-building-energy
python build_site.py
python -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open [the local map](http://127.0.0.1:8000/), [Citywide analysis](http://127.0.0.1:8000/vienna-city-analysis.html) or [Energy results](http://127.0.0.1:8000/vienna-energy-citywide.html). Use `python3` in place of `python` if needed. Press `Ctrl+C` to stop the server.

<details>
<summary><strong>Release files, verification and GitHub Pages deployment</strong></summary>

| Repository files | Purpose |
| --- | --- |
| `snapshot-001.bin` through `snapshot-007.bin` | Seven parts of the base website snapshot from 30 October 2026 |
| [site-manifest.json](./site-manifest.json) | File inventory, sizes and SHA-256 checksums for the base snapshot |
| `v79-001.bin` and `v79-002.bin` | Updated map interface, report and energy records for v79 |
| [v79-manifest.json](./v79-manifest.json) | Release identifiers, checksums and expected coverage counts |
| [build_site.py](./build_site.py) | Verifies the packages, restores the base site, applies v79 and prepares the public pages in `_site/` |
| [publish-pages.yml](./.github/workflows/publish-pages.yml) | Builds and deploys `_site/` on a push to `main` or a manual run |

Keep all nine parts with their corresponding manifests. To check only the two v79 parts without rebuilding the base site, run `python build_site.py --verify-v79-only`. This checks file integrity. It cannot establish agreement with measured energy consumption.

For GitHub Pages, choose **Settings → Pages → Build and deployment → Source → GitHub Actions**. The existing **Publish building energy website** workflow publishes `_site/`. If the public URL shows this README, check whether Pages is serving the repository root and confirm which workflow deployed last.

</details>

## Sources and attribution

The Vienna visualisation adapts [Buildings.city](https://github.com/City-Syntax/buildings.city) by City Syntax Lab. The built site retains the upstream MIT licence and `CITATION.cff`. Individual data sources have their own terms.

| Source | Contribution | Attribution recorded in this release |
| --- | --- | --- |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) | Footprints, object IDs, tags and map context | © OpenStreetMap contributors · ODbL 1.0 |
| GlobalBuildingAtlas | Building height estimates | CC BY-NC 4.0 · Non-commercial use |
| [City of Vienna](https://data.wien.gv.at/) | Municipal height and construction-period evidence | Datenquelle: Stadt Wien – data.wien.gv.at · CC BY 4.0 |
| EUBUCCO v0.2 | Additional evidence for building use | ODbL 1.0 for the Vienna data |

The GlobalBuildingAtlas-derived dataset is for non-commercial use under its source licence. Retain the relevant source credits when sharing outputs.

## Suggested citation

Peng, X. (2026). *Vienna Building Energy and Embodied Carbon* (v79) [Interactive map and modelled building data]. [GitHub repository](https://github.com/XiPeng415/vienna-building-energy).

For reproducible comparisons, record the release, map scope, energy boundary and filters alongside your export. To report a possible mismatch, [open an issue](https://github.com/XiPeng415/vienna-building-energy/issues) with the building ID, the field in question and the evidence you used.
