<template>
  <div
    class="flex h-full flex-col overflow-y-auto bg-[#f8fafc] dark:bg-surface-gray-9"
  >
    <div class="flex flex-1 flex-col space-y-5 p-6">
      <BitXhiftHubTabs active-tab="product-logins" />

      <!-- Centered Empty State (No table columns, search, filters, or sample records) -->
      <div
        class="relative flex flex-1 min-h-[340px] flex-col items-center justify-center overflow-hidden rounded-2xl border border-slate-200/80 bg-white p-10 text-center shadow-sm shadow-blue-900/5 dark:border-outline-gray-7 dark:bg-surface-gray-8"
      >
        <svg
          class="pointer-events-none absolute inset-x-0 bottom-0 w-full opacity-55"
          viewBox="0 0 800 120"
          fill="none"
          aria-hidden="true"
        >
          <path
            d="M0 70 C 200 20, 400 110, 600 50 C 700 20, 760 45, 800 30 L 800 120 L 0 120 Z"
            fill="#e8f1fd"
          />
        </svg>

        <div
          class="relative flex size-14 items-center justify-center rounded-2xl border border-blue-200/70 bg-[#eef5ff] text-[#0c3c78] shadow-xs"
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
