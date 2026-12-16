<template>
  <svg class="sun-logo" viewBox="0 0 40 40" aria-hidden="true">
    <g stroke="var(--sun)" stroke-width="2.6" stroke-linecap="round">
      <path
        d="M20 2.5v4.5M20 33v4.5M2.5 20H7M33 20h4.5M7.6 7.6l3.2 3.2M29.2 29.2l3.2 3.2M7.6 32.4l3.2-3.2M29.2 10.8l3.2-3.2"
      />
    </g>
    <circle cx="20" cy="20" r="8.5" fill="url(#sunlogo-g)" />
    <defs>
      <linearGradient id="sunlogo-g" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#ffd166" />
        <stop offset="1" stop-color="#fb8500" />
      </linearGradient>
    </defs>
  </svg>
</template>

<style scoped>
.sun-logo {
  width: 34px;
  height: 34px;
  flex: none;
}
</style>
