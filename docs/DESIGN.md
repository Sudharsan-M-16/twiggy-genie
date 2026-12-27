# Personal concierge · public fabf1850ced1

### Local phone comparison on assurance/continuity

[Before](../artifacts/continuity/mobile/before-390.png) · [after](../artifacts/continuity/mobile/after-390.png) · [original review](../artifacts/continuity/mobile/cart.png) · [revised review](../artifacts/continuity/mobile/finalcart390.jpg) · [320 px](../artifacts/continuity/mobile/finalcart320.jpg).

The old shortcut appeared to be budget-only. It also requested spicy food. All four actions now derive the accessible name from the full visible request. Two compact rows trade some vertical space for clarity. The 390 px seeded menu's first photo moved down about 36 px, still inside the 680 px target. The language control and the two adjacent review decisions now have at least 44 px of height on the sampled phones. The previous decline target measured 32 px. Controls can wrap instead of clipping at larger text sizes. Consent handlers are unchanged. These Playwright captures used the local seed menu, with model inference disabled. They show layout, not live menu availability or physical input performance.

### Phone study on peak/integration

[Public phone](../artifacts/diner/release/live/concierge/welcome-390.jpg) · [Candidate phone](../artifacts/peak/gallery/welcome-390.jpg) · [Cart shortcut](../artifacts/peak/gallery/cart-shortcut.png) · [Desktop](../artifacts/peak/gallery/welcome-1440.jpg).

The first screen keeps the orb, composer and four [illustrated requests](../frontend/src/Shortcuts.tsx) together. Only the current category has an underline. Compare and Filters sit beside the menu. An occupied basket gets a thumb-height review control with count and total. Another kitchen or a shortfall changes Add into Review, which opens the current ticket without submitting an edit. The [phone checks](../frontend/tests/mobile.spec.ts) measure first-image position, selected touch targets, reflow, focus and actual cart behavior. The short ETA label is contained in its accessible name. Device speech and screen-reader comprehension remain owner exercises.

