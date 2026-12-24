import { useState } from "react";
import { UsersRound } from "lucide-react";
import { json, money, type Item } from "./api";

const incoming = new URLSearchParams(location.hash.slice(1)).get("join");
if (incoming) history.replaceState(null, "", location.pathname);

type Reply = {
  ok: boolean;
  error?: string;
  active?: boolean;
  expires?: string;
  invite?: string;
  contributions?: { items: Item[] }[];
};
export function Group({
  token,
  busy,
  qty,
  review,
}: {
  token: string;
  busy: boolean;
  qty: number;
  review: () => Promise<void>;
}) {
  const [expanded, expand] = useState(!!incoming),
    [info, set] = useState<Reply>(),
    [notice, show] = useState(""),
    [working, wait] = useState(false);
  const proposals = (info?.contributions ?? []).map(({ items }) => ({
    items,
    subtotal: items.reduce(
      (sum, item) => sum + item.price_paise * item.quantity,
      0,
    ),
  }));
  const locked = busy || working || !token;
  async function run(action: string) {
    wait(true);
    show("");
    try {
      const result = await json<Reply>("group", token, {
        action,
        ...(incoming ? { invite: incoming } : {}),
      });
      if (!result.ok) {
        show((result.error || "Retry").replaceAll("_", " "));
        return;
      }
      switch (action) {
        case "create":
          set({ ...result, active: true });
          break;
        case "status":
          set({ ...result, invite: result.active ? info?.invite : undefined });
          break;
        case "combine":
          set(undefined);
          expand(false);
          await review();
          break;
        case "revoke":
          set(undefined);
          show("Invite revoked.");
          break;
        case "withdraw":
          show("Contribution withdrawn.");
          break;
        default:
          show("Shared with host. Your personal cart stays separate.");
      }
    } catch (e) {
      show((e as Error).message);
    } finally {
      wait(false);
    }
  }
  return (
    <div className="groupPanel">
      <button
        className="sub"
        aria-expanded={expanded}
        disabled={locked}
        onClick={() => {
          expand(!expanded);
          if (!expanded && !incoming) void run("status");
        }}
      >
        <UsersRound size={16} />
        {incoming ? "Join group" : "Group order"}
      </button>
      {expanded && (
        <div className="groupBody">
          {incoming ? (
            <>
              <small>
                Send a copy of these items to the host. They can combine and
                order them. Only share with someone you trust.
              </small>
              <button
                disabled={locked || !qty}
                className="primary"
                onClick={() => run("contribute")}
              >
                Share cart with host
              </button>
              <button disabled={locked} onClick={() => run("withdraw")}>
                Withdraw before merge
              </button>
            </>
          ) : (
            <>
              <small>
                One kitchen, up to 8 guests, 30 minutes. Everyone’s food
                restrictions apply to every item. The host pays the simulated
                total.
              </small>
              {!info?.active ? (
                <button
                  className="primary"
                  disabled={locked}
                  onClick={() => run("create")}
                >
                  Create invite
                </button>
              ) : (
                <>
                  {info.expires && (
                    <small>
                      Invite closes{" "}
                      {new Date(info.expires).toLocaleTimeString("en-IN", {
                        timeZone: "Asia/Kolkata",
                        hour: "numeric",
                        minute: "2-digit",
                      })}{" "}
                      IST
                    </small>
                  )}
                  {info.invite && (
                    <input
                      aria-label="Invite link"
                      readOnly
                      value={location.origin + "/#join=" + info.invite}
                      onFocus={(e) => e.target.select()}
                    />
                  )}
                  <button disabled={locked} onClick={() => run("status")}>
                    Refresh guests
                  </button>
                  {proposals.map((c, i) => (
                    <p key={i}>
                      <strong>
                        Guest {i + 1} · {money(c.subtotal)}
                      </strong>
                      <br />{" "}
                      {c.items
                        .map(
                          (x) =>
                            x.quantity + " × " + x.name + " at " + x.restaurant,
                        )
                        .join(", ")}
                    </p>
                  ))}
                  {proposals.length > 0 && (
                    <strong role="status">
                      Guest subtotal{" "}
                      {money(proposals.reduce((sum, p) => sum + p.subtotal, 0))}
                    </strong>
                  )}
                  <small>
                    Combining closes the invite and locks quantities. Clear the
                    cart to start over.
                  </small>
                  <button
                    className="primary"
                    disabled={locked || !info.contributions?.length}
                    onClick={() => run("combine")}
                  >
                    Combine carts
                  </button>
                  <button disabled={locked} onClick={() => run("revoke")}>
                    Revoke invite
                  </button>
                </>
              )}
            </>
          )}
          <small role="status">{notice}</small>
        </div>
      )}
    </div>
  );
}
