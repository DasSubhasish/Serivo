import json
from pathlib import Path

from .database import get_connection


def load_vocabulary_json(file_path):
    file_path = Path(file_path)

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data


def validate_vocabulary(data):
    required_fields = {
        "source_language",
        "target_language",
        "words",
    }

    if not isinstance(data, dict):
        raise TypeError("JSON must contain an object.")

    if not required_fields.issubset(data):
        raise ValueError("JSON is missing required fields.")

    if not isinstance(data["words"], list):
        raise TypeError("'words' must be a list.")

    if not data["words"]:
        raise ValueError("'words' must not be empty.")

    for item in data["words"]:
        if not isinstance(item, dict):
            raise TypeError("Each word must be an object.")

        if not isinstance(item.get("word"), str):
            raise TypeError("Each word's 'word' field must be a string.")

        if not item["word"].strip():
            raise ValueError("Each word must have a non-empty 'word' value.")

        if not isinstance(item.get("translations"), list):
            raise TypeError("'translations' must be a list.")

        if not item["translations"]:
            raise ValueError("Each word must have at least one translation.")

        for translation in item["translations"]:
            if not isinstance(translation, str):
                raise TypeError("Each translation must be a string.")

            if not translation.strip():
                raise ValueError("Translations must not be empty.")

    return True


def get_or_create_word(cursor, word, language):
    query = """
        SELECT id
        FROM words
        WHERE word = %s AND language = %s
    """

    cursor.execute(query, (word, language))
    result = cursor.fetchone()

    if result:
        return result[0]

    query = """
        INSERT INTO words (word, language)
        VALUES (%s, %s)
    """

    cursor.execute(query, (word, language))

    return cursor.lastrowid


def create_word_translation(cursor, word_id, translated_word_id):
    query = """
        INSERT IGNORE INTO word_translations
        (word_id, translated_word_id)
        VALUES (%s, %s)
    """

    cursor.execute(query, (word_id, translated_word_id))


def import_vocabulary(data):
    validate_vocabulary(data)

    source_language = data["source_language"]
    target_language = data["target_language"]

    conn = get_connection()
    cursor = conn.cursor()

    try:
        for item in data["words"]:
            word_id = get_or_create_word(
                cursor,
                item["word"],
                source_language,
            )

            for translation in item["translations"]:
                translated_word_id = get_or_create_word(
                    cursor,
                    translation,
                    target_language,
                )

                create_word_translation(
                    cursor,
                    word_id,
                    translated_word_id,
                )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def import_vocabulary_file(file_path):
    data = load_vocabulary_json(file_path)
    import_vocabulary(data)
