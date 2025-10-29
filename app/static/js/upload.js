/**
 * 图像上传和识别功能
 * 处理文件上传、预览、识别和结果显示
 */

// 全局变量
let currentFile = null;
let currentResult = null;

// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', () => {
    initializeUpload();
});

/**
 * 初始化上传功能
 */
function initializeUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    
    // 文件选择事件
    fileInput.addEventListener('change', handleFileSelect);
    
    // 拖拽事件
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleFileDrop);
    
    // 阻止默认的拖拽行为
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });
}

// 阻止默认事件
function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

// 处理拖拽悬停
function handleDragOver(e) {
    const uploadArea = document.getElementById('uploadArea');
    uploadArea.classList.add('drag-over');
}

// 处理拖拽离开
function handleDragLeave(e) {
    const uploadArea = document.getElementById('uploadArea');
    if (!uploadArea.contains(e.relatedTarget)) {
        uploadArea.classList.remove('drag-over');
    }
}

// 处理文件拖拽
function handleFileDrop(e) {
    const uploadArea = document.getElementById('uploadArea');
    uploadArea.classList.remove('drag-over');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

// 处理文件选择
function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

// 处理文件
function handleFile(file) {
    if (!isValidImageFile(file)) {
        Utils.showError('请选择有效的图片文件（JPG、PNG、BMP、WEBP）');
        return;
    }
    
    if (file.size > 10 * 1024 * 1024) {
        Utils.showError('文件大小不能超过 10MB');
        return;
    }
    
    currentFile = file;
    previewImage(file);
}

// 验证图片文件类型
function isValidImageFile(file) {
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/bmp', 'image/webp'];
    return validTypes.includes(file.type);
}

// 预览图片
function previewImage(file) {
    const reader = new FileReader();
    
    reader.onload = function(e) {
        const uploadPlaceholder = document.getElementById('uploadPlaceholder');
        const imagePreview = document.getElementById('imagePreview');
        const previewImage = document.getElementById('previewImage');
        const imageInfo = document.getElementById('imageInfo');
        
        previewImage.src = e.target.result;
        imageInfo.textContent = `${file.name} (${Utils.formatFileSize(file.size)})`;
        
        uploadPlaceholder.style.display = 'none';
        imagePreview.style.display = 'block';
        
        hideResultAndError();
    };
    
    reader.readAsDataURL(file);
}

// 重置上传
function resetUpload() {
    const uploadPlaceholder = document.getElementById('uploadPlaceholder');
    const imagePreview = document.getElementById('imagePreview');
    const fileInput = document.getElementById('fileInput');
    
    fileInput.value = '';
    currentFile = null;
    currentResult = null;
    
    imagePreview.style.display = 'none';
    uploadPlaceholder.style.display = 'block';
    
    hideResultAndError();
}

// 隐藏结果和错误区域
function hideResultAndError() {
    const resultSection = document.getElementById('resultSection');
    const errorSection = document.getElementById('errorSection');
    
    if (resultSection) resultSection.style.display = 'none';
    if (errorSection) errorSection.style.display = 'none';
}

// 开始预测
async function startPrediction() {
    if (!currentFile) {
        Utils.showError('请先选择图片文件');
        return;
    }
    
    const predictBtn = document.getElementById('predictBtn');
    const originalText = predictBtn.textContent;
    
    try {
        predictBtn.disabled = true;
        predictBtn.textContent = '识别中...';
        
        Utils.showLoading('正在识别图片，请稍候...');
        
        const formData = new FormData();
        formData.append('image', currentFile);
        formData.append('user_id', getUserId());
        
        const response = await fetch(`${API_BASE_URL}/predict`, {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            currentResult = result;
            displayResult(result);
            Utils.showSuccess('识别完成！');
        } else {
            displayError(result.error || '识别失败，请重试');
        }
        
    } catch (error) {
        console.error('预测失败:', error);
        displayError('网络错误，请检查网络连接后重试');
    } finally {
        predictBtn.disabled = false;
        predictBtn.textContent = originalText;
        Utils.hideLoading();
    }
}

// 显示识别结果
function displayResult(result) {
    const resultSection = document.getElementById('resultSection');
    const errorSection = document.getElementById('errorSection');
    
    if (errorSection) errorSection.style.display = 'none';
    
    updateResultDisplay(result);
    
    if (resultSection) {
        resultSection.style.display = 'block';
        resultSection.scrollIntoView({ behavior: 'smooth' });
    }
}

// 更新结果显示
function updateResultDisplay(result) {
    const predictionResult = document.getElementById('predictionResult');
    if (predictionResult) {
        predictionResult.textContent = Utils.getPredictionName(result.prediction);
    }
    
    const predictionEmoji = document.getElementById('predictionEmoji');
    if (predictionEmoji) {
        predictionEmoji.textContent = Utils.getPredictionEmoji(result.prediction);
    }
    
    const confidenceValue = document.getElementById('confidenceValue');
    if (confidenceValue) {
        confidenceValue.textContent = Utils.formatConfidence(result.confidence);
    }
    
    const confidenceFill = document.getElementById('confidenceFill');
    if (confidenceFill) {
        const percentage = result.confidence * 100;
        confidenceFill.style.width = percentage + '%';
        
        const level = Utils.getConfidenceLevel(result.confidence);
        confidenceFill.className = `confidence-fill confidence-${level}`;
    }
    
    const processingTime = document.getElementById('processingTime');
    if (processingTime) {
        processingTime.textContent = Utils.formatTime(result.processing_time);
    }
    
    // 显示模型信息
    const modelInfo = document.getElementById('modelInfo');
    if (modelInfo && result.model_path) {
        // 从路径中提取文件名
        const modelName = result.model_path.split(/[\/\\]/).pop() || result.model_path;
        modelInfo.textContent = modelName;
    }
}

// 显示错误信息
function displayError(message) {
    const resultSection = document.getElementById('resultSection');
    const errorSection = document.getElementById('errorSection');
    const errorMessage = document.getElementById('errorMessage');
    
    if (resultSection) resultSection.style.display = 'none';
    
    if (errorMessage) {
        errorMessage.textContent = message;
    }
    
    if (errorSection) {
        errorSection.style.display = 'block';
        errorSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    Utils.showError(message);
}

// 保存结果
function saveResult() {
    if (!currentResult) {
        Utils.showError('没有可保存的结果');
        return;
    }
    
    const saveData = {
        filename: currentFile.name,
        prediction: currentResult.prediction,
        confidence: currentResult.confidence,
        processing_time: currentResult.processing_time,
        timestamp: new Date().toISOString(),
        image_info: currentResult.image_info,
        model_path: currentResult.model_path
    };
    
    const filename = `prediction_${Date.now()}.json`;
    Utils.downloadJSON(saveData, filename);
    
    Utils.showSuccess('结果已保存');
}

// 获取用户ID
function getUserId() {
    let userId = localStorage.getItem('cat_dog_user_id');
    if (!userId) {
        userId = 'user_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
        localStorage.setItem('cat_dog_user_id', userId);
    }
    return userId;
}