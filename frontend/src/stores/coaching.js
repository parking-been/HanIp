import { ref } from 'vue'
import { defineStore } from 'pinia'

// BenefitsView에서 후보 카드를 탭했을 때, 그 후보 데이터(조건 목록 포함)를
// ChatView로 넘겨주는 용도. URL 쿼리로 넘기기엔 조건 배열이 있어 무겁고,
// 다시 fetch하면 같은 스캔을 중복 호출하게 되어 스토어로 직접 전달한다.
export const useCoachingStore = defineStore('coaching', () => {
  const candidate = ref(null)

  function start(c) {
    candidate.value = c
  }

  function clear() {
    candidate.value = null
  }

  return { candidate, start, clear }
})
