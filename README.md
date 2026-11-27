# AI Data Quality Platform — Veri Kalitesi ve Paralel Kayıt Analiz Sistemi

Kamuda Dijital Dönüşüm ve Yapay Zekâ Hackathonu (2025) kapsamında **dATABeys** ekibiyle birlikte geliştirilmiş veri kalitesi analizi, paralel benzer kayıt tarama ve hassas veri maskeleme platformudur.

## Öne Çıkan Özellikler
- **Otomatik Kalite Puanlama (FastAPI / Pandas):** Birden fazla CSV dosyasını birleştirerek eksik veri, tekillik ve tekrar oranlarına göre kalite puanı hesaplar.
- **Paralel Kayıt Eşleştirme:** Büyük veri setlerinde benzer kayıtları hızlı taramak için RapidFuzz ve Python multiprocessing tabanlı paralel analiz yapısı.
- **Yerel LLM ve Veri Güvenliği:** Yerel Llama 3 (Ollama) entegrasyonu ile otomatik raporlama ve soru-cevap modülü; TC kimlik, IBAN, telefon ve kart verileri için Regex tabanlı maskeleme ve saatlik istek sınırlama.
- **Web Arayüzü (React / Vite):** Dosya yükleme, analiz sonuçlarını inceleme ve temizlenmiş veriyi dışa aktarma akışı.

## Kullanılan Teknolojiler
Python, FastAPI, Pandas, Multiprocessing, RapidFuzz, Ollama, Llama 3, React, Vite
