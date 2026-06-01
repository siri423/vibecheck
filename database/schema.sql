-- VibeCheck Database Schema
-- CS4710/6710 Database Systems · Georgia State University · Spring 2026
-- Author: Sirichandana Bikkasani
--
-- 9-table schema in 3NF. 6 primary entities + 3 associative tables.
-- Drop order is reverse dependency so foreign key constraints don't block us.

DROP TABLE IF EXISTS session_result CASCADE;
DROP TABLE IF EXISTS search_session CASCADE;
DROP TABLE IF EXISTS place_tag CASCADE;
DROP TABLE IF EXISTS mood_category CASCADE;
DROP TABLE IF EXISTS place CASCADE;
DROP TABLE IF EXISTS tag CASCADE;
DROP TABLE IF EXISTS category CASCADE;
DROP TABLE IF EXISTS mood CASCADE;
DROP TABLE IF EXISTS app_user CASCADE;

-- ================================================================
-- TABLE 1: APP_USER
-- Stores student accounts. is_admin flag kept simple for this project
-- since the focus was on the recommendation engine, not auth.
-- ================================================================
CREATE TABLE app_user (
    user_id   SERIAL PRIMARY KEY,
    username  VARCHAR(50)  NOT NULL UNIQUE,
    email     VARCHAR(100) NOT NULL UNIQUE,
    is_admin  BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ================================================================
-- TABLE 2: MOOD
-- The moods a student can select: Stressed, Bored, Focused, etc.
-- Each mood has a description shown in the UI dropdown.
-- ================================================================
CREATE TABLE mood (
    mood_id   SERIAL PRIMARY KEY,
    mood_name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT
);

-- ================================================================
-- TABLE 3: CATEGORY
-- Broad place types: Cafe, Park, Restaurant, Bar, Library, etc.
-- ================================================================
CREATE TABLE category (
    category_id   SERIAL PRIMARY KEY,
    category_name VARCHAR(50) NOT NULL UNIQUE
);

-- ================================================================
-- TABLE 4: PLACE
-- Core entity. ~100 real GSU-area locations seeded via seed.sql.
-- CHECK constraints enforce valid ranges at the DB level,
-- not just in application code.
-- ================================================================
CREATE TABLE place (
    place_id          SERIAL PRIMARY KEY,
    name              VARCHAR(100) NOT NULL,
    category_id       INT REFERENCES category(category_id) ON DELETE SET NULL,
    distance_from_gsu DECIMAL(3,1) CHECK (distance_from_gsu >= 0),
    price_level       INT CHECK (price_level BETWEEN 1 AND 4),
    vibe              VARCHAR(20)  CHECK (vibe IN ('quiet', 'lively')),
    social_setting    VARCHAR(20)  CHECK (social_setting IN ('solo', 'group', 'both')),
    safety_score      INT CHECK (safety_score BETWEEN 1 AND 5),
    greenery_score    INT CHECK (greenery_score BETWEEN 0 AND 5),
    address           TEXT
);

-- ================================================================
-- TABLE 5: TAG
-- Fine-grained attributes: 'WiFi', 'pet friendly', 'study friendly', etc.
-- Tags are assigned to places in the place_tag junction table.
-- ================================================================
CREATE TABLE tag (
    tag_id   SERIAL PRIMARY KEY,
    tag_name VARCHAR(50) NOT NULL UNIQUE
);

-- ================================================================
-- TABLE 6: SEARCH_SESSION
-- Every time a student runs a search, we log the parameters here.
-- This feeds the analytics endpoints (mood popularity, etc.)
-- user_id is nullable so anonymous searches are still logged.
-- ================================================================
CREATE TABLE search_session (
    session_id           SERIAL PRIMARY KEY,
    user_id              INT REFERENCES app_user(user_id) ON DELETE CASCADE,
    mood_id              INT REFERENCES mood(mood_id) ON DELETE CASCADE,
    max_price_level      INT,
    max_distance         DECIMAL(3,1),
    transport_mode       VARCHAR(10) CHECK (transport_mode IN ('walk', 'drive')),
    vibe_preference      VARCHAR(20),
    social_setting_pref  VARCHAR(20),
    prefer_greenery      BOOLEAN,
    min_safety           INT,
    search_timestamp     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ================================================================
-- TABLE 7: PLACE_TAG (Associative Entity – many-to-many)
-- Resolves the many-to-many between place and tag.
-- Composite PK prevents duplicate assignments.
-- ================================================================
CREATE TABLE place_tag (
    place_id INT REFERENCES place(place_id) ON DELETE CASCADE,
    tag_id   INT REFERENCES tag(tag_id)   ON DELETE CASCADE,
    PRIMARY KEY (place_id, tag_id)
);

-- ================================================================
-- TABLE 8: MOOD_CATEGORY (Associative Entity – many-to-many)
-- Stores how compatible each mood is with each category (1–10 score).
-- The /recommend query joins on this table to get compatibility_score,
-- which becomes the heaviest weight in the scoring formula (×3.0).
-- ================================================================
CREATE TABLE mood_category (
    mood_id              INT REFERENCES mood(mood_id)         ON DELETE CASCADE,
    category_id          INT REFERENCES category(category_id) ON DELETE CASCADE,
    compatibility_score  INT CHECK (compatibility_score BETWEEN 1 AND 10),
    PRIMARY KEY (mood_id, category_id)
);

-- ================================================================
-- TABLE 9: SESSION_RESULT (Associative Entity)
-- Which places were returned for a given search session,
-- and what score / rank they received.
-- ================================================================
CREATE TABLE session_result (
    session_id       INT REFERENCES search_session(session_id) ON DELETE CASCADE,
    place_id         INT REFERENCES place(place_id)            ON DELETE CASCADE,
    calculated_score DECIMAL(5,2),
    rank             INT,
    PRIMARY KEY (session_id, place_id)
);

-- ================================================================
-- INDEXES
-- Added after EXPLAIN ANALYZE showed the recommend query doing full
-- table scans on place. These composite indexes dropped query time
-- from ~4s to <100ms on the local dataset of ~100 places.
-- On a larger dataset the impact would be even more significant.
-- ================================================================
CREATE INDEX idx_place_category ON place(category_id);
CREATE INDEX idx_place_price    ON place(price_level);
CREATE INDEX idx_place_vibe     ON place(vibe);
CREATE INDEX idx_place_distance ON place(distance_from_gsu);
CREATE INDEX idx_search_mood    ON search_session(mood_id);
CREATE INDEX idx_place_tag_place ON place_tag(place_id);
CREATE INDEX idx_place_tag_tag   ON place_tag(tag_id);

DO $$
BEGIN
    RAISE NOTICE '✓ Schema created successfully – 9 tables, 7 indexes';
END $$;
