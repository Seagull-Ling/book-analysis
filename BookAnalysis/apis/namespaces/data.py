from flask import request
from flask_restx import Namespace, Resource

ns = Namespace('data', description='Ajax Echarts data')

from ...analysis.commentCategories import Analysis as commentCategoriesAnalysis
from ...analysis.dynamicNumberOfPublisher import Analysis as dynamicNumberOfPublisherAnalysis
from ...analysis.everyMonthCommentNum import Analysis as everyMonthCommentNumAnalysis
from ...analysis.everyMonthPublishNum import Analysis as everyMonthPublishNumAnalysis
from ...analysis.proportionOfChineseAndForeignAuthors import Analysis as proportionOfChineseAndForeignAuthorsAnalysis
from ...analysis.top10Authors import Analysis as top10AuthorsAnalysis
from ...analysis.top10BookCategories import Analysis as top10BookCategoriesAnalysis
from ...analysis.top10Publisher import Analysis as top10PublisherAnalysis
from ...analysis.wordCloud import Analysis as wordCloudAnalysis
from ...analysis.multiDimensionAnalysis import MultiDimensionAnalysis
from ...analysis.trendAnalysis import TrendAnalysis
from ...analysis.authorInfluenceAnalysis import AuthorInfluenceAnalysis
from ...analysis.bookValueEvaluation import BookValueEvaluation
from ...extensions import redis_client

def safe_redis_get(key):
    try:
        return redis_client.get(key)
    except:
        return None

def safe_redis_set(key, value, ex=3600):
    try:
        redis_client.setex(key, ex, str(value))
    except:
        pass


@ns.route('/commentCategories')
class commentCategories(Resource):
    def get(self):
        """ 情感分析 """
        data = safe_redis_get('commentCategories')
        if data:
            return eval(data)
        else:
            data = {
                'errMsg': '',
                'status': True,
                'data': commentCategoriesAnalysis().getData()
            }
            safe_redis_set('commentCategories', data)
            return data


@ns.route('/dynamicNumberOfPublisher')
class dynamicNumberOfPublisher(Resource):
    def get(self):
        """ 每年作者出版数量动态变化 """
        data = safe_redis_get('dynamicNumberOfPublisher')
        if data:
            return eval(data)
        else:
            data = {
                'errMsg': '',
                'status': True,
                'data': dynamicNumberOfPublisherAnalysis().getData()
            }
            safe_redis_set('dynamicNumberOfPublisher', data)
            return data


@ns.route('/everyMonthCommentNum')
class everyMonthCommentNum(Resource):
    def get(self):
        """ 各月评论数量 """
        data = safe_redis_get('everyMonthCommentNum')
        if data:
            return eval(data)
        else:
            data = {
                'errMsg': '',
                'status': True,
                'data': everyMonthCommentNumAnalysis().getData()
            }
            safe_redis_set('everyMonthCommentNum', data)
            return data


@ns.route('/everyMonthPublishNum')
class everyMonthPublishNum(Resource):
    def get(self):
        """ 各月出版数量 """
        data = safe_redis_get('everyMonthPublishNum')
        if data:
            return eval(data)
        else:
            data = {
                'errMsg': '',
                'status': True,
                'data': everyMonthPublishNumAnalysis().getData()
            }
            safe_redis_set('everyMonthPublishNum', data)
            return data


@ns.route('/proportionOfChineseAndForeignAuthors')
class proportionOfChineseAndForeignAuthors(Resource):
    def get(self):
        """ 中外作者占比 """
        data = safe_redis_get('proportionOfChineseAndForeignAuthors')
        if data:
            return eval(data)
        else:
            data = {
                'errMsg': '',
                'status': True,
                'data': proportionOfChineseAndForeignAuthorsAnalysis().getData()
            }
            safe_redis_set('proportionOfChineseAndForeignAuthors', data)
            return data


@ns.route('/top10Authors')
class top10Authors(Resource):
    def get(self):
        """ Top10 作者出版作品总数 """
        data = safe_redis_get('top10Authors')
        if data:
            return eval(data)
        else:
            data = {
                'errMsg': '',
                'status': True,
                'data': top10AuthorsAnalysis().getData()
            }
            safe_redis_set('top10Authors', data)
            return data


