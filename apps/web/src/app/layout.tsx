import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Project Aether — Archipelago",
  description:
    "LBS-powered generative 3D world creation with AI. WorldLabs-style async scene synthesis.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}
