<template>
  <div class="detect">
    <div class="header">
      <router-link to="/" class="back-link">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="20" height="20">
          <polyline points="15 18 9 12 15 6"/>
        </svg>
        首页
      </router-link>
      <h1>🛡️ 风险检测</h1>
      <div class="header-right">
        <router-link to="/chat" class="chat-link">智能问答 →</router-link>
      </div>
    </div>

    <div class="container">
      <!-- 检测模式选择 -->
      <div class="mode-selector">
        <button :class="{ active: mode === 'text' }" @click="mode = 'text'">
          <span class="mode-icon">📝</span> 文本检测
        </button>
        <button :class="{ active: mode === 'image' }" @click="mode = 'image'">
          <span class="mode-icon">📷</span> 图片检测
        </button>
        <button :class="{ active: mode === 'audio' }" @click="mode = 'audio'">
          <span class="mode-icon">🎤</span> 音频检测
        </button>
      </div>

      <!-- 输入区域 -->
      <div class="input-card" v-if="!result">
        <!-- 文本输入 -->
        <div class="input-group" v-if="mode === 'text'">
          <label>可疑内容</label>
          <textarea
            v-model="form.text"
            placeholder="粘贴可疑的聊天记录、短信内容或邮件..."
            rows="5"
          ></textarea>
        </div>

        <!-- 图片上传 -->
        <div class="input-group" v-if="mode === 'image'">
          <label>上传截图</label>
          <div v-if="!form.image" class="upload-area" @click="selectFile" @dragover.prevent @drop.prevent="onDrop">
            <input type="file" ref="fileInput" accept="image/*" @change="onFileChange" hidden>
            <div class="upload-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="48" height="48">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                <polyline points="17 8 12 3 7 8"/>
                <line x1="12" y1="3" x2="12" y2="15"/>
              </svg>
            </div>
            <p>点击或拖拽上传聊天截图</p>
            <small>支持 JPG、PNG、BMP 格式，最大 10MB</small>
          </div>
          <div v-else class="image-preview">
            <img :src="imagePreview" alt="Preview">
            <div class="preview-overlay">
              <button @click="removeImage" class="remove-btn">✕ 移除</button>
              <span class="filename">{{ form.image?.name }}</span>
            </div>
          </div>
        </div>

        <!-- 音频上传 -->
        <div class="input-group" v-if="mode === 'audio'">
          <label>上传录音</label>
          <div v-if="!form.audio" class="upload-area audio-upload-area" @click="selectAudioFile" @dragover.prevent @drop.prevent="onAudioDrop">
            <input type="file" ref="audioFileInput" accept="audio/*,.wav,.mp3,.m4a,.aac,.ogg,.flac,.amr" @change="onAudioFileChange" hidden>
            <div class="upload-icon audio-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="48" height="48">
                <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/>
                <path d="M19 10v2a7 7 0 0 1-14 0v-2"/>
                <line x1="12" y1="19" x2="12" y2="23"/>
                <line x1="8" y1="23" x2="16" y2="23"/>
              </svg>
            </div>
            <p>点击上传或拖拽录音文件</p>
            <small>支持 WAV、MP3、M4A、AAC、OGG、FLAC、AMR 格式，最大 50MB</small>
          </div>
          <div v-else class="audio-preview">
            <div class="audio-player">
              <audio :src="audioPreview" controls class="audio-element"></audio>
            </div>
            <div class="audio-info">
              <span class="audio-filename">{{ form.audio?.name }}</span>
              <span class="audio-size">{{ formatFileSize(form.audio?.size) }}</span>
            </div>
            <button @click="removeAudio" class="remove-btn audio-remove-btn">✕ 移除</button>
          </div>
        </div>

        <!-- 补充文字（图片/音频模式下） -->
        <div class="input-group" v-if="(mode === 'image' && form.image) || (mode === 'audio' && form.audio)">
          <label>补充描述（可选）</label>
          <textarea
            v-model="form.text"
            :placeholder="mode === 'audio' ? '可补充描述录音背景信息...' : '可补充描述图片内容或背景信息...'"
            rows="2"
          ></textarea>
        </div>

        <!-- 用户身份 -->
        <div class="input-group">
          <label>您的身份</label>
          <div class="identity-selector">
            <button
              v-for="t in userTypes"
              :key="t.value"
              :class="{ active: form.userType === t.value }"
              @click="form.userType = t.value"
            >
              <span class="id-emoji">{{ t.emoji }}</span>
              <span class="id-label">{{ t.label }}</span>
            </button>
          </div>
        </div>

        <!-- 检测按钮 -->
        <button class="detect-btn" @click="detect" :disabled="loading || !canDetect">
          <span v-if="loading" class="loading-spinner"></span>
          <span v-else>🔍</span>
          {{ loading ? 'AI 分析中...' : '开始智能检测' }}
        </button>
      </div>

      <!-- 检测结果 -->
      <div v-if="result" class="result-card">
        <!-- 结果头部 -->
        <div class="result-header" :class="riskClass">
          <div class="risk-badge" :class="riskClass">
            {{ result.risk_analysis?.level || '未知' }}
          </div>
          <div class="risk-score">
            <svg class="score-ring" viewBox="0 0 120 120">
              <circle cx="60" cy="60" r="52" fill="none" stroke="rgba(255,255,255,0.1)" stroke-width="8"/>
              <circle cx="60" cy="60" r="52" fill="none" :stroke="riskColor" stroke-width="8"
                stroke-linecap="round" :stroke-dasharray="circumference" :stroke-dashoffset="scoreOffset"
                transform="rotate(-90 60 60)" class="score-ring-progress"/>
            </svg>
            <span class="score-text">{{ Math.round((result.risk_analysis?.score || 0) * 100) }}<small>%</small></span>
          </div>
        </div>

        <!-- 摘要 -->
        <div class="result-summary" :class="riskClass">
          <p>{{ result.summary }}</p>
        </div>

        <!-- 诈骗类型 -->
        <div class="result-section" v-if="result.risk_analysis?.type">
          <h3><span class="section-icon">🏷️</span> 疑似诈骗类型</h3>
          <span class="fraud-type-badge" :class="riskClass">{{ result.risk_analysis.type }}</span>
        </div>

        <!-- 风险指标 -->
        <div class="result-section" v-if="result.key_indicators?.length">
          <h3><span class="section-icon">⚠️</span> 检测到的风险指标</h3>
          <div class="indicator-grid">
            <span v-for="(item, i) in result.key_indicators" :key="i"
                  class="indicator-tag" :style="{ animationDelay: i * 0.05 + 's' }">
              {{ item }}
            </span>
          </div>
        </div>

        <!-- 行为分析 -->
        <div class="result-section" v-if="result.behavior_analysis">
          <h3><span class="section-icon">🔍</span> 行为模式分析</h3>
          <p class="analysis-text">{{ result.behavior_analysis }}</p>
        </div>

        <!-- 心理操控 -->
        <div class="result-section" v-if="result.psychological_tactics">
          <h3><span class="section-icon">🧠</span> 心理操控分析</h3>
          <p class="analysis-text">{{ result.psychological_tactics }}</p>
        </div>

        <!-- OCR 信息 -->
        <div class="result-section" v-if="result.ocr_info">
          <h3><span class="section-icon">📄</span> 图片识别详情</h3>
          <div class="ocr-detail">
            <span class="ocr-tag" v-if="result.ocr_info.is_chat_screenshot">聊天截图</span>
            <span class="ocr-tag" v-if="result.ocr_info.ocr_available">OCR已启用</span>
            <p v-if="result.ocr_info.extracted_text" class="ocr-text">
              {{ result.ocr_info.extracted_text }}
            </p>
          </div>
        </div>

        <!-- 音频信息 -->
        <div class="result-section" v-if="result.audio_info">
          <h3><span class="section-icon">🎵</span> 音频识别详情</h3>
          <div class="audio-detail">
            <div class="audio-meta">
              <span class="ocr-tag">格式: {{ result.audio_info.format?.toUpperCase() }}</span>
              <span class="ocr-tag">时长: {{ result.audio_info.duration?.toFixed(1) }}秒</span>
              <span class="ocr-tag" v-if="result.audio_info.content_source === 'asr'">识别引擎: {{ result.audio_info.recognizer }}</span>
              <span class="ocr-tag" v-if="result.audio_info.content_source === 'user_description'">内容来源: 用户描述</span>
            </div>
            <p v-if="result.audio_info.content_source === 'user_description' && result.audio_info.asr_error" class="ocr-text asr-warning">
              音频转文字失败: {{ result.audio_info.asr_error }}，已使用用户描述进行分析
            </p>
            <p v-if="result.audio_info.extracted_text" class="ocr-text">
              {{ result.audio_info.extracted_text }}
            </p>
          </div>
        </div>

        <!-- 图片反诈特征 -->
        <div class="result-section" v-if="result.ocr_info?.chat_analysis?.fraud_type_hints?.length">
          <h3><span class="section-icon">🎯</span> 图片特征分析</h3>
          <div class="indicator-grid">
            <span v-for="(hint, i) in result.ocr_info.chat_analysis.fraud_type_hints" :key="i"
                  class="indicator-tag fraud-hint">
              {{ hint.type }} ({{ hint.confidence }}置信度)
            </span>
          </div>
        </div>

        <!-- 立即行动 -->
        <div class="result-section actions-section" v-if="result.immediate_actions?.length">
          <h3><span class="section-icon">🚨</span> 立即行动</h3>
          <ul class="action-list">
            <li v-for="(action, i) in result.immediate_actions" :key="i">{{ action }}</li>
          </ul>
        </div>

        <!-- 防范措施 -->
        <div class="result-section" v-if="result.prevention_measures?.length">
          <h3><span class="section-icon">🛡️</span> 防范建议</h3>
          <ul class="measure-list">
            <li v-for="(item, i) in result.prevention_measures" :key="i">{{ item }}</li>
          </ul>
        </div>

        <!-- 被骗指引 -->
        <div class="result-section victim-section" v-if="result.if_victimized">
          <h3><span class="section-icon">😢</span> 如果已经被骗</h3>
          <p class="victim-text">{{ result.if_victimized }}</p>
        </div>

        <button class="reset-btn" @click="reset">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
            <polyline points="1 4 1 10 7 10"/>
            <path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/>
          </svg>
          新的检测
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, computed } from 'vue'
import axios from 'axios'

