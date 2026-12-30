"use client";

import { useEffect, useRef, useState } from "react";
import { Check, X, Download, Printer } from "lucide-react";
import { Tabs, TabsList, TabsContent, TabsTrigger } from "./ui/tabs";
import { Button } from "./ui/button";
import { BlurText, NumberTicker } from "./animations";
import { Results, Clocks, Style } from "./performance";
import { Positions } from "./positions";
import { OpeningExplorer, Board } from "./board";
import { Profile } from "./profile";
import {
  number,
  percent,
  confidence,
  fraction,
  openingName,
  plain,
  type Report,
  type Opening,
} from "@/lib/report";
import { exportMarkdownReport, printPDFReport } from "@/utils/exporter";

const tabs = [
  ["all", "Genel bakış"],
  ["profile", "Profil"],
  ["critical", "Konumlar"],
  ["opening", "Açılışlar"],
  ["timing", "Zamanlama"],
  ["strategy", "Strateji"],
] as const;

export default function Analysis({ report: r }: { report: Report }) {
  const [tab, setTab] = useState("all");
  const title = useRef<HTMLHeadingElement>(null);
  useEffect(() => title.current?.focus({ preventScroll: true }), []);
  const { summary: s, repertoire, blunder_timing, book_exit } = r.profile;
  const gm = r.gm_similarity?.primary_match;
  const metrics = [
    ["Oyun", s.total_games],
    ["Kazanma", "%" + number(s.win_rate_pct)],
    ["Doğruluk", percent(s.avg_accuracy_pct)],
    ["ACPL", number(s.acpl)],
    ["Büyük hata / oyun", number(s.blunders_per_game)],
  ];
  return (
    <article className="pb-16 [overflow-wrap:anywhere]">
      <div className="flex flex-wrap items-center justify-between gap-4 mt-4">
        <h1
          ref={title}
          tabIndex={-1}
          className="text-4xl font-bold tracking-tight focus:outline-none"
        >
          {r.target_username}
        </h1>
        <div className="flex gap-3 print:hidden">
          <Button variant="outline" onClick={printPDFReport}>
            <Printer />
            PDF
          </Button>
          <Button variant="outline" onClick={() => exportMarkdownReport(r)}>
            <Download />
            Markdown
          </Button>
        </div>
      </div>
      <dl className="my-7 grid grid-cols-2 sm:grid-cols-5 gap-y-5 gap-x-3 border-y py-5">
        {metrics.map(([name, value]) => (
          <div key={name}>
            <dt className="muted">{name}</dt>
            <dd className="num text-2xl lg:text-3xl mt-1">{value}</dd>
          </div>
        ))}
      </dl>
      <p className="muted">
        {s.date_range?.join(" – ")} ·{" "}
        {s.sources.stockfish
          ? "Stockfish · Derinlik " + s.depth
          : "Stockfish ölçümü yok"}
        {s.sources.pgn ? " · PGN değerlendirmeleri" : ""}
      </p>
      <p className="muted mb-5">
        Değerlendirilen hamle {s.measured}/{s.moves} · ACPL için {s.cp_moves}{" "}
        hamle · Mat içeren {s.mate_moves} hamle · Doğruluk için{" "}
        {s.accuracy_games} oyun · Örneklem güveni{" "}
        {confidence[s.accuracy_confidence]}
      </p>
      <details className="muted mb-6 print:hidden">
        <summary className="py-2">Ölçümler nasıl okunur?</summary>
        <p>
          Oranlarda olay sayısı, gözlem sayısı ve farklı oyun sayısı birlikte
          verilir. Güven düzeyi yalnızca örneklem büyüklüğünü özetler. Orta için
          10 gözlem ve 5 oyun, yüksek için 40 gözlem ve 20 oyun gerekir.
        </p>
        <p>
          Az süre, hamle başında başlangıç süresinin %10’u veya iki artıştan
          büyük olan eşik ve altıdır. Sonuç sonrası ölçümler aynı tempoda en
          fazla 30 dakika arayla başlayan yeni oyunları kapsar.
        </p>
        <p>
          ACPL yalnızca iki tarafında da sayısal değerlendirme olan hamleleri
          kapsar. Matlar doğrulukta ve hata sayısında hesaba katılır. Büyük hata
          kazanma şansında en az 15 yüzde puanlık düşüştür.
        </p>
      </details>
      {Object.keys(s.skipped).length > 0 && (
        <p className="muted mb-4">
          {Object.values(s.skipped).reduce((a, b) => a + b, 0)} oyun atlandı.
          Yalnızca geçerli, bitmiş ve tekrarsız standart oyunlar incelenir.
        </p>
      )}
      {s.measured < s.moves && (
        <p className="text-primary mb-5">
          Eksik motor verisi var. Ölçülemeyen hamleler puanlara katılmadı.
        </p>
      )}
      {!gm && (
        <p className="muted mb-6">
          Stil karşılaştırması için beş ortak ölçümün her birinde en az beş oyun
          gerekir.
        </p>
      )}
      {gm && r.gm_similarity && (
        <div className="flex flex-wrap items-start justify-between gap-6 pb-7">
          <div className="max-w-xl">
            <p className="label">Oyuncu kimliği</p>
            <h2 className="text-2xl sm:text-3xl font-bold tracking-tight mt-2">
              <BlurText text={plain(r.gm_similarity.archetype.badge)} />
            </h2>
            <p className="muted mt-2">{r.gm_similarity.archetype.tagline}</p>
          </div>
          <div>
            <p className="label">En yakın büyükusta</p>
            <div className="mt-2 text-2xl font-semibold">
              {gm.name}{" "}
              <span className="num text-primary">
                <NumberTicker value={gm.similarity_pct} />
                /100
              </span>
            </div>
            <p className="muted mt-2">{gm.title}</p>
          </div>
        </div>
      )}
      <Tabs value={tab} onValueChange={setTab}>
        <TabsList aria-label="Analiz bölümleri" className="print:hidden">
          {tabs.map(([id, name]) => (
            <TabsTrigger key={id} value={id}>
              {name}
            </TabsTrigger>
          ))}
        </TabsList>
        {tabs.map(([id]) => (
          <TabsContent key={id} value={id} className="mt-5">
            <div
              className={
                id === "all" || id === "profile"
                  ? "grid gap-x-12 gap-y-9 lg:grid-cols-2 print:block print:space-y-7"
                  : "print:space-y-7"
              }
            >
              <Profile report={r} show={id === "all" || id === "profile"} />
              <div className={id === "critical" ? "" : "hidden print:block"}>
                <Positions profile={r.profile} />
              </div>
              {id === "opening" && <OpeningExplorer profile={r.profile} />}
              <Openings
                data={repertoire}
                exit={book_exit}
                show={id === "all" || id === "opening"}
              />
              <Timing
                timing={blunder_timing}
                show={id === "all" || id === "timing"}
              />
              <div
                className={
                  id === "all" || id === "profile" ? "" : "hidden print:block"
                }
              >
                <Results profile={r.profile} />
              </div>
              <div
                className={
                  id === "all" || id === "timing"
                    ? "col-span-full"
                    : "hidden print:block"
                }
              >
                <Clocks profile={r.profile} />
              </div>
              <div
                className={
                  id === "all" || id === "profile"
                    ? "contents"
                    : "hidden print:block"
                }
              >
                <Style profile={r.profile} />
              </div>
              <Strategy
                strategy={r.counter_strategy}
                show={id === "all" || id === "strategy"}
              />
            </div>
          </TabsContent>
        ))}
      </Tabs>
    </article>
  );
}

