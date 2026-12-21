<script setup lang="ts">
import { computed } from 'vue'
import type { RoofType } from '@/types/api'

const props = withDefaults(defineProps<{ roof: RoofType; size?: number }>(), { size: 72 })

const roofColor = computed(
  () =>
    ({
      asphalt_shingle: '#4a4f5c',
      metal: '#6d8296',
      tile: '#c0623f',
      flat: '#7b7f88',
    })[props.roof],
)
const isFlat = computed(() => props.roof === 'flat')
</script>

<template>
  <svg :width="size" :height="size" viewBox="0 0 80 80" aria-hidden="true" class="house-icon">
    <circle cx="64" cy="16" r="8" fill="#ffd166" />
    <rect
      x="16"
      :y="isFlat ? 36 : 42"
      width="48"
      :height="isFlat ? 34 : 28"
      rx="2"
      fill="#fff4dc"
      stroke="#e6d4b0"
    />
    <rect x="35" y="54" width="10" height="16" rx="1.5" fill="#c98b54" />
    <rect x="21" y="50" width="9" height="8" rx="1" fill="#9fd3ec" />
    <rect x="50" y="50" width="9" height="8" rx="1" fill="#9fd3ec" />

    <template v-if="isFlat">
      <rect x="12" y="31" width="56" height="6" rx="1.5" :fill="roofColor" />
      <g fill="var(--panel)" stroke="var(--panel-light)" stroke-width="0.8">
        <path d="M18 31l4-7h12l-4 7z" />
        <path d="M34 31l4-7h12l-4 7z" />
        <path d="M50 31l4-7h10l-3 7z" />
      </g>
    </template>
    <template v-else>
      <path d="M10 44 40 18 70 44z" :fill="roofColor" />
      <g v-if="roof === 'metal'" stroke="#8fa3b6" stroke-width="1">
        <path d="M22 44 40 28M30 44 44 31M50 44 46 32M58 44 50 36" opacity="0.7" />
      </g>
      <g v-else-if="roof === 'tile'" stroke="#e08c63" stroke-width="1.2" fill="none">
        <path d="M18 40h44M24 35h32M30 30h20" />
      </g>
      <g v-else stroke="#5d6270" stroke-width="1">
        <path d="M18 40h44M24 35h32M30 30h20" />
      </g>
      <path
        d="M43 22.5 58 35.5 50 41 35 28z"
        fill="var(--panel)"
        stroke="var(--panel-light)"
        stroke-width="0.9"
      />
      <path
        d="M39 25.3 54 38.3M46.5 25.8 42.5 34.5M51 29.6 47 38.4"
        stroke="var(--panel-light)"
        stroke-width="0.7"
      />
    </template>
  </svg>
</template>

<style scoped>
.house-icon {
  flex: none;
}
</style>
