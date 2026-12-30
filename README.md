# ♟️ Chess-Scout: Player Intelligence & Exploitation Platform

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=flat&logo=react&logoColor=black)](https://react.dev)
[![Next.js](https://img.shields.io/badge/Next.js-16-000000)](https://nextjs.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Chess Scout** rakibin oynadığı konumları, verdiği yanıtları ve motorun gördüğü fırsatları sorgulayan bir maç hazırlık aracıdır. Lichess ve Chess.com arşivlerini veya PGN metnini kullanır. Arayüzdeki [tasarım sistemi](frontend/DESIGN.md) ve API şeması aynı yerel projede bulunur.

## Raporu okuma

- **Açılışlar** bölümünde rakibin rengini seçin. Taşın bulunduğu kareye, ardından hedef kareye basın veya listedeki hamleyi seçin. İlk 12 tam hamledeki mevcut devamlar, sıklıkları ve örnek oyunlar gösterilir. Aynı konum bir oyunda ilk karşılaşıldığında sayılır. Rok hakları, sıra ve geçerli geçerken alma hakkı korunur.
- **Konumlar** bölümünde oynanan hamle, motorun alternatifi, oyundaki yanıt ve motorun devamı ayrı gösterilir. Motifler motorun ilk yanıtındaki geometrik adaylardır. Açmaz ve çatal aynı anda görülebilir. Mat önceliklidir. Savunma fırsatında, şah çekilmemişken sıra geçirilse rakibin tek hamlede matı olup olmayacağı kontrol edilir.
- **Genel bakış** bölümünde oyun tarzını, avantajı sonuca çevirme ve geriden kurtarma oranlarını, oyun sonlarını inceleyebilirsiniz. Analiz edilen oyuncunun rengi, tempo ve puan farkına göre sonuçları süzebilirsiniz. Yakın puan aralığı ±100'dür.
- **Zamanlama** her hamle aralığındaki büyük hataları o aralıktaki ölçülmüş hamlelere böler. Az süre eşiği hamle başında ilk sürenin %10'u ile iki artışın büyüğüdür. Kritik karar, önceki hamlede en az 8 puanlık şans değişimi veya oyuncunun en az 8 puanlık kaybıdır. Sonuç sonrası ölçümler yalnızca aynı tempoda, tahmini veya kayıtlı bitişten itibaren 30 dakika içinde başlayan ardışık karşılaşmaları içerir.
- **Strateji** tekrarlanan hamleleri ve ölçülmüş sonuçları hazırlık önerilerine dönüştürür. Düşük örneklemli bulguları örnek oyunla doğrulayın. Duygu veya niyet tahmini yapılmaz.

## Kapsam ve yöntem

`POST /api/analyze/user` için `max_games` varsayılan 20, aralık 1–100. Açılış havuzu için `opening_games` varsayılan 100, aralık 1–200. İki sayının büyüğü kadar kayıt istenir. `POST /api/analyze/pgn` tüm geçerli oyunları açılış ağacında, varsayılan 30 tanesini motorda kullanır. PGN için `target_username` verilmezse ilk geçerli oyunun beyazı seçilir. Tarihi bilinen arşivler en yeniden başlanarak incelenir. Geçersiz, mükerrer, bitmemiş, farklı varyantlı veya başka oyuncuya ait oyunlar dışarıda tutulur. Çok uzun oyunlarda işlem süresi artar.

- Stockfish derinlik 12 ile başlangıç konumundan son hamleye kadar çalışır. Motor yoksa varsa PGN değerlendirmeleri kullanılır. Veri eksikse ölçülemeyen hamlelerin hata ve doğruluk hesaplarına etkisi olmaz. ACPL sadece iki sayısal değerlendirme arasındaki kayıpların ortalamasıdır. Mat ayrı tutulur.
- [Lichess doğruluk yöntemi](https://lichess.org/page/accuracy) ve [açık hesaplama referansı](https://github.com/lichess-org/lila/blob/master/modules/analyse/src/main/AccuracyPercent.scala) temel alındı. ±1000 cp sınırı, mat için %0/100, oynaklık ağırlıklı ve harmonik ortalama, ardından oyun başına eşit ağırlık kullanılır. Motor ayarları ve örneklem nedeniyle platform puanlarıyla birebir eşleşme beklenmez. Şans düşüşü için sırasıyla 4, 8 ve 15 yüzde puanı Chess Scout'un isabetsizlik, hata ve büyük hata eşikleridir.
- Güven etiketi sadece örneklem büyüklüğünü belirtir. 10 gözlem ve 5 oyundan itibaren orta, 40 gözlem ve 20 oyundan itibaren yüksek, daha azında düşük. Sıfır gözlemde oran gösterilmez. Bir hata sonrası üç tam oyuncu hamlesi izlenir. Pencereler çakışmaz. Sonuç ve saat kırılımlarında az veriyle kesin yargı kurulmamalıdır.
- Avantaj ve dezavantaj için arka arkaya iki kararda en az iki piyonluk fark aranır. Oyun sonu sınıflandırması şahlar ve piyonlar dışında en çok dört taş kaldığında başlar. Aynı oyun birden fazla türe girebilir. Oyun sonu oranları bu konumlara girilen oyunların nihai sonuçlarıdır.
- Oyun tarzı göstergeleri olay sıklıklarıdır. Şah çevresindeki sekiz kareye veya şaha saldırı, savunmasız hedefin giderilmesi, ileri çıkan kanat piyonu, geri alınabilir vezir değişim fırsatı ve 35 veya daha fazla yanıt bırakma gibi ölçümler kullanılır. Üstünken taş değişimi oranında eşdeğer taşların yasal olarak geri alınabildiği fırsatlar ve gerçekleşen geri alışlar sayılır. Piyonlar bu ölçümün dışındadır. Feda ve savunma göstergeleri yaklaşık ölçümlerdir.
- Açılış çeşitliliği en az üç kez görülen karar konumlarında örnek sayısıyla ağırlıklandırılan entropinin ikinin kuvveti olarak ifadesidir. Açılış çıkışı son tanınan konumun iki yanındaki en fazla beşer kararı karşılaştırır. Her iki yanda en az üç karar gerekir. En eski %80'de en az beş kez görülen ilk karar konumunda tek başına en sık oynanan hamle kalan %20 üzerinde sınanır.

## Referans verileri

[lichess-org/chess-openings](https://github.com/lichess-org/chess-openings) CC0 açılış kümesindeki A–E tabloları yasal konum anahtarlarına dönüştürüldü. `backend/app/analytics/openings.tsv` 3.865 farklı konum içerir.

[Dragjon/chessdatabase](https://github.com/Dragjon/chessdatabase/tree/389bada908a5d33d1f5917bc9ecad60555af0006/chess-games) arşivinden sekiz oyuncunun her biri için 60 beyaz, 60 siyah oyun örneklendi. Depoda yalnızca toplu ölçümler bulunur. `backend` dizininden `python build_references.py PGN_DIZINI` ile soyadıyla adlandırılmış sekiz PGN dosyasından yeniden hesaplanabilir. Sabit örnekleme tohumu 42'dir. En az beş oyunda ölçülebilen en az beş ortak eksen gerekir. Eksenler referansların standart sapmasıyla ölçeklenir (en az 2 puan). Puan, 100'ün bir artı ortalama karekök uzaklığına bölümüdür. Güç derecesi veya olasılık anlamına gelmez. Dönem, süre ve oyun seçimi sonucu etkileyebilir.

## Yerel kurulum

Python 3.11+ ve Node.js 20.9+ gerekir. Stockfish'i sistem yoluna `stockfish` adıyla veya Windows'ta `backend/bin/stockfish.exe` konumuna kurun. `/api/health` çalışan motoru bildirir. İsteğe bağlı Lichess anahtarını paylaşmayın. Platform sorgu sınırları geçerlidir.

### 1. Backend (FastAPI) Çalıştırma

#### Gerekli Paketleri Yükleyin:
```bash
cd backend
python -m venv venv
# Windows için sanal ortamı aktifleştirin:
venv\Scripts\activate
# Bağımlılıkları yükleyin:
pip install -r requirements.txt
```

#### Backend Sunucusunu Başlatın:
```bash
python -m uvicorn app.main:app --reload --port 8000
```
> Sunucu başarıyla başladığında `http://localhost:8000/docs` adresinden API dokümantasyonuna erişebilirsiniz.

---

### 2. Frontend (Next.js) Çalıştırma

Node.js 20.9 veya üzeri ile yeni bir terminalde çalıştırın.

```bash
cd frontend
npm ci
npm run dev
```
Arayüz [localhost:3000](http://localhost:3000) adresinde açılır. Next.js `/api` isteklerini `http://127.0.0.1:8000` adresine iletir. Farklı bir sunucu kullanıyorsanız `frontend/.env.local` içinde `SCOUT_API_TARGET` değerini başlatmadan veya derlemeden önce ayarlayın.

Tip kontrolü için `npm run typecheck`, üretim derlemesi için `npm run build`, derlenen sürümü çalıştırmak için `npm start` kullanın.

---

## 🧪 Birim Testleri Çalıştırma

Backend analiz motorunun ve GM benzerlik algoritmasının birim testlerini çalıştırmak için:

```bash
python -m pytest backend/tests
```

---

## 📜 Lisans

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır.
