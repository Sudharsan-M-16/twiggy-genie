import { useEffect, useRef, useState } from "react";
import { Copy, KeyRound, RefreshCw, ShieldCheck, X } from "lucide-react";
import { json, money, type Cart } from "./api";
import { useExpired } from "./Ticket";

type Connection = {
  active: boolean;
  per_order: number;
  per_day: number;
  spent_paise: number;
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
    action: "issue" | "approve" | "refresh" | "revoke",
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
      } else if (action === "approve" && review) {
        await json("assistant/approve", token, {
          review_id: review.id,
          total_paise: review.cart.total_paise,
          stage: review.stage,
        });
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
        Connect one trusted MCP client for 24 hours. It can read orders and edit
        your cart. Only you can authorize checkout here.
      </p>
      {grant?.active && (
        <>
          <div className="limits">
            <ShieldCheck size={19} />
            <div>
              {money(grant.per_order)} per order ·{" "}
              {money(Math.max(0, grant.per_day - grant.spent_paise))} left today
              <small>Resets at midnight IST · Access ends {expiresAt}</small>
            </div>
          </div>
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
              {review.stage === "approved" ? (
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
        Send the token as a Bearer credential in the Authorization header. Never
        paste it into a chat.
      </small>
      {error && <p role="alert">{error}</p>}
      {feedback && <p role="status">{feedback}</p>}
      {grant && !grant.active && (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const data = new FormData(e.currentTarget);
            void act("issue", {
              per_day: Number(data.get("day")),
              per_order: Number(data.get("order")),
            });
          }}
        >
          <div className="row">
            {["order", "day"].map((unit) => (
              <label key={unit}>
                Per {unit} (₹)
                <input
                  type="number"
                  name={unit}
                  min="1"
                  max="1000000"
                  required
                  step="0.01"
                  defaultValue={budget}
                />
              </label>
            ))}
          </div>
          <button className="primary" disabled={busy}>
            <KeyRound size={16} /> Create connection
          </button>
          <small>
            Your profile budget still applies. Reconnecting keeps today’s spend.
          </small>
        </form>
      )}
      {(grant?.active || error) && (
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
