import os
import sys
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

st.set_page_config(
    page_title="Türkçe NLP Analiz",
    page_icon="AI",
    layout="centered",
)

def analyze_locally(value: str) -> dict:
    from backend.model.analyzer import TextAnalyzer

    return TextAnalyzer().analyze(value).as_dict()


def analyze_via_api(value: str) -> dict:
    if not api_url:
        raise ConnectionError("API_URL yapılandırılmadı.")
    response = requests.post(
        f"{api_url.rstrip('/')}/analyze",
        json={"text": value},
        timeout=15,
    )
    response.raise_for_status()
    return response.json()


def render_analysis() -> None:
    st.title("Türkçe NLP Metin Analizi")
    st.write("Metnin duygusal tonunu hızlıca sınıflandırın.")

    text = st.text_area(
        "Analiz edilecek metin",
        height=180,
        max_chars=5000,
        placeholder="Örneğin: Bugün harika bir başarı elde ettik!",
    )

    if st.button("Analiz Et", type="primary", use_container_width=True):
        if not text.strip():
            st.warning("Lütfen analiz edilecek metni girin.")
        else:
            try:
                result = analyze_via_api(text) if api_url else analyze_locally(text)
                label = result["label"]
                score = float(result["score"])

                color = "#16A34A" if label == "Olumlu" else "#DC2626" if label == "Olumsuz" else "#64748B"
                st.markdown(
                    f"### Sonuç: <span style='color:{color}'>{label}</span>",
                    unsafe_allow_html=True,
                )
                st.progress(min(max(score, 0.0), 1.0))
                st.caption(f"Güven: %{score * 100:.1f}")

                col1, col2 = st.columns(2)
                col1.metric("Kelime sayısı", result["word_count"])
                col2.metric("Cümle sayısı", result["sentence_count"])
            except requests.RequestException as exc:
                st.error("Backend hizmetine erişilemedi. Lokal analiz kullanılıyor.")
                result = analyze_locally(text)
                st.success(f"Sonuç: {result['label']} (Güven: %{float(result['score']) * 100:.1f})")
            except Exception as exc:
                st.error(f"Analiz sırasında beklenmeyen bir hata oluştu: {exc}")


def render_about() -> None:
    st.title("Proje Hakkında")
    st.write(
        "Bu uygulama metinleri olumlu, olumsuz veya nötr olarak sınıflandırır. "
        "FastAPI backend yapılandırılmışsa analiz istekleri API üzerinden, "
        "değilse yerel analiz motoruyla gerçekleştirilir."
    )


try:
    api_url = st.secrets.get("API_URL", os.getenv("API_URL", ""))
except Exception:
    api_url = os.getenv("API_URL", "")


page = st.navigation(
    [
        st.Page(render_analysis, title="Metin Analizi", default=True),
        st.Page(render_about, title="Hakkında"),
    ],
    position="top",
)
page.run()

