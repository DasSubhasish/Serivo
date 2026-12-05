from unittest.mock import patch

from serivo import main
from serivo.database import query_vocab_pairs


@patch("serivo.main.db.fetch_passage_pair")
def test_get_texts_english_passage(mock_fetch):
    mock_fetch.return_value = [("Hello world", "en", "Hallo Welt", "de")]
    result = main.get_texts(1, "en")

    assert result == ("Hello world", "Hallo Welt")
    mock_fetch.assert_called_once_with(1, "en")


def test_query_vocab_pairs():
    class FakeCursor:
        def execute(self, query, params):
            self.query = query
            self.params = params

        def fetchall(self):
            return [
                (1, 2, "Haus", "House"),
                (3, 4, "gehen", "go"),
            ]

    cursor = FakeCursor()
    result = query_vocab_pairs(cursor, "de", "en")

    assert result == [
        (1, 2, "Haus", "House"),
        (3, 4, "gehen", "go"),
    ]

    assert cursor.params == ("de", "en")


def test_random_practice_english_to_german(monkeypatch):
    vocabulary_pairs = [
        (2, 1, "House", "Haus"),
    ]

    displayed = []

    def fake_english2german(english, german):
        displayed.append((english, german))

    monkeypatch.setattr(main, "english2german", fake_english2german)

    main.random_practice(
        vocabulary_pairs,
        main.english2german,
        "no",
        "en",
        "de",
        wstart=1,
        wstop=1,
        rounds=1,
    )

    assert displayed == [("House", "Haus")]


def test_random_practice_german_to_english(monkeypatch):
    vocabulary_pairs = [
        (1, 2, "Haus", "House"),
    ]

    displayed = []

    def fake_german2english(german, english):
        displayed.append((german, english))

    monkeypatch.setattr(main, "german2english", fake_german2english)

    main.random_practice(
        vocabulary_pairs,
        main.german2english,
        "no",
        "de",
        "en",
        wstart=1,
        wstop=1,
        rounds=1,
    )

    assert displayed == [("Haus", "House")]


@patch("serivo.main.db.fetch_passage_vocabulary")
@patch("serivo.main.db.fetch_passage_pair")
@patch("serivo.main.db.fetch_passage_titles")
# @patch("builtins.input", return_value="1")
@patch("builtins.input", side_effect=["1", "1", "0"])
def test_get_passage_english(
    mock_input, mock_fetch_pt, mock_fetch_pp, mock_fetch_pv, monkeypatch
):

    mock_fetch_pt.return_value = [(1, "Title 1 in English")]

    mock_fetch_pp.return_value = [
        (
            "I am writing Hello world passage",
            "en",
            "Ich schreibe den Hallo Welt Text",
            "de",
        )
    ]

    mock_fetch_pv.return_value = [(2, "doctor", "der Arzt")]

    passage_displayed = []

    def fake_english2german(eng, ger):
        passage_displayed.append((eng, ger))

    monkeypatch.setattr(main, "english2german", fake_english2german)

    main.get_passage(1)

    assert passage_displayed == [
        ("I am writing Hello world passage", "Ich schreibe den Hallo Welt Text")
    ]

    #  mock_fetch_pt.assert_called_once_with('en')
    mock_fetch_pp.assert_called_once_with(1, "en")
    mock_fetch_pv.assert_called_once_with(1, "en")


@patch("serivo.main.db.fetch_passage_pair_id")
@patch("serivo.main.db.fetch_passage_vocabulary")
@patch("serivo.main.db.fetch_passage_pair")
@patch("serivo.main.db.fetch_passage_titles")
@patch("builtins.input", side_effect=["2", "1", "0"])
def test_get_passage_german(
    #     mock_fetch_pt,
    mock_input,
    mock_fetch_pt,
    mock_fetch_pp,
    mock_fetch_pv,
    mock_fetch_pid,
    monkeypatch,
):

    mock_fetch_pt.return_value = [(1, "Title 1 in German")]

    mock_fetch_pp.return_value = [
        (
            "Ich schreibe den Hallo Welt Text",
            "de",
            "I am writing Hello world passage",
            "en",
        )
    ]

    mock_fetch_pv.return_value = [(2, "der Arzt", "doctor")]

    mock_fetch_pid.return_value = [(2, "de", 3, "en")]
    passage_displayed = []

    def fake_german2english(ger, eng):
        passage_displayed.append((ger, eng))

    monkeypatch.setattr(main, "german2english", fake_german2english)

    main.get_passage(2)

    assert passage_displayed == [
        ("Ich schreibe den Hallo Welt Text", "I am writing Hello world passage")
    ]

    #  mock_fetch_pt.assert_called_once_with('en')
    mock_fetch_pp.assert_called_once_with(2, "de")
    mock_fetch_pv.assert_called_once_with(3, "en")


@patch("builtins.input", side_effect=["1"])
def test_get_direction_english_to_german(mock_input):
    assert main.get_direction() == ("en", "de")


@patch("builtins.input", side_effect=["2"])
def test_get_direction_german_to_english(mock_input):
    assert main.get_direction() == ("de", "en")


@patch("builtins.input", side_effect=["0"])
def test_get_direction_exit(mock_input):
    assert main.get_direction() == (None, None)


@patch("builtins.input", side_effect=["invalid", "1"])
def test_get_direction_invalid_input(mock_input):
    assert main.get_direction() == ("en", "de")
