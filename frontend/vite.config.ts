import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwind from "@tailwindcss/vite";

export default defineConfig({
  build: {
    assetsInlineLimit: 0,
    rolldownOptions: { input: { index: "index.html", demo: "src/demo.ts" } },
  },
  plugins: [
    react(),
    tailwind(),
    {
      name: "early-demo",
      apply: "build",
      transformIndexHtml(_, ctx) {
        const entry = Object.values(ctx.bundle ?? {}).find(
          (item) =>
            item.type === "chunk" && item.isEntry && item.name === "demo",
        );
        if (!entry) throw new Error("Missing demo startup entry");
        return [
          {
            tag: "script",
            attrs: { type: "module", async: true, src: "/" + entry.fileName },
            injectTo: "head-prepend",
          },
        ];
      },
    },
  ],
});
