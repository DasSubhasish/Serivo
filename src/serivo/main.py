import json
import logging
import random
import time

from pydantic import ValidationError

from . import database as db
from . import logger
from .import_vocabulary import (
    import_vocabulary_file,
    update_phrases_from_file,
    update_translations_from_file,
)

# -----------------------------------------------------------------------------
logger.configure_logging()
log = logging.getLogger(__name__)


def main():
    log.info("Serivo started")

    try:
        while True:
            mode = input(
                """
Welcome to Serivo!

[1] Vocabulary Practice
[2] Passage Practice
[3] Database Management
[0] Exit

Choose an option: """
            ).strip()

            if mode == "1":
                practice_vocabulary_mode()

            elif mode == "2":
                practice_passage_mode()

            elif mode == "3":
                database_management_mode()

            elif mode == "0":
                log.info("Serivo exited")
                break

            else:
                print("Invalid choice")

    except RuntimeError as exc:
        log.error(f"Database error: {exc}")
        raise SystemExit(1)


def database_management_mode():
    while True:
        choice = input(
            """
Database Management

[1] Import vocabulary from JSON
[2] Manage translations
[3] Manage phrases
[0] Back to main menu

Choose an option: """
        ).strip()

        if choice == "1":
            import_vocabulary_mode()

        elif choice == "2":
            manage_translation_mode()

        elif choice == "3":
            manage_phrase_mode()

        elif choice == "0":
            return

        else:
            print("Invalid choice")


def manage_translation_mode():
    available_languages = {language[0] for language in db.fetch_available_languages()}

    source_language, target_language = get_direction()

    if source_language is None:
        return

    if (
        source_language not in available_languages
        or target_language not in available_languages
    ):
        print("The selected language pair is not available in the database.")
        return

    total, translated, untranslated = db.fetch_translation_status(
        source_language, target_language
    )

    print(f"\nTranslation Status: {source_language} → {target_language}")
    print(f"Total words: {total}")
    print(f"Words with translations: {translated}")
    print(f"Words without translations: {untranslated}")

    if untranslated == 0:
        print("All words have translations.")
        return

    choice = input(
        "\n[1] View words without translations\n[0] Back\nChoose an option: "
    ).strip()

    if choice == "1":
        words = db.fetch_untranslated_words(source_language, target_language)

        print("\nWords without translations:")
        for word_id, word in words:
            print(f"[{word_id}] {word}")

    elif choice == "0":
        return

    else:
        print("Invalid choice")
        return

    choice = (
        input("\nWould you like to update translations from a JSON file? (y/n): ")
        .strip()
        .casefold()
    )

    if choice in ("y", "yes"):
        file_path = input("Enter JSON file path: ").strip()

        updated, skipped = update_translations_from_file(file_path)

        print(f"Words processed: {updated}")
        print(f"Words skipped (not found): {skipped}")

        # Fetch the updated status here
        total, translated, untranslated = db.fetch_translation_status(
            source_language, target_language
        )

        print("\nUpdated Translation Status:")
        print(f"Total words: {total}")
        print(f"Words with translations: {translated}")
        print(f"Words without translations: {untranslated}")

        if untranslated > 0:
            words = db.fetch_untranslated_words(source_language, target_language)

            print("\nRemaining words without translations:")
            for word_id, word in words:
                print(f"[{word_id}] {word}")
        else:
            print("\nAll words now have translations.")

    elif choice not in ("n", "no"):
        print("Invalid choice")


def manage_phrase_mode():

    source_language, target_language = get_language_pair()

    if source_language is None:
        return

    total, translated, untranslated = db.fetch_phrase_translation_status(
        source_language, target_language
    )

    print(f"\nPhrase Translation Status: {source_language} → {target_language}")
    print(f"Total phrases: {total}")
    print(f"Phrases with translations: {translated}")
    print(f"Phrases without translations: {untranslated}")

    if untranslated > 0:
        choice = input(
            "\n[1] View phrases without translations\n[0] Back\nChoose an option: "
        ).strip()

        if choice == "1":
            phrases = db.fetch_untranslated_phrases(source_language, target_language)

            print("\nPhrases without translations:")
            for phrase_id, phrase in phrases:
                print(f"[{phrase_id}] {phrase}")

        elif choice == "0":
            return

        else:
            print("Invalid choice")
            return

    else:
        print("All phrases have translations.")

    choice = (
        input(
            "\nWould you like to update phrase translations from a JSON file? (y/n): "
        )
        .strip()
        .casefold()
    )

    if choice in ("y", "yes"):
        file_path = input("Enter JSON file path: ").strip()

        processed, new_translations = update_phrases_from_file(
            file_path, source_language, target_language
        )

        print(f"Phrase entries processed: {processed}")
        print(f"New translation relationships added: {new_translations}")

        total, translated, untranslated = db.fetch_phrase_translation_status(
            source_language, target_language
        )

        print("\nUpdated Phrase Translation Status:")
        print(f"Total phrases: {total}")
        print(f"Phrases with translations: {translated}")
        print(f"Phrases without translations: {untranslated}")

        if untranslated > 0:
            phrases = db.fetch_untranslated_phrases(source_language, target_language)

            print("\nRemaining phrases without translations:")
            for phrase_id, phrase in phrases:
                print(f"[{phrase_id}] {phrase}")
        else:
            print("\nAll phrases now have translations.")

    elif choice not in ("n", "no"):
        print("Invalid choice")


