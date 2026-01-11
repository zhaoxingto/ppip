<template>
  <span class="status" :class="statusClass">
    {{ status }}
  </span>
</template>

<script setup lang="ts">
type Status = '待排产' | '生产中' | '待发货' | '已完成'

const props = defineProps<{
  status: Status
}>()

const statusMap: Record<Status, string> = {
  待排产: 'status--blue',
  生产中: 'status--orange',
  待发货: 'status--green',
  已完成: 'status--gray',
}

const statusClass = statusMap[props.status] ?? statusMap['已完成']
</script>

<style scoped>
.status {
  display: inline-flex;
  align-items: center;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
  border: 1px solid transparent;
}

.status--blue {
  background: #e0edff;
  color: #1d4ed8;
  border-color: #bfdbfe;
}

.status--orange {
  background: #ffedd5;
  color: #c2410c;
  border-color: #fdba74;
}

.status--green {
  background: #dcfce7;
  color: #15803d;
  border-color: #bbf7d0;
}

.status--gray {
  background: #f1f5f9;
  color: #475569;
  border-color: #e2e8f0;
}
</style>
