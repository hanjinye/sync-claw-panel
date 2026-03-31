<script setup lang="ts">
import { onMounted, ref } from "vue";

import { apiRequest } from "../api/client";
import { useAuthStore } from "../stores/auth";
import type { PaginatedResponse } from "../types";

const authStore = useAuthStore();
const items = ref<Record<string, unknown>[]>([]);
const docKey = ref("");

async function load() {
  const query = new URLSearchParams({ page: "1", page_size: "20" });
  if (docKey.value) query.set("doc_key", docKey.value);
  const response = await apiRequest<PaginatedResponse>(`/admin/profile-documents?${query.toString()}`, {}, authStore.token);
  items.value = response.items;
}

onMounted(load);
</script>

<template>
  <v-card rounded="xl" elevation="2">
    <v-card-title>档案文档管理</v-card-title>
    <v-card-text>
      <v-row>
        <v-col cols="12" md="4">
          <v-text-field v-model="docKey" label="文档键" variant="outlined" />
        </v-col>
      </v-row>
      <v-btn color="primary" class="mb-4" @click="load">查询</v-btn>
      <v-table>
        <thead>
          <tr>
            <th>文档键</th>
            <th>文档名</th>
            <th>终端</th>
            <th>客户端</th>
            <th>来源路径</th>
            <th>内容</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in items" :key="String(item.id)">
            <td>{{ item.doc_key }}</td>
            <td>{{ item.logical_name }}</td>
            <td>{{ item.terminal }}</td>
            <td>{{ item.client }}</td>
            <td style="max-width: 280px;">{{ item.source_path }}</td>
            <td style="max-width: 520px;">{{ item.content }}</td>
          </tr>
        </tbody>
      </v-table>
    </v-card-text>
  </v-card>
</template>
