<template>
  <div class="app">
    <header class="header">
      <div class="header-content">
        <h1 class="logo">
          <span class="logo-icon">📝</span>
          字帖生成器
        </h1>
        <p class="subtitle">智能练字，轻松书写</p>
      </div>
    </header>

    <main class="main-content">
      <div class="container grid-container">
        <div class="config-panel">
          <div class="card">
            <h3>生成模式</h3>
            <div class="toggle-group">
              <div 
                :class="['toggle-item', { active: mode === 'grade' }]"
                @click="mode = 'grade'"
              >
                按年级
              </div>
              <div 
                :class="['toggle-item', { active: mode === 'random' }]"
                @click="mode = 'random'"
              >
                随机生成
              </div>
              <div 
                :class="['toggle-item', { active: mode === 'custom' }]"
                @click="mode = 'custom'"
              >
                自定义输入
              </div>
            </div>

            <div v-if="mode === 'grade'" class="form-section">
              <div class="divider"></div>
              <div class="form-group">
                <label class="label">选择年级</label>
                <select v-model="selectedGrade" class="form-select">
                  <option :value="grade.id" v-for="grade in grades" :key="grade.id">
                    {{ grade.name }}
                  </option>
                </select>
              </div>
              <div class="form-group">
                <label class="label">生成数量 ({{ charCount }})</label>
                <input 
                  type="range" 
                  v-model="charCount" 
                  min="5" 
                  max="50" 
                  class="slider"
                >
              </div>
            </div>

            <div v-if="mode === 'random'" class="form-section">
              <div class="divider"></div>
              <div class="form-group">
                <label class="label">限定年级（可选）</label>
                <select v-model="selectedGrade" class="form-select">
                  <option value="">全部年级</option>
                  <option :value="grade.id" v-for="grade in grades" :key="grade.id">
                    {{ grade.name }}
                  </option>
                </select>
              </div>
              <div class="form-group">
                <label class="label">生成数量 ({{ charCount }})</label>
                <input 
                  type="range" 
                  v-model="charCount" 
                  min="5" 
                  max="50" 
                  class="slider"
                >
              </div>
            </div>

            <div v-if="mode === 'custom'" class="form-section">
              <div class="divider"></div>
              <div class="form-group">
                <label class="label">输入汉字</label>
                <textarea 
                  v-model="customText" 
                  placeholder="请输入要生成字帖的汉字..."
                  rows="4"
                  class="form-textarea"
                ></textarea>
                <p class="hint">已输入 {{ customText.replace(/\s/g, '').length }} 个汉字</p>
              </div>
            </div>

            <div class="divider"></div>
            <h3>字帖样式</h3>
            
            <div class="form-group">
              <label class="label">格线样式</label>
              <div class="grid-options">
                <div 
                  :class="['grid-option', { selected: gridType === 'tian' }]"
                  @click="gridType = 'tian'"
                >
                  <svg class="grid-preview" viewBox="0 0 40 40">
                    <rect x="2" y="2" width="36" height="36" fill="none" stroke="#ccc" stroke-width="1"/>
                    <line x1="20" y1="2" x2="20" y2="38" stroke="#ddd" stroke-width="0.8" stroke-dasharray="2,2"/>
                    <line x1="2" y1="20" x2="38" y2="20" stroke="#ddd" stroke-width="0.8" stroke-dasharray="2,2"/>
                  </svg>
                  <span>田字格</span>
                </div>
                <div 
                  :class="['grid-option', { selected: gridType === 'mi' }]"
                  @click="gridType = 'mi'"
                >
                  <svg class="grid-preview" viewBox="0 0 40 40">
                    <rect x="2" y="2" width="36" height="36" fill="none" stroke="#ccc" stroke-width="1"/>
                    <line x1="20" y1="2" x2="20" y2="38" stroke="#ddd" stroke-width="0.8" stroke-dasharray="2,2"/>
                    <line x1="2" y1="20" x2="38" y2="20" stroke="#ddd" stroke-width="0.8" stroke-dasharray="2,2"/>
                    <line x1="2" y1="2" x2="38" y2="38" stroke="#ddd" stroke-width="0.8" stroke-dasharray="2,2"/>
                    <line x1="38" y1="2" x2="2" y2="38" stroke="#ddd" stroke-width="0.8" stroke-dasharray="2,2"/>
                  </svg>
                  <span>米字格</span>
                </div>
                <div 
                  :class="['grid-option', { selected: gridType === 'fang' }]"
                  @click="gridType = 'fang'"
                >
                  <svg class="grid-preview" viewBox="0 0 40 40">
                    <rect x="2" y="2" width="36" height="36" fill="none" stroke="#ccc" stroke-width="1"/>
                  </svg>
                  <span>方格</span>
                </div>
              </div>
            </div>

            <div class="form-group">
              <label class="label">字体大小 ({{ charSize }}px)</label>
              <input 
                type="range" 
                v-model="charSize" 
                min="60" 
                max="150" 
                class="slider"
              >
            </div>

            <div class="form-group">
              <label class="label">间距 ({{ spacing }}px)</label>
              <input 
                type="range" 
                v-model="spacing" 
                min="5" 
                max="30" 
                class="slider"
              >
            </div>

            <div class="form-group">
              <div class="checkbox-item">
                <input type="checkbox" id="isOutline" v-model="isOutline">
                <label for="isOutline">空心字（描红模式）</label>
              </div>
            </div>

            <div class="form-group">
              <div class="checkbox-item">
                <input type="checkbox" id="showPinyin" v-model="showPinyin">
                <label for="showPinyin">显示拼音</label>
              </div>
            </div>

            <div class="form-group">
              <label class="label">每页列数 ({{ cols }})</label>
              <input 
                type="range" 
                v-model="cols" 
                min="4" 
                max="12" 
                class="slider"
              >
            </div>

            <div class="form-group">
              <label class="label">每页行数 ({{ rows }})</label>
              <input 
                type="range" 
                v-model="rows" 
                min="5" 
                max="15" 
                class="slider"
              >
            </div>

            <div class="divider"></div>
            <button class="btn btn-primary generate-btn" @click="generatePractice" :disabled="isGenerating">
              <span v-if="isGenerating">生成中...</span>
              <span v-else>生成字帖</span>
            </button>
          </div>
        </div>

        <div class="preview-panel">
          <div class="card preview-card">
            <div class="preview-header">
              <h3>字帖预览</h3>
              <div class="preview-actions">
                <button class="btn btn-outline" @click="downloadSVG" v-if="previewSVG">
                  下载SVG
                </button>
                <button class="btn btn-outline" @click="downloadPNG" v-if="previewSVG">
                  下载PNG
                </button>
              </div>
            </div>
            
            <div class="preview-container" ref="previewContainer">
              <div v-if="!previewSVG && !isGenerating" class="empty-state">
                <div class="empty-icon">✍️</div>
                <p>请设置参数后点击"生成字帖"</p>
              </div>
              
              <div v-if="isGenerating" class="loading-state">
                <div class="spinner"></div>
                <p>正在生成字帖...</p>
              </div>

              <div 
                v-if="previewSVG" 
                class="svg-container" 
                v-html="previewSVG"
              ></div>
            </div>

            <div v-if="selectedCharacters.length > 0" class="characters-list">
              <h4>已选汉字 ({{ selectedCharacters.length }})</h4>
              <div class="char-grid">
                <div 
                  v-for="(char, index) in selectedCharacters" 
                  :key="index"
                  :class="['char-item', { 'not-found': !char.found }]"
                >
                  <span class="char-text">{{ char.char }}</span>
                  <span v-if="char.pinyin" class="char-pinyin">{{ char.pinyin }}</span>
                  <span v-if="!char.found" class="char-not-found">未收录</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>

    <footer class="footer">
      <div class="container">
        <p>字帖生成器 - 智能练字工具</p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import api from './api'

