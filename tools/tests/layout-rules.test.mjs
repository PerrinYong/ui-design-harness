import assert from "node:assert/strict";
import test from "node:test";

import { evaluateLayoutRule, selectorsForRule } from "../layout-rules.mjs";

const rect = (left, top, width, height) => ({
  left,
  top,
  width,
  height,
  right: left + width,
  bottom: top + height,
});

test("no-overlap distinguishes clear and colliding elements", () => {
  const rule = { id: "hero-cta", type: "no-overlap", a: ".hero", b: ".cta" };
  assert.equal(evaluateLayoutRule(rule, { a: rect(0, 0, 100, 100), b: rect(0, 120, 100, 40) }, {}).status, "passed");
  const failed = evaluateLayoutRule(rule, { a: rect(0, 0, 100, 100), b: rect(20, 80, 100, 40) }, {});
  assert.equal(failed.status, "failed");
  assert.ok(failed.measurement.area > 0);
});

test("gap enforces both minimum and maximum breathing room", () => {
  const rule = { id: "subject-action-gap", type: "gap", a: ".subject", b: ".action", axis: "vertical", min: 16, max: 64 };
  assert.equal(evaluateLayoutRule(rule, { a: rect(0, 20, 100, 100), b: rect(0, 144, 100, 40) }, {}).status, "passed");
  assert.equal(evaluateLayoutRule(rule, { a: rect(0, 20, 100, 100), b: rect(0, 125, 100, 40) }, {}).status, "failed");
  assert.equal(evaluateLayoutRule(rule, { a: rect(0, 20, 100, 100), b: rect(0, 200, 100, 40) }, {}).status, "failed");
});

test("edge-alignment protects a bottom-pinned navigation bar", () => {
  const rule = { id: "tabbar-bottom", type: "edge-alignment", selector: ".tabbar", edge: "bottom", tolerance: 2 };
  const viewport = { width: 390, height: 844 };
  assert.equal(evaluateLayoutRule(rule, { target: rect(0, 780, 390, 64) }, viewport).status, "passed");
  assert.equal(evaluateLayoutRule(rule, { target: rect(0, 760, 390, 64) }, viewport).status, "failed");
});

test("within-viewport catches clipped primary actions", () => {
  const rule = { id: "primary-visible", type: "within-viewport", selector: ".primary" };
  const viewport = { width: 390, height: 844 };
  assert.equal(evaluateLayoutRule(rule, { target: rect(120, 700, 120, 120) }, viewport).status, "passed");
  assert.equal(evaluateLayoutRule(rule, { target: rect(120, 790, 120, 120) }, viewport).status, "failed");
});

test("selector extraction is deterministic", () => {
  assert.deepEqual(selectorsForRule({ type: "gap", a: ".a", b: ".b" }), { a: ".a", b: ".b" });
  assert.deepEqual(selectorsForRule({ type: "edge-alignment", selector: ".nav" }), { target: ".nav" });
});
