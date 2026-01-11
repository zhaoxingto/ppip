# API 规范（草案）

> 说明：以下为初版接口草图，采用 REST 风格，所有响应使用 JSON，示例以 `/api/v1` 为前缀。请求需携带 `Authorization: Bearer <access_token>`，多租户上下文由 JWT 中的 `tenant_id` 提供。

## 通用约定
- 时间字段使用 ISO8601（UTC），例如 `2025-01-20T08:30:00Z`。
- 列表接口支持分页参数：`page`（默认 1）、`page_size`（默认 20，最大 100）。
- 支持通用查询参数：`keyword`（模糊搜索）、`status`、`date_from/date_to`。
- 错误格式：
```json
{
  "detail": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "订单不存在",
    "meta": {"order_id": "..."}
  }
}
```

## 鉴权与租户
- **注册公司**：`register_type` 传 `company`，需填写 `username`、`password`、`phone`、`email`、`company_name`；系统自动生成 5 位数字公司码。
- **加入公司**：`register_type` 传 `user`，需填写 `username`、`password`、`phone`、`email`、`company_code`。
- **创建租户**：`POST /api/v1/auth/tenants` 允许传 `name` 和可选 `code`；若 `code` 为空，系统同样自动生成 5 位数字公司码。
- `POST /api/v1/auth/login`：提交 `login_type`(`username`/`phone`) + `identifier` + `password`，返回 access / refresh token。
- `POST /api/v1/auth/refresh`：使用刷新令牌换取新的 token 对。
- `POST /api/v1/auth/logout`：吊销当前访问令牌，可选携带刷新令牌。
- `GET /api/v1/auth/me`：查看当前用户与公司信息。
- `GET /api/v1/users/me/menus`：根据角色返回菜单树（超级管理员/管理员/普通用户差异）。
- `POST /api/v1/auth/refresh`：刷新 access token。
- `POST /api/v1/tenants`：创建租户（仅系统管理员）。
- `GET /api/v1/tenants/current`：获取当前租户信息与套餐配置。
- `GET /api/v1/users/me`：获取当前用户信息与权限。

## 基础资料
- `GET /api/v1/warehouses` / `POST /api/v1/warehouses` / `PUT /api/v1/warehouses/{id}` / `DELETE ...`。
- `GET /api/v1/customers` / `POST /api/v1/customers` / `PUT ...`。
- `GET /api/v1/suppliers` / `POST ...`。
- `GET /api/v1/products`：支持按 SKU、名称、类别过滤。
- `POST /api/v1/products`：新增商品，可附带默认 BOM。
- `GET /api/v1/products/{id}/boms`：获取 BOM 列表；`POST` 创建新版本。
- `POST /api/v1/products/import`：CSV/Excel 导入（异步任务）。

## 销售订单
- `GET /api/v1/orders`：列表，支持状态、客户、交期范围筛选。
- `POST /api/v1/orders`：创建订单（含订单行、付款策略）。
- `GET /api/v1/orders/{id}`：订单详情（含排产、发货、收款进度）。
- `PUT /api/v1/orders/{id}`：更新基础信息。
- `POST /api/v1/orders/{id}/confirm`：状态流转至 `PENDING`。
- `POST /api/v1/orders/{id}/cancel`：取消订单。
- `GET /api/v1/orders/{id}/payment-schedules`：查看付款节点。

## 排产与生产
- `GET /api/v1/production/plans`：排产单列表，支持状态、仓库过滤。
- `POST /api/v1/production/plans`：创建排产单，可关联多条订单行。
- `POST /api/v1/production/plans/{id}/release`：下发至车间。
- `GET /api/v1/production/plans/{id}`：查看计划、物料需求、任务列表。
- `POST /api/v1/production/tasks/{id}/start` / `finish`：任务进度控制。
- `POST /api/v1/production/tasks/{id}/reports`：提交生产回执（产量、不良、附件）。
- `POST /api/v1/production/material-issues`：登记发料或退料。

