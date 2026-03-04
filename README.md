# PrivLink

PrivLink is a minimal privacy-focused self-hosted URL shortener.
PrivLink — privacy-first self-hosted URL shortener.

Features
Shorten URLs
Base62 short codes
SQLite storage
Click counter
Docker deployment

Quickstart
1) git clone ...
2) cd privlink
3) cp .env.example .env
4) docker compose up -d

Create a short link
curl -sS -X POST http://localhost:8080/api/links \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"long_url":"https://example.com/some/long/path?x=1"}'

Redirect
Open: http://localhost:8080/<code>

Health
GET /health
