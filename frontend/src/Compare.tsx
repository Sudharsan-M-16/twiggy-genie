import { Minus, Plus, Utensils } from "lucide-react";
import { chooseTable, type Priority } from "./pairing";
import { art } from "./food";
import { useRef, useState } from "react";
import { money, type Cart, type Item } from "./api";

export function Compare({
  items,
  menu,
  servings,
  cart,
  cap,
}: {
  items: Item[];
  menu?: Item[];
  servings: number;
  cart?: Cart;
  cap: number;
}) {
  // This is a local what-if calculation. Card order and the actual add quantity stay unchanged.
  const [count, setCount] = useState(servings);
  const plus = useRef<HTMLButtonElement>(null);
  const kitchen = cart?.items[0]?.restaurant_id;
  const remaining =
    Math.min(cap, cart?.budget_paise ?? cap) - (cart?.total_paise ?? 0);
  const choices = items.map((item) => {
    const price = item.price_paise * count;
    const eta = Math.max(cart?.eta_minutes ?? 0, item.eta_minutes);
    const balance = remaining - price;
    const prior =
      cart?.items.find((line) => line.dish_id === item.dish_id)?.quantity ?? 0;
    const issue =
      kitchen && kitchen !== item.restaurant_id
        ? "Separate order"
        : cart?.error
          ? "Check cart"
          : count + prior > 20
            ? "20 maximum"
            : "";
    return { item, price, balance, issue, eta };
  });
  const fits = choices.filter((x) => !x.issue && x.balance >= 0);
  const cheapest = Math.min(...fits.map((x) => x.price));
  const fastest = Math.min(...fits.map((x) => x.eta));
  return (
    <section className="comparison" aria-label="Compare visible options">
      <div className="portionPlan">
        <h3>Plan your portions</h3>
        <div className="portionControl">
          <button
            aria-label="Compare one fewer portion"
            disabled={count === 1}
            onClick={() => setCount(count - 1)}
          >
            <Minus size={16} />
          </button>
          <b>{count}</b>
          <button
            ref={plus}
            aria-label="Compare one more portion"
            disabled={count >= 20}
            onClick={() => setCount(count + 1)}
          >
            <Plus size={16} />
          </button>
        </div>
      </div>
      <p role="status" aria-atomic="true">
        {count} {count === 1 ? "portion" : "portions"} ·{" "}
        {cart?.error ? (
          "Check your cart before adding"
        ) : (
          <>
            {money(remaining)} available · {fits.length}{" "}
            {fits.length === 1 ? "match" : "matches"}
          </>
        )}
      </p>
      {count === 1 &&
        menu &&
        cart &&
        !cart.error &&
        cart.budget_paise !== undefined && (
          <button
            className="tryPair"
            onClick={() => {
              plus.current?.focus({ preventScroll: true });
              setCount(2);
            }}
          >
            <Utensils size={15} aria-hidden /> Compare meals for two
          </button>
        )}
      {count >= 2 &&
        menu &&
        cart &&
        !cart.error &&
        cart.budget_paise !== undefined && (
          <TablePlan count={count} menu={menu} cart={cart} cap={cap} />
        )}
      <table aria-label="Visible dishes">
        <thead>
          <tr>
            <th>Dish & kitchen</th>
            <th>Spice</th>
            <th>ETA</th>
            <th>Total</th>
          </tr>
        </thead>
        <tbody>
          {choices.map(({ item, price, balance, issue, eta }, i) => {
            const fitsHere = !issue && balance >= 0;
            return (
              <tr key={item.dish_id}>
                <th scope="row">
                  {i + 1}. {item.name}
                  <small>{item.restaurant}</small>
                </th>
                <td>{item.spice_level}/5</td>
                <td className={fitsHere && eta === fastest ? "best" : ""}>
                  {eta}m
                </td>
                <td className={fitsHere && price === cheapest ? "best" : ""}>
                  {money(price)}
                  <small className={fitsHere ? "within" : "outside"}>
                    {issue ||
                      (balance === 0
                        ? "Exact fit"
                        : money(Math.abs(balance)) +
                          (balance < 0 ? " over" : " left"))}
                  </small>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <small className="comparisonNote">
        Estimates only. The cart and the portions on each card stay unchanged.
      </small>
    </section>
  );
}

const criteria = [
  ["price", "Lowest total"],
  ["speed", "Soonest"],
  ["heat", "Mildest"],
] as const;

function TablePlan({
  count,
  menu,
  cart,
  cap,
}: {
  count: number;
  menu: Item[];
  cart: Cart;
  cap: number;
}) {
  const [priority, setPriority] = useState<Priority>("price");
  const [mild, setMild] = useState(false);
  const plan = chooseTable(menu, cart, cap, priority, count, mild);
  const title = count === 2 ? "Two at one table" : "Table for " + count;
  const servings = count === 2 ? "two" : count;
  const cheapest =
    priority === "price"
      ? plan
      : chooseTable(menu, cart, cap, "price", count, mild);
  const remaining = Math.min(cap, cart.budget_paise ?? cap) - cart.total_paise;
  return (
    <section className="pairPlan" aria-label={title}>
      <h4>
        <Utensils size={17} aria-hidden />
        {title}
      </h4>
      <label className="mildSeat">
        <input
          type="checkbox"
          checked={mild}
          onChange={(e) => setMild(e.currentTarget.checked)}
        />
        Include one mild dish (0–1/5)
      </label>
      {plan?.items ? (
        <>
          <div
            role="group"
            aria-label={count === 2 ? "Prioritize a pair" : "Prioritize a mix"}
            className="pairControls"
          >
            {criteria.map(([value, title]) => (
              <button
                key={value}
                onClick={() => setPriority(value)}
                aria-pressed={priority === value}
              >
                {title}
              </button>
            ))}
          </div>
          <div aria-live="polite" aria-atomic="true">
            <div className="pairTotal">
              <span>
                {plan.items[0].restaurant} · {plan.minutes} min
              </span>
              <b>
                {money(plan.price)} · {money(remaining - plan.price)} left
              </b>
            </div>
            {cheapest?.items && plan.price > cheapest.price && (
              <small className="tradeoff">
                {priority === "speed"
                  ? cheapest.minutes - plan.minutes + " min sooner"
                  : "Peak spice drops from " +
                    cheapest.heat +
                    " to " +
                    plan.heat +
                    "/5"}{" "}
                for {money(plan.price - cheapest.price)} more than the lowest
                total.
              </small>
            )}
            <div className="pairDishes">
              {plan.items.map((item) => (
                <div key={item.dish_id}>
                  <span
                    aria-hidden
                    className="thumb"
                    style={art(item.dish_id, item)}
                  />
                  <div>
                    <b>{item.name}</b>
                    <small>
                      {money(item.price_paise)} · Spice {item.spice_level}/5
                    </small>
                    {item.allergens.length > 0 && (
                      <small className="pairLabels">
                        Contains{" "}
                        {item.allergens
                          .map((x) => x.replaceAll("_", " "))
                          .join(", ")}
                      </small>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
          <small>
            One of each from this menu. The table compares {servings} of the
            same dish.
          </small>
        </>
      ) : (
        <p aria-live="polite">
          {plan ? (
            <>
              The cheapest mix of {servings} different dishes from one kitchen
              {mild ? " with a mild option" : ""} is{" "}
              <b>{money(plan.shortfall)} over</b> your remaining budget.
            </>
          ) : mild ? (
            "No mix with a mild dish fits this menu. Try another kitchen."
          ) : count === 2 ? (
            "No two different dishes share an eligible kitchen here. Try a different filter."
          ) : (
            "No mix of " +
            count +
            " different dishes from one kitchen here. Check repeated portions in the table."
          )}
        </p>
      )}
    </section>
  );
}
