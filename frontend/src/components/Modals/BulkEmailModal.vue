<template>
  <Dialog v-model:open="show" :title="__('Bulk Email')" size="xl">
    <template #default>
      <div class="space-y-3.5">
        <!-- Sending Mode Selector -->
        <div
          class="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-outline-gray-1 bg-surface-gray-1 p-2"
        >
          <div class="flex flex-wrap items-center gap-2">
            <button
              type="button"
              class="rounded-lg px-3 py-1.5 text-xs font-semibold transition"
              :class="
                sendingMode === 'template'
                  ? 'bg-surface-white text-ink-gray-9 shadow-sm border border-outline-gray-2'
                  : 'text-ink-gray-6 hover:text-ink-gray-9'
              "
              @click="sendingMode = 'template'"
            >
              {{ __('Use Email Template') }}
            </button>
            <button
              type="button"
              class="rounded-lg px-3 py-1.5 text-xs font-semibold transition"
              :class="
                sendingMode === 'import'
                  ? 'bg-surface-white text-ink-gray-9 shadow-sm border border-outline-gray-2'
                  : 'text-ink-gray-6 hover:text-ink-gray-9'
              "
              @click="sendingMode = 'import'"
            >
              {{ __('Import Personalized Email (Excel / CSV)') }}
            </button>
          </div>
          <span class="text-xs font-medium text-ink-gray-5">
            {{ __('{0} CRM recipient(s) selected', [recipientCount]) }}
          </span>
        </div>

        <!-- Option A: Existing Email Template -->
        <VisualEmailEditor
          v-if="sendingMode === 'template'"
          ref="visualEditorRef"
          v-model:subject="subject"
          v-model:content="content"
          v-model:templateName="selectedTemplate"
          v-model:isBranded="isBranded"
          :recipientCount="recipientCount"
          :sampleRecipient="sampleRecipient"
          :contactName="sampleContactName"
          defaultMode="preview"
        />

        <!-- Option B: Import Personalized Email (Excel / CSV) -->
        <div v-else class="space-y-3">
          <!-- File Upload -->
          <div
            class="rounded-xl border border-dashed border-outline-gray-3 bg-surface-gray-1 p-4"
          >
            <div class="flex flex-wrap items-center justify-between gap-3">
              <div>
                <div class="text-xs font-semibold text-ink-gray-8">
                  {{
                    importedFileName ||
                    __('Upload Excel (.xlsx, .xls) or CSV (.csv) file')
                  }}
                </div>
                <div class="mt-0.5 text-[11px] text-ink-gray-5">
                  {{
                    __(
                      'Required columns: Email Address, Subject, Email Content',
                    )
                  }}
                </div>
              </div>
              <div class="flex items-center gap-2">
                <input
                  ref="fileInputRef"
                  type="file"
                  accept=".xlsx,.xls,.csv"
                  class="hidden"
                  @change="onImportFileSelected"
                />
                <Button
                  variant="outline"
                  size="sm"
                  :label="
                    importedFileName ? __('Replace File') : __('Choose File')
                  "
                  :loading="parsingImport"
                  @click="fileInputRef?.click()"
                />
              </div>
            </div>
          </div>

          <!-- Column Mapping -->
          <div
            v-if="importHeaders.length"
            class="grid grid-cols-1 gap-3 rounded-xl border border-outline-gray-1 bg-surface-white p-3 sm:grid-cols-3"
          >
            <div>
              <label
                class="mb-1 block text-[11px] font-semibold text-ink-gray-6"
              >
                {{ __('Email Column *') }}
              </label>
              <select
                v-model="columnMap.email"
                class="w-full rounded-lg border border-outline-gray-2 bg-surface-white px-2.5 py-1.5 text-xs text-ink-gray-9"
                @change="refreshImportPreview"
              >
                <option v-for="h in importHeaders" :key="h" :value="h">
                  {{ h }}
                </option>
              </select>
            </div>
            <div>
              <label
                class="mb-1 block text-[11px] font-semibold text-ink-gray-6"
              >
                {{ __('Subject Column *') }}
              </label>
              <select
                v-model="columnMap.subject"
                class="w-full rounded-lg border border-outline-gray-2 bg-surface-white px-2.5 py-1.5 text-xs text-ink-gray-9"
                @change="refreshImportPreview"
              >
                <option v-for="h in importHeaders" :key="h" :value="h">
                  {{ h }}
                </option>
              </select>
            </div>
            <div>
              <label
                class="mb-1 block text-[11px] font-semibold text-ink-gray-6"
              >
                {{ __('Content Column *') }}
              </label>
              <select
                v-model="columnMap.content"
                class="w-full rounded-lg border border-outline-gray-2 bg-surface-white px-2.5 py-1.5 text-xs text-ink-gray-9"
                @change="refreshImportPreview"
              >
                <option v-for="h in importHeaders" :key="h" :value="h">
                  {{ h }}
                </option>
              </select>
            </div>
          </div>

          <!-- Summary Stats -->
          <div
            v-if="importSummary"
            class="grid grid-cols-2 gap-2 text-xs sm:grid-cols-5"
          >
            <div
              class="rounded-lg border border-outline-gray-1 bg-surface-gray-1 p-2"
            >
              <div class="text-[10px] text-ink-gray-5">
                {{ __('CRM Selected') }}
              </div>
              <div class="font-bold text-ink-gray-9">
                {{ importSummary.total_crm_selected }}
              </div>
            </div>
            <div
              class="rounded-lg border border-emerald-200 bg-emerald-50/70 p-2"
            >
              <div class="text-[10px] text-emerald-700">
                {{ __('Matched (Send)') }}
              </div>
              <div class="font-bold text-emerald-800">
                {{ importSummary.matched_count }}
              </div>
            </div>
            <div class="rounded-lg border border-amber-200 bg-amber-50/70 p-2">
              <div class="text-[10px] text-amber-700">
                {{ __('Not in File') }}
              </div>
              <div class="font-bold text-amber-800">
                {{ importSummary.skipped_not_in_file }}
              </div>
            </div>
            <div
              class="rounded-lg border border-outline-gray-1 bg-surface-gray-1 p-2"
            >
              <div class="text-[10px] text-ink-gray-5">
                {{ __('Duplicates') }}
              </div>
              <div class="font-bold text-ink-gray-8">
                {{ importSummary.skipped_duplicate }}
              </div>
            </div>
            <div class="rounded-lg border border-rose-200 bg-rose-50/70 p-2">
              <div class="text-[10px] text-rose-700">
                {{ __('Invalid Rows') }}
              </div>
              <div class="font-bold text-rose-800">
                {{ importSummary.invalid_rows_count }}
              </div>
            </div>
          </div>

          <!-- Per-Recipient Preview -->
          <div
            v-if="matchedPreview.length"
            class="rounded-xl border border-outline-gray-2 bg-surface-white"
          >
            <div
              class="flex items-center justify-between border-b border-outline-gray-1 px-3.5 py-2 text-xs"
            >
              <div class="font-semibold text-ink-gray-8">
                {{ __('Preview Personalized Email') }}
              </div>
              <div class="flex items-center gap-2">
                <button
                  type="button"
                  :disabled="previewIndex <= 0"
                  class="rounded border border-outline-gray-2 px-2 py-0.5 text-xs disabled:opacity-40"
                  @click="previewIndex -= 1"
                >
                  ←
                </button>
                <span class="text-[11px] font-medium text-ink-gray-6">
                  {{ previewIndex + 1 }} / {{ matchedPreview.length }}
                </span>
                <button
                  type="button"
                  :disabled="previewIndex >= matchedPreview.length - 1"
                  class="rounded border border-outline-gray-2 px-2 py-0.5 text-xs disabled:opacity-40"
                  @click="previewIndex += 1"
                >
                  →
                </button>
              </div>
            </div>

            <div v-if="activePreviewItem" class="space-y-2 p-3.5 text-xs">
              <div
                class="flex flex-wrap gap-4 border-b border-outline-gray-1 pb-2"
              >
                <div>
                  <span class="font-semibold text-ink-gray-5"
                    >{{ __('To:') }}
                  </span>
                  <span class="font-medium text-ink-gray-9">{{
                    activePreviewItem.email
                  }}</span>
                </div>
                <div>
                  <span class="font-semibold text-ink-gray-5"
                    >{{ __('Subject:') }}
                  </span>
                  <span class="font-medium text-ink-gray-9">{{
                    activePreviewItem.subject
                  }}</span>
                </div>
              </div>
              <div
                class="max-h-56 overflow-y-auto rounded-lg bg-surface-gray-1 p-3 text-xs text-ink-gray-9"
                v-html="activePreviewItem.content_with_signature"
              />
            </div>
          </div>

          <div
            v-if="importSummary"
            class="rounded-lg border border-blue-100 bg-blue-50/70 px-3 py-2 text-[11px] text-blue-800"
          >
            {{
              __(
                'Strict matching active: only recipients selected in CRM AND present in the imported file will receive their personalized email with your CRM signature.',
              )
            }}
          </div>
        </div>

        <!-- Error Message -->
        <div v-if="errorMsg" class="text-xs font-medium text-ink-red-3">
          {{ errorMsg }}
        </div>
      </div>
    </template>

    <template #actions>
      <div class="flex items-center justify-between w-full">
        <div class="flex items-center gap-2">
          <template v-if="sendingMode === 'template'">
            <Button
              v-if="visualEditorRef?.activeMode === 'edit'"
              variant="outline"
              size="sm"
              iconLeft="lucide-eye"
              :label="__('Preview with Sample Data')"
              @click="visualEditorRef?.switchToPreview()"
            />
            <Button
              v-else
              variant="outline"
              size="sm"
              iconLeft="lucide-pen"
              :label="__('Edit Content')"
              @click="visualEditorRef && (visualEditorRef.activeMode = 'edit')"
            />
          </template>
        </div>

        <div class="flex items-center gap-2">
          <Button
            variant="subtle"
            :label="__('Cancel')"
            :disabled="sending"
            @click="show = false"
          />
          <Button
            v-if="sendingMode === 'template'"
            variant="solid"
            iconLeft="lucide-send"
            :label="__('Send to {0} Recipients', [recipientCount])"
            :loading="sending"
            :disabled="sending"
            @click="submitBulkEmail"
          />
          <Button
            v-else
            variant="solid"
            iconLeft="lucide-send"
            :label="
              __('Send to {0} Matched Recipients', [
                importSummary?.matched_count || 0,
              ])
            "
            :loading="sending"
            :disabled="
              sending || parsingImport || !(importSummary?.matched_count > 0)
            "
            @click="submitPersonalizedBulkEmail"
          />
        </div>
      </div>
    </template>
  </Dialog>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { Dialog, Button, call, toast } from 'frappe-ui'
