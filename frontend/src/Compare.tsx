import { money, type Item } from "./api";

export function Compare({
  items,
  servings,
}: {
  items: Item[];
  servings: number;
}) {
  const prices = items.map((x) => x.price_paise * servings);
  const cheapest = Math.min(...prices);
  const fastest = Math.min(...items.map((x) => x.eta_minutes));
  return (
    <section className="comparison" aria-label="Compare visible options">
      <p>
        On this page · from {money(cheapest)}
        {servings > 1 ? " for " + servings : ""} · quickest delivery {fastest}{" "}
        min
      </p>
      <table aria-label="Visible dishes">
        <thead>
          <tr>
            <th>Dish & kitchen</th>
            <th>Spice</th>
            <th>ETA</th>
            <th>Price</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item, i) => (
            <tr key={item.dish_id}>
              <th scope="row">
                {i + 1}. {item.name}
                <small>{item.restaurant}</small>
              </th>
              <td>{item.spice_level}/5</td>
              <td className={item.eta_minutes === fastest ? "best" : ""}>
                {item.eta_minutes}m
              </td>
              <td className={prices[i] === cheapest ? "best" : ""}>
                {money(prices[i])}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
