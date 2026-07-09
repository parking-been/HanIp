<script setup>
defineProps({
  benefitName: { type: String, default: '' },
  reason: { type: String, required: true },
  metSummary: { type: String, default: '' },
  unresolvedSummary: { type: String, default: '' },
  nextAction: { type: String, required: true },
  legalBasis: { type: String, required: true },
})
</script>

<template>
  <div class="card">
    <div v-if="benefitName" class="card-title">{{ benefitName }}</div>

    <p class="card-reason">{{ reason }}</p>

    <div v-if="metSummary" class="card-row">
      <span class="row-mark mark-met" aria-hidden="true">✓</span>
      <p class="row-text">{{ metSummary }}</p>
    </div>

    <div v-if="unresolvedSummary" class="card-row">
      <span class="row-mark mark-warn" aria-hidden="true">?</span>
      <p class="row-text">{{ unresolvedSummary }}</p>
    </div>

    <div class="card-action">
      <p class="row-text">{{ nextAction }}</p>
    </div>

    <div class="card-footer">{{ legalBasis }}</div>
  </div>
</template>

<style scoped>
.card {
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 18px 18px 18px 4px;
  padding: 18px 18px 14px;
  max-width: 82%;
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.card-title {
  font-size: var(--font-size-body);
  font-weight: 700;
  color: var(--text);
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border);
}

.card-reason {
  font-size: var(--font-size-caption);
  color: var(--text);
  line-height: 1.55;
  margin: 0;
}

.card-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.row-mark {
  flex: 0 0 20px;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
  color: #fff;
  margin-top: 1px;
}

.mark-met {
  background: var(--met);
}

.mark-warn {
  background: var(--warn);
  color: #5a3d00;
}

.row-text {
  flex: 1 1 auto;
  font-size: var(--font-size-caption);
  color: var(--text);
  line-height: 1.55;
  margin: 0;
}

.card-action {
  background: var(--blue-wash);
  border-radius: 12px;
  padding: 12px 14px;
}

.card-action .row-text {
  color: var(--blue-strong);
  font-weight: 600;
}

.card-footer {
  padding-top: 12px;
  border-top: 1px solid var(--border);
  font-size: var(--font-size-micro);
  color: var(--text-muted);
}
</style>