import VisualEmailEditor from '@/components/VisualEmailEditor.vue'

const props = defineProps({
  doctype: { type: String, default: 'Contact' },
  selectedValues: { type: [Array, Set], default: () => [] },
})

const emit = defineEmits(['reload'])
const show = defineModel({ type: Boolean, default: false })

const sendingMode = ref('template')
const visualEditorRef = ref(null)
const subject = ref('')
const content = ref('')
const selectedTemplate = ref('Demo')
const isBranded = ref(true)
const sending = ref(false)
const errorMsg = ref('')

// Option B: Personalized Import state
const fileInputRef = ref(null)
const importedFileName = ref('')
const importedFileB64 = ref('')
const parsingImport = ref(false)
const importToken = ref('')
const importHeaders = ref([])
const columnMap = reactive({ email: '', subject: '', content: '' })
const importSummary = ref(null)
const matchedPreview = ref([])
const previewIndex = ref(0)
const activePreviewItem = computed(
  () => matchedPreview.value[previewIndex.value] || null,
)

const sampleRecipient = ref({
  full_name: 'Alex Morgan',
  first_name: 'Alex',
  organization: 'Acme Corp',
  email: 'alex.morgan@example.com',
})

const recipientCount = computed(() => {
  if (Array.isArray(props.selectedValues)) {
    return props.selectedValues.length
  }
  if (props.selectedValues && typeof props.selectedValues.size === 'number') {
    return props.selectedValues.size
  }
  return 0
})

