#!/usr/bin/python3
import pandas as pd
from pathlib import Path


def get_datafile():
  project_root = Path(__file__).resolve().parent.parent.parent
  data_dir = project_root/"data"
  file_path = data_dir/"data_xlsx.ods"
  file_path = Path(file_path).resolve()
  return file_path


def load_data(file, sheet):
  df =  pd.read_excel(
       file,
       sheet
   )
  return df
