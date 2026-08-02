#!/usr/bin/python3
import mysql.connector
from dotenv import load_dotenv
import os


def get_connection():

  load_dotenv()

  return mysql.connector.connect(
      host = os.getenv("MYSQL_HOST"),
      user = os.getenv("MYSQL_USER"),
      password = os.getenv("MYSQL_PASSWORD"),
      database = os.getenv("MYSQL_DATABASE")
)

def fetch_vocabulary():
  conn = get_connection()
  cursor = conn.cursor()

  try:
    return get_vocab_pairs(cursor)
  finally:
    cursor.close()
    conn.close()

def get_vocab_pairs(cursor):
  query = """
   SELECT
     w1.word AS german,
     w2.word AS english
   FROM word_translations AS wt
   JOIN words AS w1 ON wt.word_id = w1.id
   JOIN words AS w2 ON wt.translated_word_id = w2.id
  """
  cursor.execute(query)
  return cursor.fetchall()

def get_words(cursor):
  query = """
    SELECT id, word, language FROM words
  """
  cursor.execute(query)
  return cursor.fetchall()
  cursor.execu
 

