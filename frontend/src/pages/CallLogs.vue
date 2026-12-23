<template>
  <div
    class="flex h-full flex-col overflow-hidden bg-[#f4f7fb] dark:bg-surface-gray-9"
  >
    <!-- Header -->
    <header
      class="border-b border-slate-200/80 bg-white px-5 py-4 sm:px-6 dark:border-outline-gray-7 dark:bg-surface-gray-9"
    >
      <!-- Breadcrumb navigation -->
      <div class="mb-2 flex items-center gap-1.5 text-xs text-[#71829b]">
        <router-link
          to="/dashboard"
          class="flex items-center hover:text-[#102a50] dark:hover:text-ink-gray-3"
        >
          <LucideHome class="size-3.5 text-[#71829b]" />
        </router-link>
        <span>&gt;</span>
        <router-link
          to="/calling/dialpad"
          class="hover:text-[#102a50] dark:hover:text-ink-gray-3"
        >
          {{ __('Calling') }}
        </router-link>
        <span>/</span>
        <span class="font-semibold text-[#102a50] dark:text-ink-white">{{
          __('Call Logs')
        }}</span>
      </div>

      <!-- Main Header Row -->
      <div class="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div class="flex items-center gap-2.5">
            <div
              class="flex size-9 items-center justify-center rounded-xl bg-[#082348] text-white shadow-sm shadow-blue-950/15"
            >
              <PhoneIcon class="size-4" />
            </div>
            <h1
              class="text-xl font-bold tracking-tight text-[#102a50] dark:text-ink-white"
            >
              {{ __('Call Logs') }}
            </h1>
            <span
              v-if="callLogs?.data?.total_count != null"
              class="inline-flex items-center rounded-full bg-[#eef5ff] px-2.5 py-0.5 text-xs font-bold text-[#082348] border border-blue-200/70 dark:bg-surface-gray-8 dark:text-ink-gray-2 dark:border-outline-gray-7"
            >
              {{ callLogs.data.total_count }}
              {{ callLogs.data.total_count === 1 ? __('call') : __('calls') }}
            </span>
          </div>
          <p class="mt-1 text-xs text-[#71829b]">
            {{
              __(
                'Review incoming and outgoing calls, listen to recordings, and follow up with leads or contacts.',
              )
            }}
          </p>
        </div>

        <!-- Header Actions -->
        <div class="flex flex-wrap items-center gap-2.5">
          <CustomActions
            v-if="callLogsListView?.customListActions"
            :actions="callLogsListView.customListActions"
          />
          <button
            type="button"
            class="inline-flex items-center gap-1.5 rounded-xl border border-slate-200/90 bg-white px-3 py-2 text-xs font-semibold text-[#102a50] shadow-2xs transition hover:border-blue-200 hover:bg-[#eef5ff]/60 disabled:opacity-60 dark:border-outline-gray-7 dark:bg-surface-gray-8 dark:text-ink-gray-2"
            :disabled="Boolean(callLogs?.loading)"
            @click="refreshCallLogs"
          >
            <LucideRefreshCw
              class="size-3.5 text-[#082348] dark:text-ink-gray-3"
              :class="{ 'animate-spin': Boolean(callLogs?.loading) }"
            />
            <span>{{ __('Refresh') }}</span>
          </button>
          <button
            type="button"
            class="inline-flex items-center gap-1.5 rounded-xl bg-[#082348] px-4 py-2 text-xs font-semibold text-white shadow-sm shadow-blue-950/20 transition hover:bg-[#0c3164] active:scale-[0.99]"
            @click="createCallLog"
          >
            <LucidePlus class="size-3.5" />
            <span>{{ __('Log Call') }}</span>
          </button>
        </div>
      </div>
    </header>

    <!-- Standard View Controls (columns, sort, saved views, pagination resource) -->
    <div
      class="border-b border-slate-200/70 bg-white/80 dark:border-outline-gray-7 dark:bg-surface-gray-9"
    >
      <ViewControls
        ref="viewControls"
        v-model="callLogs"
        v-model:loadMore="loadMore"
        v-model:resizeColumn="triggerResize"
        v-model:updatedPageCount="updatedPageCount"
        doctype="CRM Call Log"
      />
    </div>

    <!-- Modern Search & Filter Bar -->
    <div class="px-5 pt-4 pb-3 sm:px-6">
      <div
        class="flex flex-wrap items-center gap-2.5 rounded-2xl border border-slate-200/80 bg-white p-3 shadow-sm shadow-blue-900/5 dark:border-outline-gray-7 dark:bg-surface-gray-8"
      >
        <!-- Phone Search -->
        <div
          class="relative flex min-w-[200px] flex-1 items-center rounded-xl border border-slate-200/90 bg-[#f8fafd] px-3 py-1.5 transition focus-within:border-[#082348] focus-within:bg-white dark:border-outline-gray-7 dark:bg-surface-gray-9"
        >
          <LucideSearch class="mr-2 size-3.5 shrink-0 text-[#71829b]" />
          <input
            v-model="quickFilters.phone"
            type="text"
            :placeholder="__('Search by phone number...')"
            class="w-full bg-transparent text-xs font-medium text-[#102a50] placeholder:text-slate-400 focus:outline-none dark:text-ink-white"
            @keydown.enter.prevent="applyQuickFilters"
            @blur="applyQuickFilters"
          />
          <button
            v-if="quickFilters.phone"
            type="button"
            class="ml-1 rounded p-0.5 text-slate-400 hover:text-[#082348]"
            :aria-label="__('Clear search')"
            @click="
              () => {
                quickFilters.phone = ''
                applyQuickFilters()
              }
            "
          >
            <LucideX class="size-3.5" />
          </button>
        </div>

        <!-- Call Direction Segmented Filter -->
        <div
          class="flex items-center rounded-xl border border-slate-200/90 bg-[#f8fafd] p-0.5 dark:border-outline-gray-7 dark:bg-surface-gray-9"
        >
          <button
            v-for="dir in directionOptions"
            :key="dir.value"
            type="button"
            class="rounded-lg px-2.5 py-1 text-xs font-semibold transition"
            :class="
              quickFilters.type === dir.value
                ? 'bg-[#082348] text-white shadow-2xs'
                : 'text-[#71829b] hover:text-[#102a50] dark:hover:text-ink-white'
            "
            @click="
              () => {
                quickFilters.type = dir.value
                applyQuickFilters()
              }
            "
          >
            {{ __(dir.label) }}
          </button>
        </div>

        <!-- Provider Filter -->
        <select
          v-model="quickFilters.telephony_medium"
          class="rounded-xl border px-3 py-1.5 text-xs font-semibold transition focus:border-[#082348] focus:outline-none dark:border-outline-gray-7 dark:bg-surface-gray-9 dark:text-ink-gray-2"
          :class="
            quickFilters.telephony_medium
              ? 'border-[#082348] bg-[#eef5ff] text-[#082348]'
              : 'border-slate-200/90 bg-[#f8fafd] text-[#102a50]'
          "
          @change="applyQuickFilters"
        >
          <option value="">{{ __('All Providers') }}</option>
          <option value="Twilio">Twilio</option>
          <option value="JustCall">JustCall</option>
          <option value="Exotel">Exotel</option>
          <option value="Manual">Manual</option>
        </select>

        <!-- Status Filter -->
        <select
          v-model="quickFilters.status"
          class="rounded-xl border px-3 py-1.5 text-xs font-semibold transition focus:border-[#082348] focus:outline-none dark:border-outline-gray-7 dark:bg-surface-gray-9 dark:text-ink-gray-2"
          :class="
            quickFilters.status
              ? 'border-[#082348] bg-[#eef5ff] text-[#082348]'
              : 'border-slate-200/90 bg-[#f8fafd] text-[#102a50]'
          "
          @change="applyQuickFilters"
        >
          <option value="">{{ __('All Statuses') }}</option>
          <option value="Initiated">{{ __('Initiated') }}</option>
          <option value="Ringing">{{ __('Ringing') }}</option>
          <option value="In Progress">{{ __('In Progress') }}</option>
          <option value="Completed">{{ __('Completed') }}</option>
          <option value="Failed">{{ __('Failed') }}</option>
          <option value="Busy">{{ __('Busy') }}</option>
          <option value="No Answer">{{ __('No Answer') }}</option>
          <option value="Canceled">{{ __('Canceled') }}</option>
        </select>

        <!-- Date Filter -->
        <div
          class="flex items-center gap-1.5 rounded-xl border px-2.5 py-1 text-xs transition focus-within:border-[#082348] dark:border-outline-gray-7 dark:bg-surface-gray-9"
          :class="
            quickFilters.date
              ? 'border-[#082348] bg-[#eef5ff] text-[#082348]'
              : 'border-slate-200/90 bg-[#f8fafd] text-[#102a50]'
          "
        >
          <LucideCalendar class="size-3.5 text-[#71829b]" />
          <input
            v-model="quickFilters.date"
            type="date"
            class="bg-transparent text-xs font-semibold focus:outline-none dark:text-ink-gray-2"
            @change="applyQuickFilters"
          />
        </div>

        <!-- Clear Filters -->
        <button
          v-if="hasQuickFilters"
          type="button"
          class="inline-flex items-center gap-1 rounded-xl border border-slate-200/90 bg-white px-2.5 py-1.5 text-xs font-semibold text-[#082348] transition hover:bg-[#eef5ff]"
          @click="clearQuickFilters"
        >
          <LucideX class="size-3.5" />
          <span>{{ __('Clear') }}</span>
        </button>
      </div>
    </div>

    <!-- Call Logs List Card -->
    <div class="flex-1 min-h-0 px-5 pb-5 sm:px-6 flex flex-col">
      <div
        class="flex flex-1 min-h-0 flex-col overflow-hidden rounded-2xl border border-slate-200/80 bg-white shadow-sm shadow-blue-900/5 dark:border-outline-gray-7 dark:bg-surface-gray-8"
      >
        <!-- Loading State -->
        <div
          v-if="callLogs?.loading && !rows.length"
          class="flex flex-1 flex-col items-center justify-center gap-3 py-16"
        >
          <div
            class="flex size-12 items-center justify-center rounded-2xl bg-[#eef5ff] text-[#082348]"
          >
            <LucideRefreshCw class="size-5 animate-spin" />
          </div>
          <p class="text-xs font-semibold text-[#71829b]">
            {{ __('Loading call logs...') }}
          </p>
        </div>

        <!-- List View -->
        <CallLogsListView
          v-else-if="callLogs.data && rows.length"
          ref="callLogsListView"
          v-model="callLogs.data.page_length_count"
          v-model:list="callLogs"
          :rows="rows"
          :columns="columns"
          :options="{
            showTooltip: false,
            resizeColumn: true,
            rowCount: callLogs.data.row_count,
            totalCount: callLogs.data.total_count,
          }"
          @showCallLog="showCallLog"
          @loadMore="() => loadMore++"
          @columnWidthUpdated="() => triggerResize++"
          @updatePageCount="(count) => (updatedPageCount = count)"
          @applyFilter="(data) => viewControls.applyFilter(data)"
          @applyLikeFilter="(data) => viewControls.applyLikeFilter(data)"
          @likeDoc="(data) => viewControls.likeDoc(data)"
          @selectionsChanged="
            (selections) => viewControls.updateSelections(selections)
          "
        />

        <!-- Empty State -->
        <EmptyState
          v-else-if="callLogs.data && !rows.length"
          name="Call Logs"
          :icon="PhoneIcon"
          :title="__('No call logs yet')"
          :description="
            __(
              'Calls made through Twilio, JustCall or Exotel are logged here, along with calls you log by hand on a lead or deal.',
            )
          "
          :filtered="
            !!Object.keys(callLogs.params?.filters || {}).length ||
            hasQuickFilters
          "
          docsLink="https://docs.frappe.io/crm/call-log"
          @create="createCallLog()"
        />
      </div>
    </div>

    <CallLogDetailModal
      v-model="showCallLogDetailModal"
      v-model:callLog="callLog"
    />
  </div>
