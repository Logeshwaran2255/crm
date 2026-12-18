<template>
  <div
    class="flex h-full flex-col overflow-y-auto bg-[#f8fafc] dark:bg-surface-gray-9"
  >
    <div class="space-y-5 p-6">
      <BitXhiftHubTabs active-tab="" />

      <!-- Summary Cards -->
      <div class="grid grid-cols-1 gap-5 md:grid-cols-2">
        <router-link
          :to="{ name: 'BitXhiftProductLogins' }"
          class="group flex items-center gap-4 rounded-2xl border border-slate-200/80 border-l-[3px] border-l-[#0c3c78] bg-gradient-to-r from-[#eef5ff] to-white p-5 shadow-sm shadow-blue-900/5 transition-all hover:-translate-y-0.5 hover:border-blue-300 hover:shadow-md hover:shadow-blue-900/10 dark:border-blue-900/40 dark:bg-blue-950/20"
        >
          <div
            class="flex size-12 shrink-0 items-center justify-center rounded-xl border border-blue-200/80 bg-[#e0ecff] text-[#0c3c78] shadow-2xs transition-transform group-hover:scale-105 dark:bg-blue-900/40 dark:text-blue-300"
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
          class="group flex items-center gap-4 rounded-2xl border border-slate-200/80 bg-gradient-to-r from-[#f1f5f9] to-white p-5 shadow-sm shadow-blue-900/5 transition-all hover:-translate-y-0.5 hover:border-blue-300 hover:shadow-md hover:shadow-blue-900/10 dark:border-slate-700 dark:bg-slate-900/40"
        >
          <div
            class="flex size-12 shrink-0 items-center justify-center rounded-xl border border-slate-200/80 bg-slate-100 text-[#0f3d7a] shadow-2xs transition-transform group-hover:scale-105 dark:bg-slate-800 dark:text-blue-300"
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
          class="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm shadow-blue-900/5 dark:border-outline-gray-7 dark:bg-surface-gray-8"
        >
          <div class="flex items-center justify-between pb-3.5">
            <div class="flex items-center gap-2.5">
              <div
                class="flex size-7 items-center justify-center rounded-lg bg-[#eef5ff] text-[#0c3c78]"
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
              class="inline-flex items-center gap-1 text-xs font-semibold text-[#0c3c78] hover:text-[#092d5c]"
            >
              <span>{{ __('View All') }}</span>
              <span class="lucide-arrow-right size-3.5" />
            </router-link>
          </div>

          <div class="overflow-x-auto">
            <table class="w-full text-left text-xs">
              <thead>
                <tr
                  class="border-y border-slate-200/80 bg-[#f1f5fb] text-[11px] font-semibold text-slate-700 dark:border-outline-gray-7 dark:bg-surface-gray-9"
                >
                  <th class="px-2 py-2">{{ __('Name') }}</th>
                  <th class="px-2 py-2">{{ __('Email') }}</th>
                  <th class="px-2 py-2">{{ __('Sign In Date') }}</th>
                </tr>
              </thead>
              <tbody
                class="divide-y divide-slate-100 dark:divide-outline-gray-7"
              >
                <tr
                  v-for="item in DEMO_RECENT_LOGINS"
                  :key="item.email"
                  class="transition-colors hover:bg-blue-50/40"
                >
                  <td
                    class="px-2 py-3 font-semibold text-slate-900 dark:text-ink-white"
                  >
                    {{ item.name }}
                  </td>
                  <td class="px-2 py-3 text-slate-600 dark:text-ink-gray-4">
                    {{ item.email }}
                  </td>
                  <td class="px-2 py-3 text-slate-500 dark:text-ink-gray-4">
                    {{ item.signInDate }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- Recent Subscriptions -->
        <section
          class="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm shadow-blue-900/5 dark:border-outline-gray-7 dark:bg-surface-gray-8"
        >
          <div class="flex items-center justify-between pb-3.5">
            <div class="flex items-center gap-2.5">
              <div
                class="flex size-7 items-center justify-center rounded-lg bg-[#eef5ff] text-[#0c3c78]"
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
              class="inline-flex items-center gap-1 text-xs font-semibold text-[#0c3c78] hover:text-[#092d5c]"
            >
              <span>{{ __('View All') }}</span>
              <span class="lucide-arrow-right size-3.5" />
            </router-link>
          </div>

          <div class="overflow-x-auto">
            <table class="w-full text-left text-xs">
              <thead>
                <tr
                  class="border-y border-slate-200/80 bg-[#f1f5fb] text-[11px] font-semibold text-slate-700 dark:border-outline-gray-7 dark:bg-surface-gray-9"
                >
                  <th class="px-2 py-2">{{ __('Company Name') }}</th>
                  <th class="px-2 py-2">{{ __('Plan') }}</th>
                  <th class="px-2 py-2">{{ __('Subscription Date') }}</th>
                </tr>
              </thead>
              <tbody
                class="divide-y divide-slate-100 dark:divide-outline-gray-7"
              >
                <tr
                  v-for="sub in DEMO_RECENT_SUBSCRIPTIONS"
                  :key="sub.company"
                  class="transition-colors hover:bg-blue-50/40"
                >
                  <td
                    class="px-2 py-3 font-semibold text-slate-900 dark:text-ink-white"
                  >
                    {{ sub.company }}
                  </td>
                  <td class="px-2 py-3">
                    <span
                      class="inline-flex rounded-full px-2.5 py-0.5 text-[11px] font-semibold"
                      :class="sub.planClass"
                    >
                      {{ sub.plan }}
                    </span>
                  </td>
                  <td class="px-2 py-3 text-slate-500 dark:text-ink-gray-4">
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
    planClass: 'bg-blue-50 text-[#0c3c78] border border-blue-200/70',
    subscriptionDate: 'Dec 10, 2026',
  },
  {
    company: 'Innova AI Ltd.',
    plan: 'Enterprise',
    planClass: 'bg-sky-100/80 text-[#0369a1] border border-sky-200/70',
    subscriptionDate: 'Dec 9, 2026',
  },
  {
    company: 'Digitex Solutions',
    plan: 'Professional',
    planClass: 'bg-blue-50 text-[#0c3c78] border border-blue-200/70',
    subscriptionDate: 'Dec 8, 2026',
  },
]
</script>
