# Change city · December 27

**Live fabf1850ced1.** As a guest, tap the current city next to the logo. The list includes Chennai, Bengaluru, Mumbai, Delhi, Hyderabad and Pune. Each selection begins a fresh guest session. Signed-in diners use **My profile → City → Save changes**. Check the address and empty or finish any cart first. The assigned city scopes catalogue reads. One selected city is always shown.

[Observed public header at 320 px](live320.png) · [Public browser receipt](../live/cities.json) · [Location script](../../../scripts/cities.mjs). The live header target measured 16 px high at that width with Hyderabad selected. Guest checks returned 40 initial items per city and rendered six first-page names in each. This test covers the loaded page. No public account changes or order placements.

**Local development only.** Desktop and mobile tests first reproduced missing signed-in city access, retained filter text after opening a new guest menu, and a missing guard against saving a different city with a filled cart. The latter previously depended on order-time eligibility checks. The new UI asks the diner to finish or clear that cart first. This is a local UI guard on the visible cart. It cannot prevent a concurrent edit in another client. The server independently enforces the profile on reads and purchases.

[Mobile guest](guest-320.png) · [Account field focused](saved-city-390.png) · [Narrow desktop](account-821.png) · [16 viewport checks](sizes.json) · [Browser results](checks.txt).

The visible **Change city** action opens the native guest selector or focuses the signed-in City field. Escape restores focus. The phone control measures 44 px high. Successful identity or city changes reset stale manual search fields. Cancelling a guest cart change sends no new session request. Saved-city changes retain the profile after refresh. The guest confirmation warns about losing chat, cart and temporary filters. Browser checks used Chromium, local Qwen and the organizer catalogue. The signed-in flows used disposable local fixtures. These observations do not establish physical device acceptance of the new UI.

From frontend with the development server and authorized data, run `APP_URL=http://localhost:8027 OFFICIAL=1 TEST_MODEL=1 npm test`. The targeted file is `tests/city.spec.ts`. Its eight checks also passed separately against the CI-style local sample, without model access. Without the licensed data the seed covers three cities, so the test only changes to seeded destinations.
