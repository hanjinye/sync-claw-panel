import "vuetify/styles";
import { createVuetify } from "vuetify";

export default createVuetify({
  theme: {
    defaultTheme: "syncClawTheme",
    themes: {
      syncClawTheme: {
        dark: false,
        colors: {
          primary: "#0b5fff",
          secondary: "#0e7490",
          accent: "#f97316",
          surface: "#f6f7fb",
          background: "#eef2ff",
          success: "#15803d",
          warning: "#d97706",
          error: "#dc2626",
        },
      },
    },
  },
});
