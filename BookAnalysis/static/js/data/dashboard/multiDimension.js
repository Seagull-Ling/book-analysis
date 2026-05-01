var categoryDistChart, scoreDistChart, yearTrendChart, priceDistChart, authorStatsChart, publisherStatsChart;
var filterOptionsLoaded = false;

async function initMultiDimensionCharts() {
    if (!filterOptionsLoaded) {
        await loadFilterOptions();
    }
    
    await refreshMultiDimensionCharts();
}

async function loadFilterOptions() {
    try {
        var res = await request({ url: '/v1/data/multiDimension/filterOptions' });
        
        var categorySelect = $('#filterCategory');
        categorySelect.empty().append('<option value="全部">全部</option>');
        res.categories.forEach(function(cat) {
            categorySelect.append('<option value="' + cat + '">' + cat + '</option>');
        });
        
        var yearSelect = $('#filterYear');
        yearSelect.empty().append('<option value="全部">全部</option>');
        res.year_ranges.forEach(function(year) {
            yearSelect.append('<option value="' + year + '">' + year + '</option>');
        });
        
        filterOptionsLoaded = true;
    } catch (e) {
        console.error('加载筛选选项失败:', e);
    }
}

async function refreshMultiDimensionCharts() {
    var category = $('#filterCategory').val();
    var year_range = $('#filterYear').val();
    var score_range = $('#filterScore').val();
    
    var params = '?category=' + encodeURIComponent(category) + 
                 '&year_range=' + encodeURIComponent(year_range) + 
                 '&score_range=' + encodeURIComponent(score_range);
    
    await Promise.all([
        loadCategoryDistribution(params),
        loadScoreDistribution(params),
        loadYearTrend(params),
        loadPriceAnalysis(params),
        loadAuthorStats(params),
        loadPublisherStats(params)
    ]);
}

async function loadCategoryDistribution(params) {
    try {
        var res = await request({ url: '/v1/data/multiDimension/categoryDistribution' + params });
        
        if (!categoryDistChart) {
            categoryDistChart = echarts.init(document.getElementById('categoryDistChart'));
        }
        
        var option = {
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
            xAxis: { 
                type: 'category', 
                data: res.categories,
                axisLabel: { color: '#fff', rotate: 30 }
            },
            yAxis: { 
                type: 'value', 
                axisLabel: { color: '#fff' },
                name: '书籍数量',
                nameTextStyle: { color: '#fff' }
            },
            series: [{
                name: '书籍数量',
                type: 'bar',
                data: res.counts,
                itemStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: '#83bff6' },
                        { offset: 0.5, color: '#188df0' },
                        { offset: 1, color: '#188df0' }
                    ])
                }
            }]
        };
        
        categoryDistChart.setOption(option);
        window.addEventListener('resize', function() { categoryDistChart.resize(); });
    } catch (e) {
        console.error('加载分类分布失败:', e);
    }
}

async function loadScoreDistribution(params) {
    try {
        var res = await request({ url: '/v1/data/multiDimension/scoreDistribution' + params });
        
        if (!scoreDistChart) {
            scoreDistChart = echarts.init(document.getElementById('scoreDistChart'));
        }
        
        var option = {
            tooltip: { trigger: 'item' },
            legend: { 
                top: '5%', 
                textStyle: { color: '#fff' }
            },
            series: [{
                name: '评分分布',
                type: 'pie',
                radius: ['40%', '70%'],
                avoidLabelOverlap: false,
                itemStyle: {
                    borderRadius: 10,
                    borderColor: '#1a1a2e',
                    borderWidth: 2
                },
                label: { show: false },
                emphasis: {
                    label: { show: true, fontSize: 14, fontWeight: 'bold' }
                },
                labelLine: { show: false },
                data: res.score_ranges.map(function(range, idx) {
                    var colors = ['#ff6b6b', '#feca57', '#48dbfb', '#1dd1a1', '#5f27cd'];
                    return {
                        value: res.counts[idx],
                        name: range + '分',
                        itemStyle: { color: colors[idx % colors.length] }
                    };
                })
            }]
        };
        
        scoreDistChart.setOption(option);
        window.addEventListener('resize', function() { scoreDistChart.resize(); });
    } catch (e) {
        console.error('加载评分分布失败:', e);
    }
}

async function loadYearTrend(params) {
    try {
        var res = await request({ url: '/v1/data/multiDimension/yearTrend' + params });
        
        if (!yearTrendChart) {
            yearTrendChart = echarts.init(document.getElementById('yearTrendChart'));
        }
        
        var option = {
            tooltip: { trigger: 'axis' },
            grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
            xAxis: { 
                type: 'category', 
                data: res.years,
                axisLabel: { color: '#fff' }
            },
            yAxis: { 
                type: 'value', 
                axisLabel: { color: '#fff' },
                name: '出版数量',
                nameTextStyle: { color: '#fff' }
            },
            series: [{
                name: '出版数量',
                type: 'line',
                smooth: true,
                data: res.counts,
                areaStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: 'rgba(131, 191, 246, 0.5)' },
                        { offset: 1, color: 'rgba(131, 191, 246, 0.05)' }
                    ])
                },
                lineStyle: { color: '#83bff6', width: 2 }
            }]
        };
        
        yearTrendChart.setOption(option);
        window.addEventListener('resize', function() { yearTrendChart.resize(); });
    } catch (e) {
        console.error('加载年份趋势失败:', e);
    }
}

