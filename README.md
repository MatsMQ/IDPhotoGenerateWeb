# 图一乐 - 智能证件照处理系统

**MatsMQ**

一个基于 Vue 3 + FastAPI + Celery 的全栈 Web 应用，提供用户注册登录、图片上传、证件照智能处理（基于 HivisionIDPhotos）、处理历史记录等功能。

---

## 项目结构

```
Graduate_Work/
├── backend/                      # 后端服务
│   ├── src/
│   │   ├── api/                  # API 路由
│   │   │   └── v1/endpoints/     # 接口端点 (auth, users, images, history)
│   │   ├── core/                 # 核心配置
│   │   │   ├── config.py         # 应用配置
│   │   │   ├── celery_config.py  # Celery 任务队列配置
│   │   │   ├── database.py       # 数据库配置 (Tortoise ORM + MySQL)
│   │   │   └── security.py       # 安全/认证工具
│   │   ├── crud/                 # 数据库操作层
│   │   ├── models/               # 数据模型 (user, image, process_history)
│   │   ├── schemas/              # Pydantic 序列化模型
│   │   ├── services/             # 业务服务层 (邮件, 图像处理)
│   │   ├── tasks/                # Celery 异步任务
│   │   ├── uploads/              # 用户上传文件存储
│   │   ├── processed/            # 处理后文件存储
│   │   └── main.py               # FastAPI 应用入口
│   └── .env                      # 环境变量配置文件
├── frontend/                     # 前端项目
│   └── src/
│       ├── api/                  # 前端 API 封装 (axios)
│       ├── components/           # 公共组件
│       ├── router/               # Vue Router 路由
│       ├── stores/               # Pinia 状态管理
│       ├── views/                # 页面视图
│       │   ├── Home.vue          # 首页
│       │   ├── Login.vue         # 登录
│       │   ├── Register.vue      # 注册
│       │   ├── Images.vue        # 图片管理
│       │   ├── IDPhoto.vue       # 证件照处理
│       │   └── History.vue       # 处理历史
│       ├── App.vue               # 根组件
│       └── main.js               # 入口文件
├── HivisionIDPhotos-1.3.1/       # 证件照处理 AI 引擎
└── start_project.bat             # 项目一键启动脚本
```

---

## 技术栈

| 层级 | 技术 |
|------|------|
| **前端** | Vue 3 + Vite + Element Plus + Pinia + Vue Router + Axios |
| **后端** | Python FastAPI + Tortoise ORM + MySQL + Celery + Redis |
| **AI 引擎** | HivisionIDPhotos (证件照智能处理) |
| **认证** | JWT 令牌认证 + 邮箱验证码 |

---

## 功能特性

- ✅ **用户系统** — 注册、登录、邮箱验证、JWT 鉴权
- ✅ **图片上传** — 支持 jpg/png/gif/webp 等多种格式，单文件最大 50MB
- ✅ **证件照处理** — 基于 HivisionIDPhotos 的 AI 证件照生成（背景替换、尺寸裁剪等）
- ✅ **异步处理** — 使用 Celery + Redis 实现异步任务队列，支持批量处理
- ✅ **历史记录** — 完整的图片处理历史追踪
- ✅ **现代前端** — Vue 3 响应式界面，Element Plus 组件库

---

## 环境要求

| 依赖 | 版本 |
|------|------|
| Python | ≥ 3.11 |
| Node.js | ≥ 18 |
| MySQL | ≥ 8.0 |
| Redis | ≥ 6.0 |
| Conda | (推荐) |

---

## 快速启动（一键启动）

在项目根目录下直接运行一键启动脚本：

```bash
start_project.bat
```

该脚本会自动启动以下四个服务：

| # | 服务 | 端口 | 说明 |
|---|------|------|------|
| 1 | **Backend Server** (FastAPI) | `http://localhost:8000` | 后端 API 服务 |
| 2 | **Celery Worker** | — | 异步任务处理 |
| 3 | **Hivision API** | `http://localhost:8080` | 证件照 AI 处理引擎 |
| 4 | **Frontend Dev Server** (Vite) | `http://localhost:3000` | 前端开发服务器 |

---

## 手动启动（分步）

### 1. 启动后端

```bash
cd backend/src
conda activate python-web
python -m uvicorn main:app --reload
```

### 2. 启动 Celery Worker

```bash
cd backend/src
conda activate python-web
python -m celery -A core.celery_config worker --loglevel=info --pool=solo
```

### 3. 启动 HivisionIDPhotos 引擎

```bash
cd HivisionIDPhotos-1.3.1
conda activate python-web
python deploy_api.py
```

### 4. 启动前端

```bash
cd frontend
npm run dev
```

---

## 环境变量配置

在 `backend/.env` 中配置以下内容：

```env
# 数据库配置
DATABASE_URL=mysql://root:password@127.0.0.1:3306/fastapi
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_DATABASE=fastapi

# JWT 密钥
SECRET_KEY=your-secret-key

# 邮件配置（QQ邮箱示例）
SMTP_HOST=smtp.qq.com
SMTP_PORT=587
SMTP_USER=your_email@qq.com
SMTP_PASSWORD=your_auth_code
SMTP_FROM=your_email@qq.com

# 前端地址
FRONTEND_URL=http://localhost:3000
```

---

## API 接口概览

| 路径 | 方法 | 说明 |
|------|------|------|
| `/api/v1/auth/register` | POST | 用户注册 |
| `/api/v1/auth/login` | POST | 用户登录 |
| `/api/v1/auth/verify-email` | POST | 邮箱验证 |
| `/api/v1/users/me` | GET | 获取当前用户信息 |
| `/api/v1/images/upload` | POST | 上传图片 |
| `/api/v1/images/` | GET | 获取图片列表 |
| `/api/v1/images/{id}` | DELETE | 删除图片 |
| `/api/v1/images/process/{image_id}` | POST | 提交图片处理任务 |
| `/api/v1/images/process/batch` | POST | 批量提交处理任务 |
| `/api/v1/images/{image_id}/processed` | GET | 获取处理后的图片 |
| `/api/v1/history/` | GET | 获取处理历史 |

---

## 开发说明

- 后端热重载：使用 `--reload` 参数启动 uvicorn，代码修改后自动重启
- 前端热更新：Vite 开发服务器支持 HMR 热模块替换
- 数据库迁移：Tortoise ORM 在启动时会自动同步模型到数据库（`generate_schemas=True`）

---

## 许可证

本项目仅供学习和研究使用。