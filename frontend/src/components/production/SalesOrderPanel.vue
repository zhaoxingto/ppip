<template>
  <section class="panel panel--orders">
    <header class="panel__header">
      <div>
        <h2>待处理销售订单</h2>
        <p>勾选需要排产的订单，点击右上角生成加工单。</p>
      </div>
      <div class="panel__actions">
        <div class="search-box">
          <input
            :value="searchTerm"
            placeholder="搜索产品或客户..."
            @input="$emit('update:searchTerm', ($event.target as HTMLInputElement).value)"
          />
        </div>
        <button class="primary-btn" :disabled="!selectedCount" @click="$emit('generate')">
          生成加工单 ({{ selectedCount }})
        </button>
      </div>
    </header>

    <div class="table-wrapper">
      <table>
        <thead>
          <tr>
            <th style="width: 48px">选择</th>
            <th>订单号</th>
            <th>客户</th>
            <th>产品</th>
            <th>数量</th>
            <th>要求日期</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="!orders.length">
            <td class="empty-cell" colspan="6">
              {{ searchTerm ? '未找到匹配的订单' : '暂无待处理订单' }}
            </td>
          </tr>
          <tr v-for="order in orders" :key="order.id">
            <td>
              <input
                type="checkbox"
                :checked="selectedIds.includes(order.id)"
                @change="$emit('toggle', order.id)"
              />
            </td>
            <td>{{ order.orderNumber }}</td>
            <td>{{ order.customer }}</td>
            <td>{{ order.productName }}</td>
            <td class="text-strong">{{ order.quantity }}</td>
            <td>{{ formatDate(order.neededBy) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup lang="ts">
import type { SalesOrder } from '../../types/production'

defineProps<{
  orders: SalesOrder[]
  selectedIds: string[]
  searchTerm: string
  selectedCount: number
}>()

defineEmits<{
  (e: 'update:searchTerm', value: string): void
  (e: 'toggle', id: string): void
  (e: 'generate'): void
}>()

function formatDate(date: string) {
  if (!date) return '—'
  const parsed = new Date(date)
  if (Number.isNaN(parsed.getTime())) return date
  return parsed.toLocaleDateString('zh-CN', { month: '2-digit', day: '2-digit' })
}
</script>

<style scoped>
.panel {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 12px 32px rgba(15, 23, 42, 0.06);
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.panel__header {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.panel__header h2 {
  margin: 0;
  font-size: 20px;
  color: #111827;
}

.panel__header p {
  margin: 4px 0 0;
  color: #6b7280;
  font-size: 13px;
}

.panel__actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

@media (min-width: 768px) {
  .panel__header {
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
  }

  .panel__actions {
    flex-direction: row;
    align-items: center;
  }
}

.search-box {
  flex: 1;
}

.search-box input {
  width: 100%;
  border: 1px solid #dbe0ea;
  border-radius: 10px;
  padding: 9px 14px;
  font-size: 14px;
}

.primary-btn {
  border: none;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
  padding: 10px 18px;
  border-radius: 999px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.2s;
}

.primary-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.table-wrapper {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 12px 16px;
  border-bottom: 1px solid #eef1f7;
  font-size: 14px;
  text-align: left;
}

th {
  font-size: 12px;
  color: #6b7280;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.text-strong {
  font-weight: 600;
  color: #111827;
}

.empty-cell {
  text-align: center;
  color: #9ca3af;
}
</style>
