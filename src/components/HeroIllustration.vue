<template>
  <svg
    viewBox="0 0 560 320"
    class="hero-art"
    role="img"
    aria-label="Houses with solar panels under a rising sun"
  >
    <defs>
      <linearGradient id="hero-sky" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#22375c" />
        <stop offset="0.55" stop-color="#8a5a7a" />
        <stop offset="1" stop-color="#ffb26b" />
      </linearGradient>
      <radialGradient id="hero-sun" cx="0.5" cy="0.5" r="0.5">
        <stop offset="0" stop-color="#fff1b8" />
        <stop offset="0.6" stop-color="#ffc233" />
        <stop offset="1" stop-color="#fb8500" />
      </radialGradient>
      <radialGradient id="hero-glow" cx="0.5" cy="0.5" r="0.5">
        <stop offset="0" stop-color="#ffd166" stop-opacity="0.55" />
        <stop offset="1" stop-color="#ffd166" stop-opacity="0" />
      </radialGradient>
      <linearGradient id="hero-panel" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#4d78b8" />
        <stop offset="1" stop-color="#1f3a68" />
      </linearGradient>
      <clipPath id="hero-clip"><rect width="560" height="320" rx="24" /></clipPath>
    </defs>

    <g clip-path="url(#hero-clip)">
      <rect width="560" height="320" fill="url(#hero-sky)" />
      <g fill="#fff" opacity="0.7">
        <circle cx="60" cy="40" r="1.4" />
        <circle cx="140" cy="70" r="1" />
        <circle cx="210" cy="30" r="1.2" />
        <circle cx="470" cy="50" r="1.3" />
        <circle cx="520" cy="95" r="1" />
        <circle cx="390" cy="28" r="1" />
      </g>

      <circle cx="350" cy="205" r="150" fill="url(#hero-glow)" />
      <g class="rays" stroke="#ffd166" stroke-width="4" stroke-linecap="round" opacity="0.85">
        <path
          d="M350 92v-22M350 318v22M237 205h-22M463 205h22M270 125l-15-15M430 125l15-15M270 285l-15 15M430 285l15 15"
        />
      </g>
      <circle cx="350" cy="205" r="72" fill="url(#hero-sun)" />

      <path d="M0 250 Q140 205 280 240 T560 228 V320 H0z" fill="#3f6e5a" />
      <path d="M0 272 Q160 240 300 268 T560 258 V320 H0z" fill="#2f5848" />

      <g transform="translate(58 178)">
        <rect x="8" y="46" width="112" height="70" rx="3" fill="#fff4dc" />
        <path d="M-6 50 64 0 134 50z" fill="#4a4f5c" />
        <path
          d="M70 9 118 43 94 56 46 22z"
          fill="url(#hero-panel)"
          stroke="#86a8dc"
          stroke-width="1.2"
        />
        <path d="M58 15.5 106 49.5M82 16 70 39M94 25 82 47.5" stroke="#86a8dc" stroke-width="1" />
        <rect x="52" y="78" width="22" height="38" rx="2" fill="#c98b54" />
        <rect x="20" y="66" width="22" height="18" rx="2" fill="#ffe39a" />
        <rect x="88" y="66" width="22" height="18" rx="2" fill="#ffe39a" />
      </g>

      <g transform="translate(400 196)">
        <rect x="0" y="30" width="120" height="76" rx="3" fill="#ffeacc" />
        <rect x="-6" y="22" width="132" height="10" rx="2" fill="#6b6f78" />
        <g fill="url(#hero-panel)" stroke="#86a8dc" stroke-width="1.2">
          <path d="M6 22l9-16h28l-9 16z" />
          <path d="M44 22l9-16h28l-9 16z" />
          <path d="M82 22l9-16h28l-9 16z" />
        </g>
        <rect x="14" y="48" width="26" height="20" rx="2" fill="#ffe39a" />
        <rect x="80" y="48" width="26" height="20" rx="2" fill="#ffe39a" />
        <rect x="48" y="66" width="24" height="40" rx="2" fill="#c98b54" />
      </g>

      <g fill="#24493b">
        <circle cx="222" cy="262" r="20" />
        <circle cx="240" cy="250" r="16" />
        <circle cx="372" cy="276" r="14" />
      </g>
    </g>
  </svg>
</template>

<style scoped>
.hero-art {
  width: 100%;
  height: auto;
  display: block;
  filter: drop-shadow(0 24px 40px rgb(19 32 58 / 25%));
}

.rays {
  transform-origin: 350px 205px;
  animation: spin 60s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
