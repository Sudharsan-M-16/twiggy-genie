import { useEffect, useRef, useState } from "react";
import { Copy, KeyRound, RefreshCw, ShieldCheck, X } from "lucide-react";
import { json, money, type Cart } from "./api";
import { useExpired } from "./Ticket";

const connectionName = (id: string) =>
  ({
    "twiggy-chatgpt": "ChatGPT",
    "twiggy-claude": "Claude",
    "twiggy-local": "Local MCP client",
  })[id] ?? "Manual token";

type Connection = {
  orders: {
    order_id: string;
    client: string;
    created: string;
    total_paise: number;
  }[];
  active: boolean;
  pending?: boolean;
  client?: string;
  grant_id: string;
  per_order: number;
  per_day: number;
  spent_paise: number;
  rolling_spent_paise: number | null;
  start: string | null;
  end: string | null;
  in_hours: boolean;
  expires: string;
  review?: {
    id: string;
    stage: "confirm" | "extra" | "approved";
    cart: Cart;
    expires: string;
  };
};

const time = (value: string) =>
  new Date(value).toLocaleString("en-IN", {
    timeZone: "Asia/Kolkata",
    day: "numeric",
    month: "short",
    hour: "numeric",
    minute: "2-digit",
  }) + " IST";

export function Assistant({
  token,
  close,
  budget,
}: {
  token: string;
  close: () => void;
  budget: number;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [grant, setGrant] = useState<Connection>();
  const [key, setKey] = useState("");
  const [feedback, setFeedback] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const address = location.origin + "/mcp";
  const review = grant?.review;
  const expired = useExpired(review?.expires);
  useEffect(() => {
    const previous = document.activeElement;
    dialog.current?.showModal();
    const controller = new AbortController();
    json<Connection>("assistant", token, undefined, "GET", controller.signal)
      .then(setGrant)
      .catch((e) => {
        if (!controller.signal.aborted) setError(e.message);
      });
    return () => {
      controller.abort();
      if (previous instanceof HTMLElement) previous.focus();
    };
  }, [token]);
  async function act(
    action: "issue" | "approve" | "refresh" | "revoke" | "decline" | "limits",
    body?: unknown,
  ) {
    setBusy(true);
    setError("");
    setFeedback("");
    setKey("");
    try {
      if (action === "issue") {
        const response = await json<{ token: string }>(
          "assistant",
          token,
          body,
        );
        setKey(response.token);
      } else if (action === "limits") {
        await json("assistant/limits", token, body);
        setFeedback("Limits lowered. Previous approvals have expired.");
      } else if ((action === "approve" || action === "decline") && review) {
        await json("assistant/" + action, token, {
          review_id: review.id,
          total_paise: review.cart.total_paise,
          stage: review.stage,
        });
        if (action === "decline") {
          setFeedback(
            review.stage === "approved"
              ? "Approval withdrawn. Your cart is unchanged."
              : "Request declined. Your cart is unchanged.",
          );
        }
      } else if (action === "revoke") {
        await json("assistant", token, undefined, "DELETE");
        setFeedback("Connection revoked.");
      }
      setGrant(await json<Connection>("assistant", token));
    } catch (e) {
      setGrant(undefined);
      setError(
        action === "approve"
          ? "Approval status unknown. Refresh to check this cart."
          : action === "decline"
            ? "Couldn’t verify the withdrawal. Refresh and check your latest order."
            : action === "limits"
              ? "Refresh and check your limits. At least one must decrease and neither may increase."
              : (e as Error).message,
      );
    } finally {
      setBusy(false);
    }
  }
  async function copy(value: string, label: string) {
    try {
      await navigator.clipboard.writeText(value);
      setFeedback(label + " copied.");
    } catch {
      setFeedback("Select the text and copy it manually.");
    }
  }
  const expiresAt = grant?.active && time(grant.expires);
  return (
    <dialog
      className="bridge"
      aria-labelledby="assistantTitle"
      ref={dialog}
      onCancel={close}
    >
      <div className="row">
        <h2 id="assistantTitle">Your assistant</h2>
        <button type="button" aria-label="Close" onClick={close}>
          <X />
        </button>
      </div>
      <p>
        Give one assistant 24 hours to read orders and edit your cart. You
        approve each purchase here.
      </p>
      {grant?.active && (
        <>
          <div className="limits">
            <ShieldCheck size={19} />
            <div>
              {money(grant.per_order)} per order ·{" "}
              {money(Math.max(0, grant.per_day - grant.spent_paise))} left today
              {grant.client && (
                <small>Connected via {connectionName(grant.client)}</small>
              )}
              <small>Day resets at midnight IST</small>
              {grant.rolling_spent_paise != null && (
                <strong>
                  {money(
                    Math.max(0, grant.per_day - grant.rolling_spent_paise),
                  )}{" "}
                  left across 24 hours
                </strong>
              )}
              {grant.start && (
                <small>
                  {grant.in_hours ? "Ordering open" : "Ordering paused"} ·{" "}
                  {grant.start} to {grant.end} IST
                </small>
              )}
              <small>Access ends {expiresAt}</small>
            </div>
          </div>
          <details
            className="tighten"
            key={[grant.grant_id, grant.per_order, grant.per_day].join(":")}
          >
            <summary>Lower spending limits</summary>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const data = new FormData(e.currentTarget);
                void act("limits", {
                  grant_id: grant.grant_id,
                  per_order: Number(data.get("order")),
                  per_day: Number(data.get("day")),
                });
              }}
            >
              <small>
                Already spent today · {money(grant.spent_paise)}. Lowering
                either limit clears any approval. Reconnect to raise limits.
              </small>
              <SpendFields
                budget={grant.per_order / 100}
                day={grant.per_day / 100}
              />
              <button disabled={busy} className="line">
                Save lower limits
              </button>
            </form>
          </details>
          {review && !expired ? (
            <section
              aria-label="Assistant order review"
              className="ownerReview"
            >
              <h3>{review.cart.items[0]?.restaurant}</h3>
              {review.cart.items.map((item) => (
                <div key={item.dish_id} className="row">
                  <span>
                    {item.quantity} × {item.name}
                  </span>
                  <strong>{money(item.quantity * item.price_paise)}</strong>
                </div>
              ))}
              <small>
                Simulated · {review.cart.eta_minutes} min · Expires{" "}
                {time(review.expires)}
              </small>
              {!grant.in_hours ? (
                <p role="status">
                  Outside ordering hours. Refresh the review when ordering
                  opens.
                </p>
              ) : review.stage === "approved" ? (
                <p role="status">
                  Approved for this cart. Your assistant can now place it once.
                </p>
              ) : (
                <>
                  {review.stage === "extra" && (
                    <p>
                      Above ₹2,000. Confirm the total separately to allow
                      placement.
                    </p>
                  )}
                  <button
                    className="primary"
                    disabled={busy}
                    onClick={() => void act("approve")}
                  >
                    {review.stage === "extra"
                      ? "Give extra approval for "
                      : "Approve "}
                    {money(review.cart.total_paise)}
                  </button>
                </>
              )}
              <button
                type="button"
                className="line revoke"
                disabled={busy}
                onClick={() => void act("decline")}
              >
                {review.stage === "approved"
                  ? "Withdraw approval"
                  : "Decline request"}
              </button>
            </section>
          ) : (
            <p>
              {expired
                ? "Review expired. Request a fresh preview."
                : "No current review. Ask your assistant to preview a cart, then refresh here."}
            </p>
          )}
        </>
      )}
      {!!grant?.orders.length && (
        <section
          aria-label="Orders through assistants"
          className="connectedOrders"
        >
          <h3>Assistant orders</h3>
          <small>Last five placements, including any later cancellations</small>
          {grant.orders.map((order) => (
            <div className="row" key={order.order_id}>
              <span>
                {connectionName(order.client)}
                <small>{time(order.created)}</small>
              </span>
              <strong>{money(order.total_paise)}</strong>
            </div>
          ))}
        </section>
      )}
      {key && (
        <section className="credential">
          <label>
            One-time token
            <input
              type="password"
              readOnly
              value={key}
              autoComplete="off"
              onFocus={(e) => e.currentTarget.select()}
            />
          </label>
          <button className="line" onClick={() => void copy(key, "Token")}>
            <Copy size={16} /> Copy token
          </button>
          <small>
            Save it now in your client’s secret storage. It disappears on
            refresh or close.
          </small>
        </section>
      )}
      <details
        className="connectionDetails"
        key={key ? "issued" : "idle"}
        open={!!key}
      >
        <summary>MCP connection details</summary>
        <label>
          Streamable HTTP endpoint
          <input
            readOnly
            value={address}
            onFocus={(e) => e.currentTarget.select()}
          />
        </label>
        <button className="line" onClick={() => void copy(address, "Endpoint")}>
          <Copy size={16} /> Copy endpoint
        </button>
        <small>
          Send the token as a Bearer credential in the Authorization header.
          Never paste it into a chat.
        </small>
      </details>
      {error && <p role="alert">{error}</p>}
      {feedback && <p role="status">{feedback}</p>}
      {grant?.pending && (
        <p role="status">
          Waiting for your assistant to finish connecting. Revoke access to
          cancel.
        </p>
      )}
      {grant && !grant.active && !grant.pending && (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const data = new FormData(e.currentTarget);
            void act("issue", {
              per_day: Number(data.get("day")),
              per_order: Number(data.get("order")),
              ...guardrails(data),
            });
          }}
        >
          <SpendFields budget={budget} />
          <PurchaseWindow />
          <button className="primary" disabled={busy}>
            <KeyRound size={16} /> Create connection
          </button>
          <small>
            Your profile budget still applies. Reconnecting keeps today’s spend.
          </small>
        </form>
      )}
      {(grant?.active || grant?.pending || error) && (
        <div className="row">
          <button disabled={busy} onClick={() => void act("refresh")}>
            <RefreshCw size={16} />
            Refresh review
          </button>
          <button
            disabled={busy}
            className="revoke"
            onClick={() => void act("revoke")}
          >
            Revoke access
          </button>
        </div>
      )}
      {!grant && !error && <p role="status">Checking access…</p>}
    </dialog>
  );
}

