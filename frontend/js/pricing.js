// Deterministic pricing engine (mirrored later in backend/pricing_engine.py)

export function formatCOP(amount, currency = "COP") {
  return new Intl.NumberFormat("es-CO", {
    style: "currency",
    currency,
    maximumFractionDigits: 0
  }).format(amount);
}

/**
 * Calculate total price for a product configuration.
 * @param {object} product - Product entry from products.json
 * @param {object} selection - Selected options
 * @returns {{ valid: boolean, total: number, breakdown: Array<{label: string, amount: number}>, error?: string }}
 */
export function calculatePrice(product, selection = {}) {
  if (!product) {
    return { valid: false, total: 0, breakdown: [], error: "Product not found." };
  }

  if (product.pricing_model === "unit_tier") {
    const tier = (product.tiers || []).find((t) => t.qty === Number(selection.qty));
    if (!tier) {
      return { valid: false, total: 0, breakdown: [], error: "Select a valid quantity tier." };
    }

    const breakdown = [{ label: `${tier.qty} units base`, amount: tier.base_price }];
    let total = tier.base_price;

    const modifiers = product.modifiers || {};
    for (const [groupKey, options] of Object.entries(modifiers)) {
      const chosenKey = selection[groupKey];
      const option = options[chosenKey];
      if (option) {
        breakdown.push({ label: option.label, amount: option.price });
        total += option.price;
      }
    }

    return { valid: true, total, breakdown };
  }

  if (product.pricing_model === "area_sqm") {
    const widthCm = Number(selection.width_cm || 0);
    const heightCm = Number(selection.height_cm || 0);
    const qty = Math.max(1, Number(selection.qty || 1));
    const ratePerSqm = Number(product.rate_per_sqm || 0);
    const minCharge = Number(product.min_charge || 0);

    if (widthCm <= 0 || heightCm <= 0 || ratePerSqm <= 0) {
      return { valid: false, total: 0, breakdown: [], error: "Invalid dimensions or rate." };
    }

    const areaSqm = (widthCm * heightCm) / 10000;
    const unitPrice = Math.max(minCharge, Math.round(areaSqm * ratePerSqm));
    const total = unitPrice * qty;

    return {
      valid: true,
      total,
      breakdown: [
        { label: `${widthCm} × ${heightCm} cm (${areaSqm.toFixed(2)} m²) × ${qty}`, amount: total }
      ]
    };
  }

  return { valid: false, total: 0, breakdown: [], error: `Unsupported pricing model: ${product.pricing_model}` };
}
