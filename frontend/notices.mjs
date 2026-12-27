// Refresh the shipped acknowledgments from the installed, lockfile-pinned packages.
// From frontend/ run node notices.mjs > public/third-party-notices.txt.
import { readFileSync } from "node:fs";

const groups = new Map();
for (const pkg of [
  "react",
  "react-dom",
  "scheduler",
  "lucide-react",
  "@fontsource-variable/dm-sans",
  "tailwindcss",
  "vite",
]) {
  const read = (file) =>
    readFileSync(
      new URL(`node_modules/${pkg}/${file}`, import.meta.url),
      "utf8",
    );
  const { version } = JSON.parse(read("package.json"));
  // Only the module-preload helper from Vite is included, not the bundler itself.
  const license = (
    pkg === "vite"
      ? read("LICENSE.md").split("# Licenses of bundled dependencies")[0]
      : read("LICENSE")
  ).trim();
  if (!groups.has(license)) groups.set(license, []);
  groups.get(license).push(`${pkg} ${version}`);
}
console.log("Twiggy Genie | Browser dependencies");
for (const [license, packages] of groups)
  console.log("\n" + packages.join(", ") + "\n\n" + license);
