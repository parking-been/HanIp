<script setup>
// 아이콘(이모지/SVG)을 원형 또는 둥근 사각형 배경 위에 올리는 공통 패턴.
// HomeView의 category-icon, BenefitsView의 benefit-icon/more-icon이 각자
// 거의 같은 CSS(크기/배경/정렬)를 들고 있던 걸 하나로 합친 것.
// 실제 클릭 가능한 버튼(ChatInput 전송 버튼, BottomNav 중앙 탭)은 대상이
// 아니다 — 저건 인터랙션 요소라 여기 끼워 넣으면 오히려 시맨틱이 흐려진다.
defineProps({
  shape: {
    type: String,
    default: 'circle',
    validator: (v) => ['circle', 'square'].includes(v),
  },
  tone: {
    type: String,
    default: 'blue',
    validator: (v) => ['blue', 'inverse'].includes(v),
  },
  size: { type: Number, default: 44 },
})
</script>

<template>
  <span
    class="icon-badge"
    :class="[shape, tone]"
    :style="{ width: `${size}px`, height: `${size}px` }"
  >
    <slot />
  </span>
</template>

<style scoped>
.icon-badge {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  justify-content: center;
}

.icon-badge.circle {
  border-radius: var(--radius-pill);
}

.icon-badge.square {
  border-radius: var(--radius-md);
}

.icon-badge.blue {
  background: var(--blue-wash);
  color: var(--blue);
}

.icon-badge.inverse {
  background: rgba(255, 255, 255, 0.16);
  color: #fff;
}
</style>