@ns.route('/top10BookCategories')
class top10BookCategories(Resource):
    def get(self):
        """ TOP10 图书分类 """
        data = safe_redis_get('top10BookCategories')
        if data:
            return eval(data)
        else:
            data = {
                'errMsg': '',
                'status': True,
                'data': top10BookCategoriesAnalysis().getData()
            }
            safe_redis_set('top10BookCategories', data)
            return data


@ns.route('/top10Publisher')
class top10Publisher(Resource):
    def get(self):
        """ TOP10 出版社 """
        data = safe_redis_get('top10Publisher')
        if data:
            return eval(data)
        else:
            data = {
                'errMsg': '',
                'status': True,
                'data': top10PublisherAnalysis().getData()
            }
            safe_redis_set('top10Publisher', data)
            return data


@ns.route('/wordCloud')
class wordCloud(Resource):
    def get(self):
        """ 图书评论 """
        data = safe_redis_get('wordCloud')
        if data:
            return eval(data)
        else:
            data = {
                'errMsg': '',
                'status': True,
                'data': wordCloudAnalysis().getData()
            }
            safe_redis_set('wordCloud', data)
            return data


@ns.route('/multiDimension/filterOptions')
class MultiDimensionFilterOptions(Resource):
    def get(self):
        """ 获取多维度分析筛选选项 """
        analysis = MultiDimensionAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_filter_options()
        }


@ns.route('/multiDimension/categoryDistribution')
class MultiDimensionCategoryDistribution(Resource):
    def get(self):
        """ 多维度分析 - 分类分布 """
        category = request.args.get('category', '全部')
        year_range = request.args.get('year_range', '全部')
        score_range = request.args.get('score_range', '全部')
        
        analysis = MultiDimensionAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_category_distribution(category, year_range, score_range)
        }


@ns.route('/multiDimension/scoreDistribution')
class MultiDimensionScoreDistribution(Resource):
    def get(self):
        """ 多维度分析 - 评分分布 """
        category = request.args.get('category', '全部')
        year_range = request.args.get('year_range', '全部')
        score_range = request.args.get('score_range', '全部')
        
        analysis = MultiDimensionAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_score_distribution(category, year_range, score_range)
        }


@ns.route('/multiDimension/yearTrend')
class MultiDimensionYearTrend(Resource):
    def get(self):
        """ 多维度分析 - 年份趋势 """
        category = request.args.get('category', '全部')
        year_range = request.args.get('year_range', '全部')
        score_range = request.args.get('score_range', '全部')
        
        analysis = MultiDimensionAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_year_trend(category, year_range, score_range)
        }


@ns.route('/multiDimension/authorStats')
class MultiDimensionAuthorStats(Resource):
    def get(self):
        """ 多维度分析 - 作者统计 """
        category = request.args.get('category', '全部')
        year_range = request.args.get('year_range', '全部')
        score_range = request.args.get('score_range', '全部')
        top_n = int(request.args.get('top_n', 15))
        
        analysis = MultiDimensionAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_author_stats(category, year_range, score_range, top_n)
        }


@ns.route('/multiDimension/publisherStats')
class MultiDimensionPublisherStats(Resource):
    def get(self):
        """ 多维度分析 - 出版社统计 """
        category = request.args.get('category', '全部')
        year_range = request.args.get('year_range', '全部')
        score_range = request.args.get('score_range', '全部')
        top_n = int(request.args.get('top_n', 15))
        
        analysis = MultiDimensionAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_publisher_stats(category, year_range, score_range, top_n)
        }


@ns.route('/multiDimension/priceAnalysis')
class MultiDimensionPriceAnalysis(Resource):
    def get(self):
        """ 多维度分析 - 价格分析 """
        category = request.args.get('category', '全部')
        year_range = request.args.get('year_range', '全部')
        score_range = request.args.get('score_range', '全部')
        
        analysis = MultiDimensionAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_price_analysis(category, year_range, score_range)
        }