export default {
  setup() {
    const fileInput = ref(null)
    const audioFileInput = ref(null)
    const imagePreview = ref('')
    const audioPreview = ref('')
    const loading = ref(false)
    const result = ref(null)
    const mode = ref('text')

    const form = reactive({
      text: '',
      image: null,
      audio: null,
      userType: 'general'
    })

    const userTypes = [
      { value: 'general', label: '普通用户', emoji: '👤' },
      { value: 'elderly', label: '老年人', emoji: '👴' },
      { value: 'student', label: '学生', emoji: '🎓' },
      { value: 'finance', label: '财务人员', emoji: '💼' }
    ]

    const canDetect = computed(() => {
      if (mode.value === 'text') return form.text.trim().length > 0
      if (mode.value === 'image') return form.image !== null
      if (mode.value === 'audio') return form.audio !== null
      return false
    })

    const selectFile = () => fileInput.value?.click()

    const onFileChange = (e) => {
      const file = e.target.files[0]
      if (file) setImage(file)
    }

    const onDrop = (e) => {
      const file = e.dataTransfer.files[0]
      if (file && file.type.startsWith('image/')) setImage(file)
    }

    const setImage = (file) => {
      if (file.size > 10 * 1024 * 1024) {
        alert('图片大小不能超过 10MB')
        return
      }
      form.image = file
      const reader = new FileReader()
      reader.onload = (e) => imagePreview.value = e.target.result
      reader.readAsDataURL(file)
    }

    const removeImage = () => { form.image = null; imagePreview.value = '' }

    const selectAudioFile = () => audioFileInput.value?.click()

    const onAudioFileChange = (e) => {
      const file = e.target.files[0]
      if (file) setAudio(file)
    }

    const onAudioDrop = (e) => {
      const file = e.dataTransfer.files[0]
      if (file && (file.type.startsWith('audio/') || /\.(wav|mp3|m4a|aac|ogg|flac|amr)$/i.test(file.name))) {
        setAudio(file)
      }
    }

    const setAudio = (file) => {
      if (file.size > 50 * 1024 * 1024) {
        alert('音频文件大小不能超过 50MB')
        return
      }
      form.audio = file
      audioPreview.value = URL.createObjectURL(file)
    }

    const removeAudio = () => {
      if (audioPreview.value) URL.revokeObjectURL(audioPreview.value)
      form.audio = null
      audioPreview.value = ''
    }

    const formatFileSize = (bytes) => {
      if (!bytes) return ''
      if (bytes < 1024) return bytes + ' B'
      if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
      return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
    }

    const detect = async () => {
      loading.value = true
      try {
        let res
        if (mode.value === 'image' && form.image) {
          const data = new FormData()
          if (form.text) data.append('text', form.text)
          data.append('image', form.image)
          data.append('user_type', form.userType)
          res = await axios.post('/api/v1/detect/image', data, {
            headers: { 'Content-Type': 'multipart/form-data' }
          })
        } else if (mode.value === 'audio' && form.audio) {
          const data = new FormData()
          if (form.text) data.append('text', form.text)
          data.append('audio', form.audio)
          data.append('user_type', form.userType)
          res = await axios.post('/api/v1/detect/audio', data, {
            headers: { 'Content-Type': 'multipart/form-data' }
          })
        } else {
          res = await axios.post('/api/v1/detect', {
            text: form.text,
            user_type: form.userType
          })
        }
        result.value = res.data.data
      } catch (e) {
        alert('检测失败: ' + (e.response?.data?.detail || e.message))
      }
      loading.value = false
    }

    const reset = () => {
      result.value = null
      form.text = ''
      removeImage()
      removeAudio()
    }

    const riskClass = computed(() => {
      const level = result.value?.risk_analysis?.level || ''
      if (level.includes('极高')) return 'critical'
      if (level.includes('高')) return 'high'
      if (level.includes('中')) return 'medium'
      if (level.includes('低')) return 'low'
      return 'safe'
    })

    const riskColor = computed(() => {
      const map = { critical: '#a855f7', high: '#ef4444', medium: '#f59e0b', low: '#22c55e', safe: '#3b82f6' }
      return map[riskClass.value] || '#3b82f6'
    })

    const circumference = 2 * Math.PI * 52
    const scoreOffset = computed(() => {
      const score = result.value?.risk_analysis?.score || 0
      return circumference - (score * circumference)
    })

    return {
      fileInput, audioFileInput, imagePreview, audioPreview, loading, result, mode, form, userTypes, canDetect,
      selectFile, onFileChange, onDrop, removeImage, selectAudioFile, onAudioFileChange, onAudioDrop, removeAudio, formatFileSize,
      detect, reset,
      riskClass, riskColor, circumference, scoreOffset
    }
  }
}
</script>

