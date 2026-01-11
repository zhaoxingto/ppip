<template>
  <section class="panel panel--processing">
    <header class="panel__title">
      <h2>正在生产的加工单</h2>
      <p>实时追踪车间执行状态，并随时提交进度反馈。</p>
    </header>
    <div class="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>加工单号</th>
            <th>总产量</th>
            <th>进度</th>
            <th>状态</th>
            <th>加工人员</th>
            <th>上次反馈</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="!orders.length">
            <td class="empty-cell" colspan="7">尚未生成加工单。</td>
          </tr>
          <tr v-for="order in orders" :key="order.woId">
            <td class="text-strong">{{ order.woId }}</td>
            <td>{{ order.totalQuantity }} 件</td>
            <td>
              <div class="progress-bar">
                <div class="progress-bar__value" :style="{ width: `${order.progress}%` }" :class="order.status === 'completed' ? 'is-complete' : ''" />
              </div>
              <small>{{ order.completedPieces }}/{{ order.totalQuantity }} ({{ order.progress }}%)</small>
            </td>
            <td><ProcessingStatusBadge :status="order.status" /></td>
            <td>{{ order.personnel?.name || '—' }}</td>
            <td>{{ order.lastReportDate }}</td>
            <td>
              <button
                class="secondary-btn"
                :disabled="order.status === 'completed'"
                @click="$emit('report', order)"
              >
                {{ order.status === 'completed' ? '已完结' : '报告进度' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup lang="ts">
import ProcessingStatusBadge from './ProcessingStatusBadge.vue'
import type { ProcessingOrder } from '../../types/production'

defineProps<{
  orders: ProcessingOrder[]
}>()

defineEmits<{
  (e: 'report', order: ProcessingOrder): void
}>()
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

.panel__title h2 {
  margin: 0;
  font-size: 20px;
  color: #0f172a;
}

.panel__title p {
  margin: 4px 0 0;
  color: #6b7280;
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
  text-align: left;
  font-size: 14px;
}

.text-strong {
  font-weight: 600;
  color: #16a34a;
}

.empty-cell {
  text-align: center;
  color: #9ca3af;
}

.progress-bar {
  width: 120px;
  height: 6px;
  background: #e5e7eb;
  border-radius: 999px;
  overflow: hidden;
  margin-bottom: 4px;
}

.progress-bar__value {
  height: 6px;
  background: linear-gradient(135deg, #38bdf8, #1d4ed8);
}

.progress-bar__value.is-complete {
  background: linear-gradient(135deg, #22c55e, #15803d);
}

.secondary-btn {
  border: none;
  background: #f97316;
  color: #fff;
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 12px;
  cursor: pointer;
}

.secondary-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
