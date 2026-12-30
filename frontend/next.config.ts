import type { NextConfig } from "next";

const config: NextConfig = {
  devIndicators: false,
  // Stockfish can take several minutes for a full set of games.
  experimental: { proxyTimeout: 600_000 },
  async rewrites() {
    const api = process.env.SCOUT_API_TARGET || "http://127.0.0.1:8000";
    return [{ source: "/api/:path*", destination: api + "/api/:path*" }];
  },
};
export default config;
