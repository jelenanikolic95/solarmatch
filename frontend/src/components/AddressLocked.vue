<template>
  <p class="locked">
    <svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true">
      <rect x="4" y="9" width="12" height="9" rx="2" fill="currentColor" />
      <path d="M7 9V6.5a3 3 0 0 1 6 0V9" stroke="currentColor" stroke-width="2" fill="none" />
    </svg>
    Street address shared once your quote is accepted
  </p>
</template>

<style scoped>
.locked {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  margin: 0;
  color: var(--ink-faint);
  font-size: 0.85rem;
  font-weight: 550;
}
</style>
