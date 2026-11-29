import "./globals.css";
import type { Metadata, Viewport } from "next";

export const metadata: Metadata = {
  metadataBase: new URL(process.env.SITE_URL ?? "https://mkproductionlab.com"),
  title: "MK Production",
  description: "3Dプリント・ものづくり・AI · MK Production",
  alternates: { types: { "application/rss+xml": [{ url: "/feed.xml", title: "MK Production · ニュース" }] } },
};
export const viewport: Viewport = { width: "device-width", initialScale: 1 };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ja">
      <body>{children}</body>
    </html>
  );
}
