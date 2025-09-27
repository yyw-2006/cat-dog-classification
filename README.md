# 猫狗识别系统

基于机器学习的图像分类应用，用户可以通过网站上传照片，系统将自动识别照片中的动物是猫还是狗。

## 技术栈

- **机器学习框架**: TensorFlow 2.x
- **图像处理**: OpenCV
- **后端**: Flask
- **前端**: HTML5, CSS3, JavaScript
- **数据库**: SQLite
- **部署**: Docker

## 项目结构

```
CatAndDog/
├── app/                    # Flask应用主目录
│   ├── __init__.py
│   ├── models/            # 数据库模型
│   ├── services/          # 业务服务层
│   ├── api/              # API路由
│   └── static/           # 静态文件
├── ml/                   # 机器学习模块
│   ├── model_service.py  # 模型推理服务
│   └── image_processor.py # 图像预处理
├── templates/            # HTML模板
├── uploads/             # 上传文件目录
├── models/              # 预训练模型文件
├── tests/               # 测试文件
├── docker/              # Docker配置
├── config/              # 配置文件
└── requirements.txt     # 依赖包列表
```

## 快速开始

### 方法一：使用启动脚本（推荐）

**Windows用户：**
```cmd
# 初始化环境
start.bat init

# 启动开发服务器
start.bat dev
```

**Linux/Mac用户：**
```bash
# 添加执行权限
chmod +x start.sh

# 初始化环境
./start.sh init

# 启动开发服务器
./start.sh dev
```

### 方法二：手动安装

1. 创建虚拟环境:
```bash
python -m venv cat_dog_env
source cat_dog_env/bin/activate  # Windows: cat_dog_env\Scripts\activate
```

2. 安装依赖:
```bash
pip install -r requirements.txt
```

3. 初始化数据库:
```bash
python init_db.py
```

4. 运行应用:
```bash
python run.py
```

### Docker部署

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## API接口文档

### 图像识别API

**POST /api/predict**
- 功能：上传图像进行猫狗识别
- 参数：
  - `image`：图像文件（必需）
  - `user_id`：用户标识（可选）
- 响应：识别结果、置信度、处理时间

**GET /api/health**
- 功能：系统健康检查
- 响应：系统状态、模型状态、组件健康度

**GET /api/model/info**
- 功能：获取模型信息
- 响应：模型状态、配置参数、性能指标

### 数据查询API

**GET /api/history**
- 功能：获取识别历史记录
- 参数：
  - `limit`：返回数量限制
  - `offset`：分页偏移
  - `days`：时间范围（天数）
  - `user_id`：用户过滤

**GET /api/stats**
- 功能：获取统计信息
- 参数：
  - `days`：统计周期
  - `user_id`：用户过滤
- 响应：总体统计、趋势数据、置信度分布

**GET /api/export**
- 功能：导出统计报告
- 参数：
  - `days`：报告周期
  - `user_id`：用户过滤
- 响应：完整的统计报告JSON

## 功能特性

### 🎯 核心功能
- **高精度识别**：基于深度学习的猫狗图像分类，准确率超过95%
- **快速响应**：平均识别时间小于1秒
- **多格式支持**：支持JPG、PNG、BMP、WEBP等格式
- **安全验证**：多层安全检查，防止恶意文件上传

### 📊 数据管理
- **历史记录**：完整的识别历史追踪
- **统计分析**：详细的识别统计和趋势分析
- **数据导出**：支持统计报告导出
- **可视化图表**：直观的数据展示

### 🌐 用户界面
- **响应式设计**：支持桌面和移动设备
- **拖拽上传**：便捷的文件上传方式
- **实时反馈**：即时的处理状态提示
- **友好提示**：详细的错误信息和使用指导