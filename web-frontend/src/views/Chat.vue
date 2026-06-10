<template>
  <div class="chat">
    <div class="header">
      <router-link to="/" class="back-link">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
          <polyline points="15 18 9 12 15 6"/>
        </svg>
      </router-link>
      <div class="header-center">
        <div class="ai-avatar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
            <rect x="2" y="2" width="20" height="20" rx="5"/>
            <path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/>
            <line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/>
          </svg>
        </div>
        <div class="header-info">
          <span class="ai-name">AI 反诈助手</span>
          <span class="ai-status">在线 · 实时响应</span>
        </div>
      </div>
      <router-link to="/detect" class="detect-link">风险检测 →</router-link>
    </div>

    <div class="messages" ref="msgRef">
      <!-- 欢迎信息 -->
      <div class="welcome" v-if="messages.length === 0">
        <div class="welcome-avatar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="40" height="40">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
          </svg>
        </div>
        <h2>您好，我是您的反诈助手</h2>
        <p>基于大语言模型和向量知识库，为您提供专业的反诈咨询</p>
        <div class="quick-topics">
          <span>我可以帮您：</span>
          <div class="topic-chips">
            <button v-for="q in quickQuestions" :key="q" @click="sendQuick(q)" class="topic-chip">
              {{ q }}
            </button>
          </div>
        </div>
        <p class="hint-text">💡 如需风险分析，请使用「风险检测」功能</p>
      </div>

      <!-- 消息列表 -->
      <div v-for="(msg, i) in messages" :key="i" :class="['message', msg.role]" :style="{ animationDelay: '0.05s' }">
        <div class="msg-avatar">
          <span v-if="msg.role === 'user'">👤</span>
          <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
            <rect x="2" y="2" width="20" height="20" rx="5"/>
            <path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/>
            <line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/>
          </svg>
        </div>
        <div class="msg-content">
          <div class="bubble" v-html="formatMessage(msg.content)"></div>
          <span class="msg-time">{{ msg.time }}</span>
        </div>
      </div>

      <!-- 打字动画 -->
      <div v-if="sending" class="message assistant typing">
        <div class="msg-avatar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
            <rect x="2" y="2" width="20" height="20" rx="5"/>
            <path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/>
          </svg>
        </div>
        <div class="msg-content">
          <div class="bubble typing-bubble">
            <span class="typing-dot"></span>
            <span class="typing-dot"></span>
            <span class="typing-dot"></span>
          </div>
        </div>
      </div>
    </div>

    <div class="input-area">
      <div class="input-wrapper">
        <input
          v-model="input"
          @keyup.enter="send"
          :placeholder="placeholder"
          :disabled="sending"
        >
        <button @click="send" :disabled="!input.trim() || sending" class="send-btn">
          <svg v-if="!sending" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
            <line x1="22" y1="2" x2="11" y2="13"/>
            <polygon points="22 2 15 22 11 13 2 9 22 2"/>
          </svg>
          <span v-else class="mini-spinner"></span>
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, nextTick } from 'vue'
import axios from 'axios'

export default {
  setup() {
    const messages = ref([])
    const input = ref('')
    const sending = ref(false)
    const msgRef = ref(null)

    const placeholder = '输入您的问题，例如：什么是杀猪盘？'

    const quickQuestions = [
      '什么是杀猪盘？', '刷单返利怎么识破？',
      '冒充客服的套路', '被骗了怎么办？',
      '冒充公检法诈骗', '虚假贷款的特征'
    ]

    const scroll = () => {
      nextTick(() => {
        if (msgRef.value) {
          msgRef.value.scrollTop = msgRef.value.scrollHeight
        }
      })
    }

    const formatMessage = (text) => {
      return text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/\n/g, '<br>')
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    }

    const getTime = () => {
      const d = new Date()
      return d.getHours().toString().padStart(2, '0') + ':' + d.getMinutes().toString().padStart(2, '0')
    }

    const send = async () => {
      const text = input.value.trim()
      if (!text || sending.value) return

      messages.value.push({ role: 'user', content: text, time: getTime() })
      input.value = ''
      sending.value = true
      scroll()

      try {
        const res = await axios.post('/api/v1/chat', { message: text })
        messages.value.push({
          role: 'assistant',
          content: res.data.data.response,
          time: getTime()
        })
      } catch (e) {
        messages.value.push({
          role: 'assistant',
          content: '抱歉，服务暂时不可用。您可以：\n1. 使用「风险检测」功能分析可疑内容\n2. 拨打反诈专线 96110 咨询',
          time: getTime()
        })
      }

      sending.value = false
      scroll()
    }

    const sendQuick = (q) => {
      input.value = q
      send()
    }

    return {
      messages, input, sending, msgRef, placeholder, quickQuestions,
      send, sendQuick, formatMessage
    }
  }
}
</script>

<style scoped>
/* ===== 布局 ===== */
.chat { height: 100vh; display: flex; flex-direction: column; background: var(--bg-primary); color: var(--text-primary); }

/* ===== 顶部 ===== */
.header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 12px 20px;
  background: var(--card-bg);
  border-bottom: 1px solid var(--card-border);
  backdrop-filter: blur(20px);
  flex-shrink: 0;
}
.back-link, .detect-link {
  color: var(--text-secondary); text-decoration: none; font-size: 13px;
  transition: color 0.3s; display: flex; align-items: center; gap: 4px;
}
.back-link:hover, .detect-link:hover { color: var(--accent-light); }

