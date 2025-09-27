# 🚀 快速安装指南

## 系统要求

- **Python**: 3.8 或更高版本
- **操作系统**: Windows 10+, macOS 10.15+, Ubuntu 18.04+
- **内存**: 建议4GB RAM或以上
- **磁盘空间**: 至少2GB可用空间

## 一键安装（推荐新手）

### Windows 用户

1. **下载项目**
   ```cmd
   git clone https://github.com/yyw-2006/CatAndDog.git
   cd CatAndDog
   ```

2. **运行安装脚本**
   ```cmd
   start.bat init
   ```
   
3. **启动应用**
   ```cmd
   start.bat dev
   ```

4. **打开浏览器访问**: http://localhost:5000

### Linux/Mac 用户

1. **下载项目**
   ```bash
   git clone https://github.com/yyw-2006/CatAndDog.git
   cd CatAndDog
   ```

2. **添加执行权限**
   ```bash
   chmod +x start.sh
   ```

3. **运行安装脚本**
   ```bash
   ./start.sh init
   ```
   
4. **启动应用**
   ```bash
   ./start.sh dev
   ```

5. **打开浏览器访问**: http://localhost:5000

## 🐳 Docker 快速部署

如果你熟悉Docker：

```bash
# 克隆项目
git clone https://github.com/yyw-2006/CatAndDog.git
cd CatAndDog

# 一键启动
docker-compose up -d

# 访问应用
# http://localhost:80
```

## 常见问题解决

### 问题1: Python版本过低
```bash
# 检查Python版本
python --version
# 或
python3 --version

# 如果版本低于3.8，请升级Python
```

### 问题2: pip安装失败
```bash
# 更新pip
python -m pip install --upgrade pip

# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

### 问题3: 端口5000被占用
```bash
# 查找占用5000端口的进程
# Windows:
netstat -ano | findstr :5000

# Linux/Mac:
lsof -i :5000

# 修改端口：编辑 run.py 文件，将 port=5000 改为其他端口
```

### 问题4: 虚拟环境激活失败
```bash
# Windows PowerShell 执行策略问题
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 然后重新激活虚拟环境
cat_dog_env\Scripts\activate
```

## 🎯 使用说明

1. **上传图片**: 访问网站后，点击上传按钮或拖拽图片到指定区域
2. **查看结果**: 系统会显示识别结果（猫/狗）和置信度
3. **查看历史**: 在"历史记录"页面查看之前的识别记录
4. **统计信息**: 在"统计"页面查看识别统计数据

## 🔧 开发者选项

### 运行测试
```bash
# 激活虚拟环境后
python run_tests.py
```

### 训练新模型
```bash
# 准备数据集后
python train_model.py
```

### 查看日志
```bash
# 开发模式下，日志会在终端显示
# 生产模式下，检查logs目录
```

## 📞 获取帮助

- **GitHub Issues**: [提交问题](https://github.com/yyw-2006/CatAndDog/issues)
- **文档**: 查看项目根目录下的其他.md文件
- **联系方式**: 2806745270@qq.com

---

💡 **提示**: 如果遇到任何问题，请先查看上面的"常见问题解决"部分！