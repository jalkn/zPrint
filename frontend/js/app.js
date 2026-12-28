import { loadCatalog, getProductById } from "./catalog.js";
import { calculatePrice, formatCOP } from "./pricing.js";
import { buildOrderText, buildWhatsAppUrl } from "./order.js";

const state = {
  catalog: null,
  activeProductId: "business_cards",
  selection: {
    qty: 250,
    sides: "4x4",
    finish: "matte",
    corners: "square"
  },
  artworkStatus: "I have a print-ready PDF"
};

const ARTWORK_OPTIONS = [
  "I have a print-ready PDF",
  "I need design help",
  "Use a template"
];

function renderProductStrip() {
  const strip = document.getElementById("product-strip");
  strip.innerHTML = "";

  for (const p of state.catalog.products) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "product-tab" + (p.id === state.activeProductId ? " active" : "");
    btn.disabled = p.status !== "active";
    btn.innerHTML = `
      <span class="name">${p.name}</span>
      <span class="badge">${p.status === "active" ? p.size_label || "Available" : "Coming Soon"}</span>
    `;
    if (p.status === "active") {
      btn.addEventListener("click", () => {
        state.activeProductId = p.id;
        renderProductStrip();
        updateUI();
      });
    }
    strip.appendChild(btn);
  }
}

function renderConfigurator(product) {
  const container = document.getElementById("configurator");
  container.innerHTML = "";

  // Row 1: Quantity tiers
  const qtyRow = document.createElement("div");
  qtyRow.className = "spec-row";
  qtyRow.setAttribute("aria-label", "Quantity");
  const qtyGrid = document.createElement("div");
  qtyGrid.className = "option-grid";

  for (const tier of product.tiers) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "option-btn" + (state.selection.qty === tier.qty ? " selected" : "");
    btn.textContent = `${tier.qty.toLocaleString()} units`;
    btn.addEventListener("click", () => {
      state.selection.qty = tier.qty;
      updateUI();
    });
    qtyGrid.appendChild(btn);
  }
  qtyRow.appendChild(qtyGrid);
  container.appendChild(qtyRow);

  // Rows 2-4: Modifiers (Sides, Finish, Corners)
  for (const [groupKey, options] of Object.entries(product.modifiers || {})) {
    const row = document.createElement("div");
    row.className = "spec-row";
    row.setAttribute("aria-label", groupKey);

    const grid = document.createElement("div");
    grid.className = "option-grid";

    for (const [optKey, opt] of Object.entries(options)) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "option-btn" + (state.selection[groupKey] === optKey ? " selected" : "");
      const priceHint = opt.price > 0 ? ` (+${formatCOP(opt.price, state.catalog.currency)})` : "";
      btn.textContent = `${opt.label}${priceHint}`;
      btn.addEventListener("click", () => {
        state.selection[groupKey] = optKey;
        updateUI();
      });
      grid.appendChild(btn);
    }

    row.appendChild(grid);
    container.appendChild(row);
  }

  // Row 5: Artwork status
  const artRow = document.createElement("div");
  artRow.className = "spec-row";
  artRow.setAttribute("aria-label", "Artwork Status");
  const artGrid = document.createElement("div");
  artGrid.className = "option-grid";

  for (const label of ARTWORK_OPTIONS) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "option-btn" + (state.artworkStatus === label ? " selected" : "");
    btn.textContent = label;
    btn.addEventListener("click", () => {
      state.artworkStatus = label;
      updateUI();
    });
    artGrid.appendChild(btn);
  }
  artRow.appendChild(artGrid);
  container.appendChild(artRow);
}

function renderSummary(product, quote) {
  const breakdownEl = document.getElementById("breakdown");
  breakdownEl.innerHTML = "";

  for (const item of quote.breakdown) {
    const li = document.createElement("li");
    li.innerHTML = `<span>${item.label}</span><strong>${formatCOP(item.amount, state.catalog.currency)}</strong>`;
    breakdownEl.appendChild(li);
  }

  document.getElementById("total-value").textContent = formatCOP(quote.total, state.catalog.currency);
  document.getElementById("turnaround").textContent = product.turnaround_days
    ? `Estimated turnaround: ${product.turnaround_days}`
    : "";
}

function updateUI() {
  const product = getProductById(state.catalog, state.activeProductId);
  if (!product) return;
  const quote = calculatePrice(product, state.selection);
  renderConfigurator(product);
  renderSummary(product, quote);
}

async function init() {
  try {
    state.catalog = await loadCatalog("./data/products.json");
    renderProductStrip();
    updateUI();

    const statusMsg = document.getElementById("status-msg");

    document.getElementById("btn-whatsapp").addEventListener("click", () => {
      const product = getProductById(state.catalog, state.activeProductId);
      const quote = calculatePrice(product, state.selection);
      const text = buildOrderText({
        product,
        selection: state.selection,
        quote,
        artworkStatus: state.artworkStatus,
        currency: state.catalog.currency
      });
      window.open(buildWhatsAppUrl(text), "_blank", "noopener,noreferrer");
    });

    document.getElementById("btn-copy").addEventListener("click", async () => {
      const product = getProductById(state.catalog, state.activeProductId);
      const quote = calculatePrice(product, state.selection);
      const text = buildOrderText({
        product,
        selection: state.selection,
        quote,
        artworkStatus: state.artworkStatus,
        currency: state.catalog.currency
      });
      await navigator.clipboard.writeText(text);
      statusMsg.textContent = "Order summary copied to clipboard.";
      setTimeout(() => { statusMsg.textContent = ""; }, 2600);
    });
  } catch (err) {
    document.getElementById("configurator").innerHTML = `<p style="color:var(--jako-text);">${err.message}</p>`;
  }
}

init();

// Header controls: Settings drawer & Light/Dark theme toggle
const drawer = document.getElementById("settings-drawer");
const backdrop = document.getElementById("drawer-backdrop");
const toggleDrawer = (open) => {
  drawer?.classList.toggle("open", open);
  backdrop?.classList.toggle("open", open);
};
document.getElementById("btn-settings")?.addEventListener("click", () => toggleDrawer(true));
document.getElementById("btn-drawer-close")?.addEventListener("click", () => toggleDrawer(false));
backdrop?.addEventListener("click", () => toggleDrawer(false));

const root = document.documentElement;
const savedTheme = localStorage.getItem("zprint-theme") || "dark";
root.setAttribute("data-theme", savedTheme);

document.getElementById("btn-theme")?.addEventListener("click", () => {
  const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
  root.setAttribute("data-theme", next);
  localStorage.setItem("zprint-theme", next);
});




