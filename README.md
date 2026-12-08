# Fogline

A slider-driven map for comparing San Francisco neighborhoods on public data.

**Live:** https://austintwolff.github.io/fogline/

![Fogline showing San Francisco neighborhoods shaded by match score](assets/screenshot.png)

## What it does

Each of the city's 38 residential Analysis Neighborhoods gets a match score from 20 metrics. Every metric has two sliders: how much it matters, and a hard minimum in real units (Walk Score at least 85, rent at most $5,200). Neighborhoods that miss a minimum are hatched instead of hidden, so you can see why they fell out. Click a neighborhood for its full scorecard; zoom in for the streets and corners that locals recommend.

Scores are percentile ranks across neighborhoods, weighted by the importance sliders. Percentiles keep one outlier (the Tenderloin's crime rate, say) from flattening everything else into one shade.

## This is a snapshot

All data was pulled on **October 14, 2026** and is baked into `index.html`. Nothing updates live. There is no backend, no API key and no tracking.

## Data sources

| Metric | Source |
|---|---|
| Summer sunshine, afternoon highs | NOAA HRRR 3 km model via Open-Meteo, Jun-Sep 2024-25 |
| Violent / property crime, car break-ins | DataSF, SFPD incident reports, 12 months, with ACS 2019-23 population |
| Street cleanliness, noise | DataSF 311 cases, 12 months |
| Traffic injuries | DataSF traffic crash data, 2023-2026 |
| Walk / Transit Score | Walk Score neighborhood pages |
| Rail access | BART, Caltrain and Muni Metro subway stations, 800 m buffers |
| Transit time to downtown | Google Maps, one weekday-afternoon reading per neighborhood |
| Terrain | SRTM 90 m via Open-Meteo |
| Median rent | Zillow Observed Rent Index by ZIP, Aug 2026 |
| Parks, cafes, bars, roads | SF Rec & Park and OpenStreetMap contributors |
| Street trees | DataSF street tree inventory |
| Loved blocks, local sentiment | Short excerpts from about 310 public comments on Reddit, Quora and Blind, found through search-engine indexes |

## Known limits

- Rent is by ZIP code across all bedroom counts. Use it for relative cost.
- Crime is per resident, so downtown districts read worse than they feel.
- The weather grid is 3 km. It tells you which side of the fog a neighborhood is on, not block-level detail.
- Crowd mention counts depend on which threads a search engine surfaced. Sentiment is shown as a share for that reason.
- Wind was sampled and dropped: the 3 km model put the calmest air in the Sunset, which is wrong.

## Building

```
pip install shapely
python build.py
```

`build.py` reads `data/`, `crowd/` and `template.html` and writes `index.html`. The scripts in `pipeline/` are the fetch scripts as they were run; they document where each file in `data/` came from, but some intermediate downloads (raw OpenStreetMap extracts) are not in the repo, so they are not a one-command pipeline.

## Built with

D3 for the map and interaction, plain HTML/CSS/JS for everything else, Python and Shapely for the data preparation.

## Credits and terms

Map data © OpenStreetMap contributors (ODbL). City data from DataSF. Rent data from Zillow Research. Walk Score, Transit Score and Bike Score are trademarks of Walk Score. Comment excerpts belong to their authors. This is a personal, non-commercial project and is not affiliated with any of these sources.
