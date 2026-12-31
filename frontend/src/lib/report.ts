export type Scores = Record<string, number>;
type Match = {
  name: string;
  title: string;
  description: string;
  similarity_pct: number;
  gm_scores: Scores;
};
export type Opening = { name: string; count: number };
export type Report = {
  target_username: string;
  profile: {
    summary: {
      total_games: number;
      win_rate_pct: number;
      avg_accuracy_pct: number;
      acpl: number;
      blunders_per_game: number;
    };
    scores: Scores;
    tactical_weaknesses?: {
      fork_blunders: number;
      pin_blunders: number;
      capture_blunders: number;
      discovered_blunders: number;
      queen_trades_accepted: number;
    };
    blunder_timing: {
      peak_phase: string;
      peak_description: string;
      opening_pct: number;
      midgame_pct: number;
      late_pct: number;
      opening_blunders: number;
      midgame_blunders: number;
      late_blunders: number;
    };
    repertoire: {
      white_top: Opening[];
      black_top: Opening[];
      weakest_openings: {
        eco: string;
        name: string;
        win_rate_pct: number;
        acpl: number;
      }[];
    };
  };
  gm_similarity: {
    archetype: { badge: string; tagline: string };
    primary_match: Match;
    top_matches: Match[];
  };
  counter_strategy: {
    summary_statement: string;
    exploitation_steps: string[];
    dos: string[];
    donts: string[];
  };
};

export const number = new Intl.NumberFormat("tr-TR", {
  maximumFractionDigits: 2,
}).format;

export function openingName(name: string) {
  return !name || name === "Unknown" ? "Adı belirtilmemiş" : name;
}

export function plain(text: string) {
  return text.replace(/^[\p{Extended_Pictographic}\uFE0F\s]+/u, "");
}
