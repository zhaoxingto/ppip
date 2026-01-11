<template>
  <button
    type="button"
    class="nav-item"
    :class="{ 'nav-item--active': active }"
    :style="indentStyle"
    @click="$emit('select')"
  >
    <div class="nav-item__icon">
      <slot name="icon" />
    </div>
    <span class="nav-item__label">{{ label }}</span>
    <span
      v-if="hasChildren"
      class="nav-item__caret"
      :class="{ 'nav-item__caret--expanded': expanded }"
      @click.stop="$emit('toggle')"
    >
      <ChevronRight />
    </span>
  </button>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { ChevronRight } from 'lucide-vue-next'

const props = withDefaults(
  defineProps<{
    label: string
    active: boolean
    level?: number
    hasChildren?: boolean
    expanded?: boolean
  }>(),
  {
    level: 0,
    hasChildren: false,
    expanded: false,
  },
)

const indentStyle = computed(() => ({
  paddingLeft: `${14 + props.level * 16}px`,
}))

defineEmits<{
  select: []
  toggle: []
}>()
</script>

<style scoped>
.nav-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 12px;
  border: none;
  background: transparent;
  color: #cbd5f5;
  cursor: pointer;
  transition: all 0.2s;
}

.nav-item:hover {
  background: rgba(148, 163, 184, 0.2);
  color: #fff;
}

.nav-item--active,
.nav-item--active:hover {
  background: linear-gradient(120deg, #2563eb, #6366f1);
  color: #fff;
  box-shadow: 0 10px 20px rgba(37, 99, 235, 0.4);
}

.nav-item__icon :deep(svg) {
  width: 20px;
  height: 20px;
}

.nav-item__label {
  font-weight: 500;
  flex: 1;
  text-align: left;
}

.nav-item__caret {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  color: inherit;
  transition: transform 0.2s;
}

.nav-item__caret--expanded {
  transform: rotate(90deg);
}
</style>
