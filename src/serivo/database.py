import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    config = {
        "host": os.getenv("MYSQL_HOST"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER"),
        "password": os.getenv("MYSQL_PASSWORD"),
        "database": os.getenv("MYSQL_DATABASE"),
    }

    missing_vars = [
        f"MYSQL_{key.upper()}" for key, value in config.items() if not value
    ]

    if missing_vars:
        raise RuntimeError(
            f"Missing required environment variables: {', '.join(missing_vars)}"
        )

    try:
        return mysql.connector.connect(**config)
    except mysql.connector.Error as exc:
        raise RuntimeError("Could not connect to the database.") from exc


def fetch_passage_vocabulary(passage_id, language):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        return query_passage_vocabulary(cursor, passage_id, language)
    finally:
        cursor.close()
        conn.close()


def query_passage_vocabulary(cursor, pid, lang):
    """
     pid: passage id
    lang: language in which the words stored in the database corresponding to that passage
    """

    query = """
     SELECT w1.id, w1.word, w2.word
     FROM passage_vocabulary AS pv
     JOIN words AS w1 ON pv.word_id = w1.id
     JOIN word_translations AS wt ON (w1.id = wt.word_id
        OR w1.id = wt.translated_word_id)
     JOIN words AS w2 ON (w2.id = wt.translated_word_id
     OR w2.id = wt.word_id)
     AND w2.id != w1.id
     WHERE pv.passage_id = %s
     AND w1.language = %s
   """
    cursor.execute(query, (pid, lang))
    return cursor.fetchall()


def fetch_passage_titles(lang):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        return query_passage_titles(cursor, lang)
    finally:
        cursor.close()
        conn.close()


def fetch_passage_pair(passage_id, language):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        return query_passage_pairs(cursor, passage_id, language)
    finally:
        cursor.close()
        conn.close()


def query_passage_pairs(cursor, pid, lang):

    query = """
   SELECT
   p1.text,
   p1.language,
   p2.text,
   p2.language
   FROM passage_translations AS pt
   JOIN passages AS p1 ON pt.passage_id = p1.id
   JOIN passages AS p2 ON pt.translated_passage_id = p2.id
   WHERE (p2.id = %s AND p2.language = %s)
   OR (p1.id = %s AND p1.language = %s)
  """

    cursor.execute(query, (pid, lang, pid, lang))
    return cursor.fetchall()


def query_passage_titles(cursor, lang):
    query = """
     SELECT id, title FROM  passages WHERE language=%s
   """
    cursor.execute(query, (lang,))
    return cursor.fetchall()


def fetch_passage_pair_id(passage_id, language):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        return query_passage_pairs_id(cursor, passage_id, language)
    finally:
        cursor.close()
        conn.close()


def query_passage_pairs_id(cursor, pid, lang):

    query = """
   SELECT
   p1.id,
   p1.language,
   p2.id,
   p2.language
   FROM passage_translations AS pt
   JOIN passages AS p1 ON pt.passage_id = p1.id
   JOIN passages AS p2 ON pt.translated_passage_id = p2.id
   WHERE (p2.id = %s AND p2.language = %s)
   OR (p1.id = %s AND p1.language = %s)
  """

    cursor.execute(query, (pid, lang, pid, lang))
    return cursor.fetchall()


def query_available_languages(cursor):
    query = """
        SELECT DISTINCT language
        FROM words
        ORDER BY language
    """
    cursor.execute(query)
    return cursor.fetchall()


def fetch_available_languages():
    conn = get_connection()
    cursor = conn.cursor()

    try:
        return query_available_languages(cursor)
    finally:
        cursor.close()
        conn.close()


def query_untranslated_words(cursor, source_language, target_language):
    query = """
    SELECT
        source.id,
        source.word
    FROM words AS source
    WHERE source.language = %s
    AND NOT EXISTS (
        SELECT 1
        FROM word_translations AS wt
        JOIN words AS target
            ON target.id = CASE
                WHEN wt.word_id = source.id
                THEN wt.translated_word_id
                ELSE wt.word_id
            END
        WHERE (
            wt.word_id = source.id
            OR wt.translated_word_id = source.id
        )
        AND target.language = %s
    )
    ORDER BY source.word;
    """
    cursor.execute(query, (source_language, target_language))
    return cursor.fetchall()


def fetch_untranslated_words(source_language, target_language):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        return query_untranslated_words(cursor, source_language, target_language)
    finally:
        cursor.close()
        conn.close()


def fetch_vocabulary(source_language, target_language):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        return query_vocab_pairs(cursor, source_language, target_language)
    finally:
        cursor.close()
        conn.close()


def query_vocab_pairs(cursor, source_language, target_language):
    query = """
        SELECT
            source.id,
            target.id,
            source.word,
            target.word
        FROM word_translations AS wt
        JOIN words AS source
            ON source.id IN (wt.word_id, wt.translated_word_id)
        JOIN words AS target
            ON target.id IN (wt.word_id, wt.translated_word_id)
        WHERE source.language = %s
          AND target.language = %s
  """
    cursor.execute(query, (source_language, target_language))
    return cursor.fetchall()


def fetch_a_vocab_pairs_id(word_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        return query_a_vocab_pairs_id(cursor, word_id)
    finally:
        cursor.close()
        conn.close()


def query_a_vocab_pairs_id(cursor, word_id):
    query = """
   SELECT
        wt.translated_word_id,
        wt.word_id 
   FROM word_translations AS wt
   WHERE (wt.word_id = %s) OR (wt.translated_word_id = %s)
  """

    cursor.execute(query, (word_id, word_id))
    return cursor.fetchall()


def fetch_translation_status(source_language, target_language):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        return query_translation_status(cursor, source_language, target_language)
    finally:
        cursor.close()
        conn.close()


def query_translation_status(cursor, source_language, target_language):
    query = """
    SELECT
        COUNT(*) AS total_words,
        SUM(has_translation) AS translated_words,
        SUM(NOT has_translation) AS untranslated_words
    FROM (
        SELECT
            source.id,
            EXISTS (
                SELECT 1
                FROM word_translations AS wt
                JOIN words AS target
                    ON target.id = CASE
                        WHEN wt.word_id = source.id
                        THEN wt.translated_word_id
                        ELSE wt.word_id
                    END
                WHERE (
                    wt.word_id = source.id
                    OR wt.translated_word_id = source.id
                )
                AND target.language = %s
            ) AS has_translation
        FROM words AS source
        WHERE source.language = %s
    ) AS translation_status;
    """
    cursor.execute(query, (target_language, source_language))
    return cursor.fetchone()


def fetch_word_phrases(word_id, source_language, target_language):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        return query_word_phrases(cursor, word_id, source_language, target_language)
    finally:
        cursor.close()
        conn.close()


# def query_word_phrases(cursor, word_id_ln1, word_id_ln2):
def query_word_phrases(cursor, word_id, source_language, target_language):
    query = """
    SELECT
        source_phrase.phrase,
        target_phrase.phrase
    FROM word_phrases AS wp
    JOIN word_translations AS wt
        ON wp.word_id IN (wt.word_id, wt.translated_word_id)
        AND (wt.word_id = %s OR wt.translated_word_id = %s)
    JOIN phrase_translations AS pt
        ON wp.phrase_id IN (pt.phrase_id, pt.translated_phrase_id)
    JOIN phrases AS source_phrase
        ON source_phrase.id IN (pt.phrase_id, pt.translated_phrase_id)
        AND source_phrase.language = %s
    JOIN phrases AS target_phrase
        ON target_phrase.id IN (pt.phrase_id, pt.translated_phrase_id)
        AND target_phrase.language = %s
    """

    cursor.execute(
        query,
        (word_id, word_id, source_language, target_language),
    )
    return cursor.fetchall()


def query_phrase_translation_status(cursor, source_language, target_language):
    query = """
    SELECT
        COUNT(*) AS total_phrases,
        SUM(has_translation) AS translated_phrases,
        SUM(NOT has_translation) AS untranslated_phrases
    FROM (
        SELECT
            source.id,
            EXISTS (
                SELECT 1
                FROM phrase_translations AS pt
                JOIN phrases AS target
                    ON target.id = CASE
                        WHEN pt.phrase_id = source.id
                        THEN pt.translated_phrase_id
                        ELSE pt.phrase_id
                    END
                WHERE (
                    pt.phrase_id = source.id
                    OR pt.translated_phrase_id = source.id
                )
                AND target.language = %s
            ) AS has_translation
        FROM phrases AS source
        WHERE source.language = %s
    ) AS translation_status;
    """
    cursor.execute(query, (target_language, source_language))
    return cursor.fetchone()


def fetch_phrase_translation_status(source_language, target_language):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        return query_phrase_translation_status(cursor, source_language, target_language)
    finally:
        cursor.close()
        conn.close()


def query_untranslated_phrases(cursor, source_language, target_language):
    query = """
    SELECT
        source.id,
        source.phrase
    FROM phrases AS source
    WHERE source.language = %s
    AND NOT EXISTS (
        SELECT 1
        FROM phrase_translations AS pt
        JOIN phrases AS target
            ON target.id = CASE
                WHEN pt.phrase_id = source.id
                THEN pt.translated_phrase_id
                ELSE pt.phrase_id
            END
        WHERE (
            pt.phrase_id = source.id
            OR pt.translated_phrase_id = source.id
        )
        AND target.language = %s
    )
    ORDER BY source.phrase;
    """
    cursor.execute(query, (source_language, target_language))
    return cursor.fetchall()


def fetch_untranslated_phrases(source_language, target_language):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        return query_untranslated_phrases(cursor, source_language, target_language)
    finally:
        cursor.close()
        conn.close()


def query_existing_phrase_translations(
    cursor, phrases, source_language, target_language
):
    query = """
        SELECT
            source.id,
            source.phrase,
            target.phrase
        FROM phrases AS source
        JOIN phrase_translations AS pt
            ON source.id IN (pt.phrase_id, pt.translated_phrase_id)
        JOIN phrases AS target
            ON target.id = CASE
                WHEN pt.phrase_id = source.id
                THEN pt.translated_phrase_id
                ELSE pt.phrase_id
            END
        WHERE source.phrase IN (%s)
          AND source.language = %s
          AND target.language = %s
    """

    placeholders = ", ".join(["%s"] * len(phrases))

    query = query.replace("%s", placeholders, 1)

    cursor.execute(
        query,
        (*phrases, source_language, target_language),
    )

    return cursor.fetchall()


def fetch_existing_phrase_translations(phrases, source_language, target_language):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        return query_existing_phrase_translations(
            cursor, phrases, source_language, target_language
        )
    finally:
        cursor.close()
        conn.close()


def query_delete_phrase_translations(cursor, phrase_id, target_language):
    query = """
       DELETE pt
       FROM phrase_translations AS pt
       JOIN phrases AS translated
           ON translated.id = pt.translated_phrase_id
       WHERE pt.phrase_id = %s
       AND translated.language = %s
    """
    cursor.execute(query, (phrase_id, target_language))
    return cursor.rowcount
