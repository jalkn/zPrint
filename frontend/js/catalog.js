// Loads and queries the ZPRINT product catalog
export async function loadCatalog(url = "./data/products.json") {
  const res = await fetch(url);
  if (!res.ok) {
    throw new Error(`Failed to load catalog (${res.status}): ${url}`);
  }
  const data = await res.json();
  if (!data || !Array.isArray(data.products)) {
    throw new Error("Invalid catalog schema: missing products array.");
  }
  return data;
}

export function getProductById(catalog, id) {
  return catalog.products.find((p) => p.id === id) || null;
}

export function getActiveProducts(catalog) {
  return catalog.products.filter((p) => p.status === "active");
}
