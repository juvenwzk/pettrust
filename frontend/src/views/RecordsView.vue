<template>
  <div>
    <pt-page-head title="托付记录"
      sub="按服务、状态与关键词检索订单（服务端分页）。登录后可只看自己的订单、取消未接宠的预约；订单手机号对非本人自动脱敏。"
      :crumb="[{ label: '首页', to: '/' }, { label: '托付记录' }]"></pt-page-head>

    <section class="section">
      <div class="container">
        <div class="panel">
          <div class="form-grid records-filter">
            <div class="field">
              <label>服务类型</label>
              <select v-model="filter.service">
                <option value="">全部服务</option>
                <option v-for="s in services" :key="s.key" :value="s.key">{{ s.name }}</option>
              </select>
            </div>
            <div class="field">
              <label>订单状态</label>
              <select v-model="filter.status">
                <option value="">全部状态</option>
                <option v-for="s in statusOptions" :key="s" :value="s">{{ s }}</option>
              </select>
            </div>
            <div class="field">
              <label>关键词</label>
              <input type="search" v-model.trim="filter.keyword" placeholder="单号 / 品种 / 联系人 / 城市">
            </div>
            <div class="field">
              <label>&nbsp;</label>
              <button class="btn btn--line btn--block" type="button" @click="reset">清空条件</button>
            </div>
          </div>
          <label class="check-line" style="margin-top:14px" v-if="user">
            <input type="checkbox" v-model="filter.mine">
            <span>只看我的订单（{{ user.nickname || user.username }}）</span>
          </label>
          <div class="chips">
            <span class="chip">全部 {{ counts.all }}</span>
            <span class="chip">在途 / 服务中 {{ counts.way }}</span>
            <span class="chip">寄养单 {{ counts.foster }}</span>
            <span class="chip">已完成 {{ counts.done }}</span>
            <span class="chip chip--muted">筛选结果 {{ total }}</span>
          </div>
        </div>

        <div class="tbl-wrap" style="margin-top:22px">
          <table class="data">
            <thead>
              <tr>
                <th><span>订单编号</span></th><th><span>宠物</span></th><th><span>服务类型</span></th>
                <th><span>行程</span></th><th><span>日期</span></th><th><span>状态</span></th><th><span>操作</span></th>
              </tr>
            </thead>
            <tbody>
              <pt-record-row v-for="r in list" :key="r.id" :rec="r"
                             :deletable="canDeleteRow(r)" @delete="askDelete"></pt-record-row>
              <tr v-if="!loading && !list.length">
                <td colspan="7" class="empty-cell">
                  <template v-if="filter.service">「{{ serviceName }}」暂时没有符合条件的订单。</template>
                  <template v-else>没有符合条件的记录。</template>
                  试试清空筛选条件，或先去 <router-link class="link" to="/order">下一单</router-link>。
                </td>
              </tr>
              <tr v-if="loading">
                <td colspan="7" class="empty-cell">正在加载订单数据…</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="tbl-foot">
          <span>{{ appStore.apiOk ? '数据来源：Spring Boot /api/orders（MySQL 实时查询）' : '未连接后端服务' }} · 第 {{ page }} / {{ pages || 1 }} 页 · 共 {{ total }} 条</span>
          <div class="row-actions">
            <button class="btn btn--line btn--sm" type="button" :disabled="page <= 1" @click="goPage(page - 1)">上一页</button>
            <button class="btn btn--line btn--sm" type="button" :disabled="page >= pages" @click="goPage(page + 1)">下一页</button>
            <button class="link" type="button" @click="refresh">刷新数据</button>
            <router-link class="btn btn--primary btn--sm" to="/order">新增预约</router-link>
          </div>
        </div>

        <p class="hint" style="margin-top:14px" v-if="!user">
          未登录时只能查看公开列表（手机号已脱敏），「只看我的订单」与删除功能需要 <router-link class="link" to="/login">登录</router-link> 后使用。
        </p>
      </div>
    </section>
  </div>
