<template>
  <div class="home">
    <!-- 动态背景粒子 -->
    <div class="bg-particles">
      <div v-for="n in 20" :key="n" class="particle" :style="particleStyle(n)"></div>
    </div>

    <!-- 网格背景 -->
    <div class="grid-bg"></div>

    <!-- 主内容 -->
    <div class="hero">
      <div class="hero-badge">
        <span class="badge-dot"></span>
        AI-Powered Anti-Fraud System
      </div>
      <h1 class="hero-title">
        <span class="gradient-text">AI 反诈智能体</span>
      </h1>
      <p class="hero-subtitle">
        基于深度语义分析的多模态诈骗检测系统<br>
        实时识别 26+ 种诈骗类型，准确率 96%+，24/7 全天守护
      </p>
      <div class="actions">
        <router-link to="/detect" class="btn-detect">
          <span class="btn-icon">🔍</span>
          <span class="btn-text">
            <strong>风险检测</strong>
            <small>分析可疑内容</small>
          </span>
        </router-link>
        <router-link to="/chat" class="btn-chat">
          <span class="btn-icon">💬</span>
          <span class="btn-text">
            <strong>智能问答</strong>
            <small>咨询反诈知识</small>
          </span>
        </router-link>
      </div>
    </div>

    <!-- 实时数据面板 -->
    <div class="stats-bar">
      <div class="stat-item">
        <div class="stat-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
          </svg>
        </div>
        <div class="stat-info">
          <span class="stat-value">11+</span>
          <span class="stat-label">诈骗类型覆盖</span>
        </div>
      </div>
      <div class="stat-item">
        <div class="stat-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <path d="M12 6v6l4 2"/>
          </svg>
        </div>
        <div class="stat-info">
          <span class="stat-value">95%</span>
          <span class="stat-label">识别准确率</span>
        </div>
      </div>
      <div class="stat-item">
        <div class="stat-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>
            <circle cx="9" cy="7" r="4"/>
            <path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>
          </svg>
        </div>
        <div class="stat-info">
          <span class="stat-value">24/7</span>
          <span class="stat-label">全天候守护</span>
        </div>
      </div>
      <div class="stat-item">
        <div class="stat-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
          </svg>
        </div>
        <div class="stat-info">
          <span class="stat-value">&lt;2s</span>
          <span class="stat-label">平均响应时间</span>
        </div>
      </div>
    </div>

    <!-- 功能卡片 -->
    <div class="features-section">
      <h2 class="section-title">
        <span class="title-line"></span>
        核心能力
        <span class="title-line"></span>
      </h2>
      <div class="features">
        <div class="feature-card">
          <div class="card-glow"></div>
          <div class="card-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
              <circle cx="8.5" cy="8.5" r="1.5"/>
              <polyline points="21 15 16 10 5 21"/>
            </svg>
          </div>
          <h3>截图智能识别</h3>
          <p>上传聊天截图、短信截图，AI 自动提取文字并分析是否存在诈骗风险</p>
          <div class="card-tags">
            <span>OCR识别</span><span>图片分析</span>
          </div>
        </div>
        <div class="feature-card">
          <div class="card-glow"></div>
          <div class="card-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <polyline points="4 7 4 4 20 4 20 7"/>
              <line x1="9" y1="20" x2="15" y2="20"/>
              <line x1="12" y1="4" x2="12" y2="20"/>
            </svg>
          </div>
          <h3>深度语义检测</h3>
          <p>基于大语言模型和向量数据库，从语义层面精准识别各类诈骗话术和套路</p>
          <div class="card-tags">
            <span>LLM分析</span><span>向量匹配</span>
          </div>
        </div>
        <div class="feature-card">
          <div class="card-glow"></div>
          <div class="card-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
            </svg>
          </div>
          <h3>智能反诈问答</h3>
          <p>咨询各类反诈知识，获取专业的防范建议、识别技巧和应对策略</p>
          <div class="card-tags">
            <span>知识问答</span><span>实时咨询</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 诈骗类型标签云 -->
    <div class="fraud-section">
      <h2 class="section-title">
        <span class="title-line"></span>
        覆盖诈骗类型
        <span class="title-line"></span>
      </h2>
      <div class="fraud-grid">
        <div class="fraud-tag" v-for="(fraud, i) in fraudTypes" :key="i"
             :style="{ animationDelay: i * 0.1 + 's' }">
          <span class="fraud-emoji">{{ fraud.emoji }}</span>
          <span class="fraud-name">{{ fraud.name }}</span>
          <span class="fraud-desc">{{ fraud.desc }}</span>
        </div>
      </div>
    </div>

    <!-- 紧急联系 -->
    <div class="emergency-section">
      <div class="emergency-card">
        <div class="emergency-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
            <line x1="12" y1="9" x2="12" y2="13"/>
            <line x1="12" y1="17" x2="12.01" y2="17"/>
          </svg>
        </div>
        <div class="emergency-info">
          <h3>遇到诈骗？立即行动</h3>
          <p>请立即拨打 <strong>110</strong> 报警或反诈专线 <strong>96110</strong></p>
        </div>
      </div>
    </div>

    <!-- 底部信息 -->
    <footer class="footer">
      <p>多模态反诈智能体系统 v3.0 · AI-Powered · Real-time Protection</p>
      <p class="footer-note">本系统仅供辅助参考，最终判断请结合实际情况并咨询相关部门</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: 'Home',
  data() {
    return {
      fraudTypes: [
        { emoji: '🔪', name: '杀猪盘', desc: '感情投资诈骗' },
        { emoji: '💰', name: '虚假贷款', desc: '先收费后消失' },
        { emoji: '👔', name: '冒充领导', desc: '假冒上级要求' },
        { emoji: '📞', name: '冒充客服', desc: '退款理赔陷阱' },
        { emoji: '📱', name: '刷单返利', desc: '垫付资金被骗' },
        { emoji: '🎁', name: '虚假中奖', desc: '领奖先交费' },
        { emoji: '⚖️', name: '冒充公检法', desc: '安全账户诈骗' },
        { emoji: '🎮', name: '游戏交易', desc: '装备账号诈骗' },
        { emoji: '🔗', name: '钓鱼链接', desc: '虚假网站盗号' },
        { emoji: '👤', name: '冒充熟人', desc: '借钱急用骗局' },
        { emoji: '📸', name: '裸聊敲诈', desc: '视频勒索威胁' },
        { emoji: '💼', name: '虚假招聘', desc: '收费入职陷阱' },
        { emoji: '🤖', name: 'AI换脸诈骗', desc: 'AI伪造视频骗钱' },
        { emoji: '👴', name: '养老诈骗', desc: '养老投资保健品' },
        { emoji: '🪙', name: '虚拟货币诈骗', desc: '空气币假平台' },
        { emoji: '📊', name: '征信修复', desc: '征信洗白骗局' },
        { emoji: '🎓', name: '注销校园贷', desc: '影响征信诈骗' },
        { emoji: '✈️', name: '机票退改签', desc: '航班取消理赔' },
        { emoji: '💊', name: '保健品诈骗', desc: '虚假疗效推销' },
        { emoji: '📦', name: '快递理赔', desc: '包裹丢失赔偿' },
        { emoji: '🚗', name: 'ETC诈骗', desc: 'ETC认证钓鱼' },
        { emoji: '🏥', name: '医保社保诈骗', desc: '停用异常骗局' },
        { emoji: '🎖️', name: '冒充军警采购', desc: '消防武警采购' },
        { emoji: '⭐', name: '积分兑换', desc: '积分清零钓鱼' },
        { emoji: '📚', name: '培训退费', desc: '先充值后退款' },
      ]
    }
  },
  methods: {
    particleStyle(n) {
      const size = 2 + Math.random() * 4
      return {
        '--x': Math.random() * 100 + '%',
        '--y': Math.random() * 100 + '%',
        '--size': size + 'px',
        '--duration': 3 + Math.random() * 7 + 's',
        '--delay': Math.random() * 5 + 's',
        '--opacity': 0.1 + Math.random() * 0.3
      }
    }
  }
}
</script>