<style scoped>
/* ===== 基础 ===== */
.detect { min-height: 100vh; background: var(--bg-primary); color: var(--text-primary); }

/* ===== 顶部 ===== */
.header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 16px 24px;
  background: var(--card-bg);
  border-bottom: 1px solid var(--card-border);
  backdrop-filter: blur(20px);
  position: sticky; top: 0; z-index: 10;
}
.header h1 { font-size: 20px; font-weight: 700; background: linear-gradient(135deg, #6366f1, #a855f7); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
.back-link, .chat-link { color: var(--text-secondary); text-decoration: none; font-size: 14px; display: flex; align-items: center; gap: 6px; transition: color 0.3s; }
.back-link:hover, .chat-link:hover { color: var(--accent-light); }

/* ===== 模式切换 ===== */
.mode-selector { display: flex; gap: 10px; justify-content: center; margin: 20px 0; }
.mode-selector button {
  display: flex; align-items: center; gap: 8px;
  padding: 12px 28px; border-radius: 12px; border: 1px solid var(--card-border);
  background: var(--card-bg); color: var(--text-secondary); cursor: pointer;
  font-size: 14px; transition: all 0.3s;
}
.mode-selector button.active {
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(139, 92, 246, 0.15));
  border-color: rgba(99, 102, 241, 0.5); color: var(--accent-light);
}
.mode-selector button:hover:not(.active) { border-color: rgba(255,255,255,0.2); }
.mode-icon { font-size: 18px; }

.container { max-width: 760px; margin: 0 auto; padding: 0 20px 40px; }

/* ===== 输入卡片 ===== */
.input-card {
  background: var(--card-bg); border: 1px solid var(--card-border);
  border-radius: 20px; padding: 28px;
}
.input-group { margin-bottom: 20px; }
.input-group label {
  display: block; font-size: 14px; font-weight: 600;
  color: var(--text-secondary); margin-bottom: 10px;
}
textarea {
  width: 100%; padding: 14px;
  background: var(--bg-secondary); border: 1px solid var(--card-border);
  border-radius: 12px; color: var(--text-primary); font-size: 14px;
  resize: vertical; transition: border 0.3s; outline: none;
  font-family: inherit;
}
textarea:focus { border-color: rgba(99, 102, 241, 0.5); }
textarea::placeholder { color: var(--text-secondary); opacity: 0.5; }

/* ===== 上传区 ===== */
.upload-area {
  border: 2px dashed var(--card-border); border-radius: 16px;
  padding: 40px; text-align: center; cursor: pointer;
  transition: all 0.3s; background: var(--bg-secondary);
}
.upload-area:hover { border-color: rgba(99, 102, 241, 0.5); background: rgba(99, 102, 241, 0.05); }
.upload-icon { color: var(--text-secondary); margin-bottom: 12px; }
.upload-area p { font-size: 15px; color: var(--text-primary); margin-bottom: 6px; }
.upload-area small { color: var(--text-secondary); font-size: 12px; }

.image-preview { position: relative; border-radius: 16px; overflow: hidden; }
.image-preview img { width: 100%; max-height: 300px; object-fit: contain; background: #000; }
.preview-overlay {
  position: absolute; bottom: 0; left: 0; right: 0;
  display: flex; justify-content: space-between; align-items: center;
  padding: 12px 16px; background: linear-gradient(transparent, rgba(0,0,0,0.8));
}
.remove-btn { padding: 6px 14px; background: rgba(239,68,68,0.8); color: white; border: none; border-radius: 8px; cursor: pointer; font-size: 13px; }
.filename { color: rgba(255,255,255,0.8); font-size: 12px; }

/* ===== 音频上传 ===== */
.audio-upload-area { border-color: rgba(34,197,94,0.3); }
.audio-upload-area:hover { border-color: rgba(34,197,94,0.6); background: rgba(34,197,94,0.05); }
.audio-icon { color: #22c55e; }

.audio-preview {
  background: var(--bg-secondary);
  border: 1px solid var(--card-border);
  border-radius: 16px;
  padding: 20px;
}
.audio-player { margin-bottom: 12px; }
.audio-element {
  width: 100%;
  height: 40px;
  border-radius: 8px;
}
.audio-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.audio-filename {
  font-size: 14px;
  color: var(--text-primary);
  font-weight: 500;
}
.audio-size {
  font-size: 12px;
  color: var(--text-secondary);
}
.audio-remove-btn {
  width: 100%;
  padding: 10px;
  background: rgba(239,68,68,0.1);
  border: 1px solid rgba(239,68,68,0.3);
}

.audio-detail .audio-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}
.asr-warning {
  color: #f59e0b !important;
  background: rgba(245, 158, 11, 0.1);
  border-left: 3px solid #f59e0b;
  padding: 8px 12px;
  border-radius: 0 8px 8px 0;
}

/* ===== 身份选择 ===== */
.identity-selector { display: flex; gap: 10px; flex-wrap: wrap; }
.identity-selector button {
  display: flex; align-items: center; gap: 8px;
  padding: 10px 18px; border-radius: 12px; border: 1px solid var(--card-border);
  background: var(--bg-secondary); color: var(--text-secondary);
  cursor: pointer; font-size: 13px; transition: all 0.3s;
}
.identity-selector button.active {
  background: rgba(99, 102, 241, 0.15); border-color: rgba(99, 102, 241, 0.5);
  color: var(--accent-light);
}
.id-emoji { font-size: 16px; }

/* ===== 检测按钮 ===== */
.detect-btn {
  width: 100%; padding: 16px; margin-top: 10px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: white; border: none; border-radius: 14px;
  font-size: 16px; font-weight: 600; cursor: pointer;
  display: flex; align-items: center; justify-content: center; gap: 10px;
  transition: all 0.3s; box-shadow: 0 4px 20px rgba(99,102,241,0.3);
}
.detect-btn:hover:not(:disabled) { transform: translateY(-2px); box-shadow: 0 6px 30px rgba(99,102,241,0.5); }
.detect-btn:disabled { opacity: 0.6; cursor: not-allowed; }

.loading-spinner {
  width: 20px; height: 20px; border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white; border-radius: 50%; animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ===== 结果卡片 ===== */
.result-card {
  background: var(--card-bg); border: 1px solid var(--card-border);
  border-radius: 20px; overflow: hidden;
}

.result-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 30px; position: relative;
}
.result-header.safe { background: linear-gradient(135deg, rgba(34,197,94,0.08), rgba(59,130,246,0.05)); }
.result-header.low { background: linear-gradient(135deg, rgba(34,197,94,0.08), rgba(59,130,246,0.05)); }
.result-header.medium { background: linear-gradient(135deg, rgba(245,158,11,0.08), rgba(239,68,68,0.03)); }
.result-header.high { background: linear-gradient(135deg, rgba(239,68,68,0.08), rgba(220,38,38,0.05)); }
.result-header.critical { background: linear-gradient(135deg, rgba(168,85,247,0.1), rgba(239,68,68,0.08)); }

.risk-badge {
  padding: 10px 28px; border-radius: 50px; font-weight: 700; font-size: 18px;
}
.risk-badge.safe { background: rgba(34,197,94,0.15); color: #22c55e; }
.risk-badge.low { background: rgba(34,197,94,0.1); color: #4ade80; }
.risk-badge.medium { background: rgba(245,158,11,0.15); color: #f59e0b; }
.risk-badge.high { background: rgba(239,68,68,0.15); color: #ef4444; }
.risk-badge.critical {
  background: linear-gradient(135deg, rgba(168,85,247,0.2), rgba(239,68,68,0.2));
  color: #a855f7; animation: pulse-badge 2s infinite;
}
@keyframes pulse-badge {
  0%, 100% { box-shadow: 0 0 0 0 rgba(168, 85, 247, 0.3); }
  50% { box-shadow: 0 0 0 12px rgba(168, 85, 247, 0); }
}

.risk-score { position: relative; width: 80px; height: 80px; display: flex; align-items: center; justify-content: center; }
.risk-score .score-ring { position: absolute; width: 80px; height: 80px; }
.score-ring-progress { transition: stroke-dashoffset 1s ease; }
.score-text { font-size: 20px; font-weight: 800; color: var(--text-primary); position: relative; z-index: 1; }
.score-text small { font-size: 12px; opacity: 0.7; }

.result-summary { padding: 16px 30px; }
.result-summary.critical { background: rgba(168,85,247,0.08); border-left: 4px solid #a855f7; }
.result-summary.high { background: rgba(239,68,68,0.08); border-left: 4px solid #ef4444; }
.result-summary.medium { background: rgba(245,158,11,0.08); border-left: 4px solid #f59e0b; }
.result-summary.low { background: rgba(34,197,94,0.05); border-left: 4px solid #22c55e; }
.result-summary.safe { background: rgba(59,130,246,0.05); border-left: 4px solid #3b82f6; }
.result-summary p { font-size: 15px; line-height: 1.6; color: var(--text-primary); }

.result-section { padding: 20px 30px; border-bottom: 1px solid var(--card-border); }
.result-section:last-child { border-bottom: none; }
.result-section h3 { display: flex; align-items: center; gap: 8px; font-size: 15px; color: var(--text-primary); margin-bottom: 14px; }
.section-icon { font-size: 18px; }

.analysis-text { font-size: 14px; line-height: 1.8; color: var(--text-secondary); }

.fraud-type-badge {
  display: inline-block; padding: 8px 20px; border-radius: 10px; font-weight: 600; font-size: 14px;
}
.fraud-type-badge.critical { background: rgba(168,85,247,0.15); color: #c084fc; }
.fraud-type-badge.high { background: rgba(239,68,68,0.15); color: #f87171; }
.fraud-type-badge.medium { background: rgba(245,158,11,0.15); color: #fbbf24; }
.fraud-type-badge.low { background: rgba(34,197,94,0.1); color: #4ade80; }
.fraud-type-badge.safe { background: rgba(59,130,246,0.1); color: #60a5fa; }

.indicator-grid { display: flex; flex-wrap: wrap; gap: 8px; }
.indicator-tag {
  padding: 6px 14px; border-radius: 20px; font-size: 13px;
  background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.2);
  color: var(--accent-light); animation: fadeInUp 0.3s ease both;
}
.indicator-tag.fraud-hint {
  background: rgba(239,68,68,0.1); border-color: rgba(239,68,68,0.2); color: #f87171;
}

.ocr-detail { display: flex; gap: 8px; flex-wrap: wrap; }
.ocr-tag { padding: 4px 10px; border-radius: 8px; font-size: 12px; background: rgba(99,102,241,0.1); color: var(--accent-light); }
.ocr-text { width: 100%; margin-top: 10px; padding: 12px; background: var(--bg-secondary); border-radius: 10px; font-size: 13px; color: var(--text-secondary); line-height: 1.6; }

/* ===== 行动列表 ===== */
.actions-section { background: rgba(239,68,68,0.05); }
.action-list { list-style: none; padding: 0; }
.action-list li { padding: 10px 16px; margin-bottom: 6px; background: rgba(239,68,68,0.08); border-radius: 10px; font-size: 14px; color: #f87171; font-weight: 500; display: flex; align-items: center; gap: 8px; }

.measure-list { list-style: none; padding: 0; }
.measure-list li { padding: 8px 16px; margin-bottom: 4px; font-size: 14px; color: var(--text-secondary); display: flex; align-items: center; gap: 8px; }
.measure-list li::before { content: '•'; color: var(--accent); font-weight: bold; }

.victim-section { background: rgba(220,38,38,0.05); }
.victim-text { font-size: 15px; font-weight: 600; color: #f87171; line-height: 1.8; }

.reset-btn {
  width: 100%; padding: 16px; display: flex; align-items: center; justify-content: center; gap: 8px;
  background: var(--bg-secondary); border: 1px solid var(--card-border); border-radius: 14px;
  color: var(--text-secondary); cursor: pointer; font-size: 15px; transition: all 0.3s;
}
.reset-btn:hover { border-color: rgba(99,102,241,0.4); color: var(--accent-light); }

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
