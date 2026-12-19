import { defineStore } from 'pinia'
import { api } from '@/api'
import { serverOrderToRecord } from '@/utils/format'

export const useAppStore = defineStore('app', {
  state: () => ({
    records: [],
    apiOk: false,
    apiText: '接口：检测中…',
    stats: { orders: 0, messages: 0, by_status: {}, by_service: {} }
  }),
  actions: {
    async bootstrap() {
      try {
        await api.health()
        this.apiOk = true
        this.apiText = '接口已连接 · Spring Boot 2.7 + JDK 8 + MySQL 运行中'
        const res = await api.bootstrap(8)
        const rows = res.orders || []
        this.records = rows.map((o) => serverOrderToRecord(o))
        if (res.stats) this.stats = { ...this.stats, ...res.stats }
        return true
      } catch (e) {
        this.apiOk = false
        this.apiText = '未连接后端 · 请确认 Spring Boot 服务已启动'
        return false
      }
    },
    async refreshStats() {
      try {
        const s = await api.stats()
        this.stats = { ...this.stats, ...s }
        return s
      } catch (e) {
        return null
      }
    }
  }
})