</template>

<script setup>
import ViewControls from '@/components/ViewControls.vue'
import CustomActions from '@/components/CustomActions.vue'
import PhoneIcon from '@/components/Icons/PhoneIcon.vue'
import CallLogsListView from '@/components/ListViews/CallLogsListView.vue'
import EmptyState from '@/components/ListViews/EmptyState.vue'
import CallLogDetailModal from '@/components/Modals/CallLogDetailModal.vue'
import LucideHome from '~icons/lucide/home'
import LucideRefreshCw from '~icons/lucide/refresh-cw'
import LucidePlus from '~icons/lucide/plus'
import LucideSearch from '~icons/lucide/search'
import LucideX from '~icons/lucide/x'
import LucideCalendar from '~icons/lucide/calendar'
import { useDoctypeModal } from '@/composables/doctypeModal'
import { getCallLogDetail } from '@/utils/callLog'
import { globalStore } from '@/stores/global'
import { useTelemetry } from '@framework/ui/telemetry'
import { createResource } from 'frappe-ui'
import { computed, ref, onMounted, onBeforeUnmount } from 'vue'

const callLogsListView = ref(null)

// callLogs data is loaded in the ViewControls component
const callLogs = ref({})
const loadMore = ref(1)
const triggerResize = ref(1)
const updatedPageCount = ref(20)
const viewControls = ref(null)
const quickFilters = ref({
  telephony_medium: '',
  type: '',
  status: '',
  phone: '',
  date: '',
})

