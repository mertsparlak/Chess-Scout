import { useState } from "react";
import {
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
} from "recharts";
import { number, type Report } from "@/lib/report";
import { cn } from "@/lib/utils";

const dimensions = [
  ["Aggression", "Agresiflik"],
  ["TacticalSkill", "Taktik"],
  ["PositionalSkill", "Konum"],
  ["TimePressureResistance", "Süre"],
  ["TreeDiversityIndex", "Açılış çeşitliliği"],
  ["TiltIndex", "Tilt"],
  ["GreedIndex", "Materyal"],
  ["CascadeBlunderRisk", "Çöküş"],
];

export function Profile({
  report: r,
  show,
}: {
  report: Report;
  show: boolean;
}) {
  const [overlay, setOverlay] = useState(true);
  const [table, setTable] = useState(false);
  const { scores, tactical_weaknesses: t } = r.profile;
  const { primary_match: gm, top_matches } = r.gm_similarity;
  const data = dimensions.map(([key, label]) => ({
    label,
    player: scores[key],
    master: gm.gm_scores[key] ?? null,
  }));
  const section = cn("section", !show && "hidden print:block");
  return (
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
                outerRadius="62%"
                accessibilityLayer={false}
              >
                <PolarGrid stroke="var(--color-input)" />
                <PolarAngleAxis
                  dataKey="label"
                  tick={{ fill: "var(--color-muted-foreground)", fontSize: 12 }}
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
            100 üzerinden puanlar. Çizgi, verinin bulunmadığını gösterir.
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
                <td className="num">{row.player}</td>
                <td className="num">{row.master ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className={section}>
        <h3>Büyükusta benzerliği</h3>
        {top_matches.map((m) => (
          <div className="border-b py-3 last:border-0" key={m.name}>
            <div className="flex justify-between gap-3 font-bold">
              {m.name}
              <span className="text-primary num">
                %{number(m.similarity_pct)}
              </span>
            </div>
            <p className="muted mt-1">{m.description}</p>
          </div>
        ))}
      </section>
      <section className={section}>
        <h3>Davranış göstergeleri</h3>
        {[
          ["Materyal tuzağına düşme", "GreedIndex"],
          ["İlk hatadan sonra çöküş", "CascadeBlunderRisk"],
          ["Yenilgi sonrası risk", "TiltIndex"],
          ["Galibiyet sonrası aşırı güven", "OverconfidenceIndex"],
        ].map(([label, key]) => (
          <div className="row" key={key}>
            {label}
            <span className="num">%{scores[key]}</span>
          </div>
        ))}
      </section>
      {t && (
        <section className={section}>
          <h3>Taktik göstergeler</h3>
          {[
            ["Taş alma hatası", t.capture_blunders],
            ["Çatal", t.fork_blunders],
            ["Açmaz", t.pin_blunders],
            ["Açarak saldırı", t.discovered_blunders],
            ["Kabul edilen vezir değişimi", t.queen_trades_accepted],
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
