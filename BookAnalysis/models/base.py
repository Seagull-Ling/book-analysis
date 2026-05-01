#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import pandas as pd
import numpy as np
from datetime import datetime


def convert_numpy_types(obj):
    if isinstance(obj, dict):
        return {k: convert_numpy_types(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_types(item) for item in obj]
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif pd.isna(obj):
        return None
    return obj


class BaseModel:
    _filename = None
    _columns = []
    
    def __init__(self):
        self._data_file = self._get_data_file()
        self._ensure_file_exists()
    
    def _get_data_file(self):
        return os.path.join(
            os.path.abspath(os.path.dirname(os.path.dirname(__file__))),
            'data',
            self._filename
        )
    
    def _ensure_file_exists(self):
        if not os.path.exists(self._data_file):
            df = pd.DataFrame(columns=self._columns)
            df.to_csv(self._data_file, index=False)
    
    def _read_df(self):
        return pd.read_csv(self._data_file).drop_duplicates()
    
    def _write_df(self, df):
        df.to_csv(self._data_file, index=False)
    
    def get_all(self):
        df = self._read_df()
        return convert_numpy_types(df.to_dict('records'))
    
    def get_by_id(self, record_id, id_column='id'):
        df = self._read_df()
        result = df[df[id_column] == record_id]
        if len(result) > 0:
            return convert_numpy_types(result.iloc[0].to_dict())
        return None
    
    def create(self, data):
        df = self._read_df()
        if len(df) == 0:
            new_id = 1
        else:
            new_id = int(df.iloc[:, 0].max()) + 1
        data[self._columns[0]] = new_id
        new_row = pd.DataFrame([data])
        df = pd.concat([df, new_row], ignore_index=True)
        self._write_df(df)
        return new_id
    
    def update(self, record_id, data, id_column='id'):
        df = self._read_df()
        mask = df[id_column] == record_id
        if mask.any():
            for key, value in data.items():
                if key in self._columns:
                    df.loc[mask, key] = value
            self._write_df(df)
            return True
        return False
    
    def delete(self, record_id, id_column='id'):
        df = self._read_df()
        df = df[df[id_column] != record_id]
        self._write_df(df)
        return True
    
    def query(self, conditions=None):
        df = self._read_df()
        if conditions:
            for key, value in conditions.items():
                if key in df.columns:
                    df = df[df[key] == value]
        return convert_numpy_types(df.to_dict('records'))
