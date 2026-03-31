<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import { apiRequest } from "../api/client";
import PaginationBar from "../components/PaginationBar.vue";
import { useAuthStore } from "../stores/auth";
import type { ManualTaskItem, PaginatedResponse, ScheduledTaskItem } from "../types";

const authStore = useAuthStore();
const tab = ref("manual");

const manualTasks = ref<ManualTaskItem[]>([]);
const manualTotal = ref(0);
const manualPage = ref(1);
const manualPageSize = 10;

const scheduledTasks = ref<ScheduledTaskItem[]>([]);
const scheduledTotal = ref(0);
const scheduledPage = ref(1);
const scheduledPageSize = 10;

const manualForm = ref({
  title: "",
  prompt: "",
  due_at: "",
});

const scheduledForm = ref({
  name: "",
  message: "",
  schedule_kind: "cron",
  cron_expr: "0 9 * * *",
  every_minutes: 60,
  run_at: "",
  tz: "Asia/Shanghai",
});

async function loadManualTasks() {
  const response = await apiRequest<PaginatedResponse>(
    `/admin/tasks/manual?page=${manualPage.value}&page_size=${manualPageSize}`,
    {},
    authStore.token,
  );
  manualTasks.value = response.items as unknown as ManualTaskItem[];
  manualTotal.value = response.total;
}

async function loadScheduledTasks() {
  const response = await apiRequest<PaginatedResponse>(
    `/admin/tasks/scheduled?page=${scheduledPage.value}&page_size=${scheduledPageSize}`,
    {},
    authStore.token,
  );
  scheduledTasks.value = response.items as unknown as ScheduledTaskItem[];
  scheduledTotal.value = response.total;
}

async function createManualTask() {
  await apiRequest("/admin/tasks/manual", {
    method: "POST",
    body: JSON.stringify({
      title: manualForm.value.title,
      prompt: manualForm.value.prompt,
      due_at: manualForm.value.due_at || null,
    }),
  }, authStore.token);
  manualForm.value = { title: "", prompt: "", due_at: "" };
  await loadManualTasks();
}

async function completeManualTask(taskId: string) {
  await apiRequest(`/admin/tasks/manual/${taskId}`, {
    method: "PATCH",
    body: JSON.stringify({ status: "done" }),
  }, authStore.token);
  await loadManualTasks();
}

async function createScheduledTask() {
  await apiRequest("/admin/tasks/scheduled", {
    method: "POST",
    body: JSON.stringify({
      ...scheduledForm.value,
      cron_expr: scheduledForm.value.schedule_kind === "cron" ? scheduledForm.value.cron_expr : null,
      every_minutes: scheduledForm.value.schedule_kind === "every" ? scheduledForm.value.every_minutes : null,
      run_at: scheduledForm.value.schedule_kind === "at" ? scheduledForm.value.run_at : null,
    }),
  }, authStore.token);
  await loadScheduledTasks();
}

function scheduleText(item: ScheduledTaskItem) {
  const schedule = item.schedule || {};
  if (schedule.kind === "cron") return `Cron: ${schedule.expr} (${schedule.tz || "默认时区"})`;
  if (schedule.kind === "every") return `每 ${(Number(schedule.everyMs || 0) / 60000).toFixed(0)} 分钟`;
  if (schedule.kind === "at") return `执行时间：${schedule.at || "-"}`;
  return "未识别调度";
}

function payloadMessage(item: ScheduledTaskItem) {
  const payload = item.payload || {};
  return typeof payload.message === "string" ? payload.message : "未设置消息";
}

onMounted(async () => {
  await Promise.all([loadManualTasks(), loadScheduledTasks()]);
});
</script>

