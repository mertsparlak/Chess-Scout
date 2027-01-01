export type Scores = Record<string, number | null>;
export type Confidence = "none" | "low" | "medium" | "high";
export const confidence = {
  none: "Veri yok",
  low: "Düşük",
  medium: "Orta",
  high: "Yüksek",
};
export type Rate = {
  games: number;
  confidence: Confidence;
  hits: number;
  total: number;
  pct: number | null;
};
type Match = {
  name: string;
  title: string;
  description: string;
  similarity_pct: number;
  gm_scores: Scores;
};
export type Opening = { name: string; count: number; share: Rate };
export type Edge = {
  san: string;
  uci: string;
  fen: string;
  sample: Rate;
  next: string | null;
  url: string | null;
  name: string | null;
  last: string | null;
  wins: number;
};
export const motifs: Record<string, string> = {
  fork: "Çatal",
  pin: "Açmaz",
  skewer: "Şiş",
  discovered: "Açarak saldırı",
  loose: "Savunmasız taş",
  overload: "Aşırı yüklü savunma",
  zwischenzug: "Ara hamle",
  mate_threat: "Zorunlu mat",
  mate_one: "Tek hamlede mat",
  h_file: "h2/h7 matı",
  back_rank: "Arka sıra matı",
  missed_mate: "Kaçırılan mat",
};
export type Example = {
  number: number;
  id: number;
  color: string;
  date: string | null;
  url: string | null;
  fen: string;
  after: string;
  san: string;
  uci: string;
  best: string | null;
  best_uci: string | null;
  reply: string | null;
  played: string | null;
  line: string;
  loss: number;
  chance_before: number;
  chance_after: number;
  tags: string[];
  games: number;
  visits: number;
  confidence: Confidence;
};
export const labels: Record<string, string> = {
  conversion: "Avantajdan galibiyet",
  throw: "Avantajdan mağlubiyet",
  comeback: "Geriden beraberlik veya galibiyet",
  equal: "Dengede galibiyet",
  missed: "Kazanç fırsatını kaçırma",
  low: "Az sürede büyük hata",
  normal: "Normal sürede büyük hata",
  lead: "Saatte önde",
  fast: "En çok 1 saniyede büyük hata",
  slow: "Uzun düşünme sonrası büyük hata",
  flag: "Süreden mağlubiyet",
  clock10: "10. hamlede kalan",
  clock20: "20. hamlede kalan",
  error_time: "Hatalı kararda harcanan",
  critical_time: "Kritik kararda harcanan",
  attack: "Şah çevresine saldırı",
  capture: "Taş alma",
  check: "Şah çekme",
  storm: "Şah kanadında piyon ilerletme",
  sacrifice: "Telafili feda adayı",
  simplify: "Üstünken taş değişimi",
  short: "Kısa rok",
  long: "Uzun rok",
  uncastled: "Roksuz oyun",
  development: "İlk 10 hamlede gelişim",
  queens: "Vezir değişimine girme",
  defense: "Savunmasız hedefleri giderme",
  complex: "Çok seçenekli konum bırakma",
  passed: "Geçer piyon oluşturma",
  rook: "Kale",
  pawn: "Piyon",
  minor: "Hafif taş",
  queen: "Vezir",
  mixed: "Karışık",
  win: "Galibiyet",
  all: "Tümü",
  bullet: "Bullet",
  blitz: "Blitz",
  rapid: "Rapid",
  classical: "Klasik",
  unknown: "Diğer",
  white: "Beyaz",
  black: "Siyah",
  higher: "Daha güçlü rakip",
  lower: "Daha düşük puanlı rakip",
  peer: "Yakın puan",
};
export function label(key: string) {
  return labels[key.split(":").at(-1)!] ?? key;
}
export type Rates = Record<string, Rate>;
export type Report = {
  target_username: string;
  profile: {
    book_exit: {
      before: number | null;
      after: number | null;
      drop: number | null;
      games: number;
      confidence: Confidence;
    };
    style: Rates;
    endgames: Record<
      string,
      {
        games: number;
        accuracy: number | null;
        win: Rate;
        conversion: Rate;
        comeback: Rate;
      }
    >;
    outcomes: Record<string, Rates>;
    time: Record<
      string,
      {
        low_acc: { value: number | null; n: number };
        normal_acc: { value: number | null; n: number };
        games: number;
        rates: Rates;
        seconds: Record<string, { value: number | null; n: number }>;
      }
    >;
    critical: {
      examples: Example[];
      motifs: Record<string, Rate>;
      missed_mate: Rate;
      mate_defense: Rate;
    };
    holdout: Rate;
    tree: Record<"white" | "black", Record<string, Edge[]>>;
    diversity: number | null;
    summary: {
      date_range: string[] | null;
      depth: number;
      archive_count: number;
      total_games: number;
      sample: Rate;
      accuracy_confidence: Confidence;
      win_rate_pct: number;
      avg_accuracy_pct: number | null;
      acpl: number | null;
      blunders_per_game: number | null;
      measured: number;
      moves: number;
      cp_moves: number;
      mate_moves: number;
      accuracy_games: number;
      skipped: Record<string, number>;
      sources: Record<string, number>;
    };
    behavior: Record<string, Rate>;
    scores: Scores;
    tactical_weaknesses?: {
      fork_blunders: number;
      pin_blunders: number;
      capture_blunders: number;
      discovered_blunders: number;
      queen_trades_accepted: number;
    };
    blunder_timing: {
      opening_sample: Rate;
      midgame_sample: Rate;
      late_sample: Rate;
      peak_phase: string;
      peak_description: string;
      opening_pct: number | null;
      opening_moves: number;
      midgame_pct: number | null;
      midgame_moves: number;
      late_pct: number | null;
      late_moves: number;
      opening_blunders: number;
      midgame_blunders: number;
      late_blunders: number;
    };
    repertoire: {
      white_top: Opening[];
      black_top: Opening[];
      weakest_openings: {
        eco: string | null;
        color: string;
        games_played: number;
        confidence: Confidence;
        name: string;
        win_rate_pct: number;
        acpl: number;
      }[];
    };
  };
  gm_similarity: null | {
    source: string;
    axes: string[];
    archetype: { badge: string; tagline: string };
    primary_match: Match;
    top_matches: Match[];
  };
  counter_strategy: {
    plans: {
      side: string;
      text: string;
      confidence: Confidence;
      url: string | null;
      fen?: string;
    }[];
    summary_statement: string;
    exploitation_steps: string[];
    dos: string[];
    donts: string[];
  };
};

const format = new Intl.NumberFormat("tr-TR", {
  maximumFractionDigits: 2,
}).format;

export const number = (v: number | null | undefined) =>
  v == null ? "—" : format(v);
export const percent = (v: number | null | undefined) =>
  v == null ? "—" : "%" + number(v);
export const fraction = (r: Rate) =>
  r.total
    ? `${r.hits}/${r.total} · ${percent(r.pct)} · ${r.games} oyun · ${confidence[r.confidence]}`
    : "Veri yok";
export const behaviors = {
  baseline: "Tüm hamlelerde büyük hata",
  captures: "Taş alırken büyük hata",
  cascade: "Hatadan sonraki 3 hamlede büyük hata",
  after_loss: "Yenilgi sonrası büyük hata",
  after_win: "Galibiyet sonrası büyük hata",
  low: "Az sürede büyük hata",
  normal: "Normal sürede büyük hata",
};

export function openingName(name: string) {
  return !name || name === "Unknown" ? "Adı belirtilmemiş" : name;
}

export function plain(text: string) {
  return text.replace(/^[\p{Extended_Pictographic}\uFE0F\s]+/u, "");
}
