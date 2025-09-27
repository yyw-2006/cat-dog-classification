/**
 * 统计分析页面功能
 */

let typeChart, trendChart, confidenceChart, timeChart;

// 页面加载时执行
document.addEventListener('DOMContentLoaded', () => {
    loadStatistics();
});

// 加载统计数据
async function loadStatistics() {
    const period = document.getElementById('periodSelect').value;
    
    try {
        Utils.showLoading('正在加载统计数据...');
        
        const response = await Utils.request(`${API_BASE_URL}/stats?days=${period}`);
        
        if (response.success) {
            updateStatCards(response.overall_stats);
            updateCharts(response);
            updateDetailTable(response.daily_trends);
        } else {
            Utils.showError('加载统计数据失败');
        }
        
    } catch (error) {
        console.error('加载统计失败:', error);
        Utils.showError('加载统计数据失败');
    } finally {
        Utils.hideLoading();
    }
}

// 更新统计卡片
function updateStatCards(stats) {
    document.getElementById('totalPredictions').textContent = stats.total_predictions || 0;
    document.getElementById('avgConfidence').textContent = Utils.formatConfidence(stats.avg_confidence || 0);
    document.getElementById('avgTime').textContent = Utils.formatTime(stats.avg_processing_time || 0);
    
    // 计算准确率（这里简单用置信度代替）
    const accuracy = stats.avg_confidence || 0;
    document.getElementById('accuracy').textContent = Utils.formatConfidence(accuracy);
}

// 更新图表
function updateCharts(data) {
    updateTypeChart(data.overall_stats);
    updateTrendChart(data.daily_trends);
    updateConfidenceChart(data.confidence_distribution);
    updateTimeChart(data.daily_trends);
}

// 更新类型分布图表
function updateTypeChart(stats) {
    const ctx = document.getElementById('typeChart').getContext('2d');
    
    if (typeChart) {
        typeChart.destroy();
    }
    
    typeChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['猫咪', '狗狗'],
            datasets: [{
                data: [stats.cat_predictions || 0, stats.dog_predictions || 0],
                backgroundColor: ['#FF6B6B', '#4ECDC4']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
}

// 更新趋势图表
function updateTrendChart(dailyData) {
    const ctx = document.getElementById('trendChart').getContext('2d');
    
    if (trendChart) {
        trendChart.destroy();
    }
    
    const labels = dailyData.map(item => new Date(item.date).toLocaleDateString());
    const data = dailyData.map(item => item.total_predictions);
    
    trendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: '识别次数',
                data: data,
                borderColor: '#4ECDC4',
                backgroundColor: 'rgba(78, 205, 196, 0.1)',
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// 更新置信度分布图表
function updateConfidenceChart(distribution) {
    const ctx = document.getElementById('confidenceChart').getContext('2d');
    
    if (confidenceChart) {
        confidenceChart.destroy();
    }
    
    confidenceChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['高(>90%)', '中(70-90%)', '低(<70%)'],
            datasets: [{
                label: '数量',
                data: [
                    distribution.high_confidence || 0,
                    distribution.medium_confidence || 0,
                    distribution.low_confidence || 0
                ],
                backgroundColor: ['#2ECC71', '#F39C12', '#E74C3C']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// 更新响应时间图表
function updateTimeChart(dailyData) {
    const ctx = document.getElementById('timeChart').getContext('2d');
    
    if (timeChart) {
        timeChart.destroy();
    }
    
    const labels = dailyData.map(item => new Date(item.date).toLocaleDateString());
    const data = dailyData.map(item => item.avg_processing_time || 0);
    
    timeChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: '平均时间(秒)',
                data: data,
                borderColor: '#FF6B6B',
                backgroundColor: 'rgba(255, 107, 107, 0.1)',
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// 更新详细统计表格
function updateDetailTable(dailyData) {
    const tbody = document.getElementById('statsTableBody');
    
    if (!dailyData || dailyData.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6">暂无数据</td></tr>';
        return;
    }
    
    const html = dailyData.map(item => `
        <tr>
            <td>${new Date(item.date).toLocaleDateString()}</td>
            <td>${item.total_predictions || 0}</td>
            <td>${item.cat_predictions || 0}</td>
            <td>${item.dog_predictions || 0}</td>
            <td>${Utils.formatConfidence(item.avg_confidence || 0)}</td>
            <td>${Utils.formatTime(item.avg_processing_time || 0)}</td>
        </tr>
    `).join('');
    
    tbody.innerHTML = html;
}

// 导出报告
async function exportReport() {
    try {
        Utils.showLoading('正在生成报告...');
        
        const period = document.getElementById('periodSelect').value;
        const response = await Utils.request(`${API_BASE_URL}/export?days=${period}`);
        
        if (response.success) {
            const filename = `statistics_report_${Date.now()}.json`;
            Utils.downloadJSON(response.report, filename);
            Utils.showSuccess('报告已导出');
        } else {
            Utils.showError('导出报告失败');
        }
        
    } catch (error) {
        console.error('导出失败:', error);
        Utils.showError('导出报告失败');
    } finally {
        Utils.hideLoading();
    }
}