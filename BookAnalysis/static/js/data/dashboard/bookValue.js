var valueDistributionChart;
var valueChartsInitialized = false;

function safeNumber(val, defaultValue) {
    if (val === null || val === undefined || isNaN(val)) {
        return defaultValue;
    }
    return Number(val);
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

async function initValueCharts() {
    console.log('initValueCharts called, valueChartsInitialized:', valueChartsInitialized);
    
    if (valueChartsInitialized) {
        console.log('Already initialized, skipping');
        return;
    }
    
    try {
        console.log('Loading all value charts...');
        
        await Promise.all([
            loadValueStatistics(),
            loadValueRanking(),
            loadUnderratedBooks(),
            loadControversialBooks(),
            loadClassicBooks()
        ]);
        
        valueChartsInitialized = true;
        console.log('All value charts loaded successfully');
        
    } catch (e) {
        console.error('Error in initValueCharts:', e);
    }
}

async function loadValueStatistics() {
    try {
        console.log('Loading value statistics...');
        var res = await request({ url: '/v1/data/bookValue/statistics' });
        console.log('Value statistics response:', res);
        
        if (!res) {
            console.error('No response from value statistics API');
            return;
        }
        
        if (!valueDistributionChart) {
            valueDistributionChart = echarts.init(document.getElementById('valueDistributionChart'));
        }
        
        var distribution = res.value_distribution;
        if (!distribution) {
            console.error('No value_distribution in response');
            return;
        }
        
        var ranges = Object.keys(distribution);
        var counts = Object.values(distribution);
        
        console.log('Ranges:', ranges);
        console.log('Counts:', counts);
        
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
        console.log('Value distribution chart loaded');
        
    } catch (e) {
        console.error('加载价值统计失败:', e);
    }
}

async function loadValueRanking() {
    try {
        console.log('Loading value ranking...');
        var res = await request({ url: '/v1/data/bookValue/ranking?top_n=30' });
        console.log('Value ranking response:', res);
        
        if (!res) {
            console.error('No response from value ranking API');
            return;
        }
        
        var rankings = res.rankings;
        if (!rankings || !rankings.length) {
            console.error('No rankings data in response');
            return;
        }
        
        console.log('Rankings count:', rankings.length);
        console.log('First ranking:', rankings[0]);
        
        var table = $('#valueRankingTable tbody');
        table.empty();
        
        rankings.forEach(function(item, idx) {
            var badgeClass = '';
            if (idx === 0) badgeClass = 'gold';
            else if (idx === 1) badgeClass = 'silver';
            else if (idx === 2) badgeClass = 'bronze';
            else badgeClass = 'other';
            
            var rank = safeNumber(item.rank, idx + 1);
            var name = item.name || '-';
            var author = item.author || '-';
            var score = safeNumber(item.score, 0);
            var evaluator = safeNumber(item.evaluator, 0);
            var total_value = safeNumber(item.total_value, 0);
            
            var row = '<tr>' +
                '<td><span class="rank-badge ' + badgeClass + '">' + rank + '</span></td>' +
                '<td style="max-width: 150px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="' + name + '">' + name + '</td>' +
                '<td>' + author + '</td>' +
                '<td>' + score.toFixed(2) + '</td>' +
                '<td>' + formatNumber(evaluator) + '</td>' +
                '<td style="color: #83bff6; font-weight: bold;">' + total_value.toFixed(2) + '</td>' +
            '</tr>';
            table.append(row);
        });
        
        console.log('Value ranking table loaded with', rankings.length, 'rows');
        
    } catch (e) {
        console.error('加载价值排名失败:', e);
    }
}

async function loadUnderratedBooks() {
    try {
        console.log('Loading underrated books...');
        var res = await request({ url: '/v1/data/bookValue/underrated?top_n=20' });
        console.log('Underrated books response:', res);
        
        if (!res) {
            console.error('No response from underrated books API');
            return;
        }
        
        var underrated_books = res.underrated_books;
        if (!underrated_books || !underrated_books.length) {
            console.error('No underrated_books in response');
            return;
        }
        
        var table = $('#underratedTable tbody');
        table.empty();
        
        underrated_books.forEach(function(item) {
            var yearText = item.publication_year ? item.publication_year : '-';
            var row = '<tr>' +
                '<td style="max-width: 120px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="' + (item.name || '') + '">' + (item.name || '-') + '</td>' +
                '<td>' + (item.author || '-') + '</td>' +
                '<td style="color: #28a745; font-weight: bold;">' + safeNumber(item.score, 0).toFixed(2) + '</td>' +
                '<td style="color: #ffc107;">' + formatNumber(item.evaluator) + '</td>' +
                '<td>' + yearText + '</td>' +
                '<td style="color: #83bff6;">' + safeNumber(item.total_value, 0).toFixed(2) + '</td>' +
            '</tr>';
            table.append(row);
        });
        
        console.log('Underrated books table loaded with', underrated_books.length, 'rows');
        
    } catch (e) {
        console.error('加载被低估书籍失败:', e);
    }
}

async function loadControversialBooks() {
    try {
        console.log('Loading controversial books...');
        var res = await request({ url: '/v1/data/bookValue/controversial?top_n=20' });
        console.log('Controversial books response:', res);
        
        if (!res) {
            console.error('No response from controversial books API');
            return;
        }
        
        var controversial_books = res.controversial_books;
        if (!controversial_books || !controversial_books.length) {
            console.error('No controversial_books in response');
            return;
        }
        
        var table = $('#controversialTable tbody');
        table.empty();
        
        controversial_books.forEach(function(item) {
            var bonusText = item.high_activity_bonus > 0 ? '+2分' : '-';
            var row = '<tr>' +
                '<td style="max-width: 120px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="' + (item.name || '') + '">' + (item.name || '-') + '</td>' +
                '<td>' + (item.author || '-') + '</td>' +
                '<td style="color: #dc3545; font-weight: bold;">' + safeNumber(item.score, 0).toFixed(2) + '</td>' +
                '<td style="color: #ff6b6b; font-weight: bold;">' + formatNumber(item.evaluator) + '</td>' +
                '<td style="color: #feca57;">' + bonusText + '</td>' +
            '</tr>';
            table.append(row);
        });
        
        console.log('Controversial books table loaded with', controversial_books.length, 'rows');
        
    } catch (e) {
        console.error('加载争议书籍失败:', e);
    }
}

async function loadClassicBooks() {
    try {
        console.log('Loading classic books...');
        var res = await request({ url: '/v1/data/bookValue/classic?top_n=20' });
        console.log('Classic books response:', res);
        
        if (!res) {
            console.error('No response from classic books API');
            return;
        }
        
        var classic_books = res.classic_books;
        if (!classic_books || !classic_books.length) {
            console.error('No classic_books in response');
            return;
        }
        
        console.log('Classic books count:', classic_books.length);
        console.log('First classic book:', classic_books[0]);
        
        var table = $('#classicTable tbody');
        table.empty();
        
        classic_books.forEach(function(item) {
            var row = '<tr>' +
                '<td style="max-width: 120px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="' + (item.name || '') + '">' + (item.name || '-') + '</td>' +
                '<td>' + (item.author || '-') + '</td>' +
                '<td style="color: #28a745; font-weight: bold;">' + safeNumber(item.score, 0).toFixed(2) + '</td>' +
                '<td>' + formatNumber(item.evaluator) + '</td>' +
                '<td>' + (item.publication_year || '-') + '</td>' +
                '<td style="color: #1dd1a1; font-weight: bold;">' + (item.years_since_publication || '-') + '年</td>' +
            '</tr>';
            table.append(row);
        });
        
        console.log('Classic books table loaded with', classic_books.length, 'rows');
        
    } catch (e) {
        console.error('加载经典书籍失败:', e);
    }
}
