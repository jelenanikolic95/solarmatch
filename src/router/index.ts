import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import { useSessionStore } from '@/stores/session'
import type { UserRole } from '@/types/api'

declare module 'vue-router' {
  interface RouteMeta {
    role?: UserRole
    title?: string
  }
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomeView },

    {
      path: '/homes',
      name: 'my-houses',
      component: () => import('@/views/MyHousesView.vue'),
      meta: { role: 'homeowner', title: 'My homes' },
    },
    {
      path: '/homes/new',
      name: 'new-house',
      component: () => import('@/views/NewHouseView.vue'),
      meta: { role: 'homeowner', title: 'Add a home' },
    },
    {
      path: '/homes/:id',
      name: 'house',
      component: () => import('@/views/CompareQuotesView.vue'),
      props: (route) => ({ id: Number(route.params.id) }),
      meta: { role: 'homeowner', title: 'Compare quotes' },
    },

    {
      path: '/projects',
      name: 'browse',
      component: () => import('@/views/BrowseView.vue'),
      meta: { role: 'installer', title: 'Open projects' },
    },
    {
      path: '/projects/:id',
      name: 'project',
      component: () => import('@/views/ProjectQuoteView.vue'),
      props: (route) => ({ id: Number(route.params.id) }),
      meta: { role: 'installer', title: 'Submit a quote' },
    },
    {
      path: '/quotes',
      name: 'my-quotes',
      component: () => import('@/views/MyQuotesView.vue'),
      meta: { role: 'installer', title: 'My quotes' },
    },

    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach(async (to) => {
  const session = useSessionStore()
  await session.init()
  if (to.meta.role && session.user?.role !== to.meta.role) {
    return { name: 'home' }
  }
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} · SolarMatch` : 'SolarMatch'
})

export default router
