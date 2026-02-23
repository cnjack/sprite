# Sprite 用户系统集成文档

## 概述

本文档总结了 Sprite 项目的完整用户系统集成，包括用户认证、素材管理和导航结构改造。

## 主要功能

### 1. 用户认证系统

- **注册/登录**: 支持用户名 + 密码注册和登录
- **JWT Token**: 7 天有效期的 JWT 认证
- **密码安全**: 使用 bcrypt 进行密码哈希
- **自动登录**: 刷新页面时自动恢复登录状态

### 2. 用户 Profile

- **查看资料**: 显示用户名、邮箱、注册时间
- **编辑资料**: 可修改显示名称、简介、头像 URL
- **登出功能**: 清除本地认证状态

### 3. 素材用户隔离

- **用户专属数据**: 每个用户只能看到自己的项目和素材
- **数据库关联**: 所有项目和素材关联到用户 ID
- **自动迁移**: 现有数据自动关联到系统用户

### 4. 导航结构调整

```
原导航: Dashboard | Generator | Projects | Assets
新导航: Dashboard | Create | Projects | Assets + [用户菜单]
```

用户菜单包含：Profile、Settings、Sign Out

## 文件结构

### 后端新增文件
```
backend/src/sprite/users/
├── __init__.py          # 模块导出
├── models.py            # User 数据模型
├── auth.py              # JWT 认证和密码哈希
├── storage.py           # 用户数据存储
└── routes.py            # 用户 API 路由

backend/scripts/
└── migrate_to_users.py  # 数据库迁移脚本
```

### 前端新增文件
```
frontend/src/
├── api/
│   ├── types/
│   │   └── user.ts          # 用户类型定义
│   └── user.ts              # 用户 API 客户端
├── views/
│   ├── LoginView.vue        # 登录/注册页面
│   └── ProfileView.vue      # 用户 Profile 页面
```

### 修改的关键文件

**后端:**
- `backend/src/sprite/main.py` - 集成用户路由
- `backend/src/sprite/core/config.py` - 添加 SECRET_KEY 配置
- `backend/src/sprite/services/asset_storage.py` - 添加用户隔离支持
- `backend/src/sprite/services/asset_service.py` - 更新为使用用户 ID
- `backend/src/sprite/api/routes/assets.py` - 添加 JWT 认证依赖
- `backend/pyproject.toml` - 添加 passlib、pyjwt 依赖
- `backend/.env.example` - 添加 SECRET_KEY 配置

**前端:**
- `frontend/src/router/index.ts` - 添加认证路由守卫，/generator → /create
- `frontend/src/api/index.ts` - 更新拦截器支持 JWT Token
- `frontend/src/api/index.ts` - 添加用户 API 客户端
- `frontend/src/stores/auth.ts` - 支持 JWT Token 存储和管理
- `frontend/src/components/layout/PixelHeader.vue` - 新导航结构 + 用户下拉菜单
- `frontend/src/components/layout/PixelSidebar.vue` - 更新菜单项
- `frontend/src/views/HomeView.vue` - 更新跳转路由
- `frontend/src/views/LandingView.vue` - 添加登录按钮
- `frontend/src/App.vue` - LandingView 不使用 AppLayout

## 快速开始

### 1. 安装依赖

```bash
# 后端
cd backend
uv sync

# 前端
cd frontend
pnpm install
```

### 2. 配置环境变量

```bash
cd backend
cp .env.example .env

# 编辑 .env 文件，至少配置
设置 SPRITE_SECRET_KEY
# 如果使用 AI 生成功能，还需要设置 SPRITE_IMAGE_API_KEY
```

生成 SECRET_KEY:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 3. 运行数据库迁移

```bash
cd backend
uv run python scripts/migrate_to_users.py
```

这将：
- 创建 users 表
- 添加 user_id 列到 projects 和 assets 表
- 创建系统用户关联现有数据

### 4. 启动服务

```bash
# 终端 1 - 启动后端
cd backend
uv run uvicorn sprite.main:app --reload --host 0.0.0.0 --port 8000

# 终端 2 - 启动前端
cd frontend
pnpm dev
```

访问 http://localhost:5173

### 5. 使用一键启动脚本

```bash
./scripts/setup-dev.sh
```

