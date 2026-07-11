// Spring(backend/, 8080)을 거쳐 FastAPI(ai/)와 통신하는 axios 클라이언트.
// 로그인/JWT가 붙으면서 FastAPI 직접 호출 구조를 폐기하고 Spring 경유로 전환했다
// (.claude/plan/14-frontend-spring-migration.md 참고).

import axios from 'axios'
import router from '@/router'
import { useAuthStore } from '@/stores/auth'

const BASE_URL = 'http://localhost:8080'

const api = axios.create({ baseURL: BASE_URL })

// 요청 인터셉터: 토큰이 있으면 매 요청에 Authorization 헤더 첨부
api.interceptors.request.use((config) => {
  const authStore = useAuthStore()
  if (authStore.token) {
    config.headers.Authorization = `Bearer ${authStore.token}`
  }
  return config
})

// 응답 인터셉터
// 성공: Api<T> 래퍼는 camelCase({resultCode, resultMessage, data}) — data만 꺼내서 반환.
//       (개별 DTO 안쪽 필드는 snake_case지만 래퍼 자체는 camelCase라 result_code로 읽으면 안 됨)
// 실패: HTTP status로 분기
//   - 401 + /api/auth/login: 로그인 자체 실패 → 그대로 throw (폼이 에러 문구 표시)
//   - 401/403 + 그 외: 세션 만료/토큰 무효 → 로그아웃 후 로그인 화면으로 리다이렉트
//   - 그 외(409 포함): 그대로 throw, 호출부가 처리
//
// plan 14 §2는 "토큰 무효/만료"가 401로 온다고 가정했지만, 실제로 확인해보니 토큰이
// 없거나 깨졌을 때 SecurityConfig에 커스텀 AuthenticationEntryPoint가 없어서 Spring
// Security 기본값(Http403ForbiddenEntryPoint)이 적용돼 GlobalExceptionHandler를 거치지
// 않은 바디 없는 403이 내려온다(로그인 실패 401 Api<Void>와는 다른 경로) — 계약 불일치,
// 백엔드에서 AuthenticationEntryPoint를 등록해 401 Api<Void>로 통일하는 게 이상적이나
// 그건 backend/ 변경이라 이번 범위 밖. 세션 만료 자동 로그아웃이 실제로 동작하게
// 하려고 프론트에서 403도 같은 분기로 처리한다.
api.interceptors.response.use(
  (response) => response.data.data,
  (error) => {
    const status = error.response?.status
    const url = error.config?.url ?? ''

    if ((status === 401 || status === 403) && !url.includes('/api/auth/login')) {
      const authStore = useAuthStore()
      authStore.logout()
      router.push({ name: 'login', query: { expired: '1' } })
    }

    return Promise.reject(error)
  },
)

export function login(email, password) {
  return api.post('/api/auth/login', { email, password })
}

export function signup(payload) {
  return api.post('/api/users/signup', payload)
}

export function scanBenefits() {
  return api.get('/api/benefits')
}

export function startChat(tagName) {
  return api.post('/api/chat/start', { tag_name: tagName })
}

export function sendMessage(text) {
  return api.post('/api/chat/message', { text })
}

export function getHistory() {
  return api.get('/api/chat/history')
}
