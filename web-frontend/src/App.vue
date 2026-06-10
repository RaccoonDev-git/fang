<template>
  <router-view />
</template>

<script>
export default {
  name: 'App'
}
</script>

<style>
/* ===== CSS 变量 - 深色科技主题 ===== */
:root {
  --bg-primary: #0a0a1a;
  --bg-secondary: #12122a;
  --card-bg: rgba(18, 18, 42, 0.8);
  --card-border: rgba(255, 255, 255, 0.06);
  --text-primary: #e8e8f0;
  --text-secondary: #8a8aa8;
  --accent: #6366f1;
  --accent-light: #818cf8;
  --accent-dark: #4f46e5;
  --danger: #ef4444;
  --danger-light: #f87171;
  --warning: #f59e0b;
  --success: #22c55e;
  --info: #3b82f6;
}

/* ===== 全局重置 ===== */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  background: var(--bg-primary);
  color: var(--text-primary);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  overflow-x: hidden;
}

/* ===== 滚动条 ===== */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: rgba(99, 102, 241, 0.3);
  border-radius: 10px;
}
::-webkit-scrollbar-thumb:hover {
  background: rgba(99, 102, 241, 0.5);
}

/* ===== 选择文字 ===== */
::selection {
  background: rgba(99, 102, 241, 0.3);
  color: white;
}

/* ===== 链接 ===== */
a {
  color: var(--accent-light);
  text-decoration: none;
  transition: color 0.3s;
}
a:hover {
  color: var(--accent);
}

/* ===== 过渡动画 ===== */
.fade-enter-active, .fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}

.slide-enter-active, .slide-leave-active {
  transition: transform 0.3s ease, opacity 0.3s ease;
}
.slide-enter-from {
  transform: translateX(20px);
  opacity: 0;
}
.slide-leave-to {
  transform: translateX(-20px);
  opacity: 0;
}

/* ===== Element Plus 覆盖 ===== */
.el-button--primary {
  background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
  border: none !important;
}
.el-button--primary:hover {
  background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
}

/* ===== 工具类 ===== */
.text-gradient {
  background: linear-gradient(135deg, #6366f1, #a855f7);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.glass {
  background: var(--card-bg);
  backdrop-filter: blur(20px);
  border: 1px solid var(--card-border);
}

/* ===== 减少动画偏好 ===== */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}

/* ===== 移动端适配 ===== */
@media screen and (max-width: 768px) {
  html, body {
    font-size: 14px;
    -webkit-tap-highlight-color: transparent;
  }

  /* 安全区域适配 */
  .safe-area-top {
    padding-top: env(safe-area-inset-top);
  }
  .safe-area-bottom {
    padding-bottom: env(safe-area-inset-bottom);
  }

  /* 禁止缩放 */
  input, textarea {
    font-size: 16px !important;
  }
}

/* ===== iOS 安全区域 ===== */
@supports (padding-top: env(safe-area-inset-top)) {
  .safe-area-top {
    padding-top: env(safe-area-inset-top);
  }
  .safe-area-bottom {
    padding-bottom: env(safe-area-inset-bottom);
  }
}
</style>
