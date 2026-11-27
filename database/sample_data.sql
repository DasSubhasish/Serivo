
INSERT INTO words (word, language) VALUES
('hello', 'en'),
('house', 'en'),
('das Haus', 'de'),
('water', 'en'),
('das Wasser', 'de'),
('book', 'en'),
('das Buch', 'de'),
('die Praxis', 'de'),
('medical practice', 'en'),
('der Termin', 'de'),
('appointment', 'en'),
('der Arzt', 'de'),
('doctor', 'en'),
('beschließen', 'de'),
('to decide', 'en'),
('die Gewohnheit', 'de'),
('habit', 'en'),
('verbringen', 'de'),
('to spend', 'en'),
('beruflich', 'de'),
('professional/ career related', 'en'),
('verbessern', 'de'),
('to improve', 'en'),
('die Fähigkeit', 'de'),
('skill/ ability', 'en');

INSERT INTO word_translations (word_id, translated_word_id) VALUES
(3, 2),
(5, 4),
(7, 6),
(8, 9),
(10, 11),
(12, 13),
(14, 15),
(16, 17),
(18, 19),
(20, 21),
(22, 23),
(24, 25);


INSERT INTO phrases(phrase, language)
VALUES
('zu Hause', 'de'),
('nach Hause', 'de'),
('at home', 'en'),
('to home', 'en'),       
('ein Glas Wasser', 'de'),
('Wasser trinken', 'de'),  
('a glass of water', 'en'),
('drink water', 'en'),   
('ein gutes Buch', 'de'),
('ein Buch lesen', 'de'), 
('a good book', 'en'),
('read a book', 'en'),     
('in der Praxis', 'de'),
('in die Praxis', 'de'),    
('at the doctor''s practice', 'en'),
('to the doctor''s practice', 'en'),
('einen Termin haben', 'de'),
('einen Termin vereinbaren', 'de'), 
('have an appointment', 'en'),
('make an appointment', 'en'),   
('zum Arzt gehen', 'de'),
('beim Arzt', 'de'),              
('go to the doctor', 'en'),
('at the doctor''s', 'en'),        
('etwas beschließen', 'de'),
('gemeinsam beschließen', 'de'),    
('decide on something', 'en'),
('decide together', 'en'),           
('eine gute Gewohnheit', 'de'),
('schlechte Gewohnheiten', 'de'),     
('a good habit','en'),
('bad habits', 'en'),                  
('Zeit verbringen', 'de'),
('Zeit mit Freunden verbringen', 'de'), 
('spend time', 'en'),
('spend time with friends', 'en'),
('beruflich unterwegs', 'de'),
('berufliche Erfahrung', 'de'),  
('away/traveling for work', 'en'),
('professional experience', 'en'),
('Deutsch verbessern', 'de'),
('sich verbessern', 'de'),    
('improve German', 'en'),
('improve/ get better', 'en'),
('eine wichtige Fähigkeit', 'de'),
('Fähigkeiten entwickeln', 'de'),
('an important skill', 'en'),
('develop skills', 'en');

--
-- IMPORTANT:
-- phrase_id = German phrase
-- translated_phrase_id = English phrase
-- Always insert translations in German -> English direction.

INSERT INTO phrase_translations(phrase_id, translated_phrase_id)
VALUES
  (1,3),
  (2,4),
  (5,7),
  (6,8),
  (9,11),
  (10,12),
  (13,15),
  (14,16),
  (17,19),
  (18,20),
  (21,23),
  (22,24),
  (25,27),
  (26,28),
  (29,31),
  (30,32),
  (33,35),
  (34,36),
  (37,39),
  (38,40),
  (41,43),
  (42,44),
  (45,47),
  (46,48);

INSERT INTO word_phrases(word_id, phrase_id)
VALUES
  (3, 1),
  (3, 2),
  (5, 5),
  (5, 6),
  (7, 9),
  (7, 10),
  (8, 13),
  (8, 14),
  (10, 17),
  (10, 18),
  (12, 21),
  (12, 22),
  (14, 25),
  (14, 26),
  (16, 29),
  (16, 30),
  (18, 33),
  (18, 34),
  (20, 37),
  (20, 38),
  (22, 41),
  (22, 42),
  (24, 45),
  (24, 46);
  

-- ============================================================
-- PASSAGES
-- ============================================================
INSERT INTO passages(title, language, text)
VALUES
('empty title', '', 'empty text'),
('title2 in German', 'de', 'text2 in German'),
('title3 in English', 'en', 'text3 in English'),
('title4 in German', 'de', 'text4 in German'),
('title5 in English', 'en', 'text5 in English'),
('title6 in German', 'de', 'text6 in German'),
('title7 in English', 'en', 'text7 in English');


-- ============================================================
-- PASSAGE_TRANSLATIONS
-- ============================================================
--
-- IMPORTANT:
-- passage_id = the passage being studied
-- translated_passage_id = English passage
-- Always insert translations in German -> English direction.


INSERT INTO passage_translations(passage_id, translated_passage_id)
VALUES
  (2,3),
  (4,5),
  (6,7);
 

-- ============================================================
-- PASSAGE VOCABULARY
-- ============================================================
--

-- word_id may refer to either a German or English word.
-- 
-- passage_id = the passage being studied
-- word_id    = a vocabulary word in the same language as that passage
--
-- The word's translation is found through word_translations.
--
-- Example:
--   English passage -> English word -> German translation
--   German passage  -> German word  -> English translation
--
-- The application determines the language from words.language.
--
-- For word_translations, always use:
--     word_id             = German word
--     translated_word_id  = English word
-- ============================================================
INSERT INTO passage_vocabulary(passage_id, word_id)
VALUES
     (3, 9),
     (3, 11),
     (3, 13),
     (5, 15),
     (5, 17),
     (5, 19),
     (7, 21),
     (7, 23),
     (7,25);

