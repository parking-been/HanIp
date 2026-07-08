import { ref } from 'vue'
import { defineStore } from 'pinia'

// TODO(Spring 연동): 로그인 붙으면 이 데모 프로필 대신 로그인한 유저의 저장된
// 프로필을 서버에서 받아오도록 교체.
const DEMO_PROFILE = {
  name: '김갓생',
  age: 26,
  income_type: '근로',
  salary: 36000000,
  housing_type: '월세',
  owns_house: false,
  monthly_rent: 500000,
  expenses: [],
}

export const useProfileStore = defineStore('profile', () => {
  const profile = ref({ ...DEMO_PROFILE })

  function updateField(field, value) {
    profile.value[field] = value
  }

  return { profile, updateField }
})