function guardrails(data?: FormData) {
  return {
    rolling: data?.has("rolling") ?? false,
    start: data?.get("start") ?? null,
    end: data?.get("end") ?? null,
  };
}

function PurchaseWindow() {
  const [scheduled, setScheduled] = useState(false);
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const same = Boolean(start && start === end);
  return (
    <fieldset className="purchaseWindow">
      <legend>Extra controls</legend>
      <label className="windowToggle">
        <input type="checkbox" name="rolling" />
        Also limit any 24 hours
      </label>
      <small>
        Count the last 24 hours even after midnight. Cancelled orders still
        count.
      </small>
      <label className="windowToggle">
        <input
          type="checkbox"
          checked={scheduled}
          onChange={(e) => setScheduled(e.target.checked)}
        />
        Set ordering hours
      </label>
      {scheduled && (
        <>
          <div className="hourPair">
            <label>
              From (IST)
              <input
                name="start"
                type="time"
                required
                value={start}
                onChange={(e) => setStart(e.target.value)}
              />
            </label>
            <label>
              Until (IST)
              <input
                name="end"
                type="time"
                required
                value={end}
                aria-invalid={same}
                ref={(node) => {
                  node?.setCustomValidity(
                    same ? "Choose two different times." : "",
                  );
                }}
                onChange={(e) => setEnd(e.target.value)}
              />
            </label>
          </div>
          <small role="status">
            {same
              ? "Choose two different times."
              : start && end && end < start
                ? "Ends the next day."
                : "Ordering stops at the end time."}
          </small>
          <small>
            Outside these hours your assistant can still edit the cart. Checkout
            stays closed.
          </small>
        </>
      )}
    </fieldset>
  );
}

