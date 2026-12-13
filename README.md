# Türkçe NLP Metin Analizi

FastAPI backend ve Streamlit arayüzü ile çalışan, metin duygu analizi uygulaması.

## Özellikler

- Olumlu, olumsuz ve nötr sınıflandırma
- Kelime ve cümle sayımı
- Üst menüden Metin Analizi ve Hakkında sayfalarına geçiş
- Sarı vurgulu tema
- API_URL ile uzak FastAPI kullanımı
- API bulunmadığında otomatik lokal analiz
- İsteğe bağlı Hugging Face Transformers modeli desteği

## Kurulum

Python 3.10-3.13 önerilir.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
python -m pip install -r frontend\requirements.txt
```

Kopyala ve gerekli alanları doldur:

```powershell
Copy-Item .env.example .env
```

## Çalıştırma

Backend:

```powershell
uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
```

API dokümantasyonu: http://127.0.0.1:8000/docs

Frontend:

```powershell
streamlit run frontend/app.py
```

## İsteğe Bağlı Model

`.env` dosyasında Hugging Face model adı tanımlayın:

```env
MODEL_NAME=savasy/bert-base-turkish-sentiment-cased
API_URL=http://127.0.0.1:8000
```

MODEL_NAME tanımlanmazsa uygulama hafif, çevrimdışı bir sözlük tabanlı analiz kullanır.

## Test

```powershell
python -m pip install pytest httpx
python -m pytest tests -v
```

## Streamlit Community Cloud

Main file olarak `frontend/app.py` seçin. Python bağımlılıkları için depo kökünde tek bir `requirements.txt` gerekir; ayrı backend ve frontend paketleri geliştirme içindir.

Uzak FastAPI kullanıyorsanız Streamlit Secrets bölümünde:

```toml
API_URL = "https://your-backend.example.com"
```

