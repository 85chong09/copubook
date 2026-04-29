<template>
  <div class="app">
    <header class="header">
      <div class="header-content">
        <div class="header-left">
          <h1 class="logo">
            <span class="logo-icon">📝</span>
            字帖生成器
          </h1>
          <p class="subtitle">智能练字，轻松书写</p>
        </div>
        <div class="header-right">
          <div v-if="currentUser" class="user-info">
            <span class="welcome-text">欢迎, {{ currentUser.username }}</span>
            <div class="user-menu">
              <button class="btn btn-icon" @click="showUserMenu = !showUserMenu">
                <span class="user-avatar">{{ currentUser.username.charAt(0).toUpperCase() }}</span>
              </button>
              <div v-if="showUserMenu" class="dropdown-menu">
                <button class="dropdown-item" @click="openTab('favorites')">
                  <span>⭐</span> 我的收藏
                </button>
                <button class="dropdown-item" @click="openTab('history')">
                  <span>📋</span> 历史记录
                </button>
                <div class="dropdown-divider"></div>
                <button class="dropdown-item logout" @click="handleLogout">
                  <span>🚪</span> 退出登录
                </button>
              </div>
            </div>
          </div>
          <div v-else class="auth-buttons">
            <button class="btn btn-outline" @click="showLoginModal = true">登录</button>
            <button class="btn btn-primary" @click="showRegisterModal = true">注册</button>
          </div>
        </div>
      </div>
    </header>

    <div class="tab-nav" v-if="currentTab">
      <div class="container">
        <button class="tab-item" :class="{ active: currentTab === 'favorites' }" @click="openTab('favorites')">
          ⭐ 我的收藏
        </button>
        <button class="tab-item" :class="{ active: currentTab === 'history' }" @click="openTab('history')">
          📋 历史记录
        </button>
        <button class="tab-item close-tab" @click="closeTab">
          ✕ 关闭
        </button>
      </div>
    </div>

    <main class="main-content">
      <div v-if="currentTab === 'favorites'" class="container favorites-page">
        <div class="card">
          <div class="page-header">
            <h2>我的收藏</h2>
            <div class="favorites-actions">
              <button 
                v-if="selectedFavorites.length > 0" 
                class="btn btn-outline danger" 
                @click="batchRemoveFavorites"
              >
                批量取消收藏 ({{ selectedFavorites.length }})
              </button>
              <button 
                v-if="favorites.length > 0" 
                class="btn btn-secondary" 
                @click="generateFromFavorites"
              >
                从收藏生成字帖
              </button>
            </div>
          </div>

          <div v-if="favoritesLoading" class="loading-state">
            <div class="spinner"></div>
            <p>加载中...</p>
          </div>

          <div v-else-if="favorites.length === 0" class="empty-state">
            <div class="empty-icon">📭</div>
            <p>暂无收藏的汉字</p>
            <p class="hint">生成字帖后可以收藏常用字</p>
          </div>

          <div v-else class="favorites-grid">
            <div 
              v-for="fav in favorites" 
              :key="fav.id"
              :class="['favorite-item', { selected: selectedFavorites.includes(fav.character.id) }]"
              @click="toggleFavoriteSelection(fav.character.id)"
            >
              <div class="favorite-checkbox">
                <input 
                  type="checkbox" 
                  :checked="selectedFavorites.includes(fav.character.id)"
                  @click.stop
                >
              </div>
              <div class="favorite-char">
                <span class="char-text">{{ fav.character.char }}</span>
                <span class="char-pinyin">{{ fav.character.pinyin }}</span>
              </div>
              <div class="favorite-info">
                <span class="stroke-count">{{ fav.character.stroke_count }} 画</span>
              </div>
              <button class="btn btn-icon remove-fav" @click.stop="removeFavorite(fav.character.id)">
                ❌
              </button>
            </div>
          </div>

          <div v-if="favoritesTotal > 0" class="pagination">
            <button 
              class="btn btn-secondary" 
              :disabled="favoritesPage <= 1" 
              @click="loadFavorites(favoritesPage - 1)"
            >
              上一页
            </button>
            <span class="page-info">第 {{ favoritesPage }} 页 / 共 {{ Math.ceil(favoritesTotal / 20) }} 页</span>
            <button 
              class="btn btn-secondary" 
              :disabled="favoritesPage >= Math.ceil(favoritesTotal / 20)" 
              @click="loadFavorites(favoritesPage + 1)"
            >
              下一页
            </button>
          </div>
        </div>
      </div>

      <div v-else-if="currentTab === 'history'" class="container history-page">
        <div class="card">
          <div class="page-header">
            <h2>历史记录</h2>
            <div class="history-actions">
              <div class="history-stats" v-if="historyStats">
                <span class="stat-item">总计: {{ historyStats.total_count }} 次</span>
                <span class="stat-item">近7天: {{ historyStats.last_seven_days_count }} 次</span>
              </div>
              <button 
                v-if="history.length > 0" 
                class="btn btn-outline danger" 
                @click="clearAllHistory"
              >
                清空历史
              </button>
            </div>
          </div>

          <div v-if="historyLoading" class="loading-state">
            <div class="spinner"></div>
            <p>加载中...</p>
          </div>

          <div v-else-if="history.length === 0" class="empty-state">
            <div class="empty-icon">📭</div>
            <p>暂无历史记录</p>
            <p class="hint">登录后生成字帖会自动记录到历史</p>
          </div>

          <div v-else class="history-list">
            <div 
              v-for="item in history" 
              :key="item.id"
              class="history-item"
            >
              <div class="history-header">
                <span class="history-time">{{ formatTime(item.created_at) }}</span>
                <div class="history-actions">
                  <button class="btn btn-outline small" @click="reuseHistory(item)">
                    重新生成
                  </button>
                  <button class="btn btn-icon danger" @click="deleteHistoryItem(item.id)">
                    🗑️
                  </button>
                </div>
              </div>
              <div class="history-chars">
                <span 
                  v-for="(char, idx) in item.characters.slice(0, 10)" 
                  :key="idx"
                  :class="['char-badge', { 'not-found': !char.found }]"
                >
                  {{ char.char }}
                </span>
                <span v-if="item.characters.length > 10" class="char-more">
                  +{{ item.characters.length - 10 }} 更多
                </span>
              </div>
              <div v-if="item.config" class="history-config">
                <span class="config-item">格线: {{ getGridTypeName(item.config.grid_type) }}</span>
                <span class="config-item">大小: {{ item.config.char_size }}px</span>
                <span class="config-item" v-if="item.config.is_outline">空心字</span>
                <span class="config-item" v-if="item.config.show_pinyin">显示拼音</span>
              </div>
            </div>
          </div>

          <div v-if="historyTotal > 0" class="pagination">
            <button 
              class="btn btn-secondary" 
              :disabled="historyPage <= 1" 
              @click="loadHistory(historyPage - 1)"
            >
              上一页
            </button>
            <span class="page-info">第 {{ historyPage }} 页 / 共 {{ Math.ceil(historyTotal / 20) }} 页</span>
            <button 
              class="btn btn-secondary" 
              :disabled="historyPage >= Math.ceil(historyTotal / 20)" 
              @click="loadHistory(historyPage + 1)"
            >
              下一页
            </button>
          </div>
        </div>
      </div>

      <div v-else class="container grid-container">
        <div class="config-panel">
          <div class="card">
            <h3>字帖类型</h3>
            <div class="toggle-group">
              <div 
                :class="['toggle-item', { active: practiceType === 'chinese' }]"
                @click="practiceType = 'chinese'"
              >
                汉字字帖
              </div>
              <div 
                :class="['toggle-item', { active: practiceType === 'pinyin' }]"
                @click="practiceType = 'pinyin'"
              >
                拼音练习
              </div>
              <div 
                :class="['toggle-item', { active: practiceType === 'math' }]"
                @click="practiceType = 'math'"
              >
                数学练习
              </div>
            </div>

            <template v-if="practiceType === 'chinese'">
              <div class="divider"></div>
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
            </template>

            <template v-else-if="practiceType === 'pinyin'">
              <div class="divider"></div>
              <h3>练习模式</h3>
              <div class="toggle-group">
                <div 
                  :class="['toggle-item', { active: pinyinMode === 'trace' }]"
                  @click="pinyinMode = 'trace'"
                >
                  声母韵母描红
                </div>
                <div 
                  :class="['toggle-item', { active: pinyinMode === 'combination' }]"
                  @click="pinyinMode = 'combination'"
                >
                  拼音组合练习
                </div>
                <div 
                  :class="['toggle-item', { active: pinyinMode === 'writing' }]"
                  @click="pinyinMode = 'writing'"
                >
                  拼音书写练习
                </div>
              </div>

              <div v-if="pinyinMode === 'trace'" class="form-section">
                <div class="divider"></div>
                <h3>描红类型</h3>
                <div class="form-group">
                  <div class="checkbox-item">
                    <input type="checkbox" id="pinyinInitials" v-model="pinyinCategories" value="initials">
                    <label for="pinyinInitials">声母 (23个)</label>
                  </div>
                </div>
                <div class="form-group">
                  <div class="checkbox-item">
                    <input type="checkbox" id="pinyinFinals" v-model="pinyinCategories" value="finals">
                    <label for="pinyinFinals">韵母 (24个)</label>
                  </div>
                </div>
                <div class="form-group">
                  <div class="checkbox-item">
                    <input type="checkbox" id="pinyinOverall" v-model="pinyinCategories" value="overall">
                    <label for="pinyinOverall">整体认读音节 (16个)</label>
                  </div>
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
                  <input type="checkbox" id="pinyinOutline" v-model="isOutline">
                  <label for="pinyinOutline">空心字（描红模式）</label>
                </div>
              </div>

              <div v-if="pinyinMode === 'combination' || pinyinMode === 'writing'" class="form-group">
                <div class="checkbox-item">
                  <input type="checkbox" id="showTones" v-model="showTones">
                  <label for="showTones">显示声调</label>
                </div>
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
            </template>

            <template v-else-if="practiceType === 'math'">
              <div class="divider"></div>
              <h3>运算类型</h3>
              <div class="form-group">
                <p class="hint">可单选一种类型，也可混合两种类型</p>
                <div class="operation-options">
                  <div 
                    :class="['operation-option', { selected: selectedOperations.includes('add') }]"
                    @click="toggleOperation('add')"
                  >
                    <span class="operation-icon">➕</span>
                    <span>加法</span>
                  </div>
                  <div 
                    :class="['operation-option', { selected: selectedOperations.includes('subtract') }]"
                    @click="toggleOperation('subtract')"
                  >
                    <span class="operation-icon">➖</span>
                    <span>减法</span>
                  </div>
                  <div 
                    :class="['operation-option', { selected: selectedOperations.includes('multiply') }]"
                    @click="toggleOperation('multiply')"
                  >
                    <span class="operation-icon">✖️</span>
                    <span>乘法</span>
                  </div>
                  <div 
                    :class="['operation-option', { selected: selectedOperations.includes('divide') }]"
                    @click="toggleOperation('divide')"
                  >
                    <span class="operation-icon">➗</span>
                    <span>除法</span>
                  </div>
                </div>
              </div>

              <div class="divider"></div>
              <h3>显示格式</h3>
              <div class="form-group">
                <label class="label">计算方式</label>
                <div class="toggle-group">
                  <div 
                    :class="['toggle-item', { active: mathLayout === 'horizontal' }]"
                    @click="mathLayout = 'horizontal'"
                  >
                    横式
                  </div>
                  <div 
                    :class="['toggle-item', { active: mathLayout === 'vertical' }]"
                    @click="mathLayout = 'vertical'"
                  >
                    竖式
                  </div>
                </div>
              </div>

              <div class="divider"></div>
              <h3>题目设置</h3>
              <div class="form-group">
                <label class="label">题目数量 ({{ mathCount }})</label>
                <input 
                  type="range" 
                  v-model="mathCount" 
                  min="10" 
                  max="100" 
                  class="slider"
                >
              </div>

              <div class="form-group">
                <label class="label">最大数值 ({{ mathMaxNum }})</label>
                <input 
                  type="range" 
                  v-model="mathMaxNum" 
                  min="10" 
                  max="1000" 
                  step="10"
                  class="slider"
                >
                <p class="hint">乘法和除法将使用 1-9 的乘数</p>
              </div>

              <div class="form-group">
                <div class="checkbox-item">
                  <input type="checkbox" id="allowNegative" v-model="allowNegative">
                  <label for="allowNegative">减法允许负数结果</label>
                </div>
              </div>

              <div class="form-group">
                <div class="checkbox-item">
                  <input type="checkbox" id="showAnswer" v-model="showAnswer">
                  <label for="showAnswer">显示答案</label>
                </div>
              </div>

              <div class="form-group">
                <label class="label">每页列数 ({{ mathCols }})</label>
                <input 
                  type="range" 
                  v-model="mathCols" 
                  min="2" 
                  max="5" 
                  class="slider"
                >
              </div>

              <div class="form-group">
                <label class="label">每页行数 ({{ mathRows }})</label>
                <input 
                  type="range" 
                  v-model="mathRows" 
                  min="4" 
                  max="15" 
                  class="slider"
                >
              </div>
            </template>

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
              <div class="list-header">
                <h4>已选汉字 ({{ selectedCharacters.length }})</h4>
                <button 
                  v-if="currentUser" 
                  class="btn btn-outline small" 
                  @click="batchAddFavorites"
                >
                  全部收藏
                </button>
              </div>
              <div class="char-grid">
                <div 
                  v-for="(char, index) in selectedCharacters" 
                  :key="index"
                  :class="['char-item', { 'not-found': !char.found }]"
                >
                  <span class="char-text">{{ char.char }}</span>
                  <span v-if="char.pinyin" class="char-pinyin">{{ char.pinyin }}</span>
                  <span v-if="!char.found" class="char-not-found">未收录</span>
                  <button 
                    v-if="currentUser && char.found && char.id" 
                    class="btn btn-icon fav-btn"
                    :class="{ 'is-fav': favoriteMap[char.id] }"
                    @click="toggleFavorite(char.id)"
                  >
                    {{ favoriteMap[char.id] ? '⭐' : '☆' }}
                  </button>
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

    <div v-if="showLoginModal" class="modal-overlay" @click.self="closeLoginModal">
      <div class="modal">
        <div class="modal-header">
          <h3>登录</h3>
          <button class="btn btn-icon close-btn" @click="closeLoginModal">✕</button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="handleLogin">
            <div class="form-group">
              <label class="label">用户名/邮箱</label>
              <input 
                type="text" 
                v-model="loginForm.login_identifier" 
                placeholder="请输入用户名或邮箱"
                class="form-input"
                required
              >
            </div>
            <div class="form-group">
              <label class="label">密码</label>
              <input 
                type="password" 
                v-model="loginForm.password" 
                placeholder="请输入密码"
                class="form-input"
                required
              >
            </div>
            <div v-if="loginError" class="error-message">{{ loginError }}</div>
            <button type="submit" class="btn btn-primary btn-block" :disabled="isLoggingIn">
              {{ isLoggingIn ? '登录中...' : '登录' }}
            </button>
          </form>
          <div class="modal-footer">
            <p>还没有账号？<button class="link-btn" @click="switchToRegister">立即注册</button></p>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showRegisterModal" class="modal-overlay" @click.self="closeRegisterModal">
      <div class="modal">
        <div class="modal-header">
          <h3>注册</h3>
          <button class="btn btn-icon close-btn" @click="closeRegisterModal">✕</button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="handleRegister">
            <div class="form-group">
              <label class="label">用户名</label>
              <input 
                type="text" 
                v-model="registerForm.username" 
                placeholder="3-20个字符，支持字母、数字、下划线和中文"
                class="form-input"
                required
              >
              <p v-if="registerErrors.username" class="field-error">{{ registerErrors.username }}</p>
            </div>
            <div class="form-group">
              <label class="label">邮箱</label>
              <input 
                type="email" 
                v-model="registerForm.email" 
                placeholder="请输入邮箱地址"
                class="form-input"
                required
              >
              <p v-if="registerErrors.email" class="field-error">{{ registerErrors.email }}</p>
            </div>
            <div class="form-group">
              <label class="label">密码</label>
              <input 
                type="password" 
                v-model="registerForm.password" 
                placeholder="至少6位字符"
                class="form-input"
                required
              >
              <p v-if="registerErrors.password" class="field-error">{{ registerErrors.password }}</p>
            </div>
            <div class="form-group">
              <label class="label">确认密码</label>
              <input 
                type="password" 
                v-model="registerForm.confirmPassword" 
                placeholder="请再次输入密码"
                class="form-input"
                required
              >
              <p v-if="registerErrors.confirmPassword" class="field-error">{{ registerErrors.confirmPassword }}</p>
            </div>
            <div v-if="registerError" class="error-message">{{ registerError }}</div>
            <button type="submit" class="btn btn-primary btn-block" :disabled="isRegistering">
              {{ isRegistering ? '注册中...' : '注册' }}
            </button>
          </form>
          <div class="modal-footer">
            <p>已有账号？<button class="link-btn" @click="switchToLogin">立即登录</button></p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import api from './api'

