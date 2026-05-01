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


class AuthorInfluenceAnalysis(Base):
    def __init__(self, filename=None):
        if filename is None:
            filename = 'bookInfo.csv'
        super().__init__(filename)
        self._preprocess_data()

    def _preprocess_data(self):
        df = self.df.copy()
        df['score'] = pd.to_numeric(df['score'], errors='coerce')
        df['evaluator'] = pd.to_numeric(df['evaluator'], errors='coerce')
        self.df_clean = df

    def get_author_network(self, top_n=30):
        df = self.df_clean
        
        top_authors = df['author'].value_counts().head(top_n).index.tolist()
        
        author_data = df[df['author'].isin(top_authors)]
        
        nodes = []
        edges = []
        
        author_stats = author_data.groupby('author').agg({
            'name': 'count',
            'score': 'mean',
            'evaluator': 'sum',
            'publisher': lambda x: x.nunique(),
            'tag': lambda x: x.nunique()
        }).rename(columns={'name': 'book_count'})
        
        for author in top_authors:
            stats = author_stats.loc[author]
            influence_score = (
                stats['book_count'] * 10 +
                stats['score'] * 50 +
                np.log1p(stats['evaluator']) * 20
            )
            
            nodes.append({
                'id': f'author_{author}',
                'name': author,
                'type': 'author',
                'symbolSize': min(80, max(20, influence_score / 10)),
                'book_count': int(stats['book_count']),
                'avg_score': round(float(stats['score']), 2),
                'total_evaluators': int(stats['evaluator']),
                'publisher_count': int(stats['publisher']),
                'category_count': int(stats['tag']),
                'influence_score': round(float(influence_score), 2)
            })
        
        publishers = author_data['publisher'].value_counts().head(15).index.tolist()
        categories = author_data['tag'].value_counts().head(10).index.tolist()
        
        for publisher in publishers:
            pub_books = author_data[author_data['publisher'] == publisher]
            pub_authors = pub_books['author'].unique()
            
            nodes.append({
                'id': f'publisher_{publisher}',
                'name': publisher,
                'type': 'publisher',
                'symbolSize': min(60, max(15, len(pub_authors) * 5 + 15)),
                'book_count': int(len(pub_books)),
                'author_count': int(len(pub_authors))
            })
            
            for author in pub_authors:
                if author in top_authors:
                    edges.append({
                        'source': f'author_{author}',
                        'target': f'publisher_{publisher}',
                        'value': int(len(pub_books[pub_books['author'] == author]))
                    })
        
        for category in categories:
            cat_books = author_data[author_data['tag'] == category]
            cat_authors = cat_books['author'].unique()
            cat_publishers = cat_books['publisher'].unique()
            
            nodes.append({
                'id': f'category_{category}',
                'name': category,
                'type': 'category',
                'symbolSize': min(50, max(15, len(cat_authors) * 3 + 15)),
                'book_count': int(len(cat_books)),
                'author_count': int(len(cat_authors))
            })
            
            for author in cat_authors:
                if author in top_authors:
                    edges.append({
                        'source': f'author_{author}',
                        'target': f'category_{category}',
                        'value': int(len(cat_books[cat_books['author'] == author]))
                    })
            
            for publisher in cat_publishers:
                if publisher in publishers:
                    edges.append({
                        'source': f'publisher_{publisher}',
                        'target': f'category_{category}',
                        'value': int(len(cat_books[cat_books['publisher'] == publisher]))
                    })
        
        result = {
            'nodes': nodes,
            'edges': edges,
            'categories': [
                {'name': '作者', 'type': 'author'},
                {'name': '出版社', 'type': 'publisher'},
                {'name': '分类', 'type': 'category'}
            ]
        }
        return convert_numpy_types(result)

    def get_author_influence_ranking(self, top_n=20):
        df = self.df_clean
        
        author_stats = df.groupby('author').agg({
            'name': 'count',
            'score': 'mean',
            'evaluator': 'sum',
            'publisher': lambda x: x.nunique(),
            'tag': lambda x: x.nunique()
        }).rename(columns={'name': 'book_count'})
        
        author_stats = author_stats[author_stats['book_count'] >= 3]
        
        def calculate_influence(row):
            score = (
                row['book_count'] * 15 +
                row['score'] * 100 +
                np.log1p(row['evaluator']) * 30 +
                row['publisher'] * 20 +
                row['tag'] * 10
            )
            return score
        
        author_stats['influence_score'] = author_stats.apply(calculate_influence, axis=1)
        author_stats = author_stats.sort_values('influence_score', ascending=False).head(top_n)
        
        rankings = []
        for idx, (author, stats) in enumerate(author_stats.iterrows(), 1):
            rankings.append({
                'rank': idx,
                'author': author,
                'book_count': int(stats['book_count']),
                'avg_score': round(float(stats['score']), 2),
                'total_evaluators': int(stats['evaluator']),
                'publisher_count': int(stats['publisher']),
                'category_count': int(stats['tag']),
                'influence_score': round(float(stats['influence_score']), 2)
            })
        
        result = {
            'rankings': rankings,
            'total_authors': int(len(author_stats))
        }
        return convert_numpy_types(result)

    def get_publisher_author_relationship(self, top_n_publishers=10):
        df = self.df_clean
        
        top_publishers = df['publisher'].value_counts().head(top_n_publishers).index.tolist()
        
        result = {
            'publishers': top_publishers,
            'relationships': []
        }
        
        for publisher in top_publishers:
            pub_data = df[df['publisher'] == publisher]
            top_authors = pub_data['author'].value_counts().head(10)
            
            author_details = []
            for author, count in top_authors.items():
                author_books = pub_data[pub_data['author'] == author]
                author_details.append({
                    'author': author,
                    'book_count': int(count),
                    'avg_score': round(float(author_books['score'].mean()), 2),
                    'total_evaluators': int(author_books['evaluator'].sum())
                })
            
            result['relationships'].append({
                'publisher': publisher,
                'total_books': int(len(pub_data)),
                'author_count': int(pub_data['author'].nunique()),
                'top_authors': author_details
            })
        
        return convert_numpy_types(result)

    def get_category_author_distribution(self, top_n_categories=10):
        df = self.df_clean
        
        top_categories = df['tag'].value_counts().head(top_n_categories).index.tolist()
        
        result = {
            'categories': top_categories,
            'distributions': []
        }
        
        for category in top_categories:
            cat_data = df[df['tag'] == category]
            top_authors = cat_data['author'].value_counts().head(10)
            
            author_details = []
            for author, count in top_authors.items():
                author_books = cat_data[cat_data['author'] == author]
                author_details.append({
                    'author': author,
                    'book_count': int(count),
                    'avg_score': round(float(author_books['score'].mean()), 2),
                    'total_evaluators': int(author_books['evaluator'].sum())
                })
            
            result['distributions'].append({
                'category': category,
                'total_books': int(len(cat_data)),
                'author_count': int(cat_data['author'].nunique()),
                'top_authors': author_details
            })
        
        return convert_numpy_types(result)

    def get_coauthor_analysis(self, min_books=5):
        df = self.df_clean
        
        author_publisher = df.groupby('author')['publisher'].agg(lambda x: set(x.dropna())).to_dict()
        
        coauthors = {}
        
        authors = [a for a, books in df['author'].value_counts().items() if books >= min_books]
        
        for i, author1 in enumerate(authors):
            for author2 in authors[i+1:]:
                if author1 not in author_publisher or author2 not in author_publisher:
                    continue
                
                shared_publishers = author_publisher[author1] & author_publisher[author2]
                
                if len(shared_publishers) > 0:
                    key = tuple(sorted([author1, author2]))
                    coauthors[key] = {
                        'shared_publishers': list(shared_publishers),
                        'publisher_count': len(shared_publishers)
                    }
        
        sorted_coauthors = sorted(
            coauthors.items(),
            key=lambda x: x[1]['publisher_count'],
            reverse=True
        )[:20]
        
        result = []
        for (author1, author2), data in sorted_coauthors:
            result.append({
                'authors': [author1, author2],
                'shared_publishers': data['shared_publishers'],
                'publisher_count': data['publisher_count']
            })
        
        final_result = {
            'coauthor_relationships': result,
            'total_connections': len(coauthors)
        }
        return convert_numpy_types(final_result)


if __name__ == '__main__':
    analysis = AuthorInfluenceAnalysis()
    print(analysis.get_author_influence_ranking(top_n=5))
    print(analysis.get_author_network(top_n=10))