此脚本会自动：
- 创建 .env 文件
- 生成 SECRET_KEY
- 运行数据库迁移

## API 端点

### 认证相关

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| POST | /v1/auth/register | 用户注册 | 无 |
| POST | /v1/auth/login | 用户登录 | 无 |
| GET | /v1/auth/me | 获取当前用户 | JWT |
| PUT | /v1/auth/me | 更新用户信息 | JWT |
| GET | /v1/users/{id} | 获取用户公开信息 | 可选 |

### 项目相关 (需要 JWT 认证)

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /v1/projects | 获取当前用户的所有项目 |
| POST | /v1/projects | 创建新项目 |
| GET | /v1/projects/{id} | 获取项目详情 |
| PATCH | /v1/projects/{id} | 更新项目 |
| DELETE | /v1/projects/{id} | 删除项目 |

### 素材相关 (需要 JWT 认证)

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /v1/assets | 获取当前用户的所有素材 |
| GET | /v1/assets/{id} | 获取素材详情 |
| POST | /v1/projects/{id}/assets | 创建新素材 |
| DELETE | /v1/assets/{id} | 删除素材 |
| GET | /v1/assets/{id}/download | 下载 sprite sheet |

## 路由结构

| 路径 | 组件 | 认证要求 | 描述 |
|------|------|---------|------|
| `/` | LandingView | 无 | 落地页 |
| `/login` | LoginView | 仅访客 | 登录/注册页 |
| `/dashboard` | HomeView | **需要** | 仪表盘 |
| `/create` | GeneratorView | **需要** | 创建 sprite |
| `/projects` | ProjectsView | **需要** | 项目列表 |
| `/projects/:id` | ProjectDetailView | **需要** | 项目详情 |
| `/assets` | AssetsView | **需要** | 素材列表 |
| `/assets/:id` | AssetDetailView | **需要** | 素材详情 |
| `/profile` | ProfileView | **需要** | 用户资料 |
| `/settings` | SettingsView | **需要** | 设置 |

## 安全考虑

1. **密码安全**: 使用 bcrypt 哈希，防止明文存储
2. **JWT 签名**: 使用强随机密钥签名
3. **速率限制**: 登录接口限制 10 次/分钟
4. **SQL 注入防护**: 使用参数化查询
5. **HTTPS**: 生产环境必须使用 HTTPS

## 向后兼容

- 保留 API Key 认证支持
- JWT Token 优先级更高
- 现有数据自动关联到系统用户
- 未登录用户访问受保护路由会重定向到登录页

## 数据库结构

```sql
-- 用户表
CREATE TABLE users (
    id TEXT PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    display_name TEXT,
    bio TEXT,
    avatar_url TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- 项目表 (添加 user_id)
CREATE TABLE projects (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 素材表 (添加 user_id)
CREATE TABLE assets (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    name TEXT NOT NULL,
    prompt TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'processing',
    sprite_sheet_url TEXT,
    metadata TEXT,
    code TEXT,
    quality_metrics TEXT,
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (project_id) REFERENCES projects(id)
);
```

## 常见问题

### Q: 忘记密码怎么办？
A: 当前版本不支持密码重置。可以删除数据库重新注册，或手动更新数据库中的密码哈希。

### Q: 如何更改 SECRET_KEY？
A: 修改 `backend/.env` 中的 `SPRITE_SECRET_KEY`，然后重启后端服务。注意：更改后所有现有 token 会失效。

### Q: 现有数据会丢失吗？
A: 不会。迁移脚本会创建系统用户并将现有数据关联到该用户。

### Q: 可以禁用用户认证吗？
A: 当前版本认证是强制的。如需禁用，可以修改 API 路由中的依赖。

## 待开发功能

1. 密码重置（邮件）
2. 邮箱验证
3. 双因素认证 (2FA)
4. OAuth 第三方登录（GitHub/Google）
5. 用户头像本地上传
6. 管理员后台
7. 用户数据统计

## 技术支持

如有问题，请查看：
- [主 AGENTS.md](AGENTS.md) - AI agent 总指南
- [backend/AGENTS.md](backend/AGENTS.md) - 后端开发指南
- [frontend/AGENTS.md](frontend/AGENTS.md) - 前端开发指南
