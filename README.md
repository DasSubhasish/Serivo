SERIVO
#---------
This program helps users learn German vocabulary.
#=======================================================

## Configuration

1. Copy the example environment file:

```bash
cp .env.example .env

2. Edit .env and add your MySQL credentials

## Database

Serivo currently uses MySQL for vocabulary and passage data.

### Requirements

- MySQL 8.4
- Docker
- Python dependencies from `pyproject.toml`

### MySQL

The development database runs in a Docker container.

Database name:
serivo

The MySQL server is exposed locally on port 3306.

The database must contain the tables required by Serivo, including:

- words
- word_translations
- passages
- passage_translations
- passage_vocabulary
- phrases
- phrase_translations
- word_phrases

## Database Data Conventions

When adding data manually to the database, follow these conventions.

### Word translations

In `word_translations`:

- `word_id` = word in any language other than English
- `translated_word_id` = English word

Always insert word translations in **other language -> English** direction.

In phrase_translations:

phrase_id = phrase in any language other than English
translated_phrase_id = English phrase

Always insert phrase translations in **other language -> English** direction.

In passage_translations:

passage_id = passage in language other than English
translated_passage_id = English passage

Always insert passage translations in **other -> English** direction.

In passage_vocabulary:

passage_id = the passage being studied
word_id = a vocabulary word in the same language as the passage

Therefore:

For a German passage, insert German vocabulary.
For an English passage, insert English vocabulary.


### Python connection

The Python application connects to the local MySQL server through `database.py`.

The database credentials are stored in the local .env file and must not be
committed to the repository. See .env.example.
