import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Dev szerver: a /api hívásokat a helyi API-ra proxyzzuk (localhost:8000).
// Éles: nginx proxyzza a /api-t (lásd nginx.conf), a frontend relatív /api-t hív.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});
