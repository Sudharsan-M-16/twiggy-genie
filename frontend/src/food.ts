import type { Item } from "./api";
// The order matches the two generated series, food/0a.webp through 45b.webp.
export const families = [
  "Aloo Paratha",
  "Bhel Puri",
  "Butter Chicken",
  "Chettinad Chicken",
  "Chicken Kathi Roll",
  "Chilli Paneer",
  "Chocolate Brownie",
  "Chole Bhature",
  "Crab Masala",
  "Dabeli",
  "Dal Makhani",
  "Egg Biryani",
  "Egg Fried Rice",
  "Fish Fry",
  "Fruit Custard",
  "Grilled Chicken Bowl",
  "Gulab Jamun",
  "Hyderabadi Chicken Biryani",
  "Idli Sambar",
  "Jeera Rice",
  "Kadai Paneer",
  "Kung Pao Chicken",
  "Lemon Rice",
  "Masala Dosa",
  "Medu Vada",
  "Millet Khichdi",
  "Mutton Biryani",
  "Mysore Masala Dosa",
  "Paneer Biryani",
  "Paneer Butter Masala",
  "Paneer Tikka Salad",
  "Pani Puri",
  "Pav Bhaji",
  "Peanut Chikki",
  "Prawn Curry",
  "Quinoa Salad",
  "Rasmalai",
  "Rava Upma",
  "Rogan Josh",
  "Schezwan Fried Rice",
  "Sprouts Chaat",
  "Vada Pav",
  "Veg Dum Biryani",
  "Veg Hakka Noodles",
  "Veg Manchurian",
  "Veg Thali",
];
export function foodArt(item: Item, occurrence?: number) {
  const family = families.indexOf(item.name.split(" (")[0]);
  const variant = (
    occurrence === undefined
      ? /\((Special|Large)\)/.test(item.name)
      : occurrence % 2
  )
    ? "b"
    : "a";
  return {
    backgroundImage:
      family < 0
        ? "url(/genie.svg)"
        : `url(/food/${family}${variant}.webp), url(/genie.svg)`,
    backgroundPosition: "center",
    backgroundSize: "cover, 30%",
    backgroundColor: "#faf3df",
  };
}

export const art = (id: string, item?: Item, occurrence?: number) => {
  if (item && id.startsWith("D")) return foodArt(item, occurrence);
  if (id.endsWith("-10"))
    return {
      backgroundImage: "url(/curd.webp)",
      backgroundSize: "cover",
      backgroundPosition: "center",
    };
  const n = Math.min(Number(id.split("-")[1]) || 1, 9) - 1;
  return {
    backgroundPosition: (n % 3) * 50 + "% " + Math.floor(n / 3) * 50 + "%",
  };
};
