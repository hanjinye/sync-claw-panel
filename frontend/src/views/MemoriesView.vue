<script setup lang="ts">
import { onMounted, ref } from "vue";

import { apiRequest } from "../api/client";
import MemoryCardList from "../components/MemoryCardList.vue";
import PaginationBar from "../components/PaginationBar.vue";
import { useAuthStore } from "../stores/auth";
import type { MemoryItem, PaginatedResponse } from "../types";

const authStore = useAuthStore();
const items = ref<MemoryItem[]>([]);
const total = ref(0);
const page = ref(1);
const pageSize = 12;
const loading = ref(false);
const filters = ref({
  category: "",
  scope: "",
  terminal: "",
});

async function load() {
  loading.value = true;
  const query = new URLSearchParams({ page: String(page.value), page_size: String(pageSize) });
  if (filters.value.category) query.set("category", filters.value.category);
  if (filters.value.scope) query.set("scope", filters.value.scope);
  if (filters.value.terminal) query.set("terminal", filters.value.terminal);
  const response = await apiRequest<PaginatedResponse>(`/admin/memories?${query.toString()}`, {}, authStore.token);
  items.value = response.items as unknown as MemoryItem[];
  total.value = response.total;
  loading.value = false;
}

function handleSearch() {
  page.value = 1;
  void load();
}

function resetFilters() {
  filters.value = {
    category: "",
    scope: "",
    terminal: "",
  };
  handleSearch();
}

onMounted(load);
</script>

<template>
  <v-card rounded="xl" elevation="2">
    <v-card-title>记忆管理</v-card-title>
    <v-card-text>
      <v-row>
        <v-col cols="12" md="4">
          <v-text-field v-model="filters.category" label="记忆分类" variant="outlined" />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field v-model="filters.scope" label="作用域" variant="outlined" />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field v-model="filters.terminal" label="终端来源" variant="outlined" />
        </v-col>
      </v-row>
      <div class="d-flex ga-3 mb-4 flex-wrap">
        <v-btn color="primary" @click="handleSearch">查询</v-btn>
        <v-btn variant="tonal" @click="resetFilters">重置</v-btn>
      </div>
      <v-progress-linear v-if="loading" indeterminate color="primary" class="mb-4" />
      <MemoryCardList :items="items" />
      <PaginationBar v-model:page="page" :page-size="pageSize" :total="total" @update:page="load" />
    </v-card-text>
  </v-card>
</template>
