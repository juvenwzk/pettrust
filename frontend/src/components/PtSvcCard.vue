<template>
  <router-link class="svc-card" :to="'/services/' + svc.key">
    <span class="svc-ico" v-html="icon"></span>
    <div class="svc-body">
      <h3>{{ svc.name }}</h3>
      <p>{{ svc.short }}</p>
      <span class="svc-more">了解详情</span>
    </div>
  </router-link>
</template>

<script>
import { ICONS } from '@/data/siteData'

export default {
  name: 'PtSvcCard',
  props: { svc: { type: Object, required: true } },
  computed: {
    icon() {
      return ICONS[this.svc.icon] || ''
    }
  }
}
</script>