The December 27 language release preserves all client assets. [Current public files](../artifacts/diner/release/live/files.json) match the browser portion of the [release manifest](../artifacts/diner/discovery/serving.sha256). The current gallery shows the same design on the new language release. The [private connection sheet](https://github.com/Sudharsan-M-16/twiggy-genie/tree/20d3425/artifacts/diner/connected) was inspected separately at 320, 390 and 1440 pixels.

The current release retains the prior visual bundle. Two [independent-context](../artifacts/diner/release/live/cold.json) [passes](../artifacts/diner/release/live/cold-repeat.json) tested nine widths from 320 to 1920 pixels. Recorded LCP ranged from 1,916 to 2,496 ms in Chromium. Earlier [comparison checks](../artifacts/zenith/selection/live/decision/comparison.json) cover all six cities, including a shortfall, with no comparison-triggered writes. Physical speech acceptance and full assistive technology coverage remain open.

[Welcome](../artifacts/diner/release/live/concierge/welcome-1440.jpg) · [phone](../artifacts/diner/release/live/concierge/welcome-390.jpg) · [review](../artifacts/diner/release/live/concierge/checkout-390.jpg) · [receipt](../artifacts/diner/release/live/concierge/tracking-390.jpg)

### Two at one table

[Pune on a phone](../artifacts/zenith/selection/live/decision/pair-390.jpg) · [Bengaluru on desktop](../artifacts/zenith/selection/live/decision/pair-1440.jpg) · [Chennai shortfall](../artifacts/zenith/selection/live/decision/pair-360.jpg)

Keep two decisions visually separate. Above the comparison table, show a mixed pair for two with its kitchen, total, money left and ingredient warnings. The compact table keeps visible ordinals and compares equal portions of individual dishes. The mix can span pages. Choosing a priority changes the suggestion and announces it politely. Keep the current selection visible and suppress suggestions while busy or presenting alternatives. A shortfall describes the filtered results and grants no permission to increase a limit.

[Compare on phone](../artifacts/ascension/current-390.png) · [Desktop](../artifacts/ascension/current-1440.png) · [Previous layout](../artifacts/ascension/before-390.png)

The portion control changes the comparison only. It leaves card order, cart, composer and checkout alone. Subtract the cart from the lower of the two limits before comparing prices. Explain separate kitchens, a cart error and the twenty-portion limit in text. Mark the cheapest and quickest among compatible visible choices. A polite status announces the portion count, available balance and matches. A second press on a speaking reply stops it. Cancellation must prevent late transcripts from changing the draft.

The voice button, question and composer form the first reading path. An amber and rose glass sphere over fine waves marks the microphone control. The dark plum text, ivory panels and warm accent continue into review and tracking. The waveform is decorative. It conveys no measured volume. Keep permission, listening and editable draft distinct. Disable movement under reduced motion.

The conversation replaces the welcome when there is history. Compare only visible suggestions. Keep their order stable for spoken references. The mobile cart makes the background inert and closes before dictation can resume. On desktop the ticket stays alongside the conversation. Display restaurant, remaining budget and review deadline before consent. After placement, show purchased lines, progress and IST times. The earlier illustrated design below describes the serving fallback.

# Twiggy Genie · illustrated menu · 24 December 2026

The illustrated menu pairs warm paper (#fcf8ee) with deep green (#103d31) and marigold (#ffcc69). The leaf bowl anchors the wordmark. A serif italic changes the pace of the opening question. DM Sans labels controls and Manrope anchors the opening line. A 24-petal ornament wraps the thali and fades behind the question. The dish grid uses open space and round image corners. A dashed rule separates the cart heading from the receipt. On narrow screens category buttons and page navigation occupy separate lines.

MenuCover uses the pointer position inside the cover for a bounded CSS perspective tilt. The food remains a flat illustration with a shaded rim. No WebGL, simulated food physics or motion library. The motif rotates through 12 degrees. Pointer leave restores the plate. Reduced motion disables the effect. Touch screens retain normal scrolling. Use [desktop](../artifacts/menu/desktop.png), [mobile](../artifacts/menu/mobile.png) and [cart](../artifacts/menu/preview.png) to inspect the local candidate. The existing public deployment is tracked separately.

Discovery shows six cards at a time. Three columns become two, then compact rows at 360px and below. The cart becomes a sheet at 820px. Behind it the header and menu are inert. Opening focuses Close, Escape restores the previous control. A pending decline must never reopen a sheet the user just closed. Checkout still uses the exact server preview, amount, expiry and separate high-value decision.

Informational artwork has a dish-specific accessible name. Ingredients and safety come exclusively from validated metadata. The [asset manifest](../artifacts/day3/assets.json) identifies every family, byte size and SHA-256 digest. Six original generated sheets provided two views of 46 common dishes. We packaged 92 tiles as local WebP with a five-pixel inset and quality 78. These are illustrative AI outputs. No third-party photographs, paid stock agreement, exclusive copyright claim or organizer redistribution license is implied. Do not rely on garnishes or portion appearance to determine suitability. The original synthetic fixtures still use their own art.

In frontend/src/food.ts a fixed index maps the base name before the portion suffix to a file. Unknown families fall back to the leaf bowl. Repeated families alternate compositions within the menu. Cart thumbnails use a stable portion mapping, so a thumbnail may differ from the card. Six mounted cards bound network requests. The other 86 images are outside the active grid. A reserved loading area prevents the footer jumping down and the question moving up. The visual script explicitly decodes every asset for the audit.

Initial discovery interleaves kitchens and defers portion variants. Chat preserves server order and visible IDs. The first page in each measured city already contained six different families. We kept this ranking and improved artwork diversity independently. No graded relevance labels were available for a credible nDCG comparison. Future tests should compare actual choice quality across profiles and languages before making ranking changes.

## Day 5 loading and recovery

The menu illustration now preloads a 27,360-byte thali in place of a 563,682-byte asset. The demo signs in and returns its first eligible dishes together. The guest review shows invite expiry in IST and contribution subtotals. Recovery reads current state without repeating a potentially committed cart action.

Keep two lab series. Run tests/visual.mjs for the existing viewport sequence and tests/cold.mjs for an isolated context per width. The latter requires a new output filename. [Results](../artifacts/renewal/README.md) preserve both series. A quick filter interaction does not establish field INP.

## Illustrated menu in production

The cream menu uses a forest-green cover, saffron italic emphasis, a layered thali and a white composer crossing the lower edge. Keep the pointer effect on the illustration only. The plate stays still with reduced motion. On desktop the cart sits beside three columns. On tablet and narrow phones use the header cart and two columns where space permits. The smallest layout uses one column. Keep the price, Add button and allergen text outside the artwork.

[Rendered review](../artifacts/day5-final/README.md) includes screenshots and fresh-context request timing. frontend/index.html requests the thali at all widths, 37a and 40a from 361 px, and 28a from 1081 px. These static hints assume the opening demo order. Recheck them after any ranking change. They can waste bandwidth for another city. The server still selects eligible dishes. The Vite build emits same-origin font files because embedded font data failed under the production content security policy.

## Challenger · living ticket

[Desktop](../artifacts/day8/cart-1440.png) · [Phone](../artifacts/day8/cart-390.png). Reserve navy ink for the transaction and rust for the changing state. Cart revision, kitchen link and remaining spend sit above line items. Tabular numerals keep totals aligned. A short stamp movement marks a changed status only when motion is allowed. The stamp describes review readiness, never customer consent. The rejection message is inside the sheet so a phone user can see why the quantity stayed unchanged. Approval disappears on expiry. The six-card menu and illustrations remain for comparison.

### Comparison boundary · 26 December

The live comparison prices two portions from one kitchen. The [experimental mobile and desktop screens](https://github.com/Sudharsan-M-16/twiggy-genie/tree/f9e332d7831b02782e0806fad10c72223c769f69/artifacts/apex) support more distinct dishes and a mild option under one profile. Those controls are absent from the judging build. Do not imply separate allergy clearance for multiple diners.

### Connected checkout study · local candidate

Use the existing concierge light, editorial heading and orb in the account sheet. The menu already opens in a disposable guest session. Continue as guest dismisses sign-in and preserves that cart. The assistant sheet shows remaining daily allowance, access expiry and one exact request at a time. Stars, prices and promises must come from real data. When the sheet closes, refresh the current cart and latest order. [Mobile](../artifacts/diner/ui/login-390.jpg) · [Desktop](../artifacts/diner/ui/connection-1440.jpg).
