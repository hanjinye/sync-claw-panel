<script setup lang="ts">
import type { SyncEventItem } from "../types";

defineProps<{
  items: SyncEventItem[];
}>();

function formatTime(value: string) {
  return new Date(value).toLocaleString("zh-CN");
}

function actionColor(action: string) {
  if (action.includes("updated")) return "primary";
  if (action.includes("wrote")) return "secondary";
  if (action.includes("unchanged")) return "grey";
  return "orange";
}
</script>

<template>
  <div>
    <v-timeline side="end" density="compact" line-thickness="2">
      <v-timeline-item
        v-for="item in items"
        :key="item.id"
        dot-color="primary"
        fill-dot
        size="small"
      >
        <v-card rounded="xl" elevation="2">
          <v-card-text>
            <div class="d-flex justify-space-between align-start ga-4">
              <div>
                <div class="text-subtitle-1 font-weight-bold">{{ item.logical_name }}</div>
                <div class="text-caption text-medium-emphasis">{{ item.doc_key }}</div>
              </div>
              <div class="text-caption text-medium-emphasis">{{ formatTime(item.created_at) }}</div>
            </div>

            <div class="d-flex ga-2 flex-wrap mt-3">
              <v-chip size="small" :color="actionColor(item.local_action)" variant="flat">
                {{ item.local_action }}
              </v-chip>
              <v-chip size="small" :color="item.has_conflict ? 'error' : 'success'" variant="tonal">
                {{ item.has_conflict ? "存在冲突" : "无冲突" }}
              </v-chip>
              <v-chip size="small" :color="item.pushed ? 'success' : 'grey'" variant="tonal">
                {{ item.pushed ? "已推送" : "未推送" }}
              </v-chip>
            </div>

            <div class="text-body-2 mt-3">
              {{ item.summary || "该同步事件没有附带摘要，通常表示由系统自动同步或状态更新触发。" }}
            </div>
          </v-card-text>
        </v-card>
      </v-timeline-item>
    </v-timeline>
  </div>
</template>