const directionOptions = [
  { label: 'All', value: '' },
  { label: 'Incoming', value: 'Incoming' },
  { label: 'Outgoing', value: 'Outgoing' },
]

const hasQuickFilters = computed(() =>
  Object.values(quickFilters.value).some((v) => Boolean(v && String(v).trim())),
)

function refreshCallLogs() {
  callLogs.value?.reload?.()
}

function applyQuickFilters() {
  if (!callLogs.value?.params) return
  const nextFilters = { ...(callLogs.value.params.filters || {}) }
  delete nextFilters.telephony_medium
  delete nextFilters.type
  delete nextFilters.status
  delete nextFilters.creation
  delete nextFilters.from

  if (quickFilters.value.telephony_medium) {
    nextFilters.telephony_medium = quickFilters.value.telephony_medium
  }
  if (quickFilters.value.type) {
    nextFilters.type = quickFilters.value.type
  }
  if (quickFilters.value.status) {
    nextFilters.status = quickFilters.value.status
  }
  if (quickFilters.value.phone && quickFilters.value.phone.trim()) {
    nextFilters.from = ['like', `%${quickFilters.value.phone.trim()}%`]
  }
  if (quickFilters.value.date) {
    nextFilters.creation = ['>=', `${quickFilters.value.date} 00:00:00`]
  }

  callLogs.value.params.filters = nextFilters
  callLogs.value.reload?.()
}

