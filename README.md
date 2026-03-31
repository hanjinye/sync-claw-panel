# sync-claw-panel

`sync_memery / sync-claw-cloud` 的管理看板。

## 功能

- 管理员登录后查看全部 `memories`、`conversation_turns`、`profile_documents`、`profile_sync_events`
- 普通用户登录后按 `account_id` 查看自己的消息记录
- 新增 `panel_users`、`panel_admin_users` 用于后台身份管理
- 后端使用 FastAPI + JWT
- 前端使用 Vue 3 + Vuetify
- 使用 Docker Compose 部署

## 目录

- [backend](/Users/kithan/workspace/qitian/sync-claw-panel/backend)
- [frontend](/Users/kithan/workspace/qitian/sync-claw-panel/frontend)
- [docker-compose.yml](/Users/kithan/workspace/qitian/sync-claw-panel/docker-compose.yml)
- [backend/sql-init-panel.sql](/Users/kithan/workspace/qitian/sync-claw-panel/backend/sql-init-panel.sql)

## 数据说明

当前业务数据来自 `sync_claw_cloud` 现有表：

- `memories`
- `conversation_turns`
- `profile_documents`
- `profile_sync_events`

`soul` 管理实际来自 `profile_documents.doc_key = 'soul_md'`。

## 权限模型

- 管理员：查看全部数据，创建和管理后台用户
- 普通用户：仅查看 `conversation_turns.account_id = panel_users.account_id` 的消息记录

## 快速启动

1. 复制环境变量文件

```bash
cp .env.example .env
```

2. 安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

cd frontend
pnpm install
cd ..
```

3. 启动容器

```bash
docker compose up --build
```

4. 打开页面

- 前端：[http://localhost:5173](http://localhost:5173)
- 后端健康检查：[http://localhost:8000/health](http://localhost:8000/health)

## 默认管理员

后端启动时会自动创建默认管理员，默认值来自环境变量：

- 用户名：`admin`
- 密码：`admin123456`

生产环境必须改掉。

## 数据库初始化

后端会在启动时自动创建 `panel_users` 和 `panel_admin_users`。

如果你要手工执行初始化 SQL，可以使用：

```bash
psql -h 106.54.212.240 -U postgres -d sync_claw -f backend/sql-init-panel.sql
```

## 后续建议

- 为普通用户补个人资料页和密码修改页
- 为管理员补编辑/禁用用户 UI
- 给表格加入服务端排序、时间过滤和详情抽屉
