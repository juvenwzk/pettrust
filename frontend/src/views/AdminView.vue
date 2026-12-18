<template>
  <div>
    <pt-page-head title="调度后台"
      sub="调度管理员专属：推进订单状态（已预约 → 已接宠 → 运输中 / 寄养中 → 已送达 → 已完成）、查看全部订单与联系方式、处理客户留言。"
      :crumb="[{ label: '首页', to: '/' }, { label: '调度后台' }]"></pt-page-head>

    <section class="section">
      <div class="container">
        <div class="adm-cards">
          <div class="adm-card" v-for="(c, i) in statsCards" :key="c.label" :class="'adm-card--' + (i % 5)">
            <span>{{ c.label }}</span>
            <b>{{ c.value }}</b>
          </div>
        </div>

        <div class="adm-tabs">
          <button type="button" :class="{ 'is-on': tab === 'orders' }" @click="switchTab('orders')">订单调度</button>
          <button type="button" :class="{ 'is-on': tab === 'messages' }" @click="switchTab('messages')">
            客户留言<em v-if="pendingMessages > 0">{{ pendingMessages }}</em>
          </button>
        </div>

        <!-- 订单调度 -->
        <div v-if="tab === 'orders'">
          <div class="panel">
            <div class="form-grid records-filter">
              <div class="field">
                <label>订单状态</label>
                <select v-model="orderFilter.status" @change="loadOrders(true)">
                  <option value="">全部状态</option>
                  <option v-for="s in statusOptions" :key="s" :value="s">{{ s }}</option>
                </select>
              </div>
              <div class="field">
                <label>服务类型</label>
                <select v-model="orderFilter.service" @change="loadOrders(true)">
                  <option value="">全部服务</option>
                  <option v-for="s in services" :key="s.key" :value="s.key">{{ s.name }}</option>
                </select>
              </div>
              <div class="field">
                <label>关键词</label>
                <input type="search" v-model.trim="orderFilter.keyword" @keyup.enter="loadOrders(true)"
                       placeholder="单号 / 联系人 / 品种 / 城市">
              </div>
              <div class="field">
                <label>&nbsp;</label>
                <button class="btn btn--line btn--block" type="button" @click="resetOrderFilter">重置</button>
              </div>
            </div>
          </div>

          <div class="tbl-wrap" style="margin-top:20px">
            <table class="data">
              <thead>
                <tr>
                  <th><span>订单编号</span></th><th><span>联系人 / 电话</span></th><th><span>宠物</span></th>
                  <th><span>服务类型</span></th><th><span>行程</span></th><th><span>接宠日期</span></th>
                  <th><span>状态</span></th><th><span>费用</span></th><th><span>操作</span></th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="o in orders" :key="o.id">
                  <td><code>{{ o.id }}</code></td>
                  <td><span>{{ o.owner }}<br><small style="color:#666">{{ o.phone }}</small></span></td>
                  <td><span>{{ o.pet }} · {{ o.weight }}kg</span></td>
                  <td><span>{{ o.service }}</span></td>
                  <td><span>{{ o.from }} → {{ o.to }}</span></td>
                  <td><span>{{ o.date }}</span></td>
                  <td><pt-status :status="o.status"></pt-status></td>
                  <td><span>{{ o.priceText || (o.price ? '¥' + o.price : '免费 / 面议') }}</span></td>
                  <td>
                    <div class="row-actions adm-actions">
                      <router-link class="link" :to="'/record/' + o.id">详情</router-link>
                      <button v-for="s in o.nextStatus" :key="s" class="btn btn--primary btn--sm" type="button"
                              :disabled="busy === o.id + s" @click="advance(o, s)">→ {{ s }}</button>
                      <a v-if="o.canDelete" class="link link--danger" href="javascript:;"
                         @click="removeOrder(o)">删除</a>
                    </div>
                  </td>
                </tr>
                <tr v-if="!orderLoading && !orders.length">
                  <td colspan="9" class="empty-cell">没有符合条件的订单</td>
                </tr>
                <tr v-if="orderLoading">
                  <td colspan="9" class="empty-cell">正在加载订单数据…</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="tbl-foot">
            <span>第 {{ orderPage }} / {{ orderPages || 1 }} 页 · 共 {{ orderTotal }} 条</span>
            <div class="row-actions">
              <button class="btn btn--line btn--sm" type="button" :disabled="orderPage <= 1"
                      @click="goOrderPage(orderPage - 1)">上一页</button>
              <button class="btn btn--line btn--sm" type="button" :disabled="orderPage >= orderPages"
                      @click="goOrderPage(orderPage + 1)">下一页</button>
            </div>
          </div>
        </div>

        <!-- 客户留言 -->
        <div v-else>
          <div class="panel">
            <div class="form-grid records-filter">
              <div class="field">
                <label>关键词</label>
                <input type="search" v-model.trim="msgFilter.keyword" @keyup.enter="loadMessages(true)"
                       placeholder="称呼 / 手机号 / 留言内容">
              </div>
              <div class="field">
                <label>&nbsp;</label>
                <button class="btn btn--line btn--block" type="button" @click="resetMsgFilter">重置</button>
              </div>
              <div class="field">
                <label>&nbsp;</label>
                <button class="btn btn--primary btn--block" type="button" @click="loadMessages(true)">搜索</button>
              </div>
            </div>
          </div>

          <div class="tbl-wrap" style="margin-top:20px">
            <table class="data">
              <thead>
                <tr>
                  <th><span>称呼</span></th><th><span>手机号</span></th><th><span>留言内容</span></th>
                  <th><span>状态</span></th><th><span>提交时间</span></th><th><span>操作</span></th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="m in messages" :key="m.id">
                  <td><span>{{ m.name }}</span></td>
                  <td><span>{{ m.phone }}</span></td>
                  <td style="max-width:420px"><span>{{ m.content }}</span></td>
                  <td><span class="pill" :class="m.status === '已处理' ? 'pill--done' : 'pill--booked'">{{ m.status }}</span></td>
                  <td><span>{{ m.created_at }}</span></td>
                  <td>
                    <div class="row-actions">
                      <a class="link" href="javascript:;" @click="toggleMessage(m)">
                        {{ m.status === '已处理' ? '标记未处理' : '标记已处理' }}
                      </a>
                      <a class="link link--danger" href="javascript:;" @click="removeMessage(m)">删除</a>
                    </div>
                  </td>
                </tr>
                <tr v-if="!msgLoading && !messages.length">
                  <td colspan="6" class="empty-cell">暂无留言</td>
                </tr>
                <tr v-if="msgLoading">
                  <td colspan="6" class="empty-cell">正在加载留言…</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="tbl-foot">
            <span>第 {{ msgPage }} / {{ msgPages || 1 }} 页 · 共 {{ msgTotal }} 条</span>
            <div class="row-actions">
              <button class="btn btn--line btn--sm" type="button" :disabled="msgPage <= 1"
                      @click="goMsgPage(msgPage - 1)">上一页</button>
              <button class="btn btn--line btn--sm" type="button" :disabled="msgPage >= msgPages"
                      @click="goMsgPage(msgPage + 1)">下一页</button>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script>
