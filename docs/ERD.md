# ERD 设计说明

## 概览
- 数据库基于 PostgreSQL，采用列级多租户隔离（所有表含 `tenant_id`）。
- 关键表启用 Row Level Security，策略：`tenant_id = current_setting(''app.tenant_id'')::uuid`。
- 主键默认使用 UUID；高频唯一索引需附带 `tenant_id`。

## 核心实体关系（Mermaid）
```mermaid
erDiagram
    TENANT ||--o{ TENANT_USER : has
    USER ||--o{ TENANT_USER : joins
    TENANT ||--o{ ROLE : owns
    ROLE ||--o{ ROLE_PERMISSION : grants
    PERMISSION ||--o{ ROLE_PERMISSION : defines
    TENANT_USER ||--o{ USER_ROLE : assigned
    ROLE ||--o{ USER_ROLE : contains
    TENANT ||--o{ WAREHOUSE : owns
    TENANT ||--o{ CUSTOMER : serves
    TENANT ||--o{ SUPPLIER : sources
    PRODUCT ||--o{ PRODUCT_VARIANT : variants
    PRODUCT ||--o{ BOM : has
    BOM ||--o{ BOM_ITEM : lists
    SALES_ORDER ||--o{ SALES_ORDER_LINE : includes
    SALES_ORDER_LINE }o--|| PRODUCT : references
    SALES_ORDER_LINE }o--|| PRODUCT_VARIANT : optional
    SALES_ORDER ||--o{ PAYMENT_SCHEDULE : splits
    PAYMENT_SCHEDULE ||--o{ RECEIVABLE : generates
    SALES_ORDER_LINE ||--o{ PRODUCTION_PLAN_LINE : schedules
    PRODUCTION_PLAN ||--o{ PRODUCTION_PLAN_LINE : aggregates
    PRODUCTION_PLAN_LINE ||--o{ PRODUCTION_TASK : breaks
    PRODUCTION_TASK ||--o{ PRODUCTION_REPORT : reports
    PRODUCTION_PLAN ||--o{ MATERIAL_ISSUE : consumes
    INVENTORY_TRANSACTION }o--|| PRODUCT : moves
    INVENTORY_TRANSACTION }o--|| WAREHOUSE : in
    INVENTORY_TRANSACTION ||--|{ INVENTORY_BALANCE : updates
    INVENTORY_TRANSACTION ||--o{ SHIPMENT_ITEM : references
    SHIPMENT ||--o{ SHIPMENT_ITEM : contains
    PACKAGE ||--o{ PACKAGE_ITEM : packs
    SALES_ORDER_LINE ||--o{ PACKAGE_ITEM : packed
    RECEIVABLE ||--o{ PAYMENT : settles
    CUSTOMER ||--o{ RECEIVABLE : owes
```

## 表结构要点
### 租户与权限
- `tenant(tenant_id, name, code, status, plan_id, plan_expiry, timezone, trial_ends_at, created_at, updated_at)`。
- `user(user_id, email, hashed_password, full_name, is_active, locale, last_login_at, created_at)`。
- `tenant_user(tenant_id, user_id, role_default_id, status, joined_at)`。
- `role(role_id, tenant_id, name, description, is_system, created_at)`。
- `permission(permission_id, code, name, module)`。
- `role_permission(tenant_id, role_id, permission_id, granted_at)`。
- `user_role(tenant_id, user_id, role_id, assigned_at)`。
- `audit_log(log_id, tenant_id, user_id, action, entity, entity_id, payload_snapshot, ip_address, created_at)`。

### 基础资料
- `warehouse(tenant_id, warehouse_id, code, name, address, contact, phone, is_default, status, created_at)`。
- `customer(tenant_id, customer_id, code, name, contact, email, phone, billing_address, shipping_address, credit_limit, payment_terms, status, created_at)`。
- `supplier` 结构同 `customer`，额外 `lead_time_days`。
- `unit(tenant_id, unit_id, code, name, precision)`。
- `product(tenant_id, product_id, sku, name, category_id, unit_id, is_material, is_batch_tracked, default_bom_version, status, description, created_at)`。
- `product_variant(tenant_id, variant_id, product_id, variant_code, attributes, barcode, package_uom_id, created_at)`。
- `bom(tenant_id, bom_id, product_id, version, is_default, effective_from, effective_to, notes)`。
- `bom_item(tenant_id, bom_item_id, bom_id, material_product_id, quantity, loss_rate, unit_id, position, alternate_group)`。

