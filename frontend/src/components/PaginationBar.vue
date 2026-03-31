<script setup lang="ts">
import { computed } from "vue";

const props = defineProps<{
  page: number;
  pageSize: number;
  total: number;
}>();

const emit = defineEmits<{
  "update:page": [number];
}>();

const pageCount = computed(() => Math.max(1, Math.ceil(props.total / props.pageSize)));
</script>

<template>
  <div class="pagination-bar">
    <div class="text-body-2 text-medium-emphasis">
      共 {{ total }} 条，当前第 {{ page }} / {{ pageCount }} 页
    </div>
    <v-pagination
      :model-value="page"
      :length="pageCount"
      density="comfortable"
      rounded="circle"
      @update:model-value="emit('update:page', $event)"
    />
  </div>
</template>

<style scoped>
.pagination-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-top: 20px;
  flex-wrap: wrap;
}
</style>