const sampleContactName = computed(() => {
  if (Array.isArray(props.selectedValues) && props.selectedValues.length) {
    return props.selectedValues[0]
  }
  if (
    props.selectedValues &&
    typeof props.selectedValues[Symbol.iterator] === 'function'
  ) {
    for (const val of props.selectedValues) {
      return val
    }
  }
  return null
})

onMounted(async () => {
  // If there's a selected recipient, resolve sample data
  const sampleName = sampleContactName.value
  if (sampleName && props.doctype === 'Contact') {
    try {
      const contactDoc = await call('frappe.client.get', {
        doctype: 'Contact',
        name: sampleName,
      })
      if (contactDoc) {
        sampleRecipient.value = {
          full_name:
            contactDoc.full_name ||
            `${contactDoc.first_name || ''} ${contactDoc.last_name || ''}`.trim() ||
            sampleName,
          first_name:
            contactDoc.first_name ||
            contactDoc.full_name?.split(' ')[0] ||
            'there',
          organization: contactDoc.company_name || 'Organization',
          email:
            contactDoc.email_id ||
            contactDoc.email_ids?.[0]?.email_id ||
            'recipient@example.com',
        }
      }
    } catch (e) {
      // Keep default sample recipient
    }
  }
})

async function submitBulkEmail() {
  if (sending.value) return
  errorMsg.value = ''
  if (!subject.value.trim()) {
    errorMsg.value = __('Please enter an email subject.')
    return
  }
  if (!content.value.trim() || content.value.trim() === '<p></p>') {
    errorMsg.value = __('Please enter an email message.')
    return
  }

  const items = Array.isArray(props.selectedValues)
    ? props.selectedValues
    : Array.from(props.selectedValues || [])

  if (!items.length) {
    errorMsg.value = __('No recipients selected.')
    return
  }

  sending.value = true
  try {
    const res = await call('crm.api.daily_allocation.send_bulk_email', {
      doctype: props.doctype,
      names: items,
      subject: subject.value.trim(),
      content: content.value.trim(),
      template_name: selectedTemplate.value || null,
      is_branded: isBranded.value,
    })

    if (res.queued && res.job_token) {
      toast.info(
        __(
          'Bulk email queued for {0} recipient(s). Processing in background...',
          [res.total || items.length],
        ),
      )
      pollBulkEmailJob(res.job_token)
      show.value = false
      emit('reload')
      return
    }

    if (res.sent > 0) {
      toast.success(
        __('Successfully sent email to {0} recipient(s).', [res.sent]),
      )
    }
    if (res.skipped > 0) {
      toast.warning(
        __('Skipped {0} recipient(s) (missing/invalid or duplicate email).', [
          res.skipped,
        ]),
      )
    }
    if (res.failed > 0) {
      toast.error(__('{0} recipient(s) failed to queue.', [res.failed]))
    }
    show.value = false
    emit('reload')
  } catch (err) {
    console.error('Bulk email error:', err)
    errorMsg.value = err.message || __('Failed to send bulk email.')
  } finally {
    sending.value = false
  }
}

