import type { NextConfig } from "next";

// The browser calls /api/* on this server, which forwards to FastAPI. This
// keeps the backend address out of the page and avoids CORS setup.
const backend = process.env.BACKEND_URL ?? "http://127.0.0.1:8000";

const nextConfig: NextConfig = {
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${backend}/:path*` }];
  },
};

export default nextConfig;
