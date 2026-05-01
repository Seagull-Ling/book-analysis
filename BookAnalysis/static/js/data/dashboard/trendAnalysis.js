var categoryTrendChart, authorTrendChart, scoreTrendChart;
var trendChartsInitialized = false;

async function initTrendCharts() {
    if (trendChartsInitialized) return;
    
    await Promise.all([
        loadCategoryTrend(),
        loadAuthorTrend(),
        loadScoreTrend(),
        loadCategoryGrowth()
    ]);
    
    trendChartsInitialized = true;
}

async function loadCategoryTrend() {
    try {
        var res = await request({ url: '/v1/data/trend/publicationByCategory?top_n=8' });
        
        if (!categoryTrendChart) {
            categoryTrendChart = echarts.init(document.getElementById('categoryTrendChart'));
        }
        
        var allYears = res.years.slice();
        var predictionYears = res.trends[0] ? res.trends[0].prediction_years : [];
        var combinedYears = allYears.concat(predictionYears);
        
        var colors = ['#83bff6', '#ff6b6b', '#1dd1a1', '#feca57', '#5f27cd', '#ff9ff3', '#54a0ff', '#5f27cd'];
        
        var series = [];
        res.trends.forEach(function(trend, idx) {
            var historicalData = trend.data.slice();
            var lastValue = historicalData[historicalData.length - 1] || 0;
            var predictionData = new Array(allYears.length).fill(null);
            predictionData = predictionData.concat(trend.predictions);
            
            series.push({
                name: trend.category,
                type: 'line',
                data: historicalData,
                lineStyle: { color: colors[idx % colors.length], width: 2 },
                itemStyle: { color: colors[idx % colors.length] },
                smooth: true
            });
            
            if (trend.predictions && trend.predictions.length > 0) {
                var predictionSeries = historicalData.slice();
                predictionSeries.push(null);
                predictionSeries = predictionSeries.concat(trend.predictions);
                
                series.push({
                    name: trend.category + ' (预测)',
                    type: 'line',
                    data: new Array(allYears.length).fill(null).concat([lastValue]).concat(trend.predictions),
                    lineStyle: { color: colors[idx % colors.length], width: 2, type: 'dashed' },
                    itemStyle: { color: colors[idx % colors.length] },
                    symbol: 'diamond'
                });
            }
        });
        
        var option = {
            tooltip: { trigger: 'axis' },
            legend: { 
                top: '3%', 
                textStyle: { color: '#fff' },
                type: 'scroll'
            },
            grid: { left: '3%', right: '4%', bottom: '3%', top: '15%', containLabel: true },
            xAxis: { 
                type: 'category', 
                data: combinedYears,
                axisLabel: { color: '#fff' },
                axisPointer: { lineStyle: { color: '#83bff6' } }
            },
            yAxis: { 
                type: 'value', 
                axisLabel: { color: '#fff' },
                name: '出版数量',
                nameTextStyle: { color: '#fff' }
            },
            series: series
        };
        
        categoryTrendChart.setOption(option);
        window.addEventListener('resize', function() { categoryTrendChart.resize(); });
    } catch (e) {
        console.error('加载分类趋势失败:', e);
    }
}

async function loadAuthorTrend() {
    try {
        var res = await request({ url: '/v1/data/trend/authorTrend?top_n=10' });
        
        if (!authorTrendChart) {
            authorTrendChart = echarts.init(document.getElementById('authorTrendChart'));
        }
        
        var authorData = res.trends.map(function(t) {
            var color;
            if (t.trend_direction === 'rising') {
                color = '#28a745';
            } else if (t.trend_direction === 'declining') {
                color = '#dc3545';
            } else {
                color = '#6c757d';
            }
            return {
                name: t.author,
                value: t.total_books,
                itemStyle: { color: color },
                trend_direction: t.trend_direction
            };
        });
        
        var option = {
            tooltip: { 
                trigger: 'item',
                formatter: function(params) {
                    var direction = params.data.trend_direction;
                    var dirText = '';
                    if (direction === 'rising') dirText = '↑ 上升趋势';
                    else if (direction === 'declining') dirText = '↓ 下降趋势';
                    else dirText = '→ 稳定';
                    return params.name + '<br/>出版书籍: ' + params.value + '本<br/>' + dirText;
                }
            },
            grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
            xAxis: { 
                type: 'category', 
                data: authorData.map(function(d) { return d.name; }),
                axisLabel: { color: '#fff', rotate: 30 }
            },
            yAxis: { 
                type: 'value', 
                axisLabel: { color: '#fff' },
                name: '出版书籍数',
                nameTextStyle: { color: '#fff' }
            },
            series: [{
                name: '出版书籍',
                type: 'bar',
                data: authorData,
                itemStyle: {
                    borderRadius: [5, 5, 0, 0]
                }
            }]
        };
        
        authorTrendChart.setOption(option);
        window.addEventListener('resize', function() { authorTrendChart.resize(); });
    } catch (e) {
        console.error('加载作者趋势失败:', e);
    }
}

