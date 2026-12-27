// Only translate complete, server-authored templates. A dish, amount or error
// we don't recognise must survive intact. This is a view over the transcript.
const review = "सामान और कुल रकम जाँच लें। क्या सिम्युलेटेड ऑर्डर करूँ?";
const matches = "ये व्यंजन आपकी पसंद से मेल खाते हैं।";
const placed = "सिम्युलेटेड ऑर्डर हो गया है। नीचे उसकी स्थिति देखें।";
const hindi = new Map<string, string>([
  ["Items aur total check karein. Simulated order place karun?", review],
  ["Check the items and total below. Place this simulated order?", review],
  ["Simulated order placed. Follow its progress below.", placed],
  ["Simulated order place ho gaya. Status neeche dekhein.", placed],
  ["Here are dishes that match your request.", matches],
  ["Ye options aapke filters se match karte hain.", matches],
  [
    "No order placed. Your cart is still here.",
    "ऑर्डर नहीं हुआ। आपका कार्ट सुरक्षित है।",
  ],
  [
    "Cart and request filters cleared. Your profile still applies.",
    "कार्ट और इस बार के फ़िल्टर हटा दिए। प्रोफ़ाइल की पसंद अभी भी लागू है।",
  ],
  [
    "Review a fresh preview before confirming.",
    "पुष्टि से पहले ऑर्डर का नया विवरण देखें।",
  ],
  ["Your cart is empty.", "आपका कार्ट खाली है।"],
  [
    "Empty your cart before starting a new request.",
    "नई खोज से पहले कार्ट खाली करें।",
  ],
  ["Which dish should I find?", "कौन सा व्यंजन ढूँढूँ?"],
  ["Which dish would you like to add?", "आप कौन सा व्यंजन जोड़ना चाहते हैं?"],
  ["Which dish do you mean?", "आप किस व्यंजन की बात कर रहे हैं?"],
  ["Choose a dish below to add it.", "कार्ट में जोड़ने के लिए नीचे से व्यंजन चुनें।"],
  ["Which displayed dish would you like to add?", "इनमें से कौन सा व्यंजन जोड़ूँ?"],
  ["Which cart item do you want to remove?", "कार्ट से क्या हटाना है?"],
  ["Kaunsi cart item?", "कार्ट में किस व्यंजन की बात कर रहे हैं?"],
  ["Which dish should I change the quantity of?", "किस व्यंजन की मात्रा बदलूँ?"],
  [
    "How many servings would you like (1–20)?",
    "आपको कितनी सर्विंग चाहिए (1–20)?",
  ],
  [
    "These servings exceed your remaining budget.",
    "इतनी मात्रा आपके बचे बजट में नहीं आएगी।",
  ],
  ["Here are options within your revised budget.", "ये विकल्प आपके नए बजट में हैं।"],
  [
    "No eligible matches for the revised budget. What else should I look for?",
    "नए बजट में कोई मेल नहीं मिला। और क्या ढूँढूँ?",
  ],
  [
    "No matching dishes are open for this request.",
    "आपकी पसंद का कोई व्यंजन अभी उपलब्ध नहीं है।",
  ],
  [
    "Here are matching dishes. No items added or order placed.",
    "ये व्यंजन आपकी पसंद से मेल खाते हैं। कार्ट में कुछ नहीं जोड़ा और ऑर्डर नहीं किया।",
  ],
  [
    "I won’t change your cart or place an order.",
    "मैं आपका कार्ट नहीं बदलूँगा और ऑर्डर नहीं करूँगा।",
  ],
  ["What kind of food are you in the mood for?", "आज आपका क्या खाने का मन है?"],
  ["What would you like instead?", "आप इसके बदले क्या चाहेंगे?"],
  ["Which option do you prefer?", "आपको कौन सा विकल्प पसंद है?"],
]);
export const hasDevanagari = (text: string) => /[\u0900-\u097F]/.test(text);
export function replyText(original: string, locale: string) {
  if (locale !== "hi-IN") return original;
  const translated = hindi.get(original);
  if (translated) return translated;
  if (
    original ===
      "Items aur total check karein. Simulated order place karun? ₹2,000 se zyada ke liye extra approval chahiye." ||
    original ===
      "Check the items and total below. Place this simulated order? This exceeds ₹2,000 and requires an extra approval."
  )
    return review + " कुल रकम ₹2,000 से अधिक है। अलग से मंज़ूरी ज़रूरी है।";
  const extra = original.match(
    /^Above ₹2,000\. Approve (₹[0-9,.]+) separately to place this order\.$/,
  );
  if (extra)
    return (
      "कुल रकम ₹2,000 से अधिक है। ऑर्डर करने के लिए " + extra[1] + " की अलग से मंज़ूरी दें।"
    );
  const miss = original.match(
    /^No eligible matches(?: for (\d+) servings)? with your current filters and (₹[0-9,.]+) remaining\. (Which other dish should I look for\?|Would you like to choose a different dish from these alternatives\?)$/,
  );
  if (miss)
    return (
      "बचे हुए " +
      miss[2] +
      " और मौजूदा फ़िल्टर में " +
      (miss[1] ? miss[1] + " सर्विंग के लिए " : "") +
      "कोई मेल नहीं मिला। " +
      (miss[3].startsWith("Which")
        ? "और क्या ढूँढूँ?"
        : "क्या आप इन विकल्पों में से कोई दूसरा व्यंजन चुनना चाहेंगे?")
    );
  return original;
}
export function voicesFor(language: string) {
  const voices = window.speechSynthesis?.getVoices?.() ?? [];
  const exact = (v: SpeechSynthesisVoice) =>
    v.lang.replace("_", "-").toLowerCase() === language.toLowerCase();
  return voices
    .filter(
      (v) =>
        v.localService &&
        (exact(v) ||
          v.lang.toLowerCase().split(/[-_]/)[0] === language.slice(0, 2)),
    )
    .sort((a, b) => Number(exact(b)) - Number(exact(a)));
}
export function speakable(text: string, hi: boolean) {
  // Keep the underlying written amount intact, including paise.
  return text.replace(
    /₹(\d+(?:,\d+)*)(?:\.(\d{2}))?(?!\d|\.\d)/g,
    (_, whole: string, part?: string) => {
      const value = whole.replaceAll(",", "");
      const sum =
        value +
        " " +
        (Number(value) === 1 ? (hi ? "रुपया" : "rupee") : hi ? "रुपये" : "rupees");
      return part && Number(part) > 0
        ? sum +
            (hi ? " और " : " and ") +
            Number(part) +
            (Number(part) === 1
              ? hi
                ? " पैसा"
                : " paisa"
              : hi
                ? " पैसे"
                : " paise")
        : sum;
    },
  );
}
