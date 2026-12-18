<template>
  <div>
    <pt-page-head title="在线预约"
      sub="填写后提交，两小时内客服会电话核实宠物状况与行程。提交结果会生成 PT 单号并可随时在「托付记录」查看。"
      :crumb="[{ label: '首页', to: '/' }, { label: '在线预约' }]"></pt-page-head>

    <section class="section">
      <div class="container" style="max-width:900px">
        <form class="panel" v-if="!submitted" novalidate @submit.prevent="submit">
          <div class="form-grid">
            <div class="field" :class="{ 'is-err': errors.name }">
              <label>联系人</label>
              <input type="text" v-model.trim="form.name" placeholder="请填写真实姓名" autocomplete="name">
              <span class="err-msg">请填写至少 2 个字的联系人姓名</span>
            </div>
            <div class="field" :class="{ 'is-err': errors.phone }">
              <label>手机号</label>
              <input type="tel" inputmode="numeric" maxlength="11" v-model.trim="form.phone"
                     placeholder="11 位手机号" autocomplete="tel">
              <span class="err-msg">请填写有效的 11 位手机号</span>
            </div>
            <div class="field">
              <label>服务类型</label>
              <select v-model="form.service">
                <option v-for="s in services" :key="s.key" :value="s.key">{{ s.name }}</option>
              </select>
            </div>
            <div class="field">
              <label>宠物类型</label>
              <select v-model="form.petType">
                <option value="犬">犬</option><option value="猫">猫</option><option value="其他">其他</option>
              </select>
            </div>
            <div class="field" :class="{ 'is-err': errors.breed }">
              <label>品种</label>
              <input type="text" v-model.trim="form.breed" placeholder="例如：金毛 / 英短">
              <span class="err-msg">请填写宠物品种</span>
            </div>
            <div class="field" :class="{ 'is-err': errors.weight }">
              <label>体重（公斤）</label>
              <input type="number" min="0.5" max="90" step="0.5" v-model="form.weight" placeholder="例如：12">
              <span class="err-msg">请填写 0.5 - 90 之间的体重</span>
            </div>
            <div class="field">
              <label>出发 / 所在城市</label>
              <select v-model="form.from"><option v-for="c in cities" :key="c" :value="c">{{ c }}</option></select>
            </div>
            <div class="field">
              <label>目的城市 / 寄养城市</label>
              <select v-model="form.to"><option v-for="c in cities" :key="c" :value="c">{{ c }}</option></select>
            </div>
            <div class="field" :class="{ 'is-err': errors.date }">
              <label>接宠日期</label>
              <input type="date" v-model="form.date">
              <span class="err-msg">请选择今天或之后的日期</span>
            </div>
            <div class="field">
              <label>疫苗情况</label>
              <select v-model="form.vaccine">
                <option>已完成全部疫苗</option><option>部分完成</option><option>未接种 / 不确定</option>
              </select>
            </div>
            <div class="field col-2">
              <label>补充说明（性格、忌口、既往病史等）</label>
              <textarea v-model.trim="form.note" placeholder="例如：怕生，需要单独房间；对鸡肉过敏；每天需要遛两次。"></textarea>
            </div>
          </div>
          <div class="form-actions">
            <button class="btn btn--primary" type="submit" :disabled="loading">
              {{ loading ? '提交中…' : '提交预约' }}
            </button>
            <button class="btn btn--line" type="button" @click="reset">重置</button>
            <span class="hint">
              <template v-if="user">已按账号「{{ user.nickname || user.username }}」填入联系人信息，提交后可在记录里取消或删除。</template>
              <template v-else>未登录：点击「提交预约」会先跳转登录，登录后自动回到本页并保留已填内容。</template>
            </span>
          </div>
        </form>

        <div class="success" v-else>
          <span class="success-ico">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 13 4.5 4.5L19 7" /></svg>
          </span>
          <h2>预约已提交</h2>
          <p>调度中心会在 2 小时内致电 {{ maskPhone(created.phone) }} 与您核实信息。</p>
          <span class="order-no">{{ created.id }}</span>
          <ul class="sum-list">
            <li><span>联系人</span><b>{{ created.owner }}</b></li>
            <li><span>服务类型</span><b>{{ created.service }}</b></li>
            <li><span>宠物</span><b>{{ created.petType || form.petType }} · {{ created.pet }} · {{ created.weight }}kg</b></li>
            <li><span>行程</span><b>{{ created.from }} → {{ created.to }}</b></li>
            <li><span>接宠日期</span><b>{{ created.date }}</b></li>
            <li><span>疫苗情况</span><b>{{ form.vaccine }}</b></li>
            <li><span>补充说明</span><b>{{ form.note || '无' }}</b></li>
            <li><span>预估价</span><b>{{ created.priceText || (created.price ? '¥' + created.price : '免费 / 面议') }}</b></li>
          </ul>
          <div class="form-actions">
            <router-link class="btn btn--primary" :to="'/record/' + created.id">查看托付记录</router-link>
            <button class="btn btn--line" type="button" @click="again">再下一单</button>
          </div>
        </div>

        <p class="hint" style="margin-top:18px" v-if="!apiOk">
          提示：当前未连接后端服务，提交预约前请确认已运行 一键启动.bat 并启动 MySQL。
        </p>
      </div>
    </section>
  </div>