async function loadScoreTrend() {
    try {
        var res = await request({ url: '/v1/data/trend/scoreTrend' });
        
        if (!scoreTrendChart) {
            scoreTrendChart = echarts.init(document.getElementById('scoreTrendChart'));
        }
        
        var allYears = res.years.concat(res.prediction_years);
        var avgScores = res.avg_scores.slice();
        var predictions = res.predictions.slice();
        
        var option = {
            tooltip: { trigger: 'axis' },
            legend: { 
                top: '3%', 
                textStyle: { color: '#fff' },
                data: ['实际平均评分', '趋势平滑', '预测评分']
            },
            grid: { left: '3%', right: '4%', bottom: '3%', top: '12%', containLabel: true },
            xAxis: { 
                type: 'category', 
                data: allYears,
                axisLabel: { color: '#fff' }
            },
            yAxis: { 
                type: 'value', 
                min: 5,
                max: 10,
                axisLabel: { color: '#fff' },
                name: '平均评分',
                nameTextStyle: { color: '#fff' }
            },
            series: [
                {
                    name: '实际平均评分',
                    type: 'line',
                    data: avgScores,
                    lineStyle: { color: '#83bff6', width: 2 },
                    itemStyle: { color: '#83bff6' },
                    smooth: true
                },
                {
                    name: '趋势平滑',
                    type: 'line',
                    data: res.smoothed_scores,
                    lineStyle: { color: '#1dd1a1', width: 2, type: 'dashed' },
                    itemStyle: { color: '#1dd1a1' },
                    smooth: true
                },
                {
                    name: '预测评分',
                    type: 'line',
                    data: new Array(res.years.length).fill(null).concat([avgScores[avgScores.length - 1]]).concat(predictions),
                    lineStyle: { color: '#ff6b6b', width: 2, type: 'dotted' },
                    itemStyle: { color: '#ff6b6b' },
                    symbol: 'diamond'
                }
            ]
        };
        
        scoreTrendChart.setOption(option);
        window.addEventListener('resize', function() { scoreTrendChart.resize(); });
    } catch (e) {
        console.error('加载评分趋势失败:', e);
    }
}

async function loadCategoryGrowth() {
    try {
        var res = await request({ url: '/v1/data/trend/categoryGrowth?top_n=10' });
        
        var growingTable = $('#growingCategoriesTable tbody');
        growingTable.empty();
        res.growing.forEach(function(item, idx) {
            var row = '<tr>' +
                '<td><span class="rank-badge ' + (idx < 3 ? ['gold', 'silver', 'bronze'][idx] : 'other') + '">' + (idx + 1) + '</span></td>' +
                '<td>' + item.category + '</td>' +
                '<td>' + item.total_books + '</td>' +
                '<td style="color: ' + (item.growth_rate >= 0 ? '#28a745' : '#dc3545') + ';">' + 
                    (item.growth_rate >= 0 ? '+' : '') + item.growth_rate.toFixed(2) + '%' + 
                '</td>' +
                '<td>' + item.early_count + '</td>' +
                '<td>' + item.late_count + '</td>' +
            '</tr>';
            growingTable.append(row);
        });
        
        var decliningTable = $('#decliningCategoriesTable tbody');
        decliningTable.empty();
        res.declining.forEach(function(item, idx) {
            var row = '<tr>' +
                '<td><span class="rank-badge ' + (idx < 3 ? ['gold', 'silver', 'bronze'][idx] : 'other') + '">' + (idx + 1) + '</span></td>' +
                '<td>' + item.category + '</td>' +
                '<td>' + item.total_books + '</td>' +
                '<td style="color: ' + (item.growth_rate >= 0 ? '#28a745' : '#dc3545') + ';">' + 
                    (item.growth_rate >= 0 ? '+' : '') + item.growth_rate.toFixed(2) + '%' + 
                '</td>' +
                '<td>' + item.early_count + '</td>' +
                '<td>' + item.late_count + '</td>' +
            '</tr>';
            decliningTable.append(row);
        });
    } catch (e) {
        console.error('加载分类增长率失败:', e);
    }
}
