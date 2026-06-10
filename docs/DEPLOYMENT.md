# 多模态反诈智能体系统 - 部署文档

## 系统架构

本系统采用微服务架构，基于LangChain框架构建，包含以下核心模块：

- **后端服务**：FastAPI + LangChain
- **向量数据库**：ChromaDB
- **LLM服务**：Moonshot AI (Kimi)
- **Web前端**：Vue 3
- **安卓应用**：React Native / Kotlin

## 系统要求

### 硬件要求
- CPU: 4核+
- 内存: 8GB+
- 存储: 50GB+

### 软件要求
- Python 3.9+
- Node.js 18+
- Android Studio (安卓开发)

## 后端部署

### 1. 环境准备

```bash
# 克隆项目
cd anti_fraud_system/backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
# API密钥
MOONSHOT_API_KEY=your_moonshot_api_key_here
MOONSHOT_API_BASE=https://api.moonshot.cn/v1
MOONSHOT_MODEL=moonshot-v1-8k

# 数据库
DATABASE_URL=sqlite:///./antifraud.db

# 向量数据库
VECTOR_DB_PATH=./vector_db

# 安全配置
SECRET_KEY=your-secret-key-change-this-in-production
```

### 3. 加载初始数据

```bash
# 加载诈骗案例数据到向量数据库
python data_loader.py
```

### 4. 启动服务

```bash
# 开发模式
python -m app.main

# 生产模式
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

服务启动后访问：
- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

## Web前端部署

### 1. 安装依赖

```bash
cd anti_fraud_system/web-frontend
npm install
```

### 2. 配置API地址

创建 `.env.local` 文件：

```bash
VUE_APP_API_URL=http://localhost:8000/api/v1
```

### 3. 开发模式

```bash
npm run serve
```

访问 http://localhost:8080

### 4. 生产构建

```bash
npm run build
```

构建产物在 `dist/` 目录

## Docker部署

### 使用Docker Compose

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - MOONSHOT_API_KEY=${MOONSHOT_API_KEY}
    volumes:
      - ./data:/app/data
      - ./vector_db:/app/vector_db
    restart: always

  frontend:
    build: ./web-frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: always
```

启动：

```bash
docker-compose up -d
```

## 安卓应用部署

### 1. 环境配置

- 安装 Android Studio
- 配置 Android SDK
- 安装 React Native CLI 或准备 Kotlin 环境

### 2. 构建APK

```bash
cd anti_fraud_system/android-app

# 使用Gradle构建
./gradlew assembleRelease
```

APK输出路径：`app/build/outputs/apk/release/`

## 性能优化

### 1. LLM优化

- 使用流式响应减少等待时间
- 配置适当的max_tokens限制
- 使用缓存减少重复调用

### 2. 向量数据库优化

- 定期重建索引
- 限制返回结果数量
- 使用相似度阈值过滤

### 3. 系统优化

- 启用GZip压缩
- 配置CORS
- 使用Redis缓存（可选）

## 监控和维护

### 日志查看

```bash
# 查看应用日志
tail -f logs/app.log

# 查看API访问日志
tail -f logs/access.log
```

### 健康检查

```bash
curl http://localhost:8000/health
```

### 系统状态

访问管理接口：
```bash
curl http://localhost:8000/api/v1/admin/status
```

## 故障排查

### 常见问题

1. **LLM调用失败**
   - 检查API密钥配置
   - 验证网络连接
   - 查看API配额

2. **向量数据库加载慢**
   - 检查磁盘空间
   - 优化嵌入模型
   - 考虑增加内存

3. **前端无法连接后端**
   - 检查CORS配置
   - 验证API地址
   - 查看浏览器控制台

## 安全建议

1. **API密钥保护**
   - 使用环境变量
   - 定期更换密钥
   - 限制IP访问

2. **数据安全**
   - 启用HTTPS
   - 敏感数据加密
   - 定期备份

3. **访问控制**
   - 实现用户认证
   - 配置权限管理
   - 记录审计日志

## 更新维护

### 更新代码

```bash
git pull origin main
pip install -r requirements.txt  # 更新依赖
```

### 重建向量索引

```bash
python data_loader.py --rebuild
```

### 重启服务

```bash
docker-compose restart
```

## 联系支持

如有问题，请联系技术支持团队。
