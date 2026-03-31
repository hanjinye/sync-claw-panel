<script setup lang="ts">
import { onMounted, ref } from "vue";

import { apiRequest } from "../api/client";
import ConversationFeed from "../components/ConversationFeed.vue";
import PaginationBar from "../components/PaginationBar.vue";
import { useAuthStore } from "../stores/auth";
import type { ConversationItem, PaginatedResponse } from "../types";

const authStore = useAuthStore();
const records = ref<ConversationItem[]>([]);
const total = ref(0);
const page = ref(1);
const pageSize = 20;
const loading = ref(false);
const filters = ref({
  account_id: "",
  channel_id: "",
  agent_id: "",
  session_key: "",
});

async function load() {
  loading.value = true;
  const query = new URLSearchParams({
    page: String(page.value),
    page_size: String(pageSize),
  });

  if (authStore.role === "admin" && filters.value.account_id) query.set("account_id", filters.value.account_id);
  if (filters.value.channel_id) query.set("channel_id", filters.value.channel_id);
  if (filters.value.agent_id) query.set("agent_id", filters.value.agent_id);
  if (filters.value.session_key) query.set("session_key", filters.value.session_key);

  const path = authStore.role === "admin" ? "/admin/conversations" : "/user/conversations";
  const response = await apiRequest<PaginatedResponse>(`${path}?${query.toString()}`, {}, authStore.token);
  records.value = response.items as unknown as ConversationItem[];
  total.value = response.total;
  loading.value = false;
}

function handleSearch() {
  page.value = 1;
  void load();
}

function resetFilters() {
  filters.value = {
    account_id: "",
    channel_id: "",
    agent_id: "",
    session_key: "",
  };
  handleSearch();
}

onMounted(load);
</script>

<template>
  <v-card rounded="xl" elevation="2">
    <v-card-title>消息历史</v-card-title>
    <v-card-text>
      <v-row>
        <v-col cols="12" md="3" v-if="authStore.role === 'admin'">
          <v-text-field v-model="filters.account_id" label="账号标识" variant="outlined" />
        </v-col>
        <v-col cols="12" md="3">
          <v-text-field v-model="filters.channel_id" label="渠道标识" variant="outlined" />
        </v-col>
        <v-col cols="12" md="3">
          <v-text-field v-model="filters.agent_id" label="代理标识" variant="outlined" />
        </v-col>
        <v-col cols="12" md="3">
          <v-text-field v-model="filters.session_key" label="会话键" variant="outlined" />
        </v-col>
      </v-row>
      <div class="d-flex ga-3 mb-4 flex-wrap">
        <v-btn color="primary" @click="handleSearch">查询</v-btn>
        <v-btn variant="tonal" @click="resetFilters">重置</v-btn>
      </div>
      <v-progress-linear v-if="loading" indeterminate color="primary" class="mb-4" />
      <ConversationFeed :items="records" />
      <PaginationBar v-model:page="page" :page-size="pageSize" :total="total" @update:page="load" />
    </v-card-text>
  </v-card>
</template>