def practice_vocabulary_mode():

    # reading from MYSQL database
    source_language, target_language = get_direction()

    if source_language is None:
        return

    vocabulary_pairs = db.fetch_vocabulary(source_language, target_language)
    # ids, vocabs = split_vocabulary_pairs(vocabulary_pairs)

    tot_vocab_pairs = len(vocabulary_pairs)

    print(f"We have {tot_vocab_pairs} vocabulary pairs available for practice")

    while True:
        menu_opt = input(""" Choose to practice:
    [1] All 
    [2] Partly
    [0] Exit
    """)
        try:
            menu_opt = int(menu_opt)
            if menu_opt == 0:
                return
            elif menu_opt == 1:
                wstart = 1
                wstop = tot_vocab_pairs
                rounds, phrase_choice = get_practice_settings()

                random_practice(
                    vocabulary_pairs,
                    english2german if source_language == "en" else german2english,
                    phrase_choice,
                    source_language,
                    target_language,
                    wstart,
                    wstop,
                    rounds,
                )

            elif menu_opt == 2:
                wstart, wstop = map(int, input("Input numbers <start> <end>: ").split())
                while (wstop <= wstart) or (wstop > tot_vocab_pairs):
                    print(f"*Numbers must be between {1} and {tot_vocab_pairs}")
                    wstart, wstop = map(
                        int, input(" Try again <start> <end>: ").split()
                    )
                rounds, phrase_choice = get_practice_settings()

                random_practice(
                    vocabulary_pairs,
                    english2german if source_language == "en" else german2english,
                    phrase_choice,
                    source_language,
                    target_language,
                    wstart,
                    wstop,
                    rounds,
                )

            else:
                continue
        except ValueError:
            print("Invalid choice")


def get_direction():

    while True:
        direction = input(
            """Choose direction:
    [1] English -> German
    [2] German -> English
    [0] Exit
    """
        )

        try:
            direction = int(direction)

            if direction == 0:
                return None, None
            elif direction == 1:
                return "en", "de"
            elif direction == 2:
                return "de", "en"
            else:
                print("Invalid choice")

        except ValueError:
            print("Invalid choice")


def get_practice_settings():

    while True:
        round_choice = input("Choose repetitions (1/2/3/...): ")

        try:
            rounds = int(round_choice)

            if rounds <= 0:
                print("Invalid choice: must be greater than 0")
                continue

            break

        except ValueError:
            print("Invalid choice: must be an integer")

    while True:
        phrase_choice = input(
            "What would you like to see Phrases also? y/n: "
        ).casefold()

        if phrase_choice in ["yes", "y", "no", "n"]:
            return rounds, phrase_choice

        print("Invalid choice: must be yes/no/y/n")


def random_practice(
    vocabulary_pairs,
    display_function,
    phrase_choice,
    source_language,
    target_language,
    wstart=1,
    wstop=1,
    rounds=5,
):

    indices = list(range(wstart - 1, wstop))

    ids, vocabs = split_vocabulary_pairs(vocabulary_pairs)

    if phrase_choice == "y" or phrase_choice == "yes":
        for _ in range(rounds):
            random.shuffle(indices)

            # reading from pandas dataframe (for .ods file)
            # for index in indices:
            #  row = vocab.iloc[index]
            #  ger = row["German"]
            #  eng = row["English"]
            #  if eng2ger is True:
            #    english2german(eng, ger)
            #  else:
            #    german2english(ger, eng)

            # reading from list of tuples (for mysql)
            for index in indices:
                source_word, target_word = vocabs[index]
                display_function(source_word, target_word)
                phrases = db.fetch_word_phrases(
                    ids[index][0], source_language, target_language
                )
                for phrase_def_lang, phrase_other_lang in phrases:
                    print(f" {phrase_def_lang} - {phrase_other_lang}")

    else:
        for _ in range(rounds):
            random.shuffle(indices)

            # reading from pandas dataframe (for .ods file)
            # for index in indices:
            #  row = vocab.iloc[index]
            #  ger = row["German"]
            #  eng = row["English"]
            #  if eng2ger is True:
            #    english2german(eng, ger)
            #  else:
            #    german2english(ger, eng)

            # reading from list of tuples (for mysql)
            for index in indices:
                source_word, target_word = vocabs[index]
                display_function(source_word, target_word)


def english2german(english, german):
    # print('English {}'.format(english), end='')
    print(f"E {english}", end="")
    input(" ")
    # print('German  {}'.format(german), end='\n')
    print(f"G {german}", end="\n")
    time.sleep(2)
    print()


