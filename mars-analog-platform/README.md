# Mars Analog Intelligence — Terrain Analog Retrieval Platform

A scientific web application and geospatial framework for screening Earth digital elevation models (DEMs), comparing geomorphometric patches against sampled Mars reference terrains, and ranking Earth–Mars planetary analogs.

> [!IMPORTANT]
> **Retrieval Metric Definition:** All ranking scores in this system represent **similarity percentiles** within an empirical null distribution. They are **never** probabilities, classification accuracies, or claims regarding past/present habitability or mission suitability.

---

## 🛰️ Architecture & Tech Stack

### Frontend
- **Framework:** React 19 + TypeScript + Vite
- **Styling & Theme:** Tailwind CSS v4 (Custom scientific dashboard design system)
- **Routing:** React Router v7
- **State & Caching:** TanStack React Query v5
- **Geospatial Maps:** Leaflet + React-Leaflet (Real DEM hillshades, planetocentric IAU2000 frame for Mars)
- **Data Visualizations:** Recharts (Radar charts, grouped bar charts, distribution histograms)
- **Icons:** Lucide React

### Backend
- **API Framework:** Python 3.11+ FastAPI (Asynchronous ASGI)
- **Inference Engine:** scikit-learn K-Nearest Neighbours pipeline (`knn_pipeline.joblib`)
- **Geospatial Processing:** rasterio (windowed DEM reads), numpy, scipy (Gaussian filters), scikit-image (GLCM texture)
- **Validation:** Pydantic v2 schemas
- **Data Persistence:** SQLite database, background task queues, and pre-computed CSV caches

---

## 🎨 Scientific Design System

Clean, calm "scene screening" dashboard layout:

| Element | Hex / Token | Meaning / Usage |
|---|---|---|
| **Navy** | `#0C324A` | Sidebar active state, primary buttons, major headings, key UI chrome |
| **Mars Red** | `#C11720` | Mars patches, Mars map markers, warning badges, active CTA hover |
| **Earth Blue** | `#679CBC` | Earth patches, Earth map markers, chart series, hyperlinks |
| **Cream** | `#FEF1D5` | Page background tint, info callouts, warning containers |

- **Typography:** Inter for UI interfaces, JetBrains Mono for telemetry, IDs, coordinates, and math.
- **Planetary Convention:** **Earth is always Blue (`#679CBC`)**, **Mars is always Red (`#C11720`)**.
- **Planetary Independence:** Earth and Mars maps are strictly separate coordinate projections; no geodesic routes or direct lines connect the two planetary bodies.
- **Mars Cartography:** No Earth basemaps for Mars. Renders a neutral planetocentric IAU2000 equirectangular space frame with real MOLA DEM hillshade overlays positioned by bounding coordinates.

---

## 📁 Repository Structure

```
mars-analog-platform/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/        # Health, Models, Datasets, Analyses, Candidates
│   │   ├── config/                  # Feature glossary & agreement thresholds JSON
│   │   ├── ml/                      # KNN pipeline wrapper, windowed DEM feature extraction
│   │   ├── services/                # Inference service, explanation generator, analysis runner
│   │   └── main.py                  # FastAPI app entry point & static mounts
│   ├── scripts/                     # Ingestion & data extraction scripts
│   ├── tests/                       # Pytest test suite (21 passing tests)
│   ├── pyproject.toml
│   └── requirements.txt
├── data/                            # Real datasets (copied from raw_upload/, read-only)
│   ├── earth/                       # ASTER GDEM rasters and hillshades
│   ├── mars/                        # MOLA reference rasters, patches, and regional hillshades
│   ├── models/                      # Trained KNN model (knn_pipeline.joblib)
│   ├── previews/                    # Static preview and hillshade images
│   └── processed/                   # scored_patches_corrected.csv & metadata
├── docker/
│   ├── backend.Dockerfile
│   ├── frontend.Dockerfile
│   ├── nginx.conf
│   └── docker-compose.yml
├── docs/
│   └── STAGE3_REPORT.md             # Stage 3 verification & parity test report
├── frontend/
│   ├── src/
│   │   ├── features/
│   │   │   ├── analog-discovery/    # Analyze & Results dashboards
│   │   │   ├── candidate-explorer/  # ComparePanel with side-by-side hillshades, radar, glossary
│   │   │   ├── map-explorer/        # Dual Earth/Mars maps with real DEM overlays
│   │   │   └── model-performance/   # Evaluation, parity tests, baseline distributions
│   │   └── lib/api/                 # TanStack Query API hooks
│   ├── package.json
│   └── vite.config.ts
├── .env.example
├── docker-compose.yml
└── README.md
```

