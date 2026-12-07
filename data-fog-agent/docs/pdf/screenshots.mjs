// Screenshots for docs/how-to-use.pdf, taken in Edge against the dev stack with the demo
// company loaded and synced.
//   npm install playwright-core        (anywhere outside the repo; copy this file next to it)
//   ADMIN_REFRESH=<refresh token> node screenshots.mjs <path to docs/pdf/shots>
// Nothing is approved, rejected or resolved. The only change is one API token that is
// created and revoked again.
//
// The admin's password is the developer's own, so the two admin pictures (sources, merge
// preview) use a refresh token instead. Without ADMIN_REFRESH they are skipped. To make one:
//   docker compose exec -T backend uv run python -c "from sqlalchemy import select; \
//     from app.auth import REFRESH_TOKEN_LIFETIME, create_token; from app.db import system_session; \
//     from app.models import User; db = system_session().__enter__(); \
//     print(create_token(db.scalar(select(User).where(User.role == 'admin')), 'refresh', REFRESH_TOKEN_LIFETIME))"
import { chromium } from "playwright-core";
import { mkdirSync } from "node:fs";

const outDir = process.argv[2];
const base = "http://localhost:3000";
const demoPassword = "chaiwala-demo";
mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch({ channel: "msedge", headless: true });
const problems = [];

async function open(height = 800) {
  const context = await browser.newContext({
    viewport: { width: 1200, height },
    deviceScaleFactor: 1.5,
  });
  const page = await context.newPage();
  page.on("console", (m) => m.type() === "error" && problems.push(`console: ${m.text()}`));
  page.on("pageerror", (e) => problems.push(`pageerror: ${e.message}`));
  page.on("dialog", (dialog) => dialog.accept());
  return page;
}

async function hideDevBadge(page) {
  await page.addStyleTag({ content: "nextjs-portal { display: none !important; }" });
}

async function shot(page, name, options = {}) {
  await hideDevBadge(page);
  await page.screenshot({ path: `${outDir}/${name}.png`, ...options });
}

async function login(page, email) {
  await page.goto(`${base}/login`);
  await page.fill("#email", email);
  await page.fill("#password", demoPassword);
  await page.click('button[type="submit"]');
  await page.waitForURL("**/chat");
}

// ---- login page
{
  const page = await open(560);
  await page.goto(`${base}/login`);
  await page.fill("#email", "priya.sharma@chaiwala.co");
  await shot(page, "login");
  await page.context().close();
}

// ---- Anita (finance): a saved chat answer with a chart and a table
{
  const page = await open(1750);
  await login(page, "anita.desai@chaiwala.co");
  await page.click("aside button:has-text('net revenue per month')");
  await page.waitForSelector("figure");
  await page.waitForTimeout(600);
  await shot(page, "chat", { fullPage: true });
  await page.context().close();
}

// ---- Priya (sales): catalogue, an asset she owns, alerts, settings
{
  const page = await open(900);
  await login(page, "priya.sharma@chaiwala.co");

  await page.goto(`${base}/catalog`);
  await page.waitForSelector("table");
  await shot(page, "catalogue", { fullPage: true });

  await page.fill('input[aria-label="Search"]', "orders");
  await page.waitForTimeout(900);
  await shot(page, "catalogue-search");

  await page.fill('input[aria-label="Search"]', "customers_new");
  await page.waitForTimeout(900);
  await page.click("table a");
  await page.waitForSelector("text=Why this trust score");
  await shot(page, "asset", { fullPage: true });

  await page.goto(`${base}/approvals`);
  await page.waitForSelector('[data-slot="card"]');
  await shot(page, "approvals-owner", { fullPage: true });

  await page.goto(`${base}/alerts`);
  await page.waitForSelector("table");
  await shot(page, "alerts", { fullPage: true });

  await page.goto(`${base}/settings`);
  await page.waitForSelector('input[aria-label="Token name"]');
  await page.fill('input[aria-label="Token name"]', "Claude Desktop");
  await page.click("text=Create token");
  await page.waitForSelector("text=Copy this token now");
  // The token is real until it is revoked below, so it must not be readable in the picture.
  await page.evaluate(() => {
    const token = document.querySelector("code");
    token.textContent = "dfa_" + "x".repeat(43);
  });
  await shot(page, "settings", { fullPage: true });
  await page.click("text=Revoke");
  await page.waitForSelector("text=No tokens yet");
  await page.context().close();
}

// ---- Admin: sources and the merge preview (read only)
if (process.env.ADMIN_REFRESH) {
  const page = await open(900);
  await page.context().addCookies([
    { name: "refresh_token", value: process.env.ADMIN_REFRESH, url: `${base}/api/auth` },
  ]);

  await page.goto(`${base}/sources`);
  await page.waitForSelector("table");
  await shot(page, "sources", { fullPage: true });

  await page.goto(`${base}/approvals`);
  await page.waitForSelector('[data-slot="card"]');
  const merge = page.locator('[data-slot="card"]', { hasText: /Merge \d+ copies into/ }).first();
  await merge.scrollIntoViewIfNeeded();
  await hideDevBadge(page);
  await merge.screenshot({ path: `${outDir}/approvals-merge.png` });
  const merges = page.locator("section", { hasText: "Merges" });
  if (await merges.count()) await merges.first().screenshot({ path: `${outDir}/merges-list.png` });
  await page.context().close();
}

await browser.close();
console.log(problems.length ? problems.join("\n") : "no console errors");
