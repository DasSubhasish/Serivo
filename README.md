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

### Python connection

The Python application connects to the local MySQL server through `database.py`.

The database credentials are stored in the local .env file and must not be
committed to the repository. See .env.example.
