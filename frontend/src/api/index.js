import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

const TOKEN_KEY = 'copubook_token'

function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

function removeToken() {
  localStorage.removeItem(TOKEN_KEY)
}

api.interceptors.request.use(
  config => {
    const token = getToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

api.interceptors.response.use(
  response => response,
  error => {
    console.error('API Error:', error)
    if (error.response && error.response.status === 401) {
      removeToken()
      window.dispatchEvent(new CustomEvent('user:logout'))
    }
    return Promise.reject(error)
  }
)

export default {
  getGrades() {
    return api.get('grades')
  },

  getGradeCharacters(gradeId, page = 1, perPage = 20) {
    return api.get(`grades/${gradeId}/characters`, {
      params: { page, per_page: perPage }
    })
  },

  searchCharacter(char) {
    return api.get('characters/search', {
      params: { q: char }
    })
  },

  getRandomCharacters(count = 10, gradeId = null) {
    const params = { count }
    if (gradeId) {
      params.grade_id = gradeId
    }
    return api.get('characters/random', { params })
  },

  getBatchCharacters(chars) {
    return api.post('characters/batch', { chars })
  },

  generatePractice(data) {
    return api.post('practice/generate', data)
  },

  previewPractice(data) {
    return api.post('practice/preview', data)
  },

  getToken,
  setToken,
  removeToken,

  register(data) {
    return api.post('auth/register', data)
  },

  login(data) {
    return api.post('auth/login', data)
  },

  logout() {
    return api.post('auth/logout')
  },

  getCurrentUser() {
    return api.get('auth/me')
  },

  updateCurrentUser(data) {
    return api.put('auth/me', data)
  },

  checkUsername(username) {
    return api.get('auth/check-username', {
      params: { username }
    })
  },

  checkEmail(email) {
    return api.get('auth/check-email', {
      params: { email }
    })
  },

  getFavorites(page = 1, perPage = 20) {
    return api.get('favorites', {
      params: { page, per_page: perPage }
    })
  },

  checkFavorite(charId) {
    return api.get(`favorites/${charId}`)
  },

  addFavorite(charId) {
    return api.post('favorites', { character_id: charId })
  },

  removeFavorite(charId) {
    return api.delete(`favorites/${charId}`)
  },

  batchAddFavorites(charIds) {
    return api.post('favorites/batch', { character_ids: charIds })
  },

  batchRemoveFavorites(charIds) {
    return api.delete('favorites/batch', { character_ids: charIds })
  },

  getHistory(page = 1, perPage = 20, action = null) {
    const params = { page, per_page: perPage }
    if (action) {
      params.action = action
    }
    return api.get('history', { params })
  },

  addHistory(data) {
    return api.post('history', data)
  },

  getHistoryItem(historyId) {
    return api.get(`history/${historyId}`)
  },

  deleteHistoryItem(historyId) {
    return api.delete(`history/${historyId}`)
  },

  clearHistory(action = null) {
    const params = action ? { action } : {}
    return api.delete('history', { params })
  },

  getHistoryStats() {
    return api.get('history/stats')
  }
}
