import { Assistant, Consent } from "./Assistant";
import { hasDevanagari, replyText, speakable, voicesFor } from "./voice";
import { Compare } from "./Compare";
import { MenuMark } from "./Shortcuts";
import { ChevronLeft, Columns2 } from "lucide-react";
import { Group } from "./Group";
import { useEffect, useState, useRef, type FormEvent } from "react";
import { createRoot } from "react-dom/client";
import {
  ArrowUp,
  Eye,
  EyeOff,
  ChevronDown,
  ChevronRight,
  MapPin,
  Minus,
  Plus,
  ShoppingBag,
  SlidersHorizontal,
  Sparkles,
  Star,
  UserRound,
  X,
  Check,
  Trash2,
  Mic,
  Volume2,
  Square,
  Leaf,
  History,
  Utensils,
  RefreshCw,
  Plug,
} from "lucide-react";

import {
  json,
  money,
  RateLimited,
  request,
  stream,
  type State,
  type Cart,
  type Profile,
  type Item,
  type Trace,
  type Command,
  type Order,
} from "./api";
import { TicketHead, useExpired } from "./Ticket";
import "./style.css";
import "./ticket.css";
import "./concierge.css";

const isConnection = () =>
  location.hash === "#assistant" || location.hash.startsWith("#connect?");
const cities = ["Chennai", "Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune"];
import { initial, openDemo, takeStartup, resuming } from "./demo";
const empty: State = { version: 0, history: [], online: false };
const label = (x: string) => x.replaceAll("_", " ").toLowerCase();
const cuisines = [
  "Biryani",
  "Chinese",
  "Desserts",
  "Healthy",
  "North Indian",
  "Seafood",
  "South Indian",
  "Street Food",
];
import { art } from "./food";
const PAGE_SIZE = 6;
// Only the initial discovery feed is interleaved. Agent indices keep their MCP order.
function discoveryFeed(items: Item[]) {
  const seen = new Set<string>();
  const queues = new Map<string, Item[]>();
  const variants: Item[] = [];
  for (const item of items) {
    const family = item.name.split(" (")[0].toLowerCase();
    if (seen.has(family)) {
      variants.push(item);
      continue;
    }
    seen.add(family);
    const line = queues.get(item.restaurant_id) ?? [];
    line.push(item);
    queues.set(item.restaurant_id, line);
  }
  const result: Item[] = [];
  while (queues.size) {
    for (const [id, line] of queues) {
      result.push(line.shift()!);
      if (!line.length) queues.delete(id);
    }
  }
  return result.concat(variants);
}
// These are explanations from the last cart snapshot. MCP still rechecks every edit.
function DishAction({
  dish,
  servings,
  cart,
  cap,
  busy,
  review,
  add,
}: {
  dish: Item;
  servings: number;
  cart?: Cart;
  cap: number;
  busy: boolean;
  review: () => void;
  add: () => void;
}) {
  const price = dish.price_paise * servings;
  const kitchen = cart?.items[0];
  const shortfall =
    cart && kitchen
      ? cart.total_paise + price - Math.min(cap, cart.budget_paise ?? cap)
      : 0;
  const reason =
    kitchen && kitchen.restaurant_id !== dish.restaurant_id
      ? "Different kitchen"
      : shortfall > 0
        ? money(shortfall) + " over budget"
        : "";
  return (
    <>
      {reason && <small className="cartNotice">{reason}</small>}
      <div className="row">
        <strong>
          {money(price)}
          {servings > 1 ? " for " + servings : ""}
        </strong>
        {reason ? (
          <button
            className="reviewCart"
            aria-label={"Review cart for " + dish.name + ". " + reason}
            disabled={busy}
            onClick={review}
          >
            Review <ChevronRight size={15} />
          </button>
        ) : (
          <button aria-label={"Add " + dish.name} disabled={busy} onClick={add}>
            <Plus size={17} />
            {servings > 1 ? "Add " + servings : "Add"}
          </button>
        )}
      </div>
    </>
  );
}

function MenuCover({
  active,
  connecting,
  pending,
  speak,
  supported,
  disabled,
}: {
  active: boolean;
  connecting: boolean;
  pending: boolean;
  speak: () => void;
  supported: boolean;
  disabled: boolean;
}) {
  return (
    <section
      className="hero"
      onPointerMove={(event) => {
        if (
          event.pointerType !== "mouse" ||
          window.matchMedia("(prefers-reduced-motion: reduce)").matches
        )
          return;
        const cover = event.currentTarget;
        const box = cover.getBoundingClientRect();
        cover.style.setProperty(
          "--pitch",
          (0.5 - (event.clientY - box.top) / box.height) * 14 + "deg",
        );
        cover.style.setProperty(
          "--yaw",
          ((event.clientX - box.left) / box.width - 0.5) * 22 + "deg",
        );
      }}
      onPointerLeave={({ currentTarget }) => {
        currentTarget.style.removeProperty("--pitch");
        currentTarget.style.removeProperty("--yaw");
      }}
    >
      <div className="sky" aria-hidden="true">
        <svg viewBox="0 0 1440 260" preserveAspectRatio="none">
          {Array.from({ length: 14 }, (_, i) => (
            <path
              key={i}
              d={`M-20 ${90 + i * 7} C300 ${-40 + i * 13} 450 ${310 - i * 10} 720 130 S1180 ${30 + i * 15} 1460 ${148 - i * 6}`}
            />
          ))}
        </svg>
      </div>
      <button
        className="orb"
        disabled={disabled}
        onClick={speak}
        aria-label={
          active
            ? "End voice input"
            : supported
              ? "Speak to Genie"
              : "Type to Genie"
        }
        aria-pressed={active}
      >
        <span className="platter">
          <span className="wave">
            {[13, 28, 43, 22, 34, 17, 10].map((h) => (
              <i key={h} style={{ height: h + "%" }} />
            ))}
          </span>
        </span>
        <span className="flare" aria-hidden="true">
          ✦
        </span>
        <span className="flare" aria-hidden="true">
          ✦
        </span>
      </button>
      <h1>
        {connecting ? (
          <>
            Starting <em>microphone…</em>
          </>
        ) : active ? (
          <>
            I’m <em>listening…</em>
          </>
        ) : pending ? (
          <>
            One <em>moment…</em>
          </>
        ) : (
          <>
            What are you <em>craving today?</em>
          </>
        )}
      </h1>
      <p>
        {active
          ? "Tap the orb to stop. Review your words before sending."
          : supported
            ? "Type a request or tap the orb to talk."
            : "Tell me what you like and I’ll find a dish."}
      </p>
    </section>
  );
}

