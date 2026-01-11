# SaaS Inventory Backend

## 安装依赖
```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate   # PowerShell 使用 `.venv\Scripts\Activate.ps1`
pip install --upgrade pip
pip install -e .[dev]      # 开发模式安装主模块及调试工具
```
若不需要调试工具，可使用 `pip install -e .`。

## 配置环境
- 将 `.env.example` 复制为 `.env`，修改为实际配置。默认连接本地 PostgreSQL（账号 `postgres` / 密码 `postgres`，数据库 `saas_inventory`）。
- 若尚未创建数据库，可执行：
  ```bash
  createdb saas_inventory
  ```
  也可以通过 psql 或图形化工具手动创建。
- 若开发阶段希望改用 SQLite，可设置 `DATABASE_URL=sqlite+aiosqlite:///./data/dev.db`。

## 运行服务
```bash
uvicorn app.main:app --reload
```
默认监听 `http://127.0.0.1:8000`。根路由 `GET /` 返回欢迎信息，`GET /api/v1/health` 用于健康检查。

### 登录方式说明
- 认证接口 `POST /api/v1/auth/login` 支持用户名或手机号登录，通过 `login_type` 指定 `username` / `phone`，`identifier` 填写对应用户名/手机号，`password` 填写明文密码。
- 超级管理员默认凭据配置在 `.env` 的 `SUPER_ADMIN_USERNAME` / `SUPER_ADMIN_PASSWORD` 中，修改后需重启服务生效。
- 公司管理员可以在前端“设置 > 账号管理”或通过后端接口 `/api/v1/users/me/accounts` 创建、删除子账号，子账号默认角色为 `user`，使用创建时设置的用户名/手机号与密码登录。

## 运行测试
```bash
pytest
```

## 关键依赖说明
- `fastapi`：Web 框架。
- `uvicorn[standard]`：ASGI 服务器。
- `pydantic` / `pydantic-settings` / `python-dotenv`：数据模型与配置管理。
- `sqlalchemy` / `asyncpg` / `alembic`：数据库 ORM、驱动与迁移。
- `passlib[bcrypt]`：密码哈希。
- `python-jose[cryptography]`：JWT 生成与校验。
- 开发工具：`pytest`、`pytest-asyncio`、`httpx`、`ruff`、`black` 等。
