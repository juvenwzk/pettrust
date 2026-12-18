<template>
  <div>
    <pt-page-head title="托付详情"
      :sub="rec ? (rec.service + ' · ' + rec.from + ' → ' + rec.to) : '正在读取订单…'"
      :crumb="[{ label: '首页', to: '/' }, { label: '托付记录', to: '/records' }, { label: '详情' }]"></pt-page-head>

    <section class="section">
      <div class="container" style="max-width:900px">
        <div class="panel" v-if="loading"><p class="hint">正在读取订单信息…</p></div>

        <div class="panel" v-else-if="err">
          <h2 style="margin-bottom:10px">没有找到这条订单</h2>
          <p class="hint">{{ err }}</p>
          <div class="form-actions" style="margin-top:18px">
            <router-link class="btn btn--primary" to="/records">返回记录列表</router-link>
          </div>
        </div>

        <template v-else-if="rec">
          <div class="panel">
            <div class="detail-head">
              <div>
                <span class="order-no">{{ rec.id }}</span>
                <h2 style="margin:14px 0 6px">{{ rec.pet }} · {{ rec.weight }}kg</h2>
                <p class="hint">{{ rec.service }}　{{ rec.date }} 接宠</p>
              </div>
              <pt-status :status="rec.status"></pt-status>
            </div>

            <p class="hint" style="margin-top:10px;color:#b03a2e" v-if="rec.status === '已取消'">
              该订单已取消，后续流程终止。
            </p>

            <dl class="detail-dl">
              <div><dt>宠物品种</dt><dd>{{ rec.petType ? rec.petType + ' · ' : '' }}{{ rec.pet }}</dd></div>
              <div><dt>体重</dt><dd>{{ rec.weight }} kg</dd></div>
              <div><dt>服务类型</dt><dd>{{ rec.service }}</dd></div>
              <div><dt>行程</dt><dd>{{ rec.from }} → {{ rec.to }}</dd></div>
              <div><dt>接宠日期</dt><dd>{{ rec.date }}</dd></div>
              <div><dt>当前状态</dt><dd>{{ rec.status }}</dd></div>
              <div><dt>费用合计</dt><dd>{{ priceText }}</dd></div>
              <div><dt>责任人</dt><dd>{{ rec.status === '已完成' ? '已归档' : (rec.status === '已取消' ? '订单已关闭' : '调度 07 号') }}</dd></div>
              <div v-if="rec.owner"><dt>联系人</dt><dd>{{ rec.owner }}　{{ rec.phone }}</dd></div>
              <div v-if="rec.vaccine"><dt>疫苗情况</dt><dd>{{ rec.vaccine }}</dd></div>
              <div v-if="rec.note" class="col-2"><dt>补充说明</dt><dd>{{ rec.note }}</dd></div>
            </dl>
          </div>

          <div class="panel" style="margin-top:22px">
            <h3 style="margin-bottom:18px">服务进度</h3>
            <ul class="timeline">
              <li v-for="(t, i) in timeline" :key="i" :class="t.cls">
                <b>{{ t.label }}</b>
                <span>{{ t.note }}</span>
              </li>
            </ul>
          </div>

          <div class="panel" style="margin-top:22px" v-if="rec.logs && rec.logs.length">
            <h3 style="margin-bottom:14px">流转记录</h3>
            <ul class="log-list">
              <li v-for="l in rec.logs" :key="l.id">
                <time>{{ l.created_at }}</time>
                <b>{{ l.action }}</b>
                <span v-if="l.to_status">
                  {{ l.from_status ? '「' + l.from_status + '」→' : '状态：' }}「{{ l.to_status }}」
                </span>
                <span class="log-op">{{ l.operator }}<template v-if="l.note"> · {{ l.note }}</template></span>
              </li>
            </ul>
          </div>

          <div class="detail-actions">
            <router-link class="btn btn--line" to="/records">返回列表</router-link>
            <template v-if="isAdmin">
              <button class="btn btn--primary" v-for="s in nextStatuses" :key="s" type="button"
                      :disabled="busy" @click="advance(s)">推进到「{{ s }}」</button>
            </template>
            <button class="btn btn--line" v-if="rec.canCancel" type="button" :disabled="busy" @click="cancel">
              取消预约
            </button>
            <button class="btn btn--danger" v-if="rec.canDelete" type="button" :disabled="busy" @click="remove">
              删除这条订单
            </button>
          </div>
          <p class="hint" style="margin-top:12px" v-if="!isAdmin">
            订单状态由调度管理员在后台推进。普通用户登录后可取消「已预约」的订单，或删除自己名下且未在服务中的订单。
          </p>
        </template>
      </div>
    </section>
  </div>
