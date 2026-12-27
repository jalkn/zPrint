import { formatCOP } from "./pricing.js";

// Build a clean plain-text order summary for WhatsApp or clipboard
export function buildOrderText({ product, selection, quote, artworkStatus, currency = "COP" }) {
  const lines = [
    "ZPRINT STUDIO — New Order Request",
    `Product: ${product.name} (${product.size_label || ""})`.trim(),
    `Quantity: ${selection.qty} units`,
  ];

  const modifiers = product.modifiers || {};
  for (const [key, options] of Object.entries(modifiers)) {
    const chosen = options[selection[key]];
    if (chosen) lines.push(`${key}: ${chosen.label}`);
  }

  lines.push(`Artwork: ${artworkStatus}`);
  lines.push(`Estimated Total: ${formatCOP(quote.total, currency)}`);
  return lines.join("\n");
}

export function buildWhatsAppUrl(text, phone = "") {
  const cleanPhone = phone.replace(/\D/g, "");
  const encoded = encodeURIComponent(text);
  return cleanPhone
    ? `https://wa.me/${cleanPhone}?text=${encoded}`
    : `https://wa.me/?text=${encoded}`;
}
