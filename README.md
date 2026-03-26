---
title: OpenSecrets Lobbyist API
emoji: 🏛️
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# OpenSecrets Lobbyist API

A small REST API built with **FastAPI** that serves data from the OpenSecrets lobbying database (1998–2018).

## Endpoints

### `GET /`
Health check — returns a welcome message and a list of available endpoints.

### `GET /lobbyists?year={year}`
Returns the number of unique lobbyists registered in a given year.

- **Parameter:** `year` (integer, 1998–2018, required)
- **Example:** `/lobbyists?year=2007`
- **Response:**
  ```json
  { "year": 2007, "unique_lobbyists": 15083 }
  ```

### `GET /lobbyists/all`
Returns the full time series — unique lobbyist count for every year from 1998 to 2018.

- **Example:** `/lobbyists/all`
- **Response:**
  ```json
  {
    "data": [
      { "year": 1998, "unique_lobbyists": 10642 },
      ...
      { "year": 2018, "unique_lobbyists": 10301 }
    ]
  }
  ```

### `GET /search?name={name}`
Search for lobbyists by partial name match (case-insensitive).

- **Parameters:**
  - `name` (string, min 2 chars, required) — partial or full lobbyist name
  - `year` (integer, optional) — filter to a specific year
  - `limit` (integer, default 50, max 500) — max results to return
- **Examples:**
  - `/search?name=SMITH`
  - `/search?name=johnson&year=2010&limit=20`
- **Response:**
  ```json
  {
    "query": "SMITH",
    "year_filter": null,
    "count": 42,
    "results": [
      { "name": "Smith, John", "lobbyist_id": "Y123...", "first_year": 2001, "last_year": 2015 },
      ...
    ]
  }
  ```

### `GET /years`
Lists all years available in the dataset.

### `GET /docs`
Interactive Swagger UI — explore and test all endpoints in your browser.

## Data Source

The underlying data is from [OpenSecrets.org](https://www.opensecrets.org), a nonprofit that tracks money in U.S. politics. The `lobbyists` table contains individual lobbyist registrations from 1998–2018, including lobbyist names, unique IDs, and the years they were active.

## Running Locally

```bash
pip install -r requirements.txt
DB_PATH=../data/opensecretslobbying.sqlite uvicorn main:app --reload
# Then visit http://localhost:8000/docs
```

## Deployment

This API is deployed on Hugging Face Spaces using Docker (port 7860).

To deploy your own copy:
1. Fork this repo
2. Create a new Hugging Face Space (SDK: Docker)
3. Push this repo to the Space — it will build and deploy automatically

## Reflection

I built this API using FastAPI because it generates interactive documentation automatically and is straightforward to containerize. I tested endpoints locally using the built-in `/docs` Swagger UI before deploying. The SQLite database is bundled directly into the Docker image so the API has no external dependencies at runtime. Deploying to Hugging Face Spaces via Docker required only a `Dockerfile` and the `README.md` config header — each push triggers an automatic rebuild. The `/lobbyists/all` and `/search` endpoints together make it easy to both explore broad trends and look up specific individuals.
