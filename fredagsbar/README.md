# Fredagsbarens event-system

Flask API + Streamlit-frontend.

## Kør med Docker
    docker compose up --build

- Frontend: http://localhost:8501
- API (fx i Postman): http://localhost:5001/events

## Kør lokalt
    uv sync
    uv run api.py                  # terminal 1
    uv run streamlit run app.py    # terminal 2

Data ligger i hukommelsen og nulstilles, når API'et genstartes.
API'et bruger port 5001, fordi macOS ofte optager port 5000.
