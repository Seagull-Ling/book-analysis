var networkChart;
var influenceChartsInitialized = false;

async function initInfluenceCharts() {
    if (influenceChartsInitialized) return;
    
    await Promise.all([
        loadNetworkChart(),
        loadAuthorRanking()
    ]);
    
    influenceChartsInitialized = true;
}

async function loadNetworkChart() {
    try {
        var res = await request({ url: '/v1/data/authorInfluence/network?top_n=25' });
        
        if (!networkChart) {
            networkChart = echarts.init(document.getElementById('networkChart'));
        }
        
        var nodeColorMap = {
            'author': '#83bff6',
            'publisher': '#188df0',
            'category': '#28a745'
        };
        
        var nodes = res.nodes.map(function(node) {
            return {
                id: node.id,
                name: node.name,
                symbolSize: node.symbolSize,
                category: node.type,
                itemStyle: {
                    color: nodeColorMap[node.type]
                },
                label: {
                    show: node.symbolSize > 30
                }
            };
        });
        
        var categories = res.categories.map(function(cat) {
            return {
                name: cat.name
            };
        });
        
        var links = res.edges.map(function(edge) {
            return {
                source: edge.source,
                target: edge.target,
                value: edge.value,
                lineStyle: {
                    width: Math.min(5, Math.max(1, edge.value / 2))
                }
            };
        });
        
        var option = {
            tooltip: {
                trigger: 'item',
                formatter: function(params) {
                    if (params.dataType === 'node') {
                        var data = params.data;
                        var info = data.name + '<br/>';
                        if (data.type === 'author') {
                            info += '类型: 作者<br/>';
                            info += '书籍数: ' + (data.book_count || 0) + '<br/>';
                            info += '平均评分: ' + (data.avg_score || 0) + '<br/>';
                            info += '影响力得分: ' + (data.influence_score || 0);
                        } else if (data.type === 'publisher') {
                            info += '类型: 出版社<br/>';
                            info += '书籍数: ' + (data.book_count || 0) + '<br/>';
                            info += '合作作者数: ' + (data.author_count || 0);
                        } else {
                            info += '类型: 分类<br/>';
                            info += '书籍数: ' + (data.book_count || 0) + '<br/>';
                            info += '涉及作者数: ' + (data.author_count || 0);
                        }
                        return info;
                    } else {
                        return '连接强度: ' + params.value;
                    }
                }
            },
            animationDuration: 1500,
            animationEasingUpdate: 'quinticInOut',
            series: [{
                type: 'graph',
                layout: 'force',
                data: nodes,
                links: links,
                categories: categories,
                roam: true,
                label: {
                    position: 'right',
                    formatter: '{b}',
                    color: '#fff'
                },
                lineStyle: {
                    color: 'source',
                    curveness: 0.3,
                    opacity: 0.6
                },
                emphasis: {
                    focus: 'adjacency',
                    lineStyle: {
                        width: 6
                    }
                },
                force: {
                    repulsion: 400,
                    edgeLength: [50, 200],
                    gravity: 0.1
                }
            }]
        };
        
        networkChart.setOption(option);
        window.addEventListener('resize', function() { networkChart.resize(); });
    } catch (e) {
        console.error('加载网络图失败:', e);
    }
}

async function loadAuthorRanking() {
    try {
        var res = await request({ url: '/v1/data/authorInfluence/ranking?top_n=30' });
        
        var table = $('#authorRankingTable tbody');
        table.empty();
        
        res.rankings.forEach(function(item, idx) {
            var badgeClass = '';
            if (idx === 0) badgeClass = 'gold';
            else if (idx === 1) badgeClass = 'silver';
            else if (idx === 2) badgeClass = 'bronze';
            else badgeClass = 'other';
            
            var row = '<tr>' +
                '<td><span class="rank-badge ' + badgeClass + '">' + item.rank + '</span></td>' +
                '<td style="font-weight: bold;">' + item.author + '</td>' +
                '<td>' + item.book_count + '</td>' +
                '<td>' + item.avg_score.toFixed(2) + '</td>' +
                '<td>' + formatNumber(item.total_evaluators) + '</td>' +
                '<td>' + item.publisher_count + '</td>' +
                '<td>' + item.category_count + '</td>' +
                '<td style="color: #83bff6; font-weight: bold;">' + item.influence_score.toFixed(2) + '</td>' +
            '</tr>';
            table.append(row);
        });
    } catch (e) {
        console.error('加载作者排名失败:', e);
    }
}

function formatNumber(num) {
    if (num >= 10000) {
        return (num / 10000).toFixed(1) + '万';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'k';
    }
    return num;
}
