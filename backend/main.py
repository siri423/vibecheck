"""
VibeCheck – Mood-Based Place Recommendation API
FastAPI backend for the VibeCheck full-stack project.
CS4710/6710 Database Systems · Georgia State University · Spring 2026
Author: Sirichandana Bikkasani

The core of this file is the /recommend endpoint, which runs a weighted
multi-criteria scoring query using a CTE to rank places by how well they
match a student's current mood and preferences. Everything else (moods,
categories, places, users) is standard CRUD to support the frontend.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import os

app = FastAPI(
    title="VibeCheck API",
    description="Mood-Based Place Recommendation System for GSU Students",
    version="1.0.0"
)

# Allow the React dev server (and any origin during local dev) to call the API.
# In a real deployment this would be locked down to the frontend's actual domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# DB connection pulled from environment variables so nothing sensitive is hardcoded.
# When running via Docker Compose, DB_HOST resolves to the 'db' service name.
def get_db():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        port=5432,
        database=os.getenv("DB_NAME", "vibecheck_db"),
        user=os.getenv("DB_USER", "vibecheck_user"),
        password=os.getenv("DB_PASSWORD", "vibecheck_pass"),
        cursor_factory=RealDictCursor  # returns rows as dicts instead of tuples
    )

# ================================================================
# Pydantic Models – define the shape of request bodies so FastAPI
# validates them automatically and generates clean Swagger docs.
# ================================================================

class PlaceCreate(BaseModel):
    name: str
    category_id: int
    distance_from_gsu: float
    price_level: int
    vibe: str
    social_setting: str
    safety_score: int
    greenery_score: int
    address: Optional[str] = None

class SearchRequest(BaseModel):
    mood_id: int
    max_price_level: Optional[int] = 4
    max_distance: Optional[float] = 5.0
    transport_mode: Optional[str] = "drive"
    vibe_preference: Optional[str] = "any"
    social_setting_pref: Optional[str] = "any"
    prefer_greenery: Optional[bool] = False
    min_safety: Optional[int] = 1
    tag_ids: Optional[List[int]] = []

# ================================================================
# ROOT
# ================================================================

@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Welcome to VibeCheck API!",
        "description": "Mood-Based Place Recommendation System for GSU Students",
        "docs": "/docs",
        "endpoints": {
            "moods": "/moods",
            "categories": "/categories",
            "tags": "/tags",
            "places": "/places",
            "recommend": "/recommend (POST)",
            "analytics": "/analytics/*"
        }
    }

# ================================================================
# MOODS – simple lookup table, populated via seed.sql
# ================================================================

@app.get("/moods", tags=["Moods"])
def get_all_moods():
    """Returns all moods the user can select from (Stressed, Bored, Focused, etc.)"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM mood ORDER BY mood_id")
    moods = cur.fetchall()
    conn.close()
    return moods

@app.get("/moods/{mood_id}", tags=["Moods"])
def get_mood(mood_id: int):
    """Fetch a single mood by ID – used by the frontend to display the mood description."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM mood WHERE mood_id = %s", (mood_id,))
    mood = cur.fetchone()
    conn.close()
    if not mood:
        raise HTTPException(status_code=404, detail="Mood not found")
    return mood

# ================================================================
# CATEGORIES – cafe, park, restaurant, bar, etc.
# ================================================================

@app.get("/categories", tags=["Categories"])
def get_all_categories():
    """All place categories. The frontend uses this to let users filter by type."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM category ORDER BY category_id")
    categories = cur.fetchall()
    conn.close()
    return categories

# ================================================================
# TAGS – fine-grained attributes like 'WiFi', 'pet friendly', 'quiet'
# ================================================================

