# 文档索引

| 文件 | 说明 |
| ---- | ---- |
| `ERD.md` | 系统核心实体与关系说明，包含 Mermaid ER 图和关键字段。 |
| `API_SPEC.md` | REST API 草案，覆盖鉴权、主数据、销售、生产、库存、财务与支撑模块。 |
| `architecture/` | 预留架构图、部署方案、流程图等资料。 |
| `workflows/` | 预留业务流程、用例、测试计划等文档。 |
| `environment.md`（预留） | 记录 `.env` 变量说明、不同环境配置策略。 |
| `dependencies.md`（预留） | 说明后端主要依赖及用途，保持与 pyproject 同步。 |

## 后续维护建议
- 形成文档更新流程，功能变更时同步更新 ERD 与 API Spec。
- 将最终的 OpenAPI JSON/Swagger UI 版本存放在 `docs/api/` 目录供前端与第三方使用。
- 若新增多租户策略、性能调优、故障演练等内容，可在 `docs/architecture/` 新增子文档。
- 建议将报表定义、指标口径写入 `docs/workflows/reporting.md`，确保数据一致性。