async function loadPriceAnalysis(params) {
    try {
        var res = await request({ url: '/v1/data/multiDimension/priceAnalysis' + params });
        
        if (!priceDistChart) {
            priceDistChart = echarts.init(document.getElementById('priceDistChart'));
        }
        
        var option = {
            tooltip: { trigger: 'axis' },
            grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
            xAxis: { 
                type: 'category', 
                data: res.price_ranges,
                axisLabel: { color: '#fff' },
                name: '价格区间(元)',
                nameTextStyle: { color: '#fff' }
            },
            yAxis: { 
                type: 'value', 
                axisLabel: { color: '#fff' },
                name: '书籍数量',
                nameTextStyle: { color: '#fff' }
            },
            series: [{
                name: '书籍数量',
                type: 'bar',
                data: res.counts,
                itemStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: '#1dd1a1' },
                        { offset: 1, color: '#10ac84' }
                    ])
                }
            }]
        };
        
        priceDistChart.setOption(option);
        window.addEventListener('resize', function() { priceDistChart.resize(); });
    } catch (e) {
        console.error('加载价格分析失败:', e);
    }
}

async function loadAuthorStats(params) {
    try {
        var res = await request({ url: '/v1/data/multiDimension/authorStats' + params + '&top_n=10' });
        
        if (!authorStatsChart) {
            authorStatsChart = echarts.init(document.getElementById('authorStatsChart'));
        }
        
        var option = {
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            legend: { 
                top: '5%', 
                textStyle: { color: '#fff' },
                data: ['书籍数', '平均评分']
            },
            grid: { left: '3%', right: '4%', bottom: '3%', top: '15%', containLabel: true },
            xAxis: { 
                type: 'category', 
                data: res.authors,
                axisLabel: { color: '#fff', rotate: 30 }
            },
            yAxis: [
                { 
                    type: 'value', 
                    name: '书籍数量',
                    axisLabel: { color: '#fff' },
                    nameTextStyle: { color: '#fff' }
                },
                { 
                    type: 'value', 
                    name: '评分',
                    min: 0,
                    max: 10,
                    axisLabel: { color: '#fff' },
                    nameTextStyle: { color: '#fff' }
                }
            ],
            series: [
                {
                    name: '书籍数',
                    type: 'bar',
                    data: res.book_counts,
                    itemStyle: { color: '#83bff6' }
                },
                {
                    name: '平均评分',
                    type: 'line',
                    yAxisIndex: 1,
                    data: res.avg_scores,
                    itemStyle: { color: '#ff6b6b' },
                    lineStyle: { width: 2 }
                }
            ]
        };
        
        authorStatsChart.setOption(option);
        window.addEventListener('resize', function() { authorStatsChart.resize(); });
    } catch (e) {
        console.error('加载作者统计失败:', e);
    }
}

async function loadPublisherStats(params) {
    try {
        var res = await request({ url: '/v1/data/multiDimension/publisherStats' + params + '&top_n=10' });
        
        if (!publisherStatsChart) {
            publisherStatsChart = echarts.init(document.getElementById('publisherStatsChart'));
        }
        
        var option = {
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            legend: { 
                top: '5%', 
                textStyle: { color: '#fff' },
                data: ['书籍数', '平均评分']
            },
            grid: { left: '3%', right: '4%', bottom: '3%', top: '15%', containLabel: true },
            xAxis: { 
                type: 'category', 
                data: res.publishers,
                axisLabel: { color: '#fff', rotate: 30 }
            },
            yAxis: [
                { 
                    type: 'value', 
                    name: '书籍数量',
                    axisLabel: { color: '#fff' },
                    nameTextStyle: { color: '#fff' }
                },
                { 
                    type: 'value', 
                    name: '评分',
                    min: 0,
                    max: 10,
                    axisLabel: { color: '#fff' },
                    nameTextStyle: { color: '#fff' }
                }
            ],
            series: [
                {
                    name: '书籍数',
                    type: 'bar',
                    data: res.book_counts,
                    itemStyle: { color: '#1dd1a1' }
                },
                {
                    name: '平均评分',
                    type: 'line',
                    yAxisIndex: 1,
                    data: res.avg_scores,
                    itemStyle: { color: '#feca57' },
                    lineStyle: { width: 2 }
                }
            ]
        };
        
        publisherStatsChart.setOption(option);
        window.addEventListener('resize', function() { publisherStatsChart.resize(); });
    } catch (e) {
        console.error('加载出版社统计失败:', e);
    }
}
