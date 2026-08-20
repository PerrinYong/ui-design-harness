/** Deterministic geometry checks used by verify-ui.mjs.
 *
 * These rules do not judge aesthetics. They protect explicit spatial
 * relationships that a designer has already decided are important.
 */

function finiteNumber(value) {
  return typeof value === "number" && Number.isFinite(value);
}

function validRect(rect) {
  return rect
    && ["top", "right", "bottom", "left", "width", "height"]
      .every(key => finiteNumber(rect[key]));
}

function fail(rule, message, measurement = null) {
  return {
    id: rule.id || "unnamed-rule",
    type: rule.type,
    status: "failed",
    measurement,
    message,
  };
}

function pass(rule, message, measurement = null) {
  return {
    id: rule.id || "unnamed-rule",
    type: rule.type,
    status: "passed",
    measurement,
    message,
  };
}

export function selectorsForRule(rule) {
  if (rule.type === "no-overlap" || rule.type === "gap") {
    return { a: rule.a, b: rule.b };
  }
  if (rule.type === "edge-alignment" || rule.type === "within-viewport") {
    return { target: rule.selector };
  }
  return {};
}

export function evaluateLayoutRule(rule, rects, viewport) {
  if (!rule || typeof rule !== "object") {
    return fail({ type: "unknown" }, "rule must be an object");
  }

  if (rule.type === "no-overlap") {
    if (!validRect(rects.a) || !validRect(rects.b)) {
      return fail(rule, "one or both selectors did not resolve to a visible element");
    }
    const overlapX = Math.min(rects.a.right, rects.b.right) - Math.max(rects.a.left, rects.b.left);
    const overlapY = Math.min(rects.a.bottom, rects.b.bottom) - Math.max(rects.a.top, rects.b.top);
    const area = Math.max(0, overlapX) * Math.max(0, overlapY);
    if (area > 0) return fail(rule, `elements overlap by ${Math.round(area)}px²`, { area });
    return pass(rule, "elements do not overlap", { area: 0 });
  }

  if (rule.type === "gap") {
    if (!validRect(rects.a) || !validRect(rects.b)) {
      return fail(rule, "one or both selectors did not resolve to a visible element");
    }
    const axis = rule.axis || "vertical";
    if (!new Set(["vertical", "horizontal"]).has(axis)) {
      return fail(rule, `unsupported axis: ${axis}`);
    }
    const gap = axis === "vertical"
      ? rects.b.top - rects.a.bottom
      : rects.b.left - rects.a.right;
    const minimum = finiteNumber(rule.min) ? rule.min : 0;
    const maximum = finiteNumber(rule.max) ? rule.max : null;
    if (gap < minimum) return fail(rule, `${axis} gap ${gap.toFixed(1)}px is below ${minimum}px`, { gap });
    if (maximum !== null && gap > maximum) {
      return fail(rule, `${axis} gap ${gap.toFixed(1)}px exceeds ${maximum}px`, { gap });
    }
    return pass(rule, `${axis} gap is ${gap.toFixed(1)}px`, { gap });
  }

  if (rule.type === "edge-alignment") {
    if (!validRect(rects.target)) {
      return fail(rule, "selector did not resolve to a visible element");
    }
    if (!viewport || !finiteNumber(viewport.width) || !finiteNumber(viewport.height)) {
      return fail(rule, "viewport dimensions are unavailable");
    }
    const edge = rule.edge || "bottom";
    const distances = {
      top: Math.abs(rects.target.top),
      right: Math.abs(viewport.width - rects.target.right),
      bottom: Math.abs(viewport.height - rects.target.bottom),
      left: Math.abs(rects.target.left),
    };
    if (!(edge in distances)) return fail(rule, `unsupported edge: ${edge}`);
    const distance = distances[edge];
    const tolerance = finiteNumber(rule.tolerance) ? rule.tolerance : 2;
    if (distance > tolerance) {
      return fail(rule, `${edge} edge is ${distance.toFixed(1)}px away (tolerance ${tolerance}px)`, { distance });
    }
    return pass(rule, `${edge} edge is aligned within ${tolerance}px`, { distance });
  }

  if (rule.type === "within-viewport") {
    if (!validRect(rects.target)) {
      return fail(rule, "selector did not resolve to a visible element");
    }
    if (!viewport || !finiteNumber(viewport.width) || !finiteNumber(viewport.height)) {
      return fail(rule, "viewport dimensions are unavailable");
    }
    const tolerance = finiteNumber(rule.tolerance) ? rule.tolerance : 0;
    const overflow = {
      top: Math.max(0, -rects.target.top - tolerance),
      right: Math.max(0, rects.target.right - viewport.width - tolerance),
      bottom: Math.max(0, rects.target.bottom - viewport.height - tolerance),
      left: Math.max(0, -rects.target.left - tolerance),
    };
    const total = Object.values(overflow).reduce((sum, value) => sum + value, 0);
    if (total > 0) return fail(rule, "element extends outside the viewport", overflow);
    return pass(rule, "element stays within the viewport", overflow);
  }

  return fail(rule, `unsupported visual rule type: ${rule.type}`);
}