import { SERVICES, STATUS_OPTIONS } from '@/data/siteData'
import { serverOrderToRecord } from '@/utils/format'
import { useAppStore } from '@/stores/app'
import { api } from '@/api'
import { toast } from '@/utils/toast'

export default {
  name: 'AdminView',
  setup() {
    return { appStore: useAppStore() }
  },
  data() {
    return {
      tab: 'orders',
      services: SERVICES,
      statusOptions: STATUS_OPTIONS,
      orderFilter: { status: '', service: '', keyword: '' },
      orderPage: 1,
      orderPageSize: 10,
      orderTotal: 0,
      orderPages: 0,
      orders: [],
      orderLoading: false,
      msgFilter: { keyword: '' },
      msgPage: 1,
      msgPageSize: 8,
      msgTotal: 0,
      msgPages: 0,
      messages: [],
      msgLoading: false,
      busy: ''
    }
  },
  computed: {
    stats() {
      return this.appStore.stats || {}
    },
    pendingMessages() {
      return this.stats.pending_messages || 0
    },
    statsCards() {
      const s = this.stats
      const byStatus = s.by_status || {}
      const active = (byStatus['已接宠'] || 0) + (byStatus['运输中'] || 0) + (byStatus['寄养中'] || 0) + (byStatus['已送达'] || 0)
      return [
        { label: '全部订单', value: s.orders || 0 },
        { label: '服务中订单', value: active },
        { label: '已完成订单', value: byStatus['已完成'] || 0 },
        { label: '待处理留言', value: s.pending_messages || 0 },
        { label: '累计订单金额', value: '¥' + Number(s.total_amount || 0).toLocaleString('zh-CN') }
      ]
    }
  },
  mounted() {
    this.appStore.refreshStats()
    this.loadOrders(true)
    this.loadMessages(true)
  },
  methods: {
    async loadOrders(reset = true) {
      if (reset) this.orderPage = 1
      this.orderLoading = true
      try {
        const res = await api.orders({
          service: this.orderFilter.service,
          status: this.orderFilter.status,
          keyword: this.orderFilter.keyword,
          page: this.orderPage,
          pageSize: this.orderPageSize
        })
        this.orders = (res.items || []).map((o) => serverOrderToRecord(o, SERVICES))
        this.orderTotal = res.total || 0
        this.orderPages = res.pages || 0
        if (this.orderPages > 0 && this.orderPage > this.orderPages) {
          this.orderPage = this.orderPages
          return this.loadOrders(false)
        }
      } catch (e) {
        toast(e.message || '订单加载失败')
      } finally {
        this.orderLoading = false
      }
    },
    resetOrderFilter() {
      this.orderFilter = { status: '', service: '', keyword: '' }
      this.loadOrders(true)
    },
    goOrderPage(p) {
      if (p < 1 || (this.orderPages && p > this.orderPages)) return
      this.orderPage = p
      this.loadOrders(false)
    },
    async advance(order, status) {
      this.busy = order.id + status
      try {
        await api.patchStatus(order.id, status)
        toast('订单 ' + order.id + ' 已推进到「' + status + '」')
        await Promise.all([this.loadOrders(false), this.appStore.refreshStats()])
      } catch (e) {
        toast(e.message || '状态推进失败')
      } finally {
        this.busy = ''
      }
    },
    async removeOrder(order) {
      if (!window.confirm('确定删除订单 ' + order.id + ' 吗？删除后不可恢复。')) return
      try {
        await api.deleteOrder(order.id)
        toast('已删除 ' + order.id)
        await Promise.all([this.loadOrders(false), this.appStore.refreshStats()])
      } catch (e) {
        toast(e.message || '删除失败')
      }
    },
    switchTab(tab) {
      this.tab = tab
      if (tab === 'messages') this.loadMessages(false)
    },
    async loadMessages(reset = true) {
      if (reset) this.msgPage = 1
      this.msgLoading = true
      try {
        const res = await api.adminMessages({
          keyword: this.msgFilter.keyword,
          page: this.msgPage,
          pageSize: this.msgPageSize
        })
        this.messages = res.items || []
        this.msgTotal = res.total || 0
        this.msgPages = res.pages || 0
        if (this.msgPages > 0 && this.msgPage > this.msgPages) {
          this.msgPage = this.msgPages
          return this.loadMessages(false)
        }
      } catch (e) {
        toast(e.message || '留言加载失败')
      } finally {
        this.msgLoading = false
      }
    },
    resetMsgFilter() {
      this.msgFilter = { keyword: '' }
      this.loadMessages(true)
    },
    goMsgPage(p) {
      if (p < 1 || (this.msgPages && p > this.msgPages)) return
      this.msgPage = p
      this.loadMessages(false)
    },
    async toggleMessage(m) {
      const next = m.status === '已处理' ? '未处理' : '已处理'
      try {
        const updated = await api.updateMessageStatus(m.id, next)
        m.status = updated.status
        toast('留言已标记为「' + next + '」')
        this.appStore.refreshStats()
      } catch (e) {
        toast(e.message || '操作失败')
      }
    },
    async removeMessage(m) {
      if (!window.confirm('确定删除这条来自「' + m.name + '」的留言吗？')) return
      try {
        await api.deleteMessage(m.id)
        toast('留言已删除')
        await Promise.all([this.loadMessages(false), this.appStore.refreshStats()])
      } catch (e) {
        toast(e.message || '删除失败')
      }
    }
  }
}
</script>

