"use client";

import Image from "next/image";
import dynamic from "next/dynamic";
import { useEffect, useState, useRef, type FormEvent } from "react";
import {
  ArrowRight,
  ChessKnight,
  ChevronDown,
  KeyRound,
  LoaderCircle,
  UserRound,
  Radar,
  BookOpen,
  Swords,
  AlertCircle,
  Plus,
  RefreshCw,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import Guide from "@/components/guide";
import { cn } from "@/lib/utils";
import type { Report } from "@/lib/report";

const Analysis = dynamic(() => import("@/components/analysis"), {
  loading: () => <p role="status">Rapor hazırlanıyor…</p>,
});
const storageKey = "chess_scout_lichess_token";
const features = [
  [Radar, "Oyuncu profili", "Oyun tarzı ve büyükusta benzerliği"],
  [BookOpen, "Açılış repertuarı", "Sık oynanan ve zorlanılan açılışlar"],
  [Swords, "Karşı strateji", "Rakibe özel oyun planı ve öneriler"],
] as const;

export default function Home() {
  const [engine, setEngine] = useState("Bağlanıyor");
  const [username, setUsername] = useState("mertparlaks");
  const [platform, setPlatform] = useState("lichess");
  const [games, setGames] = useState(10);
  const [token, setToken] = useState("");
  const [saved, setSaved] = useState(false);
  const [expanded, setExpanded] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [report, setReport] = useState<Report>();
  const input = useRef<HTMLInputElement>(null);

  async function checkHealth() {
    setEngine("Bağlanıyor");
    try {
      const response = await fetch("/api/health", {
        signal: AbortSignal.timeout(8000),
      });
      if (!response.ok) throw new Error();
      const info = await response.json();
      setEngine(info.stockfish_available ? "Stockfish 16.1" : "Sezgisel motor");
    } catch {
      setEngine("Çevrimdışı");
    }
  }

  useEffect(() => {
    void checkHealth();
    try {
      const initial = localStorage.getItem(storageKey) || "";
      setToken(initial);
      setSaved(!!initial);
    } catch {
      /* Private mode */
    }
  }, []);

  function updateToken(value: string) {
    setToken(value);
    try {
      if (value.trim()) localStorage.setItem(storageKey, value.trim());
      else localStorage.removeItem(storageKey);
      setSaved(!!value.trim());
    } catch {
      setSaved(false);
      setError(
        "Tarayıcı kayda izin vermedi. Anahtar yalnızca bu sayfada kullanılacak.",
      );
    }
  }

  async function analyze(event: FormEvent) {
    event.preventDefault();
    if (loading) return;
    if (!username.trim()) {
      input.current?.focus();
      setError("Bir kullanıcı adı gir.");
      return;
    }
    setError("");
    setLoading(true);
    if (engine === "Çevrimdışı") void checkHealth();
    try {
      const res = await fetch("/api/analyze/user", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: username.trim(),
          platform,
          max_games: games,
          lichess_token:
            platform === "lichess" ? token.trim() || undefined : undefined,
        }),
      });
      const data = await res.json().catch(() => null);
      if (
        !res.ok ||
        !data?.profile?.summary ||
        !data.gm_similarity?.primary_match ||
        !data.counter_strategy
      ) {
        setError(
          typeof data?.detail === "string"
            ? data.detail
            : "Analiz alınamadı. Motor bağlantısını kontrol edip tekrar dene.",
        );
        return;
      }
      setReport(data);
      window.scrollTo(0, 0);
    } catch {
      setError("Sunucuya ulaşılamadı. Bağlantını kontrol edip tekrar dene.");
    } finally {
      setLoading(false);
    }
  }

  function reset() {
    setReport(undefined);
    setExpanded(false);
    requestAnimationFrame(() => {
      input.current?.focus();
      input.current?.select();
    });
  }

  const offline = engine === "Çevrimdışı";
  return (
    <div className="min-h-svh flex flex-col">
      <a href="#main" className="sr-only focus:not-sr-only focus:p-3">
        İçeriğe geç
      </a>
      <header className="sticky top-0 z-20 bg-background border-b print:static">
        <div className="wrap flex items-center justify-between flex-wrap min-h-18 sm:min-h-20">
          <a
            className="flex items-center gap-1 sm:gap-2 font-extrabold tracking-tight text-lg sm:text-2xl"
            href="/"
            onClick={(e) => {
              e.preventDefault();
              reset();
            }}
          >
            <ChessKnight
              className="text-primary size-8 sm:size-9"
              strokeWidth={1.7}
            />
            Chess Scout
          </a>
          <div className="flex gap-0 sm:gap-6 items-center print:hidden">
            <div
              role="status"
              className="text-xs sm:text-sm flex gap-2 items-center text-muted-foreground font-medium"
            >
              <span
                className={cn(
                  "size-2 rounded-full",
                  offline
                    ? "bg-destructive"
                    : engine === "Bağlanıyor"
                      ? "bg-primary"
                      : "bg-positive",
                )}
              />
              {engine}
            </div>
            {offline && (
              <Button
                variant="ghost"
                className="w-11 px-0"
                onClick={checkHealth}
                aria-label="Bağlantıyı yenile"
              >
                <RefreshCw />
              </Button>
            )}
            <span className="hidden sm:block border-l h-5" />
            <Guide />
          </div>
        </div>
      </header>
      <main id="main" className="wrap flex flex-col grow">
        {report ? (
          <>
            <Button
              className="self-start px-0 mt-4 print:hidden"
              variant="ghost"
              onClick={reset}
            >
              <Plus />
              Yeni analiz
            </Button>
            <Analysis report={report} />
          </>
        ) : (
          <>
            <section className="relative grid md:items-center grow gap-4 md:grid-cols-[1fr_40%] lg:grid-cols-[1fr_46%] py-9 sm:py-14 md:py-10">
              <div className="w-full min-w-0 md:max-w-[540px] mx-auto md:ml-0">
                <div className="label flex items-center gap-3 max-md:pr-[29%]">
                  <span className="h-px bg-primary w-8" />
                  Oyuncu analizi
                </div>
                <h1 className="mt-5 max-md:pr-[29%] text-[clamp(2rem,10.6vw,4rem)] md:text-[clamp(2.7rem,6vw,5rem)] leading-[1.07] tracking-[-.06em] font-bold">
                  Rakibini{" "}
                  <em className="font-serif text-primary tracking-[-.045em] font-normal">
                    tanı.
                  </em>
                </h1>
                <p className="mt-6 md:mt-4 text-muted-foreground leading-relaxed sm:text-lg max-w-[465px]">
                  Rakibinin son oyunlarını incele. Hangi açılışlarda
                  zorlandığını ve baskı altında nasıl oynadığını gör.
                </p>
                <form className="mt-8" onSubmit={analyze}>
                  <fieldset disabled={loading} className="grid gap-5">
                    <label className="text-sm font-semibold">
                      Kullanıcı adı
                      <span className="relative mt-2 block">
                        <UserRound
                          size={19}
                          className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground"
                        />
                        <Input
                          ref={input}
                          className="pl-12 font-medium"
                          value={username}
                          onChange={(e) => setUsername(e.target.value)}
                          autoComplete="off"
                          autoCapitalize="none"
                          spellCheck={false}
                          required
                          placeholder="Oyuncunun kullanıcı adı"
                        />
                      </span>
                    </label>
                    <div className="grid grid-cols-[1.4fr_1fr] gap-3 sm:gap-5">
                      <Select
                        label="Platform"
                        value={platform}
                        change={setPlatform}
                      >
                        <option value="lichess">Lichess</option>
                        <option value="chesscom">Chess.com</option>
                      </Select>
                      <Select
                        label="Oyun sayısı"
                        value={String(games)}
                        change={(v) => setGames(Number(v))}
                      >
                        {[10, 15, 20].map((n) => (
                          <option key={n} value={n}>
                            {n} oyun
                          </option>
                        ))}
                      </Select>
                    </div>
                    <Button
                      disabled={loading}
                      className="group min-h-14 text-base mt-1"
                    >
                      {loading ? (
                        <>
                          <LoaderCircle className="animate-spin" />
                          Analiz ediliyor…
                        </>
                      ) : (
                        <>
                          Analizi başlat
                          <ArrowRight className="size-5! transition-transform group-hover:translate-x-1" />
                        </>
                      )}
                    </Button>
                    {platform === "lichess" && (
                      <div className="-mt-3">
                        <Button
                          variant="ghost"
                          type="button"
                          className="px-0 font-medium text-[13px]"
                          aria-expanded={expanded}
                          onClick={() => setExpanded(!expanded)}
                        >
                          <KeyRound /> Lichess API anahtarı{" "}
                          {saved ? "· Kayıtlı" : "(isteğe bağlı)"}
                          <ChevronDown
                            className={cn(
                              "transition-transform",
                              expanded && "rotate-180",
                            )}
                          />
                        </Button>
                        {expanded && (
                          <div className="space-y-3">
                            <p className="muted">
                              Sorgu sınırını yükseltmek için{" "}
                              <a
                                href="https://lichess.org/account/oauth/token"
                                target="_blank"
                                rel="noreferrer"
                                className="underline"
                              >
                                anahtar oluştur
                              </a>
                              . Anahtar bu tarayıcıda saklanır.
                            </p>
                            <div className="flex gap-2">
                              <Input
                                type="password"
                                aria-label="Lichess API anahtarı"
                                autoComplete="off"
                                value={token}
                                onChange={(e) => updateToken(e.target.value)}
                              />
                              {token && (
                                <Button
                                  type="button"
                                  variant="outline"
                                  onClick={() => updateToken("")}
                                >
                                  Sil
                                </Button>
                              )}
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                  </fieldset>
                  {loading && (
                    <p role="status" className="muted">
                      Oyunlar inceleniyor. Bu işlem birkaç dakika sürebilir.
                    </p>
                  )}
                  {error && (
                    <p
                      className="flex items-start gap-2 text-destructive text-sm mt-3"
                      role="alert"
                    >
                      <AlertCircle size={18} />
                      {error}
                    </p>
                  )}
                </form>
              </div>
              <Image
                src="/knight.webp"
                alt=""
                width={1254}
                height={1254}
                sizes="(min-width:1280px) 540px, (min-width:768px) 42vw, 28vw"
                loading="eager"
                className="absolute right-0 top-6 w-[29%] max-w-32 md:max-w-none md:static md:w-full mix-blend-screen opacity-90 pointer-events-none"
              />
            </section>
            <ul className="grid gap-6 md:grid-cols-3 border-t py-8 sm:py-10">
              {features.map(([Icon, title, desc]) => (
                <li key={title} className="flex gap-4">
                  <Icon
                    size={26}
                    strokeWidth={1.55}
                    className="text-primary mt-1"
                  />
                  <div>
                    <h2 className="font-bold">{title}</h2>
                    <p className="muted mt-1">{desc}</p>
                  </div>
                </li>
              ))}
            </ul>
          </>
        )}
      </main>
    </div>
  );
}

function Select({
  label,
  value,
  change,
  children,
}: {
  label: string;
  value: string;
  change: (v: string) => void;
  children: React.ReactNode;
}) {
  return (
    <label className="text-sm min-w-0 font-semibold">
      {label}
      <span className="block relative mt-2">
        <select
          className="appearance-none w-full rounded-md border border-input bg-muted h-13 pl-3 sm:pl-4 pr-7 text-base font-medium transition-colors hover:border-muted-foreground"
          value={value}
          onChange={(e) => change(e.target.value)}
        >
          {children}
        </select>
        <ChevronDown
          size={17}
          className="absolute pointer-events-none right-2 sm:right-4 top-1/2 -translate-y-1/2 text-muted-foreground"
        />
      </span>
    </label>
  );
}
