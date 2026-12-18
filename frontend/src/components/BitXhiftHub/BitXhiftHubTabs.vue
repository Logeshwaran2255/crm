<template>
  <div class="relative overflow-hidden">
    <!-- Subtle Decorative Soft Ice-Blue Wave Background -->
    <svg
      class="pointer-events-none absolute -top-6 right-0 h-32 w-[480px] opacity-60"
      viewBox="0 0 420 120"
      fill="none"
      aria-hidden="true"
    >
      <defs>
        <linearGradient id="bxHeaderWave" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#dbeafe" stop-opacity="0.8" />
          <stop offset="100%" stop-color="#bfdbfe" stop-opacity="0.2" />
        </linearGradient>
      </defs>
      <path
        d="M0 70 C 90 20, 170 110, 270 50 C 340 10, 390 40, 420 25 L 420 0 L 0 0 Z"
        fill="url(#bxHeaderWave)"
      />
    </svg>

    <div class="relative space-y-4">
      <header class="flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center gap-3.5">
          <div
            class="flex size-12 shrink-0 items-center justify-center rounded-2xl bg-[#0c3c78] text-white shadow-sm shadow-blue-950/20"
          >
            <span class="lucide-layers size-6" />
          </div>
          <div>
            <router-link
              :to="{ name: 'BitXhift Hub' }"
              class="text-2xl font-bold tracking-tight text-slate-900 transition-colors hover:text-[#0c3c78] dark:text-ink-white"
            >
              {{ __('BitXhift Hub') }}
            </router-link>
            <p class="mt-0.5 text-xs text-slate-500 dark:text-ink-gray-4">
              {{
                __(
                  'Manage BitXhift platform activity, user logins and subscriptions in one place.',
                )
              }}
            </p>
          </div>
        </div>
      </header>

      <!-- Top Navigation Tabs -->
      <nav
        class="flex items-center gap-4 border-b border-slate-200/80 pb-0 dark:border-outline-gray-7"
        aria-label="BitXhift Hub Navigation"
      >
        <router-link
          :to="{ name: 'BitXhiftProductLogins' }"
          class="inline-flex items-center gap-2 px-2 py-2.5 text-xs font-medium transition-all"
          :class="
            activeTab === 'product-logins'
              ? 'border-b-2 border-[#0c3c78] text-[#0c3c78] font-semibold dark:text-blue-300'
              : 'border-b-2 border-transparent text-slate-600 hover:text-[#0c3c78] dark:text-ink-gray-4'
          "
        >
          <span class="lucide-user size-3.5 text-[#0f3d7a]" />
          <span>{{ __('Product Logins') }}</span>
        </router-link>

        <router-link
          :to="{ name: 'BitXhiftSubscriptions' }"
          class="inline-flex items-center gap-2 px-2 py-2.5 text-xs font-medium transition-all"
          :class="
            activeTab === 'subscriptions'
              ? 'border-b-2 border-[#0c3c78] text-[#0c3c78] font-semibold dark:text-blue-300'
              : 'border-b-2 border-transparent text-slate-600 hover:text-[#0c3c78] dark:text-ink-gray-4'
          "
        >
          <span class="lucide-layers size-3.5 text-[#0f3d7a]" />
          <span>{{ __('Subscriptions') }}</span>
        </router-link>
      </nav>
    </div>
  </div>
</template>

<script setup>
defineProps({
  activeTab: {
    type: String,
    default: '',
  },
})
</script>