function getSelectedItemsList() {
  return Array.isArray(props.selectedValues)
    ? props.selectedValues
    : Array.from(props.selectedValues || [])
}

function readFileAsBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(String(reader.result || ''))
    reader.onerror = () => reject(new Error('Failed to read file'))
    reader.readAsDataURL(file)
  })
}

async function onImportFileSelected(event) {
  const file = event?.target?.files?.[0]
  if (!file) return
  errorMsg.value = ''
  importedFileName.value = file.name
  try {
    importedFileB64.value = await readFileAsBase64(file)
    await refreshImportPreview(true)
  } catch (err) {
    errorMsg.value = err?.message || __('Failed to read uploaded file.')
  }
}

async function refreshImportPreview(resetMap = false) {
  if (!importedFileB64.value || !importedFileName.value) return
  const items = getSelectedItemsList()
  if (!items.length) {
    errorMsg.value = __('No CRM recipients selected.')
    return
  }

  parsingImport.value = true
  errorMsg.value = ''
  try {
    const res = await call(
      'crm.api.daily_allocation.preview_personalized_bulk_email',
      {
        doctype: props.doctype,
        names: items,
        file_content_b64: importedFileB64.value,
        filename: importedFileName.value,
        column_map: resetMap ? null : JSON.stringify(columnMap),
      },
    )
    importToken.value = res?.import_token || ''
    importHeaders.value = res?.headers || []
    if (res?.column_map) {
      columnMap.email = res.column_map.email || ''
      columnMap.subject = res.column_map.subject || ''
      columnMap.content = res.column_map.content || ''
    }
    importSummary.value = res?.summary || null
    matchedPreview.value = res?.matched_preview || []
    previewIndex.value = 0
  } catch (err) {
    importToken.value = ''
    importSummary.value = null
    matchedPreview.value = []
    errorMsg.value =
      err?.messages?.[0] ||
      err?.message ||
      __('Failed to validate imported file.')
  } finally {
    parsingImport.value = false
  }
}

