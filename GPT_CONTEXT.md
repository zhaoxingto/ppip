# GPT_CONTEXT

## 项目目标
- 构建基于 FastAPI 后端与 Vue 前端的多租户 SaaS 进销存系统。
- 支撑订单→排产→生产→入库→发货→收款的全流程，覆盖 BOM、库存、账务、报表与提醒。

## 技术栈与基础约定
- 后端：FastAPI + SQLAlchemy（支持 async），Alembic 管理迁移，Pydantic 定义 Schema。
- 前端：Vue 3 + Vite + Pinia，Naive UI 作为主要组件库，Axios 封装 API。
- 数据库：PostgreSQL，默认列级多租户隔离，关键表启用 Row Level Security。
- 身份认证：OAuth2 Password + JWT（Access/Refresh），令牌内包含 `tenant_id` 与角色信息。
- 日志与审计：统一记录用户、租户、操作实体、快照，关键操作需追溯。

## 多租户策略
- 所有业务表带 `tenant_id`，联合唯一索引必须包含 `tenant_id`，避免跨租户冲突。
- API 入口解析 JWT 后写入会话上下文，并执行 `SET app.tenant_id = :tenant_id`。
- PostgreSQL 启用行级安全策略：`USING (tenant_id = current_setting('app.tenant_id')::uuid)`。
- 为大租户预留迁移至独立 schema 的能力，保持模型层兼容。

## 核心模块
- 租户与权限：租户、用户、角色、权限、审计日志。
- 基础资料：仓库、客户、供应商、单位、商品、商品变体、BOM。
- 销售管理：销售订单、订单行、付款策略、付款计划，联动排产。
- 生产排产：排产单、排产行、工序任务、生产回执、物料发料。
- 库存物流：库存余额、库存流水、包装、发货单、发货明细。
- 财务账务：应收、收款、信用单、账龄快照。
- 支撑组件：待办任务、提醒规则、报表缓存、打印模板。

## 核心实体要点
- 主键统一使用 UUID（按需替换为雪花 ID），必要时与 `tenant_id` 组成联合主键或唯一约束。
- `sales_order`：`order_no` 租户内唯一，状态枚举 `DRAFT / PENDING / PRODUCING / READY / SHIPPED / CANCELLED`。
- `sales_order_line`：记录 `production_status`（`PENDING / PLANNED / IN_PROGRESS / DONE`）、`finished_qty`、`shipped_qty`。
- `production_plan` / `production_plan_line`：支持合并多订单行，维护 `reserved_qty` 与优先级。
- `production_task`：按工序/工作中心拆分；`production_report` 记录产量、不良、附件与审批。
- `inventory_transaction`：保存 `txn_type`、产品、仓库、批次、数量、引用来源，并驱动 `inventory_balance`。
- `payment_schedule`：依据策略生成付款节点，关联 `receivable`，支持逾期提醒。
- `package` / `package_item`：存储包装尺寸、收货信息、标签模板。
- `task_center_item` 汇总待排产、待入库、待发货、待收款；`notification_rule` 定义提醒策略。

## 业务流程概览
1. 前台创建订单，选择付款策略，进入排产池。
2. 手动排产将订单行转为生产计划，自动拉取 BOM 原料需求，可手工调整。
3. 车间按生产计划执行，日报产量；前台审核后入库，生成库存流水。
4. 订单行全部完工进入待发货，安排包装、打印标签，出库生成发货单。
5. 按付款节点生成应收，记录收款/欠款；逾期触发提醒，报表展示销售、生产、库存、客户分析。

## 项目目录结构
```
repo/
├─ backend/
│  ├─ alembic/              # 迁移脚本、env 配置
│  ├─ app/
│  │  ├─ api/               # 路由入口（按领域拆分模块）
│  │  ├─ core/              # 配置、启动项、依赖注入、日志
│  │  ├─ models/            # SQLAlchemy ORM 模型
│  │  ├─ schemas/           # Pydantic Schema
│  │  ├─ services/          # 业务服务层
│  │  ├─ repositories/      # 数据访问层抽象
│  │  ├─ tasks/             # 异步任务（Celery/RQ）
│  │  ├─ utils/             # 通用工具、常量
│  │  └─ main.py            # FastAPI 入口
│  ├─ tests/                # Pytest 用例
│  └─ pyproject.toml        # 后端依赖与配置
├─ frontend/
│  ├─ src/
│  │  ├─ api/               # Axios 封装、请求定义
│  │  ├─ assets/            # 静态资源
│  │  ├─ components/        # 通用组件（基于 Naive UI 二次封装）
│  │  ├─ composables/       # 组合式函数、业务逻辑复用
│  │  ├─ layouts/           # 页面布局
│  │  ├─ pages/             # 视图页面（按业务模块组织）
│  │  ├─ router/            # Vue Router 定义，含权限守卫
│  │  ├─ stores/            # Pinia 状态管理
│  │  ├─ styles/            # 全局样式、主题、Naive UI 定制
│  │  ├─ utils/             # 前端工具函数、常量
│  │  └─ main.ts            # 前端入口
│  ├─ public/               # 静态公开资源
│  ├─ tests/                # 前端单元/组件测试（Vitest）
│  └─ package.json          # 前端依赖与脚本
├─ infra/
│  ├─ docker/               # Dockerfile、Compose、部署脚本
│  ├─ scripts/              # 初始化、运维脚本
│  └─ k8s/                  # 若使用 Kubernetes 的部署清单
├─ docs/                    # 需求文档、API 规范、ER 图
├─ GPT_CONTEXT.md           # GPT 协作上下文（本文件）
├─ README.md                # 项目说明
└─ .github/ci 或类似目录    # CI/CD 配置（GitHub Actions 等）
```
- 推荐在前端 `components/naive/` 目录集中封装 Naive UI 的二次组件，统一主题与交互。
- `frontend/src/styles` 可维护 `n-theme-overrides.ts`，实现多租户主题扩展或深浅色切换。
- `backend/app/core/config.py` 管理多租户、数据库、JWT、跨域、日志等配置项。
- `infra/scripts` 存放一键启动、数据种子、备份恢复等脚本。

## 数据库迁移顺序
1. **租户与权限**：`tenant`、`user`、`tenant_user`、`role`、`permission`、`role_permission`、`user_role`、`audit_log`。
2. **基础资料**：`warehouse`、`customer`、`supplier`、`unit`、`product`、`product_variant`、`bom`、`bom_item`。
3. **销售管理**：`sales_order`、`sales_order_line`、`payment_strategy`、`payment_schedule`。
4. **生产排产**：`production_plan`、`production_plan_line`、`production_task`、`production_report`、`material_issue`。
5. **库存物流**：`inventory_balance`、`inventory_transaction`、`package`、`package_item`、`shipment`、`shipment_item`。
6. **财务账务**：`receivable`、`payment`、`credit_note`、`aging_snapshot`。
7. **支撑组件**：`task_center_item`、`notification_rule`、`report_cache` 等。

## 开发建议
- 每个阶段完成后编写 Alembic 迁移、单元测试与最小 API，运行集成测试验证数据链路。
- 利用 SQLAlchemy Session 中间件自动注入 `tenant_id`，减少漏加过滤条件的风险。
- 报表可通过视图或物化视图实现，再结合 `report_cache` 做缓存。
- 核心指标：库存准确率、生产达成率、订单完工率、账龄控制。
- 通知渠道：站内消息 + 邮件/企业微信，提醒排产、入库、发货、收款等关键事件。
