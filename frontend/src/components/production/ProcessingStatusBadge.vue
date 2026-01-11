<template>
  <span :class="['status-badge', statusClass]">
    <component :is="icon" class="status-badge__icon" />
    {{ label }}
  </span>
</template>

<script setup lang="ts">
import { CheckCircle, RefreshCw, Settings } from 'lucide-vue-next'

type Status = 'pending' | 'in-progress' | 'completed'

const props = defineProps<{
  status: Status
}>()

const statusConfig: Record<Status, { label: string; className: string; icon: any }> = {
  pending: { label: '待确认', className: 'status-badge--pending', icon: Settings },
  'in-progress': { label: '生产中', className: 'status-badge--progress', icon: RefreshCw },
  completed: { label: '已完结', className: 'status-badge--done', icon: CheckCircle },
}

const statusClass = statusConfig[props.status]?.className ?? statusConfig.pending.className
const label = statusConfig[props.status]?.label ?? statusConfig.pending.label
const icon = statusConfig[props.status]?.icon ?? statusConfig.pending.icon
</script>

<style scoped>
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.status-badge__icon {
  width: 14px;
  height: 14px;
}

.status-badge--pending {
  background: #f3f4f6;
  color: #4b5563;
}

.status-badge--progress {
  background: #e0f2fe;
  color: #0369a1;
}

.status-badge--done {
  background: #dcfce7;
  color: #15803d;
}
</style>