type Section = { show: boolean };

function Openings({
  data,
  exit,
  show,
}: Section & {
  exit: Report["profile"]["book_exit"];
  data: Report["profile"]["repertoire"];
}) {
  function list(title: string, items: Opening[]) {
    return (
      <div>
        <h4 className="text-primary font-semibold">{title}</h4>
        {items.length ? (
          items.map((o) => (
            <div className="row" key={o.name}>
              {openingName(o.name)}
              <span className="num">
                {o.count}/{o.share.total} · {confidence[o.share.confidence]}
              </span>
            </div>
          ))
        ) : (
          <p className="muted mt-2">Açılış bulunamadı.</p>
        )}
      </div>
    );
  }
  return (
    <section className={show ? "section" : "hidden print:block section"}>
      <h3>Açılış repertuarı</h3>
      <p className="muted mb-4">
        Son bilinen açılış konumundan önce ve sonra doğruluk ·{" "}
        {percent(exit.before)} → {percent(exit.after)} · {exit.games} oyun ·{" "}
        {confidence[exit.confidence]}
      </p>
      <div className="grid gap-5 sm:grid-cols-2">
        {list("Beyaz", data.white_top)}
        {list("Siyah", data.black_top)}
      </div>
      <h4 className="font-semibold mt-6">İlk 15 hamlede ACPL</h4>
      <p className="muted">
        En az üç oyunda tekrarlanan hatlar önce gösterilir. Tek oyunluk
        gözlemler genellenemez.
      </p>
      {data.weakest_openings.length ? (
        data.weakest_openings.map((o) => (
          <div className="row flex-wrap" key={o.color + o.eco + o.name}>
            <span>
              <span className="num text-primary">
                {o.color === "white" ? "Beyaz" : "Siyah"} · {o.games_played}{" "}
                oyun · {confidence[o.confidence]} · {o.eco}
              </span>{" "}
              {openingName(o.name)}
            </span>
            <span className="muted">
              Kazanma %{number(o.win_rate_pct)} · ACPL {number(o.acpl)}
            </span>
          </div>
        ))
      ) : (
        <p className="muted mt-2">Karşılaştırma için yeterli oyun yok.</p>
      )}
    </section>
  );
}

