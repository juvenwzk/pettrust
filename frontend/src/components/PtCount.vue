<template>
  <span>{{ decimal ? val.toFixed(decimal) : Math.round(val).toLocaleString('zh-CN') }}</span>
</template>

<script>
import { bus } from '@/utils/bus'

export default {
  name: 'PtCount',
  props: {
    to: { type: Number, default: 0 },
    decimal: { type: Number, default: 0 }
  },
  data() {
    return { val: 0, done: false }
  },
  mounted() {
    bus.on('counters-run', this.run)
    // 首屏可见时指令会广播 counters-run；这里再兜底一次，避免挂载顺序导致不触发
    this.fallbackTimer = setTimeout(() => this.run(), 600)
  },
  beforeUnmount() {
    bus.off('counters-run', this.run)
    if (this.fallbackTimer) clearTimeout(this.fallbackTimer)
  },
  methods: {
    run() {
      if (this.done) return
      this.done = true
      const target = this.to
      const start = performance.now()
      const step = (now) => {
        const p = Math.min(1, (now - start) / 1400)
        const eased = 1 - Math.pow(1 - p, 3)
        this.val = target * eased
        if (p < 1) requestAnimationFrame(step)
      }
      requestAnimationFrame(step)
    }
  }
}
</script>