from . import data_loader as dl
from . import database as db
import pandas as pd
import random
import time


#-----------------------------------------------------------------------------

def main():

  #------------------------------------------
  while True:
  
      mode = input(
  '''Choose mode:
  
  [1] Vocabulary only
  [2] Vocabulary + passage
  [0] Exit
  
  '''
  )
  
      if mode == '1':
          practice_vocabulary_mode()
  
      elif mode == '2':
          practice_passage_mode()
  
      elif mode == '0':
          break
  
      else:
          print("Invalid choice")
  
  

def practice_vocabulary_mode():
   
  #reading from .ods file
  #file = dl.get_datafile()
  #vocab = dl.load_data(file, "Vocab_rand")

  #reading from MYSQL database
  vocab = db.fetch_vocabulary()

  tot_words = len(vocab)

  print('We have a total of {} words for practice'.format(tot_words))

  while True:
    menu_opt = input(''' Choose to practice:
  [1] all 
  [2] partly
  '''
  )
    if menu_opt == '1':
      wstart = 1
      wstop = tot_words
    elif menu_opt == '2':
      wstart, wstop = map(int, input("Input numbers <start> <end>: ").split())
      while ((wstop <= wstart) or (wstop > tot_words)):
        print('*Numbers must be between {} and {}'.format(1,tot_words))
        wstart, wstop = map(int, input(" Try again <start> <end>: ").split())
    else:
      continue
  
    direction = input(
  '''Choose direction:
  [1] English -> German
  [2] German -> English
  '''
  )
  
    if direction == '1':
        eng2ger = True
    elif direction == '2':
        eng2ger = False
    else:
        print("Invalid option")
        continue
   
    round_choice = input(
    '''Choose repetitions (5/10 or so on): ''')
    
    rounds = int(round_choice)

    random_practice(vocab, wstart,wstop, eng2ger, rounds)
   

def random_practice(vocab, wstart=1, wstop=1, eng2ger=True, rounds=5):

    indices = list(range(wstart-1,wstop))
    for _ in range(rounds):
      random.shuffle(indices)

      #reading from pandas dataframe (for .ods file)
      #for index in indices:
      #  row = vocab.iloc[index]
      #  ger = row["German"]
      #  eng = row["English"]
      #  if eng2ger is True:
      #    english2german(eng, ger)
      #  else:
      #    german2english(ger, eng)
   
      #reading from list of tuples (for mysql)
      for index in indices:
        eng, ger = vocab[index]
        if eng2ger is True:
          english2german(eng, ger)
        else:
          german2english(ger, eng)
 

def english2german(english, german):
   #print('English {}'.format(english), end='')
   print('E {}'.format(english), end='')
   input(" ")
   #print('German  {}'.format(german), end='\n')
   print('G {}'.format(german), end='\n')
   time.sleep(2)
   print()
 

def german2english(german, english):
   #print('German  {}'.format(german), end='')
   print('G {}'.format(german), end='')
   input(" ")
   #print('English {}'.format(english), end='\n')
   print('E {}'.format(english), end='\n')
   time.sleep(2)
   print()
 

def practice_passage_mode():
   file = dl.get_datafile()
   passages = dl.load_data(file, "Passages")

   show_passages(passages)

   while True:
     try:
       passage_id = int(input("\nChoose passage number: "))
       if passage_id == 0:
         return

       selected_passages = passages[
          passages["PassageID"] == passage_id
       ]

       if selected_passages.empty:
         print("Passage not found")
         continue

       passage_title = selected_passages["Title"].iloc[0]
       passage_text_de = selected_passages["GermanText"].iloc[0]
       passage_text_en = selected_passages["EnglishText"].iloc[0]

     except ValueError:
       print("Invalid passage number")
       continue
     
     while True:
       direction = input(
       """Choose direction:
       [1] English -> German
       [2] German -> English
       """
       )
       try:
         direction = int(direction)
         if direction == 1:
           english2german(passage_text_en, passage_text_de)
         elif direction == 2:
           german2english(passage_text_de, passage_text_en)
         else:
           print("Invalid choice")
           continue
         break
       except ValueError:
         print("Invalid choice")
         continue

     print("-----------------")
     show_passages(passages)

def show_passages(passages):
    print("\nAvailable passages:")
    for _, row in passages.iterrows():
        print(f"{row['PassageID']} - {row['Title']}")
    print("0 - Exit this mode")

if __name__ == "__main__":
  main()
