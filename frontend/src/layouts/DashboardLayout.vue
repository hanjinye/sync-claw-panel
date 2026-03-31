<script setup lang="ts">
import { computed } from "vue";
import { useRouter } from "vue-router";

import { useAuthStore } from "../stores/auth";

const authStore = useAuthStore();
const router = useRouter();

const items = computed(() => {
  const common = [
    { title: "总览", to: "/dashboard", icon: "mdi-view-dashboard" },
    { title: "消息记录", to: "/conversations", icon: "mdi-chat-processing" },
  ];
  if (authStore.role === "admin") {
    return [
      ...common,
      { title: "用户管理", to: "/users", icon: "mdi-account-group" },
      { title: "任务管理", to: "/tasks", icon: "mdi-calendar-clock" },
      { title: "记忆管理", to: "/memories", icon: "mdi-brain" },
      { title: "档案文档", to: "/profile-documents", icon: "mdi-file-document-multiple" },
      { title: "同步事件", to: "/profile-sync-events", icon: "mdi-source-merge" },
    ];
  }
  return common;
});

function logout() {
  authStore.logout();
  router.push("/login");
}
</script>

<template>
  <v-layout class="rounded rounded-md">
    <v-navigation-drawer color="surface" width="260">
      <div class="pa-6">
        <div class="text-overline text-medium-emphasis">sync-claw-panel</div>
        <div class="text-h5 font-weight-bold">管理看板</div>
        <div class="mt-3 text-body-2 text-medium-emphasis">
          {{ authStore.user?.display_name }} / {{ authStore.role }}
        </div>
      </div>

      <v-list nav density="comfortable">
        <v-list-item
          v-for="item in items"
          :key="item.to"
          :prepend-icon="item.icon"
          :title="item.title"
          :to="item.to"
          rounded="xl"
        />
      </v-list>
    </v-navigation-drawer>

    <v-main>
      <div class="panel-shell">
        <div class="topbar">
          <div>
            <div class="text-overline text-medium-emphasis">sync_memery</div>
            <div class="text-h4 font-weight-bold">共享记忆管理面板</div>
          </div>
          <v-btn color="primary" variant="flat" @click="logout">退出登录</v-btn>
        </div>
        <router-view />
      </div>
    </v-main>
  </v-layout>
</template>

<style scoped>
.panel-shell {
  min-height: 100vh;
  padding: 28px;
  background:
    radial-gradient(circle at top right, rgba(11, 95, 255, 0.16), transparent 26%),
    linear-gradient(180deg, #eef2ff 0%, #f8fafc 100%);
}

.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}
</style>