function SpendFields({ budget, day }: { budget: number; day?: number }) {
  return (
    <div className="row">
      {["order", "day"].map((unit) => (
        <label key={unit}>
          Per {unit} (₹)
          <input
            type="number"
            name={unit}
            min="1"
            max={day === undefined ? 1000000 : unit === "day" ? day : budget}
            required
            step="0.01"
            defaultValue={unit === "day" ? (day ?? budget) : budget}
          />
        </label>
      ))}
    </div>
  );
}

export function Consent({
  request,
  token,
  budget,
  close,
}: {
  request: string;
  token: string;
  budget: number;
  close: () => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [client, setClient] = useState<{ name: string; host: string }>();
  const [checked, setChecked] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    const previous = document.activeElement;
    dialog.current?.showModal();
    const controller = new AbortController();
    json<{ name: string; host: string }>(
      "assistant/oauth/details",
      token,
      { request },
      "POST",
      controller.signal,
    )
      .then(setClient)
      .catch(() => {
        if (!controller.signal.aborted)
          setError(
            "This connection request is invalid. Restart from your assistant.",
          );
      });
    return () => {
      controller.abort();
      if (previous instanceof HTMLElement) previous.focus();
    };
  }, [request, token]);
  async function decide(allow: boolean, data?: FormData) {
    if (!client || busy || (allow && !checked)) return;
    setBusy(true);
    try {
      const result = await json<{ redirect: string }>(
        "assistant/oauth/decision",
        token,
        {
          request,
          allow,
          per_order: Number(data?.get("order") ?? budget),
          per_day: Number(data?.get("day") ?? budget),
          ...guardrails(data),
        },
      );
      const url = new URL(result.redirect);
      if (
        url.host !== client.host ||
        url.username ||
        url.password ||
        (url.protocol !== "https:" &&
          !(url.protocol === "http:" && url.hostname === "127.0.0.1"))
      )
        throw new Error();
      if (dialog.current?.open) location.replace(url.href);
    } catch {
      setError(
        "Couldn’t verify the connection. Check Your assistant before trying again.",
      );
      setBusy(false);
    }
  }
  return (
    <dialog
      className="bridge consent"
      aria-labelledby="connectionTitle"
      ref={dialog}
      onCancel={(e) => (busy ? e.preventDefault() : close())}
    >
      <div className="row">
        <h2 id="connectionTitle">
          {client ? "Connect " + client.name + "?" : "Connect an assistant"}
        </h2>
        <button
          type="button"
          aria-label="Close"
          disabled={busy}
          onClick={close}
        >
          <X />
        </button>
      </div>
      {error && <p role="alert">{error}</p>}
      {!client && !error && <p role="status">Checking connection…</p>}
      {client && !error && (
        <>
          <p>
            For 24 hours, this assistant can browse dishes, edit your cart, read
            orders and request checkout.
          </p>
          <div className="limits">
            <ShieldCheck aria-hidden="true" size={21} />
            <div>
              <strong>You approve every order</strong>
              <small>
                Review the exact cart in Genie. Above ₹2,000, confirm the total
                a second time.
              </small>
            </div>
          </div>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void decide(true, new FormData(e.currentTarget));
            }}
          >
            <SpendFields budget={budget} />
            <PurchaseWindow />
            <small>
              Your profile budget still applies. Connecting replaces any current
              assistant and keeps today’s spend until midnight IST.
            </small>
            <label className="verifyClient">
              <input
                type="checkbox"
                required
                checked={checked}
                onChange={(e) => setChecked(e.target.checked)}
              />
              <span>
                I started this request at <strong>{client.host}</strong>.
              </span>
            </label>
            <div className="row">
              <button
                type="button"
                disabled={busy}
                onClick={() => void decide(false)}
              >
                Decline
              </button>
              <button
                className="primary"
                type="submit"
                disabled={!checked || busy}
              >
                Allow access
              </button>
            </div>
          </form>
        </>
      )}
    </dialog>
  );
}
