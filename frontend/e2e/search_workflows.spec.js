import { test, expect } from "@playwright/test";
import fs from "node:fs";

const browserErrors = [];
const failedApiRequests = [];
const failedExternalRequests = [];
const pageExceptions = [];
const clientErrorResponses = [];
const expectedStatsFailures = [];
let fixtureDir;
let artifactDir;

test.describe.serial("Urdu-English Search Engine browser workflows", () => {
  test.beforeAll(async ({}, testInfo) => {
    fixtureDir = testInfo.config.metadata.fixtureDir;
    artifactDir = testInfo.config.metadata.artifactDir;
    fs.mkdirSync(artifactDir, { recursive: true });
  });

  test.beforeEach(async ({ page }) => {
    page.on("pageerror", (error) => pageExceptions.push(error.message));
    page.on("console", (message) => {
      if (message.type() === "error") browserErrors.push(message.text());
    });
    page.on("requestfailed", (request) => {
      if (request.url().includes("/api/")) failedApiRequests.push(`${request.method()} ${request.url()}: ${request.failure()?.errorText}`);
      else failedExternalRequests.push(`${request.url()}: ${request.failure()?.errorText}`);
    });
    page.on("response", (response) => {
      if (response.url().includes("/api/") && response.status() >= 400 && response.status() < 500) {
        clientErrorResponses.push(`${response.status()} ${response.request().method()} ${response.url()}`);
      }
      if (response.url().includes("/api/") && response.status() >= 500) {
        if (response.headers()["x-expected-stats-failure"] === "true") {
          expectedStatsFailures.push(`${response.status()} ${response.request().method()} ${response.url()}`);
        } else {
          failedApiRequests.push(`${response.status()} ${response.request().method()} ${response.url()}`);
        }
      }
    });
  });

  test("application loads and desktop, tablet, and mobile layouts fit the viewport", async ({ page, request }) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto("/");
    await expect(page.getByRole("heading", { name: /Find meaning/i })).toBeVisible();
    await expect(page.getByText("Search online")).toBeVisible();
    const stats = await request.get("/api/stats").then((response) => response.json());
    expect(stats.canonical_chunks).toBeGreaterThan(0);
    await expect(page.locator(".stat-card").filter({ hasText: "Canonical chunks" }).locator("strong")).toHaveText(String(stats.canonical_chunks));

    for (const [width, height] of [[1366, 768], [768, 1024], [375, 812]]) {
      await page.setViewportSize({ width, height });
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
      if (width === 1366 || width === 375) {
        const name = width === 1366 ? "desktop-1366x768.png" : "mobile-375x812.png";
        await page.screenshot({ path: `${artifactDir}/${name}`, fullPage: true });
      }
    }
  });

  test("English, Urdu-script with RTL, and Roman Urdu searches return results", async ({ page }) => {
    await page.goto("/");
    const search = async (query) => {
      await page.getByRole("textbox", { name: "Search in English, Urdu, or Roman Urdu" }).fill(query);
      await page.getByRole("button", { name: /^Search$/ }).click();
      await expect(page.locator(".result-card").first()).toBeVisible();
    };

    await search("artificial intelligence");
    await expect(page.locator(".results-heading")).toContainText("artificial intelligence");
    await search("انٹرنیٹ کیا ہے اور کیسے کام کرتا ہے");
    await expect(page.locator('.result-excerpt[dir="rtl"]').first()).toBeVisible();
    await search("internet kya hai aur kaise kaam karta hai");
    await expect(page.locator(".result-card").first()).toBeVisible();
  });

  test("PDF, DOCX, and TXT uploads are indexed and searchable", async ({ page }) => {
    await page.goto("/");
    const uploads = [
      { filename: "playwright-upload.txt", query: "sapphiretxtmarker" },
      { filename: "playwright-upload.docx", query: "docxmarker" },
      { filename: "playwright-upload.pdf", query: "pdfmarker" },
    ];
    for (const item of uploads) {
      await page.locator("#document-upload").setInputFiles(`${fixtureDir}/${item.filename}`);
      await expect(page.locator(".upload-button")).toBeEnabled();
      await page.getByRole("button", { name: "Upload & index" }).click();
      await expect(page.locator(".upload-success")).toContainText(`${item.filename} is ready to search`);
      await page.getByRole("textbox", { name: "Search in English, Urdu, or Roman Urdu" }).fill(item.query);
      await page.getByRole("button", { name: /^Search$/ }).click();
      await expect(page.locator(".result-card").filter({ hasText: item.filename }).first()).toBeVisible();
    }
  });

  test("duplicate and invalid uploads show errors", async ({ page }) => {
    await page.goto("/");
    const txt = `${fixtureDir}/playwright-upload.txt`;
    await page.locator("#document-upload").setInputFiles(txt);
    await page.getByRole("button", { name: "Upload & index" }).click();
    await expect(page.locator(".upload-error")).toContainText("already uploaded");

    await page.locator("#document-upload").setInputFiles({ name: "unsupported.rtf", mimeType: "application/rtf", buffer: Buffer.from("invalid format") });
    await expect(page.locator(".upload-error")).toContainText("Choose a PDF, DOCX, or TXT file");

    await page.locator("#document-upload").setInputFiles({ name: "malformed.pdf", mimeType: "application/pdf", buffer: Buffer.from("not a PDF") });
    await page.getByRole("button", { name: "Upload & index" }).click();
    await expect(page.locator(".upload-error")).toContainText("not a valid PDF");
  });

  test("search history displays, repeats, and clears searches", async ({ page, request }) => {
    await page.goto("/");
    const row = page.locator(".history-row").filter({ hasText: "artificial intelligence" }).first();
    await expect(row).toBeVisible();
    await row.getByRole("button", { name: "Search again" }).click();
    await expect(page.locator(".results-heading")).toContainText("artificial intelligence");
    await expect(page.locator(".activity-row").first()).toBeVisible();
    const historyBeforeClear = await request.get("/api/history?limit=20").then((response) => response.json());
    expect(historyBeforeClear.searches.length).toBeGreaterThan(0);

    await page.getByRole("button", { name: "Clear history" }).click();
    await expect(page.getByText("No searches yet.")).toBeVisible();
    const historyAfterClear = await request.get("/api/history?limit=20").then((response) => response.json());
    expect(historyAfterClear.searches).toEqual([]);
  });

  test("dashboard statistics reflect the isolated backend data", async ({ page, request }) => {
    await page.goto("/");
    const stats = await request.get("/api/stats").then((response) => response.json());
    expect(stats.uploaded_documents).toBe(3);
    expect(stats.uploaded_chunks).toBe(3);
    expect(stats.languages.mixed).toBeGreaterThan(0);
    expect(stats.total_chunks).toBe(stats.canonical_chunks + stats.uploaded_chunks);
    expect(stats.total_searches).toBe(0);
    await expect(page.locator(".stat-card").filter({ hasText: "Uploaded documents" }).locator("strong")).toHaveText("3");
    await expect(page.locator(".stat-card").filter({ hasText: "Indexed chunks" }).locator("strong")).toHaveText(String(stats.total_chunks));
    await expect(page.locator(".stat-card").filter({ hasText: "Indexed chunks" }).locator(".stat-detail"))
      .toContainText(`Mixed ${stats.languages.mixed}`);
    await expect(page.locator(".stat-card").filter({ hasText: "Searches performed" }).locator("strong")).toHaveText("0");
  });

  test("stats failures do not mark a healthy backend unavailable", async ({ page }) => {
    await page.route("**/api/stats", (route) => route.fulfill({
      status: 503,
      contentType: "application/json",
      headers: { "x-expected-stats-failure": "true" },
      body: JSON.stringify({ detail: "Audit stats failure" }),
    }));

    await page.goto("/");
    await expect(page.getByText("Search online")).toBeVisible();
    await expect(page.getByText("API HEALTHY")).toBeVisible();
    await expect(page.getByRole("alert")).toContainText("Dashboard statistics are unavailable: Audit stats failure");
    await expect(page.locator(".stat-card").filter({ hasText: "Indexed chunks" }).locator(".stat-detail"))
      .toContainText("Statistics unavailable: Audit stats failure");
  });

  test("browser diagnostics show only expected upload errors and environment-blocked fonts", async () => {
    const diagnostics = { browserErrors, pageExceptions, failedApiRequests, expectedStatsFailures, failedExternalRequests, clientErrorResponses };
    fs.writeFileSync(`${artifactDir}/browser-diagnostics.json`, JSON.stringify(diagnostics, null, 2));
    console.log("Browser diagnostics:", JSON.stringify(diagnostics));
    console.log("Failed API requests:", JSON.stringify(failedApiRequests));
    expect(pageExceptions).toEqual([]);
    expect(failedApiRequests).toEqual([]);
    expect(expectedStatsFailures.length).toBeGreaterThan(0);
    expect(clientErrorResponses.map((entry) => entry.split(" ")[0]).sort()).toEqual(["400", "409"]);
    expect(failedExternalRequests.every((entry) => /fonts\.googleapis\.com|fonts\.gstatic\.com/.test(entry))).toBe(true);
  });
});
