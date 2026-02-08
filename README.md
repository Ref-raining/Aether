# 🌌 Project Aether (Archipelago)

> **LBS 生成式"群岛"空间系统 — 基于 WorldLabs API 架构**

一个创新的 Web3D 应用，允许用户通过自然语言指令生成完整的 3D 世界，并将这些世界锚定在现实地理坐标上。采用 **异步任务队列** 模式（参考 World Labs API），支持多人实时漫游。

---

## 🎯 核心特性

### 🤖 AI 驱动的场景生成（WorldLabs 架构）
- **异步生成流程**: `POST /v1/generations` → 获取任务 ID → 轮询状态 → 下载场景数据
- **结构化场景协议**: 返回标准化的 JSON 描述（包含几何体、材质、光照、动画）
- **模板系统**: 支持赛博朋克、奇幻、低多边形等多种风格

### 🌍 LBS（地理空间）集成
- **PostGIS** 空间查询，查找附近的世界（`ST_DWithin`）
- **GeoIP** 自动定位用户（生产环境可接入 MaxMind）
- **坐标锚定**: 每个世界绑定真实地理坐标

### 🎮 实时多人联机
- **WebSocket** + Redis Pub/Sub 实现玩家状态同步
- 支持位置、旋转、动作实时广播
- 自动重连机制

### 🎨 WebGPU/Three.js 渲染
- **React-Three-Fiber (R3F)** 高性能 3D 渲染
- 支持动画（浮动、旋转）、光照（环境光、点光源、方向光）
- 动态场景解析器，从 JSON 生成 Three.js 对象

---

## 📦 技术栈

### 后端
| 技术 | 用途 |
|------|------|
| **FastAPI** | REST API 层 |
| **Celery + Redis** | 异步任务队列（模拟 AI 生成） |
| **PostgreSQL + PostGIS** | 地理空间数据库 |
| **MinIO** | S3 兼容对象存储（存储场景文件） |
| **SQLModel** | ORM（支持 async） |
| **WebSocket** | 实时通信 |

### 前端
| 技术 | 用途 |
|------|------|
| **Next.js 14** | React 框架（App Router） |
| **React-Three-Fiber** | Three.js React 封装 |
| **@react-three/drei** | R3F 工具库 |
| **Zustand** | 轻量级状态管理 |
| **TailwindCSS** | 样式框架 |

### 基础设施
- **Docker Compose** 编排所有服务
- **Dev Container** 支持（VSCode）
- **Monorepo** 结构（apps/web, apps/api, apps/worker）

---

## 🏗️ 项目结构

```
/
├── apps/
│   ├── web/               # Next.js 前端
│   │   ├── src/
│   │   │   ├── app/       # 页面（page.tsx, layout.tsx）
│   │   │   ├── components/
│   │   │   │   ├── SceneRenderer.tsx    # 3D 场景渲染器
│   │   │   │   ├── PromptPanel.tsx      # 提示词输入面板
│   │   │   │   └── StatusOverlay.tsx    # HUD 覆盖层
│   │   │   └── lib/
│   │   │       ├── api.ts        # API 客户端
│   │   │       ├── store.ts      # Zustand 状态管理
│   │   │       └── websocket.ts  # WebSocket 封装
│   │   ├── package.json
│   │   └── Dockerfile
│   │
│   ├── api/               # FastAPI 后端
│   │   ├── app/
│   │   │   ├── main.py           # 应用入口
│   │   │   ├── config.py         # 配置（环境变量）
│   │   │   ├── db.py             # 数据库会话
│   │   │   ├── models.py         # SQLModel 数据模型
│   │   │   ├── schemas.py        # Pydantic schemas
│   │   │   ├── celery_app.py     # Celery 实例
│   │   │   ├── storage.py        # MinIO 工具
│   │   │   └── routers/
│   │   │       ├── generations.py  # /v1/generations
│   │   │       ├── worlds.py       # /v1/worlds
│   │   │       ├── geo.py          # /v1/geo
│   │   │       ├── users.py        # /v1/users
│   │   │       └── realtime.py     # WebSocket /ws
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   │
│   └── worker/            # Celery Worker
│       ├── worker/
│       │   ├── celery_app.py        # Celery 实例
│       │   ├── tasks.py             # 生成任务（generate_scene）
│       │   └── scene_templates.py   # 场景模板库
│       ├── requirements.txt
│       └── Dockerfile
│
├── packages/
│   └── shared/
│       └── types.ts       # 共享 TypeScript 类型
│
├── infra/
│   └── .devcontainer/
│       └── devcontainer.json
│
├── docker-compose.yml     # 编排 6 个服务
├── .gitignore
└── README.md              # 本文件
```

