<script setup lang="ts">
import { onMounted, ref } from "vue";

import { apiRequest } from "../api/client";
import { useAuthStore } from "../stores/auth";
import type { PaginatedResponse } from "../types";

const authStore = useAuthStore();
const items = ref<Record<string, unknown>[]>([]);
const filters = ref({
  doc_key: "",
  has_conflict: "",
});

async function load() {
  const query = new URLSearchParams({ page: "1", page_size: "20" });
  if (filters.value.doc_key) query.set("doc_key", filters.value.doc_key);
  if (filters.value.has_conflict) query.set("has_conflict", filters.value.has_conflict);
  const response = await apiRequest<PaginatedResponse>(`/admin/profile-sync-events?${query.toString()}`, {}, authStore.token);
  items.value = response.items;
}

onMounted(load);
</script>

<template>
  <v-card rounded="xl" elevation="2">
    <v-card-title>同步事件</v-card-title>
    <v-card-text>
      <v-row>
        <v-col cols="12" md="4">
          <v-text-field v-model="filters.doc_key" label="文档键" variant="outlined" />
        </v-col>
        <v-col cols="12" md="4">
          <v-select
            v-model="filters.has_conflict"
            label="冲突状态"
            variant="outlined"
            :items="[
              { title: '全部', value: '' },
              { title: '有冲突', value: 'true' },
              { title: '无冲突', value: 'false' }
            ]"
          />
        </v-col>
      </v-row>
      <v-btn color="primary" class="mb-4" @click="load">查询</v-btn>
      <v-table>
        <thead>
          <tr>
            <th>文档键</th>
            <th>文档名</th>
            <th>本地动作</th>
            <th>冲突</th>
            <th>已推送</th>
            <th>摘要</th>
            <th>时间</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in items" :key="String(item.id)">
            <td>{{ item.doc_key }}</td>
            <td>{{ item.logical_name }}</td>
            <td>{{ item.local_action }}</td>
            <td>{{ item.has_conflict ? "是" : "否" }}</td>
            <td>{{ item.pushed ? "是" : "否" }}</td>
            <td style="max-width: 320px;">{{ item.summary || "-" }}</td>
            <td>{{ item.created_at }}</td>
          </tr>
        </tbody>
      </v-table>
    </v-card-text>
  </v-card>
</template>
