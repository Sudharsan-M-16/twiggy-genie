import type { Cart, Item } from "./api";

export type Priority = "price" | "speed" | "heat";
type Pair = {
  items: [Item, Item];
  price: number;
  heat: number;
  minutes: number;
  shortfall?: never;
};

const family = (item: Item) => item.name.split(" (")[0].toLowerCase();

// Enumerate at most 780 pairs from one server result. Keep the source order
// as the last tie break so ordinal selections are independent of this view.
export function choosePair(
  menu: Item[],
  cart: Cart,
  cap: number,
  priority: Priority,
): Pair | { shortfall: number; items?: never } | undefined {
  if (cart.error || cart.budget_paise === undefined) return;
  const remaining = Math.min(cap, cart.budget_paise) - cart.total_paise;
  const kitchen = cart.items[0]?.restaurant_id;
  const options = menu.filter(
    (item) =>
      item.available &&
      Array.isArray(item.allergens) &&
      (!kitchen || item.restaurant_id === kitchen) &&
      !cart.items.some(
        (line) => line.dish_id === item.dish_id && line.quantity >= 20,
      ),
  );
  const score = (pair: Pair) =>
    priority === "heat"
      ? pair.heat
      : priority === "speed"
        ? pair.minutes
        : pair.price;
  let best: Pair | undefined;
  let gap = Infinity;
  for (const [i, a] of options.entries()) {
    for (const b of options.slice(i + 1)) {
      if (
        a.restaurant_id !== b.restaurant_id ||
        a.dish_id === b.dish_id ||
        family(a) === family(b)
      )
        continue;
      const price = a.price_paise + b.price_paise;
      if (price > remaining) {
        gap = Math.min(gap, price - remaining);
        continue;
      }
      const next: Pair = {
        items: [a, b],
        price,
        heat: Math.max(a.spice_level, b.spice_level),
        minutes: Math.max(cart.eta_minutes, a.eta_minutes, b.eta_minutes),
      };
      if (
        !best ||
        score(next) < score(best) ||
        (score(next) === score(best) && price < best.price)
      )
        best = next;
    }
  }
  return best ?? (Number.isFinite(gap) ? { shortfall: gap } : undefined);
}