<style scoped>
/* ===== 基础布局 ===== */
.home {
  min-height: 100vh;
  background: var(--bg-primary);
  color: var(--text-primary);
  position: relative;
  overflow: hidden;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* ===== 动态粒子背景 ===== */
.bg-particles {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
}
.particle {
  position: absolute;
  left: var(--x);
  top: var(--y);
  width: var(--size);
  height: var(--size);
  background: var(--accent);
  border-radius: 50%;
  opacity: var(--opacity);
  animation: float var(--duration) var(--delay) infinite ease-in-out;
}
@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); opacity: var(--opacity); }
  25% { transform: translate(30px, -20px) scale(1.5); opacity: calc(var(--opacity) * 1.5); }
  50% { transform: translate(-20px, -40px) scale(1); opacity: var(--opacity); }
  75% { transform: translate(-30px, -10px) scale(0.8); opacity: calc(var(--opacity) * 0.8); }
}

/* ===== 网格背景 ===== */
.grid-bg {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  background-image:
    linear-gradient(rgba(99, 102, 241, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(99, 102, 241, 0.03) 1px, transparent 1px);
  background-size: 60px 60px;
  mask-image: radial-gradient(ellipse at center, black 30%, transparent 70%);
}

/* ===== Hero 区域 ===== */
.hero {
  position: relative;
  z-index: 1;
  text-align: center;
  padding: 80px 20px 40px;
}
.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 20px;
  background: rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.3);
  border-radius: 50px;
  font-size: 13px;
  color: var(--accent-light);
  margin-bottom: 30px;
  backdrop-filter: blur(10px);
}
.badge-dot {
  width: 8px;
  height: 8px;
  background: #22c55e;
  border-radius: 50%;
  animation: pulse-dot 2s infinite;
}
@keyframes pulse-dot {
  0%, 100% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.4); }
  50% { box-shadow: 0 0 0 8px rgba(34, 197, 94, 0); }
}