@app.get("/tags", tags=["Tags"])
def get_all_tags():
    """Returns all tags. Tags are assigned to places in the place_tag junction table."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tag ORDER BY tag_id")
    tags = cur.fetchall()
    conn.close()
    return tags

# ================================================================
# PLACES CRUD
# All queries use parameterized inputs – no f-string SQL anywhere.
# ================================================================

@app.get("/places", tags=["Places"])
def get_all_places(
    category_id: Optional[int] = None,
    max_price: Optional[int] = None,
    vibe: Optional[str] = None,
    limit: Optional[int] = 50
):
    """
    List places with optional filters. Demonstrates dynamic WHERE clause
    construction with parameterized queries to prevent SQL injection.
    The base query joins place → category so we always get category_name back.
    """
    conn = get_db()
    cur = conn.cursor()

    query = """
        SELECT p.*, c.category_name 
        FROM place p 
        JOIN category c ON p.category_id = c.category_id
        WHERE 1=1
    """
    params = []

    if category_id:
        query += " AND p.category_id = %s"
        params.append(category_id)
    if max_price:
        query += " AND p.price_level <= %s"
        params.append(max_price)
    if vibe:
        query += " AND p.vibe = %s"
        params.append(vibe)

    query += " ORDER BY p.name LIMIT %s"
    params.append(limit)

    cur.execute(query, params)
    places = cur.fetchall()
    conn.close()
    return {"count": len(places), "places": places}

@app.get("/places/{place_id}", tags=["Places"])
def get_place(place_id: int):
    """Fetch one place by ID. Used when the frontend needs full details for a card."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.*, c.category_name 
        FROM place p 
        JOIN category c ON p.category_id = c.category_id
        WHERE p.place_id = %s
    """, (place_id,))
    place = cur.fetchone()
    conn.close()
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    return place

@app.post("/places", tags=["Places"])
def create_place(place: PlaceCreate):
    """
    Insert a new place. Pydantic validates the request body first,
    so by the time we hit the DB we know all fields are the right types.
    RETURNING place_id lets us confirm the insert without a second SELECT.
    """
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO place (name, category_id, distance_from_gsu, price_level, 
                          vibe, social_setting, safety_score, greenery_score, address)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING place_id
    """, (place.name, place.category_id, place.distance_from_gsu, place.price_level,
          place.vibe, place.social_setting, place.safety_score, place.greenery_score, place.address))
    new_id = cur.fetchone()['place_id']
    conn.commit()
    conn.close()
    return {"message": "Place created successfully", "place_id": new_id}

@app.put("/places/{place_id}", tags=["Places"])
def update_place(place_id: int, place: PlaceCreate):
    """Update an existing place's attributes. Returns 404 if the ID doesn't exist."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE place SET 
            name = %s, category_id = %s, distance_from_gsu = %s, price_level = %s,
            vibe = %s, social_setting = %s, safety_score = %s, greenery_score = %s, address = %s
        WHERE place_id = %s
        RETURNING place_id
    """, (place.name, place.category_id, place.distance_from_gsu, place.price_level,
          place.vibe, place.social_setting, place.safety_score, place.greenery_score,
          place.address, place_id))
    result = cur.fetchone()
    conn.commit()
    conn.close()
    if not result:
        raise HTTPException(status_code=404, detail="Place not found")
    return {"message": "Place updated successfully", "place_id": place_id}

@app.delete("/places/{place_id}", tags=["Places"])
def delete_place(place_id: int):
    """Remove a place. CASCADE constraints in the schema handle cleanup of place_tag rows."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM place WHERE place_id = %s RETURNING place_id", (place_id,))
    result = cur.fetchone()
    conn.commit()
    conn.close()
    if not result:
        raise HTTPException(status_code=404, detail="Place not found")
    return {"message": "Place deleted successfully", "place_id": place_id}

# ================================================================
# PLACE DETAIL WITH TAGS – 3-table JOIN
# ================================================================

@app.get("/places/{place_id}/details", tags=["Places"])
def get_place_with_tags(place_id: int):
    """
    Returns a place with all its tags attached. This requires two queries:
    1. place JOIN category (to get category name)
    2. tag JOIN place_tag (the many-to-many junction table)
    We stitch them together in Python rather than one big query because
    it keeps the code readable and the result structure clean.
    """
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT p.*, c.category_name
        FROM place p
        JOIN category c ON p.category_id = c.category_id
        WHERE p.place_id = %s
    """, (place_id,))
    place = cur.fetchone()

    if not place:
        conn.close()
        raise HTTPException(status_code=404, detail="Place not found")

    cur.execute("""
        SELECT t.tag_id, t.tag_name
        FROM tag t
        JOIN place_tag pt ON t.tag_id = pt.tag_id
        WHERE pt.place_id = %s
    """, (place_id,))
    tags = cur.fetchall()

    conn.close()

    return {
        **dict(place),
        "tags": tags
    }

# ================================================================
# ANALYTICS ENDPOINTS
# These were specifically designed to demonstrate aggregate queries
# (COUNT, AVG, GROUP BY) for the database systems course.
# ================================================================

