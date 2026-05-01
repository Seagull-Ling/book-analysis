#!/usr/bin/python3
# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
from datetime import datetime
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


class BookValueEvaluation(Base):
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
        self.current_year = datetime.now().year

    def _calculate_time_decay(self, publication_year, half_life=10):
        if pd.isna(publication_year):
            return 1.0
        
        years_since_publication = self.current_year - publication_year
        
        if years_since_publication <= 0:
            return 1.0
        
        decay = np.exp(-years_since_publication / half_life)
        return decay

    def _calculate_popularity_score(self, evaluator_count):
        if pd.isna(evaluator_count) or evaluator_count <= 0:
            return 0
        
        return np.log1p(evaluator_count)

    def _calculate_score_confidence(self, score, evaluator_count):
        if pd.isna(score):
            return 0
        
        if pd.isna(evaluator_count) or evaluator_count <= 0:
            return score * 0.5
        
        confidence = 1 - np.exp(-evaluator_count / 100)
        
        return score * (0.5 + 0.5 * confidence)

    def calculate_book_value(self, row):
        score = row['score']
        evaluator = row['evaluator']
        publication_year = row['publicationYear']
        
        time_decay = self._calculate_time_decay(publication_year)
        popularity_score = self._calculate_popularity_score(evaluator)
        confident_score = self._calculate_score_confidence(score, evaluator)
        
        if pd.isna(evaluator) or evaluator <= 0:
            evaluator_normalized = 0
        else:
            evaluator_normalized = min(10, np.log1p(evaluator) / np.log1p(10000))
        
        high_activity_bonus = 0
        if not pd.isna(evaluator) and evaluator > 1000:
            if pd.isna(score) or score < 7:
                high_activity_bonus = 2
        
        long_term_popularity = 0
        if not pd.isna(publication_year):
            years_since = self.current_year - publication_year
            if years_since > 10 and not pd.isna(evaluator) and evaluator > 500:
                long_term_popularity = 3
        
        base_value = (
            confident_score * 5 +
            evaluator_normalized * 3 +
            popularity_score * 2
        )
        
        time_factor = 0.7 + 0.3 * time_decay
        
        total_value = base_value * time_factor + high_activity_bonus + long_term_popularity
        
        return {
            'total_value': round(float(total_value), 2),
            'confident_score': round(float(confident_score), 2),
            'time_decay': round(float(time_decay), 4),
            'popularity_score': round(float(popularity_score), 2),
            'high_activity_bonus': high_activity_bonus,
            'long_term_popularity': long_term_popularity
        }

    def get_value_ranking(self, top_n=50, category=None):
        df = self.df_clean.copy()
        
        if category and category != '全部':
            df = df[df['tag'] == category]
        
        df = df[df['score'].notna() & df['evaluator'].notna()]
        
        value_results = []
        for idx, row in df.iterrows():
            value = self.calculate_book_value(row)
            value_results.append({
                'name': row['name'],
                'author': row['author'],
                'publisher': row['publisher'],
                'tag': row['tag'],
                'publication_year': int(row['publicationYear']) if not pd.isna(row['publicationYear']) else None,
                'score': round(float(row['score']), 2),
                'evaluator': int(row['evaluator']),
                **value
            })
        
        value_results.sort(key=lambda x: x['total_value'], reverse=True)
        
        rankings = []
        for idx, book in enumerate(value_results[:top_n], 1):
            book['rank'] = idx
            rankings.append(book)
        
        result = {
            'rankings': rankings,
            'total_books': int(len(value_results)),
            'category': category if category else '全部'
        }
        return convert_numpy_types(result)

    def get_underrated_books(self, top_n=20):
        df = self.df_clean.copy()
        df = df[df['score'].notna() & df['evaluator'].notna()]
        
        df['score_rank'] = df['score'].rank(ascending=False)
        df['evaluator_rank'] = df['evaluator'].rank(ascending=False)
        
        df['underrated_score'] = df['score'] / (df['evaluator_rank'] / len(df) + 0.1)
        
        underrated = df[
            (df['score'] >= 7.5) & 
            (df['evaluator'] < df['evaluator'].quantile(0.5))
        ].sort_values('underrated_score', ascending=False).head(top_n)
        
        result = []
        for idx, row in underrated.iterrows():
            value = self.calculate_book_value(row)
            result.append({
                'name': row['name'],
                'author': row['author'],
                'publisher': row['publisher'],
                'tag': row['tag'],
                'score': round(float(row['score']), 2),
                'evaluator': int(row['evaluator']),
                'publication_year': int(row['publicationYear']) if not pd.isna(row['publicationYear']) else None,
                'total_value': value['total_value'],
                'underrated_reason': '评分较高但评论人数较少，可能被低估'
            })
        
        final_result = {
            'underrated_books': result,
            'description': '这些书籍评分较高但评论人数相对较少，可能是被低估的佳作'
        }
        return convert_numpy_types(final_result)

    def get_hot_controversial_books(self, top_n=20):
        df = self.df_clean.copy()
        df = df[df['score'].notna() & df['evaluator'].notna()]
        
        controversial = df[
            (df['score'] < 7) & 
            (df['evaluator'] > df['evaluator'].quantile(0.7))
        ].sort_values('evaluator', ascending=False).head(top_n)
        
        result = []
        for idx, row in controversial.iterrows():
            value = self.calculate_book_value(row)
            result.append({
                'name': row['name'],
                'author': row['author'],
                'publisher': row['publisher'],
                'tag': row['tag'],
                'score': round(float(row['score']), 2),
                'evaluator': int(row['evaluator']),
                'publication_year': int(row['publicationYear']) if not pd.isna(row['publicationYear']) else None,
                'total_value': value['total_value'],
                'controversy_reason': '评分一般但评论人数很多，话题性强',
                'high_activity_bonus': value['high_activity_bonus']
            })
        
        final_result = {
            'controversial_books': result,
            'description': '这些书籍评分一般但评论人数很多，具有较强的话题性和讨论价值'
        }
        return convert_numpy_types(final_result)

    def get_classic_books(self, top_n=20):
        df = self.df_clean.copy()
        df = df[df['score'].notna() & df['evaluator'].notna()]
        
        df_valid_year = df[df['publicationYear'].notna()].copy()
        df_valid_year['years_since_publication'] = self.current_year - df_valid_year['publicationYear']
        
        classics = df_valid_year[
            (df_valid_year['score'] >= 7.5) & 
            (df_valid_year['years_since_publication'] >= 10) &
            (df_valid_year['evaluator'] >= 100)
        ].sort_values(['score', 'evaluator'], ascending=[False, False]).head(top_n)
        
        result = []
        for idx, row in classics.iterrows():
            value = self.calculate_book_value(row)
            result.append({
                'name': row['name'],
                'author': row['author'],
                'publisher': row['publisher'],
                'tag': row['tag'],
                'score': round(float(row['score']), 2),
                'evaluator': int(row['evaluator']),
                'publication_year': int(row['publicationYear']),
                'years_since_publication': int(row['years_since_publication']),
                'total_value': value['total_value'],
                'long_term_popularity': value['long_term_popularity'],
                'classic_reason': '出版超过10年仍保持高评分和高关注度'
            })
        
        final_result = {
            'classic_books': result,
            'description': '这些书籍出版超过10年仍保持高评分和高关注度，是经得起时间考验的经典之作'
        }
        return convert_numpy_types(final_result)

    def get_value_statistics(self):
        df = self.df_clean.copy()
        df = df[df['score'].notna() & df['evaluator'].notna()]
        
        value_results = []
        for idx, row in df.iterrows():
            value = self.calculate_book_value(row)
            value_results.append(value['total_value'])
        
        value_series = pd.Series(value_results)
        
        categories = df['tag'].value_counts().head(10).index.tolist()
        category_values = {}
        
        for cat in categories:
            cat_df = df[df['tag'] == cat]
            cat_values = []
            for idx, row in cat_df.iterrows():
                val = self.calculate_book_value(row)
                cat_values.append(val['total_value'])
            if cat_values:
                category_values[cat] = {
                    'avg_value': round(float(np.mean(cat_values)), 2),
                    'median_value': round(float(np.median(cat_values)), 2),
                    'book_count': int(len(cat_values))
                }
        
        result = {
            'overall': {
                'avg_value': round(float(value_series.mean()), 2),
                'median_value': round(float(value_series.median()), 2),
                'min_value': round(float(value_series.min()), 2),
                'max_value': round(float(value_series.max()), 2),
                'std_value': round(float(value_series.std()), 2),
                'total_books': int(len(value_results))
            },
            'by_category': category_values,
            'value_distribution': {
                '0-20': int(len(value_series[(value_series >= 0) & (value_series < 20)])),
                '20-40': int(len(value_series[(value_series >= 20) & (value_series < 40)])),
                '40-60': int(len(value_series[(value_series >= 40) & (value_series < 60)])),
                '60-80': int(len(value_series[(value_series >= 60) & (value_series < 80)])),
                '80-100': int(len(value_series[(value_series >= 80) & (value_series <= 100)]))
            }
        }
        return convert_numpy_types(result)


if __name__ == '__main__':
    analysis = BookValueEvaluation()
    print(analysis.get_value_ranking(top_n=5))
    print(analysis.get_value_statistics())
