# words
#-------------------------------
CREATE TABLE words (
    id INT NOT NULL AUTO_INCREMENT,
    word VARCHAR(100) COLLATE utf8mb4_0900_as_ci NOT NULL,
    language VARCHAR(10) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_words_word_language (word, language)
);

# word_translations 
#-------------------------------
CREATE TABLE word_translations (
    word_id INT NOT NULL,
    translated_word_id INT NOT NULL,
    
    UNIQUE KEY (word_id, translated_word_id),
    KEY (translated_word_id),

    CONSTRAINT fk_wt_translated
        FOREIGN KEY (translated_word_id)
        REFERENCES words (id),
    CONSTRAINT fk_wt_word
        FOREIGN KEY (word_id)
        REFERENCES words (id)
);

# passages
#-------------------------------
CREATE TABLE passages (
    id INT NOT NULL AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    language VARCHAR(10) NOT NULL,
    text TEXT NOT NULL,
    PRIMARY KEY (id)
);

#passage_translations 
#-------------------------------
CREATE TABLE passage_translations (
    passage_id INT NOT NULL,
    translated_passage_id INT NOT NULL,

    UNIQUE KEY (passage_id, translated_passage_id),
    KEY (translated_passage_id),

    CONSTRAINT fk_passage_translation_passage
        FOREIGN KEY (passage_id)
        REFERENCES passages (id),
    CONSTRAINT fk_passage_translation_translated
        FOREIGN KEY (translated_passage_id)
        REFERENCES passages (id)
);

# passage_vocabulary 
#-------------------------------
CREATE TABLE passage_vocabulary (
    passage_id INT NOT NULL,
    word_id INT NOT NULL,

    UNIQUE KEY (passage_id, word_id),
    KEY (word_id),

    CONSTRAINT fk_passage_vocabulary_passage
        FOREIGN KEY (passage_id)
        REFERENCES passages (id),
    CONSTRAINT fk_passage_vocabulary_word
        FOREIGN KEY (word_id)
        REFERENCES words (id)
);

# phrases
#-------------------------------
CREATE TABLE phrases (
    id INT NOT NULL AUTO_INCREMENT,
    phrase VARCHAR(500) COLLATE utf8mb4_0900_as_ci NOT NULL,
    language VARCHAR(10) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_phrases_phrase_language (phrase, language)
);


# phrase_translations
#-------------------------------
CREATE TABLE phrase_translations (
    phrase_id INT NOT NULL,
    translated_phrase_id INT NOT NULL,

    UNIQUE KEY (phrase_id, translated_phrase_id),
    KEY (translated_phrase_id),

    CONSTRAINT fk_phrase_translations_phrase
        FOREIGN KEY (phrase_id)
        REFERENCES phrases (id),

    CONSTRAINT fk_phrase_translations_translated
        FOREIGN KEY (translated_phrase_id)
        REFERENCES phrases (id)
);

# word_phrases
#-------------------------------
CREATE TABLE word_phrases (
    word_id INT NOT NULL,
    phrase_id INT NOT NULL,

    UNIQUE KEY (word_id, phrase_id),
    KEY (phrase_id),

    CONSTRAINT fk_word_phrases_phrase
        FOREIGN KEY (phrase_id)
        REFERENCES phrases (id),

    CONSTRAINT fk_word_phrases_word
        FOREIGN KEY (word_id)
        REFERENCES words (id)
);
