"use client";

import { useState } from "react";
import { Undo2, RotateCcw } from "lucide-react";
import { Button } from "./ui/button";
import { number, fraction, type Report, type Edge } from "@/lib/report";

const start = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR";
const pieces = "kqrbnp";
export function Board({
  fen,
  flip,
  highlight = "",
  moves = [],
  choose,
}: {
  fen: string;
  flip: boolean;
  highlight?: string;
  moves?: Edge[];
  choose?: (move: Edge) => void;
}) {
  const [selected, set] = useState("");
  const [options, promote] = useState<Edge[]>([]);
  const squares = fen
    .split(" ")[0]
    .replaceAll("/", "")
    .replace(/\d/g, (n) => " ".repeat(+n))
    .split("");
  if (flip) squares.reverse();
  return (
    <div className="w-full max-w-96 mx-auto [container-type:inline-size] board">
      <div
        className="grid grid-cols-8 overflow-hidden rounded-md aspect-square"
        role="group"
        aria-label="Satranç tahtası"
      >
        {squares.map((v, i) => {
          const index = flip ? 63 - i : i,
            x = index % 8,
            y = Math.floor(index / 8);
          const sq = "abcdefgh"[x] + (8 - y),
            k = pieces.indexOf(v.toLowerCase());
          const sources = moves.filter((m) => m.uci.startsWith(sq));
          const targets = selected
            ? moves.filter((m) => m.uci.startsWith(selected + sq))
            : [];
          const active = targets.length > 0 || sources.length > 0;
          const white = v === v.toUpperCase();
          const name =
            k < 0
              ? ""
              : (white ? "beyaz " : "siyah ") +
                ["şah", "vezir", "kale", "fil", "at", "piyon"][k];
          const content = (
            <>
              {k >= 0 && (
                <span
                  data-side={white ? "white" : "black"}
                  style={{
                    fontFamily: '"Segoe UI Symbol","DejaVu Sans",serif',
                    color: white ? "#fff5df" : "#211c17",
                    WebkitTextStroke: white ? "1px #211c17" : "0",
                  }}
                >
                  {String.fromCodePoint(9818 + k)}
                </span>
              )}
              {targets.length > 0 && (
                <span className="absolute size-1/3 rounded-full bg-[#226545] border border-white" />
              )}
              {i % 8 === 0 && (
                <span className="absolute top-0 left-0.5 text-[10px] text-black">
                  {8 - y}
                </span>
              )}
              {i >= 56 && (
                <span className="absolute bottom-0 right-0.5 text-[10px] text-black">
                  {"abcdefgh"[x]}
                </span>
              )}
            </>
          );
          const style =
            "relative grid place-items-center leading-none text-[9.5cqw] aspect-square " +
            (selected === sq
              ? "bg-[#ddb14d]"
              : highlight.includes(sq)
                ? "bg-[#e6bf69]"
                : (x + y) % 2
                  ? "bg-[#a17b57]"
                  : "bg-[#ead6b6]");
          if (!active)
            return (
              <span className={style} key={sq} aria-label={sq + " " + name}>
                {content}
              </span>
            );
          return (
            <button
              key={sq}
              type="button"
              className={
                style + " focus-visible:-outline-offset-4 hover:brightness-110"
              }
              aria-label={
                sq +
                " " +
                name +
                " " +
                [...sources, ...targets].map((m) => m.san).join(", ")
              }
              onClick={() => {
                if (targets.length === 1) choose?.(targets[0]);
                else if (targets.length) promote(targets);
                else {
                  set(selected === sq ? "" : sq);
                  promote([]);
                }
              }}
            >
              {content}
            </button>
          );
        })}
      </div>
      {options.map((m) => (
        <Button key={m.uci} onClick={() => choose?.(m)}>
          {m.san}
        </Button>
      ))}
    </div>
  );
}

export function OpeningExplorer({
  profile: p,
}: {
  profile: Report["profile"];
}) {
  const [side, setSide] = useState<"white" | "black">(
    p.tree.white.root ? "white" : "black",
  );
  const [path, setPath] = useState<Edge[]>([]);
  const last = path.at(-1);
  const moves = p.tree[side][last ? (last.next ?? "") : "root"] ?? [];
  const own = (side === "white") === (path.length % 2 === 0);
  function choose(m: Edge) {
    setPath([...path, m]);
  }
  return (
    <section className="section col-span-full print:hidden mb-8">
      <h3>Açılış ağacı</h3>
      <p className="muted mb-4">
        {p.summary.archive_count} oyun · İlk 12 hamle · Konum başına etkin
        tercih sayısı {number(p.diversity)}
      </p>
      <p className="muted mb-4">
        Eski oyunlardan ilk hamle tahmini · En yeni %20’de isabet ·{" "}
        {fraction(p.holdout)}
      </p>
      <div className="flex gap-2 flex-wrap mb-4">
        {(["white", "black"] as const).map((c) => (
          <Button
            key={c}
            variant={side === c ? "default" : "outline"}
            aria-pressed={side === c}
            onClick={() => {
              setSide(c);
              setPath([]);
            }}
          >
            Rakip {c === "white" ? "beyaz" : "siyah"}
          </Button>
        ))}
      </div>
      <div className="grid gap-6 md:grid-cols-[minmax(0,380px)_1fr]">
        <Board
          key={side + path.length}
          fen={last?.fen ?? start}
          flip={side === "white"}
          moves={moves}
          choose={choose}
          highlight={last?.uci}
        />
        <div className="min-w-0">
          <div className="flex items-center gap-3">
            <Button
              variant="outline"
              aria-label="Bir hamle geri"
              disabled={!last}
              onClick={() => setPath(path.slice(0, -1))}
            >
              <Undo2 />
            </Button>
            <Button
              variant="outline"
              aria-label="Başlangıca dön"
              disabled={!last}
              onClick={() => setPath([])}
            >
              <RotateCcw />
            </Button>
            <p className="text-sm" aria-live="polite">
              {path
                .map((m, i) => (i % 2 ? "" : i / 2 + 1 + ". ") + m.san)
                .join(" ") || "Başlangıç"}
            </p>
          </div>
          <p className="text-primary mt-4 font-semibold">{last?.name}</p>
          <p className="muted my-2">
            {own
              ? "Rakibin bu konumdaki tercihleri"
              : "Rakibin karşılaştığı hamleler"}{" "}
            · Tahtadan veya listeden hamle seç.
          </p>
          <div className="max-h-64 overflow-y-auto">
            {!moves.length && <p>Bu konumda kayıtlı devam yok.</p>}
            {moves.map((m) => (
              <div key={m.uci} className="row">
                <button
                  className="flex flex-1 gap-4 items-center text-left min-h-11 hover:text-primary focus-visible:-outline-offset-2"
                  onClick={() => choose(m)}
                >
                  <strong className="text-lg">{m.san}</strong>
                  <span>
                    {fraction(m.sample)}
                    <small className="block text-muted-foreground">
                      {m.last} · {m.wins} galibiyet
                    </small>
                  </span>
                </button>
                {m.url && (
                  <a
                    className="underline"
                    href={m.url}
                    target="_blank"
                    rel="noreferrer"
                  >
                    Oyun
                  </a>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
