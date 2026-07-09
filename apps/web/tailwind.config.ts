import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"]
      },
      colors: {
        civic: {
          ink: "#172026",
          muted: "#5b6770",
          line: "#d9e2e7",
          panel: "#f7fafb",
          teal: "#0f766e",
          blue: "#2563eb",
          amber: "#b7791f"
        }
      }
    }
  },
  plugins: []
} satisfies Config;