function Timing({
  timing: t,
  show,
}: Section & { timing: Report["profile"]["blunder_timing"] }) {
  const phases = [
    ["Açılış · 1–15", t.opening_pct, t.opening_sample],
    ["Orta oyun · 16–30", t.midgame_pct, t.midgame_sample],
    ["Geç aşama · 31+", t.late_pct, t.late_sample],
  ] as const;
  return (
    <section className={show ? "section" : "hidden print:block section"}>
      <h3>Hata zamanlaması</h3>
      <p className="font-bold text-primary">{plain(t.peak_phase)}</p>
      <p className="muted mt-1">{t.peak_description}</p>
      {phases.map(([phase, pct, sample]) => (
        <div className="mt-6" key={phase}>
          <div className="flex flex-wrap gap-2 justify-between text-sm">
            {phase}
            <span className="num">{fraction(sample)}</span>
          </div>
          <div className="mt-2 h-1.5 bg-border">
            <div
              className="h-full bg-primary"
              style={{ width: (pct ?? 0) + "%" }}
            />
          </div>
        </div>
      ))}
    </section>
  );
}

function Strategy({
  strategy: s,
  show,
}: Section & { strategy: Report["counter_strategy"] }) {
  return (
    <section
      className={show ? "section col-span-full" : "hidden print:block section"}
    >
      <h3>Karşı strateji</h3>
      <p className="max-w-3xl leading-relaxed">{s.summary_statement}</p>
      {s.plans.map((plan, i) => (
        <div className="border-t mt-5 pt-4" key={i}>
          <h4 className="font-semibold text-primary">
            {plan.side === "white" ? "Beyazla" : "Siyahla"} hazırlık ·{" "}
            {confidence[plan.confidence]} güven
          </h4>
          <p className="my-2">{plan.text}</p>
          {plan.fen && (
            <div className="max-w-64">
              <Board fen={plan.fen} flip={plan.side === "black"} />
            </div>
          )}
          {plan.url && (
            <a
              className="underline text-sm"
              href={plan.url}
              target="_blank"
              rel="noreferrer"
            >
              Örnek oyun
            </a>
          )}
        </div>
      ))}
      {!s.plans.length &&
        !s.dos.length &&
        !s.donts.length &&
        s.exploitation_steps.length === 1 && (
          <p className="muted mt-3">Kişisel öneri için yeterli tekrar yok.</p>
        )}
      {s.exploitation_steps.length > 0 && (
        <ol className="mt-5">
          {s.exploitation_steps.map((step, i) => (
            <li key={step} className="flex items-start gap-5 py-4 border-t">
              <span className="num text-primary">0{i + 1}</span>
              <p className="muted max-w-4xl">
                {plain(step)
                  .split("**")
                  .map((piece, j) =>
                    j % 2 ? (
                      <strong key={j} className="text-foreground">
                        {piece}
                      </strong>
                    ) : (
                      piece
                    ),
                  )}
              </p>
            </li>
          ))}
        </ol>
      )}
      <div className="grid gap-8 mt-6 sm:grid-cols-2">
        {(
          [
            ["Yapılacaklar", s.dos, Check, "text-positive"],
            ["Kaçınılacaklar", s.donts, X, "text-destructive"],
          ] as const
        )
          .filter(([, items]) => items.length)
          .map(([title, items, Icon, color]) => (
            <div key={title}>
              <h4 className="font-bold mb-3">{title}</h4>
              <ul className="space-y-3">
                {items.map((item) => (
                  <li key={item} className="flex gap-3 muted">
                    <Icon className={color} size={18} />
                    {item}
                  </li>
                ))}
              </ul>
            </div>
          ))}
      </div>
    </section>
  );
}
