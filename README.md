# Run
    pip install -r requirements.txt
    cd web
    python manage.py migrate
    python manage.py runserver          # dashboard: http://127.0.0.1:8000
    uvicorn api:app --port 8001         # second terminal; API docs: /docs
Create an account on the dashboard; the same login works for the API.
To refresh the forecast, run price_forecast.ipynb from this folder.
Before going live: set DEBUG=0, SECRET_KEY and ALLOWED_HOSTS, use HTTPS, and add login rate limiting.

Environment variables:

    CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
    LOGIN_RATE_MAX_ATTEMPTS=5
    LOGIN_RATE_WINDOW_SECONDS=900

API health: GET /api/health

Forecast status: GET /api/forecast/status

Authenticated forecast: POST /api/token, then GET /api/forecast?months=12

Submission files:

    price_forecast.ipynb
    ShivaResumeFullStack.pdf
