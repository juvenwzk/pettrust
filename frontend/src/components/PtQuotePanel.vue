<template>
  <div>
    <div v-if="loading" class="calc-empty">正在向服务端询价…</div>
    <div v-else-if="!result" class="calc-empty">选择服务并填写信息后，这里会显示费用明细。</div>
    <div v-else>
      <div class="result-head">
        <span>预估费用<span v-if="days > 1">（{{ days }} 天）</span></span>
        <span class="total" v-if="total > 0"><small>¥</small>{{ total.toLocaleString('zh-CN') }}</span>
        <span class="total" v-else style="font-size:26px">面议 / 免费</span>
      </div>
      <ul class="result-rows">
        <li v-for="(row, i) in result.rows" :key="i">
          <span>{{ row.label }}</span><b>{{ row.value }}</b>
        </li>
      </ul>
      <p class="result-note">{{ result.note }}</p>
      <p class="result-note" v-if="result.source" style="color:rgba(126,226,168,.8)">{{ result.source }}</p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'PtQuotePanel',
  props: {
    result: Object,
    loading: Boolean,
    days: { type: Number, default: 0 }
  },
  computed: {
    total() {
      if (!this.result) return 0
      return Number(this.result.total) || 0
    }
  }
}
</script>