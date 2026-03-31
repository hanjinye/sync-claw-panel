import { createRouter, createWebHistory } from "vue-router";

import { useAuthStore } from "../stores/auth";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/login",
      name: "login",
      component: () => import("../views/LoginView.vue"),
    },
    {
      path: "/",
      component: () => import("../layouts/DashboardLayout.vue"),
      meta: { requiresAuth: true },
      children: [
        { path: "", redirect: "/dashboard" },
        {
          path: "/dashboard",
          name: "dashboard",
          component: () => import("../views/DashboardView.vue"),
        },
        {
          path: "/users",
          name: "users",
          component: () => import("../views/UsersView.vue"),
          meta: { adminOnly: true },
        },
        {
          path: "/conversations",
          name: "conversations",
          component: () => import("../views/ConversationsView.vue"),
        },
        {
          path: "/memories",
          name: "memories",
          component: () => import("../views/MemoriesView.vue"),
          meta: { adminOnly: true },
        },
        {
          path: "/profile-documents",
          name: "profile-documents",
          component: () => import("../views/ProfileDocumentsView.vue"),
          meta: { adminOnly: true },
        },
        {
          path: "/profile-sync-events",
          name: "profile-sync-events",
          component: () => import("../views/ProfileSyncEventsView.vue"),
          meta: { adminOnly: true },
        },
        {
          path: "/tasks",
          name: "tasks",
          component: () => import("../views/TasksView.vue"),
          meta: { adminOnly: true },
        },
      ],
    },
  ],
});

router.beforeEach(async (to) => {
  const auth = useAuthStore();
  if (!auth.token) {
    auth.hydrate();
  }

  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: "login" };
  }

  if (to.name === "login" && auth.isAuthenticated) {
    return { name: "dashboard" };
  }

  if (to.meta.adminOnly && auth.role !== "admin") {
    return { name: "dashboard" };
  }

  return true;
});

export default router;