</template>

<script>
import { SERVICES, STATUS_OPTIONS } from '@/data/siteData'
import { serverOrderToRecord } from '@/utils/format'
import { useAuthStore } from '@/stores/auth'
import { useAppStore } from '@/stores/app'
import { api } from '@/api'
import { toast } from '@/utils/toast'

export default {
  name: 'RecordsView',
  setup() {
    return { auth: useAuthStore(), appStore: useAppStore() }
  },
  data() {
    return {
      services: SERVICES,
      statusOptions: STATUS_OPTIONS,
      filter: { service: '', keyword: '', status: '', mine: false },
      list: [],
      total: 0,
      page: 1,
      pageSize: 10,
      pages: 0,
      loading: false,
      deleting: ''
    }
  },
  computed: {
    user() {
      return this.auth.user
    },
    isAdmin() {
      return this.auth.isAdmin
    },
    counts() {
      const s = this.appStore.stats || {}
      const byStatus = s.by_status || {}
      const byService = s.by_service || {}
      return {
        all: s.orders || 0,
        way: (byStatus['已接宠'] || 0) + (byStatus['运输中'] || 0) + (byStatus['寄养中'] || 0),
        foster: byService.foster || 0,
        done: byStatus['已完成'] || 0
      }
    },
    serviceName() {
      const hit = SERVICES.find((s) => s.key === this.filter.service)
      return hit ? hit.name : '所选服务'
    }
  },
  watch: {
    'filter.service'() { this.search(true) },
    'filter.status'() { this.search(true) },
    'filter.mine'() { this.search(true) },
    'filter.keyword'() {
      clearTimeout(this.kwTimer)
      this.kwTimer = setTimeout(() => this.search(true), 350)
    }
  },
  mounted() {
    this.appStore.refreshStats()
    this.search()
  },
  beforeUnmount() {
    clearTimeout(this.kwTimer)
  },
  methods: {
    canDeleteRow(r) {
      const login = this.user
      return !!login && (r.mine || this.isAdmin) && r.canDelete
    },
    async search(resetPage = true) {
      if (resetPage) this.page = 1
      this.loading = true
      try {
        const params = {
          service: this.filter.service,
          status: this.filter.status,
          keyword: this.filter.keyword,
          page: this.page,
          pageSize: this.pageSize
        }
        if (this.filter.mine) params.mine = true
        const res = await api.orders(params)
        this.list = (res.items || []).map((o) => serverOrderToRecord(o, SERVICES))
        this.total = res.total || 0
        this.pages = res.pages || 0
        if (this.pages > 0 && this.page > this.pages) {
          this.page = this.pages
          return this.search(false)
        }
      } catch (e) {
        toast(e.message || '订单加载失败')
      } finally {
        this.loading = false
      }
    },
    async refresh() {
      await Promise.all([this.search(false), this.appStore.refreshStats()])
      toast('已刷新订单数据')
    },
    goPage(p) {
      if (p < 1 || (this.pages && p > this.pages)) return
      this.page = p
      this.search(false)
    },
    reset() {
      this.filter = { service: '', keyword: '', status: '', mine: false }
      this.search(true)
      toast('已清空筛选条件')
    },
    askDelete(rec) {
      if (!this.user) {
        toast('请先登录后再删除订单')
        this.$router.push({ path: '/login', query: { redirect: '/records' } })
        return
      }
      if (!window.confirm('确定删除订单 ' + rec.id + ' 吗？删除后不可恢复。')) return
      this.deleting = rec.id
      api.deleteOrder(rec.id).then(() => {
        toast('已删除 ' + rec.id)
        this.search(false)
        this.appStore.refreshStats()
      }).catch((e) => {
        toast(e.message || '删除失败')
      }).finally(() => {
        this.deleting = ''
      })
    }
  }
}
</script>