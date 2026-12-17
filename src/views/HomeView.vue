<script setup lang="ts">
import { RouterLink } from 'vue-router'
import HeroIllustration from '@/components/HeroIllustration.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
</script>

<template>
  <main class="container page">
    <section class="hero">
      <div class="copy">
        <p class="eyebrow">☀︎ Solar quotes, made simple</p>
        <h1>Find the right solar installer for your home.</h1>
        <p class="lede">
          Homeowners post their home once and compare quotes side by side. Installers find open
          projects near them and send their best offer — the street address stays private until a
          quote is accepted.
        </p>

        <div class="cta">
          <template v-if="auth.isHomeowner">
            <RouterLink :to="{ name: 'new-house' }" class="btn btn-sun">Add your home</RouterLink>
            <RouterLink :to="{ name: 'my-houses' }" class="btn btn-ghost">My homes</RouterLink>
          </template>
          <template v-else-if="auth.isInstaller">
            <RouterLink :to="{ name: 'browse' }" class="btn btn-sun"
              >Browse open projects</RouterLink
            >
            <RouterLink :to="{ name: 'my-quotes' }" class="btn btn-ghost">My quotes</RouterLink>
          </template>
          <template v-else>
            <RouterLink :to="{ name: 'register' }" class="btn btn-sun">Get started</RouterLink>
            <RouterLink :to="{ name: 'login' }" class="btn btn-ghost">Log in</RouterLink>
          </template>
        </div>

        <p v-if="auth.user" class="welcome muted">
          Signed in as <strong>{{ auth.user.name }}</strong> ({{ auth.user.role }})
        </p>
      </div>

      <HeroIllustration />
    </section>

    <section class="steps">
      <article class="card card-pad">
        <span class="num">1</span>
        <h3>Post your home</h3>
        <p class="muted">
          Address, roof type and your average electric bill — that's all it takes.
        </p>
      </article>
      <article class="card card-pad">
        <span class="num">2</span>
        <h3>Installers send quotes</h3>
        <p class="muted">They see only your ZIP code and state, never your street address.</p>
      </article>
      <article class="card card-pad">
        <span class="num">3</span>
        <h3>Compare and choose</h3>
        <p class="muted">
          Sort by total price, price per watt or warranty, and accept the best one.
        </p>
      </article>
    </section>
  </main>
</template>

<style scoped>
.hero {
  display: grid;
  grid-template-columns: 1.05fr 1fr;
  gap: 3rem;
  align-items: center;
  padding-block: 1.5rem 3rem;
}

@media (max-width: 860px) {
  .hero {
    grid-template-columns: 1fr;
    gap: 2rem;
  }
}

h1 {
  font-size: clamp(2.1rem, 4.4vw, 3.3rem);
  letter-spacing: -0.025em;
}

.lede {
  font-size: 1.08rem;
  margin-top: 1rem;
}

.cta {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
  margin-top: 1.75rem;
}

.welcome {
  margin-top: 1rem;
  font-size: 0.92rem;
}

.steps {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1.25rem;
}

@media (max-width: 760px) {
  .steps {
    grid-template-columns: 1fr;
  }
}

.steps h3 {
  font-size: 1.1rem;
  margin-top: 0.75rem;
}

.steps p {
  margin: 0.4rem 0 0;
}

.num {
  display: inline-grid;
  place-items: center;
  width: 2rem;
  height: 2rem;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--sun), var(--sun-deep));
  color: var(--night);
  font-weight: 800;
}
</style>