### 销售与生产
- `sales_order(tenant_id, order_id, order_no, customer_id, status, order_date, delivery_date, currency, payment_strategy_id, subtotal, tax_total, discount_total, grand_total, prepaid_amount, notes, created_by, created_at, updated_at)`。
- `sales_order_line(tenant_id, order_line_id, order_id, line_no, product_id, variant_id, ordered_qty, unit_price, tax_rate, discount, line_total, bom_version, production_status, finished_qty, shipped_qty, warehouse_id)`。
- `payment_strategy(tenant_id, strategy_id, code, name, trigger_rules, allows_credit)`。
- `payment_schedule(tenant_id, schedule_id, order_id, trigger, percentage, due_date, status, receivable_id)`。
- `production_plan(tenant_id, plan_id, plan_no, status, plan_date, scheduled_start, scheduled_end, warehouse_id, created_by, notes)`。
- `production_plan_line(tenant_id, plan_line_id, plan_id, order_line_id, planned_qty, reserved_qty, priority)`。
- `production_task(tenant_id, task_id, plan_line_id, work_center_id, operation, sequence, planned_qty, status, actual_start, actual_end)`。
- `production_report(tenant_id, report_id, task_id, reported_by, reported_at, produced_qty, defective_qty, notes, attachments, approved_by, approved_at)`。
- `material_issue(tenant_id, issue_id, plan_id, warehouse_id, material_product_id, quantity_requested, quantity_issued, quantity_returned, batch_no, issued_at)`。

### 库存与物流
- `inventory_balance(tenant_id, product_id, warehouse_id, batch_no, on_hand_qty, reserved_qty, available_qty, last_movement_at)`。
- `inventory_transaction(tenant_id, txn_id, txn_no, txn_type, product_id, variant_id, warehouse_id, batch_no, qty, uom_id, unit_cost, reference_table, reference_id, created_at, created_by)`。
- `package(tenant_id, package_id, package_no, order_id, dimensions, weight, recipient, address, contact_phone, label_template_id, created_at)`。
- `package_item(tenant_id, package_item_id, package_id, order_line_id, packed_qty, notes)`。
- `shipment(tenant_id, shipment_id, shipment_no, status, ship_date, carrier, tracking_no, package_id, warehouse_id, created_at)`。
- `shipment_item(tenant_id, shipment_item_id, shipment_id, order_line_id, shipped_qty, inventory_txn_id)`。

### 财务与支撑
- `receivable(tenant_id, receivable_id, customer_id, order_id, schedule_id, due_date, amount_due, amount_paid, status, currency, last_reminder_at, notes)`。
- `payment(tenant_id, payment_id, receivable_id, payment_date, amount, method, reference_no, received_by, notes)`。
- `credit_note(tenant_id, credit_id, customer_id, order_id, amount, reason, issued_at, applied_amount)`。
- `aging_snapshot(tenant_id, snapshot_id, as_of_date, bucket_0_30, bucket_31_60, bucket_61_90, bucket_91_plus, generated_at, filters)`。
- `task_center_item(tenant_id, task_id, category, entity_table, entity_id, due_date, priority, assigned_to, status, created_at)`。
- `notification_rule(tenant_id, rule_id, event_code, channels, threshold, is_active, created_at)`。
- `report_cache(tenant_id, report_id, report_code, filters_hash, payload, generated_at, expires_at)`。

## 约束与索引建议
- 所有 FK 均包含 `(tenant_id, foreign_id)`，并启用 `ON DELETE CASCADE` 仅限从属明细表。
- 高频筛选列（如 `status`、`due_date`、`warehouse_id`）建立部分索引以提升查询。
- 关键金额/数量字段使用 `numeric(18,2/4/6)` 以兼顾精度与范围。
- 优先使用 `timestamptz` 保证跨时区准确性。
- 对于日志、流水类表根据业务需求规划分区或归档策略。
