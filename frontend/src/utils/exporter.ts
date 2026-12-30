import { label,type Rates,motifs,behaviors, fraction, number, percent, type Report } from "@/lib/report";

export function markdown(data:Report) {
  const {summary:s, repertoire, blunder_timing:t, behavior}=data.profile;
  const rows=(rates:Rates)=>Object.entries(rates).map(([k,r])=>"- "+label(k)+" · "+fraction(r));
  const strategy=data.counter_strategy;
  return [
    "# Chess Scout · "+data.target_username,
    "",s.total_games+" oyun · Kazanma "+percent(s.win_rate_pct)+" · Doğruluk "+percent(s.avg_accuracy_pct)+" · ACPL "+number(s.acpl),
    "", "Değerlendirilen hamle "+s.measured+"/"+s.moves+" · ACPL için "+s.cp_moves+" · Mat içeren "+s.mate_moves,
    "","## Deneysel stil puanları",
    ...(data.gm_similarity?.top_matches.map(m=>"- "+m.name+" · "+number(m.similarity_pct)+"/100 · "+m.title)??["Örneklem yetersiz."]),
    "", "## Hata zamanlaması",t.peak_phase,t.peak_description,
    ...(["opening","midgame","late"] as const).map((key,i)=>"- "+["1–15","16–30","31+"][i]+" · "+fraction(t[`${key}_sample`])),
    "", "## Davranış göstergeleri",
    ...Object.entries(behaviors).map(([key,label])=>"- "+label+" · "+fraction(behavior[key])),
    "", "## Açılışlar",
    ...repertoire.weakest_openings.map(o=>"- "+(o.color==="white"?"Beyaz":"Siyah")+" · "+(o.eco??"")+" "+o.name+" · "+o.games_played+" oyun · ACPL "+number(o.acpl)),
    "", "## Kritik konumlar",
    ...data.profile.critical.examples.map(e=>"- "+[e.date,e.number+". "+e.san,e.tags.map(k=>motifs[k]).join(", "),"Öneri "+(e.best??"—"),"Oynanan yanıt "+(e.played??"—"),"Devam "+e.line, e.url,e.fen].filter(Boolean).join(" · ")),
    "", "## Avantaj ve kurtarma",
    ...Object.entries(data.profile.outcomes).flatMap(([key,r])=>["### "+label(key),...rows(r)]),
    "", "## Zaman bütçesi",
    ...Object.entries(data.profile.time).flatMap(([key,r])=>["### "+label(key),...rows(r.rates),...Object.entries(r.seconds).map(([k,v])=>"- "+label(k)+" · "+number(v.value)+" sn ("+v.n+")")]),
    "", "## Oyun tarzı",...rows(data.profile.style),
    "", "## Oyun sonları",
    ...Object.entries(data.profile.endgames).flatMap(([key,v])=>["### "+label(key)+" · "+v.games+" oyun · "+percent(v.accuracy),...rows({win:v.win,conversion:v.conversion,comeback:v.comeback})]),
    "", "## Karşı strateji", strategy.summary_statement,"",
    ...strategy.plans.map(p=>"- "+label(p.side)+" · "+p.text+" "+(p.url??"")),
    ...strategy.exploitation_steps.map(x=>"- "+x),
    ...strategy.dos.map(x=>"- Yap · "+x), ...strategy.donts.map(x=>"- Kaçın · "+x),
  ].join("\n");
}

export function exportMarkdownReport(data:Report) {
  const url=URL.createObjectURL(new Blob([markdown(data)], {type:"text/markdown;charset=utf-8;"}));
  const link=document.createElement("a");
  link.href=url;
  link.download=data.target_username+"_Chess_Scout_Report.md";
  link.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}

export function printPDFReport() { window.print(); }
