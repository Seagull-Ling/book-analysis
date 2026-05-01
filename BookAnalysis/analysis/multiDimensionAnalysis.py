#!/usr/bin/python3
# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
from BookAnalysis.analysis.base import Base


def convert_numpy_types(obj):
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {k: convert_numpy_types(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_types(item) for item in obj]
    elif isinstance(obj, pd.Index):
        return [int(x) if isinstance(x, np.integer) else x for x in obj.tolist()]
    return obj


class MultiDimensionAnalysis(Base):
    def __init__(self, filename=None):
        if filename is None:
            filename = 'bookInfo.csv'
        super().__init__(filename)
        self._preprocess_data()

    def _preprocess_data(self):
        df = self.df.copy()
        df['publicationYear'] = df['publicationYear'].astype(str).str.extract(r'(\d{4})').astype(float)
        df['score'] = pd.to_numeric(df['score'], errors='coerce')
        df['evaluator'] = pd.to_numeric(df['evaluator'], errors='coerce')
        df['pages'] = pd.to_numeric(df['pages'], errors='coerce')
        df['price_num'] = df['price'].str.extract(r'(\d+\.?\d*)').astype(float)
        self.df_clean = df

    def get_filter_options(self):
        df = self.df_clean
        
        categories = sorted(df['tag'].dropna().unique().tolist())
        
        min_year = int(df['publicationYear'].min() // 10) * 10
        max_year = int(df['publicationYear'].max() // 10) * 10 + 10
        year_ranges = []
        for y in range(min_year, max_year, 10):
            year_ranges.append(f'{y}s')
        
        score_ranges = [
            {'label': '全部', 'min': 0, 'max': 10},
            {'label': '9分以上', 'min': 9, 'max': 10},
            {'label': '8-9分', 'min': 8, 'max': 9},
            {'label': '7-8分', 'min': 7, 'max': 8},
            {'label': '6-7分', 'min': 6, 'max': 7},
            {'label': '6分以下', 'min': 0, 'max': 6}
        ]
        
        result = {
            'categories': categories,
            'year_ranges': year_ranges,
            'score_ranges': score_ranges
        }
        return convert_numpy_types(result)

    def _apply_filters(self, category=None, year_range=None, score_range=None):
        df = self.df_clean.copy()
        
        if category and category != '全部':
            df = df[df['tag'] == category]
        
        if year_range and year_range != '全部':
            try:
                decade = int(year_range.replace('s', ''))
                df = df[(df['publicationYear'] >= decade) & (df['publicationYear'] < decade + 10)]
            except:
                pass
        
        if score_range:
            score_map = {
                '9分以上': (9, 10),
                '8-9分': (8, 9),
                '7-8分': (7, 8),
                '6-7分': (6, 7),
                '6分以下': (0, 6)
            }
            if score_range in score_map:
                min_s, max_s = score_map[score_range]
                df = df[(df['score'] >= min_s) & (df['score'] < max_s)]
        
        return df

    def get_category_distribution(self, category=None, year_range=None, score_range=None):
        df = self._apply_filters(category, year_range, score_range)
        
        category_counts = df['tag'].value_counts().head(15)
        
        result = {
            'categories': category_counts.index.tolist(),
            'counts': [int(x) for x in category_counts.values.tolist()],
            'total': int(len(df))
        }
        return convert_numpy_types(result)

    def get_score_distribution(self, category=None, year_range=None, score_range=None):
        df = self._apply_filters(category, year_range, score_range)
        
        score_bins = [0, 6, 7, 8, 9, 10]
        score_labels = ['0-6', '6-7', '7-8', '8-9', '9-10']
        
        df['score_range'] = pd.cut(df['score'], bins=score_bins, labels=score_labels, right=False)
        score_dist = df['score_range'].value_counts().sort_index()
        
        result = {
            'score_ranges': score_dist.index.tolist(),
            'counts': [int(x) for x in score_dist.values.tolist()],
            'avg_score': round(float(df['score'].mean()), 2) if not df['score'].isna().all() else 0
        }
        return convert_numpy_types(result)

    def get_year_trend(self, category=None, year_range=None, score_range=None):
        df = self._apply_filters(category, year_range, score_range)
        
        df_valid = df[df['publicationYear'].notna()].copy()
        df_valid['publicationYear'] = df_valid['publicationYear'].astype(int)
        
        year_counts = df_valid['publicationYear'].value_counts().sort_index()
        
        result = {
            'years': [int(y) for y in year_counts.index.tolist()],
            'counts': [int(x) for x in year_counts.values.tolist()]
        }
        return convert_numpy_types(result)

    def get_author_stats(self, category=None, year_range=None, score_range=None, top_n=15):
        df = self._apply_filters(category, year_range, score_range)
        
        author_stats = df.groupby('author').agg({
            'name': 'count',
            'score': 'mean',
            'evaluator': 'sum'
        }).rename(columns={'name': 'book_count'})
        
        author_stats = author_stats[author_stats['book_count'] >= 2]
        author_stats = author_stats.sort_values('book_count', ascending=False).head(top_n)
        
        result = {
            'authors': author_stats.index.tolist(),
            'book_counts': [int(x) for x in author_stats['book_count'].astype(int).tolist()],
            'avg_scores': [float(x) for x in author_stats['score'].round(2).tolist()],
            'total_evaluators': [int(x) for x in author_stats['evaluator'].astype(int).tolist()]
        }
        return convert_numpy_types(result)

    def get_publisher_stats(self, category=None, year_range=None, score_range=None, top_n=15):
        df = self._apply_filters(category, year_range, score_range)
        
        publisher_stats = df.groupby('publisher').agg({
            'name': 'count',
            'score': 'mean',
            'evaluator': 'sum'
        }).rename(columns={'name': 'book_count'})
        
        publisher_stats = publisher_stats.sort_values('book_count', ascending=False).head(top_n)
        
        result = {
            'publishers': publisher_stats.index.tolist(),
            'book_counts': [int(x) for x in publisher_stats['book_count'].astype(int).tolist()],
            'avg_scores': [float(x) for x in publisher_stats['score'].round(2).tolist()],
            'total_evaluators': [int(x) for x in publisher_stats['evaluator'].astype(int).tolist()]
        }
        return convert_numpy_types(result)

    def get_price_analysis(self, category=None, year_range=None, score_range=None):
        df = self._apply_filters(category, year_range, score_range)
        
        df_valid = df[df['price_num'].notna() & (df['price_num'] > 0)]
        
        price_bins = [0, 20, 40, 60, 80, 100, float('inf')]
        price_labels = ['0-20', '20-40', '40-60', '60-80', '80-100', '100+']
        
        df_valid['price_range'] = pd.cut(df_valid['price_num'], bins=price_bins, labels=price_labels, right=False)
        price_dist = df_valid['price_range'].value_counts().sort_index()
        
        result = {
            'price_ranges': price_dist.index.tolist(),
            'counts': [int(x) for x in price_dist.values.tolist()],
            'avg_price': round(float(df_valid['price_num'].mean()), 2) if len(df_valid) > 0 else 0
        }
        return convert_numpy_types(result)


if __name__ == '__main__':
    analysis = MultiDimensionAnalysis()
    print(analysis.get_filter_options())
    print(analysis.get_category_distribution())
    print(analysis.get_score_distribution())
