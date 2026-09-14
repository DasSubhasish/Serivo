from unittest.mock import patch
import serivo.main as main
from serivo.database import query_vocab_pairs


@patch("serivo.main.db.fetch_passage_pair")
def test_get_texts_english_passage(mock_fetch):
  mock_fetch.return_value = [
    ("Hello world", "en", "Hallo Welt", "de")
  ]
  result = main.get_texts(1, "en")

  assert result == ("Hello world", "Hallo Welt")
  mock_fetch.assert_called_once_with(1, "en")



def test_query_vocab_pairs():
  class FakeCursor:
     def execute(self, query):
        self.query = query
    
     def fetchall(self):
        return [
           (1, 2, "Haus", "House"),
           (3, 4, "gehen", "go"),
          ]

  cursor = FakeCursor()
  result = query_vocab_pairs(cursor)

  assert  result == [
        (1, 2, "Haus", "House"),
        (3, 4, "gehen", "go"),
     ]

   
def test_random_practice_english_to_german(monkeypatch):
  vocabulary_pairs = [
        (1, 2, "Haus", "House"),
     ]

  displayed =  []

  def fake_english2german(english, german):
    displayed.append((english, german))

  monkeypatch.setattr(
     main,
     "english2german",
     fake_english2german
    )
  
  main.random_practice(
      vocabulary_pairs,
      main.english2german,
      "no",
      wstart=1,
      wstop=1,
      rounds=1
    )

  assert displayed == [
       ("House", "Haus")
    ]
 
 
def test_random_practice_german_to_english(monkeypatch):
  vocabulary_pairs = [
        (1, 2, "Haus", "House"),
     ]

  displayed =  []

  def fake_german2english(german, english):
    displayed.append((german, english))

  monkeypatch.setattr(
     main,
     "german2english",
     fake_german2english
   )

  main.random_practice(
      vocabulary_pairs,
      main.german2english,
      "no",
      wstart=1,
      wstop=1,
      rounds=1
    )

  assert displayed == [
       ("Haus", "House")
    ]

