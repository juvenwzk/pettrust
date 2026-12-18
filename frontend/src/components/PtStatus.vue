<template>
  <span :class="cls">{{ status }}</span>
</template>

<script>
import { STATUS_CLASS } from '@/data/siteData'

export default {
  name: 'PtStatus',
  props: { status: String },
  computed: {
    cls() {
      return 'pill pill--' + (STATUS_CLASS[this.status] || 'done')
    }
  }
}
</script>