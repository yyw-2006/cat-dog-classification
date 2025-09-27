#!/bin/bash

# 猫狗识别系统启动脚本
# 支持开发、生产和Docker环境的启动

set -e

# 默认配置
PYTHON_VERSION="python3"
VENV_NAME="cat_dog_env"
HOST="127.0.0.1"
PORT="5000"
WORKERS="4"
ENVIRONMENT="development"

# 显示帮助信息
show_help() {
    echo "猫狗识别系统启动脚本"
    echo ""
    echo "用法: $0 [选项] [命令]"
    echo ""
    echo "命令:"
    echo "  dev         启动开发服务器"
    echo "  prod        启动生产服务器"
    echo "  docker      Docker容器启动"
    echo "  init        初始化环境和数据库"
    echo "  test        运行测试"
    echo "  clean       清理临时文件"
    echo ""
    echo "选项:"
    echo "  -h, --help     显示帮助信息"
    echo "  -p, --port     指定端口 (默认: 5000)"
    echo "  -H, --host     指定主机 (默认: 127.0.0.1)"
    echo "  -w, --workers  生产环境worker数量 (默认: 4)"
    echo "  -e, --env      环境名称 (默认: development)"
    echo ""
    echo "示例:"
    echo "  $0 dev                    # 开发模式启动"
    echo "  $0 prod -p 8000          # 生产模式在8000端口启动"
    echo "  $0 init                   # 初始化环境"
}

# 检查Python环境
check_python() {
    if ! command -v $PYTHON_VERSION &> /dev/null; then
        echo "错误: 未找到 $PYTHON_VERSION"
        echo "请安装Python 3.8或更高版本"
        exit 1
    fi
    
    echo "Python版本: $($PYTHON_VERSION --version)"
}

# 创建虚拟环境
create_venv() {
    if [ ! -d "$VENV_NAME" ]; then
        echo "创建虚拟环境: $VENV_NAME"
        $PYTHON_VERSION -m venv $VENV_NAME
    fi
    
    echo "激活虚拟环境"
    source $VENV_NAME/bin/activate
}

# 安装依赖
install_dependencies() {
    echo "安装Python依赖包..."
    pip install --upgrade pip
    pip install -r requirements.txt
    echo "依赖安装完成"
}

# 初始化数据库
init_database() {
    echo "初始化数据库..."
    $PYTHON_VERSION init_db.py
    echo "数据库初始化完成"
}

# 创建必要目录
create_directories() {
    echo "创建必要目录..."
    mkdir -p uploads/images
    mkdir -p processed/images
    mkdir -p models
    mkdir -p logs
    echo "目录创建完成"
}

# 检查依赖服务
check_services() {
    # 检查是否需要Redis
    if [ "$ENVIRONMENT" = "production" ]; then
        if ! command -v redis-cli &> /dev/null; then
            echo "警告: 未找到Redis，某些功能可能无法正常工作"
        fi
    fi
}

# 设置环境变量
setup_environment() {
    export FLASK_ENV=$ENVIRONMENT
    export PYTHONPATH=$(pwd)
    
    # 如果存在.env文件则加载
    if [ -f ".env" ]; then
        echo "加载环境变量文件: .env"
        export $(cat .env | xargs)
    elif [ -f "config/.env.example" ]; then
        echo "未找到.env文件，复制示例文件"
        cp config/.env.example .env
        echo "请编辑.env文件设置正确的配置"
    fi
}

# 启动开发服务器
start_dev() {
    echo "启动开发服务器..."
    echo "访问地址: http://$HOST:$PORT"
    echo "按 Ctrl+C 停止服务器"
    echo ""
    
    $PYTHON_VERSION run.py --host $HOST --port $PORT --debug
}

# 启动生产服务器
start_prod() {
    echo "启动生产服务器..."
    echo "Workers: $WORKERS"
    echo "访问地址: http://$HOST:$PORT"
    echo ""
    
    # 检查是否安装了gunicorn
    if ! pip show gunicorn &> /dev/null; then
        echo "安装gunicorn..."
        pip install gunicorn
    fi
    
    gunicorn --bind $HOST:$PORT \
             --workers $WORKERS \
             --timeout 300 \
             --keep-alive 2 \
             --max-requests 1000 \
             --max-requests-jitter 50 \
             --preload \
             --log-level info \
             --access-logfile logs/access.log \
             --error-logfile logs/error.log \
             "run:app"
}

# Docker启动
start_docker() {
    echo "Docker容器启动..."
    
    if [ ! -f "docker-compose.yml" ]; then
        echo "错误: 未找到docker-compose.yml文件"
        exit 1
    fi
    
    # 构建并启动容器
    docker-compose up --build -d
    
    echo "容器启动完成"
    echo "访问地址: http://localhost"
    echo "查看状态: docker-compose ps"
    echo "查看日志: docker-compose logs -f"
}

# 运行测试
run_tests() {
    echo "运行测试套件..."
    
    # 设置测试环境
    export FLASK_ENV=testing
    
    # 运行测试
    if command -v pytest &> /dev/null; then
        pytest tests/ -v --cov=app
    else
        $PYTHON_VERSION -m unittest discover tests/
    fi
}

# 清理临时文件
clean_temp() {
    echo "清理临时文件..."
    
    # 清理Python缓存
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -name "*.pyc" -delete 2>/dev/null || true
    
    # 清理上传的文件（可选）
    read -p "是否清理上传的图片文件? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf uploads/images/*
        rm -rf processed/images/*
        echo "图片文件已清理"
    fi
    
    # 清理日志文件（可选）
    read -p "是否清理日志文件? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf logs/*.log
        echo "日志文件已清理"
    fi
    
    echo "清理完成"
}

# 完整初始化
full_init() {
    echo "开始系统初始化..."
    
    check_python
    create_venv
    install_dependencies
    create_directories
    setup_environment
    init_database
    
    echo ""
    echo "系统初始化完成!"
    echo "运行 '$0 dev' 启动开发服务器"
    echo "运行 '$0 prod' 启动生产服务器"
}

# 解析命令行参数
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        -p|--port)
            PORT="$2"
            shift 2
            ;;
        -H|--host)
            HOST="$2"
            shift 2
            ;;
        -w|--workers)
            WORKERS="$2"
            shift 2
            ;;
        -e|--env)
            ENVIRONMENT="$2"
            shift 2
            ;;
        dev|development)
            COMMAND="dev"
            ENVIRONMENT="development"
            shift
            ;;
        prod|production)
            COMMAND="prod"
            ENVIRONMENT="production"
            shift
            ;;
        docker)
            COMMAND="docker"
            shift
            ;;
        init)
            COMMAND="init"
            shift
            ;;
        test)
            COMMAND="test"
            shift
            ;;
        clean)
            COMMAND="clean"
            shift
            ;;
        *)
            echo "未知参数: $1"
            echo "使用 '$0 --help' 查看帮助"
            exit 1
            ;;
    esac
done

# 如果没有指定命令，显示帮助
if [ -z "$COMMAND" ]; then
    show_help
    exit 1
fi

# 执行命令
case $COMMAND in
    dev)
        check_python
        create_venv
        setup_environment
        start_dev
        ;;
    prod)
        check_python
        create_venv
        setup_environment
        check_services
        start_prod
        ;;
    docker)
        start_docker
        ;;
    init)
        full_init
        ;;
    test)
        check_python
        create_venv
        setup_environment
        run_tests
        ;;
    clean)
        clean_temp
        ;;
esac