---

## 🚀 快速开始

### 先决条件
- **Docker** & **Docker Compose**
- **Node.js 20+**（如需本地运行前端）
- **Python 3.12+**（如需本地运行后端）

### 1️⃣ 启动所有服务

```bash
# 克隆仓库
git clone https://github.com/Ref-raining/Aether.git
cd Aether

# 启动 Docker Compose（首次需要构建镜像）
docker-compose up --build
```

服务将在以下端口启动：
- **前端 (Next.js)**: http://localhost:3000
- **后端 (FastAPI)**: http://localhost:8000
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379
- **MinIO UI**: http://localhost:9001
- **MinIO API**: http://localhost:9000

### 2️⃣ 访问应用

打开浏览器访问 **http://localhost:3000**

### 3️⃣ 测试 API

```bash
# 健康检查
curl http://localhost:8000/health

# 创建世界
curl -X POST http://localhost:8000/v1/worlds \
  -H "Content-Type: application/json" \
  -d '{"name": "测试世界", "lat": 35.6586, "lon": 139.7454}'

# 提交生成任务（替换 <world_id>）
curl -X POST http://localhost:8000/v1/generations \
  -H "Content-Type: application/json" \
  -d '{
    "world_id": "<world_id>",
    "prompt": "浮空的赛博朋克岛屿，霓虹塔楼和全息环",
    "style": "cyberpunk"
  }'

# 轮询任务状态（替换 <generation_id>）
curl http://localhost:8000/v1/generations/<generation_id>
```

---

## 📖 API 文档

### 模块 A：场景生成（异步）

#### `POST /v1/generations`
提交一个新的场景生成任务。

**Request Body:**
```json
{
  "world_id": "uuid",
  "prompt": "浮空的赛博朋克岛屿",
  "style": "cyberpunk",
  "modifications": {}
}
```

**Response (202 Accepted):**
```json
{
  "id": "gen_abc123",
  "world_id": "...",
  "prompt": "...",
  "style": "cyberpunk",
  "status": "PENDING",
  "created_at": "2026-02-08T12:00:00Z"
}
```

---

#### `GET /v1/generations/{id}`
轮询任务状态，完成后返回 `result_json`。

**Response (COMPLETED):**
```json
{
  "id": "gen_abc123",
  "status": "COMPLETED",
  "result_json": {
    "scene": { "camera": {...}, "environment": {...} },
    "entities": [ ... ]
  }
}
```

---

#### `GET /v1/generations/{id}/assets`
重定向到 MinIO 下载生成的场景文件（`.json` / `.glb`）。

---

### 模块 B：空间与漫游

#### `GET /v1/worlds/nearby?lat=35.6586&lon=139.7454&radius=5000`
返回附近的世界列表（PostGIS 空间查询）。

**Response:**
```json
[
  {
    "id": "world_xyz",
    "name": "赛博东京",
    "lat": 35.66,
    "lon": 139.75,
    "distance_m": 1234.56,
    "current_asset_url": "http://minio/..."
  }
]
```

---

### 模块 C：实时联机

#### `WebSocket /ws/worlds/{world_id}/join`

