#!/usr/bin/env node

import { mkdir } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { parseArgs } from "node:util";
import { chromium } from "playwright";

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    width: { type: "string", default: "1440" },
    height: { type: "string", default: "1000" },
    "device-scale-factor": { type: "string", default: "1" },
    "full-page": { type: "boolean", default: false },
    "wait-until": { type: "string", default: "networkidle" },
    "wait-for": { type: "string" },
    delay: { type: "string", default: "0" },
    theme: { type: "string", default: "light" },
  },
});

if (positionals.length !== 2) {
  console.error(
    "Usage: node tools/capture-page.mjs <url> <output.png> [options]",
  );
  process.exit(2);
}

const [url, outputArgument] = positionals;

function positiveNumber(name, value) {
  const parsed = Number(value);
  if (!Number.isFinite(parsed) || parsed <= 0) {
    throw new Error(`${name} must be a positive number.`);
  }
  return parsed;
}

function nonNegativeNumber(name, value) {
  const parsed = Number(value);
  if (!Number.isFinite(parsed) || parsed < 0) {
    throw new Error(`${name} cannot be negative.`);
  }
  return parsed;
}

const width = positiveNumber("width", values.width);
const height = positiveNumber("height", values.height);
const deviceScaleFactor = positiveNumber(
  "device-scale-factor",
  values["device-scale-factor"],
);
const delay = nonNegativeNumber("delay", values.delay);
const waitUntil = values["wait-until"];
const allowedWaitStates = new Set([
  "commit",
  "domcontentloaded",
  "load",
  "networkidle",
]);
if (!allowedWaitStates.has(waitUntil)) {
  throw new Error(
    `wait-until must be one of: ${[...allowedWaitStates].join(", ")}.`,
  );
}
if (!["light", "dark", "no-preference"].includes(values.theme)) {
  throw new Error("theme must be light, dark, or no-preference.");
}

const output = resolve(outputArgument);
await mkdir(dirname(output), { recursive: true });

const browser = await chromium.launch();
try {
  const page = await browser.newPage({
    viewport: { width, height },
    deviceScaleFactor,
    colorScheme: values.theme,
    reducedMotion: "reduce",
  });

  await page.goto(url, { waitUntil });
  if (values["wait-for"]) {
    await page.locator(values["wait-for"]).waitFor({ state: "visible" });
  }
  if (delay > 0) {
    await page.waitForTimeout(delay);
  }

  await page.screenshot({
    path: output,
    fullPage: values["full-page"],
    animations: "disabled",
    caret: "hide",
  });
  console.log(`Captured ${url} -> ${output} (viewport ${width}x${height})`);
} finally {
  await browser.close();
}
