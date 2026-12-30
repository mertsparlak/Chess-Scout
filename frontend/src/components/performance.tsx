import { useState } from "react";
import {
  percent,
  fraction,
  label,
  number,
  type Report,
  type Rates,
} from "@/lib/report";

export function RatesList({ rates }: { rates: Rates }) {
  return (
    <div>
      {Object.entries(rates).map(([key, r]) => (
        <div key={key} className="row flex-wrap">
          {label(key)}
          <span className="num text-right">{fraction(r)}</span>
        </div>
      ))}
    </div>
  );
}

export function Results({ profile: p }: { profile: Report["profile"] }) {
  const [scope, change] = useState("all");
  return (
    <section className="section">
      <h3>Avantaj ve kurtarma</h3>
      <select
        className="bg-muted rounded-md p-3 text-sm w-full mb-3 print:hidden"
        aria-label="Performans filtresi"
        value={scope}
        onChange={(e) => change(e.target.value)}
      >
        {Object.keys(p.outcomes).map((k) => (
          <option key={k} value={k}>
            {label(k)}
          </option>
        ))}
      </select>
      <p className="hidden print:block">{label(scope)}</p>
      <RatesList rates={p.outcomes[scope]} />
      <p className="muted mt-3">
        Avantaj veya dezavantaj için art arda iki kararda en az iki piyonluk
        üstünlük aranır. Denge 16. kararda, kısa oyunda son kararda %45–55
        şanstır. Fırsat kaybı, iki piyonluk avantajı tek kararda %55 şansın
        altına indirmektir.
      </p>
    </section>
  );
}

export function Clocks({ profile: p }: { profile: Report["profile"] }) {
  return (
    <section className="section col-span-full">
      <h3>Zaman bütçesi</h3>
      <p className="muted mb-4">
        Uzun düşünme eşiği başlangıç süresinin %5’i, iki artış veya 3 saniye
        arasından en yüksek değerdir. Süreler saniye cinsinden ortalamadır.
      </p>
      <div className="grid lg:grid-cols-2 gap-8">
        {Object.entries(p.time).map(([key, v]) => (
          <div key={key}>
            <h4 className="text-primary">
              {label(key)} · {v.games} oyun
            </h4>
            <p className="muted mt-2">
              Hamle doğruluğu · Normal sürede {percent(v.normal_acc.value)} (
              {v.normal_acc.n} hamle) · Az sürede {percent(v.low_acc.value)} (
              {v.low_acc.n} hamle)
            </p>
            <RatesList rates={v.rates} />
            {Object.entries(v.seconds).map(([k, r]) => (
              <div key={k} className="row">
                {label(k)}
                <span className="num">
                  {r.n
                    ? number(r.value) + " sn · " + r.n + " gözlem"
                    : "Veri yok"}
                </span>
              </div>
            ))}
          </div>
        ))}
      </div>
    </section>
  );
}
export function Style({ profile: p }: { profile: Report["profile"] }) {
  return (
    <>
      <section className="section">
        <h3>Oyun tarzı</h3>
        <RatesList rates={p.style} />
        <p className="muted mt-4">
          Feda adayında en az iki piyonluk kayıp hemen geri alınmaz. Kazanma
          şansı 4 puandan az düşer ve en az %45 kalır. Üstünken taş değişimi,
          eşdeğer taşları değişme fırsatlarında ölçülür. Piyonlar hariçtir.
          Çok seçenekli konumda rakibin en az 35 yasal hamlesi vardır.
        </p>
      </section>
      <section className="section">
        <h3>Oyun sonları</h3>
        <p className="muted">
          Şah ve piyonlar dışında en fazla dört taş kaldığında başlar. Bir oyun
          birden çok sınıfa girebilir.
        </p>
        {Object.entries(p.endgames).map(([key, v]) => (
          <div key={key} className="border-b py-4">
            <h4 className="font-semibold">
              {label(key)} · {v.games} oyun
            </h4>
            {v.games > 0 && (
              <>
                <p className="muted">
                  Doğruluk {v.accuracy == null ? "—" : "%" + number(v.accuracy)}
                </p>
                <RatesList
                  rates={{
                    win: v.win,
                    conversion: v.conversion,
                    comeback: v.comeback,
                  }}
                />
              </>
            )}
          </div>
        ))}
      </section>
    </>
  );
}