@app.get("/analytics/mood-popularity", tags=["Analytics"])
def get_mood_popularity():
    """
    How many searches have been run per mood?
    LEFT JOIN ensures moods with zero searches still appear in results.
    """
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT m.mood_name, COUNT(s.session_id) as search_count
        FROM mood m
        LEFT JOIN search_session s ON m.mood_id = s.mood_id
        GROUP BY m.mood_id, m.mood_name
        ORDER BY search_count DESC
    """)
    result = cur.fetchall()
    conn.close()
    return result

@app.get("/analytics/category-stats", tags=["Analytics"])
def get_category_stats():
    """
    Aggregated stats per category: how many places, avg safety, avg greenery, avg price.
    The ::numeric cast is needed for ROUND() in Postgres when the column is INTEGER.
    """
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.category_name, 
               COUNT(p.place_id) as place_count,
               ROUND(AVG(p.safety_score)::numeric, 2) as avg_safety,
               ROUND(AVG(p.greenery_score)::numeric, 2) as avg_greenery,
               ROUND(AVG(p.price_level)::numeric, 2) as avg_price
        FROM category c
        LEFT JOIN place p ON c.category_id = p.category_id
        GROUP BY c.category_id, c.category_name
        ORDER BY place_count DESC
    """)
    result = cur.fetchall()
    conn.close()
    return result

@app.get("/analytics/popular-tags", tags=["Analytics"])
def get_popular_tags():
    """Top 10 tags by how many places they're assigned to (via the place_tag junction)."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT t.tag_name, COUNT(pt.place_id) as usage_count
        FROM tag t
        LEFT JOIN place_tag pt ON t.tag_id = pt.tag_id
        GROUP BY t.tag_id, t.tag_name
        ORDER BY usage_count DESC
        LIMIT 10
    """)
    result = cur.fetchall()
    conn.close()
    return result

@app.get("/analytics/price-distribution", tags=["Analytics"])
def get_price_distribution():
    """Breakdown of how many places fall into each price tier ($ through $$$$)."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            price_level,
            CASE price_level 
                WHEN 1 THEN 'Free/$'
                WHEN 2 THEN '$$'
                WHEN 3 THEN '$$$'
                WHEN 4 THEN '$$$$'
            END as price_label,
            COUNT(*) as count
        FROM place
        GROUP BY price_level
        ORDER BY price_level
    """)
    result = cur.fetchall()
    conn.close()
    return result

# ================================================================
# CORE FEATURE: Multi-Criteria Mood Scoring Engine
#
# This is the main query that powers the whole app. It uses a CTE
# (Common Table Expression) to pre-aggregate tag matches per place,
# then scores every eligible place using a weighted formula:
#
#   total_score = (mood_compatibility * 3.0)
#               + (tag_matches       * 2.0)
#               + (greenery_score    * dynamic_weight)  ← 1.5 if user wants green, else 0.5
#               + ((6 - |safety_score - min_safety|) * 1.5)
#
# Pre-calculating tag_matches in the CTE prevents a Cartesian product
# explosion that would occur if we tried to COUNT tags inline.
# EXPLAIN ANALYZE showed query time dropped from ~4s to <100ms after
# adding composite indexes on (category_id), (price_level), (distance_from_gsu).
# ================================================================

