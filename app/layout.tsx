import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "一封生日问候",
  description: "李士博送出的一封生日问候。",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}