async function submitPersonalizedBulkEmail() {
  if (sending.value) return
  errorMsg.value = ''
  const items = getSelectedItemsList()
  if (!items.length) {
    errorMsg.value = __('No CRM recipients selected.')
    return
  }
  if (!importToken.value && !importedFileB64.value) {
    errorMsg.value = __('Please upload and preview an Excel or CSV file first.')
    return
  }

  sending.value = true
  const requestId = `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`
  try {
    const res = await call(
      'crm.api.daily_allocation.send_personalized_bulk_email',
      {
        doctype: props.doctype,
        names: items,
        import_token: importToken.value || null,
        request_id: requestId,
      },
    )

    if (res?.duplicate) {
      return
    }

    if (res.queued && res.job_token) {
      toast.info(
        __('Personalized bulk email queued for {0} matched recipient(s)...', [
          res.total || 0,
        ]),
      )
      pollBulkEmailJob(res.job_token)
      show.value = false
      emit('reload')
      return
    }

    if (res.sent > 0) {
      toast.success(
        __('Successfully sent personalized email to {0} recipient(s).', [
          res.sent,
        ]),
      )
    }
    if (res.skipped > 0) {
      toast.warning(
        __(
          'Skipped {0} recipient(s) (not in file, duplicate, or invalid email).',
          [res.skipped],
        ),
      )
    }
    if (res.failed > 0) {
      toast.error(__('{0} recipient(s) failed to queue.', [res.failed]))
    }
    show.value = false
    emit('reload')
  } catch (err) {
    console.error('Personalized bulk email error:', err)
    errorMsg.value =
      err?.messages?.[0] ||
      err?.message ||
      __('Failed to send personalized bulk email.')
  } finally {
    sending.value = false
  }
}

function pollBulkEmailJob(jobToken) {
  let attempts = 0
  const maxAttempts = 120
  const timer = setInterval(async () => {
    attempts += 1
    if (attempts > maxAttempts) {
      clearInterval(timer)
      return
    }
    try {
      const status = await call(
        'crm.api.daily_allocation.get_bulk_email_status',
        { job_token: jobToken },
      )
      if (status?.done) {
        clearInterval(timer)
        if (status.sent > 0) {
          toast.success(__('Bulk email finished: {0} queued.', [status.sent]))
        }
        if (status.skipped > 0) {
          toast.warning(
            __('Skipped {0} recipient(s) (missing/invalid/duplicate email).', [
              status.skipped,
            ]),
          )
        }
        if (status.failed > 0) {
          toast.error(__('{0} recipient(s) failed.', [status.failed]))
        }
        emit('reload')
      }
    } catch {
      clearInterval(timer)
    }
  }, 2500)
}
</script>
