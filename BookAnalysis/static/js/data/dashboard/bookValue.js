var valueDistributionChart;
var valueChartsInitialized = false;

async function initValueCharts() {
    if (valueChartsInitialized) return;
    
    await Promise.all([
        loadValueStatistics(),
        loadValueRanking(),
        loadUnderratedBooks(),
        loadControversialBooks(),
        loadClassicBooks()
    ]);
    
    valueChartsInitialized = true;
}

async function loadValueStatistics() {
    try {
        var res = await request({ url: '/v1/data/bookValue/statistics' });
        
        if (!valueDistributionChart) {
            valueDistributionChart = echarts.init(document.getElementById('valueDistributionChart'));
        }
        
        var distribution = res.value_distribution;
        var ranges = Object.keys(distribution);
        var counts = Object.values(distribution);
        
        var option = {
            tooltip: { trigger: 'axis' },
            grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
            xAxis: { 
                type: 'category', 
                data: ranges,
                axisLabel: { color: '#fff' },
                name: '综合价值区间',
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
                data: counts,
                itemStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: '#83bff6' },
                        { offset: 0.5, color: '#188df0' },
                        { offset: 1, color: '#188df0' }
                    ]),
                    borderRadius: [5, 5, 0, 0]
                },
                label: {
                    show: true,
                    position: 'top',
                    color: '#fff',
                    formatter: '{c}'
                }
            }]
        };
        
        valueDistributionChart.setOption(option);
        window.addEventListener('resize', function() { valueDistributionChart.resize(); });
    } catch (e) {
        console.error('加载价值统计失败:', e);
    }
}

async function loadValueRanking() {
    try {
        var res = await request({ url: '/v1/data/bookValue/ranking?top_n=30' });
        
        var table = $('#valueRankingTable tbody');
        table.empty();
        
        res.rankings.forEach(function(item, idx) {
            var badgeClass = '';
            if (idx === 0) badgeClass = 'gold';
            else if (idx === 1) badgeClass = 'silver';
            else if (idx === 2) badgeClass = 'bronze';
            else badgeClass = 'other';
            
            var row = '<tr>' +
                '<td><span class="rank-badge ' + badgeClass + '">' + item.rank + '</span></td>' +
                '<td style="max-width: 150px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="' + item.name + '">' + item.name + '</td>' +
                '<td>' + item.author + '</td>' +
                '<td>' + item.score.toFixed(2) + '</td>' +
                '<td>' + formatNumber(item.evaluator) + '</td>' +
                '<td style="color: #83bff6; font-weight: bold;">' + item.total_value.toFixed(2) + '</td>' +
            '</tr>';
            table.append(row);
        });
    } catch (e) {
        console.error('加载价值排名失败:', e);
    }
}

async function loadUnderratedBooks() {
    try {
        var res = await request({ url: '/v1/data/bookValue/underrated?top_n=20' });
        
        var table = $('#underratedTable tbody');
        table.empty();
        
        res.underrated_books.forEach(function(item) {
            var yearText = item.publication_year ? item.publication_year : '-';
            var row = '<tr>' +
                '<td style="max-width: 120px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="' + item.name + '">' + item.name + '</td>' +
                '<td>' + item.author + '</td>' +
                '<td style="color: #28a745; font-weight: bold;">' + item.score.toFixed(2) + '</td>' +
                '<td style="color: #ffc107;">' + formatNumber(item.evaluator) + '</td>' +
                '<td>' + yearText + '</td>' +
                '<td style="color: #83bff6;">' + item.total_value.toFixed(2) + '</td>' +
            '</tr>';
            table.append(row);
        });
    } catch (e) {
        console.error('加载被低估书籍失败:', e);
    }
}

async function loadControversialBooks() {
    try {
        var res = await request({ url: '/v1/data/bookValue/controversial?top_n=20' });
        
        var table = $('#controversialTable tbody');
        table.empty();
        
        res.controversial_books.forEach(function(item) {
            var bonusText = item.high_activity_bonus > 0 ? '+2分' : '-';
            var row = '<tr>' +
                '<td style="max-width: 120px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="' + item.name + '">' + item.name + '</td>' +
                '<td>' + item.author + '</td>' +
                '<td style="color: #dc3545; font-weight: bold;">' + item.score.toFixed(2) + '</td>' +
                '<td style="color: #ff6b6b; font-weight: bold;">' + formatNumber(item.evaluator) + '</td>' +
                '<td style="color: #feca57;">' + bonusText + '</td>' +
            '</tr>';
            table.append(row);
        });
    } catch (e) {
        console.error('加载争议书籍失败:', e);
    }
}

async function loadClassicBooks() {
    try {
        var res = await request({ url: '/v1/data/bookValue/classic?top_n=20' });
        
        var table = $('#classicTable tbody');
        table.empty();
        
        res.classic_books.forEach(function(item) {
            var row = '<tr>' +
                '<td style="max-width: 120px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="' + item.name + '">' + item.name + '</td>' +
                '<td>' + item.author + '</td>' +
                '<td style="color: #28a745; font-weight: bold;">' + item.score.toFixed(2) + '</td>' +
                '<td>' + formatNumber(item.evaluator) + '</td>' +
                '<td>' + item.publication_year + '</td>' +
                '<td style="color: #1dd1a1; font-weight: bold;">' + item.years_since_publication + '年</td>' +
            '</tr>';
            table.append(row);
        });
    } catch (e) {
        console.error('加载经典书籍失败:', e);
    }
}

function formatNumber(num) {
    if (!num) return '-';
    if (num >= 10000) {
        return (num / 10000).toFixed(1) + '万';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'k';
    }
    return num;
}
