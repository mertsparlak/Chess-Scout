import { useState } from "react";
import { Board } from "./board";
import { Button } from "./ui/button";
import {
  confidence,
  fraction,
  motifs,
  number,
  percent,
  type Report,
} from "@/lib/report";

export function Positions({ profile: p }: { profile: Report["profile"] }) {
  const { examples, missed_mate } = p.critical;
  const [tag, select] = useState("");
  const [i, set] = useState(0);
  const [after, toggle] = useState(false);
  const matches = examples.filter((e) => !tag || e.tags.includes(tag));
  const m = matches[i];
  return (
    <section className="section col-span-full">
      <h3>Kritik konumlar</h3>
      <p className="muted mb-4">
        Kaçırılan tek hamlede mat · {fraction(missed_mate)}
      </p>
      <p className="muted mb-4">
        Tek hamlelik mat tehdidini önleme · {fraction(p.critical.mate_defense)}
      </p>
      <p className="muted">
        Motifler motorun önerdiği yanıtta aranır. Her oran en az bir kez bu
        motif görülen oyunları sayar.
      </p>
      <div className="grid sm:grid-cols-2 gap-x-8 mb-6">
        {Object.entries(p.critical.motifs).map(([key, r]) => (
          <div className="row" key={key}>
            {motifs[key]}
            <span className="text-right">{fraction(r)}</span>
          </div>
        ))}
      </div>
      {m ? (
        <div className="grid gap-6 md:grid-cols-[minmax(0,360px)_1fr]">
          <div>
            <Board
              fen={after ? m.after : m.fen}
              flip={m.color === "black"}
              highlight={after ? m.uci : (m.best_uci ?? "")}
            />
            <Button
              variant="outline"
              className="w-full mt-2 print:hidden"
              onClick={() => toggle(!after)}
            >
              {after ? "Önceki konumu göster" : "Oynanan hamleyi göster"}
            </Button>
          </div>
          <div className="space-y-3">
            <select
              className="w-full bg-muted p-3 rounded-md print:hidden"
              aria-label="Taktik motif"
              value={tag}
              onChange={(e) => {
                select(e.target.value);
                set(0);
                toggle(false);
              }}
            >
              <option value="">Tüm hatalar</option>
              {Object.keys(p.critical.motifs).map((k) => (
                <option key={k} value={k}>
                  {motifs[k]}
                </option>
              ))}
            </select>
            <p className="muted">
              {m.date} · {m.color === "white" ? "Beyaz" : "Siyah"} · {m.games}/
              {m.visits} oyunda bu konumda hata · {confidence[m.confidence]}
            </p>
            <h4 className="text-xl font-semibold">
              {m.number}
              {m.color === "black" ? "..." : "."} {m.san} ·{" "}
              {m.tags.map((k) => motifs[k]).join(" · ") || "Konum kaybı"}
            </h4>
            <p className="text-primary">Motorun tercihi {m.best ?? "—"}</p>
            <p>
              Şans {percent(m.chance_before)} → {percent(m.chance_after)} ·{" "}
              {number(m.loss)} puan düşüş
            </p>
            <p className="muted">
              Oyundaki yanıt {m.played ?? "—"} · Motorun devamı {m.line || "—"}
            </p>
            {m.url && (
              <a
                className="inline-block underline"
                href={m.url}
                target="_blank"
                rel="noreferrer"
              >
                Oyunu aç
              </a>
            )}
            <div className="flex flex-wrap items-center gap-3 print:hidden">
              <Button
                variant="outline"
                disabled={i === 0}
                onClick={() => {
                  set(i - 1);
                  toggle(false);
                }}
              >
                Önceki
              </Button>
              <span aria-live="polite">
                {i + 1} / {matches.length}
              </span>
              <Button
                variant="outline"
                disabled={i + 1 >= matches.length}
                onClick={() => {
                  set(i + 1);
                  toggle(false);
                }}
              >
                Sonraki
              </Button>
            </div>
          </div>
        </div>
      ) : (
        <p>Gösterilecek kritik konum yok.</p>
      )}
    </section>
  );
}
