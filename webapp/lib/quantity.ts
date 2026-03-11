/**
 * Quantity scaling and formatting for ingredients.
 */

/**
 * Scale quantity by a multiplier.
 */
export function scaleQty(qty: number | null, multiplier: number): number | null {
  if (qty === null || isNaN(multiplier) || !isFinite(multiplier)) {
    return null;
  }
  return qty * multiplier;
}

/**
 * Format quantity with units and precision rules.
 * - null -> "по вкусу"
 * - g, ml -> 1 decimal point if not integer
 * - others -> 1 decimal point if not integer
 * - 1.0, 2.0 -> "1", "2"
 */
export function formatQty(qty: number | null, unit?: string | null): string {
  if (qty === null || isNaN(qty) || !isFinite(qty)) {
    return "по вкусу";
  }

  // Check if it's an integer
  if (qty % 1 === 0) {
    return qty.toString();
  }

  // Special precision for grams/milliliters (usually 1 decimal point)
  const normUnit = unit?.toLowerCase() || "";
  if (normUnit === "g" || normUnit === "г" || normUnit === "ml" || normUnit === "мл") {
    const fixed = qty.toFixed(1);
    // If rounded value is close to integer, return integer
    return fixed.endsWith(".0") ? fixed.slice(0, -2) : fixed;
  }

  // General rounding for others
  const fixed = qty.toFixed(1);
  return fixed.endsWith(".0") ? fixed.slice(0, -2) : fixed;
}
