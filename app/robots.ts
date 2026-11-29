import type { MetadataRoute } from "next";
import { SITE } from "../lib/social";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: { userAgent: "*", allow: "/", disallow: ["/orders", "/order", "/admin", "/kobe", "/login", "/api/"] },
    sitemap: `${SITE}/sitemap.xml`,
  };
}
