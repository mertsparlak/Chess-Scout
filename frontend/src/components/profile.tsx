import { useState } from "react";
import {
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
} from "recharts";
import { label, number, behaviors, fraction, type Report } from "@/lib/report";
import { cn } from "@/lib/utils";

const ticks: Record<string, string> = {
  short: "Kısa rok",
  development: "Gelişim",
  attack: "Saldırı",
  check: "Şah",
  capture: "Alış",
  storm: "Piyon",
  defense: "Savunma",
  complex: "Seçenek",
};
export function Profile({
  report: r,
  show,
}: {
  report: Report;
  show: boolean;
}) {
  const [overlay, setOverlay] = useState(true);
  const [table, setTable] = useState(false);
  const { tactical_weaknesses: t } = r.profile;
  const gm = r.gm_similarity?.primary_match;
  const data = (r.gm_similarity?.axes ?? []).map((key) => ({
    label: label(key),
    tick: ticks[key],
    player: r.profile.style[key].pct,
    master: gm?.gm_scores[key] ?? null,
  }));
  const section = cn("section", !show && "hidden print:block");
  return (
    <>
      {gm && r.gm_similarity && (
        <>
          <section className={section}>
            <h3>Stil karşılaştırması</h3>
            <div className="flex flex-wrap items-center gap-x-5 text-sm print:hidden">
              <span className="text-primary font-semibold">
                {r.target_username}
              </span>
              <label className="flex items-center gap-2 cursor-pointer min-h-11">
                <input
                  type="checkbox"
                  className="size-4 accent-primary"
                  checked={overlay}
                  onChange={(e) => setOverlay(e.target.checked)}
                />
                <span className="border-b border-dashed">{gm.name}</span>
              </label>
            </div>
            {show && (
              <div className="print:hidden" aria-hidden>
                <ResponsiveContainer width="100%" height={310} minWidth={0}>
                  <RadarChart
                    data={data}
                    outerRadius="58%"
                    accessibilityLayer={false}
                  >
                    <PolarGrid stroke="var(--color-input)" />
                    <PolarAngleAxis
                      dataKey="tick"
                      tick={{
                        fill: "var(--color-muted-foreground)",
                        fontSize: 12,
                      }}
                    />
                    <PolarRadiusAxis
                      tick={false}
                      axisLine={false}
                      domain={[0, 100]}
                    />
                    <Radar
                      dataKey="player"
                      stroke="var(--color-primary)"
                      strokeWidth={2}
                      fill="var(--color-primary)"
                      fillOpacity={0.14}
                      isAnimationActive={false}
                    />
                    {overlay && (
                      <Radar
                        dataKey="master"
                        connectNulls
                        stroke="var(--color-foreground)"
                        strokeDasharray="5 4"
                        fill="none"
                        dot={{ r: 2 }}
                        isAnimationActive={false}
                      />
                    )}
                  </RadarChart>
                </ResponsiveContainer>
              </div>
            )}
            <button
              type="button"
              className="min-h-11 text-sm font-semibold underline underline-offset-4 print:hidden"
              aria-expanded={table}
              onClick={() => setTable(!table)}
            >
              {table ? "Tabloyu gizle" : "Puanları tabloda göster"}
            </button>
            <table
              className={cn(
                "w-full text-sm text-right print:table",
                !table && "hidden",
              )}
            >
              <caption className="muted text-left pb-2">
                Karar veya oyun başına yüzdeler.
              </caption>
              <thead>
                <tr>
                  <th className="text-left">Özellik</th>
                  <th>{r.target_username}</th>
                  <th>{gm.name}</th>
                </tr>
              </thead>
              <tbody>
                {data.map((row) => (
                  <tr key={row.label} className="border-t">
                    <th className="py-2 font-medium text-left">{row.label}</th>
                    <td className="num">{number(row.player)}</td>
                    <td className="num">{number(row.master)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
          <section className={section}>
            <h3>Büyükusta benzerliği</h3>
            <p className="muted">
              Her oyuncudan 60 beyaz ve 60 siyah oyun. Dönem ve süre farkları
              sonucu etkileyebilir.{" "}
              <a
                className="underline"
                href={r.gm_similarity.source}
                target="_blank"
                rel="noreferrer"
              >
                Veri kaynağı
              </a>
            </p>
            {r.gm_similarity.top_matches.map((m) => (
              <div className="border-b py-3 last:border-0" key={m.name}>
                <div className="flex justify-between gap-3 font-bold">
                  {m.name}
                  <span className="text-primary num">
                    {number(m.similarity_pct)}/100
                  </span>
                </div>
                <p className="muted mt-1">
                  {m.title} · Kısa rok %{number(m.gm_scores.short)} · Şah
                  çevresine saldırı %{number(m.gm_scores.attack)}
                </p>
              </div>
            ))}
          </section>
        </>
      )}
      <section className={section}>
        <h3>Davranış göstergeleri</h3>
        <p className="muted">
          Yenilgi ve galibiyet sonrası oranları oyuncunun tüm hamleleriyle
          karşılaştır. Her satırdaki son ifade örneklem güvenini gösterir.
        </p>
        {Object.entries(behaviors).map(([key, label]) => (
          <div className="row" key={key}>
            {label}
            <span className="num text-right">
              {fraction(r.profile.behavior[key])}
            </span>
          </div>
        ))}
      </section>
      {t && (
        <section className={section}>
          <h3>Büyük hatalar ve motorun yanıtları</h3>
          {[
            ["Taş alma hatası", t.capture_blunders],
            ["Çatal", t.fork_blunders],
            ["Açmaz", t.pin_blunders],
            ["Açarak saldırı", t.discovered_blunders],
            ["Gerçekleşen vezir değişimi", t.queen_trades_accepted],
          ].map(([name, count]) => (
            <div className="row" key={name}>
              {name}
              <span className="num">{count}</span>
            </div>
          ))}
        </section>
      )}
    </>
  );
}