---

## 🚀 Quickstart & Installation

### Prerequisites
- **Python:** 3.11+
- **Node.js:** 18+ (Node 20 recommended) and npm
- **C/C++ Build Tools:** Required for compiling geospatial dependencies (e.g. rasterio)

### 1. Ingest Data from `raw_upload/`
Make sure your source archive is extracted in `./raw_upload/`. Then populate `./data/`:
```bash
cd backend
python scripts/ingest_data.py
```

### 2. Run the Backend API
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
API Documentation is available at:
- Swagger UI: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`

### 3. Run the Frontend Dev Server
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## 🐳 Docker Deployment

To launch both backend and frontend in isolated containers:
```bash
cp .env.example .env
docker compose up --build
```
- Frontend application: `http://localhost:3000`
- Backend API: `http://localhost:8000`

---

## 🧪 Testing & Parity Verification

The backend test suite includes 21 comprehensive tests covering health, analysis runs, real ML inference, plain-English explanations, and mathematical parity against the original research output (`scored_patches_corrected.csv`).

```bash
cd backend
python -m pytest tests/ -v
```

To run the exact parity check script:
```bash
cd backend
python tests/verify_parity.py
```
Expected output:
```
All 10 tested rows: Diff_s1 max = 4.26e-07, Diff_s2 max = 4.94e-07, Diff_s4 max = 4.79e-07
>>> PARITY VERIFICATION PASSED SUCCESSFULLY! <<<
```

---

## 🔄 Model Update Procedure

To update the KNN terrain retrieval model:
1. Ensure the new pipeline is serialized as a scikit-learn pipeline in joblib format.
2. Confirm the model bundle contains the required dictionary keys:
   `['features', 'log1p', 'K', 'sigmas', 'scales', 'version']`
3. Place the file at `data/models/knn_pipeline.joblib`.
4. Run the regression parity test suite:
   ```bash
   python -m pytest tests/test_regression_parity.py -v
   ```
5. Restart the backend service.

---

## 📡 API Reference (`/api/v1`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | System liveness, operational status, model readiness |
| `GET` | `/models` | List all registered model versions and dynamic features |
| `GET` | `/models/{id}` | Get model version metadata and feature specifications |
| `GET` | `/datasets` | Catalog of Earth and Mars terrain datasets |
| `GET` | `/geophysics/sources` | Public field-data source catalogue, measured parameters, and comparison limits |
| `GET` | `/geophysics/measurements` | Validated MAVEN samples and traceable derived summaries |
| `POST` | `/analyses` | Submit a new analysis run (scales, K, model) |
| `POST` | `/analyses/upload` | Upload an Earth DEM GeoTIFF for live inference |
| `GET` | `/analyses/{run_id}` | Poll execution status of an analysis run |
| `GET` | `/analyses/{run_id}/results` | Retrieve ranked CandidateResult list for a run |
| `GET` | `/candidates/{id}` | Single candidate with top 5 Mars matches and explanations |
| `GET` | `/analyses/{run_id}/export?format=csv\|geojson` | Export results table as CSV or GeoJSON |

---

## 🔬 Feature Vector Specification (The 10 Descriptors)

Each Earth and Mars patch is characterized by 10 statistical and spatial features extracted at Gaussian smoothing scales $\sigma \in \{1, 2, 4\}$:

1. `relief`: Elevation range ($\max - \min$) within the patch.
2. `elev_std`: Standard deviation of elevation values.
3. `roughness`: Mean absolute deviation of slope from local mean.
4. `slope_p50`: 50th percentile (median) slope angle in degrees.
5. `slope_p90`: 90th percentile slope angle (steep slopes).
6. `slope_p99`: 99th percentile slope angle (extreme cliffs).
7. `curvature_std`: Standard deviation of surface curvature.
8. `glcm_contrast`: Grey-Level Co-occurrence Matrix local intensity variation.
9. `glcm_homogeneity`: GLCM textural uniformity measure.
10. `glcm_energy`: GLCM angular second moment (textural regularity).

---

## 📜 Scientific Disclaimer

Mars Analog Intelligence is designed for planetary geomorphology research and field analogue selection. **Similarity percentiles reflect relative proximity in a mathematical feature space**, not biological suitability, radiation safety, water presence, or rover trafficability.

## Electromagnetic and electric-field context (Phase 1)

The Field Context dashboard catalogs public observation products for environmental context. The 10-feature terrain KNN model is unchanged; field measurements are not inferred from elevation and are not included in its scores.

