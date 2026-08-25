#!/usr/bin/python3
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

def get_connection():

  return mysql.connector.connect(
      host = os.getenv("MYSQL_HOST"),
      user = os.getenv("MYSQL_USER"),
      password = os.getenv("MYSQL_PASSWORD"),
      database = os.getenv("MYSQL_DATABASE")
)

def fetch_passage_vocabulary(passage_id, language):
  conn = get_connection()
  cursor = conn.cursor()
  
  try:
    return query_passage_vocabulary(cursor, passage_id, language)
  finally:
    cursor.close()
    conn.close()

def query_passage_vocabulary(cursor, pid, lang):
   """ 
       pid: passage id
      lang: language in which the words stored in the database corresponding to that passage
   """
       
   query = """
     SELECT w1.word, w2.word
     FROM passage_vocabulary AS pv
     JOIN words AS w1 ON pv.word_id = w1.id
     JOIN word_translations AS wt ON (w1.id = wt.word_id
        OR w1.id = wt.translated_word_id)
     JOIN words AS w2 ON (w2.id = wt.translated_word_id
     OR w2.id = wt.word_id)
     AND w2.id != w1.id
     WHERE pv.passage_id = %s
     AND w1.language = %s
   """
   cursor.execute(query, (pid,lang))
   return cursor.fetchall()



def fetch_passage_titles(lang):
  conn = get_connection()
  cursor = conn.cursor()

  try:
    return query_passage_titles(cursor,lang)
  finally:
    cursor.close()
    conn.close()


def fetch_passage_pair(passage_id, language):
  conn = get_connection()
  cursor = conn.cursor()

  try:
    return query_passage_pairs(cursor, passage_id, language)
  finally:
    cursor.close()
    conn.close()


def query_passage_pairs(cursor, pid, lang):

  query = """
   SELECT
   p1.text,
   p1.language,
   p2.text,
   p2.language
   FROM passage_translations AS pt
   JOIN passages AS p1 ON pt.passage_id = p1.id
   JOIN passages AS p2 ON pt.translated_passage_id = p2.id
   WHERE (p2.id = %s AND p2.language = %s)
   OR (p1.id = %s AND p1.language = %s)
  """

  cursor.execute(query, (pid,lang,pid,lang))
  return cursor.fetchall()

def query_passage_titles(cursor, lang):
   query = """
     SELECT id, title FROM  passages WHERE language=%s
   """
   cursor.execute(query, (lang,))
   return cursor.fetchall()


def fetch_passage_pair_id(passage_id, language):
  conn = get_connection()
  cursor = conn.cursor()

  try:
    return query_passage_pairs_id(cursor, passage_id, language)
  finally:
    cursor.close()
    conn.close()


def query_passage_pairs_id(cursor, pid, lang):

  query = """
   SELECT
   p1.id,
   p1.language,
   p2.id,
   p2.language
   FROM passage_translations AS pt
   JOIN passages AS p1 ON pt.passage_id = p1.id
   JOIN passages AS p2 ON pt.translated_passage_id = p2.id
   WHERE (p2.id = %s AND p2.language = %s)
   OR (p1.id = %s AND p1.language = %s)
  """

  cursor.execute(query, (pid,lang,pid,lang))
  return cursor.fetchall()


def fetch_vocabulary():
  conn = get_connection()
  cursor = conn.cursor()

  try:
    return query_vocab_pairs(cursor)
  finally:
    cursor.close()
    conn.close()

def query_vocab_pairs(cursor):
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

def query_words(cursor):
  query = """
    SELECT id, word, language FROM words
  """
  cursor.execute(query)
  return cursor.fetchall()
  
 