function clearQuickFilters() {
  quickFilters.value = {
    telephony_medium: '',
    type: '',
    status: '',
    phone: '',
    date: '',
  }
  applyQuickFilters()
}

const rows = computed(() => {
  if (
    !callLogs.value?.data?.data ||
    !['list', 'group_by'].includes(callLogs.value.data.view_type)
  )
    return []
  return callLogs.value?.data.data.map((callLog) => {
    let _rows = {}
    callLogs.value?.data.rows.forEach((row) => {
      _rows[row] = getCallLogDetail(row, callLog, callLogs.value?.data.columns)
    })
    return _rows
  })
})

const columns = computed(() => {
  let _columns = callLogs.value?.data?.columns || []

  // Set align right for last column
  if (_columns.length) {
    _columns = _columns.map((col, index) => {
      if (index === _columns.length - 1) {
        return { ...col, align: 'right' }
      }
      return col
    })
  }

  return _columns
})

const showCallLogDetailModal = ref(false)
const callLog = ref({})

function showCallLog(name) {
  showCallLogDetailModal.value = true
  callLog.value = createResource({
    url: 'crm.fcrm.doctype.crm_call_log.crm_call_log.get_call_log',
    params: { name },
    cache: ['call_log', name],
    auto: true,
  })
}

const { showModal } = useDoctypeModal()
const { capture } = useTelemetry()

function createCallLog() {
  showModal({
    doctype: 'CRM Call Log',
    title: 'Call Log',
    callbacks: {
      afterInsert: () => {
        capture('call_log_created')
        callLogs.value.reload()
      },
    },
  })
}

const openCallLogFromURL = () => {
  const searchParams = new URLSearchParams(window.location.search)
  const callLogName = searchParams.get('open')

  if (callLogName) {
    showCallLog(callLogName)
    searchParams.delete('open')
    window.history.replaceState(null, '', window.location.pathname)
  }
}

const { $socket } = globalStore()

const handleCallUpdated = () => {
  callLogs.value?.reload?.()
}

onMounted(() => {
  openCallLogFromURL()
  if ($socket) {
    $socket.on('crm:call_updated', handleCallUpdated)
  }
})

onBeforeUnmount(() => {
  if ($socket) {
    $socket.off('crm:call_updated', handleCallUpdated)
  }
})
</script>
