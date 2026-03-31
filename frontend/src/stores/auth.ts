import { defineStore } from "pinia";

import { apiRequest } from "../api/client";
import type { AuthUser, LoginType } from "../types";

interface AuthState {
  token: string | null;
  role: LoginType | null;
  user: AuthUser | null;
}

interface TokenResponse {
  access_token: string;
  token_type: string;
  role: LoginType;
}

const STORAGE_KEY = "sync-claw-panel-auth";

export const useAuthStore = defineStore("auth", {
  state: (): AuthState => ({
    token: null,
    role: null,
    user: null,
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token),
  },
  actions: {
    hydrate() {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return;
      const parsed = JSON.parse(raw) as AuthState;
      this.token = parsed.token;
      this.role = parsed.role;
      this.user = parsed.user;
    },
    persist() {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({
          token: this.token,
          role: this.role,
          user: this.user,
        }),
      );
    },
    async login(username: string, password: string, loginType: LoginType) {
      const tokenResponse = await apiRequest<TokenResponse>("/auth/login", {
        method: "POST",
        body: JSON.stringify({
          username,
          password,
          login_type: loginType,
        }),
      });
      this.token = tokenResponse.access_token;
      this.role = tokenResponse.role;
      await this.fetchMe();
      this.persist();
    },
    async fetchMe() {
      if (!this.token) return;
      this.user = await apiRequest<AuthUser>("/auth/me", {}, this.token);
      this.persist();
    },
    logout() {
      this.token = null;
      this.role = null;
      this.user = null;
      localStorage.removeItem(STORAGE_KEY);
    },
  },
});
