<template>
  <div>
    <pt-page-head title="价格查询"
      sub="选择服务与城市，页面会即时给出费用明细。以下为参考价，实际以客服核实宠物状况后的报价为准。"
      :crumb="[{ label: '首页', to: '/' }, { label: '价格查询' }]"></pt-page-head>

    <section class="section">
      <div class="container calc-grid">
        <div class="panel">
          <div class="form-grid">
            <div class="field col-2">
              <label>服务类型</label>
              <select v-model="form.service" @change="recompute">
                <option value="ride">宠物专车托运</option>
                <option value="foster">家庭式寄养</option>
                <option value="feed">上门喂养</option>
                <option value="escort">门到门接送</option>
                <option value="health">宠物健康档案</option>
                <option value="trust">托付保障</option>
              </select>
            </div>
            <div class="field" v-show="show.cityFrom">
              <label>出发 / 所在城市</label>
              <select v-model="form.from" @change="recompute">
                <option v-for="c in cities" :key="c" :value="c">{{ c }}</option>
              </select>
            </div>
            <div class="field" v-show="show.cityTo">
              <label>目的城市</label>
              <select v-model="form.to" @change="recompute">
                <option v-for="c in cities" :key="c" :value="c">{{ c }}</option>
              </select>
            </div>
            <div class="field" v-show="show.weight">
              <label>宠物体重</label>
              <select v-model.number="form.weight" @change="recompute">
                <option v-for="(w, i) in weights" :key="i" :value="i">{{ w }}</option>
              </select>
            </div>
            <div class="field" v-show="show.urgent">
              <label>时效要求</label>
              <select v-model="form.urgent" @change="recompute">
                <option :value="false">标准（次日内发车）</option>
                <option :value="true">加急（当日发车）</option>
              </select>
            </div>
            <div class="field" v-show="show.tier">
              <label>寄养标准</label>
              <select v-model.number="form.tier" @change="recompute">
                <option :value="78">标准家庭 78 元/天</option>
                <option :value="108">优选家庭 108 元/天</option>
                <option :value="158">豪华独栋 158 元/天</option>
              </select>
            </div>
            <div class="field" v-show="show.days">
              <label>寄养天数</label>
              <input type="number" min="1" max="90" v-model.number="form.days" @change="recompute">
            </div>
            <div class="field" v-show="show.times">
              <label>上门次数</label>
              <input type="number" min="1" max="60" v-model.number="form.times" @change="recompute">
            </div>
            <div class="field" v-show="show.petType">
              <label>宠物类型</label>
              <select v-model="form.petType" @change="recompute">
                <option value="dog">犬</option>
                <option value="cat">猫（寄养价 85 折）</option>
                <option value="other">其他</option>
              </select>
            </div>
          </div>
          <div class="form-actions">
            <button class="btn btn--primary" @click="onCalc">计算参考价</button>
            <button class="btn btn--line" type="button" @click="goOrder">直接预约</button>
          </div>
          <p class="hint" style="margin-top:16px">说明：里程按城市间公路里程估算，多宠物同行第二只起按 70% 计价；夜间 22:00-06:00 接宠加收 80 元。</p>
          <p class="hint" style="margin-top:8px" v-if="!user">
            当前未登录：点击「计算参考价」或「直接预约」会先跳转登录页，登录后自动回到本页。
          </p>
        </div>

        <div class="panel panel--dark">
          <p class="calc-empty" v-if="!user">登录后可查看费用明细与参考总价。</p>
          <pt-quote-panel v-else :result="result" :loading="loading" :days="daysForHead"></pt-quote-panel>
        </div>
      </div>
    </section>
  </div>
</template>

<script>
import { CITY_LIST, WEIGHT_LABEL } from '@/data/siteData'
import { useAuthStore } from '@/stores/auth'
import { api } from '@/api'
import { toast } from '@/utils/toast'

export default {
  name: 'PriceView',
  setup() {
    return { auth: useAuthStore() }
  },
  data() {
    return {
      cities: CITY_LIST,
      weights: WEIGHT_LABEL,
      form: {
        service: 'ride', from: '广州', to: '上海', weight: 0,
        urgent: false, tier: 108, days: 5, times: 6, petType: 'dog'
      },
      result: null,
      loading: false
    }
  },
  computed: {
    user() {
      return this.auth.user
    },
    show() {
      const s = this.form.service
      return {
        cityFrom: ['ride', 'foster', 'feed', 'escort'].includes(s),
        cityTo: ['ride', 'escort'].includes(s),
        weight: ['ride', 'escort'].includes(s),
        urgent: ['ride', 'escort'].includes(s),
        tier: s === 'foster',
        days: s === 'foster',
        times: s === 'feed',
        petType: ['foster', 'feed'].includes(s)
      }
    },
    daysForHead() {
      return this.form.service === 'foster' ? this.form.days : 0
    }
  },
  mounted() {
    const q = this.$route.query
    if (q.service) this.form.service = q.service
    if (q.from) this.form.from = q.from
    if (q.to) this.form.to = q.to
    if (q.weight !== undefined) this.form.weight = Number(q.weight) || 0
    if (this.user) this.compute()
  },
  methods: {
    requireLogin(action) {
      if (this.auth.user) return true
      toast('请先登录后再' + action)
      this.$router.push({ path: '/login', query: { redirect: this.$route.fullPath } })
      return false
    },
    onCalc() {
      if (!this.requireLogin('计算参考价')) return
      this.compute()
    },
    goOrder() {
      if (!this.requireLogin('预约下单')) return
      this.$router.push('/order')
    },
    recompute() {
      if (this.user) this.compute()
    },
    payload() {
      return {
        service: this.form.service,
        from_city: this.form.from,
        to_city: this.form.to,
        weight_index: this.form.weight,
        urgent: !!this.form.urgent,
        tier: String(this.form.tier),
        days: Math.max(1, Math.min(90, Number(this.form.days) || 1)),
        times: Math.max(1, Math.min(60, Number(this.form.times) || 1)),
        pet_type: this.form.petType
      }
    },
    async compute() {
      if (!this.auth.user) return
      this.loading = true
      try {
        const q = await api.quote(this.payload())
        q.source = '数据来源：Spring Boot 后端 /api/quote'
        this.result = q
      } catch (e) {
        toast(e.message || '报价查询失败')
      } finally {
        this.loading = false
      }
    }
  }
}
</script>