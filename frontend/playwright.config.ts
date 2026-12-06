import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  use: { baseURL: "http://127.0.0.1:15173" },
  webServer: [
    {
      command: "uv run --directory ../backend --locked python ../frontend/e2e/serve.py",
      url: "http://127.0.0.1:18000/api/health",
    },
    {
      command: "npm run dev -- --host 127.0.0.1 --port 15173 --strictPort --bypass-lock",
      env: { CALENDAR_API_ORIGIN: "http://127.0.0.1:18000" },
      url: "http://127.0.0.1:15173",
    },
  ],
});