**客户端发送:**
```json
{
  "position": [0, 1, 0],
  "rotation": [0, 0, 0, 1],
  "action": "walk"
}
```

**服务端广播:**
```json
{
  "type": "player_update",
  "player_id": "abc12345",
  "position": [0, 1, 0],
  "rotation": [0, 0, 0, 1],
  "action": "walk"
}
```

---

## 🎨 场景数据协议（WorldLabs JSON）

生成的场景 JSON 遵循以下规范：

```json
{
  "scene": {
    "camera": { "position": [0, 5, 10], "fov": 75 },
    "environment": {
      "sky": { "type": "gradient", "args": ["#111", "#333"] },
      "physics": { "gravity": [0, -9.8, 0] }
    }
  },
  "entities": [
    {
      "name": "base_island",
      "type": "mesh",
      "geometry": "cylinder",
      "args": [10, 8, 2, 6],
      "position": [0, -1, 0],
      "material": { "color": "#2a2a2a", "roughness": 0.8 },
      "physics": "fixed"
    },
    {
      "name": "floating_crystal",
      "type": "mesh",
      "geometry": "octahedron",
      "position": [0, 10, 0],
      "material": { "emissive": "#ff00ff", "emissiveIntensity": 0.8 },
      "animation": { "type": "float", "amplitude": 1.0, "speed": 0.5 },
      "physics": "dynamic"
    }
  ]
}
```

---

## 🛠️ 开发

### 本地开发（不使用 Docker）

#### 后端
```bash
cd apps/api
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

#### Worker
```bash
cd apps/worker
pip install -r requirements.txt
celery -A worker.celery_app worker --loglevel=info
```

#### 前端
```bash
cd apps/web
npm install
npm run dev
```

---

### 数据库迁移（Alembic）

```bash
cd apps/api
alembic init alembic
# 编辑 alembic.ini 和 env.py，然后：
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

---

## 🧪 测试场景

### 预设提示词示例

| 提示词 | 风格 | 预期场景 |
|--------|------|----------|
| "浮空的赛博朋克岛屿，霓虹塔楼" | cyberpunk | 粉/青霓虹灯光，全息环 |
| "奇幻森林，魔法树与瀑布" | fantasy | 绿色树冠，金色光球 |
| "低多边形宇宙空间站" | low-poly | 简化几何体，工业风 |

---

## 📊 性能优化

### 前端
- 使用 `dynamic import` 延迟加载 Three.js 场景
- 限制场景实体数量（建议 < 100）
- 使用 `InstancedMesh` 批量渲染相同几何体

### 后端
- Redis 缓存频繁查询的世界数据
- PostGIS 空间索引（`CREATE INDEX ON worlds USING GIST (geo_anchor)`）
- Celery 并发数按 CPU 核心调整

---

## 🚧 路线图

- [ ] **真实 AI 集成**: 接入 Stable Diffusion / ControlNet 生成纹理
- [ ] **GLTF 导入**: 支持用户上传自定义 3D 模型
- [ ] **语音输入**: 语音转文字生成世界
- [ ] **移动端适配**: React Native / WebXR
- [ ] **区块链存储**: 将世界元数据存储在链上（IPFS + NFT）
- [ ] **多语言 NPC**: LLM 驱动的可对话 NPC

---

## 📄 许可证

MIT License © 2026 Project Aether

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

**开发规范:**
- 使用 `black` 格式化 Python 代码
- 使用 `prettier` 格式化 TypeScript 代码
- 遵循 [Conventional Commits](https://www.conventionalcommits.org/)

---

## 📧 联系

- **GitHub**: [@Ref-raining](https://github.com/Ref-raining)
- **项目地址**: https://github.com/Ref-raining/Aether

---

## 🎉 致谢

本项目灵感来源于:
- **World Labs** — 异步 3D 生成 API 架构
- **A-Frame / react-xr** — WebXR 生态
- **Decentraland / The Sandbox** — 去中心化虚拟世界

特别感谢开源社区的所有贡献者！