## 库存与发货
- `GET /api/v1/inventory/balances`：按商品/仓库/批次查询库存余额。
- `GET /api/v1/inventory/transactions`：库存流水查询。
- `POST /api/v1/inventory/adjustments`：手工盘点/调整。
- `POST /api/v1/shipments`：创建发货单，选择订单行及数量。
- `POST /api/v1/shipments/{id}/confirm`：发货确认，写入库存流水。
- `GET /api/v1/packages` / `POST`：管理包装单与标签打印。
- `GET /api/v1/pending-shipments`：聚合待发货订单进度。

## 财务与收款
- `GET /api/v1/receivables`：列表，支持状态、客户、逾期筛选。
- `POST /api/v1/receivables/{id}/remind`：触发提醒任务。
- `POST /api/v1/payments`：登记收款（支持部分收款）。
- `GET /api/v1/payments`：收款记录查询。
- `POST /api/v1/credit-notes`：创建信用单并指定抵扣策略。
- `GET /api/v1/aging-snapshots`：账龄报表快照。

## 报表与任务
- `GET /api/v1/reports/sales`：销售统计（按时间、客户、商品）。
- `GET /api/v1/reports/production`：生产达成率、不良率。
- `GET /api/v1/reports/inventory`：库存余额、呆滞品分析。
- `GET /api/v1/reports/customer/{id}`：客户购买历史。
- `GET /api/v1/tasks`：待办任务列表；`PATCH /api/v1/tasks/{id}` 更新状态。
- `GET /api/v1/notifications/rules` / `POST`：提醒规则管理。

## Webhook / 集成（预留）
- `POST /api/v1/integrations/webhooks`：注册回调（如物流、财务系统）。
- `POST /api/v1/integrations/webhooks/{id}/test`：测试推送。

## 响应示例
**订单详情**
```json
{
  "order_id": "uuid",
  "order_no": "SO20250101",
  "status": "PRODUCING",
  "customer": {
    "id": "uuid",
    "name": "上海某公司"
  },
  "lines": [
    {
      "order_line_id": "uuid",
      "product": {
        "id": "uuid",
        "sku": "P-001",
        "name": "智能终端"
      },
      "ordered_qty": 100,
      "finished_qty": 60,
      "shipped_qty": 0,
      "production_status": "IN_PROGRESS",
      "plan_lines": [
        {
          "plan_id": "uuid",
          "plan_no": "PLAN-2401-01",
          "planned_qty": 60,
          "reserved_qty": 60,
          "tasks": [
            {"task_id": "uuid", "status": "IN_PROGRESS", "actual_start": "2025-01-03T01:00:00Z"}
          ]
        }
      ]
    }
  ],
  "payment_schedules": [
    {"trigger": "ON_ORDER", "percentage": 30, "status": "PAID"},
    {"trigger": "ON_PRODUCTION", "percentage": 40, "status": "DUE", "due_date": "2025-01-10"}
  ],
  "packages": [],
  "shipments": [],
  "receivables": [
    {"receivable_id": "uuid", "amount_due": 40000, "status": "OVERDUE", "due_date": "2025-01-08"}
  ],
  "audit": {
    "created_by": "uuid",
    "created_at": "2024-12-28T08:00:00Z",
    "updated_at": "2025-01-05T11:30:00Z"
  }
}
```

## 安全与限流
- 所有接口需通过 JWT 认证，关键操作需具备相应权限码（如 `order.create`、`production.release`）。
- 对写操作引入幂等键 `Idempotency-Key` 头，避免重复提交。
- 对耗时操作（导入、报表）采用异步任务 + 轮询/回调的方式。
- 建议加全局速率限制（如 `100 requests/min`），并在响应头返回 `X-RateLimit-Remaining`。

## 后续计划
- 细化请求/响应字段定义，生成 OpenAPI/Swagger 文档。
- 明确错误码体系与多语言提示。
- 为前端/三方集成提供 Postman Collection 与示例脚本。



