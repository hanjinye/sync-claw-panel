<script setup lang="ts">
import type { ConversationItem } from "../types";

defineProps<{
  items: ConversationItem[];
  compact?: boolean;
}>();

function formatTime(value: string) {
  return new Date(value).toLocaleString("zh-CN");
}
</script>

<template>
  <div class="feed">
    <v-card
      v-for="item in items"
      :key="item.id"
      rounded="xl"
      elevation="2"
      class="mb-4"
    >
      <v-card-text>
        <div class="feed-header">
          <div class="feed-title">
            <div class="text-subtitle-1 font-weight-bold">
              {{ item.account_id || "未绑定账号" }}
            </div>
            <div class="text-caption text-medium-emphasis">
              {{ item.channel_id || "未标记渠道" }} / {{ item.participant }}
            </div>
          </div>
          <div class="text-caption text-medium-emphasis">{{ formatTime(item.created_at) }}</div>
        </div>

        <div class="chip-row mt-3">
          <v-chip size="small" variant="tonal" color="primary">消息 #{{ item.id }}</v-chip>
          <v-chip size="small" variant="tonal" color="secondary">{{ item.agent_id || "默认代理" }}</v-chip>
          <v-chip size="small" variant="tonal" color="orange">{{ item.session_key || "无会话键" }}</v-chip>
        </div>

        <div class="message-block mt-4">
          <div class="message-label">用户问题</div>
          <div class="message-content question">{{ item.question }}</div>
        </div>

        <div class="message-block mt-4">
          <div class="message-label">系统回复</div>
          <div class="message-content reply">{{ item.reply }}</div>
        </div>
      </v-card-text>
    </v-card>
  </div>
</template>

<style scoped>
.feed-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
}

.chip-row {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.message-label {
  font-size: 12px;
  text-transform: uppercase;
  color: rgba(15, 23, 42, 0.6);
  margin-bottom: 8px;
}

.message-content {
  white-space: pre-wrap;
  line-height: 1.7;
  padding: 14px 16px;
  border-radius: 18px;
}

.question {
  background: rgba(11, 95, 255, 0.08);
  border: 1px solid rgba(11, 95, 255, 0.18);
}

.reply {
  background: rgba(14, 116, 144, 0.08);
  border: 1px solid rgba(14, 116, 144, 0.18);
}
</style>
