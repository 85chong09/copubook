import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.response.use(
  response => response,
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export default {
  getGrades() {
    return api.get('/grades')
  },

  getGradeCharacters(gradeId, page = 1, perPage = 20) {
    return api.get(`/grades/${gradeId}/characters`, {
      params: { page, per_page: perPage }
    })
  },

  searchCharacter(char) {
    return api.get('/characters/search', {
      params: { q: char }
    })
  },

  getRandomCharacters(count = 10, gradeId = null) {
    const params = { count }
    if (gradeId) {
      params.grade_id = gradeId
    }
    return api.get('/characters/random', { params })
  },

  getBatchCharacters(chars) {
    return api.post('/characters/batch', { chars })
  },

  generatePractice(data) {
    return api.post('/practice/generate', data)
  },

  previewPractice(data) {
    return api.post('/practice/preview', data)
  }
}
