# ♟️ Chess-Scout: Player Intelligence & Exploitation Platform

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=flat&logo=react&logoColor=black)](https://react.dev)
[![Next.js](https://img.shields.io/badge/Next.js-16-000000)](https://nextjs.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Chess-Scout**, satranç oyuncularının psikolojik davranma kalıplarını, zamana karşı direncini, açılış zayıflıklarını ve efsanevi Büyükustalarla (GM) olan stil benzerliğini analiz eden; rakibi oyundan düşürmek için adım adım **Karşı Strateji Rehberi (Exploitation Blueprint)** üreten yapay zeka destekli bir oyuncu istihbarat platformudur.

---

## 🔥 Temel Özellikler

- **🔍 Çoklu Platform Desteği:** Lichess ve Chess.com hesaplarından otomatik PGN çekimi. İsteğe bağlı Lichess Personal Access Token desteği ile IP sınırlamalarına takılmadan sınırsız sorgulama.
- **🤖 Stockfish 16.1 Analiz Motoru:** Hamle hamle Centipawn Loss (ACPL), CAPS 2.0 doğruluk hesaplaması ve akıllı 1-ply heuristic motor yedeklemesi.
- **🏆 Efsanevi GM Stil Benzerliği:** 8 boyutlu Öklid özelliği vektörü üzerinden oyuncunun stilini 8 efsane Büyükusta (*Magnus Carlsen, Garry Kasparov, Mikhail Tal, Anatoly Karpov, Bobby Fischer, Tigran Petrosian, Hikaru Nakamura, Paul Morphy*) ile kıyaslama ve **Oyuncu Kimliği (Archetype)** rozeti atama.
- **🎭 Psikolojik & Manipülasyon Göstergeleri:**
  - **Greed (Açgözlülük) Index:** Zehirli piyon veya sahte feda tuzaklarına düşme meyli.
  - **Cascade Blunder Risk:** İlk hatadan sonraki 3 hamlede ikinci dev hatayı yapma riski.
  - **Post-Loss Tilt & Post-Win Özgüven:** Mağlubiyet ve galibiyet sonrası risk alma katsayıları.
- **♟️ Açılış Repertuarı & Zayıflık Haritası:** Beyaz ve Siyah taşlarla en çok oynanan ECO açılışları ve oyuncunun en çok zorlandığı 3 zayıf açılış kartı.
- **⏱️ Hata Zamanlama Dağılımı:** Dev hataların (Blunder) hamle aralıklarına göre analizi (*Açılış: Hamle 1-15, Orta Oyun: 16-30, Oyun Sonu: 31+*) ve kırılma noktası tespiti.
- **🎯 Exploitation Blueprint:** Rakibin zayıflıklarını lehine çevirmek için adım adım **Yapılacaklar (DOs)** ve **Kaçınılacaklar (DON'Ts)** strateji kartları.
- **📄 Rapor Dışa Aktarma:** Scouting analiz sonuçlarını tek tıkla **PDF** veya **Markdown** belgesi olarak indirme.
- **🎨 Oyuncu raporu** — Koyu temada metrik şeridi, sekmeli analiz ve erişilebilir radar tablosu.

---

## 🛠️ Mimari & Teknoloji Yığını

### Backend
- **Core:** Python 3.11+, FastAPI, Uvicorn
- **Chess Engine:** `python-chess`, Stockfish 16.1 AVX2
- **Analytics Engine:** Custom Feature Extractor, CAPS 2.0 Accuracy Formula, Weighted Euclidean GM Distance

### Frontend
- **Framework:** Next.js 16 App Router, React 19, TypeScript
- **Styling:** Tailwind CSS 4, shadcn/ui, Motion ([tasarım sistemi](frontend/DESIGN.md))
- **Charts:** Recharts (Radar / Spider Chart)
- **Export Utility:** Client-side Markdown & PDF Print Exporter

---

## 🚀 Yerel Kurulum & Çalıştırma Rehberi

Projeyi kendi bilgisayarınızda çalıştırmak için aşağıdaki adımları takip edebilirsiniz:

### 1. Depoyu Klonlayın
```bash
git clone https://github.com/mertsparlak/Chess-Scout.git
cd Chess-Scout
```

---

### 2. Backend (FastAPI) Çalıştırma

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

### 3. Frontend (Next.js) Çalıştırma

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
