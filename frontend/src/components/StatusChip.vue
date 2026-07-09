<script setup>
defineProps({
  status: {
    type: String,
    required: true,
    validator: (v) => ['met', 'not_met', 'unknown'].includes(v),
  },
})

const LABEL = { met: '충족', not_met: '미충족', unknown: '미확인' }
</script>

<template>
  <span class="chip" :class="`chip-${status}`">
    <span class="chip-dot" />
    {{ LABEL[status] }}
  </span>
</template>

<style scoped>
.chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  padding: 6px 12px;
  border-radius: var(--radius-pill);
}

.chip-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.chip-met {
  background: var(--met-wash);
  color: var(--met);
}
.chip-met .chip-dot {
  background: var(--met);
}

.chip-not_met {
  background: var(--danger-wash);
  color: var(--danger);
}
.chip-not_met .chip-dot {
  background: var(--danger);
}

.chip-unknown {
  background: var(--warn-wash);
  color: #a66a00;
}
.chip-unknown .chip-dot {
  background: var(--warn);
}

@media (prefers-color-scheme: dark) {
  .chip-unknown {
    color: var(--warn);
  }
}
:root[data-theme='dark'] .chip-unknown {
  color: var(--warn);
}
</style>
