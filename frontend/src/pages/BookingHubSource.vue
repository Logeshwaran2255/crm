<template>
  <div
    class="relative flex h-full flex-col overflow-y-auto bg-[#f8fafc] dark:bg-surface-gray-9"
  >
    <!-- Header -->
    <header
      class="relative z-10 flex flex-wrap items-center justify-between gap-3 px-6 pt-5 pb-2"
    >
      <div class="flex items-center gap-3.5">
        <router-link
          to="/booking-hub"
          class="flex size-9 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-700 shadow-sm transition hover:border-blue-300 hover:bg-blue-50/50 dark:border-surface-gray-7 dark:bg-surface-gray-8 dark:text-ink-gray-3"
        >
          ←
        </router-link>
        <div
          class="flex size-11 shrink-0 items-center justify-center rounded-xl shadow-sm"
          :class="
            getSourceLogoConfig(source || { source_id: sourceId }).bgClass
          "
        >
          <span class="text-lg font-black tracking-tighter">{{
            getSourceLogoConfig(source || { source_id: sourceId }).letter
          }}</span>
        </div>
        <div>
          <div class="flex items-center gap-2.5">
            <h1
              class="text-xl font-bold tracking-tight text-[#0b1f3a] dark:text-ink-white"
            >
              {{ source ? source.source_name : sourceId }}
            </h1>
            <span
              v-if="source"
              class="inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-semibold"
              :class="statusBadgeClass(source.connection_status)"
            >
              {{ source.connection_status }}
            </span>
          </div>
          <p class="mt-0.5 text-xs text-slate-500">
            {{ source ? '@' + source.domain : sourceId }} •
            {{ source?.website_type || 'Website Source' }}
          </p>
        </div>
      </div>

      <div class="flex items-center gap-2">
        <button
          type="button"
          class="flex size-9 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-700 shadow-sm transition hover:border-blue-300 hover:bg-blue-50/50 dark:border-surface-gray-7 dark:bg-surface-gray-8 dark:text-ink-white"
          @click="fetchData"
        >
          <svg
            class="size-4"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
          >
            <polyline points="23 4 23 10 17 10" />
            <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10" />
          </svg>
        </button>
      </div>
    </header>

    <div class="relative z-10 space-y-5 p-6">
      <!-- Top Source Metric Cards -->
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div
          class="flex items-center gap-3.5 rounded-2xl border border-slate-200/80 border-l-[3px] border-l-[#1d4ed8] bg-gradient-to-r from-[#eef5ff] to-white p-4 shadow-sm shadow-blue-900/5 dark:border-surface-gray-7 dark:bg-surface-gray-8"
        >
          <div
            class="flex size-10 shrink-0 items-center justify-center rounded-xl border border-blue-200/80 bg-[#e0ecff] text-[#1d4ed8]"
          >
            <svg
              class="size-5"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <rect x="3" y="4" width="18" height="18" rx="2" ry="2" />
              <line x1="16" y1="2" x2="16" y2="6" />
              <line x1="8" y1="2" x2="8" y2="6" />
              <line x1="3" y1="10" x2="21" y2="10" />
            </svg>
          </div>
          <div class="min-w-0">
            <div class="text-xs font-medium text-slate-600">
              {{
                workflowType === 'talent_enquiry'
                  ? __('Total Enquiries')
                  : workflowType === 'candidate_application'
                    ? __('Total Applications')
                    : __('Total Bookings')
              }}
            </div>
            <div
              class="mt-0.5 text-2xl font-bold text-[#0b1f3a] dark:text-ink-white"
            >
              {{ source?.total_bookings ?? bookingsTotal }}
            </div>
          </div>
        </div>

        <div
          class="flex items-center gap-3.5 rounded-2xl border border-slate-200/80 border-l-[3px] border-l-[#2563eb] bg-gradient-to-r from-[#eef5ff] to-white p-4 shadow-sm shadow-blue-900/5 dark:border-surface-gray-7 dark:bg-surface-gray-8"
        >
          <div
            class="flex size-10 shrink-0 items-center justify-center rounded-xl border border-blue-200/80 bg-[#e0ecff] text-[#1d4ed8]"
          >
            <svg
              class="size-5"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <path
                d="M12 3l1.912 5.813a2 2 0 0 0 1.275 1.275L21 12l-5.813 1.912a2 2 0 0 0-1.275 1.275L12 21l-1.912-5.813a2 2 0 0 0-1.275-1.275L3 12l5.813-1.912a2 2 0 0 0 1.275-1.275L12 3z"
              />
            </svg>
          </div>
          <div class="min-w-0">
            <div class="text-xs font-medium text-slate-600">
              {{
                workflowType === 'talent_enquiry'
                  ? __('New Enquiries')
                  : workflowType === 'candidate_application'
                    ? __('New Applications')
                    : __('New Bookings')
              }}
            </div>
            <div
              class="mt-0.5 text-2xl font-bold text-[#0b1f3a] dark:text-ink-white"
            >
              {{ source?.new_bookings ?? 0 }}
            </div>
          </div>
        </div>

        <div
          class="flex items-center gap-3.5 rounded-2xl border border-slate-200/80 border-l-[3px] border-l-[#10b981] bg-gradient-to-r from-[#ecfdf5] to-white p-4 shadow-sm shadow-emerald-500/5 dark:border-surface-gray-7 dark:bg-surface-gray-8"
        >
          <div
            class="flex size-10 shrink-0 items-center justify-center rounded-xl border border-emerald-200/80 bg-[#d1fae5] text-[#059669]"
          >
            <svg
              class="size-5"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <circle cx="12" cy="12" r="10" />
              <line x1="2" y1="12" x2="22" y2="12" />
              <path
                d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"
              />
            </svg>
          </div>
          <div class="min-w-0">
            <div class="text-xs font-medium text-slate-600">
              {{ __('Domain') }}
            </div>
            <div
              class="mt-0.5 truncate text-sm font-bold text-[#0b1f3a] dark:text-ink-gray-3"
            >
              {{ source?.domain || '—' }}
            </div>
          </div>
        </div>

        <div
          class="flex items-center gap-3.5 rounded-2xl border border-slate-200/80 border-l-[3px] border-l-[#f59e0b] bg-gradient-to-r from-[#fffbeb] to-white p-4 shadow-sm shadow-amber-500/5 dark:border-surface-gray-7 dark:bg-surface-gray-8"
        >
          <div
            class="flex size-10 shrink-0 items-center justify-center rounded-xl border border-amber-200/80 bg-[#fef3c7] text-[#d97706]"
          >
            <svg
              class="size-5"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <polygon points="12 2 2 7 12 12 22 7 12 2" />
              <polyline points="2 17 12 22 22 17" />
              <polyline points="2 12 12 17 22 12" />
            </svg>
          </div>
          <div class="min-w-0">
            <div class="text-xs font-medium text-slate-600">
              {{ __('Workflow') }}
            </div>
            <div
              class="mt-0.5 text-sm font-bold text-[#0b1f3a] dark:text-ink-gray-3"
            >
              {{
                workflowType === 'talent_enquiry'
                  ? __('Request Talent Shortlist')
                  : workflowType === 'candidate_application'
                    ? __('Careers Resume Applications')
                    : __('Book a Call Appointments')
              }}
            </div>
          </div>
        </div>
      </div>

      <!-- Records Table Section -->
      <div
        class="rounded-2xl border border-slate-200/80 bg-white/95 shadow-sm shadow-blue-900/5 dark:border-surface-gray-7 dark:bg-surface-gray-8"
      >
        <!-- Controls Bar -->
        <div
          class="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200/70 p-4 dark:border-surface-gray-7"
        >
          <div class="flex items-center gap-2">
            <svg
              class="size-4.5 text-[#0f3d7a]"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <rect x="3" y="4" width="18" height="18" rx="2" ry="2" />
              <line x1="16" y1="2" x2="16" y2="6" />
              <line x1="8" y1="2" x2="8" y2="6" />
              <line x1="3" y1="10" x2="21" y2="10" />
            </svg>
            <div class="text-base font-bold text-[#0b1f3a] dark:text-ink-white">
              {{
                workflowType === 'talent_enquiry'
                  ? __('Talent Shortlist Enquiries')
                  : workflowType === 'candidate_application'
                    ? __('Candidate Applications')
                    : __('Bookings')
              }}
            </div>
          </div>

          <div class="flex flex-wrap items-center gap-3">
            <!-- Search -->
            <div class="relative flex items-center">
              <span class="absolute left-3 text-gray-400">
                <svg
                  class="size-4"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <circle cx="11" cy="11" r="8" />
                  <line x1="21" y1="21" x2="16.65" y2="16.65" />
                </svg>
              </span>
              <input
                v-model="searchQuery"
                type="text"
                :placeholder="
                  workflowType === 'candidate_application'
                    ? __('Search applicant name or email...')
                    : __('Search records...')
                "
                class="w-56 rounded-xl border border-gray-200 bg-gray-50/50 py-1.5 pl-9 pr-3 text-xs text-gray-900 placeholder-gray-400 focus:border-[#0f3d7a] focus:bg-white focus:outline-none dark:border-surface-gray-6 dark:bg-surface-gray-9 dark:text-ink-white"
                @input="onSearch"
              />
            </div>

            <!-- Status Filter -->
            <select
              v-if="workflowType === 'candidate_application'"
              v-model="statusFilter"
              class="rounded-xl border border-gray-200 bg-gray-50/50 px-3 py-1.5 text-xs font-medium text-gray-700 focus:border-[#0f3d7a] focus:bg-white focus:outline-none dark:border-surface-gray-6 dark:bg-surface-gray-9 dark:text-ink-white"
              @change="fetchRecords"
            >
              <option value="all">{{ __('All Statuses') }}</option>
              <option value="Applied">{{ __('Applied') }}</option>
              <option value="Shortlisted">{{ __('Shortlisted') }}</option>
              <option value="Under Review">{{ __('Under Review') }}</option>
              <option value="Interview">{{ __('Interview') }}</option>
              <option value="Selected">{{ __('Selected') }}</option>
              <option value="Rejected">{{ __('Rejected') }}</option>
            </select>
            <select
              v-else
              v-model="statusFilter"
              class="rounded-xl border border-gray-200 bg-gray-50/50 px-3 py-1.5 text-xs font-medium text-gray-700 focus:border-[#0f3d7a] focus:bg-white focus:outline-none dark:border-surface-gray-6 dark:bg-surface-gray-9 dark:text-ink-white"
              @change="fetchRecords"
            >
              <option value="All">{{ __('All Statuses') }}</option>
              <option value="New">{{ __('New') }}</option>
              <option value="Upcoming">{{ __('Upcoming') }}</option>
              <option value="Confirmed">{{ __('Confirmed') }}</option>
              <option value="Completed">{{ __('Completed') }}</option>
              <option value="Cancelled">{{ __('Cancelled') }}</option>
              <option value="Rescheduled">{{ __('Rescheduled') }}</option>
            </select>
          </div>
        </div>

        <!-- Candidate Applications Table (Smrikaam Workforce Careers) -->
        <div
          v-if="workflowType === 'candidate_application'"
          class="overflow-x-auto"
        >
          <table class="w-full text-left text-xs">
            <thead
              class="border-y border-slate-200/80 bg-[#f1f5fb] text-[11px] font-bold uppercase tracking-wider text-[#0f172a] dark:border-surface-gray-7 dark:bg-surface-gray-9"
            >
              <tr>
                <th class="px-4 py-3">{{ __('APPLICANT NAME') }}</th>
                <th class="px-3 py-3">{{ __('EMAIL') }}</th>
                <th class="px-3 py-3">{{ __('PHONE') }}</th>
                <th class="px-3 py-3">{{ __('LOCATION') }}</th>
                <th class="px-3 py-3">{{ __('JOB FUNCTION') }}</th>
                <th class="px-3 py-3">{{ __('INDUSTRY') }}</th>
                <th class="px-3 py-3">{{ __('EXPERIENCE') }}</th>
                <th class="px-3 py-3">{{ __('SUBMITTED DATE') }}</th>
                <th class="px-3 py-3">{{ __('STATUS') }}</th>
                <th class="py-3 pl-3 pr-4 text-right">{{ __('ACTIONS') }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-100 dark:divide-surface-gray-7">
              <tr
                v-for="app in applications"
                :key="app.name"
                class="cursor-pointer transition hover:bg-gray-50/60 dark:hover:bg-surface-gray-7/40"
                @click="openApplicationDetail(app.name)"
              >
                <td
                  class="px-4 py-3 font-semibold text-gray-900 dark:text-ink-white"
                >
                  <div>{{ app.applicant_name }}</div>
                  <div class="font-mono text-[10px] font-normal text-gray-400">
                    {{ app.name }}
                  </div>
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ app.email }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ app.phone }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ app.current_location }}
                </td>
                <td
                  class="px-3 py-3 font-medium text-gray-900 dark:text-ink-white"
                >
                  {{ app.preferred_job_function }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ app.preferred_industry }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ app.experience }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-4">
                  {{ formatDate(app.submitted_on || app.creation) }}
                </td>
                <td class="px-3 py-3">
                  <span
                    class="inline-block rounded-full px-2.5 py-0.5 text-[11px] font-semibold"
                    :class="statusBadgeClass(app.application_status)"
                  >
                    {{ app.application_status }}
                  </span>
                </td>
                <td class="py-3 pl-3 pr-4 text-right" @click.stop>
                  <div class="flex items-center justify-end gap-1.5">
                    <a
                      :href="resumeUrl(app.name, true)"
                      target="_blank"
                      rel="noopener noreferrer"
                      class="rounded-lg border border-gray-200 px-2 py-1 text-[11px] font-semibold text-gray-700 hover:bg-gray-50 dark:border-surface-gray-6 dark:text-ink-gray-3"
                    >
                      {{ __('View Resume') }}
                    </a>
                    <a
                      :href="resumeUrl(app.name, false)"
                      class="rounded-lg bg-gray-900 px-2 py-1 text-[11px] font-semibold text-white hover:bg-black dark:bg-white dark:text-gray-900"
                    >
                      {{ __('Download') }}
                    </a>
                  </div>
                </td>
              </tr>
              <tr v-if="!applications.length">
                <td colspan="10" class="py-8 text-center text-xs text-gray-400">
                  {{ __('No candidate applications found.') }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Talent Shortlist Enquiries Table (Smrikaam Workforce) -->
        <div
          v-else-if="workflowType === 'talent_enquiry'"
          class="overflow-x-auto"
        >
          <table class="w-full text-left text-xs">
            <thead
              class="border-y border-slate-200/80 bg-[#f1f5fb] text-[11px] font-bold uppercase tracking-wider text-[#0f172a] dark:border-surface-gray-7 dark:bg-surface-gray-9"
            >
              <tr>
                <th class="px-4 py-3">{{ __('CONTACT NAME') }}</th>
                <th class="px-3 py-3">{{ __('COMPANY') }}</th>
                <th class="px-3 py-3">{{ __('EMAIL') }}</th>
                <th class="px-3 py-3">{{ __('PHONE') }}</th>
                <th class="px-3 py-3">{{ __('HIRING REQUIREMENT') }}</th>
                <th class="px-3 py-3">{{ __('POSITIONS') }}</th>
                <th class="px-3 py-3">{{ __('SKILLS') }}</th>
                <th class="px-3 py-3">{{ __('SUBMITTED') }}</th>
                <th class="px-3 py-3">{{ __('STATUS') }}</th>
                <th class="py-3 pl-3 pr-4 text-right">{{ __('ACTIONS') }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-100 dark:divide-surface-gray-7">
              <tr
                v-for="b in bookings"
                :key="b.name"
                class="cursor-pointer transition hover:bg-gray-50/60 dark:hover:bg-surface-gray-7/40"
                @click="openBookingDetail(b.name)"
              >
                <td
                  class="px-4 py-3 font-semibold text-gray-900 dark:text-ink-white"
                >
                  <div>{{ b.customer_name }}</div>
                  <div class="font-mono text-[10px] font-normal text-gray-400">
                    {{ b.booking_reference || b.name }}
                  </div>
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ b.company_name || '—' }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ b.email }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ b.phone || '—' }}
                </td>
                <td
                  class="px-3 py-3 font-medium text-gray-900 dark:text-ink-white"
                >
                  {{ b.hiring_requirement || b.interested_service || '—' }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ b.positions || '—' }}
                </td>
                <td
                  class="max-w-[180px] truncate px-3 py-3 text-gray-600 dark:text-ink-gray-4"
                >
                  {{ b.skills || '—' }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-4">
                  {{ formatDate(b.submitted_at || b.creation) }}
                </td>
                <td class="px-3 py-3">
                  <span
                    class="inline-block rounded-full px-2.5 py-0.5 text-[11px] font-semibold"
                    :class="statusBadgeClass(b.booking_status)"
                  >
                    {{ b.booking_status }}
                  </span>
                </td>
                <td class="py-3 pl-3 pr-4 text-right" @click.stop>
                  <button
                    type="button"
                    class="rounded-lg p-1 text-gray-400 hover:bg-gray-100 hover:text-gray-700 dark:hover:bg-surface-gray-7"
                    @click="openBookingDetail(b.name)"
                  >
                    <svg
                      class="size-4"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
                      <circle cx="12" cy="12" r="3" />
                    </svg>
                  </button>
                </td>
              </tr>
              <tr v-if="!bookings.length">
                <td colspan="10" class="py-8 text-center text-xs text-gray-400">
                  {{
                    __(
                      'No talent shortlist enquiries found for this website source.',
                    )
                  }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Book a Call Table (Main Websites) -->
        <div v-else class="overflow-x-auto">
          <table class="w-full text-left text-xs">
            <thead
              class="border-y border-slate-200/80 bg-[#f1f5fb] text-[11px] font-bold uppercase tracking-wider text-[#0f172a] dark:border-surface-gray-7 dark:bg-surface-gray-9"
            >
              <tr>
                <th class="py-3 pl-4 pr-2">
                  <input type="checkbox" class="rounded border-gray-300" />
                </th>
                <th class="px-3 py-3">{{ __('CUSTOMER NAME') }}</th>
                <th class="px-3 py-3">{{ __('COMPANY') }}</th>
                <th class="px-3 py-3">{{ __('EMAIL') }}</th>
                <th class="px-3 py-3">{{ __('PHONE') }}</th>
                <th class="px-3 py-3">{{ __('APPOINTMENT DATE') }}</th>
                <th class="px-3 py-3">{{ __('TIME') }}</th>
                <th class="px-3 py-3">{{ __('STATUS') }}</th>
                <th class="py-3 pl-3 pr-4 text-right">{{ __('ACTIONS') }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-100 dark:divide-surface-gray-7">
              <tr
                v-for="b in bookings"
                :key="b.name"
                class="transition hover:bg-gray-50/60 dark:hover:bg-surface-gray-7/40"
              >
                <td class="py-3 pl-4 pr-2">
                  <input type="checkbox" class="rounded border-gray-300" />
                </td>
                <td
                  class="px-3 py-3 font-semibold text-gray-900 dark:text-ink-white"
                >
                  {{ b.customer_name }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ b.company_name || '—' }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ b.email }}
                </td>
                <td class="px-3 py-3 text-gray-600 dark:text-ink-gray-3">
                  {{ b.phone || '—' }}
                </td>
                <td class="px-3 py-3 text-gray-700 dark:text-ink-gray-3">
                  {{ b.appointment_date || '—' }}
                </td>
                <td class="px-3 py-3 text-gray-700 dark:text-ink-gray-3">
                  {{ b.appointment_time || '—' }}
                </td>
                <td class="px-3 py-3">
                  <span
                    class="inline-block rounded-full px-2.5 py-0.5 text-[11px] font-semibold"
                    :class="statusBadgeClass(b.booking_status)"
                  >
                    {{ b.booking_status }}
                  </span>
                </td>
                <td class="py-3 pl-3 pr-4 text-right">
                  <button
                    type="button"
                    class="rounded-lg p-1 text-gray-400 hover:bg-gray-100 hover:text-gray-700 dark:hover:bg-surface-gray-7"
                    @click="openBookingDetail(b.name)"
                  >
                    <svg
                      class="size-4"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
                      <circle cx="12" cy="12" r="3" />
                    </svg>
                  </button>
                </td>
              </tr>
              <tr v-if="!bookings.length">
                <td colspan="9" class="py-8 text-center text-xs text-gray-400">
                  {{ __('No bookings found for this website source.') }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Pagination -->
        <div
          class="flex flex-wrap items-center justify-between gap-3 border-t border-gray-100 p-4 dark:border-surface-gray-7"
        >
          <div class="flex items-center gap-2">
            <button
              v-for="size in [20, 50, 100]"
              :key="size"
              type="button"
              class="rounded-lg px-2.5 py-1 text-xs font-semibold transition"
              :class="
                pageSize === size
                  ? 'bg-[#dbeafe] text-[#1d4ed8] border border-blue-200/70 dark:bg-blue-950 dark:text-blue-300'
                  : 'text-gray-500 hover:bg-gray-100'
              "
              @click="changePageSize(size)"
            >
              {{ size }}
            </button>
          </div>

          <div class="text-xs text-gray-500">
            {{
              workflowType === 'candidate_application'
                ? applications.length + ' of ' + bookingsTotal
                : bookings.length + ' of ' + bookingsTotal
            }}
          </div>
        </div>
      </div>
    </div>

    <!-- Modals -->
    <BookingDetailModal
      v-model="showDetailModal"
      :bookingId="selectedBookingId"
      @updated="fetchData"
    />
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { call } from 'frappe-ui'
import BookingDetailModal from '@/components/Modals/BookingDetailModal.vue'
import { getSourceLogoConfig } from '@/utils/bookingHub'

const route = useRoute()
const router = useRouter()
const sourceId = ref(route.params.sourceId || '')

const source = ref(null)
const bookings = ref([])
const applications = ref([])
const bookingsTotal = ref(0)
const pageSize = ref(20)
const statusFilter = ref('All')
const searchQuery = ref('')
const showDetailModal = ref(false)
const selectedBookingId = ref('')

const workflowType = computed(() => {
  if (source.value?.source_workflow) return source.value.source_workflow
  if (sourceId.value === 'src_smrikaam_workforce') return 'talent_enquiry'
  if (sourceId.value === 'src_smrikaam_workforce_careers')
    return 'candidate_application'
  return 'book_a_call'
})

onMounted(() => {
  fetchData()
})

async function fetchData() {
  await fetchSource()
  if (
    workflowType.value === 'candidate_application' &&
    statusFilter.value === 'All'
  ) {
    statusFilter.value = 'all'
  }
  await fetchRecords()
}

async function fetchSource() {
  try {
    const res = await call('crm.api.booking_hub.get_booking_hub_summary')
    if (res && res.sources) {
      source.value =
        res.sources.find((s) => s.source_id === sourceId.value) || null
    }
  } catch (err) {
    console.error('Error fetching source:', err)
  }
}

async function fetchRecords() {
  if (workflowType.value === 'candidate_application') {
    try {
      const res = await call(
        'crm.api.candidate_application.get_candidate_applications',
        {
          application_status:
            statusFilter.value === 'All' ? 'all' : statusFilter.value,
          search: searchQuery.value,
          page_length: pageSize.value,
          start: 0,
        },
      )
      applications.value = res?.items || []
      bookingsTotal.value = res?.total_count || 0
    } catch (err) {
      console.error('Error fetching candidate applications:', err)
    }
    return
  }

  try {
    const res = await call('crm.api.booking_hub.get_bookings', {
      source_id: workflowType.value === 'talent_enquiry' ? '' : sourceId.value,
      booking_status: statusFilter.value === 'All' ? 'all' : statusFilter.value,
      submission_type:
        workflowType.value === 'talent_enquiry'
          ? 'Talent Shortlist Enquiry'
          : 'Book a Call',
      search: searchQuery.value,
      page_length: pageSize.value,
      start: 0,
    })
    if (res) {
      bookings.value = res.bookings || []
      bookingsTotal.value = res.total_count || 0
    }
  } catch (err) {
    console.error('Error fetching records:', err)
  }
}

let searchTimer = null
function onSearch() {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    fetchRecords()
  }, 300)
}

