/**
 * 首页JavaScript功能
 * 处理首页的统计数据加载和显示
 */

// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', () => {
    loadHomepageStats();
});

/**
 * 加载首页统计数据
 */
async function loadHomepageStats() {
    try {
        Utils.showLoading('正在加载统计数据...');
        
        // 获取统计数据
        const response = await Utils.request(`${API_BASE_URL}/stats?days=30`);
        
        if (response.success) {
            displayStats(response.overall_stats);
        } else {
            console.error('获取统计数据失败:', response.error);
            displayDefaultStats();
        }
        
    } catch (error) {
        console.error('加载统计数据失败:', error);
        displayDefaultStats();
    } finally {
        Utils.hideLoading();
    }
}

/**
 * 显示统计数据
 * @param {object} stats 统计数据
 */
function displayStats(stats) {
    // 更新总识别次数
    const totalElement = document.getElementById('totalPredictions');
    if (totalElement) {
        totalElement.textContent = formatNumber(stats.total_predictions || 0);
        animateNumber(totalElement, stats.total_predictions || 0);
    }
    
    // 更新平均置信度
    const confidenceElement = document.getElementById('avgConfidence');
    if (confidenceElement) {
        const confidence = stats.avg_confidence || 0;
        confidenceElement.textContent = Utils.formatConfidence(confidence);
        animateNumber(confidenceElement, confidence * 100, '%');
    }
    
    // 更新平均响应时间
    const timeElement = document.getElementById('avgTime');
    if (timeElement) {
        const time = stats.avg_processing_time || 0;
        timeElement.textContent = Utils.formatTime(time);
    }
    
    // 更新猫咪识别数量
    const catElement = document.getElementById('catCount');
    if (catElement) {
        catElement.textContent = formatNumber(stats.cat_predictions || 0);
        animateNumber(catElement, stats.cat_predictions || 0);
    }
}

/**
 * 显示默认统计数据
 */
function displayDefaultStats() {
    const elements = [
        { id: 'totalPredictions', value: '-' },
        { id: 'avgConfidence', value: '-' },
        { id: 'avgTime', value: '-' },
        { id: 'catCount', value: '-' }
    ];
    
    elements.forEach(({ id, value }) => {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = value;
        }
    });
}

/**
 * 格式化数字显示
 * @param {number} num 数字
 * @returns {string} 格式化后的数字
 */
function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    }
    if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
}

/**
 * 数字动画效果
 * @param {HTMLElement} element 目标元素
 * @param {number} target 目标数值
 * @param {string} suffix 后缀
 */
function animateNumber(element, target, suffix = '') {
    if (!element || target === 0) return;
    
    const duration = 1000; // 动画持续时间
    const steps = 30; // 动画步数
    const increment = target / steps;
    let current = 0;
    let step = 0;
    
    const timer = setInterval(() => {
        current += increment;
        step++;
        
        if (step >= steps) {
            current = target;
            clearInterval(timer);
        }
        
        if (suffix === '%') {
            element.textContent = current.toFixed(1) + suffix;
        } else {
            element.textContent = formatNumber(Math.round(current));
        }
    }, duration / steps);
}

/**
 * 滚动到功能特性区域
 */
function scrollToFeatures() {
    const featuresSection = document.querySelector('.features');
    if (featuresSection) {
        featuresSection.scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    }
}

/**
 * 滚动到使用步骤区域
 */
function scrollToSteps() {
    const stepsSection = document.querySelector('.steps');
    if (stepsSection) {
        stepsSection.scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    }
}

// 添加滚动动画效果
document.addEventListener('DOMContentLoaded', () => {
    // 观察器选项
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    // 创建观察器
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-in');
            }
        });
    }, observerOptions);
    
    // 观察所有需要动画的元素
    const animateElements = document.querySelectorAll(
        '.feature-card, .step, .stat-card'
    );
    
    animateElements.forEach(element => {
        observer.observe(element);
    });
});

// 添加平滑滚动效果
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});