.header-center { display: flex; align-items: center; gap: 10px; }
.ai-avatar {
  width: 36px; height: 36px; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, rgba(99,102,241,0.2), rgba(139,92,246,0.2));
  border-radius: 10px; color: var(--accent-light);
}
.header-info { display: flex; flex-direction: column; }
.ai-name { font-size: 15px; font-weight: 700; color: var(--text-primary); }
.ai-status { font-size: 11px; color: #22c55e; }

/* ===== 消息区 ===== */
.messages {
  flex: 1; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; gap: 16px;
  scroll-behavior: smooth;
}
.messages::-webkit-scrollbar { width: 5px; }
.messages::-webkit-scrollbar-track { background: transparent; }
.messages::-webkit-scrollbar-thumb { background: var(--card-border); border-radius: 10px; }

/* ===== 欢迎 ===== */
.welcome {
  text-align: center; padding: 40px 20px; margin: auto;
  max-width: 440px;
}
.welcome-avatar {
  width: 72px; height: 72px; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(139,92,246,0.15));
  border-radius: 24px; margin: 0 auto 20px; color: var(--accent-light);
}
.welcome h2 { font-size: 22px; margin-bottom: 8px; color: var(--text-primary); }
.welcome p { font-size: 14px; color: var(--text-secondary); margin-bottom: 20px; }
.quick-topics { text-align: left; }
.quick-topics > span { font-size: 13px; color: var(--text-secondary); display: block; margin-bottom: 10px; }
.topic-chips { display: flex; flex-wrap: wrap; gap: 8px; }
.topic-chip {
  padding: 8px 16px; background: var(--bg-secondary); border: 1px solid var(--card-border);
  border-radius: 20px; color: var(--text-secondary); cursor: pointer; font-size: 13px;
  transition: all 0.3s; font-family: inherit;
}
.topic-chip:hover { border-color: rgba(99,102,241,0.4); color: var(--accent-light); background: rgba(99,102,241,0.05); }
.hint-text { margin-top: 24px; font-size: 12px; color: var(--text-secondary); opacity: 0.6; }

/* ===== 消息气泡 ===== */
.message { display: flex; gap: 10px; animation: messageIn 0.3s ease both; max-width: 80%; }
.message.user { flex-direction: row-reverse; align-self: flex-end; }
.message.assistant { align-self: flex-start; }
@keyframes messageIn {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

.msg-avatar {
  width: 36px; height: 36px; border-radius: 12px; display: flex; align-items: center; justify-content: center;
  font-size: 18px; flex-shrink: 0;
  background: var(--bg-secondary); border: 1px solid var(--card-border);
}
.message.assistant .msg-avatar {
  background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(139,92,246,0.15));
  border-color: rgba(99,102,241,0.3); color: var(--accent-light);
}

.msg-content { display: flex; flex-direction: column; gap: 4px; }
.bubble {
  padding: 12px 16px; border-radius: 16px; font-size: 14px; line-height: 1.7;
  word-break: break-word;
}
.message.assistant .bubble {
  background: var(--card-bg); border: 1px solid var(--card-border);
  border-top-left-radius: 4px; color: var(--text-primary);
}
.message.user .bubble {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  border-top-right-radius: 4px; color: white;
}

.msg-time { font-size: 10px; color: var(--text-secondary); opacity: 0.5; padding: 0 4px; }
.message.user .msg-time { text-align: right; }

/* 打字动画 */
.typing-bubble {
  display: flex; align-items: center; gap: 5px; padding: 14px 18px !important;
}
.typing-dot {
  width: 7px; height: 7px; border-radius: 50%;
  background: var(--text-secondary); animation: typingBounce 1.4s infinite ease-in-out;
}
.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes typingBounce {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.3; }
  30% { transform: translateY(-8px); opacity: 1; }
}

/* ===== 输入区 ===== */
.input-area {
  padding: 12px 20px 16px; background: var(--card-bg);
  border-top: 1px solid var(--card-border); flex-shrink: 0;
}
.input-wrapper {
  display: flex; align-items: center; gap: 10px;
  background: var(--bg-secondary); border: 1px solid var(--card-border);
  border-radius: 16px; padding: 4px; transition: border 0.3s;
}
.input-wrapper:focus-within { border-color: rgba(99,102,241,0.5); }

.input-wrapper input {
  flex: 1; padding: 10px 14px; border: none; background: transparent;
  color: var(--text-primary); font-size: 14px; outline: none; font-family: inherit;
}
.input-wrapper input::placeholder { color: var(--text-secondary); opacity: 0.5; }

.send-btn {
  width: 40px; height: 40px; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #6366f1, #8b5cf6); border: none;
  border-radius: 12px; color: white; cursor: pointer; transition: all 0.3s;
  flex-shrink: 0;
}
.send-btn:hover:not(:disabled) { transform: scale(1.05); box-shadow: 0 4px 15px rgba(99,102,241,0.4); }
.send-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.mini-spinner {
  width: 16px; height: 16px; border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white; border-radius: 50%; animation: spin 0.6s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

@media (max-width: 768px) {
  .message { max-width: 90%; }
}
</style>
