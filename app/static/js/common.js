/**
 * 通用JavaScript功能
 * 提供全局使用的工具函数和通用功能
 */

// API基础URL
const API_BASE_URL = '/api';

// 通用工具函数
const Utils = {
    /**
     * 发送HTTP请求
     * @param {string} url 请求URL
     * @param {object} options 请求选项
     * @returns {Promise} 请求结果
     */
    async request(url, options = {}) {
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json'
            }
        };

        const finalOptions = { ...defaultOptions, ...options };
        
        try {
            const response = await fetch(url, finalOptions);
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || `HTTP Error: ${response.status}`);
            }
            
            return data;
        } catch (error) {
            console.error('Request failed:', error);
            throw error;
        }
    },

    /**
     * 显示成功消息
     * @param {string} message 消息内容
     * @param {number} duration 显示时长（毫秒）
     */
    showSuccess(message, duration = 3000) {
        this.showNotification(message, 'success', duration);
    },

    /**
     * 显示错误消息
     * @param {string} message 消息内容
     * @param {number} duration 显示时长（毫秒）
     */
    showError(message, duration = 5000) {
        this.showNotification(message, 'error', duration);
    },

    /**
     * 显示信息消息
     * @param {string} message 消息内容
     * @param {number} duration 显示时长（毫秒）
     */
    showInfo(message, duration = 3000) {
        this.showNotification(message, 'info', duration);
    },

    /**
     * 显示通知消息
     * @param {string} message 消息内容
     * @param {string} type 消息类型
     * @param {number} duration 显示时长
     */
    showNotification(message, type = 'info', duration = 3000) {
        // 移除现有通知
        const existingNotification = document.querySelector('.notification');
        if (existingNotification) {
            existingNotification.remove();
        }

        // 创建通知元素
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <span class="notification-icon">${this.getNotificationIcon(type)}</span>
                <span class="notification-message">${message}</span>
                <button class="notification-close" onclick="this.parentElement.parentElement.remove()">×</button>
            </div>
        `;

        // 添加到页面
        document.body.appendChild(notification);

        // 自动移除
        setTimeout(() => {
            if (notification && notification.parentElement) {
                notification.remove();
            }
        }, duration);
    },

    /**
     * 获取通知图标
     * @param {string} type 消息类型
     * @returns {string} 图标
     */
    getNotificationIcon(type) {
        const icons = {
            success: '✅',
            error: '❌',
            warning: '⚠️',
            info: 'ℹ️'
        };
        return icons[type] || icons.info;
    },

    /**
     * 显示加载覆盖层
     * @param {string} message 加载消息
     */
    showLoading(message = '正在加载...') {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            const text = overlay.querySelector('p');
            if (text) {
                text.textContent = message;
            }
            overlay.style.display = 'flex';
        }
    },

    /**
     * 隐藏加载覆盖层
     */
    hideLoading() {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            overlay.style.display = 'none';
        }
    },

    /**
     * 格式化文件大小
     * @param {number} bytes 字节数
     * @returns {string} 格式化后的大小
     */
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    },

    /**
     * 格式化日期时间
     * @param {string|Date} dateString 日期字符串或Date对象
     * @returns {string} 格式化后的日期时间
     */
    formatDateTime(dateString) {
        const date = new Date(dateString);
        const now = new Date();
        const diff = now - date;
        
        // 如果是今天
        if (diff < 24 * 60 * 60 * 1000 && date.getDate() === now.getDate()) {
            return '今天 ' + date.toLocaleTimeString('zh-CN', {
                hour: '2-digit',
                minute: '2-digit'
            });
        }
        
        // 如果是昨天
        const yesterday = new Date(now);
        yesterday.setDate(yesterday.getDate() - 1);
        if (date.getDate() === yesterday.getDate() && 
            date.getMonth() === yesterday.getMonth() && 
            date.getFullYear() === yesterday.getFullYear()) {
            return '昨天 ' + date.toLocaleTimeString('zh-CN', {
                hour: '2-digit',
                minute: '2-digit'
            });
        }
        
        // 其他日期
        return date.toLocaleString('zh-CN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit'
        });
    },

    /**
     * 格式化置信度
     * @param {number} confidence 置信度（0-1）
     * @returns {string} 格式化后的置信度
     */
    formatConfidence(confidence) {
        return (confidence * 100).toFixed(1) + '%';
    },

    /**
     * 格式化处理时间
     * @param {number} seconds 秒数
     * @returns {string} 格式化后的时间
     */
    formatTime(seconds) {
        if (seconds < 1) {
            return (seconds * 1000).toFixed(0) + 'ms';
        }
        return seconds.toFixed(2) + 's';
    },

    /**
     * 获取预测结果的中文名称
     * @param {string} prediction 预测结果
     * @returns {string} 中文名称
     */
    getPredictionName(prediction) {
        // 转换为小写进行比较，以支持不同大小写的输入
        const lowerPrediction = prediction.toLowerCase();
        return lowerPrediction === 'cat' ? '猫咪' : '狗狗';
    },

    /**
     * 获取预测结果的emoji
     * @param {string} prediction 预测结果
     * @returns {string} emoji
     */
    getPredictionEmoji(prediction) {
        // 转换为小写进行比较，以支持不同大小写的输入
        const lowerPrediction = prediction.toLowerCase();
        return lowerPrediction === 'cat' ? '🐱' : '🐶';
    },

    /**
     * 获取置信度等级
     * @param {number} confidence 置信度
     * @returns {string} 等级
     */
    getConfidenceLevel(confidence) {
        if (confidence >= 0.9) return 'high';
        if (confidence >= 0.7) return 'medium';
        return 'low';
    },

    /**
     * 获取置信度等级描述
     * @param {number} confidence 置信度
     * @returns {string} 描述
     */
    getConfidenceLevelText(confidence) {
        if (confidence >= 0.9) return '高';
        if (confidence >= 0.7) return '中';
        return '低';
    },

    /**
     * 复制文本到剪贴板
     * @param {string} text 要复制的文本
     */
    async copyToClipboard(text) {
        try {
            await navigator.clipboard.writeText(text);
            this.showSuccess('已复制到剪贴板');
        } catch (error) {
            console.error('复制失败:', error);
            this.showError('复制失败，请手动复制');
        }
    },

    /**
     * 下载数据为JSON文件
     * @param {object} data 要下载的数据
     * @param {string} filename 文件名
     */
    downloadJSON(data, filename = 'data.json') {
        const blob = new Blob([JSON.stringify(data, null, 2)], {
            type: 'application/json'
        });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    },

    /**
     * 防抖函数
     * @param {Function} func 要防抖的函数
     * @param {number} wait 等待时间
     * @returns {Function} 防抖后的函数
     */
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    /**
     * 节流函数
     * @param {Function} func 要节流的函数
     * @param {number} limit 限制时间
     * @returns {Function} 节流后的函数
     */
    throttle(func, limit) {
        let inThrottle;
        return function(...args) {
            if (!inThrottle) {
                func.apply(this, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }
};

// 全局错误处理
window.addEventListener('error', (event) => {
    console.error('Global error:', event.error);
    Utils.showError('系统发生错误，请刷新页面重试');
});

// 全局未处理的Promise拒绝
window.addEventListener('unhandledrejection', (event) => {
    console.error('Unhandled promise rejection:', event.reason);
    Utils.showError('操作失败，请重试');
});

// 导航菜单高亮
document.addEventListener('DOMContentLoaded', () => {
    // 设置当前页面的导航项为活跃状态
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });
});