const practiceType = ref('chinese')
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

const selectedOperations = ref(['add'])
const mathLayout = ref('horizontal')
const mathCount = ref(30)
const mathMaxNum = ref(100)
const allowNegative = ref(false)
const showAnswer = ref(false)
const mathCols = ref(3)
const mathRows = ref(8)

const pinyinMode = ref('trace')
const pinyinCategories = ref(['initials', 'finals', 'overall'])
const showTones = ref(true)

const toggleOperation = (op) => {
  const idx = selectedOperations.value.indexOf(op)
  if (idx > -1) {
    if (selectedOperations.value.length > 1) {
      selectedOperations.value.splice(idx, 1)
    }
  } else {
    if (selectedOperations.value.length < 2) {
      selectedOperations.value.push(op)
    }
  }
}

const grades = ref([])
const selectedCharacters = ref([])
const previewSVG = ref('')
const isGenerating = ref(false)
const previewContainer = ref(null)

const currentUser = ref(null)
const showUserMenu = ref(false)
const currentTab = ref(null)

const showLoginModal = ref(false)
const showRegisterModal = ref(false)
const isLoggingIn = ref(false)
const isRegistering = ref(false)
const loginError = ref('')
const registerError = ref('')
const loginForm = ref({
  login_identifier: '',
  password: ''
})
const registerForm = ref({
  username: '',
  email: '',
  password: '',
  confirmPassword: ''
})
const registerErrors = ref({})