const mode = ref('grade')
const selectedGrade = ref('')
const charCount = ref(20)
const customText = ref('')
const gridType = ref('tian')
const charSize = ref(100)
const spacing = ref(10)
const isOutline = ref(false)
const showPinyin = ref(true)
const cols = ref(8)
const rows = ref(10)

const grades = ref([])
const selectedCharacters = ref([])
const previewSVG = ref('')
const isGenerating = ref(false)
const previewContainer = ref(null)

onMounted(async () => {
  try {
    const response = await api.getGrades()
    grades.value = response.data
    if (grades.value.length > 0) {
      selectedGrade.value = grades.value[0].id
    }
  } catch (error) {
    console.error('加载年级数据失败:', error)
  }
})

const generatePractice = async () => {
  isGenerating.value = true
  previewSVG.value = ''
  
  try {
    let response
    const config = {
      grid_type: gridType.value,
      char_size: charSize.value,
      spacing: spacing.value,
      is_outline: isOutline.value,
      show_pinyin: showPinyin.value,
      cols: cols.value,
      rows: rows.value
    }

    if (mode.value === 'grade') {
      response = await api.generatePractice({
        mode: 'grade',
        grade_id: selectedGrade.value,
        count: charCount.value,
        ...config
      })
    } else if (mode.value === 'random') {
      const params = {
        mode: 'random',
        count: charCount.value,
        ...config
      }
      if (selectedGrade.value) {
        params.grade_id = selectedGrade.value
      }
      response = await api.generatePractice(params)
    } else if (mode.value === 'custom') {
      const chars = customText.value.replace(/\s/g, '').split('')
      if (chars.length === 0) {
        alert('请输入汉字')
        isGenerating.value = false
        return
      }
      response = await api.generatePractice({
        mode: 'custom',
        chars: chars,
        ...config
      })
    }

    selectedCharacters.value = response.data.characters

    const previewResponse = await api.previewPractice({
      characters: response.data.characters,
      config: response.data.config
    })
    
    previewSVG.value = previewResponse.data.svg
  } catch (error) {
    console.error('生成字帖失败:', error)
    alert('生成字帖失败，请稍后重试')
  } finally {
    isGenerating.value = false
  }
}

