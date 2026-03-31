<script setup lang="ts">
defineProps<{
  title: string;
  items: Record<string, unknown>[];
}>();

function formatValue(value: unknown) {
  if (value === null || value === undefined) return "-";
  if (typeof value === "object") return JSON.stringify(value, null, 2);
  return String(value);
}
</script>

<template>
  <v-card rounded="xl" elevation="2">
    <v-card-title>{{ title }}</v-card-title>
    <v-divider />
    <v-table>
      <tbody>
        <tr v-for="(item, index) in items" :key="index">
          <td class="font-weight-bold" style="width: 220px;">{{ item.label || item.id || index + 1 }}</td>
          <td>
            <pre class="table-pre">{{ formatValue(item) }}</pre>
          </td>
        </tr>
      </tbody>
    </v-table>
  </v-card>
</template>

<style scoped>
.table-pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
  font-family: inherit;
}
</style>
