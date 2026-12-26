import type { Cart, Item } from "./api";

export type Priority = "price" | "speed" | "heat";
type Table = {
  items: Item[];
  price: number;
  heat: number;
  minutes: number;
  shortfall?: never;
};
type Choice = Table | { shortfall: number; items?: never } | undefined;
const family = (item: Item) => item.name.split(" (")[0].trim().toLowerCase();

// Work only with the server's filtered results. No change to spoken ordinals.
// At a fixed heat or ETA ceiling, pick the cheapest distinct families.
// If one mild dish is needed, try each eligible anchor. Every valid table
// has such an anchor and its actual maximum occurs at an observed ceiling.
export function chooseTable(
  menu: Item[],
  cart: Cart,
  cap: number,
  priority: Priority,
  count: number,
  mild: boolean,
): Choice {
  if (
    cart.error ||
    cart.budget_paise === undefined ||
    !Number.isInteger(count) ||
    count < 2 ||
    count > 20
  )
    return;
  const remaining = Math.min(cap, cart.budget_paise) - cart.total_paise;
  const kitchen = cart.items[0]?.restaurant_id;
  const kitchens = new Map<string, Item[]>();
  for (const item of menu) {
    if (
      !item.available ||
      !Array.isArray(item.allergens) ||
      (kitchen && item.restaurant_id !== kitchen) ||
      cart.items.some(
        (line) => line.dish_id === item.dish_id && line.quantity >= 20,
      )
    )
      continue;
    const group = kitchens.get(item.restaurant_id) ?? [];
    group.push(item);
    kitchens.set(item.restaurant_id, group);
  }
  const limit = (item: Item) =>
    priority === "heat"
      ? item.spice_level
      : priority === "speed"
        ? Math.max(cart.eta_minutes, item.eta_minutes)
        : 0;
  let best: Table | undefined;
  let bestLimit = Infinity;
  let gap = Infinity;
  for (const dishes of kitchens.values()) {
    if (dishes.length < count) continue;
    dishes.sort((a, b) => a.price_paise - b.price_paise);
    const limits = Array.from(new Set(dishes.map(limit))).sort((a, b) => a - b);
    for (const ceiling of limits) {
      if (ceiling > bestLimit) break;
      const eligible = dishes.filter((item) => limit(item) <= ceiling);
      const anchors = mild
        ? eligible.filter((x) => x.spice_level <= 1)
        : [undefined];
      for (const anchor of anchors) {
        const selected = new Map<string, Item>();
        if (anchor) selected.set(family(anchor), anchor);
        for (const dish of eligible) {
          if (!selected.has(family(dish))) selected.set(family(dish), dish);
          if (selected.size === count) break;
        }
        if (selected.size < count) continue;
        const items = Array.from(selected.values());
        const price = items.reduce((sum, x) => sum + x.price_paise, 0);
        if (price > remaining) {
          gap = Math.min(gap, price - remaining);
          continue;
        }
        if (best && ceiling === bestLimit && price >= best.price) continue;
        bestLimit = ceiling;
        best = {
          items,
          price,
          heat: Math.max(...items.map((x) => x.spice_level)),
          minutes: Math.max(
            cart.eta_minutes,
            ...items.map((x) => x.eta_minutes),
          ),
        };
      }
    }
  }
  if (best) {
    best.items.sort((a, b) => menu.indexOf(a) - menu.indexOf(b));
    return best;
  }
  return Number.isFinite(gap) ? { shortfall: gap } : undefined;
}

export function choosePair(
  menu: Item[],
  cart: Cart,
  cap: number,
  priority: Priority,
) {
  return chooseTable(menu, cart, cap, priority, 2, false);
}
