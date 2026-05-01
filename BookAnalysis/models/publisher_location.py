#!/usr/bin/python3
# -*- coding: utf-8 -*-
from .base import BaseModel


class PublisherLocation(BaseModel):
    _filename = 'publisher_locations.csv'
    _columns = ['publisher', 'city', 'province', 'country']
    
    def __init__(self):
        super().__init__()
    
    def get_by_publisher(self, publisher):
        df = self._read_df()
        result = df[df['publisher'] == publisher]
        if len(result) > 0:
            return result.iloc[0].to_dict()
        return None
    
    def get_all_locations(self):
        return self.get_all()
    
    def get_books_by_province(self):
        from ..utils.base import Util
        book_df = Util.readCsv('bookInfo.csv')
        location_df = self._read_df()
        
        merged = book_df.merge(location_df, on='publisher', how='left')
        merged['province'] = merged['province'].fillna('未知')
        
        province_stats = merged.groupby('province').agg({
            'name': 'count',
            'tag': lambda x: x.value_counts().to_dict()
        }).reset_index()
        
        province_stats.columns = ['province', 'book_count', 'tag_distribution']
        return province_stats.to_dict('records')
    
    def get_books_by_city(self):
        from ..utils.base import Util
        book_df = Util.readCsv('bookInfo.csv')
        location_df = self._read_df()
        
        merged = book_df.merge(location_df, on='publisher', how='left')
        merged['city'] = merged['city'].fillna('未知')
        
        city_stats = merged.groupby('city').agg({
            'name': 'count',
            'tag': lambda x: x.value_counts().to_dict()
        }).reset_index()
        
        city_stats.columns = ['city', 'book_count', 'tag_distribution']
        return city_stats.to_dict('records')