function changePageSize(size) {
  pageSize.value = size
  fetchRecords()
}

function openBookingDetail(id) {
  selectedBookingId.value = id
  showDetailModal.value = true
}

function openApplicationDetail(id) {
  router.push({
    name: 'CandidateApplicationDetail',
    params: { applicationId: id },
  })
}

function resumeUrl(appId, inline) {
  return `/api/method/crm.api.candidate_application.download_resume?application_id=${encodeURIComponent(
    appId,
  )}&inline=${inline ? 1 : 0}`
}

function formatDate(dt) {
  if (!dt) return '—'
  try {
    return new Date(dt).toLocaleString()
  } catch {
    return dt
  }
}

function statusBadgeClass(status) {
  switch (status) {
    case 'Connected':
    case 'Confirmed':
    case 'Selected':
      return 'bg-emerald-100/90 text-emerald-700 border border-emerald-200/70'
    case 'New':
    case 'Applied':
      return 'bg-[#dbeafe] text-[#1d4ed8] border border-blue-200/70'
    case 'Upcoming':
    case 'Interview':
      return 'bg-sky-50 text-[#0f3d7a] border border-sky-200/60'
    case 'Shortlisted':
      return 'bg-blue-100/80 text-[#0f3d7a]'
    case 'Completed':
      return 'bg-green-100 text-green-800'
    case 'Cancelled':
    case 'Rejected':
    case 'Connection Failed':
      return 'bg-rose-50 text-rose-700'
    case 'Rescheduled':
    case 'Under Review':
      return 'bg-amber-50 text-amber-700'
    default:
      return 'bg-gray-100 text-gray-700'
  }
}

function statusDotClass(status) {
  switch (status) {
    case 'Connected':
      return 'bg-emerald-500'
    case 'Testing':
      return 'bg-blue-500'
    case 'Connection Failed':
      return 'bg-rose-500'
    default:
      return 'bg-amber-500'
  }
}
</script>
