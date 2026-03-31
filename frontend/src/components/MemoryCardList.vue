<script setup lang="ts">
import type { MemoryItem } from "../types";

defineProps<{
  items: MemoryItem[];
}>();

function formatTime(value: string) {
  return new Date(value).toLocaleString("zh-CN");
}

function memoryTitle(item: MemoryItem) {
  if (item.metadata && typeof item.metadata === "object") {
    const metadata = item.metadata as Record<string, unknown>;
    return String(
      metadata.l0_abstract ||
      metadata.name ||
      metadata.fact_key ||
      item.text.slice(0, 40),
    );
  }
  return item.text.slice(0, 40);
}

function memoryLayer(item: MemoryItem) {
  if (item.metadata && typeof item.metadata === "object") {
    return String((item.metadata as Record<string, unknown>).memory_layer || (item.metadata as Record<string, unknown>).tier || "未标记");
  }
  return "未标记";
}
</script>

<template>
  <v-row>
    <v-col v-for="item in items" :key="item.id" cols="12" lg="6">
      <v-card rounded="xl" elevation="2" class="fill-height">
        <v-card-text>
          <div class="d-flex justify-space-between ga-4">
            <div>
              <div class="text-subtitle-1 font-weight-bold">{{ memoryTitle(item) }}</div>
              <div class="text-caption text-medium-emphasis">
                {{ formatTime(item.created_at) }}
              </div>
            </div>
            <v-chip color="primary" variant="tonal">{{ item.category }}</v-chip>
          </div>

          <div class="d-flex ga-2 flex-wrap mt-3">
            <v-chip size="small" variant="tonal" color="secondary">{{ item.scope }}</v-chip>
            <v-chip size="small" variant="tonal" color="orange">{{ memoryLayer(item) }}</v-chip>
            <v-chip size="small" variant="tonal" color="success">重要度 {{ item.importance }}</v-chip>
          </div>

          <div class="text-body-2 mt-4 memory-body">{{ item.text }}</div>

          <v-expansion-panels class="mt-4" variant="accordion">
            <v-expansion-panel title="查看元数据">
              <v-expansion-panel-text>
                <pre class="metadata-pre">{{ JSON.stringify(item.metadata || {}, null, 2) }}</pre>
              </v-expansion-panel-text>
            </v-expansion-panel>
          </v-expansion-panels>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<style scoped>
.memory-body {
  white-space: pre-wrap;
  line-height: 1.7;
}

.metadata-pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
}
</style>
