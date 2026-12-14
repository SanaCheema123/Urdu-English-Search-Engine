import { spawn, spawnSync, execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { setTimeout as delay } from "node:timers/promises";

const frontendDir = path.dirname(fileURLToPath(import.meta.url));
const projectRoot = path.resolve(frontendDir, "..");
const cli = path.join(frontendDir, "node_modules", "@playwright", "test", "cli.js");
const python = path.join(projectRoot, ".venv", "Scripts", "python.exe");
const backendScript = path.join(projectRoot, "tests", "e2e", "start_backend.py");
const fixtureScript = path.join(projectRoot, "tests", "e2e", "create_fixtures.py");
const viteScript = path.join(frontendDir, "node_modules", "vite", "bin", "vite.js");
const apiPort = 8765;
const frontendPort = 4173;
const temporaryDirectory = fs.mkdtempSync(path.join(os.tmpdir(), "urdu-search-playwright-"));
const fixtureDirectory = path.join(temporaryDirectory, "fixtures");
fs.mkdirSync(fixtureDirectory, { recursive: true });

const testEnv = {
  ...process.env,
  SEARCH_E2E_TEMP_DIR: temporaryDirectory,
  SEARCH_E2E_DB_PATH: path.join(temporaryDirectory, "search-e2e.sqlite3"),
  SEARCH_E2E_API_PORT: String(apiPort),
  SEARCH_CORS_ORIGINS: `http://127.0.0.1:${frontendPort}`,
  SEARCH_API_PROXY_TARGET: `http://127.0.0.1:${apiPort}`,
};
const children = [];

function stopProcessTree(child) {
  if (!child?.pid) return;
  if (process.platform === "win32") {
    try {
      execFileSync("taskkill.exe", ["/PID", String(child.pid), "/T", "/F"], { stdio: "ignore" });
    } catch {
      // The process may already have exited.
    }
  } else {
    child.kill("SIGTERM");
  }
}

async function waitFor(url, child, name) {
  for (let attempt = 0; attempt < 120; attempt += 1) {
    if (child.exitCode !== null) throw new Error(`${name} exited before becoming ready (${child.exitCode}).`);
    try {
      const response = await fetch(url);
      if (response.ok) return;
    } catch {
      // Service is still starting.
    }
    await delay(500);
  }
  throw new Error(`${name} did not become ready at ${url}.`);
}

let exitCode = 1;
try {
  execFileSync(python, [fixtureScript, fixtureDirectory], { cwd: projectRoot, stdio: "inherit" });
  const backend = spawn(python, [backendScript], { cwd: projectRoot, env: testEnv, stdio: "inherit" });
  children.push(backend);
  const vite = spawn(process.execPath, [viteScript, "--host", "127.0.0.1", "--port", String(frontendPort), "--strictPort", "--bypass-lock"], {
    cwd: frontendDir,
    env: testEnv,
    stdio: "inherit",
  });
  children.push(vite);
  await waitFor(`http://127.0.0.1:${apiPort}/health`, backend, "FastAPI");
  await waitFor(`http://127.0.0.1:${frontendPort}/api/health`, vite, "Vite");

  const runner = spawn(process.execPath, [cli, "test", "--config=playwright.config.js"], {
    cwd: frontendDir,
    env: testEnv,
    stdio: "inherit",
  });
  children.push(runner);
  exitCode = await new Promise((resolve) => runner.once("exit", (code) => resolve(code ?? 1)));
} catch (error) {
  console.error(error);
  exitCode = 1;
} finally {
  for (const child of [...children].reverse()) stopProcessTree(child);
  await delay(1000);
  if (temporaryDirectory.startsWith(path.join(os.tmpdir(), "urdu-search-playwright-"))) {
    try {
      fs.rmSync(temporaryDirectory, { recursive: true, force: true, maxRetries: 8, retryDelay: 500 });
    } catch (error) {
      if (error.code !== "EPERM" && error.code !== "EBUSY") throw error;
      console.warn(`Isolated Playwright data could not be fully removed: ${temporaryDirectory}`);
    }
  }
}

process.exit(exitCode);