function Logo() {
  return (
    <div className="logo">
      <img width="36" height="36" src="/genie.svg" alt="" />
      Twiggy<span>Genie</span>
    </div>
  );
}
function Bag() {
  return (
    <svg width="125" height="115" viewBox="0 0 140 125" aria-hidden>
      <ellipse cx="69" cy="109" rx="54" ry="7" fill="#e0ead9" />
      <path
        fill="#c6e671"
        stroke="#164e39"
        strokeWidth="2.5"
        d="M41 37h63l10 65-77 6-12-10z"
      />
      <path
        d="M41 37l-4 70-12-9z"
        fill="#87b159"
        stroke="#164e39"
        strokeWidth="2"
      />
      <path
        d="M55 46C49 4 90 4 84 46M63 80q10 12 21-1"
        fill="none"
        stroke="#164e39"
        strokeWidth="3.5"
        strokeLinecap="round"
      />
      <path
        stroke="#164e39"
        strokeWidth="5"
        strokeLinecap="round"
        d="M59 66v5m28-7v5"
      />
      <path
        fill="#f4b33d"
        d="M117 16l3 10 10 3-10 3-3 10-3-10-10-3 10-3zM16 48l2 7 7 2-7 2-2 7-2-7-7-2 7-2z"
      />
    </svg>
  );
}
function Account({
  focusCity,
  profile,
  account,
  connect,
  close,
  save,
  logout,
}: {
  focusCity: boolean;
  profile: Profile;
  account: boolean;
  connect: () => void;
  close: (saved?: boolean) => void;
  save: (
    p: Profile,
    mode: string,
    email: string,
    password: string,
    remember: boolean,
  ) => Promise<void>;
  logout: () => void;
}) {
  const [google, setGoogle] = useState(false);
  const [mode, setMode] = useState(account ? "edit" : "login"),
    [error, setError] = useState(
      location.hash === "#login-error"
        ? "Google sign-in was cancelled or could not be verified. You can sign in with email."
        : "",
    ),
    [visible, setVisible] = useState(false),
    [saving, setSaving] = useState(false);
  useEffect(() => {
    if (account || isConnection()) return;
    if (location.hash === "#login-error")
      history.replaceState(null, "", location.pathname);
    const ctrl = new AbortController();
    json<{ enabled: boolean }>(
      "google/config",
      "",
      undefined,
      "GET",
      ctrl.signal,
    )
      .then(({ enabled }) => setGoogle(enabled === true))
      .catch(() => {});
    return () => ctrl.abort();
  }, [account]);
  async function startGoogle(form: HTMLFormElement) {
    setSaving(true);
    try {
      const remember = new FormData(form).has("remember");
      const result = await json<{ url: string }>(
        "google/start?remember=" + remember,
        "",
        {},
      );
      const target = new URL(result.url);
      if (
        target.origin !== "https://accounts.google.com" ||
        target.pathname !== "/o/oauth2/v2/auth" ||
        target.username ||
        target.password
      )
        throw new Error();
      if (ref.current?.open) location.assign(target.href);
    } catch {
      setError("Couldn’t start Google sign-in. Try again or use email.");
      setSaving(false);
    }
  }
  const ref = useRef<HTMLDialogElement>(null);
  const city = useRef<HTMLSelectElement>(null);
  useEffect(() => {
    const opener = document.activeElement;
    ref.current?.showModal();
    if (focusCity) city.current?.focus();
    return () => {
      if (opener instanceof HTMLElement) opener.focus();
    };
  }, [focusCity]);
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const val = (key: string) => String(f.get(key) || "").trim();
    setSaving(true);
    try {
      await save(
        {
          city: val("city"),
          address: val("address"),
          diet: val("diet"),
          budget: Number(val("budget")),
          allergens: val("allergens")
            .split(/[,;]/)
            .map((s) => s.trim())
            .filter(Boolean),
        },
        mode,
        val("email"),
        String(f.get("password") || ""),
        f.has("remember"),
      );
      close(true);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setSaving(false);
    }
  }
  return (
    <dialog
      className="accountView"
      aria-labelledby="accountTitle"
      ref={ref}
      onCancel={() => close()}
    >
      <form onSubmit={submit}>
        <div className="row">
          <h2 id="accountTitle">
            {mode === "login"
              ? "Welcome back"
              : mode === "edit"
                ? "My profile"
                : "Create account"}
          </h2>
          <button type="button" aria-label="Close" onClick={() => close()}>
            <X />
          </button>
        </div>
        {mode === "login" && (
          <div className="welcomeNote">
            <img src="/aura.svg" alt="" width="74" height="74" />
            <p>
              {isConnection()
                ? "Sign in to connect your assistant or review its cart."
                : "Sign in for your usual order, saved preferences and connected assistants."}
            </p>
          </div>
        )}
        {mode !== "edit" && (
          <>
            <label>
              Email
              <input name="email" type="email" required autoComplete="email" />
            </label>
            <div>
              <label htmlFor="pass">Password</label>
              <span className="secret">
                <input
                  id="pass"
                  name="password"
                  type={visible ? "text" : "password"}
                  minLength={12}
                  placeholder="12 characters minimum"
                  autoComplete={
                    mode === "login" ? "current-password" : "new-password"
                  }
                  required
                />
                <button
                  type="button"
                  aria-label={visible ? "Hide characters" : "Show characters"}
                  onClick={() => setVisible(!visible)}
                >
                  {visible ? <EyeOff size={19} /> : <Eye size={19} />}
                </button>
              </span>
            </div>
          </>
        )}
        {mode !== "login" && (
          <>
            <small>Use demo details only. No real deliveries.</small>
            <div className="row">
              <label>
                City
                <select ref={city} name="city" defaultValue={profile.city}>
                  {cities.map((x) => (
                    <option key={x}>{x}</option>
                  ))}
                </select>
              </label>
              <label>
                Diet
                <select name="diet" defaultValue={profile.diet}>
                  {["veg", "jain", "eggetarian", "nonveg"].map((x) => (
                    <option key={x}>{x}</option>
                  ))}
                </select>
              </label>
            </div>
            <label>
              Address
              <input
                name="address"
                required
                minLength={3}
                defaultValue={profile.address}
                placeholder="Demo street"
              />
            </label>
            <label>
              Allergens
              <input
                name="allergens"
                defaultValue={profile.allergens.join(", ")}
                placeholder="Peanuts, milk"
              />
            </label>
            <label>
              Default budget (₹)
              <input
                name="budget"
                type="number"
                required
                min={1}
                step=".01"
                defaultValue={profile.budget}
              />
            </label>
          </>
        )}
        {mode !== "edit" && (
          <label className="staySigned">
            <input name="remember" type="checkbox" />
            Keep me signed in for 24 hours on this device
          </label>
        )}
        {error && <p role="alert">{error}</p>}
        <button className="primary" disabled={saving} aria-busy={saving}>
          {saving
            ? "Please wait…"
            : mode === "edit"
              ? "Save changes"
              : mode === "login"
                ? "Sign in"
                : "Register"}
        </button>
        {mode === "login" && google && !isConnection() && (
          <div className="googleLogin">
            <button
              type="button"
              disabled={saving}
              onClick={(event) => void startGoogle(event.currentTarget.form!)}
              aria-describedby="identityHelp"
            >
              Continue with Google
            </button>
            <small id="identityHelp">
              Google has a separate profile. First visit starts in Chennai with
              vegetarian dishes and a ₹500 budget. Check your allergies in My
              profile.
            </small>
          </div>
        )}
        {mode === "login" && (
          <button
            className="guestEntry"
            type="button"
            disabled={saving}
            onClick={() => close()}
          >
            Continue as guest <ChevronRight size={17} />
          </button>
        )}
        {mode === "edit" && (
          <button
            type="button"
            className="guestEntry"
            onClick={connect}
            disabled={saving}
          >
            <Plug size={17} />
            Connect your assistant
          </button>
        )}
        {mode === "edit" ? (
          <button type="button" onClick={logout}>
            Sign out
          </button>
        ) : (
          <button
            type="button"
            onClick={() => {
              setVisible(false);
              setError("");
              setMode(mode === "login" ? "signup" : "login");
            }}
          >
            {mode === "login" ? "Create account" : "Back to sign in"}
          </button>
        )}
      </form>
    </dialog>
  );
}
function Tracking({
  order,
  cancel,
  busy,
}: {
  order: Order;
  cancel: () => void;
  busy: boolean;
}) {
  const status = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED",
  ];
  const idx = status.indexOf(order.status);
  return (
    <section data-testid="tracking">
      <h3>Latest order · {money(order.total_paise)}</h3>
      <small className="reference">
        Order reference <bdi>{order.order_id}</bdi>
      </small>
      <div className="purchase">
        {order.items.map((line) => (
          <div className="item" key={line.dish_id}>
            <div className="thumb" style={art(line.dish_id, line)} />
            <div className="grow">
              <strong>
                {line.quantity} × {line.name}
              </strong>
              <small>{line.restaurant}</small>
            </div>
            <b>{money(line.quantity * line.price_paise)}</b>
          </div>
        ))}
      </div>
      {idx >= 0 && (
        <p role="status" className="journeyStatus">
          {label(order.status)}
        </p>
      )}
      {idx < 0 ? (
        <p>Cancelled</p>
      ) : (
        <>
          <ol>
            {status.map((s, i) => (
              <li
                key={s}
                aria-current={i === idx ? "step" : undefined}
                className={i <= idx ? "reached" : ""}
              >
                {label(s)}{" "}
                {order.timeline[i] &&
                  new Date(order.timeline[i].at).toLocaleTimeString("en-IN", {
                    timeZone: "Asia/Kolkata",
                    timeZoneName: "short",
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
              </li>
            ))}
          </ol>
          {idx < 3 && (
            <button className="line" onClick={cancel} disabled={busy}>
              Cancel order
            </button>
          )}
        </>
      )}
    </section>
  );
}
type VoiceSession = {
  lang: string;
  onresult: (e: {
    results?: ArrayLike<ArrayLike<{ transcript?: string }>>;
  }) => void;
  onstart: () => void;
  onerror: () => void;
  start: () => void;
  stop?: () => void;
  abort: () => void;
  onend: () => void;
};

const messageLimit = 700;
function App() {
  const [restoring, setRestoring] = useState(resuming);
  const [token, setToken] = useState(""),
    [account, setAccount] = useState(false),
    [profile, setProfile] = useState(initial),
    [login, setLogin] = useState<boolean | "city">(
      location.hash === "#login-error",
    );
  const [state, setState] = useState<State>(empty),
    [food, setFood] = useState<Item[]>([]),
    [working, setBusy] = useState(false),
    [disconnected, setDisconnected] = useState(false),
    [error, setError] = useState(""),
    [dictatedLocale, setDictatedLocale] = useState<string | null>(null),
    [msg, setMsg] = useState(""),
    [trace, setTrace] = useState<Trace[]>([]),
    [progress, setProgress] = useState(""),
    [filters, setFilters] = useState(false),
    [pageIndex, setPageIndex] = useState(0),
    [category, setCategory] = useState("All"),
    [view, setView] = useState(false);
  const busy = working || disconnected;
  const filterForm = useRef<HTMLFormElement>(null);
  const [readingSpeed, setReadingSpeed] = useState(0.96);
  const [voiceURI, setVoiceURI] = useState("");
  const [voiceList, setVoiceList] = useState<SpeechSynthesisVoice[]>([]);
  const bottom = useRef<HTMLDivElement>(null),
    bag = useRef<HTMLElement>(null),
    guard = useRef(false),
    input = useRef<HTMLInputElement>(null);
  const [connectionRequest, setConnectionRequest] = useState("");
  const [connection, setConnection] = useState(false);
  useEffect(() => {
    const show = () => {
      setConnectionRequest(
        location.hash.startsWith("#connect?") ? location.hash.slice(9) : "",
      );
      if (!isConnection()) setConnection(false);
      if (token && isConnection()) {
        if (account) setConnection(true);
        else setLogin(true);
      }
    };
    show();
    window.addEventListener("hashchange", show);
    return () => window.removeEventListener("hashchange", show);
  }, [token, account]);
  function closeAccount() {
    setConnectionRequest("");
    if (isConnection())
      history.replaceState(null, "", location.pathname + location.search);
    setLogin(false);
    setConnection(false);
  }
  async function closeAssistant() {
    closeAccount();
    if (guard.current) return;
    guard.current = true;
    setBusy(true);
    try {
      // The external client can commit without writing to the chat transcript.
      const [current, latest] = await Promise.all([
        json<Cart>("tools/view_cart", token, {}),
        json<Order & { ok: boolean }>("tools/recent_order", token, {}),
      ]);
      if (
        current.error === "SERVICE_UNAVAILABLE" ||
        latest.error === "SERVICE_UNAVAILABLE"
      )
        throw new Error();
      const newOrder = latest.ok && latest.order_id !== state.order?.order_id;
      setState((previous) => ({
        ...previous,
        cart: current,
        preview:
          previous.preview?.revision === current.revision
            ? previous.preview
            : undefined,
        order: latest.ok ? latest : previous.order,
      }));
      if (newOrder) setView(true);
    } catch {
      setDisconnected(true);
      setError(
        "Could not refresh assistant activity. Reconnect to check your order.",
      );
    } finally {
      guard.current = false;
      setBusy(false);
    }
  }
  const cart = state.cart,
    lines = cart?.items || [],
    qty = lines.reduce((n, x) => n + x.quantity, 0),
    order = state.order,
    preview = state.preview;
  const expired = useExpired(preview?.expires_at);
  const ticketStatus = disconnected
    ? "Sync required"
    : working
      ? "Updating…"
      : cart?.error
        ? "Check cart"
        : expired
          ? "Preview expired"
          : preview
            ? state.stage === "extra"
              ? "Extra approval"
              : "Ready to review"
            : qty
              ? "Review required"
              : order
                ? label(order.status)
                : "Awaiting selection";
  async function boot(
    p: Profile,
    auth = "",
    registered = false,
    signal?: AbortSignal,
  ) {
    let key = auth;
    let s: State, c: Cart, menu: Cart;
    if (!key) {
      const demo = await ((signal && takeStartup()) ?? openDemo(p, signal));
      key = demo.token;
      s = { ...empty, online: demo.online };
      c = demo.cart;
      menu = demo.menu;
    } else {
      [s, c] = await Promise.all([
        json<State>("chat", key, undefined, "GET", signal),
        json<Cart>("tools/view_cart", key, {}, "POST", signal),
      ]);
      menu = await json<Cart>(
        "tools/search_restaurants",
        key,
        {
          ...s.limits,
          limit: 40,
        },
        "POST",
        signal,
      );
    }
    if (signal?.aborted) return;
    setDisconnected(false);
    setToken(key);
    setMsg("");
    setDictatedLocale(null);
    if (p.city !== profile.city || key !== token) {
      filterForm.current?.reset();
      setCompare(false);
    }
    setProfile(p);
    setAccount(registered);
    setState({
      ...s,
      cart: c,
      preview: s.preview?.revision === c.revision ? s.preview : undefined,
    });
    setFood(discoveryFeed(menu.items));
    setTrace([]);
    setCategory("All");
    setPageIndex(0);
    setError("");
    setView(false);
  }
  useEffect(() => {
    const ctrl = new AbortController();
    async function start() {
      if (resuming) {
        const result = await json<{ binding: string | null }>(
          "session",
          "",
          {},
          "POST",
          ctrl.signal,
        );
        if (result.binding) {
          const key = "Session " + result.binding;
          const saved = await json<Profile>(
            "profile",
            key,
            undefined,
            "GET",
            ctrl.signal,
          );
          return boot(saved, key, true, ctrl.signal);
        }
      }
      return boot(initial, "", false, ctrl.signal);
    }
    start()
      .catch(() => {
        if (!ctrl.signal.aborted)
          setError(
            resuming
              ? "Unable to resume this session. Reload to retry."
              : "Unable to load the demo. Refresh to retry.",
          );
      })
      .finally(() => {
        if (!ctrl.signal.aborted) setRestoring(false);
      });
    return () => ctrl.abort();
  }, []);
  useEffect(() => {
    if (!token || !order || ["CANCELLED", "DELIVERED"].includes(order.status))
      return;
    const ctrl = new AbortController(),
      id = order.order_id;
    const connect = async () => {
      while (!ctrl.signal.aborted) {
        try {
          await stream(
            await request(
              "orders/" + id + "/events",
              token,
              undefined,
              "GET",
              ctrl.signal,
            ),
            (e) => {
              const update = e as unknown as Order;
              setState((s) =>
                s.order?.order_id === id && s.order.status !== "CANCELLED"
                  ? { ...s, order: update }
                  : s,
              );
            },
          );
        } catch {
          if (ctrl.signal.aborted) return;
        }
        if (!ctrl.signal.aborted) await new Promise((r) => setTimeout(r, 3000));
      }
    };
    void connect();
    return () => ctrl.abort();
  }, [token, order?.order_id, order?.status]);
  async function send(body: Command) {
    if (!token || guard.current) return;
    guard.current = true;
    stopPlayback();
    setBusy(true);
    setError("");
    setTrace([]);
    setProgress(body.text ? "Reading your request…" : "Checking your cart…");
    let complete = false;
    let cleared = false;
    try {
      await stream(
        await request("chat", token, {
          ...body,
          version: state.version,
          ...(body.text && candidates
            ? { visible_ids: pageItems.map((x) => x.dish_id) }
            : {}),
        }),
        (e) => {
          if (e.type === "start")
            setProgress(
              ((
                {
                  view_cart: "Checking items and total",
                  preview_order: "Verifying the cart for checkout",
                  add_to_cart: "Checking availability and budget",
                  restrict_cart: "Applying your preferences",
                  search_restaurants: "Looking for dishes that fit",
                  place_order: "Placing your simulated order",
                } as Record<string, string>
              )[e.name] || label(e.name)) + "…",
            );
          if (e.type === "planning") setProgress("Finding your next step…");
          if (e.type === "tool") {
            if (e.name === "clear_cart" && e.ok) cleared = true;
            setTrace((t) => [...t, e]);
          }
          if (e.type === "error") setError(e.message);
          if (e.type === "done") {
            complete = true;
            setState(e);
            setMsg("");
            setDictatedLocale(null);
            setCategory("All");
            setPageIndex(0);
            if (
              e.preview ||
              (e.order && e.order.order_id !== state.order?.order_id) ||
              body.action === "extra" ||
              body.action === "approve" ||
              body.action === "track"
            )
              setView(true);
            setTimeout(
              () => bottom.current?.scrollIntoView({ block: "nearest" }),
              40,
            );
          }
        },
      );
      if (cleared && complete) {
        filterForm.current?.reset();
        setCompare(false);
        // The initial signed-in menu may already have been filtered.
        setFood([]);
        const refreshed = await json<Cart & { ok: boolean }>(
          "tools/search_restaurants",
          token,
          {
            limit: 40,
          },
        );
        if (!refreshed.ok)
          throw new Error("Filters cleared. Reopen the menu to refresh.");
        setFood(discoveryFeed(refreshed.items));
      }
      if (!complete)
        throw new Error(
          "Connection interrupted. Review your cart before retrying.",
        );
    } catch (e) {
      setError((e as Error).message);
      // The rate gate runs before any write. A second request consumes the
      // same quota and would mistake a busy server for a lost connection.
      if (e instanceof RateLimited) return;
      try {
        const current = await json<State>("chat", token);
        setState({
          ...current,
          preview: undefined,
          cart: await json<Cart>("tools/view_cart", token, {}),
        });
      } catch {
        // The write may already have committed. Preserve identity and never replay it.
        setState((previous) => ({ ...previous, preview: undefined }));
        setView(false);
        setDisconnected(true);
        setError(
          "Connection lost. Reconnect to check your cart and order before retrying.",
        );
      }
    } finally {
      guard.current = false;
      setBusy(false);
      setProgress("");
    }
  }
  async function reconnect() {
    setBusy(true);
    try {
      await boot(profile, token, account);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  const act = (action: string, extra: Command = {}) =>
    send({
      action,
      ...extra,
      ...(cart && ["update", "remove", "reset", "clear"].includes(action)
        ? { expected_revision: cart.revision }
        : {}),
    });
  async function save(
    p: Profile,
    mode: string,
    email: string,
    password: string,
    remember: boolean,
  ) {
    if (mode === "edit") {
      if (qty && p.city !== profile.city)
        throw new Error(
          "Finish or clear your cart before switching cities. Your changes haven’t been saved.",
        );
      await json("profile", token, p, "PUT");
      await boot(p, token, true);
      return;
    }
    const res = await json<{ binding: string }>(
      mode + "?browser=true&remember=" + remember,
      "",
      {
        email,
        password,
        ...(mode === "signup" ? { profile: p } : {}),
      },
    );
    const key = "Session " + res.binding;
    await boot(await json<Profile>("profile", key), key, true);
    if (isConnection()) setConnection(true);
  }
  const official = food.some((x) => x.dish_id.startsWith("D"));
  const alternatives = !!state.alternatives?.length;
  const candidates = alternatives ? state.alternatives : state.candidates;
  const servings = state.servings ?? 1;
  const exclusions = Array.from(
    new Set([
      ...profile.allergens,
      ...((state.limits?.allergens_to_exclude as string[] | undefined) ?? []),
    ]),
  );
  const effectiveCap = Math.min(
    profile.budget,
    Number(state.limits?.max_price ?? profile.budget),
  );
  const limitsText =
    "Limit " +
    money(Math.round(effectiveCap * 100)) +
    (exclusions.length ? " · Avoid " + exclusions.join(", ") : "");
  const [voice, setVoice] = useState<
    "idle" | "requesting" | "listening" | "finishing"
  >("idle");
  const [locale, setLocale] = useState("en-IN");
  const listening = voice !== "idle";
  const [playing, setPlaying] = useState<number | null>(null);
  const activeSpeech = useRef<SpeechSynthesisUtterance | null>(null);
  function stopPlayback() {
    activeSpeech.current = null;
    window.speechSynthesis?.cancel();
    setPlaying(null);
  }
  const recognizer = useRef<VoiceSession | null>(null);
  const voiceTimer = useRef<ReturnType<typeof setTimeout> | undefined>(
    undefined,
  );
  function discardVoice() {
    stopMic();
    input.current?.focus();
  }
  useEffect(() => {
    if (!listening) return;
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") {
        event.preventDefault();
        discardVoice();
      }
    }
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [listening]);
  // Losing the active conversation also withdraws permission to populate its draft.
  function stopMic() {
    clearTimeout(voiceTimer.current);
    const previous = recognizer.current;
    recognizer.current = null;
    setVoice("idle");
    try {
      previous?.abort();
    } catch {
      /* Recognition already ended. */
    }
  }
  useEffect(() => {
    function interrupt() {
      stopMic();
      stopPlayback();
    }
    function onVisibility() {
      if (document.hidden) interrupt();
    }
    if (login || view || connection || working) interrupt();
    document.addEventListener("visibilitychange", onVisibility);
    return () => {
      document.removeEventListener("visibilitychange", onVisibility);
      interrupt();
    };
  }, [token, login, view, connection, working]);

  useEffect(() => {
    const synth = window.speechSynthesis;
    if (!synth) return;
    const refresh = () => setVoiceList(voicesFor(locale));
    refresh();
    synth.addEventListener?.("voiceschanged", refresh);
    return () => synth.removeEventListener?.("voiceschanged", refresh);
  }, [locale]);
  const choices = (candidates ?? food).filter(
    (x) =>
      category === "All" ||
      (category === "Spicy"
        ? x.spice_level >= 3
        : category === "Under ₹200"
          ? x.price_paise < 20000
          : x.eta_minutes <= 30),
  );
  const menu = choices.filter(
    (x, i) => choices.findIndex((y) => y.name === x.name) === i,
  );
  const start = Math.min(
    pageIndex * PAGE_SIZE,
    Math.max(0, Math.ceil(menu.length / PAGE_SIZE) - 1) * PAGE_SIZE,
  );
  const [compare, setCompare] = useState(false);
  const pageItems = menu.slice(start, start + PAGE_SIZE);
  const { SpeechRecognition, webkitSpeechRecognition } = window as Window & {
    SpeechRecognition?: new () => VoiceSession;
    webkitSpeechRecognition?: new () => VoiceSession;
  };
  const Speech = webkitSpeechRecognition ?? SpeechRecognition;
  function dictate() {
    if (!Speech) return;
    if (recognizer.current) {
      if (voice === "finishing") return;
      if (voice === "listening" && recognizer.current.stop) {
        setVoice("finishing");
        try {
          recognizer.current.stop();
        } catch {
          discardVoice();
        }
      } else discardVoice();
      return;
    }
    let rec: VoiceSession;
    try {
      rec = new Speech();
    } catch {
      setError("Voice input unavailable. Type a message instead.");
      return;
    }
    rec.lang = locale;
    rec.onstart = () => {
      if (recognizer.current === rec) setVoice("listening");
    };
    recognizer.current = rec;
    setVoice("requesting");
    stopPlayback();
    window.scrollTo({ top: 0 });
    setError("");
    const finish = () => {
      clearTimeout(timer);
      if (recognizer.current !== rec) return false;
      recognizer.current = null;
      setVoice("idle");
      return true;
    };
    const fail = () => {
      if (finish())
        setError(
          "Voice input unavailable. Check microphone permission or type instead.",
        );
    };
    const timer = setTimeout(() => {
      if (recognizer.current === rec) {
        fail();
        rec.abort();
      }
    }, 15000);
    voiceTimer.current = timer;
    rec.onresult = (e) => {
      if (!finish()) return;
      const spoken = e.results?.[0]?.[0]?.transcript;
      // Never truncate: the last few words might be an allergy or a veto.
      if (typeof spoken !== "string" || !spoken.trim()) {
        setError("I didn’t catch that. Try again or type your request.");
      } else if (spoken.trim().length > messageLimit) {
        setError("Try a shorter voice message. Your draft is unchanged.");
      } else {
        setDictatedLocale(locale);
        setMsg(spoken.trim());
      }
      input.current?.focus();
    };
    rec.onerror = fail;
    rec.onend = fail;
    try {
      rec.start();
    } catch {
      fail();
    }
  }
  function readReply(reply: string, index: number) {
    stopPlayback();
    if (index === playing) return;
    const hi = hasDevanagari(reply);
    const speech = new SpeechSynthesisUtterance(speakable(reply, hi));
    speech.lang = hi ? "hi-IN" : "en-IN";
    const voices = voicesFor(speech.lang);
    const selected = voices.find((v) => v.voiceURI === voiceURI) ?? voices[0];
    if (selected) speech.voice = selected;
    speech.rate = readingSpeed;
    activeSpeech.current = speech;
    setPlaying(index);
    const finish = () => {
      if (activeSpeech.current !== speech) return false;
      activeSpeech.current = null;
      setPlaying(null);
      return true;
    };
    speech.onend = finish;
    speech.onerror = (e) => {
      if (!finish()) return;
      if (!["canceled", "interrupted"].includes(e.error))
        setError(
          "Voice playback unavailable. Check your browser’s installed voices.",
        );
    };
    try {
      speechSynthesis.speak(speech);
    } catch {
      if (finish())
        setError("Voice playback unavailable. Try reading the text below.");
    }
  }
  useEffect(() => {
    if (!view) return;
    const mq = window.matchMedia("(max-width: 820px)");
    const panel = bag.current;
    const prev = document.activeElement;
    function toggle() {
      if (mq.matches)
        panel?.querySelector<HTMLButtonElement>(".close")?.focus();
      else setView(false);
    }
    toggle();
    mq.addEventListener("change", toggle);
    return () => {
      mq.removeEventListener("change", toggle);
      if (prev instanceof HTMLElement && mq.matches) prev.focus();
    };
  }, [view]);
  if (restoring)
    return (
      <main className="resume">
        <Logo />
        <p role="status">Restoring your account…</p>
      </main>
    );
  const showCart = () => {
    setView(true);
    setTimeout(() => bag.current?.scrollIntoView({ block: "nearest" }), 30);
  };
  const locationLabel = (
    <>
      <MapPin size={17} aria-hidden="true" />
      <span className="cityName">
        {profile.city}
        <small>Change city</small>
      </span>
      <ChevronDown size={15} aria-hidden="true" />
    </>
  );
  return (
    <>
      <header inert={view}>
        <nav>
          <Logo />
          {account ? (
            <button
              className="location"
              disabled={busy}
              onClick={() => setLogin("city")}
              aria-label={`Change city, ${profile.city}`}
              aria-haspopup="dialog"
            >
              {locationLabel}
            </button>
          ) : (
            <label className="location">
              {locationLabel}
              <select
                aria-label="Demo city"
                disabled={busy || !token}
                value={profile.city}
                onChange={(e) => {
                  const next = e.target.value;
                  if (
                    (qty ||
                      preview ||
                      state.history.length ||
                      order ||
                      msg.trim()) &&
                    !window.confirm(
                      `Start a new demo in ${next}? You’ll lose this guest chat, cart and any temporary filters.`,
                    )
                  )
                    return;
                  setBusy(true);
                  void boot({ ...initial, city: next })
                    .catch(() =>
                      setError(
                        "Could not switch city. Your previous menu is still open.",
                      ),
                    )
                    .finally(() => setBusy(false));
                }}
              >
                {cities.map((c) => (
                  <option key={c}>{c}</option>
                ))}
              </select>
            </label>
          )}
          <div className="grow" />
          <button className="profileChip" onClick={() => setLogin(true)}>
            <Leaf size={16} />
            {profile.diet} · {money(profile.budget * 100)}
          </button>
          <button
            className="cartToggle"
            disabled={!token}
            onClick={showCart}
            aria-label={qty ? "Open cart, " + qty + " items" : "Open cart"}
          >
            <ShoppingBag />
            <span className="bagLabel">Cart</span>
            {qty > 0 && <b>{qty}</b>}
          </button>
          <button
            className="login"
            disabled={working}
            onClick={() => setLogin(true)}
            aria-label={account ? "My profile" : "Sign in"}
          >
            <UserRound size={18} />
            <span>{account ? "My profile" : "Sign in"}</span>
          </button>
        </nav>
      </header>
      <main
        className={qty || order || state.history.length ? "engaged" : "welcome"}
      >
        <div className="left" inert={view}>
          {!state.history.length || listening ? (
            <MenuCover
              active={listening}
              connecting={voice === "requesting"}
              pending={working}
              speak={Speech ? dictate : () => input.current?.focus()}
              supported={!!Speech}
              disabled={busy || !token}
            />
          ) : (
            <section className="conversation" aria-label="Conversation">
              <div className="row">
                <h2>
                  <Sparkles /> Genie
                </h2>
                <button
                  disabled={busy}
                  onClick={() => (qty ? showCart() : act("reset"))}
                >
                  <RefreshCw size={15} />
                  {qty ? "Review cart to reset" : "Reset filters"}
                </button>
              </div>
              <div className="messages" aria-live="polite">
                {state.history.map(({ user, reply: original }, i) => {
                  const reply = replyText(original, locale);
                  return (
                    <div key={i}>
                      <p
                        className="user"
                        lang={hasDevanagari(user) ? "hi" : undefined}
                      >
                        {user}
                      </p>
                      <p
                        className="reply"
                        lang={hasDevanagari(reply) ? "hi" : undefined}
                      >
                        {reply}
                        {"speechSynthesis" in window && (
                          <button
                            lang="en"
                            aria-label={
                              playing === i ? "Stop playback" : "Read reply"
                            }
                            disabled={busy}
                            onClick={() => readReply(reply, i)}
                          >
                            {playing === i ? (
                              <Square size={14} fill="currentColor" />
                            ) : (
                              <Volume2 size={16} />
                            )}
                          </button>
                        )}
                      </p>
                    </div>
                  );
                })}
                <div ref={bottom} />
              </div>
              {!!trace.length && (
                <details className="activity">
                  <summary>
                    Genie activity · {trace.length} MCP calls ·{" "}
                    {trace.reduce((n, x) => n + x.ms, 0)} ms
                  </summary>
                  {trace.map((x, i) => (
                    <div className="trace" key={i}>
                      {x.ok ? <Check size={14} /> : <X size={14} />}{" "}
                      <div>
                        <b>{label(x.name)}</b>
                        <small>
                          {x.name} · {x.ms} ms
                        </small>
                      </div>
                      <span>
                        {x.error ? label(x.error) : x.count + " items"}
                      </span>
                    </div>
                  ))}
                </details>
              )}
            </section>
          )}
          <form
            className="composer"
            data-listening={listening}
            role="search"
            aria-label="Ask Genie"
            onSubmit={(e) => {
              e.preventDefault();
              if (!listening && msg.trim())
                void send({
                  text: msg,
                  ...(dictatedLocale
                    ? { input_mode: "dictated", voice_locale: dictatedLocale }
                    : {}),
                });
            }}
          >
            <Sparkles size={23} />
            <input
              ref={input}
              aria-label="Message Genie"
              readOnly={busy || listening || !token}
              maxLength={messageLimit}
              placeholder={
                !token
                  ? "Loading menu…"
                  : state.online
                    ? "Ask Genie for a meal…"
                    : "AI offline · see menu"
              }
              value={msg}
              onChange={(e) => {
                setMsg(e.target.value);
                if (!e.target.value) setDictatedLocale(null);
              }}
            />
            {Speech && (
              <button
                type="button"
                title="Your browser may send audio to its speech service. Review the transcript before sending."
                aria-label={listening ? "Stop listening" : "Dictate message"}
                aria-pressed={listening}
                disabled={busy || !token || voice === "finishing"}
                onClick={dictate}
              >
                <Mic size={20} />
              </button>
            )}
            <button
              className="submit"
              aria-label="Send"
              disabled={busy || listening || !token || !msg.trim()}
            >
              <ArrowUp size={23} />
            </button>
          </form>
          {dictatedLocale && !working && !listening && (
            <small className="transcriptHelp" role="status">
              Check your transcript before sending. Use the cart to confirm.
            </small>
          )}
          {listening && (
            <div className="micPanel">
              <span role="status">
                {voice === "requesting"
                  ? "Waiting for microphone access…"
                  : voice === "finishing"
                    ? "Finishing transcript…"
                    : "Listening… Tap the microphone to stop."}
              </span>
              <button type="button" onClick={discardVoice}>
                <X size={17} />
                Discard recording
              </button>
            </div>
          )}
          {progress && (
            <div className="working" role="status">
              {progress}
            </div>
          )}
          {error && (
            <p role="alert">
              {error}{" "}
              {disconnected ? (
                <button disabled={working} onClick={reconnect}>
                  Reconnect
                </button>
              ) : token ? (
                <button onClick={() => setError("")}>Dismiss</button>
              ) : (
                <button onClick={() => location.reload()}>Reload</button>
              )}
            </p>
          )}
          <div className="prompts" role="group" aria-label="Quick requests">
            <button
              title="Find spicy dishes under ₹300"
              disabled={busy || !token}
              onClick={() => send({ text: "Find something spicy under ₹300" })}
            >
              <MenuMark name="spicy" />
              <span>Spicy under ₹300</span>
            </button>
            <button
              disabled={busy || !token}
              onClick={() => act("browse", { max_eta_minutes: 30 })}
            >
              <MenuMark name="quick" />
              <span>Within 30 min</span>
            </button>
            <button disabled={busy || !token} onClick={() => act("suggest")}>
              <MenuMark name="now" />
              <span>For right now</span>
            </button>
            <button disabled={busy || !token} onClick={() => act("usual")}>
              <MenuMark name="usual" />
              <span>My usual</span>
            </button>
          </div>
          <div className="contextLine">
            <label className="language">
              <Mic size={14} />
              <select
                aria-label="Voice language"
                disabled={listening || busy}
                value={locale}
                onChange={(e) => {
                  stopPlayback();
                  setLocale(e.target.value);
                  setVoiceURI("");
                }}
              >
                <option value="en-IN">English</option>
                <option value="hi-IN" lang={locale === "hi-IN" ? "hi" : "en"}>
                  {locale === "hi-IN" ? "हिन्दी" : "Hindi"}
                </option>
              </select>
            </label>
            <div className="contextRules">
              {String(state.limits?.diet || profile.diet)} · {limitsText}
              {state.limits?.max_eta_minutes
                ? " · Within " + String(state.limits.max_eta_minutes) + " min"
                : ""}
            </div>
            {"speechSynthesis" in window && !listening && (
              <details className="reading">
                <summary aria-label="Playback settings">
                  Playback <span>settings</span>
                </summary>
                <div>
                  <label>
                    Device voice
                    <select
                      value={
                        voiceList.some((v) => v.voiceURI === voiceURI)
                          ? voiceURI
                          : ""
                      }
                      onChange={(e) => {
                        stopPlayback();
                        setVoiceURI(e.target.value);
                      }}
                    >
                      <option value="">
                        {voiceList.length ? "Automatic" : "Browser default"}
                      </option>
                      {voiceList.map((v) => (
                        <option key={v.voiceURI} value={v.voiceURI}>
                          {v.name}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Reading speed
                    <select
                      value={readingSpeed}
                      onChange={(e) => {
                        stopPlayback();
                        setReadingSpeed(Number(e.target.value));
                      }}
                    >
                      <option value="0.85">Relaxed · 0.85×</option>
                      <option value="0.96">Natural · 0.96×</option>
                      <option value="1.12">Brisk · 1.12×</option>
                    </select>
                  </label>
                </div>
                <small>
                  {voiceList.length
                    ? "Change the voice here, then use Read reply to listen."
                    : "No matching device voice found. Playback depends on your browser."}
                </small>
              </details>
            )}
          </div>
          <div className="row menuTitle" id="menu">
            <h2>
              {alternatives
                ? "Alternatives"
                : candidates
                  ? "Your matches"
                  : "On the menu"}
            </h2>
            <div className="menuActions">
              {pageItems.length > 1 && (
                <button
                  aria-label="Compare dishes"
                  aria-expanded={compare}
                  onClick={() => setCompare(!compare)}
                >
                  <Columns2 size={16} />
                  <span>Compare</span>
                </button>
              )}
              <button
                aria-expanded={filters}
                onClick={() => setFilters(!filters)}
              >
                <SlidersHorizontal size={17} />
                Filters
              </button>
            </div>
          </div>
          {filters && (
            <form
              className="filters"
              ref={filterForm}
              onSubmit={(e) => {
                e.preventDefault();
                const data = new FormData(e.currentTarget);
                void act(
                  "browse",
                  Object.fromEntries(
                    [...data]
                      .filter(([, v]) => v)
                      .map(([k, v]) => [
                        k,
                        k.startsWith("max") || k === "min_rating"
                          ? Number(v)
                          : String(v),
                      ]),
                  ),
                );
              }}
            >
              <input
                name="query"
                placeholder="Dish or kitchen"
                aria-label="Search dishes"
              />
              <select name="cuisine" aria-label="Cuisine">
                <option value="">All cuisines</option>
                {Array.from(
                  new Set(official ? cuisines : food.map((x) => x.cuisine)),
                ).map((c) => (
                  <option key={c}>{c}</option>
                ))}
              </select>
              <input
                name="max_price"
                aria-label="Maximum rupees"
                type="number"
                min="1"
                placeholder="Max ₹"
              />
              <input
                name="max_eta_minutes"
                type="number"
                aria-label="Maximum minutes"
                placeholder="Max minutes"
                min="1"
                max="1440"
              />
              <input
                name="min_rating"
                type="number"
                aria-label="Minimum rating"
                placeholder="Min rating"
                min="0"
                max="5"
                step="0.1"
              />
              <input
                name="max_spice"
                type="number"
                aria-label="Max spice"
                placeholder="Max spice"
                min="0"
                max="5"
              />
              <button className="primary">Search</button>
              <button
                type="button"
                disabled={busy}
                onClick={() => {
                  if (qty) showCart();
                  else if (state.history.length) void act("reset");
                  else {
                    filterForm.current?.reset();
                    setCategory("All");
                    setPageIndex(0);
                  }
                }}
              >
                {qty ? "Review cart" : "Clear filters"}
              </button>
            </form>
          )}
          <div className="menuTools">
            {" "}
            <div className="categories">
              {["All", "Spicy", "Under ₹200", "Quick bites"].map((x) => (
                <button
                  key={x}
                  aria-pressed={category === x}
                  onClick={() => {
                    setCategory(x);
                    setPageIndex(0);
                  }}
                >
                  {x}
                </button>
              ))}
              {candidates && (
                <button onClick={() => act("browse")}>Browse all</button>
              )}
            </div>
            {(official || !token) && (
              <small>Images illustrate dishes. Check allergen labels.</small>
            )}
            {menu.length > PAGE_SIZE && (
              <nav className="dishPages" aria-label="Dish pages">
                <button
                  aria-label="Previous dishes"
                  disabled={!start}
                  onClick={() => setPageIndex(start / PAGE_SIZE - 1)}
                >
                  <ChevronLeft size={18} />
                </button>
                <span aria-live="polite">
                  {start + 1}–{start + pageItems.length} of {menu.length}
                </span>
                <button
                  aria-label="Next dishes"
                  disabled={start + pageItems.length >= menu.length}
                  onClick={() => setPageIndex(start / PAGE_SIZE + 1)}
                >
                  <ChevronRight size={18} />
                </button>
              </nav>
            )}
          </div>
          {pageItems.length > 0 && candidates && (
            <p className="reason">
              {alternatives
                ? "No exact match. These alternatives keep your active restrictions."
                : "Among these options"}{" "}
              ·{" "}
              {money(
                Math.min(...pageItems.map((x) => x.price_paise * servings)),
              )}{" "}
              lowest total · {Math.min(...pageItems.map((x) => x.eta_minutes))}{" "}
              min fastest estimate
            </p>
          )}
          {compare && pageItems.length > 1 && (
            <Compare
              key={state.version}
              items={pageItems}
              menu={busy || alternatives ? undefined : choices}
              servings={servings}
              cart={cart}
              cap={Math.round(effectiveCap * 100)}
            />
          )}
          <div className="grid" aria-busy={busy}>
            {pageItems.map((x, i) => (
              <article key={x.dish_id}>
                <div
                  className="photo"
                  role="img"
                  aria-label={"Illustration for " + x.name}
                  style={art(
                    x.dish_id,
                    x,
                    menu
                      .slice(0, start + i)
                      .filter(
                        (y) => y.name.split(" (")[0] === x.name.split(" (")[0],
                      ).length,
                  )}
                >
                  {candidates && <b className="ordinal">{i + 1}</b>}
                  <span>
                    <Star size={13} fill="#ffb936" stroke="#c47800" />
                    {x.rating.toFixed(1)}
                  </span>
                </div>
                <div className="desc">
                  <div className="dish">
                    <b className={x.kind} />
                    {x.name}
                  </div>
                  <small>
                    <button
                      className={
                        lines.length &&
                        x.restaurant_id === lines[0].restaurant_id
                          ? "kitchen current"
                          : "kitchen"
                      }
                      aria-label={"Menu for " + x.restaurant}
                      disabled={busy}
                      onClick={() =>
                        act("browse", { restaurant_id: x.restaurant_id })
                      }
                    >
                      {x.restaurant.replace(profile.city, "")}
                    </button>{" "}
                    <span className="dishEta">{x.eta_minutes} min</span>
                  </small>
                  <small>
                    {x.kind} · Spice {x.spice_level}/5
                    {(x.allergens || []).length
                      ? " · Contains " + x.allergens.join(", ")
                      : ""}
                  </small>
                  <DishAction
                    dish={x}
                    servings={servings}
                    cart={cart}
                    cap={Math.round(effectiveCap * 100)}
                    busy={busy}
                    review={showCart}
                    add={() =>
                      act("add", { dish_id: x.dish_id, quantity: servings })
                    }
                  />
                </div>
              </article>
            ))}
          </div>
          {!token && !error && (
            <div className="skeleton" role="status">
              Loading your menu…
            </div>
          )}
          {token && !menu.length && (
            <p>
              No dishes match these filters.{" "}
              <button
                disabled={busy}
                onClick={() => {
                  setCategory("All");
                  setFilters(true);
                }}
              >
                Adjust filters
              </button>
            </p>
          )}
          {qty > 0 && cart && (
            <button
              type="button"
              className="pocketCart"
              disabled={working}
              onClick={showCart}
            >
              <ShoppingBag size={19} />
              <span>
                View cart · {qty} {qty === 1 ? "item" : "items"}
              </span>
              <strong>
                {disconnected || cart.error || working
                  ? ticketStatus
                  : money(cart.total_paise)}
              </strong>
              <ChevronRight size={18} />
            </button>
          )}
        </div>
        <aside
          aria-label="Shopping cart"
          onKeyDown={(e) => {
            if (e.key === "Escape") setView(false);
          }}
          ref={bag}
          className={view ? "ticket open" : "ticket"}
        >
          <div className="row">
            <h2>
              <ShoppingBag size={22} />
              {order && !qty ? "Your order" : "Your cart"}
            </h2>
            <button
              className="close"
              onClick={() => setView(false)}
              aria-label="Close cart"
            >
              <X />
            </button>
          </div>
          <small className="simulation">
            Simulated orders · No payment taken
          </small>
          {cart && (!order || qty > 0) && (
            <TicketHead
              cart={cart}
              cap={Math.min(
                Math.round(effectiveCap * 100),
                cart.budget_paise ?? Infinity,
              )}
              diet={profile.diet}
              avoid={exclusions}
              status={ticketStatus}
              busy={busy}
              openMenu={() => {
                setView(false);
                void act("browse", { restaurant_id: lines[0].restaurant_id });
              }}
            />
          )}
          {!busy && trace.some((step) => step.error === "BUDGET_EXCEEDED") && (
            <p role="alert">
              That change would put you over your limit. Try a smaller quantity
              or a lower-priced dish.
            </p>
          )}
          {!qty && !order && (
            <div className="blank">
              <Bag />
              <h3>Hungry yet?</h3>
              <p>
                Ask Genie or pick a dish
                <br />
                to start your cart.
              </p>
            </div>
          )}
          {lines.map((x) => (
            <div className="item" key={x.dish_id}>
              <div className="thumb" style={art(x.dish_id, x)} />
              <div className="grow">
                <strong>{x.name}</strong>
                <small>{money(x.price_paise)} each</small>
                {x.quantity > 1 && (
                  <b className="subtotal">
                    {money(x.quantity * x.price_paise)}
                  </b>
                )}
              </div>
              <div className="counter">
                <button
                  aria-label={
                    (x.quantity === 1 ? "Remove " : "Decrease ") + x.name
                  }
                  disabled={busy}
                  onClick={() =>
                    x.quantity === 1
                      ? act("remove", { dish_id: x.dish_id })
                      : act("update", {
                          dish_id: x.dish_id,
                          quantity: x.quantity - 1,
                        })
                  }
                >
                  {x.quantity === 1 ? (
                    <Trash2 size={14} />
                  ) : (
                    <Minus size={14} />
                  )}
                </button>
                {x.quantity}
                <button
                  disabled={busy}
                  aria-label={"Increase " + x.name}
                  onClick={() =>
                    act("update", {
                      dish_id: x.dish_id,
                      quantity: x.quantity + 1,
                    })
                  }
                >
                  <Plus size={14} />
                </button>
              </div>
            </div>
          ))}
          {!busy &&
            trace.some(
              (step) =>
                step.error === "CART_CONFLICT" && step.name !== "add_to_cart",
            ) && (
              <p role="alert">
                Your cart changed. Review the updated items before editing
                again.
              </p>
            )}
          {cart?.error && <p role="alert">{label(cart.error)}</p>}
          {qty > 0 && cart && (
            <>
              <div className="row total">
                Total <strong>{money(cart.total_paise)}</strong>
              </div>
              <small>Includes all fees · {cart.eta_minutes} min</small>
              {preview && !expired && !cart.error && !disconnected ? (
                <section data-testid="preview" className="preview">
                  <strong>Review simulated order</strong>
                  <p>{limitsText}</p>
                  {preview.items.map((x) => (
                    <p key={x.dish_id}>
                      {x.quantity} × {x.name} ·{" "}
                      {money(x.quantity * x.price_paise)}
                    </p>
                  ))}
                  <p>
                    {preview.items[0].restaurant} · {preview.eta_minutes} min
                  </p>
                  <p>
                    Confirm {money(preview.total_paise)} by{" "}
                    {new Date(preview.expires_at!).toLocaleTimeString("en-IN", {
                      timeZone: "Asia/Kolkata",
                    }) + " IST"}
                  </p>
                  {preview.approval_required && (
                    <b>Above ₹2,000 · Extra approval required</b>
                  )}
                  <div className="orderChoices">
                    <button
                      className="primary"
                      disabled={busy}
                      onClick={() =>
                        act(state.stage === "extra" ? "extra" : "approve")
                      }
                    >
                      {state.stage === "extra"
                        ? "Confirm high total of " + money(preview.total_paise)
                        : "Yes, place order"}
                    </button>
                    <button disabled={busy} onClick={() => act("decline")}>
                      Not now
                    </button>
                  </div>
                </section>
              ) : (
                <button
                  className="primary"
                  disabled={busy || !!cart.error}
                  onClick={() => act("preview")}
                >
                  Review order <ChevronRight size={18} />
                </button>
              )}
              <small className="resetNote">
                To reset request filters, clear the cart. Your saved preferences
                stay active.
              </small>
              <button
                className="sub"
                disabled={busy}
                onClick={() => act("clear")}
              >
                Clear cart
              </button>
            </>
          )}
          {order && (
            <Tracking
              busy={busy}
              order={order}
              cancel={() => act("cancel", { order_id: order.order_id })}
            />
          )}
          <Group
            key={token}
            token={token}
            busy={busy}
            qty={qty}
            review={() => act("preview")}
          />
          <div className="prefs">
            <div className="row">
              <strong>Saved preferences</strong>
              <button disabled={busy} onClick={() => setLogin(true)}>
                {account ? "Edit" : "Sign in to edit"}
              </button>
            </div>
            <p>
              <Leaf size={16} />
              {profile.diet} · {money(profile.budget * 100)} budget
            </p>
            <small>
              {profile.allergens.length
                ? "Avoid " + profile.allergens.join(", ")
                : "No saved allergies"}
            </small>
            <strong>Current request</strong>
            <small>{limitsText}</small>
            {Object.keys(state.limits || {})
              .filter((k) => !["max_price", "allergens_to_exclude"].includes(k))
              .map((k) => (
                <small key={k}>
                  {label(k)} · {String(state.limits![k])}
                </small>
              ))}
          </div>
          <button
            className="sub"
            disabled={busy}
            onClick={() => {
              setView(false);
              location.hash = "assistant";
            }}
          >
            <Plug size={16} />
            Connect your assistant
          </button>
          <button className="sub" disabled={busy} onClick={() => act("track")}>
            <History size={16} />
            Track latest order
          </button>
        </aside>
      </main>
      <footer>
        <Utensils size={15} />
        <span>
          Simulated ordering ·{" "}
          {official ? "Competition menu" : "Synthetic menu"} · Illustrative
          artwork · No real purchases
        </span>
        <a
          href="/third-party-notices.txt"
          target="_blank"
          rel="noopener noreferrer"
        >
          Credits
        </a>
      </footer>
      {connection && account && connectionRequest && (
        <Consent
          key={connectionRequest}
          request={connectionRequest}
          token={token}
          budget={profile.budget}
          close={closeAccount}
        />
      )}
      {connection && account && !connectionRequest && (
        <Assistant
          token={token}
          budget={profile.budget}
          close={() => void closeAssistant()}
        />
      )}
      {login && (
        <Account
          focusCity={login === "city"}
          profile={profile}
          account={account}
          close={(saved) => {
            if (isConnection() && saved) setLogin(false);
            else closeAccount();
          }}
          connect={() => {
            setLogin(false);
            setConnection(true);
          }}
          logout={async () => {
            setLogin(false);
            setBusy(true);
            try {
              await request("logout", token, {});
            } catch {
              setError(
                "Sign-out could not be confirmed. Reload and check before leaving this device.",
              );
              setBusy(false);
              return;
            }
            setBusy(false);
            setState(empty);
            setAccount(false);
            setToken("");
            setDisconnected(false);
            setMsg("");
            setDictatedLocale(null);
            setFood([]);
            setTrace([]);
            setProfile(initial);
            setView(false);
            void boot(initial).catch(() =>
              setError("Refresh to start a new demo."),
            );
          }}
          save={save}
        />
      )}
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