const downloadSVG = () => {
  if (!previewSVG.value) return
  
  const blob = new Blob([previewSVG.value], { type: 'image/svg+xml' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `字帖_${Date.now()}.svg`
  a.click()
  URL.revokeObjectURL(url)
}

const downloadPNG = async () => {
  if (!previewSVG.value || !previewContainer.value) return
  
  const svgElement = previewContainer.value.querySelector('svg')
  if (!svgElement) return
  
  const svgData = new XMLSerializer().serializeToString(svgElement)
  const canvas = document.createElement('canvas')
  const ctx = canvas.getContext('2d')
  
  const img = new Image()
  const svgBlob = new Blob([svgData], { type: 'image/svg+xml;charset=utf-8' })
  const url = URL.createObjectURL(svgBlob)
  
  img.onload = () => {
    canvas.width = img.width * 2
    canvas.height = img.height * 2
    ctx.scale(2, 2)
    ctx.drawImage(img, 0, 0)
    
    const pngUrl = canvas.toDataURL('image/png')
    const a = document.createElement('a')
    a.href = pngUrl
    a.download = `字帖_${Date.now()}.png`
    a.click()
    
    URL.revokeObjectURL(url)
  }
  
  img.src = url
}
</script>

<style scoped>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: linear-gradient(135deg, var(--primary-color), var(--primary-dark));
  color: white;
  padding: 24px 0;
  box-shadow: var(--shadow-md);
}

.header-content {
  text-align: center;
}

.logo {
  font-size: 2rem;
  font-weight: 600;
  margin-bottom: 8px;
  color: white;
}

.logo-icon {
  margin-right: 10px;
}

.subtitle {
  font-size: 1rem;
  opacity: 0.9;
  color: rgba(255, 255, 255, 0.9);
}

.main-content {
  flex: 1;
  padding: 32px 0;
}

.grid-container {
  display: grid;
  grid-template-columns: 380px 1fr;
  gap: 24px;
}

.config-panel {
  position: sticky;
  top: 24px;
  align-self: start;
}

.form-section {
  margin-top: 16px;
}

.divider {
  margin: 20px 0;
}

.form-group {
  margin-bottom: 16px;
}

.form-select, .form-textarea {
  width: 100%;
}

.form-textarea {
  resize: vertical;
  min-height: 100px;
}

.hint {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 6px;
}

.grid-options {
  display: flex;
  gap: 12px;
}

.grid-option {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 12px;
  border: 2px solid var(--border-color);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: var(--transition);
}

.grid-option:hover {
  border-color: var(--primary-light);
}

.grid-option.selected {
  border-color: var(--primary-color);
  background-color: rgba(76, 175, 80, 0.05);
}

.grid-preview {
  width: 40px;
  height: 40px;
}

.grid-option span {
  font-size: 13px;
  color: var(--text-secondary);
}

.checkbox-item {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.checkbox-item input[type="checkbox"] {
  width: 18px;
  height: 18px;
  accent-color: var(--primary-color);
}

.checkbox-item label {
  cursor: pointer;
  font-size: 14px;
}

.generate-btn {
  width: 100%;
  padding: 14px;
  font-size: 16px;
}

.generate-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.preview-card {
  min-height: 600px;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.preview-actions {
  display: flex;
  gap: 10px;
}

.preview-container {
  background-color: var(--background-color);
  border-radius: var(--radius-md);
  padding: 20px;
  min-height: 400px;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  overflow-x: auto;
}

.empty-state, .loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  color: var(--text-secondary);
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border-color);
  border-top-color: var(--primary-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.svg-container {
  max-width: 100%;
  overflow-x: auto;
}

.svg-container svg {
  display: block;
  max-width: 100%;
  height: auto;
}

.characters-list {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
}

.characters-list h4 {
  margin-bottom: 12px;
  font-size: 14px;
  color: var(--text-secondary);
}

.char-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.char-item {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 12px;
  background-color: var(--background-color);
  border-radius: var(--radius-sm);
  min-width: 50px;
}

.char-item.not-found {
  background-color: #FFF3F0;
}

.char-text {
  font-size: 20px;
  font-weight: 500;
}

.char-pinyin {
  font-size: 11px;
  color: var(--text-secondary);
  margin-top: 2px;
}

.char-not-found {
  font-size: 11px;
  color: var(--error-color);
  margin-top: 2px;
}

.footer {
  padding: 20px 0;
  text-align: center;
  background-color: var(--surface-color);
  border-top: 1px solid var(--border-color);
  margin-top: auto;
}

.footer p {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 0;
}

@media (max-width: 1024px) {
  .grid-container {
    grid-template-columns: 1fr;
  }
  
  .config-panel {
    position: static;
  }
}
</style>
