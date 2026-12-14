<script setup>
import { onMounted, onUnmounted, ref } from 'vue'
import { fetchAuditLive } from '../lib/audit-live.js'
import Icon from './Icon.vue'

const emit = defineEmits(['close'])
const alerts = ref([])
const scanned = ref(0)
const rulesActive = ref(0)
const updatedAt = ref('')
const error = ref('')
let timer = null

async function refresh() {
  try {
    const data = await fetchAuditLive(500)
    alerts.value = data.alerts || []
    scanned.value = data.scanned || 0
    rulesActive.value = data.rulesActive || 0
    updatedAt.value = new Date(data.generatedAt).toLocaleTimeString()
    error.value = ''
  } catch (e) {
    error.value = 'Live endpoint unavailable — the tail works only under the Vite dev server (npm run dev), not the static build.'
  }
}

onMounted(() => {
  refresh()
  timer = setInterval(refresh, 5000)
})
onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<template>
  <div class="absolute inset-0 z-40 flex justify-end bg-black/40" @click.self="emit('close')">
    <div class="flex h-full w-full flex-col border-l border-border bg-surface shadow-2xl sm:w-96">
      <div class="flex items-center justify-between border-b border-border px-3 py-2">
        <span class="flex items-center gap-2 text-sm font-medium text-fg">
          <Icon name="flag" :size="13" /> Live audit tail
          <span v-if="alerts.length" class="rounded bg-red-600 px-1.5 py-0.5 text-[10px] font-bold text-white">{{ alerts.length }}</span>
        </span>
        <button class="rounded px-2 text-fg hover:bg-surface2" @click="emit('close')">
          <Icon name="close" :size="13" />
        </button>
      </div>
      <div class="px-3 py-1 text-[11px] text-muted">
        <template v-if="!error">
          {{ scanned }} events scanned · {{ rulesActive }} rules · updated {{ updatedAt }}
        </template>
      </div>
      <div class="flex-1 overflow-y-auto px-2 pb-2 text-xs">
        <div v-if="error" class="p-4 text-center text-muted">{{ error }}</div>
        <div v-else-if="!alerts.length" class="p-4 text-center text-muted">No alerts in the current tail</div>
        <div v-for="(a, i) in [...alerts].reverse()" :key="i" class="mb-1 rounded border border-border px-2 py-1.5">
          <div class="flex items-baseline justify-between gap-2">
            <span class="font-mono font-medium text-fg">{{ a.ruleId }}</span>
            <span class="shrink-0 text-[10px] text-muted">{{ a.ts }}</span>
          </div>
          <div class="text-[11px] text-muted">{{ a.service }} · {{ a.event }}</div>
          <div v-if="a.prompt" class="truncate text-fg">{{ a.prompt }}</div>
        </div>
      </div>
    </div>
  </div>
</template>
