import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import axios from 'axios'
import App from './App.vue'
import router from './router'

// Configure axios
const isMobileApp = window.location.protocol === 'capacitor:' || window.location.protocol === 'http://localhost'
axios.defaults.baseURL = 'http://192.168.137.1:8000'
axios.defaults.timeout = 60000
axios.interceptors.response.use(
  res => res,
  err => {
    if (err.response?.status === 500) {
      console.error('Server error:', err.response.data)
    }
    return Promise.reject(err)
  }
)

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(ElementPlus)
app.mount('#app')
