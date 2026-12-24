import json
from enum import Enum
from pathlib import Path

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from .database import get_connection


class Language(str, Enum):
    ENGLISH = "en"
    GERMAN = "de"


class PhraseEntry(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    phrase: str = Field(min_length=1, max_length=500)
    translations: list[str] = Field(min_length=1)

    @field_validator("translations")
    @classmethod
    def validate_translations(cls, values):
        for value in values:
            if not value:
                raise ValueError("Translations must not be empty.")
        return values


class WordEntry(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    word: str = Field(min_length=1, max_length=100)
    translations: list[str] = Field(min_length=1)
    phrases: list[PhraseEntry] = Field(default_factory=list)

    @field_validator("translations")
    @classmethod
    def validate_translations(cls, values):
        if len(values) != len(set(values)):
            raise ValueError("Duplicate translations are not allowed.")
        for value in values:
            if not value:
                raise ValueError("Translations must not be empty.")

        return values


class VocabularyData(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    topic: str | None = None
    source_language: Language
    target_language: Language
    words: list[WordEntry] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_languages(self):
        if self.source_language == self.target_language:
            raise ValueError("Source and target languages must differ.")

        return self


def load_vocabulary_json(file_path):
    file_path = Path(file_path)

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data


def validate_vocabulary(data):
    return VocabularyData.model_validate(data)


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
    vocabulary = validate_vocabulary(data)

    source_language = vocabulary.source_language.value
    target_language = vocabulary.target_language.value

    conn = get_connection()
    cursor = conn.cursor()

    try:
        for item in vocabulary.words:
            word_id = get_or_create_word(
                cursor,
                item.word,
                source_language,
            )

            for translation in item.translations:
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

            for phrase_entry in item.phrases:
                phrase_id = get_or_create_phrase(
                    cursor,
                    phrase_entry.phrase,
                    source_language,
                )

                for translation in phrase_entry.translations:
                    translated_phrase_id = get_or_create_phrase(
                        cursor,
                        translation,
                        target_language,
                    )

                    create_phrase_translation(
                        cursor,
                        phrase_id,
                        translated_phrase_id,
                    )

                create_word_phrase(cursor, word_id, phrase_id)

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


def get_or_create_phrase(cursor, phrase, language):
    query = """
        SELECT id
        FROM phrases
        WHERE phrase = %s AND language = %s
    """

    cursor.execute(query, (phrase, language))
    result = cursor.fetchone()

    if result:
        return result[0]

    query = """
        INSERT INTO phrases (phrase, language)
        VALUES (%s, %s)
    """

    cursor.execute(query, (phrase, language))

    return cursor.lastrowid


def create_phrase_translation(cursor, phrase_id, translated_phrase_id):
    query = """
        INSERT IGNORE INTO phrase_translations
        (phrase_id, translated_phrase_id)
        VALUES (%s, %s)
    """

    cursor.execute(query, (phrase_id, translated_phrase_id))


def create_word_phrase(cursor, word_id, phrase_id):
    query = """
        INSERT IGNORE INTO word_phrases (word_id, phrase_id)
        VALUES (%s, %s)
    """

    cursor.execute(query, (word_id, phrase_id))


def update_translations(data):
    vocabulary = validate_vocabulary(data)

    source_language = vocabulary.source_language.value
    target_language = vocabulary.target_language.value

    conn = get_connection()
    cursor = conn.cursor()

    updated_words = 0
    skipped_words = 0

    try:
        for item in vocabulary.words:
            cursor.execute(
                """
                SELECT id
                FROM words
                WHERE word = %s AND language = %s
                """,
                (item.word, source_language),
            )

            result = cursor.fetchone()

            if not result:
                skipped_words += 1
                continue

            word_id = result[0]

            for translation in item.translations:
                translated_word_id = get_or_create_word(
                    cursor, translation, target_language
                )

                create_word_translation(cursor, word_id, translated_word_id)

            updated_words += 1

        conn.commit()

        return updated_words, skipped_words

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def update_translations_from_file(file_path):
    data = load_vocabulary_json(file_path)
    return update_translations(data)