def german2english(german, english):
    # print('German  {}'.format(german), end='')
    print(f"G {german}", end="")
    input(" ")
    # print('English {}'.format(english), end='\n')
    print(f"E {english}", end="\n")
    time.sleep(2)
    print()


def practice_passage_mode():

    while True:
        direction = input(
            """Choose direction:
     [1] English -> German
     [2] German -> English
     [0] Exit
     """
        )
        try:
            direction = int(direction)
            if direction == 0:
                return
            get_passage(direction)
        except ValueError:
            print("Invalid choice")


def get_passage(direction):
    if direction == 1:
        lang = "en"
        other_language = "de"
        titles = db.fetch_passage_titles(lang)
        display_function = english2german
    elif direction == 2:
        lang = "de"
        other_language = "en"
        titles = db.fetch_passage_titles(lang)
        display_function = german2english
    else:
        print("Invalid choice")
        return
    while True:
        show_titles(titles)
        try:
            passage_id = int(input("\nChoose passage number: "))
            if passage_id == 0:
                return
            texts = get_texts(passage_id, lang)
            if not texts:
                continue
            text1, text2 = texts
            display_function(text1, text2)
            while True:
                display_choice = get_passage_display_choice()
                try:
                    display_choice = int(display_choice)
                    if display_choice == 1 or display_choice == 2:
                        passage_vocabulary_language = "en"
                        if passage_vocabulary_language != lang:
                            passage_pairs_relation = db.fetch_passage_pair_id(
                                passage_id, lang
                            )
                            pid1, lang1, pid2, _ = passage_pairs_relation[0]
                            if pid1 == passage_id and lang1 == lang:
                                pid_in_default_lang = pid2
                            else:
                                pid_in_default_lang = pid1

                            vocabulary = db.fetch_passage_vocabulary(
                                pid_in_default_lang, passage_vocabulary_language
                            )
                            print("\n Important vocabulary: ")
                            for word_id, default_lang, other_lang in vocabulary:
                                print(f" {other_lang} - {default_lang}")

                                if display_choice == 2:
                                    phrases = db.fetch_word_phrases(
                                        word_id, lang, other_language
                                    )
                                    for phrase_def_lang, phrase_other_lang in phrases:
                                        print(
                                            f" {phrase_def_lang} - {phrase_other_lang}"
                                        )

                        else:
                            pid_in_default_lang = passage_id
                            vocabulary = db.fetch_passage_vocabulary(
                                pid_in_default_lang, passage_vocabulary_language
                            )
                            print("\n Important vocabulary: ")
                            for word_id, default_lang, other_lang in vocabulary:
                                print(f" {default_lang} - {other_lang}")

                                if display_choice == 2:
                                    phrases = db.fetch_word_phrases(
                                        word_id, lang, other_language
                                    )
                                    for phrase_def_lang, phrase_other_lang in phrases:
                                        print(
                                            f" {phrase_def_lang} - {phrase_other_lang}"
                                        )

                        print()
                        break
                    elif display_choice == 0:
                        print()
                        break
                except ValueError:
                    print("Invalid choice")

        except ValueError:
            print("Invalid choice")


def get_passage_display_choice():
    return input(
        """What would you like to see?
          [1] Important vocabulary
          [2] Important vocabulary + phrases
          [0] Back
          """
    )


def get_texts(passage_id, lang):
    rows_matched = db.fetch_passage_pair(passage_id, lang)
    if not rows_matched:
        print("Passage not found")
        return None
    text1, lang1, text2, lang2 = rows_matched[0]
    if lang1 == lang:
        return text1, text2
    elif lang2 == lang:
        return text2, text1
    return None


def show_titles(titles):
    print("\nAvailable passages:")
    for passage_id, title in titles:
        print(f"{passage_id} - {title}")
    print("0 - Exit this mode")


def split_vocabulary_pairs(vocabulary_pairs):
    ids = [item[:2] for item in vocabulary_pairs]
    vocabs = [item[2:] for item in vocabulary_pairs]

    return ids, vocabs


def import_vocabulary_mode():
    while True:
        file_path = input("Enter the JSON file path (or 0 to cancel): ")

        if file_path == "0":
            print("Import cancelled.")
            return

        try:
            import_vocabulary_file(file_path)

        except FileNotFoundError:
            print(f"File not found: {file_path}")

        except json.JSONDecodeError as exc:
            print(f"Invalid JSON file: {exc}")

        except ValidationError as exc:
            print(f"Invalid vocabulary data:\n{exc}")

        else:
            print("Vocabulary imported successfully!")
            return


def get_language_pair():
    while True:
        source_language = input("Enter source language code: ").strip().casefold()
        target_language = input("Enter target language code: ").strip().casefold()

        if not source_language or not target_language:
            print("Language codes cannot be empty.")
            continue

        if source_language == target_language:
            print("Source and target languages must differ.")
            continue

        return source_language, target_language


if __name__ == "__main__":
    main()