.hero-title {
  font-size: 56px;
  font-weight: 800;
  margin-bottom: 20px;
  letter-spacing: -2px;
  line-height: 1.2;
}
.gradient-text {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 25%, #a855f7 50%, #6366f1 75%);
  background-size: 200% 200%;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: gradient-shift 4s ease infinite;
}
@keyframes gradient-shift {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}

.hero-subtitle {
  font-size: 18px;
  color: var(--text-secondary);
  line-height: 1.8;
  margin-bottom: 40px;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
}

.actions {
  display: flex;
  gap: 16px;
  justify-content: center;
  flex-wrap: wrap;
}

.btn-detect, .btn-chat {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 32px;
  border-radius: 16px;
  text-decoration: none;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
}
.btn-detect {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: white;
  box-shadow: 0 4px 25px rgba(99, 102, 241, 0.4);
}
.btn-detect:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 35px rgba(99, 102, 241, 0.6);
}
.btn-chat {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.15);
  color: var(--text-primary);
  backdrop-filter: blur(10px);
}
.btn-chat:hover {
  border-color: rgba(99, 102, 241, 0.5);
  background: rgba(99, 102, 241, 0.1);
  transform: translateY(-3px);
}

.btn-icon { font-size: 28px; }
.btn-text { display: flex; flex-direction: column; align-items: flex-start; }
.btn-text strong { font-size: 18px; }
.btn-text small { font-size: 12px; opacity: 0.8; }

/* ===== 数据面板 ===== */
.stats-bar {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  max-width: 900px;
  margin: 20px auto 60px;
  padding: 0 20px;
}
.stat-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 20px;
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  border-radius: 16px;
  transition: all 0.3s;
}
.stat-item:hover {
  border-color: rgba(99, 102, 241, 0.4);
  transform: translateY(-2px);
}
.stat-icon {
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(99, 102, 241, 0.1);
  border-radius: 12px;
  color: var(--accent-light);
  flex-shrink: 0;
}
.stat-icon svg { width: 22px; height: 22px; }
.stat-info { display: flex; flex-direction: column; }
.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
}
.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 4px;
}

