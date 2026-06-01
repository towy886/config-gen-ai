# ConfigGen AI

自然语言转配置文件生成器 - 用自然语言描述生成Docker、Kubernetes、Nginx等配置文件。

## 功能特性

- 🚀 **多格式支持**: Docker Compose、Kubernetes、Nginx、Apache、Terraform
- 🌍 **多语言**: 支持中英文自然语言输入
- ✅ **智能验证**: 自动检查配置语法和最佳实践
- 🔧 **CLI工具**: 命令行快速生成配置
- 🌐 **Web界面**: 友好的Web交互界面
- 📦 **API接口**: 可集成到其他工具
- 🤖 **AI驱动**: 基于OpenAI Codex/GPT-4智能生成

## 安装

### 前置要求

- Python 3.8+
- OpenAI API Key

### 安装步骤

```bash
# 克隆仓库
git clone https://github.com/yourusername/config-gen-ai.git
cd config-gen-ai

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑.env文件，添加你的OpenAI API Key
```

## 快速开始

### CLI使用

```bash
# 生成Docker Compose配置
python -m config_gen.cli generate "一个包含nginx和redis的docker compose配置" --type docker-compose

# 生成Kubernetes配置
python -m config_gen.cli generate "一个nginx deployment，3个副本" --type kubernetes

# 保存到文件
python -m config_gen.cli generate "nginx反向代理配置" --type nginx --output nginx.conf

# 使用英文描述
python -m config_gen.cli generate "A docker compose with postgres and redis" --type docker-compose --language en

# 验证配置文件
python -m config_gen.cli validate docker-compose.yml --type docker-compose

# 查看支持的配置类型
python -m config_gen.cli list-types
```

### Web界面

#### 启动后端API

```bash
# 启动API服务器
uvicorn config_gen.api:app --reload

# 访问API文档
open http://localhost:8000/docs
```

#### 启动前端界面

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 访问前端界面
open http://localhost:3000
```

#### 使用Docker

```bash
# 构建并启动所有服务
docker-compose up --build

# 访问前端: http://localhost:3000
# 访问API: http://localhost:8000
```

### API使用

```bash
# 生成配置
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "一个包含nginx和redis的docker compose配置",
    "config_type": "docker-compose",
    "language": "zh"
  }'

# 验证配置
curl -X POST "http://localhost:8000/validate" \
  -H "Content-Type: application/json" \
  -d '{
    "config": "version: \"3.8\"\nservices:\n  nginx:\n    image: nginx:latest",
    "config_type": "docker-compose"
  }'

# 查看支持的类型
curl http://localhost:8000/types
```

## 支持的配置格式

| 配置类型 | 说明 | 示例 |
|---------|------|------|
| docker-compose | Docker Compose配置 | 多容器应用编排 |
| kubernetes | Kubernetes YAML | K8s资源定义 |
| nginx | Nginx配置 | Web服务器配置 |
| apache | Apache配置 | Web服务器配置 |
| terraform | Terraform配置 | 基础设施即代码 |
| dockerfile | Dockerfile | 容器镜像构建 |

## 项目结构

```
config-gen-ai/
├── config_gen/
│   ├── __init__.py       # 包初始化
│   ├── generator.py      # 配置生成器核心
│   ├── validators.py     # 配置验证器
│   ├── cli.py           # CLI工具
│   ├── api.py           # Web API
│   └── config.py        # 配置管理
├── requirements.txt      # Python依赖
├── .env.example         # 环境变量示例
├── .gitignore          # Git忽略文件
└── README.md           # 项目文档
```

## 使用场景

### 1. 快速搭建开发环境

```bash
python -m config_gen.cli generate \
  "一个包含mysql、redis和nodejs应用的docker compose配置，使用网络连接" \
  --type docker-compose \
  --output docker-compose.yml
```

### 2. 生成Kubernetes部署配置

```bash
python -m config_gen.cli generate \
  "一个高可用的nginx deployment，3个副本，使用LoadBalancer服务" \
  --type kubernetes \
  --output deployment.yaml
```

### 3. 配置Nginx反向代理

```bash
python -m config_gen.cli generate \
  "nginx反向代理配置，代理到后端API服务器localhost:3000，启用SSL" \
  --type nginx \
  --output nginx.conf
```

## 贡献

欢迎提交Issue和Pull Request！

### 开发指南

```bash
# 安装开发依赖
pip install -r requirements.txt

# 运行测试
pytest

# 代码格式化
black config_gen/
```

## 许可证

MIT License

## 致谢

- OpenAI GPT-4 API
- FastAPI
- Typer
