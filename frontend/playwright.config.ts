import { existsSync } from "node:fs";
import { defineConfig } from "@playwright/test";

const venv = process.platform === "win32" ? ".venv\\Scripts\\python.exe" : ".venv/bin/python";
const python = existsSync(`../backend/${venv}`) ? venv : "python";

export default defineConfig({
  testDir: "tests",
  fullyParallel: true,
  workers: 4,
  use: { baseURL: "http://localhost:5173", viewport: { width: 1440, height: 900 } },
  webServer: [
    { command: `${python} -m uvicorn app.server:app --port 8000`, cwd: "../backend", url: "http://127.0.0.1:8000/api/setup", reuseExistingServer: true },
    { command: "npm run dev -- --port 5173 --strictPort", url: "http://localhost:5173", reuseExistingServer: true },
  ],
});
