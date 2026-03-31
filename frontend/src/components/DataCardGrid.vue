<script setup lang="ts">
import type { DashboardCard } from "../types";

defineProps<{
  cards: DashboardCard[];
}>();
</script>

<template>
  <v-row>
    <v-col v-for="card in cards" :key="card.label" cols="12" sm="6" lg="4">
      <v-card rounded="xl" elevation="2">
        <v-card-text>
          <div class="text-overline text-medium-emphasis">{{ card.label }}</div>
          <div class="text-h3 font-weight-black mt-2">{{ card.value }}</div>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>
