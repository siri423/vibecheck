"""
load_places.py – Seeds the database with real GSU-area locations from places.csv.

This script runs once after the schema and seed.sql have been applied.
It reads each row from data/places.csv, looks up the matching category_id,
inserts the place, then figures out which tags apply using rule-based logic
(category + vibe + greenery score) and writes those to the place_tag junction table.

Run from the project root after `docker compose up -d`:
    docker exec vibecheck_api python load_places.py
"""

import csv
import psycopg2
from psycopg2.extras import RealDictCursor
import os

# Connection params read from env so this works both inside Docker and locally.
# Locally, DB_HOST should be 'localhost'; inside Docker it's 'db'.
DB_PARAMS = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': 5432,
    'database': os.getenv('DB_NAME', 'vibecheck_db'),
    'user': os.getenv('DB_USER', 'vibecheck_user'),
    'password': os.getenv('DB_PASSWORD', 'vibecheck_pass')
}


def assign_tags(place_name, category, vibe, greenery_score, price_level):
    """
    Rule-based tag assignment. Rather than storing tags in the CSV,
    we derive them from what we already know about a place.
    Returns a deduplicated list of tag name strings.
    """
    tags = []

    # Category gives us the most reliable signal for what a place offers
    if category == 'Cafe':
        tags.extend(['coffee', 'WiFi'])
        if 'Coffee' in place_name:
            tags.append('study friendly')

    elif category == 'Restaurant':
        if price_level >= 3:
            tags.append('romantic')   # upscale restaurants tend to be date spots
        tags.append('outdoor seating')

    elif category == 'Park':
        tags.extend(['nature', 'outdoor seating', 'scenic view', 'exercise', 'pet friendly'])

    elif category == 'Bar':
        tags.extend(['cocktails', 'lively', 'late night'])
        if 'Brewing' in place_name or 'Brewery' in place_name:
            tags.append('outdoor seating')  # most Atlanta breweries have patios

    elif category == 'Library':
        tags.extend(['quiet', 'study friendly', 'WiFi', 'books'])

    elif category == 'Trail':
        tags.extend(['nature', 'exercise', 'scenic view', 'pet friendly'])

    elif category == 'Dessert Shop':
        tags.extend(['dessert', 'cozy'])
        if 'Ice Cream' in place_name or 'Jenis' in place_name:
            tags.append('outdoor seating')

    elif category == 'Bookstore':
        tags.extend(['books', 'quiet', 'cozy'])

    # Vibe refines some tags but we don't want duplicates with what's already there
    if vibe == 'quiet':
        if 'quiet' not in tags:
            tags.append('quiet')
        if 'cozy' not in tags and category in ['Cafe', 'Bookstore', 'Dessert Shop']:
            tags.append('cozy')
    elif vibe == 'lively':
        if 'lively' not in tags:
            tags.append('lively')

    # High greenery score → nature tags even if not a park or trail
    if greenery_score >= 4:
        if 'nature' not in tags:
            tags.append('nature')
        if 'scenic view' not in tags:
            tags.append('scenic view')

    return list(set(tags))  # deduplicate just in case any rule fires twice


def load_places():
    print("Connecting to database...")
    conn = psycopg2.connect(**DB_PARAMS, cursor_factory=RealDictCursor)
    cur = conn.cursor()

    # Build lookup dicts so we can map names → IDs without hitting the DB per row
    cur.execute("SELECT category_id, category_name FROM category")
    categories = {row['category_name']: row['category_id'] for row in cur.fetchall()}

    cur.execute("SELECT tag_id, tag_name FROM tag")
    tags_dict = {row['tag_name']: row['tag_id'] for row in cur.fetchall()}

    print(f"Found {len(categories)} categories and {len(tags_dict)} tags")

    places_inserted = 0
    tags_assigned = 0

    print("\nReading places.csv...")
    with open('data/places.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            category_name = row['category']
            category_id = categories.get(category_name)

            if not category_id:
                print(f"Warning: Category '{category_name}' not found for {row['name']} – skipping")
                continue

            cur.execute("""
                INSERT INTO place (name, category_id, distance_from_gsu, price_level, 
                                 vibe, social_setting, safety_score, greenery_score, address)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING place_id
            """, (
                row['name'],
                category_id,
                float(row['distance_from_gsu']),
                int(row['price_level']),
                row['vibe'],
                row['social_setting'],
                int(row['safety_score']),
                int(row['greenery_score']),
                row['address']
            ))

            place_id = cur.fetchone()['place_id']
            places_inserted += 1

            tag_names = assign_tags(
                row['name'],
                category_name,
                row['vibe'],
                int(row['greenery_score']),
                int(row['price_level'])
            )

            for tag_name in tag_names:
                tag_id = tags_dict.get(tag_name)
                if tag_id:
                    cur.execute("""
                        INSERT INTO place_tag (place_id, tag_id)
                        VALUES (%s, %s)
                        ON CONFLICT DO NOTHING
                    """, (place_id, tag_id))
                    tags_assigned += 1

            print(f"  ✓ {row['name']} ({category_name}) – {len(tag_names)} tags")

    conn.commit()

    print(f"\n{'='*60}")
    print(f"Done! Loaded {places_inserted} places with {tags_assigned} tag assignments")
    print(f"{'='*60}")

    # Quick sanity check after loading
    cur.execute("""
        SELECT c.category_name, COUNT(p.place_id) as count
        FROM category c
        LEFT JOIN place p ON c.category_id = p.category_id
        GROUP BY c.category_name
        ORDER BY count DESC
    """)

    print("\nPlaces by Category:")
    for row in cur.fetchall():
        print(f"  {row['category_name']}: {row['count']}")

    cur.execute("SELECT COUNT(DISTINCT place_id) as places, COUNT(*) as total_tags FROM place_tag")
    stats = cur.fetchone()
    print(f"\nTag Stats: {stats['places']} places tagged, {stats['total_tags']} total assignments")
    print(f"  Avg {stats['total_tags'] / stats['places']:.1f} tags per place")

    conn.close()
    print("\nReady to use!")


if __name__ == "__main__":
    try:
        load_places()
    except FileNotFoundError:
        print("Error: data/places.csv not found.")
        print("Make sure you're running this from the project root directory.")
    except psycopg2.OperationalError as e:
        print(f"Database connection error: {e}")
        print("Make sure Docker containers are running: docker compose up -d")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
