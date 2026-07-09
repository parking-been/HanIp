<script setup>
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

// 백엔드 SignupRequest 필드명(snake_case) 그대로 사용 — ai/data/user_profile.json /
// stores/profile.js와도 의미가 맞춰져 있다 (.claude/plan/14 §2 참고).
const form = reactive({
  email: '',
  password: '',
  name: '',
  age: '',
  income_type: '',
  salary: '',
  housing_type: '',
  owns_house: false,
  monthly_rent: '',
})

const submitting = ref(false)
const errorMessage = ref('')

const canSubmit = computed(
  () => form.email.trim() !== '' && form.password.trim() !== '' && form.name.trim() !== '',
)

function toNullableNumber(value) {
  return value === '' || value === null ? null : Number(value)
}

function buildPayload() {
  return {
    email: form.email.trim(),
    password: form.password,
    name: form.name.trim(),
    age: toNullableNumber(form.age),
    income_type: form.income_type.trim() || null,
    salary: toNullableNumber(form.salary),
    housing_type: form.housing_type.trim() || null,
    owns_house: form.owns_house,
    monthly_rent: toNullableNumber(form.monthly_rent),
  }
}

async function handleSubmit() {
  if (!canSubmit.value || submitting.value) return
  submitting.value = true
  errorMessage.value = ''
  try {
    await authStore.signup(buildPayload())
    try {
      // 회원가입 성공 시 자동 로그인 (§3) — signup 응답엔 토큰이 없어 한 번 더 로그인 호출
      await authStore.login(form.email.trim(), form.password)
      router.push('/')
    } catch {
      // 자동 로그인 실패(이론상 거의 없음)는 로그인 화면으로 폴백
      router.push({ name: 'login', query: { signup: 'success' } })
    }
  } catch (err) {
    if (err.response?.status === 409) {
      errorMessage.value = '이미 가입된 이메일입니다.'
    } else {
      errorMessage.value = '회원가입에 실패했어요. 잠시 후 다시 시도해 주세요.'
    }
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="signup">
    <div class="signup-top">
      <button class="back" type="button" aria-label="뒤로" @click="router.push({ name: 'login' })">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
          <path
            d="M15 5L8 12L15 19"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
        </svg>
      </button>
      <h1>회원가입</h1>
      <span class="spacer" aria-hidden="true" />
    </div>

    <form class="signup-form" @submit.prevent="handleSubmit">
      <label class="field">
        <span class="field-label">이메일 *</span>
        <input v-model="form.email" type="email" autocomplete="email" />
      </label>
      <label class="field">
        <span class="field-label">비밀번호 *</span>
        <input v-model="form.password" type="password" autocomplete="new-password" />
      </label>
      <label class="field">
        <span class="field-label">이름 *</span>
        <input v-model="form.name" type="text" autocomplete="name" />
      </label>

      <div class="divider">
        <span>연말정산 프로필 (선택)</span>
      </div>
      <p class="divider-hint">지금 안 채워도 나중에 채울 수 있어요</p>

      <div class="field-grid">
        <label class="field">
          <span class="field-label">나이</span>
          <input v-model="form.age" type="number" min="0" />
        </label>
        <label class="field">
          <span class="field-label">소득유형</span>
          <input v-model="form.income_type" type="text" placeholder="예: 근로" />
        </label>
        <label class="field">
          <span class="field-label">급여</span>
          <input v-model="form.salary" type="number" min="0" placeholder="연 급여(원)" />
        </label>
        <label class="field">
          <span class="field-label">주거형태</span>
          <input v-model="form.housing_type" type="text" placeholder="예: 월세" />
        </label>
        <label class="field">
          <span class="field-label">월세</span>
          <input v-model="form.monthly_rent" type="number" min="0" placeholder="월 임차료(원)" />
        </label>
        <label class="field checkbox-field">
          <input v-model="form.owns_house" type="checkbox" />
          <span class="field-label">무주택자예요</span>
        </label>
      </div>

      <p v-if="errorMessage" class="error">{{ errorMessage }}</p>

      <button class="submit" type="submit" :disabled="!canSubmit || submitting">
        {{ submitting ? '가입하는 중...' : '가입하기' }}
      </button>
    </form>
  </div>
</template>

<style scoped>
.signup {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow-y: auto;
  padding: 20px var(--page-padding-x-loose) 32px;
  background: var(--bg);
}

.signup-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
}

.back {
  appearance: none;
  border: none;
  background: transparent;
  color: var(--text);
  padding: 4px;
  cursor: pointer;
  display: flex;
}

.signup-top h1 {
  font-size: var(--font-size-title);
  font-weight: 700;
  margin: 0;
}

.spacer {
  width: 28px;
}

.signup-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field-label {
  font-size: var(--font-size-caption);
  font-weight: 600;
  color: var(--text-muted);
}

.field input[type='text'],
.field input[type='email'],
.field input[type='password'],
.field input[type='number'] {
  appearance: none;
  border: var(--elevation-border);
  border-radius: var(--radius-sm);
  background: var(--bg);
  color: var(--text);
  font-family: inherit;
  font-size: var(--font-size-body);
  padding: 13px 14px;
  outline: none;
  box-shadow: var(--elevation-shadow);
  transition: border-color 120ms ease;
}

.field input:focus-visible {
  border: 1px solid var(--blue);
}

.divider {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 8px;
  font-size: var(--font-size-caption);
  font-weight: 600;
  color: var(--text-muted);
}

.divider::before,
.divider::after {
  content: '';
  flex: 1 1 auto;
  height: 1px;
  background: var(--border);
}

.divider-hint {
  font-size: var(--font-size-micro);
  color: var(--text-muted);
  margin: -8px 0 0;
}

.field-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px 12px;
}

.checkbox-field {
  flex-direction: row;
  align-items: center;
  gap: 8px;
  grid-column: span 2;
}

.checkbox-field input {
  width: 18px;
  height: 18px;
}

.error {
  font-size: var(--font-size-caption);
  color: var(--danger);
  margin: 0;
}

.submit {
  appearance: none;
  border: none;
  border-radius: var(--radius-sm);
  background: var(--blue);
  color: #fff;
  font-family: inherit;
  font-size: var(--font-size-button);
  font-weight: 700;
  padding: 16px;
  cursor: pointer;
  margin-top: 8px;
  transition: background-color 120ms ease;
}

.submit:hover:not(:disabled) {
  background: var(--blue-strong);
}

.submit:disabled {
  background: var(--border);
  color: var(--text-muted);
  cursor: not-allowed;
}
</style>
