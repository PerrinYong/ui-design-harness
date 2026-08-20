#!/usr/bin/env node

import { mkdir, readFile, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { parseArgs } from "node:util";
import { chromium } from "playwright";

import { evaluateLayoutRule, selectorsForRule } from "./layout-rules.mjs";

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    build: { type: "string", default: "not-run" },
    tests: { type: "string", default: "not-run" },
    flow: { type: "string", multiple: true, default: [] },
  },
});

if (positionals.length !== 3) {
  console.error("Usage: node tools/verify-ui.mjs <base-url> <delivery-spec.json> <qa-report.json> [--build passed] [--tests passed] [--flow ID ...]");
  process.exit(2);
}

const [baseUrl, specArgument, reportArgument] = positionals;
const specPath = resolve(specArgument);
const reportPath = resolve(reportArgument);
const deliveryRoot = dirname(specPath);
const spec = JSON.parse(await readFile(specPath, "utf8"));
const viewports = new Map((spec.viewports ?? []).map(item => [item.name, item]));
const errors = [];
const warnings = [];
const results = [];

function viewportFor(capture) {
  for (const [name, viewport] of viewports) {
    if (capture.includes(`-${name}.`) || capture.includes(`/${name}-`)) return viewport;
  }
  return viewports.values().next().value;
}

function matchesScope(scope, current) {
  if (scope === undefined || scope === null) return true;
  if (Array.isArray(scope)) return scope.includes(current);
  return scope === current;
}

function visualRulesFor(screenId, viewportName) {
  const rules = spec.visual_rules ?? [];
  if (!Array.isArray(rules)) {
    errors.push("delivery-spec.json visual_rules must be an array");
    return [];
  }
  return rules.filter(rule => (
    rule && typeof rule === "object"
    && matchesScope(rule.screen, screenId)
    && matchesScope(rule.viewport, viewportName)
  ));
}

const browser = await chromium.launch();
try {
  for (const screen of spec.screens ?? []) {
    const captures = screen.captures ?? [];
    if (!captures.length) errors.push(`${screen.id}: no captures declared`);
    for (const capture of captures) {
      const viewport = viewportFor(capture);
      if (!viewport) {
        errors.push(`${screen.id}: no matching viewport for ${capture}`);
        continue;
      }
      const localErrors = [];
      const localVisualRules = [];
      const page = await browser.newPage({
        viewport: { width: viewport.width, height: viewport.height },
        reducedMotion: "reduce",
      });
      page.on("console", message => {
        if (message.type() === "error") localErrors.push(`console: ${message.text()}`);
      });
      page.on("pageerror", error => localErrors.push(`pageerror: ${error.message}`));
      page.on("response", response => {
        if (response.status() >= 400) localErrors.push(`${response.status()}: ${response.url()}`);
      });
      const url = new URL(screen.route, baseUrl).toString();
      try {
        await page.goto(url, { waitUntil: "networkidle" });
        const selector = screen.selector || "main";
        await page.locator(selector).waitFor({ state: "visible" });
        const audit = await page.evaluate(() => {
          const root = document.documentElement;
          const overflow = root.scrollWidth > window.innerWidth + 1;
          const smallTargets = [...document.querySelectorAll("button, a, input, select, textarea")]
            .filter(element => {
              const style = getComputedStyle(element);
              const rect = element.getBoundingClientRect();
              return style.visibility !== "hidden" && style.display !== "none" && rect.width > 0 && rect.height > 0;
            })
            .map(element => {
              const rect = element.getBoundingClientRect();
              return { label: element.getAttribute("aria-label") || element.textContent.trim().slice(0, 40) || element.tagName, width: Math.round(rect.width), height: Math.round(rect.height) };
            })
            .filter(item => item.width < 40 || item.height < 40);
          const landmarks = { main: document.querySelectorAll("main").length, heading: document.querySelectorAll("h1,h2").length };
          return { overflow, smallTargets, landmarks };
        });
        if (audit.overflow) localErrors.push("horizontal overflow");
        if (!audit.landmarks.main || !audit.landmarks.heading) localErrors.push("missing main landmark or page heading");
        for (const target of audit.smallTargets) {
          const message = `small target ${target.label} (${target.width}x${target.height})`;
          if (spec.profile === "production-app") localErrors.push(message);
          else warnings.push(`${screen.id}: ${message}`);
        }
        for (const rule of visualRulesFor(screen.id, viewport.name)) {
          const selectors = selectorsForRule(rule);
          const rects = await page.evaluate(items => {
            const measured = {};
            for (const [key, selector] of Object.entries(items)) {
              if (typeof selector !== "string" || !selector.trim()) {
                measured[key] = null;
                continue;
              }
              try {
                const element = document.querySelector(selector);
                if (!element) {
                  measured[key] = null;
                  continue;
                }
                const style = getComputedStyle(element);
                const rect = element.getBoundingClientRect();
                if (style.visibility === "hidden" || style.display === "none" || rect.width <= 0 || rect.height <= 0) {
                  measured[key] = null;
                  continue;
                }
                measured[key] = {
                  top: rect.top,
                  right: rect.right,
                  bottom: rect.bottom,
                  left: rect.left,
                  width: rect.width,
                  height: rect.height,
                };
              } catch {
                measured[key] = null;
              }
            }
            return measured;
          }, selectors);
          const outcome = evaluateLayoutRule(rule, rects, {
            width: viewport.width,
            height: viewport.height,
          });
          localVisualRules.push(outcome);
          if (outcome.status === "failed") {
            localErrors.push(`visual rule ${outcome.id}: ${outcome.message}`);
          }
        }
        const target = resolve(deliveryRoot, capture);
        await mkdir(dirname(target), { recursive: true });
        await page.screenshot({ path: target, fullPage: true, animations: "disabled", caret: "hide" });
      } catch (error) {
        localErrors.push(`navigation/audit: ${error.message}`);
      } finally {
        await page.close();
      }
      errors.push(...localErrors.map(item => `${screen.id}: ${item}`));
      results.push({
        screen: screen.id,
        route: screen.route,
        capture,
        viewport: viewport.name,
        errors: localErrors,
        visual_rules: localVisualRules,
      });
    }
  }
} finally {
  await browser.close();
}

const report = {
  schema: 1,
  profile: spec.profile,
  generated_at: new Date().toISOString(),
  checks: {
    build: values.build,
    tests: values.tests,
    browser: errors.length ? "failed" : "passed",
  },
  screens: [...new Set(results.filter(item => !item.errors.length).map(item => item.screen))],
  flows: values.flow,
  errors,
  warnings,
  visual_rules: results.flatMap(item => item.visual_rules.map(rule => ({
    screen: item.screen,
    viewport: item.viewport,
    ...rule,
  }))),
  results,
};
await mkdir(dirname(reportPath), { recursive: true });
await writeFile(reportPath, `${JSON.stringify(report, null, 2)}\n`, "utf8");
console.log(JSON.stringify(report, null, 2));
process.exit(errors.length ? 1 : 0);
