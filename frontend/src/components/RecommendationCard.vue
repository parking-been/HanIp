<script setup>
defineProps({
  benefitName: { type: String, required: true },
  summary: { type: String, required: true },
  conditions: { type: Array, required: true }, // [{ name, status: '충족'|'미충족'|'미확인' }]
  legalBasis: { type: String, required: true },
  benefitValue: { type: String, default: '' },
})

const MARK = { 충족: '✓', 미충족: '✕', 미확인: '?' }
const MARK_CLASS = { 충족: 'met', 미충족: 'danger', 미확인: 'warn' }
</script>

<template>
  <div class="card">
    <div class="card-title">{{ benefitName }}</div>
    <div class="card-sub">{{ summary }}</div>

    <div class="card-conditions">
      <div v-for="c in conditions" :key="c.name" class="condition-line">
        <span class="condition-mark" :class="MARK_CLASS[c.status]">{{ MARK[c.status] }}</span>
        {{ c.name }}
      </div>
    </div>

    <div class="card-footer">
      <span>{{ legalBasis }}</span>
      <span v-if="benefitValue">{{ benefitValue }}</span>
    </div>
  </div>
</template>

<style scoped>
.card {
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 18px 18px 18px 4px;
  padding: 18px 18px 16px;
  max-width: 78%;
  box-shadow: var(--shadow);
}

.card-title {
  font-size: 15px;
  font-weight: 700;
  margin-bottom: 4px;
}

.card-sub {
  font-size: 13px;
  color: var(--text-muted);
  margin-bottom: 14px;
}

.card-conditions {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 14px;
}

.condition-line {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13.5px;
}

.condition-mark {
  flex: 0 0 18px;
  height: 18px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 700;
  color: #fff;
}

.condition-mark.met {
  background: var(--met);
}
.condition-mark.danger {
  background: var(--danger);
}
.condition-mark.warn {
  background: var(--warn);
  color: #5a3d00;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
  font-size: 12.5px;
  color: var(--text-muted);
}
</style>
