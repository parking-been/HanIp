<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import ChatBubble from '@/components/ChatBubble.vue'
import ChatInput from '@/components/ChatInput.vue'
import RecommendationCard from '@/components/RecommendationCard.vue'
import { clarifyAnswer, clarifyQuestion, recommend } from '@/api/client'
import { useProfileStore } from '@/stores/profile'
import { useCoachingStore } from '@/stores/coaching'

// 후보 카드(BenefitsView)에서 넘어왔을 때, /recommend 호출용 텍스트로 쓸 대표 문장.
// tag_extractor eval set의 happy_path 케이스와 동일 - 태그 추출이 안정적으로 되는 문장.
const CANONICAL_TEXT = {
  월세거주자: '월세 살아',
  의료비공제후보: '안경 샀어요',
  근로소득자: '신용카드 많이 썼어요',
}

const route = useRoute()
const profileStore = useProfileStore()
const coachingStore = useCoachingStore()

const messages = ref([])
const scrollEl = ref(null)
let nextId = 1

function pushMessage(msg) {
  messages.value.push({ id: nextId++, ...msg })
  scrollToBottom()
}

function scrollToBottom() {
  nextTick(() => {
    if (scrollEl.value) scrollEl.value.scrollTop = scrollEl.value.scrollHeight
  })
}

// 코칭 루프 중엔 ChatInput의 다음 입력을 "질문에 대한 답"으로 가로채기 위한 대기용 resolver.
const pendingResolve = ref(null)

function waitForUserAnswer() {
  return new Promise((resolve) => {
    pendingResolve.value = resolve
  })
}

async function runCoaching(candidate) {
  pushMessage({
    type: 'bubble',
    role: 'assistant',
    content: `${candidate.benefit_name} 조건을 몇 가지 확인해볼게요.`,
  })

  const unresolved = candidate.conditions.filter((c) => c.status === '미확인')

  for (const condition of unresolved) {
    const { question } = await clarifyQuestion(condition)
    pushMessage({ type: 'bubble', role: 'assistant', content: question })

    const answerText = await waitForUserAnswer()
    pushMessage({ type: 'bubble', role: 'user', content: answerText })

    const { value } = await clarifyAnswer({
      condition,
      question,
      answerText,
      profile: profileStore.profile,
    })

    if (value === null) {
      pushMessage({
        type: 'bubble',
        role: 'assistant',
        content: '그 답변으로는 확인이 어려워서 이 조건은 나중에 다시 확인할게요.',
      })
      continue
    }
    profileStore.updateField(condition.check_field, value)
  }

  const text = CANONICAL_TEXT[candidate.tag_name]
  const result = await recommend(text, profileStore.profile)
  const rec = result.recommendations?.[0]

  if (rec) {
    pushMessage({
      type: 'card',
      benefitName: rec.benefit_name,
      summary: rec.card.reason,
      conditions: rec.conditions,
      legalBasis: rec.laws.join(', '),
    })
  } else {
    pushMessage({
      type: 'bubble',
      role: 'assistant',
      content: '결과를 만드는 데 문제가 있었어요. 다시 시도해 주세요.',
    })
  }

  coachingStore.clear()
}

function startFreeChatMock() {
  pushMessage({ type: 'bubble', role: 'user', content: '월세 살아' })
  pushMessage({
    type: 'bubble',
    role: 'assistant',
    content: '집 크기가 85제곱미터 이하인가요, 아니면 기준시가가 4억원 이하인가요?',
  })
}

function handleSend(text) {
  if (pendingResolve.value) {
    const resolve = pendingResolve.value
    pendingResolve.value = null
    resolve(text)
    return
  }

  pushMessage({ type: 'bubble', role: 'user', content: text })
  // TODO(backend 연동): 자유 채팅은 Spring /api/chat/message 붙으면 교체
  pushMessage({
    type: 'bubble',
    role: 'assistant',
    content: '아직 자유 채팅은 백엔드 연동 전이라 예시 응답이에요. 절세추천 탭에서 후보를 골라보세요.',
  })
}

onMounted(() => {
  const candidate = coachingStore.candidate
  if (route.query.benefit && candidate && candidate.tag_name === route.query.benefit) {
    runCoaching(candidate)
  } else {
    startFreeChatMock()
  }
})
</script>

<template>
  <div class="chat-view">
    <div ref="scrollEl" class="chat-scroll">
      <template v-for="m in messages" :key="m.id">
        <ChatBubble v-if="m.type === 'bubble'" :role="m.role" :content="m.content" />
        <div v-else class="bubble-row">
          <RecommendationCard
            :benefit-name="m.benefitName"
            :summary="m.summary"
            :conditions="m.conditions"
            :legal-basis="m.legalBasis"
          />
        </div>
      </template>
    </div>

    <div class="chat-input-wrap">
      <ChatInput @send="handleSend" />
    </div>
  </div>
</template>

<style scoped>
.chat-view {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--surface);
}

.chat-scroll {
  flex: 1 1 auto;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 20px;
}

.bubble-row {
  display: flex;
}

.chat-input-wrap {
  flex: 0 0 auto;
  padding: 12px 16px;
  background: var(--bg);
  border-top: 1px solid var(--border);
}
</style>
