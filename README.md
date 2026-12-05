# Serivo

Serivo is a Python application designed to help users learn German vocabulary, phrases, and passages using a MySQL database.

## Features

- Store German and English vocabulary.
- Manage word translations.
- Store phrases and text passages.
- Import vocabulary from JSON files.
- Validate imported vocabulary data.
- Prevent duplicate words and translations.
- Use database transactions to protect data integrity.

## Technologies

- Python
- MySQL 8.4
- Docker and Docker Compose
- MySQL Connector/Python
- python-dotenv
- pytest
- Ruff
- uv

## Requirements

Before installing Serivo, make sure you have:

- Python
- Docker
- Docker Compose
- [uv](https://docs.astral.sh/uv/)

## Installation

Clone the repository:

```bash
git clone https://github.com/DasSubhasish/Serivo.git
cd Serivo
```

Install the Python dependencies:

For normal usage:

```bash
uv sync
```

For development and testing:

```bash
uv sync --extra dev
```

Both commands create a virtual environment (if one doesn't already exist) and install the required dependencies. The development option additionally installs pytest and Ruff.


## Configuration

Create your local environment file:

```bash
cp .env.example .env
```

Edit `.env` and configure your MySQL credentials:

```env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=serivo
```

Replace `your_mysql_password` with your own MySQL root password.

The `.env` file is used by both the Python application and Docker Compose.

**Never commit your `.env` file or expose your database credentials.**

## Database Setup

Serivo uses MySQL 8.4 running in Docker.

### 1. Start MySQL

Create a Docker volume for persistent database storage:

```bash
docker volume create serivo-data
```

Start the MySQL container:

```bash
docker compose up -d
```

Docker Compose creates the MySQL container using the configuration in `compose.yaml`.


### 2. Create the database and tables

**Note: First-time setup only.**

Follow the database creation and schema instructions
once. On subsequent runs, you only need to start the MySQL container using
```
docker compose up -d
```
Do not execute the schema or sample data scripts again.

The database is accessible locally on port `3306`.

First, copy the SQL files into the running container:

```bash
docker cp database/schema.sql serivo-db:/tmp/schema.sql
docker cp database/sample_data.sql serivo-db:/tmp/sample_data.sql
```

Now connect to MySQL:

```bash
docker exec -it serivo-db mysql --default-character-set=utf8mb4 -u root -p
```

Enter your MySQL root password.

Create the database and execute the schema:

```sql
CREATE DATABASE IF NOT EXISTS serivo;
USE serivo;

SOURCE /tmp/schema.sql;
```

Optionally, load the sample data:

```sql
SOURCE /tmp/sample_data.sql;
```

You can now exit MySQL:

```sql
exit
```

The database is ready for Serivo.

**Notes:**
- Sample data is optional. It provides example vocabulary, phrases, translations, and word-to-phrase relationships.
- These instructions are intended for a fresh database. If you already have Serivo tables in your database, do not execute `schema.sql` again, as it may cause errors.

### Updating an Existing Database

If you already created the Serivo database before the collation update, run the following SQL commands to update the existing tables:

```sql
ALTER TABLE words
MODIFY word VARCHAR(100)
CHARACTER SET utf8mb4
COLLATE utf8mb4_0900_as_ci NOT NULL;

ALTER TABLE phrases
MODIFY phrase VARCHAR(500)
CHARACTER SET utf8mb4
COLLATE utf8mb4_0900_as_ci NOT NULL;
```

These changes make word and phrase comparisons case-insensitive but accent-sensitive. For example, `Haus` and `haus` are treated as equal, while `schon` and `schön` are treated as different.

## Running Serivo

Make sure the MySQL container is running:

```bash
docker compose up -d
```

Start the application:

```bash
uv run serivo
```

Alternatively, activate the virtual environment and run the command directly:

```bash
source .venv/bin/activate
serivo
```


## JSON Vocabulary Import

Serivo supports importing vocabulary from JSON files.

### JSON format
The JSON file must contain:

  - source_language: Language code of the original words.
  - target_language: Language code of the translations.
  - words: A list of words, each containing a word and a list of translations.
  - topic (optional): A topic describing the vocabulary.

Example:

```json
{
  "topic": "Travel",
  "source_language": "de",
  "target_language": "en",
  "words": [
    {
      "word": "der Bahnhof",
      "translations": ["train station"]
    },
    {
      "word": "reisen",
      "translations": ["to travel"]
    }
  ]
}
```

The `topic` field is optional.

Each word must have at least one translation.

Serivo validates the JSON data and imports the vocabulary and its
translations into MySQL.

Save your JSON file locally and start Serivo.

At startup, the application asks whether you want to import vocabulary
from a JSON file.

- Choose `1` to import vocabulary.
- Choose `0` to skip importing and continue to the learning menu.

If you choose `1`, enter the path to your JSON file when prompted.

## Database Structure

Serivo currently uses eight tables:

- `words`
- `word_translations`
- `passages`
- `passage_translations`
- `passage_vocabulary`
- `phrases`
- `phrase_translations`
- `word_phrases`

The database schema is available in:

`database/schema.sql`

Sample database data is available in:

`database/sample_data.sql`

## Development and Testing

Run the automated tests:

```bash
uv run pytest -v
```

Run Ruff checks:

```bash
uv run ruff check .
```

Check code formatting:

```bash
uv run ruff format --check .
```
