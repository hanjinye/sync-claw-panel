<script setup lang="ts">
import { onMounted, ref } from "vue";

import { apiRequest } from "../api/client";
import { useAuthStore } from "../stores/auth";

const authStore = useAuthStore();
const users = ref<Record<string, unknown>[]>([]);
const admins = ref<Record<string, unknown>[]>([]);

const userForm = ref({
  username: "",
  password: "",
  display_name: "",
  account_id: "",
});

const adminForm = ref({
  username: "",
  password: "",
  display_name: "",
});

async function load() {
  users.value = await apiRequest<Record<string, unknown>[]>("/admin/users", {}, authStore.token);
  admins.value = await apiRequest<Record<string, unknown>[]>("/admin/admin-users", {}, authStore.token);
}

async function createUser() {
  await apiRequest("/admin/users", {
    method: "POST",
    body: JSON.stringify(userForm.value),
  }, authStore.token);
  userForm.value = { username: "", password: "", display_name: "", account_id: "" };
  await load();
}

async function createAdmin() {
  await apiRequest("/admin/admin-users", {
    method: "POST",
    body: JSON.stringify(adminForm.value),
  }, authStore.token);
  adminForm.value = { username: "", password: "", display_name: "" };
  await load();
}

onMounted(load);
</script>

<template>
  <v-row>
    <v-col cols="12" lg="6">
      <v-card rounded="xl" elevation="2">
        <v-card-title>新增普通用户</v-card-title>
        <v-card-text>
          <v-text-field v-model="userForm.username" label="用户名" variant="outlined" />
          <v-text-field v-model="userForm.display_name" label="显示名" variant="outlined" />
          <v-text-field v-model="userForm.account_id" label="绑定 account_id" variant="outlined" />
          <v-text-field v-model="userForm.password" label="初始密码" type="password" variant="outlined" />
          <v-btn color="primary" @click="createUser">创建用户</v-btn>
        </v-card-text>
      </v-card>
    </v-col>

    <v-col cols="12" lg="6">
      <v-card rounded="xl" elevation="2">
        <v-card-title>新增管理员</v-card-title>
        <v-card-text>
          <v-text-field v-model="adminForm.username" label="用户名" variant="outlined" />
          <v-text-field v-model="adminForm.display_name" label="显示名" variant="outlined" />
          <v-text-field v-model="adminForm.password" label="初始密码" type="password" variant="outlined" />
          <v-btn color="secondary" @click="createAdmin">创建管理员</v-btn>
        </v-card-text>
      </v-card>
    </v-col>

    <v-col cols="12" lg="6">
      <v-card rounded="xl" elevation="2">
        <v-card-title>普通用户列表</v-card-title>
        <v-table>
          <thead>
            <tr>
              <th>用户名</th>
              <th>显示名</th>
              <th>account_id</th>
              <th>状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in users" :key="String(user.id)">
              <td>{{ user.username }}</td>
              <td>{{ user.display_name }}</td>
              <td>{{ user.account_id }}</td>
              <td>{{ user.is_active ? "启用" : "禁用" }}</td>
            </tr>
          </tbody>
        </v-table>
      </v-card>
    </v-col>

    <v-col cols="12" lg="6">
      <v-card rounded="xl" elevation="2">
        <v-card-title>管理员列表</v-card-title>
        <v-table>
          <thead>
            <tr>
              <th>用户名</th>
              <th>显示名</th>
              <th>状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="admin in admins" :key="String(admin.id)">
              <td>{{ admin.username }}</td>
              <td>{{ admin.display_name }}</td>
              <td>{{ admin.is_active ? "启用" : "禁用" }}</td>
            </tr>
          </tbody>
        </v-table>
      </v-card>
    </v-col>
  </v-row>
</template>
