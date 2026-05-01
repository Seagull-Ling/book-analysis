#!/usr/bin/python3
# -*- coding: utf-8 -*-
from flask_restx import Namespace, Resource
from ...models.publisher_location import PublisherLocation
from ...utils.base import Util
from ...extensions import redis_client

ns = Namespace('map', description='书籍探索地图相关接口')


@ns.route('/province')
class ProvinceMap(Resource):
    def get(self):
        """按省份统计书籍分布"""
        cache_key = 'map_province_stats'
        cached = redis_client.get(cache_key)
        
        if cached:
            return eval(cached)
        
        try:
            location_model = PublisherLocation()
            province_stats = location_model.get_books_by_province()
            
            result = {
                'errMsg': '',
                'status': True,
                'data': province_stats
            }
            
            redis_client.setex(cache_key, 3600, str(result))
            return result
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/city')
class CityMap(Resource):
    def get(self):
        """按城市统计书籍分布"""
        cache_key = 'map_city_stats'
        cached = redis_client.get(cache_key)
        
        if cached:
            return eval(cached)
        
        try:
            location_model = PublisherLocation()
            city_stats = location_model.get_books_by_city()
            
            result = {
                'errMsg': '',
                'status': True,
                'data': city_stats
            }
            
            redis_client.setex(cache_key, 3600, str(result))
            return result
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/province/<string:province>')
class ProvinceDetail(Resource):
    def get(self, province):
        """获取某个省份的书籍详情"""
        try:
            book_df = Util.readCsv('bookInfo.csv')
            location_model = PublisherLocation()
            location_df = location_model._read_df()
            
            province_publishers = location_df[location_df['province'] == province]['publisher'].unique()
            
            province_books = book_df[book_df['publisher'].isin(province_publishers)]
            
            tag_distribution = province_books['tag'].value_counts().to_dict()
            
            books_list = province_books[['name', 'author', 'publisher', 'tag', 'score', 'url']].to_dict('records')
            
            return {
                'errMsg': '',
                'status': True,
                'data': {
                    'province': province,
                    'total_books': len(province_books),
                    'tag_distribution': tag_distribution,
                    'books': books_list
                }
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/publisher/<string:publisher_name>')
class PublisherBooks(Resource):
    def get(self, publisher_name):
        """获取某个出版社的所有书籍"""
        try:
            book_df = Util.readCsv('bookInfo.csv')
            
            publisher_books = book_df[book_df['publisher'] == publisher_name]
            
            tag_distribution = publisher_books['tag'].value_counts().to_dict()
            
            books_list = publisher_books[['name', 'author', 'publisher', 'tag', 'score', 'url']].to_dict('records')
            
            return {
                'errMsg': '',
                'status': True,
                'data': {
                    'publisher': publisher_name,
                    'total_books': len(publisher_books),
                    'tag_distribution': tag_distribution,
                    'books': books_list
                }
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500