</template>

<script>
import { TIMELINE, SERVICES } from '@/data/siteData'
import { money, serverOrderToRecord, timelineIndex } from '@/utils/format'
import { useAuthStore } from '@/stores/auth'
import { useAppStore } from '@/stores/app'
import { api } from '@/api'
import { toast } from '@/utils/toast'

export default {
  name: 'RecordView',
  setup() {
    return { auth: useAuthStore(), appStore: useAppStore() }
  },
  data() {
    return { rec: null, loading: true, err: '', busy: false }
  },
  computed: {
    user() {
      return this.auth.user
    },
    isAdmin() {
      return this.auth.isAdmin
    },
    priceText() {
      if (!this.rec) return '—'
      if (!this.rec.price) return '免费 / 面议'
      return money(this.rec.price)
    },
    timeline() {
      if (!this.rec) return []
      const now = timelineIndex(this.rec.status)
      return TIMELINE.map((t, i) => ({
        label: t.title,
        note: t.note,
        cls: now < 0 ? '' : (i < now ? 'is-done' : (i === now ? 'is-done is-now' : ''))
      }))
    },
    nextStatuses() {
      return (this.rec && this.rec.nextStatus) || []
    }
  },
  mounted() {
    this.load()
  },
  watch: {
    '$route.params.id'() {
      this.load()
    }
  },
  methods: {
    async load() {
      const id = this.$route.params.id
      this.loading = true
      this.err = ''
      try {
        const o = await api.order(id)
        this.rec = serverOrderToRecord(o, SERVICES)
      } catch (e) {
        this.rec = null
        this.err = e.message || '接口未返回该订单。'
      } finally {
        this.loading = false
      }
    },
    async advance(target) {
      if (!this.isAdmin) {
        toast('仅调度管理员可以推进订单状态')
        return
      }
      this.busy = true
      try {
        const o = await api.patchStatus(this.rec.id, target)
        this.rec = serverOrderToRecord(o, SERVICES)
        toast('状态已更新为「' + this.rec.status + '」')
      } catch (e) {
        toast(e.message || '状态更新失败')
      } finally {
        this.busy = false
      }
    },
    async cancel() {
      if (!window.confirm('确定取消订单 ' + this.rec.id + ' 吗？取消后不可恢复。')) return
      this.busy = true
      try {
        const o = await api.cancelOrder(this.rec.id)
        this.rec = serverOrderToRecord(o, SERVICES)
        toast('订单已取消')
        this.appStore.refreshStats()
      } catch (e) {
        toast(e.message || '取消失败')
      } finally {
        this.busy = false
      }
    },
    async remove() {
      if (!window.confirm('确定删除订单 ' + this.rec.id + ' 吗？删除后不可恢复。')) return
      this.busy = true
      try {
        await api.deleteOrder(this.rec.id)
        toast('已删除 ' + this.rec.id)
        this.appStore.refreshStats()
        this.$router.push('/records')
      } catch (e) {
        toast(e.message || '删除失败')
      } finally {
        this.busy = false
      }
    }
  }
}
</script>

<style scoped>
.log-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 10px;
}
.log-list li {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: baseline;
  padding: 10px 12px;
  border: 2px solid #111;
  border-radius: 6px;
  background: #fffdf6;
  font-size: 14px;
}
.log-list time {
  font-family: 'Readex Pro', monospace;
  font-size: 12px;
  color: #666;
}
.log-op {
  color: #666;
}
</style>