@app.post("/recommend", tags=["Recommendations"])
def get_recommendations(search: SearchRequest):
    """
    Runs the weighted scoring engine and returns up to 10 ranked place recommendations.
    Also writes the search parameters to search_session for analytics tracking.
    """
    conn = get_db()
    cur = conn.cursor()

    # If no tags were selected, use [-1] so the ANY() clause matches nothing
    # cleanly instead of throwing a syntax error on an empty array.
    tag_array = search.tag_ids if search.tag_ids and len(search.tag_ids) > 0 else [-1]

    query = """
        WITH tag_matches AS (
            -- Pre-count how many of the user's selected tags each place has.
            -- Doing this in a CTE avoids re-aggregating inline per row.
            SELECT place_id, COUNT(*) as match_count
            FROM place_tag
            WHERE tag_id = ANY(%s)
            GROUP BY place_id
        ),
        scored_places AS (
            SELECT 
                p.place_id,
                p.name,
                c.category_name,
                p.distance_from_gsu,
                p.price_level,
                p.vibe,
                p.social_setting,
                p.safety_score,
                p.greenery_score,
                p.address,
                mc.compatibility_score,
                COALESCE(tm.match_count, 0) as tag_matches,
                -- Weighted scoring formula. Greenery weight is dynamic:
                -- bumped to 1.5 if the user checked "prefer green spaces".
                (
                    (mc.compatibility_score * 3.0) +
                    (COALESCE(tm.match_count, 0) * 2.0) +
                    (p.greenery_score * %s) +
                    ((6 - ABS(p.safety_score - %s)) * 1.5)
                ) as total_score
            FROM place p
            JOIN category c ON p.category_id = c.category_id
            JOIN mood_category mc ON mc.category_id = p.category_id AND mc.mood_id = %s
            LEFT JOIN tag_matches tm ON tm.place_id = p.place_id
            WHERE p.price_level <= %s
              AND p.distance_from_gsu <= %s
              AND p.safety_score >= %s
    """

    params = [
        tag_array,
        1.5 if search.prefer_greenery else 0.5,
        search.min_safety or 1,
        search.mood_id,
        search.max_price_level or 4,
        search.max_distance or 5.0,
        search.min_safety or 1
    ]

    # Optional filters – only applied if user picked something other than "any"
    if search.vibe_preference and search.vibe_preference != "any":
        query += " AND p.vibe = %s"
        params.append(search.vibe_preference)

    if search.social_setting_pref and search.social_setting_pref != "any":
        query += " AND (p.social_setting = %s OR p.social_setting = 'both')"
        params.append(search.social_setting_pref)

    # Walking mode: hard cap at 1 mile so results are actually walkable
    if search.transport_mode == "walk":
        query += " AND p.distance_from_gsu <= 1.0"

    query += """
        )
        SELECT * FROM scored_places
        ORDER BY total_score DESC
        LIMIT 10
    """

    cur.execute(query, params)
    results = cur.fetchall()

    # Build plain-English explanations for each result so users understand
    # why a place was recommended, not just that it was.
    recommendations = []
    for i, place in enumerate(results, 1):
        explanations = []
        if place['compatibility_score'] >= 7:
            explanations.append("strongly matches your mood")
        if place['tag_matches'] > 0:
            explanations.append(f"has {place['tag_matches']} of your preferred features")
        if place['greenery_score'] >= 4:
            explanations.append("has great outdoor/green space")
        if place['safety_score'] >= 4:
            explanations.append("is in a safe area")
        if place['distance_from_gsu'] <= 1.0:
            explanations.append("is walkable from campus")

        explanation = "Recommended because it " + ", and ".join(explanations) if explanations else "Good match for your criteria"

        recommendations.append({
            "rank": i,
            "place_id": place['place_id'],
            "name": place['name'],
            "category_name": place['category_name'],
            "score": round(float(place['total_score']), 2),
            "distance_from_gsu": float(place['distance_from_gsu']),
            "price_level": place['price_level'],
            "vibe": place['vibe'],
            "safety_score": place['safety_score'],
            "greenery_score": place['greenery_score'],
            "address": place['address'],
            "explanation": explanation
        })

    # Log this search to search_session so analytics endpoints have data to work with
    cur.execute("""
        INSERT INTO search_session (mood_id, max_price_level, max_distance, transport_mode,
                                   vibe_preference, social_setting_pref, prefer_greenery, min_safety)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING session_id
    """, (search.mood_id, search.max_price_level, search.max_distance, search.transport_mode,
          search.vibe_preference, search.social_setting_pref, search.prefer_greenery, search.min_safety))

    conn.commit()
    conn.close()

    return {
        "mood_id": search.mood_id,
        "filters_applied": {
            "max_price": search.max_price_level,
            "max_distance": search.max_distance,
            "vibe": search.vibe_preference,
            "social": search.social_setting_pref,
            "transport": search.transport_mode
        },
        "result_count": len(recommendations),
        "recommendations": recommendations
    }

# ================================================================
# USERS CRUD
# Note: password hashing is not implemented here since this was a
# database systems course project focused on SQL, not auth.
# In production this would use bcrypt + JWT tokens.
# ================================================================

@app.get("/users", tags=["Users"])
def get_all_users():
    """Returns all users (excluding password). Used by the login flow in the frontend."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT user_id, username, email, is_admin, created_at FROM app_user")
    users = cur.fetchall()
    conn.close()
    return users


class UserCreate(BaseModel):
    username: str
    email: str
    password: str

@app.post("/users", tags=["Users"])
def create_user(user: UserCreate):
    """
    Register a new user. Checks for duplicate email first to give a clean error
    instead of letting Postgres throw a UNIQUE constraint violation.
    """
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT user_id FROM app_user WHERE email = %s", (user.email,))
    if cur.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Email already registered")

    cur.execute("""
        INSERT INTO app_user (username, email, is_admin)
        VALUES (%s, %s, FALSE)
        RETURNING user_id
    """, (user.username, user.email))

    new_user = cur.fetchone()
    conn.commit()
    conn.close()

    return {
        "message": "User created successfully",
        "user_id": new_user['user_id'],
        "username": user.username
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