@ns.route('/trend/publicationByCategory')
class TrendPublicationByCategory(Resource):
    def get(self):
        """ 趋势分析 - 按分类出版趋势 """
        top_n = int(request.args.get('top_n', 10))
        
        analysis = TrendAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_publication_trend_by_category(top_n)
        }


@ns.route('/trend/authorTrend')
class TrendAuthorTrend(Resource):
    def get(self):
        """ 趋势分析 - 作者趋势 """
        top_n = int(request.args.get('top_n', 10))
        
        analysis = TrendAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_author_trend(top_n)
        }


@ns.route('/trend/scoreTrend')
class TrendScoreTrend(Resource):
    def get(self):
        """ 趋势分析 - 评分趋势 """
        analysis = TrendAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_score_trend()
        }


@ns.route('/trend/categoryGrowth')
class TrendCategoryGrowth(Resource):
    def get(self):
        """ 趋势分析 - 分类增长率 """
        top_n = int(request.args.get('top_n', 15))
        
        analysis = TrendAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_category_growth_rate(top_n)
        }


@ns.route('/trend/publisherDominance')
class TrendPublisherDominance(Resource):
    def get(self):
        """ 趋势分析 - 出版社市场占有率趋势 """
        top_n = int(request.args.get('top_n', 5))
        
        analysis = TrendAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_publisher_dominance_trend(top_n)
        }


@ns.route('/authorInfluence/network')
class AuthorInfluenceNetwork(Resource):
    def get(self):
        """ 作者影响力分析 - 关系网络图 """
        top_n = int(request.args.get('top_n', 30))
        
        analysis = AuthorInfluenceAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_author_network(top_n)
        }


@ns.route('/authorInfluence/ranking')
class AuthorInfluenceRanking(Resource):
    def get(self):
        """ 作者影响力分析 - 影响力排名 """
        top_n = int(request.args.get('top_n', 20))
        
        analysis = AuthorInfluenceAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_author_influence_ranking(top_n)
        }


@ns.route('/authorInfluence/publisherRelationship')
class AuthorInfluencePublisherRelationship(Resource):
    def get(self):
        """ 作者影响力分析 - 出版社作者关系 """
        top_n = int(request.args.get('top_n', 10))
        
        analysis = AuthorInfluenceAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_publisher_author_relationship(top_n)
        }


@ns.route('/authorInfluence/categoryDistribution')
class AuthorInfluenceCategoryDistribution(Resource):
    def get(self):
        """ 作者影响力分析 - 分类作者分布 """
        top_n = int(request.args.get('top_n', 10))
        
        analysis = AuthorInfluenceAnalysis()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_category_author_distribution(top_n)
        }


@ns.route('/bookValue/ranking')
class BookValueRanking(Resource):
    def get(self):
        """ 书籍价值评估 - 价值排名 """
        top_n = int(request.args.get('top_n', 50))
        category = request.args.get('category', None)
        
        analysis = BookValueEvaluation()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_value_ranking(top_n, category)
        }


@ns.route('/bookValue/underrated')
class BookValueUnderrated(Resource):
    def get(self):
        """ 书籍价值评估 - 被低估的书籍 """
        top_n = int(request.args.get('top_n', 20))
        
        analysis = BookValueEvaluation()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_underrated_books(top_n)
        }


@ns.route('/bookValue/controversial')
class BookValueControversial(Resource):
    def get(self):
        """ 书籍价值评估 - 热门争议书籍 """
        top_n = int(request.args.get('top_n', 20))
        
        analysis = BookValueEvaluation()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_hot_controversial_books(top_n)
        }


@ns.route('/bookValue/classic')
class BookValueClassic(Resource):
    def get(self):
        """ 书籍价值评估 - 经典书籍 """
        top_n = int(request.args.get('top_n', 20))
        
        analysis = BookValueEvaluation()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_classic_books(top_n)
        }


@ns.route('/bookValue/statistics')
class BookValueStatistics(Resource):
    def get(self):
        """ 书籍价值评估 - 统计信息 """
        analysis = BookValueEvaluation()
        return {
            'errMsg': '',
            'status': True,
            'data': analysis.get_value_statistics()
        }
