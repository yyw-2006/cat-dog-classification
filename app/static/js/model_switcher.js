/**
 * 模型切换功能
 * 处理模型列表获取、模型切换和模型状态显示
 */

class ModelSwitcher {
    constructor() {
        this.currentModel = null;
        this.availableModels = [];
        this.isInitialized = false;
    }

    /**
     * 初始化模型切换器
     */
    async initialize() {
        if (this.isInitialized) return;

        try {
            await this.loadModelStatus();
            this.renderModelSelector();
            this.isInitialized = true;
        } catch (error) {
            console.error('模型切换器初始化失败:', error);
        }
    }

    /**
     * 加载模型状态
     */
    async loadModelStatus() {
        try {
            const response = await fetch(`${API_BASE_URL}/model/info`);
            const result = await response.json();
            
            if (result) {
                this.currentModel = result.current_model;
                // 注意：这里应该是 availableModels 而不是 available_models
                this.availableModels = result.available_models || result.availableModels || [];
            }
        } catch (error) {
            console.error('加载模型状态失败:', error);
        }
    }

    /**
     * 渲染模型选择器
     */
    renderModelSelector() {
        // 查找模型选择器容器
        const modelSelectorContainer = document.getElementById('modelSelectorContainer');
        if (!modelSelectorContainer) return;

        // 创建模型选择器HTML
        const html = `
            <div class="model-switcher">
                <div class="model-info">
                    <span class="model-label">当前模型:</span>
                    <span class="model-name" id="currentModelName">${this.getCurrentModelName()}</span>
                </div>
                <div class="model-actions">
                    <select id="modelSelect" class="model-select">
                        ${this.availableModels.map(model => `
                            <option value="${model.path}" ${model.is_current ? 'selected' : ''}>
                                ${this.formatModelName(model.name, model.type)}
                            </option>
                        `).join('')}
                    </select>
                    <button type="button" class="btn btn-sm btn-outline" id="switchModelBtn">
                        切换模型
                    </button>
                    <button type="button" class="btn btn-sm btn-secondary" id="refreshModelListBtn">
                        刷新
                    </button>
                </div>
            </div>
        `;

        modelSelectorContainer.innerHTML = html;

        // 绑定事件
        this.bindEvents();
    }

    /**
     * 绑定事件
     */
    bindEvents() {
        const switchModelBtn = document.getElementById('switchModelBtn');
        const refreshModelListBtn = document.getElementById('refreshModelListBtn');
        const modelSelect = document.getElementById('modelSelect');

        if (switchModelBtn) {
            switchModelBtn.addEventListener('click', () => this.switchModel());
        }

        if (refreshModelListBtn) {
            refreshModelListBtn.addEventListener('click', () => this.refreshModelList());
        }

        if (modelSelect) {
            modelSelect.addEventListener('change', () => this.onModelSelectChange());
        }
    }

    /**
     * 切换模型
     */
    async switchModel() {
        const modelSelect = document.getElementById('modelSelect');
        const selectedModelPath = modelSelect.value;

        if (!selectedModelPath) {
            Utils.showError('请选择要切换的模型');
            return;
        }

        try {
            Utils.showLoading('正在切换模型...');

            const response = await fetch(`${API_BASE_URL}/model/switch`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    model_path: selectedModelPath
                })
            });

            const result = await response.json();

            if (result.success) {
                Utils.showSuccess(result.message);
                await this.loadModelStatus();
                this.updateCurrentModelDisplay();
            } else {
                Utils.showError(result.error || '模型切换失败');
            }
        } catch (error) {
            console.error('模型切换失败:', error);
            Utils.showError('网络错误，模型切换失败');
        } finally {
            Utils.hideLoading();
        }
    }

    /**
     * 刷新模型列表
     */
    async refreshModelList() {
        try {
            Utils.showLoading('正在刷新模型列表...');

            // 使用 /model/list 接口获取模型列表
            const response = await fetch(`${API_BASE_URL}/model/list`);
            const result = await response.json();
            
            if (result.success) {
                this.availableModels = result.models || [];
                // 重新获取当前模型信息
                await this.loadModelStatus();
                this.renderModelSelector();
                Utils.showSuccess('模型列表已刷新');
            } else {
                Utils.showError(result.error || '刷新模型列表失败');
            }
        } catch (error) {
            console.error('刷新模型列表失败:', error);
            Utils.showError('刷新模型列表失败');
        } finally {
            Utils.hideLoading();
        }
    }

    /**
     * 模型选择变化事件
     */
    onModelSelectChange() {
        // 可以在这里添加预览功能
        const modelSelect = document.getElementById('modelSelect');
        const selectedModelPath = modelSelect.value;
        console.log('选择的模型:', selectedModelPath);
    }

    /**
     * 更新当前模型显示
     */
    updateCurrentModelDisplay() {
        const currentModelName = document.getElementById('currentModelName');
        if (currentModelName) {
            currentModelName.textContent = this.getCurrentModelName();
        }

        // 更新选择器中的选中状态
        const modelSelect = document.getElementById('modelSelect');
        if (modelSelect) {
            Array.from(modelSelect.options).forEach(option => {
                option.selected = option.value === this.currentModel;
            });
        }
    }

    /**
     * 获取当前模型名称
     */
    getCurrentModelName() {
        if (!this.currentModel) return '未加载模型';
        
        // 查找当前模型在可用模型列表中的信息
        const currentModelInfo = this.availableModels.find(model => model.path === this.currentModel);
        if (currentModelInfo) {
            return this.formatModelName(currentModelInfo.name, currentModelInfo.type);
        }
        
        // 如果找不到，返回路径中的文件名
        return this.currentModel.split(/[\/\\]/).pop() || this.currentModel;
    }

    /**
     * 格式化模型名称
     */
    formatModelName(name, type) {
        if (type === 'backdoor_model') {
            return `🔒 ${name}`;
        }
        return name;
    }
}

// 创建全局实例
const modelSwitcher = new ModelSwitcher();

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    // 延迟初始化以确保API基础URL已设置
    setTimeout(() => {
        modelSwitcher.initialize();
    }, 100);
});