<template>
  <div>
    <v-tabs v-model="tab" color="primary" class="mb-4">
      <v-tab value="manual">任务管理</v-tab>
      <v-tab value="scheduled">定时任务</v-tab>
    </v-tabs>

    <v-window v-model="tab">
      <v-window-item value="manual">
        <v-row>
          <v-col cols="12" lg="4">
            <v-card rounded="xl" elevation="2">
              <v-card-title>新增任务</v-card-title>
              <v-card-text>
                <v-text-field v-model="manualForm.title" label="任务标题" variant="outlined" />
                <v-textarea v-model="manualForm.prompt" label="任务内容" variant="outlined" rows="5" />
                <v-text-field v-model="manualForm.due_at" label="截止时间（可选）" type="datetime-local" variant="outlined" />
                <v-btn color="primary" block @click="createManualTask">创建任务</v-btn>
              </v-card-text>
            </v-card>
          </v-col>

          <v-col cols="12" lg="8">
            <v-row>
              <v-col v-for="item in manualTasks" :key="item.id" cols="12">
                <v-card rounded="xl" elevation="2">
                  <v-card-text>
                    <div class="d-flex justify-space-between ga-4">
                      <div>
                        <div class="text-h6">{{ item.title }}</div>
                        <div class="text-caption text-medium-emphasis">
                          更新时间：{{ new Date(item.updated_at).toLocaleString("zh-CN") }}
                        </div>
                      </div>
                      <v-chip :color="item.status === 'done' ? 'success' : 'warning'" variant="tonal">
                        {{ item.status === "done" ? "已完成" : "待处理" }}
                      </v-chip>
                    </div>
                    <div class="text-body-2 mt-4" style="white-space: pre-wrap;">{{ item.prompt }}</div>
                    <div class="d-flex justify-space-between align-center mt-4">
                      <div class="text-caption text-medium-emphasis">
                        截止时间：{{ item.due_at || "未设置" }}
                      </div>
                      <v-btn
                        v-if="item.status !== 'done'"
                        color="success"
                        variant="flat"
                        @click="completeManualTask(item.id)"
                      >
                        标记完成
                      </v-btn>
                    </div>
                  </v-card-text>
                </v-card>
              </v-col>
            </v-row>
            <PaginationBar v-model:page="manualPage" :page-size="manualPageSize" :total="manualTotal" @update:page="loadManualTasks" />
          </v-col>
        </v-row>
      </v-window-item>

      <v-window-item value="scheduled">
        <v-row>
          <v-col cols="12" lg="4">
            <v-card rounded="xl" elevation="2">
              <v-card-title>新增定时任务</v-card-title>
              <v-card-text>
                <v-text-field v-model="scheduledForm.name" label="任务名称" variant="outlined" />
                <v-textarea v-model="scheduledForm.message" label="执行提示词" variant="outlined" rows="5" />
                <v-select
                  v-model="scheduledForm.schedule_kind"
                  label="调度方式"
                  variant="outlined"
                  :items="[
                    { title: 'Cron 表达式', value: 'cron' },
                    { title: '按分钟重复', value: 'every' },
                    { title: '单次执行', value: 'at' }
                  ]"
                />
                <v-text-field
                  v-if="scheduledForm.schedule_kind === 'cron'"
                  v-model="scheduledForm.cron_expr"
                  label="Cron 表达式"
                  variant="outlined"
                />
                <v-text-field
                  v-if="scheduledForm.schedule_kind === 'every'"
                  v-model="scheduledForm.every_minutes"
                  label="每隔多少分钟"
                  type="number"
                  variant="outlined"
                />
                <v-text-field
                  v-if="scheduledForm.schedule_kind === 'at'"
                  v-model="scheduledForm.run_at"
                  label="执行时间"
                  type="datetime-local"
                  variant="outlined"
                />
                <v-text-field v-model="scheduledForm.tz" label="时区" variant="outlined" />
                <v-btn color="primary" block @click="createScheduledTask">创建定时任务</v-btn>
              </v-card-text>
            </v-card>
          </v-col>

          <v-col cols="12" lg="8">
            <v-row>
              <v-col v-for="item in scheduledTasks" :key="item.id" cols="12">
                <v-card rounded="xl" elevation="2">
                  <v-card-text>
                    <div class="d-flex justify-space-between ga-4">
                      <div>
                        <div class="text-h6">{{ item.name }}</div>
                        <div class="text-caption text-medium-emphasis">
                          {{ scheduleText(item) }}
                        </div>
                      </div>
                      <v-chip :color="item.enabled ? 'success' : 'grey'" variant="tonal">
                        {{ item.enabled ? "已启用" : "已停用" }}
                      </v-chip>
                    </div>
                    <div class="mt-4">
                      <div class="text-overline text-medium-emphasis">执行内容</div>
                      <div class="text-body-2" style="white-space: pre-wrap;">
                        {{ payloadMessage(item) }}
                      </div>
                    </div>
                  </v-card-text>
                </v-card>
              </v-col>
            </v-row>
            <PaginationBar v-model:page="scheduledPage" :page-size="scheduledPageSize" :total="scheduledTotal" @update:page="loadScheduledTasks" />
          </v-col>
        </v-row>
      </v-window-item>
    </v-window>
  </div>
</template>
