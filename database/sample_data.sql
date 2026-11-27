INSERT IGNORE INTO words (word, language) VALUES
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
('work-related', 'en'),
('verbessern', 'de'),
('to improve', 'en'),
('die Fähigkeit', 'de'),
('skill', 'en');


INSERT IGNORE INTO word_translations (word_id, translated_word_id)
SELECT
    german.id,
    english.id
FROM (
    SELECT 'das Haus' AS german_word, 'house' AS english_word
    UNION ALL SELECT 'das Wasser', 'water'
    UNION ALL SELECT 'das Buch', 'book'
    UNION ALL SELECT 'die Praxis', 'medical practice'
    UNION ALL SELECT 'der Termin', 'appointment'
    UNION ALL SELECT 'der Arzt', 'doctor'
    UNION ALL SELECT 'beschließen', 'to decide'
    UNION ALL SELECT 'die Gewohnheit', 'habit'
    UNION ALL SELECT 'verbringen', 'to spend'
    UNION ALL SELECT 'beruflich', 'work-related'
    UNION ALL SELECT 'verbessern', 'to improve'
    UNION ALL SELECT 'die Fähigkeit', 'skill'
) AS translations
JOIN words AS german
    ON german.word = translations.german_word
    AND german.language = 'de'
JOIN words AS english
    ON english.word = translations.english_word
    AND english.language = 'en';


INSERT IGNORE INTO phrases(phrase, language)
VALUES
('zu Hause', 'de'),
('nach Hause', 'de'),
('at home', 'en'),
('to go home', 'en'),       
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
('at the doctor''s office', 'en'),
('to the doctor''s office', 'en'),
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
('decide something', 'en'),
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
('travelling for work', 'en'),
('professional experience', 'en'),
('Deutsch verbessern', 'de'),
('sich verbessern', 'de'),    
('improve German', 'en'),
('get better', 'en'),
('eine wichtige Fähigkeit', 'de'),
('Fähigkeiten entwickeln', 'de'),
('an important skill', 'en'),
('develop skills', 'en');

--
-- IMPORTANT:
-- phrase_id = German phrase
-- translated_phrase_id = English phrase
-- Always insert translations in German -> English direction.

INSERT IGNORE INTO phrase_translations (phrase_id, translated_phrase_id)
SELECT
    german.id,
    english.id
FROM (
    SELECT 'zu Hause' AS german_phrase, 'at home' AS english_phrase
    UNION ALL SELECT 'nach Hause', 'to go home'
    UNION ALL SELECT 'ein Glas Wasser', 'a glass of water'
    UNION ALL SELECT 'Wasser trinken', 'drink water'
    UNION ALL SELECT 'ein gutes Buch', 'a good book'
    UNION ALL SELECT 'ein Buch lesen', 'read a book'
    UNION ALL SELECT 'in der Praxis', 'at the doctor''s office'
    UNION ALL SELECT 'in die Praxis', 'to the doctor''s office'
    UNION ALL SELECT 'einen Termin haben', 'have an appointment'
    UNION ALL SELECT 'einen Termin vereinbaren', 'make an appointment'
    UNION ALL SELECT 'zum Arzt gehen', 'go to the doctor'
    UNION ALL SELECT 'beim Arzt', 'at the doctor''s'
    UNION ALL SELECT 'etwas beschließen', 'decide something'
    UNION ALL SELECT 'gemeinsam beschließen', 'decide together'
    UNION ALL SELECT 'eine gute Gewohnheit', 'a good habit'
    UNION ALL SELECT 'schlechte Gewohnheiten', 'bad habits'
    UNION ALL SELECT 'Zeit verbringen', 'spend time'
    UNION ALL SELECT 'Zeit mit Freunden verbringen', 'spend time with friends'
    UNION ALL SELECT 'beruflich unterwegs', 'travelling for work'
    UNION ALL SELECT 'berufliche Erfahrung', 'professional experience'
    UNION ALL SELECT 'Deutsch verbessern', 'improve German'
    UNION ALL SELECT 'sich verbessern', 'get better'
    UNION ALL SELECT 'eine wichtige Fähigkeit', 'an important skill'
    UNION ALL SELECT 'Fähigkeiten entwickeln', 'develop skills'
) AS translations
JOIN phrases AS german
    ON german.phrase = translations.german_phrase
    AND german.language = 'de'
JOIN phrases AS english
    ON english.phrase = translations.english_phrase
    AND english.language = 'en';



INSERT IGNORE INTO word_phrases (word_id, phrase_id)
SELECT
    words.id,
    phrases.id
FROM (
    SELECT 'das Haus' AS word, 'zu Hause' AS phrase
    UNION ALL SELECT 'das Haus', 'nach Hause'
    UNION ALL SELECT 'das Wasser', 'ein Glas Wasser'
    UNION ALL SELECT 'das Wasser', 'Wasser trinken'
    UNION ALL SELECT 'das Buch', 'ein gutes Buch'
    UNION ALL SELECT 'das Buch', 'ein Buch lesen'
    UNION ALL SELECT 'die Praxis', 'in der Praxis'
    UNION ALL SELECT 'die Praxis', 'in die Praxis'
    UNION ALL SELECT 'der Termin', 'einen Termin haben'
    UNION ALL SELECT 'der Termin', 'einen Termin vereinbaren'
    UNION ALL SELECT 'der Arzt', 'zum Arzt gehen'
    UNION ALL SELECT 'der Arzt', 'beim Arzt'
    UNION ALL SELECT 'beschließen', 'etwas beschließen'
    UNION ALL SELECT 'beschließen', 'gemeinsam beschließen'
    UNION ALL SELECT 'die Gewohnheit', 'eine gute Gewohnheit'
    UNION ALL SELECT 'die Gewohnheit', 'schlechte Gewohnheiten'
    UNION ALL SELECT 'verbringen', 'Zeit verbringen'
    UNION ALL SELECT 'verbringen', 'Zeit mit Freunden verbringen'
    UNION ALL SELECT 'beruflich', 'beruflich unterwegs'
    UNION ALL SELECT 'beruflich', 'berufliche Erfahrung'
    UNION ALL SELECT 'verbessern', 'Deutsch verbessern'
    UNION ALL SELECT 'verbessern', 'sich verbessern'
    UNION ALL SELECT 'die Fähigkeit', 'eine wichtige Fähigkeit'
    UNION ALL SELECT 'die Fähigkeit', 'Fähigkeiten entwickeln'
) AS relationships
JOIN words
    ON words.word = relationships.word
    AND words.language = 'de'
JOIN phrases
    ON phrases.phrase = relationships.phrase
    AND phrases.language = 'de';
