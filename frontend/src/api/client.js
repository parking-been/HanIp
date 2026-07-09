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
//   - 401 + 그 외: 세션 만료/토큰 무효 → 로그아웃 후 로그인 화면으로 리다이렉트
//   - 그 외(409 포함): 그대로 throw, 호출부가 처리
api.interceptors.response.use(
  (response) => response.data.data,
  (error) => {
    const status = error.response?.status
    const url = error.config?.url ?? ''

    if (status === 401 && !url.includes('/api/auth/login')) {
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
