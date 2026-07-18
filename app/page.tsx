import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "一封生日问候",
  description: "李士博送出的一封生日问候。",
};

export default function Home() {
  return (
    <main className="site-shell">
      <iframe
        className="site-frame"
        src="/birthday-letter.html"
        title="一封生日问候"
        allow="autoplay"
      />
    </main>
  );
}
