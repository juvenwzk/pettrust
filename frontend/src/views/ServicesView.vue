<template>
  <div>
    <pt-page-head title="服务项目"
      sub="六项服务可以单独下单，也可以组合成一个完整的托付方案。价格按服务与距离计算，明细在下单前全部列出。"
      :crumb="[{ label: '首页', to: '/' }, { label: '服务项目' }]"></pt-page-head>

    <section class="section">
      <div class="container">
        <article class="svc-block" v-for="s in services" :key="s.key" :id="'svc-' + s.key"
                 :class="{ 'is-highlight': anchor === s.key }">
          <span class="svc-ico" v-html="icons[s.icon]"></span>
          <div>
            <h2>{{ s.name }}<em>{{ s.price }}</em></h2>
            <p>{{ s.desc }}</p>
            <ul class="svc-list">
              <li v-for="(p, i) in s.points" :key="i">{{ p }}</li>
            </ul>
          </div>
        </article>
      </div>
      <div class="container">
        <div class="tbl-foot">
          <span>需要组合方案或跨城多段行程，可直接联系客服人工排线。</span>
          <router-link class="btn btn--primary btn--sm" to="/order">在线预约</router-link>
        </div>
      </div>
    </section>
  </div>
</template>

<script>
import { SERVICES, ICONS } from '@/data/siteData'

export default {
  name: 'ServicesView',
  data() {
    return { services: SERVICES }
  },
  computed: {
    icons() {
      return ICONS
    },
    anchor() {
      return (this.$route.params.key || '').toLowerCase()
    }
  },
  mounted() {
    this.scrollToAnchor()
  },
  watch: {
    '$route.params.key'() {
      this.scrollToAnchor()
    }
  },
  methods: {
    scrollToAnchor() {
      if (!this.anchor) return
      const el = document.getElementById('svc-' + this.anchor)
      if (el) {
        this.$nextTick(() => {
          setTimeout(() => el.scrollIntoView({ behavior: 'smooth', block: 'start' }), 80)
        })
      }
    }
  }
}
</script>