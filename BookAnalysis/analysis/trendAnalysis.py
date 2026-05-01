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


class TrendAnalysis(Base):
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
        self.df_clean = df

    def _simple_moving_average(self, data, window=3):
        if len(data) < window:
            return data
        return np.convolve(data, np.ones(window) / window, mode='valid')

    def _exponential_smoothing(self, data, alpha=0.3):
        if len(data) == 0:
            return []
        result = [data[0]]
        for i in range(1, len(data)):
            result.append(alpha * data[i] + (1 - alpha) * result[i-1])
        return result

    def _predict_next_years(self, historical_data, years=3):
        if len(historical_data) < 2:
            return []
        
        x = np.arange(len(historical_data))
        y = np.array(historical_data)
        
        if np.std(y) == 0:
            return [y[-1]] * years
        
        slope, intercept = np.polyfit(x, y, 1)
        
        predictions = []
        for i in range(1, years + 1):
            pred = slope * (len(x) + i - 1) + intercept
            predictions.append(max(0, int(pred)))
        
        return predictions

    def get_publication_trend_by_category(self, top_n=10):
        df = self.df_clean
        
        df_valid = df[df['publicationYear'].notna()].copy()
        df_valid['publicationYear'] = df_valid['publicationYear'].astype(int)
        
        df_valid = df_valid[(df_valid['publicationYear'] >= 1990) & (df_valid['publicationYear'] <= 2025)]
        
        top_categories = df_valid['tag'].value_counts().head(top_n).index.tolist()
        
        all_years = sorted(df_valid['publicationYear'].unique())
        
        result = {
            'years': all_years,
            'categories': [],
            'trends': []
        }
        
        for category in top_categories:
            cat_data = df_valid[df_valid['tag'] == category]
            year_counts = cat_data['publicationYear'].value_counts().sort_index()
            
            trend_data = []
            for year in all_years:
                trend_data.append(int(year_counts.get(year, 0)))
            
            predictions = self._predict_next_years(trend_data, years=3)
            
            smoothed = self._exponential_smoothing(trend_data)
            
            result['categories'].append(category)
            result['trends'].append({
                'category': category,
                'data': trend_data,
                'smoothed': [round(x, 2) for x in smoothed],
                'predictions': predictions,
                'prediction_years': [int(all_years[-1]) + i + 1 for i in range(len(predictions))]
            })
        
        return convert_numpy_types(result)

    def get_author_trend(self, top_n=10):
        df = self.df_clean
        
        df_valid = df[df['publicationYear'].notna()].copy()
        df_valid['publicationYear'] = df_valid['publicationYear'].astype(int)
        
        df_valid = df_valid[(df_valid['publicationYear'] >= 1990) & (df_valid['publicationYear'] <= 2025)]
        
        top_authors = df_valid['author'].value_counts().head(top_n).index.tolist()
        
        all_years = sorted(df_valid['publicationYear'].unique())
        
        result = {
            'years': all_years,
            'authors': [],
            'trends': []
        }
        
        for author in top_authors:
            author_data = df_valid[df_valid['author'] == author]
            year_counts = author_data['publicationYear'].value_counts().sort_index()
            
            trend_data = []
            for year in all_years:
                trend_data.append(int(year_counts.get(year, 0)))
            
            predictions = self._predict_next_years(trend_data, years=3)
            
            recent_years = all_years[-5:]
            recent_trend = []
            for year in recent_years:
                recent_trend.append(int(year_counts.get(year, 0)))
            
            if len(recent_trend) >= 2:
                if recent_trend[-1] > recent_trend[0]:
                    trend_direction = 'rising'
                elif recent_trend[-1] < recent_trend[0]:
                    trend_direction = 'declining'
                else:
                    trend_direction = 'stable'
            else:
                trend_direction = 'stable'
            
            result['authors'].append(author)
            result['trends'].append({
                'author': author,
                'data': trend_data,
                'predictions': predictions,
                'prediction_years': [int(all_years[-1]) + i + 1 for i in range(len(predictions))],
                'trend_direction': trend_direction,
                'total_books': int(len(author_data))
            })
        
        return convert_numpy_types(result)

    def get_score_trend(self):
        df = self.df_clean
        
        df_valid = df[df['publicationYear'].notna() & df['score'].notna()].copy()
        df_valid['publicationYear'] = df_valid['publicationYear'].astype(int)
        
        df_valid = df_valid[(df_valid['publicationYear'] >= 1990) & (df_valid['publicationYear'] <= 2025)]
        
        year_stats = df_valid.groupby('publicationYear').agg({
            'score': ['mean', 'count'],
            'evaluator': 'sum'
        }).round(2)
        
        year_stats.columns = ['avg_score', 'book_count', 'total_evaluators']
        year_stats = year_stats.sort_index()
        
        avg_scores = year_stats['avg_score'].tolist()
        smoothed_scores = self._exponential_smoothing(avg_scores)
        
        predictions = self._predict_next_years(avg_scores, years=3)
        
        result = {
            'years': [int(y) for y in year_stats.index.tolist()],
            'avg_scores': [float(x) for x in avg_scores],
            'smoothed_scores': [round(float(x), 2) for x in smoothed_scores],
            'book_counts': [int(x) for x in year_stats['book_count'].astype(int).tolist()],
            'total_evaluators': [int(x) for x in year_stats['total_evaluators'].astype(int).tolist()],
            'predictions': [round(float(x), 2) for x in predictions] if predictions else [],
            'prediction_years': [int(year_stats.index[-1]) + i + 1 for i in range(len(predictions))] if predictions else []
        }
        return convert_numpy_types(result)

    def get_category_growth_rate(self, top_n=15):
        df = self.df_clean
        
        df_valid = df[df['publicationYear'].notna()].copy()
        df_valid['publicationYear'] = df_valid['publicationYear'].astype(int)
        
        recent_years = sorted(df_valid['publicationYear'].unique())[-5:]
        
        category_stats = []
        
        for category in df_valid['tag'].unique():
            cat_data = df_valid[df_valid['tag'] == category]
            
            if len(cat_data) < 10:
                continue
            
            year_counts = cat_data['publicationYear'].value_counts().sort_index()
            
            if len(recent_years) >= 2:
                early_total = sum(year_counts.get(y, 0) for y in recent_years[:2])
                late_total = sum(year_counts.get(y, 0) for y in recent_years[-2:])
                
                if early_total > 0:
                    growth_rate = ((late_total - early_total) / early_total) * 100
                else:
                    growth_rate = 0 if late_total == 0 else 100
                
                category_stats.append({
                    'category': category,
                    'total_books': int(len(cat_data)),
                    'growth_rate': round(growth_rate, 2),
                    'early_count': int(early_total),
                    'late_count': int(late_total)
                })
        
        category_stats.sort(key=lambda x: x['growth_rate'], reverse=True)
        
        result = {
            'growing': category_stats[:top_n],
            'declining': category_stats[-top_n:][::-1] if len(category_stats) >= top_n else category_stats[::-1]
        }
        return convert_numpy_types(result)

    def get_publisher_dominance_trend(self, top_n=5):
        df = self.df_clean
        
        df_valid = df[df['publicationYear'].notna()].copy()
        df_valid['publicationYear'] = df_valid['publicationYear'].astype(int)
        
        df_valid = df_valid[(df_valid['publicationYear'] >= 2000) & (df_valid['publicationYear'] <= 2025)]
        
        top_publishers = df_valid['publisher'].value_counts().head(top_n).index.tolist()
        
        all_years = sorted(df_valid['publicationYear'].unique())
        
        result = {
            'years': all_years,
            'publishers': top_publishers,
            'market_share': []
        }
        
        for year in all_years:
            year_data = df_valid[df_valid['publicationYear'] == year]
            total_year = len(year_data)
            
            if total_year == 0:
                continue
            
            year_shares = {}
            for publisher in top_publishers:
                count = len(year_data[year_data['publisher'] == publisher])
                year_shares[publisher] = round((count / total_year) * 100, 2)
            
            result['market_share'].append({
                'year': int(year),
                'shares': year_shares
            })
        
        return convert_numpy_types(result)


if __name__ == '__main__':
    analysis = TrendAnalysis()
    print(analysis.get_publication_trend_by_category(top_n=5))
    print(analysis.get_score_trend())
