<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import logo from '@/assets/icons/hanIp-logo2.png'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const email = ref('')
const password = ref('')
const submitting = ref(false)
const errorMessage = ref('')

const canSubmit = computed(() => email.value.trim() !== '' && password.value.trim() !== '')

const noticeMessage = computed(() => {
  if (route.query.expired) return '세션이 만료됐어요. 다시 로그인해 주세요.'
  if (route.query.signup === 'success') return '회원가입이 완료됐어요. 로그인해 주세요.'
  return ''
})

async function handleSubmit() {
  if (!canSubmit.value || submitting.value) return
  submitting.value = true
  errorMessage.value = ''
  try {
    await authStore.login(email.value.trim(), password.value)
    router.push('/')
  } catch {
    errorMessage.value = '이메일 또는 비밀번호가 올바르지 않습니다.'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="login">
    <div class="login-hero">
      <img class="logo" :src="logo" alt="" />
      <h1>한입</h1>
      <p class="lede">
        연말정산 혜택,<br />
        대화 한 번이면 충분해요
      </p>
    </div>

    <form class="login-form" @submit.prevent="handleSubmit">
      <p v-if="noticeMessage" class="notice">{{ noticeMessage }}</p>

      <input v-model="email" type="email" placeholder="이메일" autocomplete="email" />
      <input
        v-model="password"
        type="password"
        placeholder="비밀번호"
        autocomplete="current-password"
      />

      <p v-if="errorMessage" class="error">{{ errorMessage }}</p>

      <button class="submit" type="submit" :disabled="!canSubmit || submitting">
        {{ submitting ? '로그인 중...' : '로그인' }}
      </button>

      <p class="signup-link">
        계정이 없으신가요?
        <RouterLink :to="{ name: 'signup' }">회원가입</RouterLink>
      </p>
    </form>
  </div>
</template>

<style scoped>
.login {
  display: flex;
  flex-direction: column;
  justify-content: center;
  height: 100%;
  overflow-y: auto;
  padding: 40px var(--page-padding-x-loose);
  background: var(--bg);
}

.login-hero {
  text-align: center;
  margin-bottom: 40px;
}

.logo {
  width: 44px;
  height: 44px;
  margin-bottom: 12px;
}

h1 {
  font-size: var(--font-size-heading);
  font-weight: 700;
  letter-spacing: -0.02em;
  margin: 0 0 14px;
}

.lede {
  font-size: var(--font-size-body);
  color: var(--text-muted);
  line-height: 1.6;
  margin: 0;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.login-form input {
  appearance: none;
  border: var(--elevation-border);
  border-radius: var(--radius-sm);
  background: var(--bg);
  color: var(--text);
  font-family: inherit;
  font-size: var(--font-size-body);
  padding: 15px 16px;
  outline: none;
  box-shadow: var(--elevation-shadow);
  transition: border-color 120ms ease;
}

.login-form input::placeholder {
  color: var(--text-muted);
}

.login-form input:focus-visible {
  border: 1px solid var(--blue);
}

.notice {
  font-size: var(--font-size-caption);
  color: var(--blue);
  background: var(--blue-wash);
  border-radius: var(--radius-sm);
  padding: 10px 14px;
  margin: 0;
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

.signup-link {
  text-align: center;
  font-size: var(--font-size-caption);
  color: var(--text-muted);
  margin: 4px 0 0;
}

.signup-link a {
  color: var(--blue);
  font-weight: 600;
  text-decoration: none;
}
</style>
