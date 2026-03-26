"""
OpenSecrets Lobbyist Data API
Gov355M: AI & Programming Foundations for CSS
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import JSONResponse
import sqlite3
import os
from typing import Optional

app = FastAPI(
    title="OpenSecrets Lobbyist API",
    description="Query unique lobbyist counts and search lobbyists from the OpenSecrets database (1998–2018).",
    version="1.0.0",
)

# Path to the SQLite database — baked into the Docker image
DB_PATH = os.environ.get("DB_PATH", "data/opensecretslobbying.sqlite")


def get_conn():
    return sqlite3.connect(DB_PATH)


# ---------------------------------------------------------------------------
# Precompute yearly unique-lobbyist counts at startup so the API is fast
# ---------------------------------------------------------------------------
_yearly_counts: dict[int, int] = {}


@app.on_event("startup")
def precompute_yearly_counts():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT Year, COUNT(DISTINCT Lobbyist_id) AS n FROM lobbyists GROUP BY Year ORDER BY Year"
    )
    rows = cur.fetchall()
    conn.close()
    for year, n in rows:
        _yearly_counts[int(year)] = int(n)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@app.get("/", summary="Health check / welcome")
def root():
    return {
        "message": "OpenSecrets Lobbyist API is running.",
        "endpoints": [
            "/lobbyists?year=2007",
            "/lobbyists/all",
            "/search?name=SMITH",
            "/docs",
        ],
    }


@app.get("/lobbyists", summary="Unique lobbyist count for a specific year")
def lobbyists_by_year(
    year: int = Query(..., ge=1998, le=2018, description="Year between 1998 and 2018")
):
    """
    Returns the number of unique lobbyists registered in a given year.

    Example: `/lobbyists?year=2007`
    """
    if year not in _yearly_counts:
        raise HTTPException(status_code=404, detail=f"No data found for year {year}")
    return {"year": year, "unique_lobbyists": _yearly_counts[year]}


@app.get("/lobbyists/all", summary="Unique lobbyist counts for all years (1998–2018)")
def lobbyists_all():
    """
    Returns the full time series: unique lobbyist count for every year from 1998 to 2018.
    """
    return {
        "data": [
            {"year": yr, "unique_lobbyists": n}
            for yr, n in sorted(_yearly_counts.items())
        ]
    }


@app.get("/search", summary="Search lobbyists by name")
def search_lobbyists(
    name: str = Query(..., min_length=2, description="Partial or full lobbyist name (case-insensitive)"),
    year: Optional[int] = Query(None, ge=1998, le=2018, description="Optionally filter by year"),
    limit: int = Query(50, ge=1, le=500, description="Maximum number of results to return"),
):
    """
    Search for lobbyists whose name contains the given string (case-insensitive).
    Optionally filter results to a specific year.

    Examples:
    - `/search?name=SMITH`
    - `/search?name=johnson&year=2010&limit=20`
    """
    conn = get_conn()
    cur = conn.cursor()
    if year is not None:
        cur.execute(
            """
            SELECT DISTINCT Lobbyist, Lobbyist_id, Year
            FROM lobbyists
            WHERE UPPER(Lobbyist) LIKE UPPER(?) AND Year = ?
            LIMIT ?
            """,
            (f"%{name}%", year, limit),
        )
    else:
        cur.execute(
            """
            SELECT DISTINCT Lobbyist, Lobbyist_id, MIN(Year) as first_year, MAX(Year) as last_year
            FROM lobbyists
            WHERE UPPER(Lobbyist) LIKE UPPER(?)
            GROUP BY Lobbyist_id
            LIMIT ?
            """,
            (f"%{name}%", limit),
        )
    rows = cur.fetchall()
    conn.close()

    if year is not None:
        results = [
            {"name": r[0], "lobbyist_id": r[1], "year": r[2]} for r in rows
        ]
    else:
        results = [
            {"name": r[0], "lobbyist_id": r[1], "first_year": r[2], "last_year": r[3]}
            for r in rows
        ]

    return {"query": name, "year_filter": year, "count": len(results), "results": results}


@app.get("/years", summary="List all available years in the dataset")
def available_years():
    return {"years": sorted(_yearly_counts.keys())}