const favorites = ref([])
const favoritesLoading = ref(false)
const favoritesPage = ref(1)
const favoritesTotal = ref(0)
const selectedFavorites = ref([])
const favoriteMap = ref({})

const history = ref([])
const historyLoading = ref(false)
const historyPage = ref(1)
const historyTotal = ref(0)
const historyStats = ref(null)

watch(currentUser, () => {
  if (currentUser.value) {
    loadFavorites()
    loadHistoryStats()
  } else {
    favorites.value = []
    favoriteMap.value = {}
    history.value = []
    historyStats.value = null
  }
})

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

  const token = api.getToken()
  if (token) {
    try {
      const response = await api.getCurrentUser()
      currentUser.value = response.data.user
    } catch (error) {
      console.error('验证 token 失败:', error)
      api.removeToken()
    }
  }

  window.addEventListener('user:logout', () => {
    currentUser.value = null
    api.removeToken()
  })
})

const generatePractice = async () => {
  isGenerating.value = true
  previewSVG.value = ''
  
  try {
    let response

    if (practiceType.value === 'math') {
      if (selectedOperations.value.length === 0) {
        alert('请至少选择一种运算类型')
        isGenerating.value = false
        return
      }

      response = await api.generatePractice({
        mode: 'math',
        operations: selectedOperations.value,
        count: mathCount.value,
        max_num: mathMaxNum.value,
        allow_negative: allowNegative.value,
        layout: mathLayout.value,
        show_answer: showAnswer.value,
        char_size: charSize.value,
        spacing: spacing.value,
        cols: mathCols.value,
        rows: mathRows.value
      })
    } else if (practiceType.value === 'pinyin') {
      if (pinyinMode.value === 'trace' && pinyinCategories.value.length === 0) {
        alert('请至少选择一种描红类型')
        isGenerating.value = false
        return
      }

      response = await api.generatePractice({
        mode: 'pinyin',
        pinyin_mode: pinyinMode.value,
        count: charCount.value,
        categories: pinyinCategories.value.length > 0 ? pinyinCategories.value : null,
        show_tones: showTones.value,
        grid_type: gridType.value,
        char_size: charSize.value,
        spacing: spacing.value,
        is_outline: isOutline.value,
        cols: cols.value,
        rows: rows.value
      })
    } else {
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
    }

    selectedCharacters.value = response.data.characters

    if (currentUser.value && practiceType.value === 'chinese') {
      const foundIds = response.data.characters
        .filter(c => c.found && c.id)
        .map(c => c.id)
      
      if (foundIds.length > 0) {
        const favStatus = {}
        for (const id of foundIds) {
          try {
            const res = await api.checkFavorite(id)
            favStatus[id] = res.data.is_favorite
          } catch (e) {
            favStatus[id] = false
          }
        }
        favoriteMap.value = favStatus
      }
    }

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

const closeLoginModal = () => {
  showLoginModal.value = false
  loginError.value = ''
  loginForm.value = { login_identifier: '', password: '' }
}

const closeRegisterModal = () => {
  showRegisterModal.value = false
  registerError.value = ''
  registerErrors.value = {}
  registerForm.value = { username: '', email: '', password: '', confirmPassword: '' }
}

const switchToRegister = () => {
  closeLoginModal()
  showRegisterModal.value = true
}

const switchToLogin = () => {
  closeRegisterModal()
  showLoginModal.value = true
}

const handleLogin = async () => {
  if (!loginForm.value.login_identifier || !loginForm.value.password) {
    loginError.value = '请输入用户名/邮箱和密码'
    return
  }

  isLoggingIn.value = true
  loginError.value = ''

  try {
    const response = await api.login(loginForm.value)
    api.setToken(response.data.access_token)
    currentUser.value = response.data.user
    closeLoginModal()
    alert('登录成功！')
  } catch (error) {
    loginError.value = error.response?.data?.error || '登录失败，请稍后重试'
  } finally {
    isLoggingIn.value = false
  }
}

const handleRegister = async () => {
  registerErrors.value = {}
  registerError.value = ''

  if (!registerForm.value.username) {
    registerErrors.value.username = '请输入用户名'
  }
  if (!registerForm.value.email) {
    registerErrors.value.email = '请输入邮箱'
  }
  if (!registerForm.value.password) {
    registerErrors.value.password = '请输入密码'
  } else if (registerForm.value.password.length < 6) {
    registerErrors.value.password = '密码长度不能少于6位'
  }
  if (registerForm.value.password !== registerForm.value.confirmPassword) {
    registerErrors.value.confirmPassword = '两次输入的密码不一致'
  }

  if (Object.keys(registerErrors.value).length > 0) {
    return
  }

  isRegistering.value = true

  try {
    const response = await api.register({
      username: registerForm.value.username,
      email: registerForm.value.email,
      password: registerForm.value.password
    })
    api.setToken(response.data.access_token)
    currentUser.value = response.data.user
    closeRegisterModal()
    alert('注册成功！')
  } catch (error) {
    registerError.value = error.response?.data?.error || '注册失败，请稍后重试'
  } finally {
    isRegistering.value = false
  }
}

const handleLogout = async () => {
  try {
    await api.logout()
  } catch (error) {
    console.error('登出失败:', error)
  }
  api.removeToken()
  currentUser.value = null
  showUserMenu.value = false
  currentTab.value = null
  alert('已退出登录')
}

const openTab = (tab) => {
  currentTab.value = tab
  showUserMenu.value = false
  if (tab === 'favorites') {
    loadFavorites()
  } else if (tab === 'history') {
    loadHistory()
    loadHistoryStats()
  }
}

const closeTab = () => {
  currentTab.value = null
}

const loadFavorites = async (page = 1) => {
  if (!currentUser.value) return
  
  favoritesLoading.value = true
  favoritesPage.value = page

  try {
    const response = await api.getFavorites(page, 20)
    favorites.value = response.data.favorites
    favoritesTotal.value = response.data.total
    
    const newMap = { ...favoriteMap.value }
    response.data.favorites.forEach(fav => {
      newMap[fav.character.id] = true
    })
    favoriteMap.value = newMap
  } catch (error) {
    console.error('加载收藏失败:', error)
  } finally {
    favoritesLoading.value = false
  }
}

const toggleFavoriteSelection = (charId) => {
  const idx = selectedFavorites.value.indexOf(charId)
  if (idx > -1) {
    selectedFavorites.value.splice(idx, 1)
  } else {
    selectedFavorites.value.push(charId)
  }
}

const toggleFavorite = async (charId) => {
  if (!currentUser.value) {
    showLoginModal.value = true
    return
  }

  try {
    if (favoriteMap.value[charId]) {
      await api.removeFavorite(charId)
      favoriteMap.value[charId] = false
    } else {
      await api.addFavorite(charId)
      favoriteMap.value[charId] = true
    }
  } catch (error) {
    console.error('操作收藏失败:', error)
    alert('操作失败，请稍后重试')
  }
}

const removeFavorite = async (charId) => {
  try {
    await api.removeFavorite(charId)
    favoriteMap.value[charId] = false
    loadFavorites(favoritesPage.value)
  } catch (error) {
    console.error('取消收藏失败:', error)
    alert('操作失败，请稍后重试')
  }
}

const batchAddFavorites = async () => {
  const foundIds = selectedCharacters.value
    .filter(c => c.found && c.id && !favoriteMap.value[c.id])
    .map(c => c.id)

  if (foundIds.length === 0) {
    alert('没有可收藏的汉字')
    return
  }

  try {
    await api.batchAddFavorites(foundIds)
    foundIds.forEach(id => {
      favoriteMap.value[id] = true
    })
    alert(`成功收藏 ${foundIds.length} 个汉字`)
  } catch (error) {
    console.error('批量收藏失败:', error)
    alert('操作失败，请稍后重试')
  }
}

const batchRemoveFavorites = async () => {
  if (selectedFavorites.value.length === 0) {
    alert('请选择要取消收藏的汉字')
    return
  }

  try {
    await api.batchRemoveFavorites(selectedFavorites.value)
    selectedFavorites.value.forEach(id => {
      favoriteMap.value[id] = false
    })
    selectedFavorites.value = []
    loadFavorites(favoritesPage.value)
    alert('取消收藏成功')
  } catch (error) {
    console.error('批量取消收藏失败:', error)
    alert('操作失败，请稍后重试')
  }
}

const generateFromFavorites = () => {
  const favChars = favorites.value.map(f => f.character.char)
  if (favChars.length === 0) {
    alert('没有收藏的汉字')
    return
  }
  customText.value = favChars.join('')
  mode.value = 'custom'
  closeTab()
}

const loadHistory = async (page = 1) => {
  if (!currentUser.value) return
  
  historyLoading.value = true
  historyPage.value = page

  try {
    const response = await api.getHistory(page, 20)
    history.value = response.data.history
    historyTotal.value = response.data.total
  } catch (error) {
    console.error('加载历史记录失败:', error)
  } finally {
    historyLoading.value = false
  }
}

const loadHistoryStats = async () => {
  if (!currentUser.value) return

  try {
    const response = await api.getHistoryStats()
    historyStats.value = response.data.stats
  } catch (error) {
    console.error('加载历史统计失败:', error)
  }
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getGridTypeName = (type) => {
  const names = {
    'tian': '田字格',
    'mi': '米字格',
    'fang': '方格'
  }
  return names[type] || type
}

const reuseHistory = (item) => {
  const chars = item.characters.map(c => c.char).join('')
  customText.value = chars
  mode.value = 'custom'
  
  if (item.config) {
    gridType.value = item.config.grid_type || 'tian'
    charSize.value = item.config.char_size || 100
    spacing.value = item.config.spacing || 10
    isOutline.value = item.config.is_outline || false
    showPinyin.value = item.config.show_pinyin !== false
    cols.value = item.config.cols || 8
    rows.value = item.config.rows || 10
  }
  
  closeTab()
}

const deleteHistoryItem = async (historyId) => {
  if (!confirm('确定要删除这条历史记录吗？')) return

  try {
    await api.deleteHistoryItem(historyId)
    loadHistory(historyPage.value)
    loadHistoryStats()
  } catch (error) {
    console.error('删除历史记录失败:', error)
    alert('操作失败，请稍后重试')
  }
}

const clearAllHistory = async () => {
  if (!confirm('确定要清空所有历史记录吗？此操作不可恢复。')) return

  try {
    await api.clearHistory()
    history.value = []
    historyTotal.value = 0
    loadHistoryStats()
  } catch (error) {
    console.error('清空历史记录失败:', error)
    alert('操作失败，请稍后重试')
  }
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
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.header-left {
  text-align: left;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.logo {
  font-size: 1.8rem;
  font-weight: 600;
  margin-bottom: 4px;
  color: white;
}

.logo-icon {
  margin-right: 10px;
}

.subtitle {
  font-size: 0.9rem;
  opacity: 0.9;
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 0;
}

.auth-buttons {
  display: flex;
  gap: 12px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.welcome-text {
  font-size: 0.9rem;
}

.user-menu {
  position: relative;
}

.user-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  color: white;
  cursor: pointer;
}

.user-avatar:hover {
  background: rgba(255, 255, 255, 0.3);
}

.btn-icon {
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
}

.dropdown-menu {
  position: absolute;
  top: 100%;
  right: 0;
  margin-top: 8px;
  background: var(--surface-color);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-lg);
  min-width: 160px;
  z-index: 100;
}

.dropdown-item {
  width: 100%;
  padding: 12px 16px;
  text-align: left;
  background: none;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.9rem;
  color: var(--text-primary);
  transition: var(--transition);
}

.dropdown-item:first-child {
  border-radius: var(--radius-md) var(--radius-md) 0 0;
}

.dropdown-item:last-child {
  border-radius: 0 0 var(--radius-md) var(--radius-md);
}

.dropdown-item:hover {
  background: var(--background-color);
}

.dropdown-item.logout {
  color: var(--error-color);
}

.dropdown-divider {
  height: 1px;
  background: var(--border-color);
  margin: 4px 0;
}

.tab-nav {
  background: var(--surface-color);
  border-bottom: 1px solid var(--border-color);
  box-shadow: var(--shadow-sm);
}

.tab-nav .container {
  display: flex;
  gap: 4px;
  padding: 12px 20px;
}

.tab-item {
  padding: 10px 20px;
  background: var(--background-color);
  border: none;
  border-radius: var(--radius-sm);
  cursor: pointer;
  font-size: 0.95rem;
  transition: var(--transition);
}

.tab-item.active {
  background: var(--primary-color);
  color: white;
}

.tab-item:hover:not(.active) {
  background: var(--border-color);
}

.tab-item.close-tab {
  margin-left: auto;
  background: var(--error-color);
  color: white;
}

.tab-item.close-tab:hover {
  background: #c0392b;
}

.main-content {
  flex: 1;
  padding: 32px 0;
}

.grid-container {
  display: grid;
  grid-template-columns: 380px 1fr;
  gap: 24px;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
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
  height: 1px;
  background-color: var(--border-color);
  margin: 20px 0;
}

.form-group {
  margin-bottom: 16px;
}

.form-select, .form-textarea, .form-input {
  width: 100%;
}

.form-input {
  padding: 10px 14px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-sm);
  font-size: 14px;
  outline: none;
  transition: var(--transition);
}

.form-input:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(76, 175, 80, 0.1);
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

.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.characters-list h4 {
  margin-bottom: 0;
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
  position: relative;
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

.fav-btn {
  position: absolute;
  top: 2px;
  right: 2px;
  font-size: 12px;
  opacity: 0.6;
  transition: var(--transition);
}

.fav-btn:hover {
  opacity: 1;
  transform: scale(1.2);
}

.fav-btn.is-fav {
  opacity: 1;
}

.favorites-page, .history-page {
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h2 {
  margin-bottom: 0;
}

.favorites-actions, .history-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.history-stats {
  display: flex;
  gap: 24px;
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.stat-item {
  padding: 4px 12px;
  background: var(--background-color);
  border-radius: var(--radius-sm);
}

.favorites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 16px;
}

.favorite-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: var(--background-color);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: var(--transition);
  border: 2px solid transparent;
}

.favorite-item:hover {
  box-shadow: var(--shadow-sm);
}

.favorite-item.selected {
  border-color: var(--primary-color);
  background: rgba(76, 175, 80, 0.05);
}

.favorite-checkbox {
  display: flex;
  align-items: center;
}

.favorite-checkbox input[type="checkbox"] {
  width: 18px;
  height: 18px;
  accent-color: var(--primary-color);
}

.favorite-char {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.favorite-char .char-text {
  font-size: 28px;
}

.favorite-info {
  flex: 1;
  font-size: 0.85rem;
  color: var(--text-secondary);
}

.remove-fav {
  opacity: 0;
  transition: var(--transition);
  font-size: 16px;
}

.favorite-item:hover .remove-fav {
  opacity: 1;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.history-item {
  background: var(--background-color);
  border-radius: var(--radius-md);
  padding: 20px;
  transition: var(--transition);
}

.history-item:hover {
  box-shadow: var(--shadow-sm);
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.history-time {
  font-size: 0.9rem;
  color: var(--text-secondary);
}

.history-actions {
  display: flex;
  gap: 8px;
}

.btn.small {
  padding: 6px 12px;
  font-size: 0.85rem;
}

.btn.danger {
  color: var(--error-color);
  border-color: var(--error-color);
}

.btn.danger:hover {
  background: var(--error-color);
  color: white;
}

.history-chars {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}

.char-badge {
  padding: 8px 12px;
  background: var(--surface-color);
  border-radius: var(--radius-sm);
  font-size: 1.1rem;
  font-weight: 500;
}

.char-badge.not-found {
  background: #FFF3F0;
  color: var(--error-color);
}

.char-more {
  padding: 8px 12px;
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.history-config {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 0.85rem;
  color: var(--text-secondary);
}

.config-item {
  padding: 4px 10px;
  background: var(--surface-color);
  border-radius: var(--radius-sm);
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
}

.page-info {
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  animation: fadeIn 0.2s ease;
}

.modal {
  background: var(--surface-color);
  border-radius: var(--radius-lg);
  width: 100%;
  max-width: 400px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: var(--shadow-lg);
  animation: fadeIn 0.3s ease;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-color);
}

.modal-header h3 {
  margin-bottom: 0;
  font-size: 1.25rem;
}

.close-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--background-color);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  color: var(--text-secondary);
}

.close-btn:hover {
  background: var(--border-color);
  color: var(--text-primary);
}

.modal-body {
  padding: 24px;
}

.modal-footer {
  padding: 16px 24px;
  border-top: 1px solid var(--border-color);
  text-align: center;
}

.modal-footer p {
  margin-bottom: 0;
  font-size: 0.9rem;
  color: var(--text-secondary);
}

.link-btn {
  background: none;
  border: none;
  color: var(--primary-color);
  cursor: pointer;
  font-size: 0.9rem;
  padding: 0;
}

.link-btn:hover {
  text-decoration: underline;
}

.btn-block {
  width: 100%;
  padding: 12px;
  font-size: 1rem;
}

.error-message {
  background: #FFF3F0;
  color: var(--error-color);
  padding: 12px;
  border-radius: var(--radius-sm);
  margin-bottom: 16px;
  font-size: 0.9rem;
}

.field-error {
  color: var(--error-color);
  font-size: 0.8rem;
  margin-top: 4px;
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

.operation-options {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.operation-option {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 16px 12px;
  border: 2px solid var(--border-color);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: var(--transition);
}

.operation-option:hover {
  border-color: var(--primary-light);
  background-color: rgba(76, 175, 80, 0.05);
}

.operation-option.selected {
  border-color: var(--primary-color);
  background-color: rgba(76, 175, 80, 0.1);
}

.operation-icon {
  font-size: 24px;
}

.operation-option span:last-child {
  font-size: 14px;
  color: var(--text-primary);
}

@media (max-width: 1024px) {
  .grid-container {
    grid-template-columns: 1fr;
  }
  
  .config-panel {
    position: static;
  }
  
  .header-content {
    flex-direction: column;
    gap: 16px;
  }
  
  .header-left {
    text-align: center;
  }
}

@media (max-width: 768px) {
  .container {
    padding: 0 16px;
  }
  
  h1 {
    font-size: 2rem;
  }
  
  h2 {
    font-size: 1.5rem;
  }
  
  .grid {
    grid-template-columns: 1fr !important;
  }
  
  .favorites-grid {
    grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  }
  
  .modal {
    margin: 16px;
    max-width: none;
  }
}
</style>