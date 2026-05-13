import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: "#2f5d3a",
        earth: "#8b6f47",
        accent: "#d4a82a",
        background: "#faf7f0",
      },
    },
  },
  plugins: [],
};

export default config;
