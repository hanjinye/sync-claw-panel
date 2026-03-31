# sync-claw-panel 设计

## 目标

构建一个 `sync_memery / sync-claw-cloud` 的管理看板，支持管理员和普通用户登录。

- 管理员查看全部 `memories`、`conversation_turns`、`profile_documents`、`profile_sync_events`
- 普通用户按 `account_id` 查看自己的消息记录
- 单独新增 `panel_users` 和 `panel_admin_users` 表承载后台登录身份
- 使用 FastAPI、JWT、Vue 3、Vuetify，并通过 Docker 部署

## 数据边界

- 业务主数据继续使用已有 `sync_claw_cloud` 表
- `soul` 管理来自 `profile_documents.doc_key = 'soul_md'`
- 普通用户只开放消息记录，因为当前 `memories`、`profile_documents` 缺少稳定的用户归属字段

## 实现方案

- 后端：FastAPI + SQLAlchemy + JWT + PostgreSQL
- 前端：Vue 3 + Vite + TypeScript + Vuetify + Pinia + Vue Router
- 部署：`docker-compose` 管理前后端容器
- 初始化：后端启动时自动创建管理后台表和默认管理员
