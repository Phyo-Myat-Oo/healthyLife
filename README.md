# HealthyLife Agent

Multi-agent wellness planner built with **Flask**, **Google Gemini (`gemini-2.5-flash`)**, and the **Google Maps / Places API (New)**. Submit a natural-language profile or goal, and a sequential 5-step agent pipeline returns a structured JSON plan covering medical constraints, workouts, nutrition, and nearby gym recommendations.

> Developed as **Group 7** for the Google Build with AI / MMDT workshop. Full presentation deck: [`Group 7 - HealthyLife Agent.pdf`](Group%207%20-%20HealthyLife%20Agent.pdf).

## Architecture

```mermaid
flowchart LR
    UI["Web UI (templates/index.html)"] -->|POST /plan| API["Flask Server (app.py)"]
    API --> M["1. Medical Agent
(TDEE, macros, constraints)"]
    M --> W["2. Workout Planner Agent"]
    M --> D["3. Diet & Nutrition Agent"]
    UI -.->|location keywords| G["4. Gym Selection Agent"]
    G <--> Maps["Google Maps Geocoding
& Places API (New)"]
    W --> F["5. Formatting Agent
(structured JSON output)"]
    D --> F
    G --> F
    F -->|JSON: diet, workout, wellness, gym| UI
```

## How It Works

1. **Medical Agent** — Parses the user's profile/goals into a standardized constraints block (TDEE, macros, sleep schedule, restricted exercises).
2. **Workout Planner Agent** — Generates targeted exercises and sets/reps honoring those constraints.
3. **Diet & Nutrition Agent** — Builds meal timings and portions matched to the macro targets.
4. **Gym Selection Agent** — Detects location phrases (`near`, `in`, `at`, `around`), geocodes the location via Google Maps, queries the Places API (New) within a 5 km radius for nearby gyms and reviews, and ranks the best fit (falls back to general setup advice when no location is given).
5. **Formatting Agent** — Uses Gemini JSON mode (`response_mime_type="application/json"`) to emit keys: `diet`, `workout`, `wellness`, and `gym`.

## Project Structure

```text
healthyLife/
├── app.py              # Flask web server (GET /, POST /plan)
├── agent.py            # 5-step Gemini agent workflow & Places API integration
├── templates/
│   └── index.html      # Single-page web UI calling POST /plan
├── Dockerfile          # Python 3.12 Alpine container image
├── requirements.txt    # Python dependencies
├── test_agent.py       # Manual end-to-end agent smoke test
├── test_places.py      # Manual Places API (New) smoke test
├── test_vertex.py      # Manual Vertex AI connectivity check
└── Group 7 - HealthyLife Agent.pdf
```

## Quickstart

### Prerequisites
- Python 3.12+
- A Gemini API key (`GEMINI_API_KEY`) **or** Google Cloud project with Vertex AI enabled (`GOOGLE_CLOUD_PROJECT`)
- A Google Maps API key (`GOOGLE_MAPS_API_KEY`) with Geocoding and Places API (New) enabled *(optional — required only for live gym lookups)*

### Local Setup

```bash
git clone https://github.com/Phyo-Myat-Oo/healthyLife.git
cd healthyLife

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Export the values from .env into your shell:
export GEMINI_API_KEY="your-gemini-key"
export GOOGLE_MAPS_API_KEY="your-maps-key"
# Or for Vertex AI:
# export GOOGLE_CLOUD_PROJECT="your-gcp-project-id"
# export GOOGLE_CLOUD_LOCATION="us-central1"

python app.py
```

Open `http://localhost:8080` and send a request such as:
`"I want to build muscle, I live in New York, and I am 25."`

### Docker

```bash
docker build -t healthylife-agent .
docker run --rm -p 8080:8080   -e GEMINI_API_KEY="your-gemini-key"   -e GOOGLE_MAPS_API_KEY="your-maps-key"   healthylife-agent
```

## API

- `GET /` — Renders the web interface.
- `POST /plan` — Accepts `{"prompt": "..."}` and returns JSON with `diet`, `workout`, `wellness`, and `gym` fields.

## Design Trade-offs & Next Steps

- **Deterministic sequential chain vs. autonomous tool-calling:** The current pipeline uses a predictable 5-step sequential chain and simple keyword matching for gym search. Replacing the keyword check with Gemini function calling / structured location extraction would prevent false triggers on words like `"in"`.
- **Parallelizing independent agents:** Steps 2 (Workout), 3 (Diet), and 4 (Gym) only depend on Step 1 (Medical), so running them concurrently would significantly reduce end-to-end latency.
- **Security hygiene:** Credentials are loaded strictly from environment variables (`.env.example` provided). Any API keys previously committed in earlier project history should be rotated and restricted in Google Cloud Console.
