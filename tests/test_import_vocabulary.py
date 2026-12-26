from unittest.mock import patch

import pytest
from pydantic import ValidationError

from serivo.import_vocabulary import (
    VocabularyData,
    import_vocabulary,
    update_phrases,
    validate_vocabulary,
)


@pytest.fixture
def valid_data():
    return {
        "source_language": "de",
        "target_language": "en",
        "words": [
            {
                "word": "das Haus",
                "translations": ["house"],
                "phrases": [
                    {
                        "phrase": "zu Hause",
                        "translations": ["at home"],
                    }
                ],
            }
        ],
    }


def test_validate_vocabulary_success(valid_data):
    result = validate_vocabulary(valid_data)
    assert isinstance(result, VocabularyData)


def test_validate_vocabulary_missing_fields():
    data = {
        "source_language": "de",
        "words": [],
    }

    with pytest.raises(ValidationError):
        validate_vocabulary(data)


def test_validate_vocabulary_empty_words():
    data = {
        "source_language": "de",
        "target_language": "en",
        "words": [],
    }

    with pytest.raises(ValidationError):
        validate_vocabulary(data)


def test_validate_vocabulary_empty_translation(valid_data):
    valid_data["words"][0]["translations"] = [""]

    with pytest.raises(ValidationError):
        validate_vocabulary(valid_data)


def test_validate_vocabulary_invalid_language(valid_data):
    valid_data["source_language"] = "fr"

    with pytest.raises(ValidationError):
        validate_vocabulary(valid_data)


def test_validate_vocabulary_same_languages(valid_data):
    valid_data["target_language"] = "de"

    with pytest.raises(ValidationError):
        validate_vocabulary(valid_data)


def test_import_vocabulary_commits_transaction(valid_data):
    class FakeCursor:
        def __init__(self):
            self.lastrowid = 0
            self.executed_queries = []

        def execute(self, query, params):
            self.executed_queries.append((query, params))

            if "INSERT INTO words" in query or "INSERT INTO phrases" in query:
                self.lastrowid += 1

        def fetchone(self):
            return None

        def close(self):
            pass

    class FakeConnection:
        def __init__(self):
            self.fake_cursor = FakeCursor()
            self.committed = False
            self.rolled_back = False
            self.closed = False

        def cursor(self):
            return self.fake_cursor

        def commit(self):
            self.committed = True

        def rollback(self):
            self.rolled_back = True

        def close(self):
            self.closed = True

    fake_connection = FakeConnection()

    with patch(
        "serivo.import_vocabulary.get_connection",
        return_value=fake_connection,
    ):
        import_vocabulary(valid_data)

    assert fake_connection.committed is True
    assert fake_connection.rolled_back is False
    assert fake_connection.closed is True

    assert len(fake_connection.fake_cursor.executed_queries) == 11


def test_import_vocabulary_without_phrases(valid_data):
    valid_data["words"][0].pop("phrases")

    vocabulary = validate_vocabulary(valid_data)

    assert vocabulary.words[0].phrases == []


class FakeCursor:
    def __init__(self):
        self.lastrowid = 0
        self.rowcount = 0
        self.executed_queries = []
        self.current_query = None
        self.current_params = None

    def execute(self, query, params):
        self.current_query = query
        self.current_params = params
        self.executed_queries.append((query, params))
        self.rowcount = 0

        if "DELETE FROM phrase_translations" in query:
            self.rowcount = 1

        elif "INSERT INTO phrases" in query:
            self.lastrowid += 1

        elif "INSERT IGNORE INTO phrase_translations" in query:
            self.rowcount = 1

    def fetchone(self):
        if "SELECT id" in self.current_query and self.current_params == (
            "Wie geht es dir?",
            "de",
        ):
            return (51,)

        return None

    def close(self):
        pass


class FakeConnection:
    def __init__(self):
        self.fake_cursor = FakeCursor()
        self.committed = False
        self.rolled_back = False
        self.closed = False

    def cursor(self):
        return self.fake_cursor

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def close(self):
        self.closed = True


def test_update_phrases_replace():
    data = {
        "phrases": [
            {
                "phrase": "Wie geht es dir?",
                "translations": ["How are things?"],
            }
        ]
    }

    fake_connection = FakeConnection()

    with (
        patch(
            "serivo.import_vocabulary.db.fetch_existing_phrase_translations",
            return_value=[(51, "Wie geht es dir?", "How are you doing?")],
        ),
        patch("builtins.input", side_effect=["2", "y"]),
        patch(
            "serivo.import_vocabulary.get_connection",
            return_value=fake_connection,
        ),
    ):
        result = update_phrases(data, "de", "en")

        assert result == (1, 1)

        assert fake_connection.committed is True
        assert fake_connection.rolled_back is False
        assert fake_connection.closed is True

        executed_queries = fake_connection.fake_cursor.executed_queries

        assert any("DELETE pt" in query for query, params in executed_queries)

        assert any(
            "INSERT IGNORE INTO phrase_translations" in query
            for query, params in executed_queries
        )


def test_update_phrases_replace_rolls_back():
    data = {
        "phrases": [
            {
                "phrase": "Wie geht es dir?",
                "translations": ["How are things?"],
            }
        ]
    }

    class FailingFakeCursor(FakeCursor):
        def execute(self, query, params):
            if "INSERT IGNORE INTO phrase_translations" in query:
                raise RuntimeError("Simulated database error")

            super().execute(query, params)

    class FailingFakeConnection(FakeConnection):
        def __init__(self):
            self.fake_cursor = FailingFakeCursor()
            self.committed = False
            self.rolled_back = False
            self.closed = False

    fake_connection = FailingFakeConnection()

    with (
        patch(
            "serivo.import_vocabulary.db.fetch_existing_phrase_translations",
            return_value=[(51, "Wie geht es dir?", "How are you doing?")],
        ),
        patch("builtins.input", side_effect=["2", "y"]),
        patch(
            "serivo.import_vocabulary.get_connection",
            return_value=fake_connection,
        ),
        pytest.raises(RuntimeError, match="Simulated database error"),
    ):
        update_phrases(data, "de", "en")

    assert fake_connection.committed is False
    assert fake_connection.rolled_back is True
    assert fake_connection.closed is True
