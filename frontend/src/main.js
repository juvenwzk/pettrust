import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'

import './styles/main.css'
import './styles/brutal.css'

import PtHeader from '@/components/PtHeader.vue'
import PtFooter from '@/components/PtFooter.vue'
import PtPageHead from '@/components/PtPageHead.vue'
import PtSvcCard from '@/components/PtSvcCard.vue'
import PtStatus from '@/components/PtStatus.vue'
import PtCount from '@/components/PtCount.vue'
import PtRecordRow from '@/components/PtRecordRow.vue'
import PtQuotePanel from '@/components/PtQuotePanel.vue'

import { useAuthStore } from '@/stores/auth'
import { toast } from '@/utils/toast'
import { bus } from '@/utils/bus'

const app = createApp(App)
const pinia = createPinia()
app.use(pinia)
app.use(router)

app.component('pt-header', PtHeader)
app.component('pt-footer', PtFooter)
app.component('pt-page-head', PtPageHead)
app.component('pt-svc-card', PtSvcCard)
app.component('pt-status', PtStatus)
app.component('pt-count', PtCount)
app.component('pt-record-row', PtRecordRow)
app.component('pt-quote-panel', PtQuotePanel)

/* 滚动入场动画（原生 IntersectionObserver） */
app.directive('reveal', {
  mounted(el) {
    el.classList.add('reveal')
    const show = () => {
      if (el.classList.contains('in')) return
      el.classList.add('in')
      bus.emit('counters-run')
    }
    if (el.getBoundingClientRect().top < window.innerHeight * 0.95) {
      show()
    }
    if (!('IntersectionObserver' in window)) {
      show()
      return
    }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) {
          show()
          io.unobserve(en.target)
        }
      })
    }, { threshold: 0.02, rootMargin: '0px 0px -40px 0px' })
    io.observe(el)
    el.__io = io
  },
  unmounted(el) {
    if (el.__io) {
      el.__io.disconnect()
      el.__io = null
    }
  }
})

/* 401：清空登录态并提示（拦截器已清理 localStorage，这里同步刷新 Pinia） */
window.addEventListener('pt:auth-expired', () => {
  const auth = useAuthStore()
  if (auth.token || auth.user) {
    auth.clearAuth()
    toast('登录状态已失效，请重新登录')
  }
})

app.mount('#app')