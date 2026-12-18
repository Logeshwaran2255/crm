<template>
  <div
    class="flex h-full flex-col overflow-y-auto bg-gradient-to-b from-[#faf8ff] via-white to-[#f7f5ff] dark:bg-surface-gray-9"
  >
    <div class="space-y-5 p-6">
      <BitXhiftHubTabs active-tab="" />

      <!-- Summary Cards (Subtle Lavender & Blue Gradients) -->
      <div class="grid grid-cols-1 gap-5 md:grid-cols-2">
        <router-link
          :to="{ name: 'BitXhiftProductLogins' }"
          class="group flex items-center gap-4 rounded-2xl border border-purple-100/90 bg-gradient-to-br from-[#f4eeff] via-[#f8f5ff] to-white p-5 shadow-sm shadow-purple-500/5 transition-all hover:-translate-y-0.5 hover:border-purple-200 hover:shadow-md hover:shadow-purple-500/10 dark:border-purple-900/40 dark:bg-purple-950/20"
        >
          <div
            class="flex size-12 shrink-0 items-center justify-center rounded-xl border border-purple-200/70 bg-purple-100/80 text-purple-600 shadow-2xs transition-transform group-hover:scale-105 dark:bg-purple-900/40 dark:text-purple-300"
          >
            <span class="lucide-user size-6" />
          </div>
          <div>
            <div
              class="text-xs font-medium text-slate-600 dark:text-ink-gray-4"
            >
              {{ __('Total Product Logins') }}
            </div>
            <div
              class="mt-0.5 text-3xl font-bold tracking-tight text-slate-900 dark:text-ink-white"
            >
              {{ DEMO_STATS.totalProductLogins }}
            </div>
          </div>
        </router-link>

        <router-link
          :to="{ name: 'BitXhiftSubscriptions' }"
          class="group flex items-center gap-4 rounded-2xl border border-indigo-100/90 bg-gradient-to-br from-[#eef4ff] via-[#f5f7ff] to-white p-5 shadow-sm shadow-indigo-500/5 transition-all hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-md hover:shadow-indigo-500/10 dark:border-indigo-900/40 dark:bg-indigo-950/20"
        >
          <div
            class="flex size-12 shrink-0 items-center justify-center rounded-xl border border-indigo-200/70 bg-indigo-100/80 text-indigo-600 shadow-2xs transition-transform group-hover:scale-105 dark:bg-indigo-900/40 dark:text-indigo-300"
          >
            <span class="lucide-layers size-6" />
          </div>
          <div>
            <div
              class="text-xs font-medium text-slate-600 dark:text-ink-gray-4"
            >
              {{ __('Total Subscriptions') }}
            </div>
            <div
              class="mt-0.5 text-3xl font-bold tracking-tight text-slate-900 dark:text-ink-white"
            >
              {{ DEMO_STATS.totalSubscriptions }}
            </div>
          </div>
        </router-link>
      </div>

      <!-- Recent Activity Sections (Demo Data Only) -->
      <div class="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <!-- Recent Product Logins -->
        <section
          class="rounded-2xl border border-purple-100/80 bg-white/95 p-5 shadow-sm shadow-purple-500/5 dark:border-outline-gray-7 dark:bg-surface-gray-8"
        >
          <div class="flex items-center justify-between pb-3.5">
            <div class="flex items-center gap-2.5">
              <div
                class="flex size-7 items-center justify-center rounded-lg bg-purple-100/80 text-purple-600"
              >
                <span class="lucide-user size-3.5" />
              </div>
              <h2
                class="text-sm font-semibold text-slate-900 dark:text-ink-white"
              >
                {{ __('Recent Product Logins') }}
              </h2>
            </div>
            <router-link
              :to="{ name: 'BitXhiftProductLogins' }"
              class="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:text-indigo-700"
            >
              <span>{{ __('View All') }}</span>
              <span class="lucide-arrow-right size-3.5" />
            </router-link>
          </div>

          <div class="overflow-x-auto">
            <table class="w-full text-left text-xs">
              <thead>
                <tr
                  class="border-b border-purple-100/70 text-[11px] font-medium text-slate-500 dark:border-outline-gray-7"
                >
                  <th class="py-2 pr-3">{{ __('Name') }}</th>
                  <th class="py-2 pr-3">{{ __('Email') }}</th>
                  <th class="py-2">{{ __('Sign In Date') }}</th>
                </tr>
              </thead>
              <tbody
                class="divide-y divide-slate-100 dark:divide-outline-gray-7"
              >
                <tr
                  v-for="item in DEMO_RECENT_LOGINS"
                  :key="item.email"
                  class="transition-colors hover:bg-purple-50/30"
                >
                  <td
                    class="py-3 pr-3 font-semibold text-slate-900 dark:text-ink-white"
                  >
                    {{ item.name }}
                  </td>
                  <td class="py-3 pr-3 text-slate-600 dark:text-ink-gray-4">
                    {{ item.email }}
                  </td>
                  <td class="py-3 text-slate-500 dark:text-ink-gray-4">
                    {{ item.signInDate }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- Recent Subscriptions -->
        <section
          class="rounded-2xl border border-purple-100/80 bg-white/95 p-5 shadow-sm shadow-purple-500/5 dark:border-outline-gray-7 dark:bg-surface-gray-8"
        >
          <div class="flex items-center justify-between pb-3.5">
            <div class="flex items-center gap-2.5">
              <div
                class="flex size-7 items-center justify-center rounded-lg bg-indigo-100/80 text-indigo-600"
              >
                <span class="lucide-layers size-3.5" />
              </div>
              <h2
                class="text-sm font-semibold text-slate-900 dark:text-ink-white"
              >
                {{ __('Recent Subscriptions') }}
              </h2>
            </div>
            <router-link
              :to="{ name: 'BitXhiftSubscriptions' }"
              class="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:text-indigo-700"
            >
              <span>{{ __('View All') }}</span>
              <span class="lucide-arrow-right size-3.5" />
            </router-link>
          </div>

          <div class="overflow-x-auto">
            <table class="w-full text-left text-xs">
              <thead>
                <tr
                  class="border-b border-purple-100/70 text-[11px] font-medium text-slate-500 dark:border-outline-gray-7"
                >
                  <th class="py-2 pr-3">{{ __('Company Name') }}</th>
                  <th class="py-2 pr-3">{{ __('Plan') }}</th>
                  <th class="py-2">{{ __('Subscription Date') }}</th>
                </tr>
              </thead>
              <tbody
                class="divide-y divide-slate-100 dark:divide-outline-gray-7"
              >
                <tr
                  v-for="sub in DEMO_RECENT_SUBSCRIPTIONS"
                  :key="sub.company"
                  class="transition-colors hover:bg-purple-50/30"
                >
                  <td
                    class="py-3 pr-3 font-semibold text-slate-900 dark:text-ink-white"
                  >
                    {{ sub.company }}
                  </td>
                  <td class="py-3 pr-3">
                    <span
                      class="inline-flex rounded-full px-2.5 py-0.5 text-[11px] font-semibold"
                      :class="sub.planClass"
                    >
                      {{ sub.plan }}
                    </span>
                  </td>
                  <td class="py-3 text-slate-500 dark:text-ink-gray-4">
                    {{ sub.subscriptionDate }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>

<script setup>
import BitXhiftHubTabs from '@/components/BitXhiftHub/BitXhiftHubTabs.vue'

// Isolated demo data for dashboard UI demonstration only (not CRM records)
const DEMO_STATS = {
  totalProductLogins: 148,
  totalSubscriptions: 36,
}

const DEMO_RECENT_LOGINS = [
  {
    name: 'Arun Kumar',
    email: 'arun.kumar@acmetech.com',
    signInDate: 'Dec 10, 2026 10:24 AM',
  },
  {
    name: 'Maria Lopez',
    email: 'maria.lopez@innovaai.com',
    signInDate: 'Dec 9, 2026 04:18 PM',
  },
  {
    name: 'James Wilson',
    email: 'james.wilson@digitex.co.uk',
    signInDate: 'Dec 8, 2026 11:02 AM',
  },
]

const DEMO_RECENT_SUBSCRIPTIONS = [
  {
    company: 'Acme Tech Solutions',
    plan: 'Professional',
    planClass: 'bg-purple-100 text-purple-700',
    subscriptionDate: 'Dec 10, 2026',
  },
  {
    company: 'Innova AI Ltd.',
    plan: 'Enterprise',
    planClass: 'bg-blue-100 text-blue-700',
    subscriptionDate: 'Dec 9, 2026',
  },
  {
    company: 'Digitex Solutions',
    plan: 'Professional',
    planClass: 'bg-purple-100 text-purple-700',
    subscriptionDate: 'Dec 8, 2026',
  },
]
</script>