| Body | Source / instrument | Candidate measurements | Public archive |
|---|---|---|---|
| Earth | NASA MMS FIELDS / FGM | Magnetic vector components and magnitude (nT) | [MMS public archive](https://cdaweb.gsfc.nasa.gov/pub/data/mms/) |
| Earth | NASA MMS FIELDS / EDP | Electric-field components (mV/m) | [MMS public archive](https://cdaweb.gsfc.nasa.gov/pub/data/mms/) |
| Mars | MAVEN MAG | Orbital magnetic-field vectors (nT) | [MAVEN MAG Level 2](https://lasp.colorado.edu/maven/sdc/public/data/sci/mag/l2/) |
| Mars | MAVEN LPW / WE12 | Electric-field wave spectral power density (V²/m²/Hz) | [MAVEN LPW Level 2](https://lasp.colorado.edu/maven/sdc/public/data/sci/lpw/l2/) |
| Mars | MAVEN LPW / mrgscpot | Spacecraft potential (V), with product quality flags | [MAVEN LPW Level 2](https://lasp.colorado.edu/maven/sdc/public/data/sci/lpw/l2/) |

The dashboard includes a one-day MAVEN sample for 2015-09-01 UTC. It plots hourly means of the magnetic-field magnitude derived from measured Bx, By, and Bz, plus hourly means of the LPW spacecraft-potential values whose quality flags are greater than 50. Summary statistics and hourly means are derived attributes; the measurement cards identify their source parameters and processing. The MAG sample's MD5 is checked against its PDS label; the LPW CDF is identified with a locally computed SHA-256 digest.

These are spacecraft observations, not co-located measurements of Earth and Mars analog sites. The spacecraft-potential product is not a Mars surface potential, and the MAG vector is not a surface susceptibility measurement. The orbital chart compares sample means by UTC hour on 2015-09-01. Different orbits, plasma conditions and sampling rates prevent interpreting differences as site similarity. After MAVEN ingestion, download [mms1_fgm_srvy_l2_20150901_v4.18.0.cdf](https://lasp.colorado.edu/mms/sdc/public/files/api/v1/download/science?file=mms1_fgm_srvy_l2_20150901_v4.18.0.cdf) and run `python backend/scripts/ingest_mms.py mms1_fgm_srvy_l2_20150901_v4.18.0.cdf` from this directory. The raw mission files are not included; use `backend/scripts/ingest_geophysics_measurements.py` to regenerate the compact summaries from the linked products. None of these measurements or derived attributes are part of the existing 10-feature terrain model.

## Kazakhstan terrain shortlist

From this directory run `python backend/scripts/kazakhstan.py /tmp/kz-cache > frontend/src/features/map-explorer/kazakhstan.ts` with the backend dependencies.
The script downloads [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/) surface heights and [NASA MGS MOLA MEGDR](https://pds-geosciences.wustl.edu/mgs/mgs-m-mola-5-megdr-l3-v1/mgsl_300x/meg128/megt88n090hb.lbl) topography. Contains modified Copernicus DEM data (2026 processing), provided under the Copernicus DEM licence.

Approximate study centers: [Bokty](https://kazakhstan.travel/en/attractions/297), [Kyzylkup](https://kazakhstan.travel/ru/attractions/324), [Torysh](https://kazakhstan.travel/en/attractions/325), [Bozzhyra](https://kazakhstan.travel/en/attractions/326), [Tuzbair](https://mapcarta.com/13561482), [Charyn](https://mapcarta.com/Charyn_Canyon).
Each window covers about 14.8 km across, not an individual rock or formation.
We reuse the ten terrain features on 32×32 grids at approximately 463 m spacing and Gaussian scales 1, 2 and 4. Earth cells use local projected averages. Mars columns are grouped by latitude to approximate square pixels. The separate reference grid covers 56–64°N, 91–119°E at whole degrees. At each scale we standardize log1p features using those 261 Mars patches, then average distances to five nearest neighbors across scales. Only the fine-scale closest neighbor is listed. Distances are unitless and only rank these candidates against this sample. No mineral composition, biosignature or site safety is inferred.

### Reading the field notes

Map Explorer initially explains the highest-ranked site. Select any site name to inspect it.
The smallest and largest absolute differences across ten standardized features refer to the single closest Mars patch at the finest scale. Even the smallest difference can be large. The overall ranking still averages five neighbors at each of three scales.
The study suggestions use the site descriptions linked above. They are hypotheses for fieldwork. The model cannot establish mineral composition, safe landing zones or equivalent [Martian environmental conditions](https://science.nasa.gov/mars/facts/).
