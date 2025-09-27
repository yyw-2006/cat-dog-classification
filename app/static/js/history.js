/**
 * 历史记录页面功能
 */

let currentPage = 0;
const itemsPerPage = 20;
let totalItems = 0;

// 页面加载时执行
document.addEventListener('DOMContentLoaded', () => {
    loadHistory();
});

// 加载历史记录
async function loadHistory() {
    const filterDays = document.getElementById('filterDays').value;
    const filterPrediction = document.getElementById('filterPrediction').value;
    
    try {
        Utils.showLoading('正在加载历史记录...');
        
        const params = new URLSearchParams({
            limit: itemsPerPage,
            offset: currentPage * itemsPerPage,
            days: filterDays
        });
        
        if (filterPrediction) {
            params.append('prediction', filterPrediction);
        }
        
        const response = await Utils.request(`${API_BASE_URL}/history?${params}`);
        
        if (response.success) {
            displayHistory(response.data);
            updatePagination(response.pagination);
        } else {
            showEmptyState();
        }
        
    } catch (error) {
        console.error('加载历史记录失败:', error);
        Utils.showError('加载历史记录失败');
        showEmptyState();
    } finally {
        Utils.hideLoading();
    }
}

// 显示历史记录
function displayHistory(data) {
    const historyItems = document.getElementById('historyItems');
    const loadingPlaceholder = document.getElementById('loadingPlaceholder');
    const emptyPlaceholder = document.getElementById('emptyPlaceholder');
    
    loadingPlaceholder.style.display = 'none';
    
    if (!data || data.length === 0) {
        emptyPlaceholder.style.display = 'block';
        historyItems.innerHTML = '';
        return;
    }
    
    emptyPlaceholder.style.display = 'none';
    
    // 创建历史记录项HTML
    const html = data.map(item => createHistoryItemHTML(item)).join('');
    historyItems.innerHTML = html;
}

// 创建历史记录项HTML
function createHistoryItemHTML(item) {
    const predictionName = Utils.getPredictionName(item.prediction);
    const predictionEmoji = Utils.getPredictionEmoji(item.prediction);
    const confidence = Utils.formatConfidence(item.confidence);
    const time = Utils.formatDateTime(item.created_at);
    
    return `
        <div class="history-item" onclick="showDetail(${item.id})">
            <div class="history-image">
                <div class="image-placeholder">
                    <span class="prediction-emoji">${predictionEmoji}</span>
                </div>
            </div>
            <div class="history-info">
                <div class="history-header">
                    <h3>${predictionName}</h3>
                    <span class="confidence-badge confidence-${Utils.getConfidenceLevel(item.confidence)}">
                        ${confidence}
                    </span>
                </div>
                <div class="history-meta">
                    <span class="meta-item">
                        <i class="icon-file"></i>
                        ${item.original_filename || '未知文件'}
                    </span>
                    <span class="meta-item">
                        <i class="icon-time"></i>
                        ${time}
                    </span>
                    <span class="meta-item">
                        <i class="icon-clock"></i>
                        ${Utils.formatTime(item.processing_time)}
                    </span>
                </div>
            </div>
        </div>
    `;
}

// 显示空状态
function showEmptyState() {
    const historyItems = document.getElementById('historyItems');
    const loadingPlaceholder = document.getElementById('loadingPlaceholder');
    const emptyPlaceholder = document.getElementById('emptyPlaceholder');
    
    loadingPlaceholder.style.display = 'none';
    emptyPlaceholder.style.display = 'block';
    historyItems.innerHTML = '';
}

// 更新分页
function updatePagination(pagination) {
    const paginationElement = document.getElementById('pagination');
    const pageInfo = document.getElementById('pageInfo');
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    
    totalItems = pagination.total;
    const totalPages = Math.ceil(totalItems / itemsPerPage);
    const currentPageNum = Math.floor(pagination.offset / itemsPerPage) + 1;
    
    if (totalPages > 1) {
        paginationElement.style.display = 'flex';
        pageInfo.textContent = `第 ${currentPageNum} 页，共 ${totalPages} 页`;
        
        prevBtn.disabled = currentPageNum <= 1;
        nextBtn.disabled = currentPageNum >= totalPages;
    } else {
        paginationElement.style.display = 'none';
    }
}

// 加载上一页
function loadPreviousPage() {
    if (currentPage > 0) {
        currentPage--;
        loadHistory();
    }
}

// 加载下一页
function loadNextPage() {
    const totalPages = Math.ceil(totalItems / itemsPerPage);
    if (currentPage < totalPages - 1) {
        currentPage++;
        loadHistory();
    }
}

// 显示详情
function showDetail(id) {
    // 实现详情显示逻辑
    console.log('显示详情:', id);
}

// 关闭详情模态框
function closeDetailModal() {
    const modal = document.getElementById('detailModal');
    if (modal) {
        modal.style.display = 'none';
    }
}