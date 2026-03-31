<script setup lang="ts">
import { onMounted, ref } from "vue";

import { apiRequest } from "../api/client";
import ConversationFeed from "../components/ConversationFeed.vue";
import DataCardGrid from "../components/DataCardGrid.vue";
import SyncEventFeed from "../components/SyncEventFeed.vue";
import { useAuthStore } from "../stores/auth";
import type { DashboardResponse } from "../types";

const authStore = useAuthStore();
const loading = ref(false);
const data = ref<DashboardResponse>({
  cards: [],
  recent_conversations: [],
  recent_sync_events: [],
});

async function load() {
  loading.value = true;
  const path = authStore.role === "admin" ? "/admin/dashboard" : "/user/dashboard";
  data.value = await apiRequest<DashboardResponse>(path, {}, authStore.token);
  loading.value = false;
}

onMounted(load);
</script>

<template>
  <v-container fluid class="pa-0">
    <v-progress-linear v-if="loading" indeterminate color="primary" class="mb-4" />
    <DataCardGrid :cards="data.cards" />
    <v-row class="mt-2">
      <v-col cols="12" md="6">
        <v-card rounded="xl" elevation="2">
          <v-card-title>最近消息</v-card-title>
          <v-card-text>
            <ConversationFeed :items="data.recent_conversations" compact />
          </v-card-text>
        </v-card>
      </v-col>
      <v-col cols="12" md="6" v-if="authStore.role === 'admin'">
        <v-card rounded="xl" elevation="2">
          <v-card-title>最近同步事件</v-card-title>
          <v-card-text>
            <SyncEventFeed :items="data.recent_sync_events" />
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>