<style scoped>
.adm-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 14px;
  margin-bottom: 22px;
}
.adm-card {
  border: 3px solid #111;
  border-radius: 10px;
  background: #fff;
  box-shadow: 5px 6px 0 #111;
  padding: 14px 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.adm-card--0 { background: #ffd84d; }
.adm-card--1 { background: #8ad7f5; }
.adm-card--2 { background: #7ee2a8; }
.adm-card--3 { background: #ffb3d1; }
.adm-card span {
  font-size: 13px;
  color: #333;
}
.adm-card b {
  font-size: 26px;
  font-family: 'Readex Pro', 'Noto Sans SC', sans-serif;
}
.adm-tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 18px;
  flex-wrap: wrap;
}
.adm-tabs button {
  border: 3px solid #111;
  background: #fff;
  border-radius: 999px;
  padding: 8px 18px;
  font-weight: 700;
  cursor: pointer;
  box-shadow: 3px 4px 0 #111;
  font-size: 14px;
}
.adm-tabs button.is-on {
  background: #7ee2a8;
}
.adm-tabs em {
  font-style: normal;
  background: #111;
  color: #fff;
  border-radius: 999px;
  padding: 1px 7px;
  margin-left: 5px;
  font-size: 12px;
}
.adm-actions {
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
</style>