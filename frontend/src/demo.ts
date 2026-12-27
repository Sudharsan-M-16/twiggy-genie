import { json, type Cart, type Profile } from "./api";

export const initial: Profile = {
  city: "Chennai",
  budget: 500,
  diet: "veg",
  allergens: [],
};

export function openDemo(profile: Profile, signal?: AbortSignal) {
  return json<{ token: string; online: boolean; menu: Cart; cart: Cart }>(
    "eval/token?discovery=true",
    "",
    profile,
    "POST",
    signal,
  );
}

// One module instance per page. Discard the promise after first use so that
// logout, retry and city changes cannot re-enter the previous demo session.
// The readable flag has no authority. Ask the server to validate the
// HttpOnly credential before allocating a guest or rendering guest data.
export const resuming = document.cookie
  .split("; ")
  .includes("__Host-twiggy-account=1");
let startup: ReturnType<typeof openDemo> | undefined = resuming
  ? undefined
  : openDemo(initial);
void startup?.catch(() => {}); // The component surfaces even an early rejection.
export function takeStartup() {
  const pending = startup;
  startup = undefined;
  return pending;
}
