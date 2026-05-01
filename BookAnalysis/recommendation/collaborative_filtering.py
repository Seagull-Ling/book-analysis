#!/usr/bin/python3
# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
from collections import defaultdict
from ..models.user_behavior import UserBehavior
from ..models.user_bookshelf import UserBookshelf
from ..utils.base import Util


class CollaborativeFiltering:
    def __init__(self):
        self.book_info = Util.readCsv('bookInfo.csv')
        self.user_behavior = UserBehavior.get_all_users_behavior()
        self.user_item_matrix = None
        self.similarity_matrix = None
    
    def _build_user_item_matrix(self):
        if self.user_behavior.empty:
            return pd.DataFrame()
        
        behavior_scores = {
            'browse': 1,
            'click': 3,
            'favorite': 5
        }
        
        user_item = defaultdict(lambda: defaultdict(int))
        
        for _, row in self.user_behavior.iterrows():
            user_id = row['user_id']
            book_url = row['book_url']
            behavior_type = row['behavior_type']
            score = behavior_scores.get(behavior_type, 1)
            user_item[user_id][book_url] += score
        
        for user_id in [2, 3, 4]:
            try:
                bookshelf = UserBookshelf(user_id)
                shelf_books = bookshelf.get_user_bookshelf(user_id)
                for book in shelf_books:
                    book_url = book['book_url']
                    status = book['status']
                    if status == UserBookshelf.STATUS_COMPLETED:
                        user_item[user_id][book_url] += 5
                    elif status == UserBookshelf.STATUS_READING:
                        user_item[user_id][book_url] += 3
                    elif status == UserBookshelf.STATUS_WANT_TO_READ:
                        user_item[user_id][book_url] += 2
            except Exception:
                pass
        
        users = list(user_item.keys())
        books = set()
        for user in users:
            books.update(user_item[user].keys())
        books = list(books)
        
        matrix = pd.DataFrame(0, index=users, columns=books, dtype=float)
        for user in users:
            for book in user_item[user]:
                matrix.loc[user, book] = user_item[user][book]
        
        return matrix
    
    def _calculate_cosine_similarity(self, matrix):
        if matrix.empty:
            return pd.DataFrame()
        
        matrix_norm = matrix.copy()
        for user in matrix.index:
            user_ratings = matrix.loc[user]
            norm = np.sqrt((user_ratings ** 2).sum())
            if norm > 0:
                matrix_norm.loc[user] = user_ratings / norm
        
        similarity = matrix_norm.dot(matrix_norm.T)
        return similarity
    
    def _get_similar_users(self, user_id, top_n=5):
        if self.user_item_matrix is None:
            self.user_item_matrix = self._build_user_item_matrix()
        if self.similarity_matrix is None:
            self.similarity_matrix = self._calculate_cosine_similarity(self.user_item_matrix)
        
        if user_id not in self.similarity_matrix.index:
            return []
        
        similarities = self.similarity_matrix[user_id].drop(user_id)
        similar_users = similarities.sort_values(ascending=False).head(top_n)
        return similar_users.to_dict()
    
    def recommend_for_user(self, user_id, top_n=10):
        if self.user_item_matrix is None:
            self.user_item_matrix = self._build_user_item_matrix()
        if self.similarity_matrix is None:
            self.similarity_matrix = self._calculate_cosine_similarity(self.user_item_matrix)
        
        if user_id not in self.user_item_matrix.index:
            return self._get_popular_books(top_n)
        
        similar_users = self._get_similar_users(user_id, top_n=10)
        
        user_books = set(self.user_item_matrix.columns[self.user_item_matrix.loc[user_id] > 0])
        
        scores = defaultdict(float)
        total_similarity = defaultdict(float)
        
        for similar_user, similarity in similar_users.items():
            if similar_user not in self.user_item_matrix.index:
                continue
            user_ratings = self.user_item_matrix.loc[similar_user]
            for book, rating in user_ratings.items():
                if book not in user_books and rating > 0:
                    scores[book] += rating * similarity
                    total_similarity[book] += similarity
        
        for book in scores:
            if total_similarity[book] > 0:
                scores[book] /= total_similarity[book]
        
        sorted_books = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        recommendations = []
        for book_url, score in sorted_books[:top_n]:
            book_info = self._get_book_info(book_url)
            if book_info:
                recommendations.append({
                    'book_url': book_url,
                    'book_name': book_info.get('name', ''),
                    'author': book_info.get('author', ''),
                    'publisher': book_info.get('publisher', ''),
                    'score': round(score, 2),
                    'tag': book_info.get('tag', '')
                })
        
        if len(recommendations) < top_n:
            popular = self._get_popular_books(top_n - len(recommendations))
            for book in popular:
                if book['book_url'] not in [r['book_url'] for r in recommendations]:
                    recommendations.append(book)
        
        return recommendations
    
    def get_similar_books(self, book_url, top_n=10):
        if self.user_item_matrix is None:
            self.user_item_matrix = self._build_user_item_matrix()
        
        if self.user_item_matrix.empty or book_url not in self.user_item_matrix.columns:
            return self._get_books_by_same_author(book_url, top_n)
        
        book_ratings = self.user_item_matrix[book_url]
        
        similarities = {}
        for other_book in self.user_item_matrix.columns:
            if other_book == book_url:
                continue
            
            other_ratings = self.user_item_matrix[other_book]
            
            common_users = book_ratings[(book_ratings > 0) & (other_ratings > 0)].index
            if len(common_users) < 2:
                continue
            
            dot_product = (book_ratings[common_users] * other_ratings[common_users]).sum()
            norm_book = np.sqrt((book_ratings[common_users] ** 2).sum())
            norm_other = np.sqrt((other_ratings[common_users] ** 2).sum())
            
            if norm_book > 0 and norm_other > 0:
                similarity = dot_product / (norm_book * norm_other)
                similarities[other_book] = similarity
        
        sorted_similar = sorted(similarities.items(), key=lambda x: x[1], reverse=True)
        
        similar_books = []
        for similar_url, score in sorted_similar[:top_n]:
            book_info = self._get_book_info(similar_url)
            if book_info:
                similar_books.append({
                    'book_url': similar_url,
                    'book_name': book_info.get('name', ''),
                    'author': book_info.get('author', ''),
                    'publisher': book_info.get('publisher', ''),
                    'similarity_score': round(score, 2),
                    'tag': book_info.get('tag', '')
                })
        
        if len(similar_books) < top_n:
            same_author = self._get_books_by_same_author(book_url, top_n - len(similar_books))
            existing_urls = [b['book_url'] for b in similar_books]
            for book in same_author:
                if book['book_url'] not in existing_urls:
                    similar_books.append(book)
        
        return similar_books
    
    def _get_book_info(self, book_url):
        book = self.book_info[self.book_info['url'] == book_url]
        if len(book) > 0:
            return book.iloc[0].to_dict()
        return None
    
    def _get_popular_books(self, top_n=10):
        if self.user_behavior.empty:
            sample_books = self.book_info.head(top_n)
            return [{
                'book_url': row['url'],
                'book_name': row['name'],
                'author': row['author'],
                'publisher': row['publisher'],
                'score': 0,
                'tag': row['tag']
            } for _, row in sample_books.iterrows()]
        
        book_counts = self.user_behavior.groupby('book_url').size().sort_values(ascending=False)
        
        popular = []
        for book_url, count in book_counts.head(top_n).items():
            book_info = self._get_book_info(book_url)
            if book_info:
                popular.append({
                    'book_url': book_url,
                    'book_name': book_info.get('name', ''),
                    'author': book_info.get('author', ''),
                    'publisher': book_info.get('publisher', ''),
                    'score': count,
                    'tag': book_info.get('tag', '')
                })
        
        return popular
    
    def _get_books_by_same_author(self, book_url, top_n=10):
        book_info = self._get_book_info(book_url)
        if not book_info:
            return []
        
        author = book_info.get('author', '')
        if not author:
            return []
        
        same_author_books = self.book_info[self.book_info['author'] == author]
        same_author_books = same_author_books[same_author_books['url'] != book_url]
        
        similar_books = []
        for _, row in same_author_books.head(top_n).iterrows():
            similar_books.append({
                'book_url': row['url'],
                'book_name': row['name'],
                'author': row['author'],
                'publisher': row['publisher'],
                'similarity_score': 0.8,
                'tag': row['tag']
            })
        
        return similar_books
    
    def get_user_guess_you_like(self, user_id, top_n=10):
        return self.recommend_for_user(user_id, top_n)
