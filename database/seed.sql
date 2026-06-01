-- VibeCheck Seed Data
-- CS4710/6710 Database Systems Project
-- Populates reference tables with predefined data

-- ============================================
-- MOODS (8 emotional states)
-- ============================================
INSERT INTO mood (mood_name, description) VALUES
('Stressed', 'Need to unwind and decompress'),
('Bored', 'Looking for something interesting to do'),
('Energetic', 'Full of energy and want to be active'),
('Focused', 'Need a quiet place to concentrate'),
('Happy', 'In a good mood and want to celebrate'),
('Lonely', 'Want to be around people or find connection'),
('Sad', 'Feeling down and need comfort'),
('Romantic', 'Looking for a cozy or romantic atmosphere');

-- ============================================
-- CATEGORIES (8 place types)
-- ============================================
INSERT INTO category (category_name) VALUES
('Cafe'),
('Restaurant'),
('Park'),
('Bar'),
('Library'),
('Trail'),
('Dessert Shop'),
('Bookstore');

-- ============================================
-- TAGS (20 descriptive attributes)
-- ============================================
INSERT INTO tag (tag_name) VALUES
('coffee'),
('dessert'),
('outdoor seating'),
('WiFi'),
('scenic view'),
('cocktails'),
('live music'),
('pet friendly'),
('quiet'),
('cozy'),
('lively'),
('romantic'),
('healthy options'),
('late night'),
('study friendly'),
('nature'),
('exercise'),
('art'),
('books'),
('games');

-- ============================================
-- MOOD-CATEGORY COMPATIBILITY SCORES
-- Score scale: 1 (poor match) to 10 (perfect match)
-- ============================================

