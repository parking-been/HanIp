// FastAPI(ai/api/main.py)를 직접 호출하는 얇은 클라이언트.
// Spring 인증이 붙기 전까지 임시로 프론트가 FastAPI를 직접 부른다
// (.claude/plan/09-benefits-scan-ai-coaching.md 참고).

const BASE_URL = 'http://localhost:8000'

async function post(path, body) {
  const res = await fetch(`${BASE_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) {
    throw new Error(`요청 실패 (${res.status}): ${path}`)
  }
  return res.json()
}

export function scanBenefits(profile) {
  return post('/benefits/scan', { profile })
}

export function clarifyQuestion(condition) {
  return post('/clarify/question', { condition })
}

export function clarifyAnswer({ condition, question, answerText, profile }) {
  return post('/clarify/answer', {
    condition,
    question,
    answer_text: answerText,
    profile,
  })
}

export function recommend(text, profile) {
  return post('/recommend', { text, profile })
}
