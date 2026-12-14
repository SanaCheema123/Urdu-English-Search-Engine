import { defineConfig } from "@playwright/test";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const frontendDir = path.dirname(fileURLToPath(import.meta.url));
const projectRoot = path.resolve(frontendDir, "..");
const runDataDir = process.env.SEARCH_E2E_TEMP_DIR || fs.mkdtempSync(path.join(os.tmpdir(), "urdu-search-playwright-"));
process.env.SEARCH_E2E_TEMP_DIR = runDataDir;
const fixtureDir = path.join(runDataDir, "fixtures");
const artifactDir = path.join(projectRoot, "artifacts", "browser-e2e");
const apiPort = 8765;
const frontendPort = 4173;

fs.mkdirSync(artifactDir, { recursive: true });
execFileSync(
  path.join(projectRoot, ".venv", "Scripts", "python.exe"),
  [path.join(projectRoot, "tests", "e2e", "create_fixtures.py"), fixtureDir],
  { cwd: projectRoot, stdio: "inherit" },
);

export default defineConfig({
  testDir: path.join(frontendDir, "e2e"),
  testMatch: "*.spec.js",
  fullyParallel: false,
  workers: 1,
  retries: 0,
  timeout: 60_000,
  expect: { timeout: 15_000 },
  reporter: "list",
  outputDir: path.join(projectRoot, "test-results", "playwright"),
  use: {
    baseURL: `http://127.0.0.1:${frontendPort}`,
    browserName: "chromium",
    headless: true,
    trace: "retain-on-failure",
  },
  metadata: {
    fixtureDir,
    artifactDir,
    isolatedDatabase: path.join(runDataDir, "search-e2e.sqlite3"),
  },
});
