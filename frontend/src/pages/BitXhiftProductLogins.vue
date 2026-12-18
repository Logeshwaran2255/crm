<template>
  <div
    class="flex h-full flex-col overflow-y-auto bg-gradient-to-b from-[#faf8ff] via-white to-[#f7f5ff] dark:bg-surface-gray-9"
  >
    <div class="flex flex-1 flex-col space-y-5 p-6">
      <BitXhiftHubTabs active-tab="product-logins" />

      <!-- Premium Centered Empty State (No table columns, search, filters, or sample records) -->
      <div
        class="relative flex flex-1 min-h-[340px] flex-col items-center justify-center overflow-hidden rounded-2xl border border-purple-100/90 bg-white/95 p-10 text-center shadow-sm shadow-purple-500/5 dark:border-outline-gray-7 dark:bg-surface-gray-8"
      >
        <svg
          class="pointer-events-none absolute inset-x-0 bottom-0 w-full opacity-35"
          viewBox="0 0 800 120"
          fill="none"
          aria-hidden="true"
        >
          <path
            d="M0 70 C 200 20, 400 110, 600 50 C 700 20, 760 45, 800 30 L 800 120 L 0 120 Z"
            fill="#f3e8ff"
          />
        </svg>

        <div
          class="relative flex size-14 items-center justify-center rounded-2xl border border-purple-200/70 bg-gradient-to-br from-purple-100 to-violet-50 text-purple-600 shadow-sm shadow-purple-500/10"
        >
          <span class="lucide-user size-7" />
        </div>
        <h2
          class="relative mt-4 text-base font-semibold text-slate-900 dark:text-ink-white"
        >
          {{ __('BitXhift – Product Logins') }}
        </h2>
        <p
          class="relative mt-1 max-w-md text-xs text-slate-500 dark:text-ink-gray-4"
        >
          {{
            __(
              'Product login records will appear here once the required data fields are finalized.',
            )
          }}
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import BitXhiftHubTabs from '@/components/BitXhiftHub/BitXhiftHubTabs.vue'
</script>
