# Vienna building energy and carbon — v79 static map

Interactive original Buildings.city 3D map for 251,332 source building records. The v79 release includes 179,302 whole-building operating-energy scenarios and 24,829 lighting-only estimates, shown as separate energy boundaries. 47,201 records retain missing operating energy. These are research estimates, not utility measurements.

The immutable 30 October 2026 snapshot remains in the existing seven `snapshot-*.bin` parts and `site-manifest.json`. The two `v79-*.bin` parts contain only the v79 browser increment. `python build_site.py` restores and verifies the base snapshot, performs its existing About cleanup, then verifies and applies the v79 increment. GitHub Actions publishes `_site/`. No local API, database, credentials, new simulation jobs, or Python server is needed by the public map.

`python build_site.py --verify-v79-only` verifies the increment without reconstructing or copying the original snapshot. Do not remove or replace the original snapshot parts.

Website: https://XiPeng415.github.io/vienna-building-energy/?scope=city&metric=eui&boundary=whole

Code attribution: Buildings.city / City-Syntax (MIT); retained LICENSE and CITATION.cff. Data licensing remains source-specific: OpenStreetMap / ODbL 1.0; GBA heights / CC BY-NC 4.0; City of Vienna / CC BY 4.0 (Datenquelle: Stadt Wien - data.wien.gv.at). The GBA-derived dataset is for non-commercial use under its source licence. Source attributes, geometry, uncertainties, and retained audit reports remain available in the map.
