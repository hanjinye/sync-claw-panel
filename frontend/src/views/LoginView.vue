<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";

import { useAuthStore } from "../stores/auth";
import type { LoginType } from "../types";

const authStore = useAuthStore();
const router = useRouter();

const username = ref("");
const password = ref("");
const loginType = ref<LoginType>("admin");
const loading = ref(false);
const errorMessage = ref("");

async function submit() {
  loading.value = true;
  errorMessage.value = "";
  try {
    await authStore.login(username.value, password.value, loginType.value);
    router.push("/dashboard");
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "登录失败";
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="login-page">
    <v-card class="login-card" rounded="xl" elevation="10">
      <v-card-text class="pa-8">
        <div class="text-overline text-medium-emphasis">sync_memery / sync-claw-cloud</div>
        <div class="text-h3 font-weight-black mt-2">管理看板登录</div>
        <div class="text-body-1 mt-2 text-medium-emphasis">
          管理员可查看全部信息，普通用户按 account_id 查看自己的消息记录。
        </div>

        <v-radio-group v-model="loginType" inline class="mt-6">
          <v-radio label="管理员" value="admin" />
          <v-radio label="普通用户" value="user" />
        </v-radio-group>

        <v-text-field v-model="username" label="用户名" variant="outlined" class="mt-2" />
        <v-text-field
          v-model="password"
          label="密码"
          type="password"
          variant="outlined"
        />
        <v-alert
          v-if="errorMessage"
          type="error"
          variant="tonal"
          class="mt-4"
        >
          {{ errorMessage }}
        </v-alert>
        <v-btn
          color="primary"
          block
          size="large"
          class="mt-6"
          :loading="loading"
          @click="submit"
        >
          登录
        </v-btn>
      </v-card-text>
    </v-card>
  </div>
</template>

<style scoped>
.login-page {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 24px;
  background:
    radial-gradient(circle at left top, rgba(249, 115, 22, 0.28), transparent 25%),
    radial-gradient(circle at right bottom, rgba(14, 116, 144, 0.22), transparent 30%),
    linear-gradient(135deg, #0f172a, #1d4ed8 55%, #eff6ff 140%);
}

.login-card {
  width: min(100%, 520px);
}
</style>
