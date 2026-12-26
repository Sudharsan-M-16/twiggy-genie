import { test as base, type Request } from "@playwright/test";

export { expect, type Page } from "@playwright/test";

// One worker shares the client's public address across all ephemeral profiles.
// Count requests without routing traffic or changing the application's clock.
// Wait between scenarios, never inside a timed journey. Keep real 429s visible.
const paced = base.extend<{ chatBudget: void }>({
  chatBudget: [
    async ({ context }, use, info) => {
      let chats = 0;
      const observe = (request: Request) => {
        if (
          request.method() === "POST" &&
          new URL(request.url()).pathname === "/api/chat"
        )
          chats++;
      };
      context.on("request", observe);
      const start = performance.now();
      try {
        await use();
      } finally {
        context.off("request", observe);
        // The server permits 60/minute. Leave margin for uneven bursts.
        const wait = Math.max(0, 1350 * chats - (performance.now() - start));
        info.annotations.push({
          type: "chat-budget",
          description: `${chats} requests, ${Math.ceil(wait)} ms cooldown`,
        });
        if (wait > 0) await new Promise((done) => setTimeout(done, wait));
      }
    },
    { auto: true },
  ],
});

// Even the seeded desktop and mobile journeys now share enough turns to
// hit a single minute window. Preserve the same limits in both environments.
export const test = paced;