-- Stressed -> prefers calm, nature, comfort
INSERT INTO mood_category (mood_id, category_id, compatibility_score) VALUES
((SELECT mood_id FROM mood WHERE mood_name = 'Stressed'), (SELECT category_id FROM category WHERE category_name = 'Cafe'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Stressed'), (SELECT category_id FROM category WHERE category_name = 'Restaurant'), 6),
((SELECT mood_id FROM mood WHERE mood_name = 'Stressed'), (SELECT category_id FROM category WHERE category_name = 'Park'), 9),
((SELECT mood_id FROM mood WHERE mood_name = 'Stressed'), (SELECT category_id FROM category WHERE category_name = 'Bar'), 4),
((SELECT mood_id FROM mood WHERE mood_name = 'Stressed'), (SELECT category_id FROM category WHERE category_name = 'Library'), 8),
((SELECT mood_id FROM mood WHERE mood_name = 'Stressed'), (SELECT category_id FROM category WHERE category_name = 'Trail'), 10),
((SELECT mood_id FROM mood WHERE mood_name = 'Stressed'), (SELECT category_id FROM category WHERE category_name = 'Dessert Shop'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Stressed'), (SELECT category_id FROM category WHERE category_name = 'Bookstore'), 8);

-- Bored -> wants stimulation, variety, discovery
INSERT INTO mood_category (mood_id, category_id, compatibility_score) VALUES
((SELECT mood_id FROM mood WHERE mood_name = 'Bored'), (SELECT category_id FROM category WHERE category_name = 'Cafe'), 6),
((SELECT mood_id FROM mood WHERE mood_name = 'Bored'), (SELECT category_id FROM category WHERE category_name = 'Restaurant'), 8),
((SELECT mood_id FROM mood WHERE mood_name = 'Bored'), (SELECT category_id FROM category WHERE category_name = 'Park'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Bored'), (SELECT category_id FROM category WHERE category_name = 'Bar'), 9),
((SELECT mood_id FROM mood WHERE mood_name = 'Bored'), (SELECT category_id FROM category WHERE category_name = 'Library'), 3),
((SELECT mood_id FROM mood WHERE mood_name = 'Bored'), (SELECT category_id FROM category WHERE category_name = 'Trail'), 6),
((SELECT mood_id FROM mood WHERE mood_name = 'Bored'), (SELECT category_id FROM category WHERE category_name = 'Dessert Shop'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Bored'), (SELECT category_id FROM category WHERE category_name = 'Bookstore'), 8);

-- Energetic -> wants activity, social, movement
INSERT INTO mood_category (mood_id, category_id, compatibility_score) VALUES
((SELECT mood_id FROM mood WHERE mood_name = 'Energetic'), (SELECT category_id FROM category WHERE category_name = 'Cafe'), 5),
((SELECT mood_id FROM mood WHERE mood_name = 'Energetic'), (SELECT category_id FROM category WHERE category_name = 'Restaurant'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Energetic'), (SELECT category_id FROM category WHERE category_name = 'Park'), 9),
((SELECT mood_id FROM mood WHERE mood_name = 'Energetic'), (SELECT category_id FROM category WHERE category_name = 'Bar'), 8),
((SELECT mood_id FROM mood WHERE mood_name = 'Energetic'), (SELECT category_id FROM category WHERE category_name = 'Library'), 2),
((SELECT mood_id FROM mood WHERE mood_name = 'Energetic'), (SELECT category_id FROM category WHERE category_name = 'Trail'), 10),
((SELECT mood_id FROM mood WHERE mood_name = 'Energetic'), (SELECT category_id FROM category WHERE category_name = 'Dessert Shop'), 6),
((SELECT mood_id FROM mood WHERE mood_name = 'Energetic'), (SELECT category_id FROM category WHERE category_name = 'Bookstore'), 3);

-- Focused -> needs quiet, minimal distractions
INSERT INTO mood_category (mood_id, category_id, compatibility_score) VALUES
((SELECT mood_id FROM mood WHERE mood_name = 'Focused'), (SELECT category_id FROM category WHERE category_name = 'Cafe'), 8),
((SELECT mood_id FROM mood WHERE mood_name = 'Focused'), (SELECT category_id FROM category WHERE category_name = 'Restaurant'), 3),
((SELECT mood_id FROM mood WHERE mood_name = 'Focused'), (SELECT category_id FROM category WHERE category_name = 'Park'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Focused'), (SELECT category_id FROM category WHERE category_name = 'Bar'), 1),
((SELECT mood_id FROM mood WHERE mood_name = 'Focused'), (SELECT category_id FROM category WHERE category_name = 'Library'), 10),
((SELECT mood_id FROM mood WHERE mood_name = 'Focused'), (SELECT category_id FROM category WHERE category_name = 'Trail'), 6),
((SELECT mood_id FROM mood WHERE mood_name = 'Focused'), (SELECT category_id FROM category WHERE category_name = 'Dessert Shop'), 5),
((SELECT mood_id FROM mood WHERE mood_name = 'Focused'), (SELECT category_id FROM category WHERE category_name = 'Bookstore'), 9);

-- Happy -> wants celebration, social, fun
INSERT INTO mood_category (mood_id, category_id, compatibility_score) VALUES
((SELECT mood_id FROM mood WHERE mood_name = 'Happy'), (SELECT category_id FROM category WHERE category_name = 'Cafe'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Happy'), (SELECT category_id FROM category WHERE category_name = 'Restaurant'), 9),
((SELECT mood_id FROM mood WHERE mood_name = 'Happy'), (SELECT category_id FROM category WHERE category_name = 'Park'), 8),
((SELECT mood_id FROM mood WHERE mood_name = 'Happy'), (SELECT category_id FROM category WHERE category_name = 'Bar'), 10),
((SELECT mood_id FROM mood WHERE mood_name = 'Happy'), (SELECT category_id FROM category WHERE category_name = 'Library'), 3),
((SELECT mood_id FROM mood WHERE mood_name = 'Happy'), (SELECT category_id FROM category WHERE category_name = 'Trail'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Happy'), (SELECT category_id FROM category WHERE category_name = 'Dessert Shop'), 9),
((SELECT mood_id FROM mood WHERE mood_name = 'Happy'), (SELECT category_id FROM category WHERE category_name = 'Bookstore'), 5);

-- Lonely -> wants social connection, people
INSERT INTO mood_category (mood_id, category_id, compatibility_score) VALUES
((SELECT mood_id FROM mood WHERE mood_name = 'Lonely'), (SELECT category_id FROM category WHERE category_name = 'Cafe'), 8),
((SELECT mood_id FROM mood WHERE mood_name = 'Lonely'), (SELECT category_id FROM category WHERE category_name = 'Restaurant'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Lonely'), (SELECT category_id FROM category WHERE category_name = 'Park'), 6),
((SELECT mood_id FROM mood WHERE mood_name = 'Lonely'), (SELECT category_id FROM category WHERE category_name = 'Bar'), 9),
((SELECT mood_id FROM mood WHERE mood_name = 'Lonely'), (SELECT category_id FROM category WHERE category_name = 'Library'), 4),
((SELECT mood_id FROM mood WHERE mood_name = 'Lonely'), (SELECT category_id FROM category WHERE category_name = 'Trail'), 5),
((SELECT mood_id FROM mood WHERE mood_name = 'Lonely'), (SELECT category_id FROM category WHERE category_name = 'Dessert Shop'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Lonely'), (SELECT category_id FROM category WHERE category_name = 'Bookstore'), 6);

-- Sad -> wants comfort, gentle atmosphere
INSERT INTO mood_category (mood_id, category_id, compatibility_score) VALUES
((SELECT mood_id FROM mood WHERE mood_name = 'Sad'), (SELECT category_id FROM category WHERE category_name = 'Cafe'), 8),
((SELECT mood_id FROM mood WHERE mood_name = 'Sad'), (SELECT category_id FROM category WHERE category_name = 'Restaurant'), 6),
((SELECT mood_id FROM mood WHERE mood_name = 'Sad'), (SELECT category_id FROM category WHERE category_name = 'Park'), 9),
((SELECT mood_id FROM mood WHERE mood_name = 'Sad'), (SELECT category_id FROM category WHERE category_name = 'Bar'), 3),
((SELECT mood_id FROM mood WHERE mood_name = 'Sad'), (SELECT category_id FROM category WHERE category_name = 'Library'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Sad'), (SELECT category_id FROM category WHERE category_name = 'Trail'), 8),
((SELECT mood_id FROM mood WHERE mood_name = 'Sad'), (SELECT category_id FROM category WHERE category_name = 'Dessert Shop'), 10),
((SELECT mood_id FROM mood WHERE mood_name = 'Sad'), (SELECT category_id FROM category WHERE category_name = 'Bookstore'), 9);

-- Romantic -> wants intimate, cozy, special
INSERT INTO mood_category (mood_id, category_id, compatibility_score) VALUES
((SELECT mood_id FROM mood WHERE mood_name = 'Romantic'), (SELECT category_id FROM category WHERE category_name = 'Cafe'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Romantic'), (SELECT category_id FROM category WHERE category_name = 'Restaurant'), 10),
((SELECT mood_id FROM mood WHERE mood_name = 'Romantic'), (SELECT category_id FROM category WHERE category_name = 'Park'), 9),
((SELECT mood_id FROM mood WHERE mood_name = 'Romantic'), (SELECT category_id FROM category WHERE category_name = 'Bar'), 8),
((SELECT mood_id FROM mood WHERE mood_name = 'Romantic'), (SELECT category_id FROM category WHERE category_name = 'Library'), 4),
((SELECT mood_id FROM mood WHERE mood_name = 'Romantic'), (SELECT category_id FROM category WHERE category_name = 'Trail'), 7),
((SELECT mood_id FROM mood WHERE mood_name = 'Romantic'), (SELECT category_id FROM category WHERE category_name = 'Dessert Shop'), 9),
((SELECT mood_id FROM mood WHERE mood_name = 'Romantic'), (SELECT category_id FROM category WHERE category_name = 'Bookstore'), 6);

-- Success message
DO $$
BEGIN
    RAISE NOTICE '✓ Seed data loaded: 8 moods, 8 categories, 20 tags, 64 compatibility mappings';
END $$;