/* ===== 功能卡片 ===== */
.features-section, .fraud-section {
  position: relative;
  z-index: 1;
  padding: 0 20px 60px;
}
.section-title {
  text-align: center;
  font-size: 28px;
  margin-bottom: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20px;
  color: var(--text-primary);
}
.title-line {
  display: block;
  width: 60px;
  height: 2px;
  background: linear-gradient(90deg, transparent, var(--accent), transparent);
}

.features {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
  max-width: 1000px;
  margin: 0 auto;
}

.feature-card {
  position: relative;
  padding: 32px 24px;
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  border-radius: 20px;
  text-align: center;
  transition: all 0.3s;
  overflow: hidden;
}
.feature-card:hover {
  border-color: rgba(99, 102, 241, 0.4);
  transform: translateY(-4px);
}
.card-glow {
  position: absolute;
  top: -50%;
  left: 50%;
  width: 150px;
  height: 150px;
  background: radial-gradient(circle, rgba(99, 102, 241, 0.15), transparent 70%);
  transform: translate(-50%, 0);
  transition: all 0.5s;
}
.feature-card:hover .card-glow {
  top: -20%;
  width: 200px;
  height: 200px;
}

.card-icon {
  width: 64px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(139, 92, 246, 0.15));
  border-radius: 18px;
  margin: 0 auto 20px;
  position: relative;
  z-index: 1;
}
.card-icon svg {
  width: 30px;
  height: 30px;
  color: var(--accent-light);
}

.feature-card h3 {
  font-size: 20px;
  margin-bottom: 12px;
  color: var(--text-primary);
  position: relative;
  z-index: 1;
}
.feature-card p {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.7;
  margin-bottom: 16px;
  position: relative;
  z-index: 1;
}
.card-tags {
  display: flex;
  gap: 8px;
  justify-content: center;
  flex-wrap: wrap;
  position: relative;
  z-index: 1;
}
.card-tags span {
  padding: 4px 12px;
  background: rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.2);
  border-radius: 20px;
  font-size: 12px;
  color: var(--accent-light);
}

/* ===== 诈骗类型网格 ===== */
.fraud-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 12px;
  max-width: 1000px;
  margin: 0 auto;
}

.fraud-tag {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 16px 12px;
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  border-radius: 14px;
  transition: all 0.3s;
  animation: fadeInUp 0.5s ease both;
}
.fraud-tag:hover {
  border-color: rgba(239, 68, 68, 0.4);
  background: rgba(239, 68, 68, 0.05);
  transform: translateY(-2px);
}
.fraud-emoji { font-size: 28px; }
.fraud-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}
.fraud-desc {
  font-size: 11px;
  color: var(--text-secondary);
}
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ===== 紧急联系 ===== */
.emergency-section {
  position: relative;
  z-index: 1;
  padding: 0 20px 60px;
}
.emergency-card {
  max-width: 600px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 24px;
  background: linear-gradient(135deg, rgba(239, 68, 68, 0.1), rgba(220, 38, 38, 0.05));
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 16px;
}
.emergency-icon {
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(239, 68, 68, 0.15);
  border-radius: 12px;
  color: #ef4444;
  flex-shrink: 0;
}
.emergency-icon svg { width: 24px; height: 24px; }
.emergency-info h3 {
  font-size: 16px;
  color: var(--text-primary);
  margin-bottom: 6px;
}
.emergency-info p {
  font-size: 14px;
  color: var(--text-secondary);
}
.emergency-info strong {
  color: #ef4444;
  font-size: 16px;
}

/* ===== 底部 ===== */
.footer {
  position: relative;
  z-index: 1;
  text-align: center;
  padding: 40px 20px;
  border-top: 1px solid var(--card-border);
}
.footer p {
  color: var(--text-secondary);
  font-size: 13px;
}
.footer-note {
  margin-top: 4px;
  opacity: 0.6;
  font-size: 11px;
}

@media (max-width: 768px) {
  .hero-title { font-size: 36px; }
  .stats-bar { grid-template-columns: repeat(2, 1fr); }
  .features { grid-template-columns: 1fr; }
  .fraud-grid { grid-template-columns: repeat(2, 1fr); }
}
</style>
