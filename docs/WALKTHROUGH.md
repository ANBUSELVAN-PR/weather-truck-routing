# 7-8 Minute Walkthrough

## 0:00-0:45 - Problem and setup

Open the app and state that it compares multiple truck routes using weather at the truck's predicted arrival time, not generic departure-hour weather.

## 0:45-1:45 - Trip inputs

Enter a short route such as Dallas to Austin. Choose a 25-mile default interval, add a load, and submit. Explain that the app validates US/Canada locations and timezone-aware departure data.

## 1:45-3:00 - Route comparison

Select route cards and lines on the map. Explain ranking order: no-travel miles, severe miles, high miles, average mile-weighted risk, then duration. Point out distance, arrival, worst level, and the plain-English reason.

## 3:00-4:15 - Checkpoints

Open the selected route checkpoints and one map popup. Explain wind overrides for load, midpoint checkpoint coverage, and the use of TomTom cumulative travel-time progress to interpolate each ETA.

## 4:15-5:30 - Heatmap

Move the 49-hour slider and the opacity control. Explain that hours start at the departure hour, precipitation uses the first hourly stamp at or after ETA, while wind uses the nearest hour. The canvas source resamples linearly and does not call the network while sliding.

## 5:30-6:30 - Architecture and reliability

Visit the health endpoint, then explain backend-only TomTom credentials, mocked HTTP tests, weather caching, retries, geometry simplification, and the 4 MB response guard.

## 6:30-7:30 - Verification

State the verified short and medium live trips, 33 backend tests, 4 Vitest tests, strict TypeScript, Ruff, ESLint, and production builds. Demonstrate a 400 response for a past or horizon-exceeded departure.

## 7:30-8:00 - Limitations

Close with free-service terms, external quota limits, and the assumption that 35,000 lb is the empty rig gross-weight baseline.

## Plain-English code tour

- `risk.py`: thresholds become integer levels and the maximum level wins.
- `geo.py`: route sampling includes mile zero, every interval, and destination; ETA uses cumulative route progress.
- `ranking.py`: each checkpoint covers the miles between neighboring midpoint boundaries, producing miles by level and weighted risk.
- `planning.py`: resolves routes and weather, attaches checkpoints, ranks routes, and builds the corridor grid.
- `MapView.tsx`: creates MapLibre once, updates GeoJSON sources, and draws precomputed 49-frame raster pixels from a canvas.
