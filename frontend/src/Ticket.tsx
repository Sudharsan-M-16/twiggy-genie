import { useEffect, useState } from "react";
import { Utensils, ArrowUpRight } from "lucide-react";
import { type Cart, money } from "./api";

// The browser can retire an expired preview, never extend one or authorize checkout.
export function useExpired(expires?: string) {
  const [elapsed, setElapsed] = useState<string>();
  useEffect(() => {
    if (!expires) return;
    const deadline = Date.parse(expires);
    if (!Number.isFinite(deadline)) return;
    const check = () => {
      if (Date.now() >= deadline) setElapsed(expires);
    };
    const timeout = window.setTimeout(
      check,
      Math.max(0, deadline - Date.now() + 1),
    );
    document.addEventListener("visibilitychange", check);
    return () => {
      window.clearTimeout(timeout);
      document.removeEventListener("visibilitychange", check);
    };
  }, [expires]);
  return (
    !!expires && (elapsed === expires || !Number.isFinite(Date.parse(expires)))
  );
}

export function TicketHead({
  cart,
  cap,
  diet,
  avoid,
  status,
  openMenu,
  busy,
}: {
  cart: Cart;
  cap: number;
  diet: string;
  avoid: string[];
  status: string;
  openMenu: () => void;
  busy: boolean;
}) {
  const kitchen = cart.items[0];
  const remaining = cap - cart.total_paise;
  return (
    <section className="slip" aria-label="Ticket details">
      <div className="slip-id">
        <span>Kitchen ticket</span>
        <span>Rev. {String(cart.revision).padStart(2, "0")}</span>
      </div>
      {kitchen && (
        <button
          type="button"
          className="activeKitchen"
          disabled={busy}
          onClick={openMenu}
          aria-label={"Browse this kitchen: " + kitchen.restaurant}
        >
          <Utensils size={15} />
          <span data-testid="active-kitchen">{kitchen.restaurant}</span>
          <ArrowUpRight size={16} />
        </button>
      )}
      <div className="rules">
        {diet} profile{avoid.length > 0 && <> · Avoid {avoid.join(", ")}</>}
      </div>
      <div className="balance" data-testid="balance">
        <span>{remaining < 0 ? "Over budget" : "Remaining"}</span>
        <b>{money(Math.abs(remaining))}</b>
      </div>
      <meter
        min={0}
        max={Math.max(1, cap)}
        value={Math.min(cart.total_paise, cap)}
        aria-label="Budget used"
        aria-valuetext={money(cart.total_paise) + " of " + money(cap)}
      />
      <div className="slip-id">
        <span>Spent {money(cart.total_paise)}</span>
        <span>Limit {money(cap)}</span>
      </div>
      <div role="status" aria-atomic="true">
        <span key={status + cart.revision} className="imprint">
          {status}
        </span>
      </div>
    </section>
  );
}
