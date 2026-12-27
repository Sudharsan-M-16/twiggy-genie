export type Profile = {
  diet: string;
  city: string;
  budget: number;
  address?: string;
  allergens: string[];
};
export type Item = {
  available: boolean;
  dish_id: string;
  name: string;
  quantity: number;
  restaurant: string;
  cuisine: string;
  restaurant_id: string;
  kind: string;
  allergens: string[];
  rating: number;
  eta_minutes: number;
  spice_level: number;
  price_paise: number;
};
export type Cart = {
  items: Item[];
  total_paise: number;
  budget_paise?: number;
  eta_minutes: number;
  revision: number;
  error?: string;
  approval_required?: boolean;
  expires_at?: string;
};
export type Order = Cart & {
  order_id: string;
  status: string;
  timeline: { at: string; status: string }[];
};
export type State = {
  version: number;
  online: boolean;
  history: { user: string; reply: string }[];
  cart?: Cart;
  preview?: Cart;
  stage?: string;
  candidates?: Item[];
  alternatives?: Item[];
  servings?: number;
  order?: Order;
  limits?: Record<string, unknown>;
};
export type Trace = {
  name: string;
  ok: boolean;
  count: number;
  ms: number;
  args: Record<string, unknown>;
  error?: string;
};
export type Command = Record<string, string | number>;
export class RateLimited extends Error {
  constructor() {
    super("Too many requests. Try again in a minute.");
  }
}

export async function request(
  path: string,
  token = "",
  data?: unknown,
  method = data ? "POST" : "GET",
  signal?: AbortSignal,
) {
  const r = await fetch("/api/" + path, {
    method,
    signal,
    headers: {
      ...(token
        ? {
            Authorization: token.startsWith("Session ")
              ? token
              : "Bearer " + token,
          }
        : {}),
      ...(data ? { "Content-Type": "application/json" } : {}),
    },
    body: data ? JSON.stringify(data) : undefined,
  });
  if (r.status === 429) throw new RateLimited();
  if (!r.ok)
    throw new Error(
      (
        {
          401: "Please sign in again or check your credentials.",
          409: "This account exists or this view is stale. Refresh your cart.",
          422: "Check the fields and try again.",
        } as Record<number, string>
      )[r.status] || "Service unavailable. Try again.",
    );
  return r;
}
export async function json<T>(...args: Parameters<typeof request>): Promise<T> {
  return (await request(...args)).json();
}
export async function stream(
  r: Response,
  event: (e: State & Trace & { type: string; message: string }) => void,
) {
  const reader = r.body!.pipeThrough(new TextDecoderStream()).getReader();
  let pending = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    const parts = (pending + value).split("\n\n");
    pending = parts.pop() || "";
    for (const data of parts)
      if (data.startsWith("data: ")) event(JSON.parse(data.slice(6)));
  }
}

export const money = (value: number) =>
  "₹" + (value / 100).toLocaleString("en-IN", { maximumFractionDigits: 2 });
