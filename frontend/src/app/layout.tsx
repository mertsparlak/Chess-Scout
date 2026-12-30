import "@fontsource-variable/manrope";
import "./globals.css";

export const metadata = {
  title: "Chess Scout — Oyuncu Analizi",
  description:
    "Lichess ve Chess.com oyunlarıyla rakibinin stilini, açılışlarını ve hatalarını incele.",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="tr">
      <body>{children}</body>
    </html>
  );
}