</template>

<script>
import { SERVICES, CITY_LIST } from '@/data/siteData'
import { valid, todayStr, maskPhone, serverOrderToRecord } from '@/utils/format'
import { useAuthStore } from '@/stores/auth'
import { useAppStore } from '@/stores/app'
import { api } from '@/api'
import { toast } from '@/utils/toast'

export default {
  name: 'OrderView',
  setup() {
    return { auth: useAuthStore(), appStore: useAppStore() }
  },
  data() {
    return {
      services: SERVICES.slice(0, 5),
      cities: CITY_LIST,
      form: {
        name: '', phone: '', service: 'ride', petType: '犬', breed: '', weight: '',
        from: '广州', to: '长沙', date: todayStr(), vaccine: '已完成全部疫苗', note: ''
      },
      errors: {},
      submitted: false,
      created: null,
      loading: false
    }
  },
  computed: {
    user() {
      return this.auth.user
    },
    apiOk() {
      return this.appStore.apiOk
    }
  },
  mounted() {
    if (this.user) {
      this.form.name = this.user.nickname || this.user.username || ''
      this.form.phone = this.user.phone || ''
      try {
        const draft = sessionStorage.getItem('pt_order_draft')
        if (draft) {
          Object.assign(this.form, JSON.parse(draft))
          sessionStorage.removeItem('pt_order_draft')
          toast('已恢复登录前填写的预约信息')
        }
      } catch (e) {
        /* 隐私模式等场景忽略 */
      }
    }
  },
  methods: {
    maskPhone,
    validate() {
      this.errors = {
        name: !valid.name(this.form.name),
        phone: !valid.phone(this.form.phone),
        breed: !valid.breed(this.form.breed),
        weight: !valid.weight(this.form.weight),
        date: !valid.date(this.form.date)
      }
      return !Object.values(this.errors).some(Boolean)
    },
    reset() {
      this.form = {
        name: this.user ? (this.user.nickname || this.user.username || '') : '',
        phone: this.user ? (this.user.phone || '') : '',
        service: 'ride', petType: '犬', breed: '', weight: '',
        from: '广州', to: '长沙', date: todayStr(), vaccine: '已完成全部疫苗', note: ''
      }
      this.errors = {}
    },
    again() {
      this.submitted = false
      this.created = null
      this.reset()
      window.scrollTo({ top: 0, behavior: 'smooth' })
    },
    async submit() {
      if (!this.auth.user) {
        try {
          sessionStorage.setItem('pt_order_draft', JSON.stringify(this.form))
        } catch (e) { /* ignore */ }
        toast('请先登录后再提交预约')
        this.$router.push({ path: '/login', query: { redirect: '/order' } })
        return
      }
      if (!this.validate()) {
        toast('请检查标红的必填项')
        return
      }
      const payload = {
        owner: this.form.name,
        phone: this.form.phone,
        service: this.form.service,
        pet_type: this.form.petType,
        breed: this.form.breed,
        weight: Number(this.form.weight),
        from_city: this.form.from,
        to_city: this.form.to,
        date: this.form.date,
        vaccine: this.form.vaccine,
        note: this.form.note
      }
      this.loading = true
      try {
        const res = await api.createOrder(payload)
        const record = serverOrderToRecord(res, SERVICES)
        this.created = record
        this.submitted = true
        this.appStore.records.unshift(record)
        this.appStore.refreshStats()
        toast('预约已提交，单号 ' + record.id)
        this.$nextTick(() => window.scrollTo({ top: 0, behavior: 'smooth' }))
      } catch (e) {
        toast(e.message || '提交失败，请稍后再试')
      } finally {
        this.loading = false
      }
    }
  }
}
</script>