# FloodWatch

Flood-aware routes for wheelchair users and walkers. Mark the water, find a way round, and see who is trapped on streets that are still dry.

## Pages

| Page | What it does |
|---|---|
| Home (`index.html`) | Drag a water gauge to see who it stops |
| Route map (`app.html`) | Mark floods and get a route and directions for each traveller |
| Who's trapped (`plan.html`) | Dry streets with no way to a safe place, and which street matters most |
| RiverWatch (`riverwatch.html`) | Early signal for high river flow |
| Tests (`lab.html`) | Routing checked on many trips with made-up floods |

## How it works

- Roads come from OpenStreetMap and are split into pieces of 15 m or less, so a flood in the middle of a long road is not missed.
- Routes use Dijkstra's algorithm and skip water beyond each traveller's limit.
- Default depth limits: wheelchair 5 cm, cautious walking 10 cm, walking 40 cm. These are assumptions and can be changed in the app.
- Moving water is blocked when depth times speed reaches 0.3 m²/s for walking, 0.15 for cautious walking and 0.1 for wheelchairs, or when speed reaches 2 m/s. The 0.3 value follows [Australian flood hazard guideline 7-3](https://knowledge.aidr.org.au/media/3518/adr-guideline-7-3.pdf). The two lower values are our assumptions.
- The Jakarta river model is a logistic regression trained on rain and river data from 2000 to 2020. For other cities, RiverWatch compares the 7-day forecast with 1997 to 2020 levels.

## Run it

It is a static site with no build step. From this folder:

```
python -m http.server 8000
```

Then open `http://localhost:8000`. To publish it, upload all the files to a GitHub repository and turn on GitHub Pages.

An internet connection is needed for map tiles, new areas, place search and river data.

## Results

500 trips with 8 made-up floods each, on the Pluit demo roads, still water, seed 1:

| Traveller | Usual route too deep | Another way found | No way through |
|---|---|---|---|
| Wheelchair | 93 | 86 | 7 |
| Walking, cautious | 85 | 78 | 7 |
| Walking | 42 | 39 | 3 |

On data from 2021 to 2024, the Jakarta river model warned about 48 of 75 high-flow days, with 172 false alarms.

## Limits

- This is a prototype, not an official warning. Always check the street yourself.
- There is no live flood data. The map only knows the water that users mark.
- The floods in the tests are invented, so the results show how routing behaves, not real-world safety.
- The safe places in the demo are examples, not real shelters.
- RiverWatch looks at river flow, not street flooding. It uses no tide or drainage data.
- The world river comparison has not been tested against real flood records.

## Data and libraries

- Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), search by Nominatim
- Weather and river data from [Open-Meteo](https://open-meteo.com/)
- Maps drawn with [Leaflet](https://leafletjs.com/)

## Credits

Prototype by Northshore Mobility. Assisted with AI tools.
