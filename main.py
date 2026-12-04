import streamlit as st
import pandas as pd
from streamlit_folium import st_folium

import config
from data.coordinates import ANKARA_PONDS
from core.matrix_utils import get_locations_and_matrix
from core.ant_algorithm import AntColonyOptimizer
from visual.plotting import create_route_map, create_convergence_plot

# Sayfa yapılandırması
st.set_page_config(
    page_title="Ankara Göletleri Su Numunesi Rota Optimizasyonu (ACO)",
    page_icon="💧",
    layout="wide"
)

st.title("💧 Ankara Göletleri Su Numunesi Rota Optimizasyonu")
st.markdown(
    "**Senaryo 5:** Çevre Bakanlığı ekiplerinin Ankara'daki 10 farklı göletten en kısa sürede "
    "su numunesi toplayabilmesi için **Google Maps API** ve **Karınca Kolonisi Algoritması (ACO)** "
    "kullanılarak geliştirilmiş rota optimizasyon sistemi."
)

# --- SOL MENÜ (PARAMETRE AYARLARI) ---
st.sidebar.header("⚙️ ACO Algoritma Parametreleri")

num_ants = st.sidebar.slider("Karınca Sayısı", min_value=5, max_value=100, value=config.DEFAULT_NUM_ANTS, step=5)
num_iterations = st.sidebar.slider("İterasyon Sayısı", min_value=10, max_value=500, value=config.DEFAULT_NUM_ITERATIONS, step=10)
alpha = st.sidebar.slider("Alfa (α - Feromon Önemi)", min_value=0.1, max_value=5.0, value=config.DEFAULT_ALPHA, step=0.1)
beta = st.sidebar.slider("Beta (β - Mesafe Önemi)", min_value=0.1, max_value=5.0, value=config.DEFAULT_BETA, step=0.1)
evaporation = st.sidebar.slider("Buharlaşma Oranı (ρ)", min_value=0.1, max_value=0.9, value=config.DEFAULT_EVAPORATION, step=0.05)

st.sidebar.markdown("---")
start_pond_name = st.sidebar.selectbox(
    "Başlangıç ve Bitiş Göleti",
    options=[pond["name"] for pond in ANKARA_PONDS],
    index=0
)
start_index = [pond["name"] for pond in ANKARA_PONDS].index(start_pond_name)

force_refresh = st.sidebar.checkbox("Google Maps Verilerini Yeniden Çek (API)", value=False)
run_button = st.sidebar.button("🚀 En Kısa Rotayı Hesapla", type="primary", use_container_width=True)

# --- VERİ YÜKLEME ---
try:
    locations, distance_matrix = get_locations_and_matrix(ANKARA_PONDS, force_refresh=force_refresh)
except Exception as e:
    st.error(f"Google Maps API verisi alınırken hata oluştu: {e}")
    st.info("Lütfen .env dosyanızdaki GOOGLE_MAPS_API_KEY değerini ve Google Cloud API izinlerini kontrol edin.")
    st.stop()

# Üst kısımda gölet listesi ve koordinat tablosu
with st.expander("📍 Ankara'daki 10 Gölet ve Koordinat Bilgileri", expanded=False):
    df_locs = pd.DataFrame(locations)
    df_locs.index = range(1, len(df_locs) + 1)
    df_locs.columns = ["Gölet Adı", "Enlem (Lat)", "Boylam (Lng)"]
    st.dataframe(df_locs, use_container_width=True)

with st.expander("🛣️ Google Maps Karayolu Sürüş Mesafesi Matrisi (km)", expanded=False):
    pond_names = [loc["name"] for loc in locations]
    df_matrix = pd.DataFrame(distance_matrix, index=pond_names, columns=pond_names)
    st.dataframe(df_matrix.style.format("{:.1f}"), use_container_width=True)

# --- ALGORİTMAYI ÇALIŞTIRMA VE SONUÇLAR ---
if run_button or "aco_result" not in st.session_state:
    with st.spinner("Karınca kolonisi en kısa rotayı arıyor..."):
        aco = AntColonyOptimizer(
            distance_matrix=distance_matrix,
            num_ants=num_ants,
            num_iterations=num_iterations,
            alpha=alpha,
            beta=beta,
            evaporation_rate=evaporation,
            q=config.DEFAULT_Q
        )
        best_route, best_distance, convergence_history = aco.run(start_city=start_index)
        st.session_state["aco_result"] = (best_route, best_distance, convergence_history)

best_route, best_distance, convergence_history = st.session_state["aco_result"]

# Özet Metrikler
st.markdown("### 🏆 Optimizasyon Sonuçları")
col_m1, col_m2, col_m3 = st.columns(3)
col_m1.metric("Toplam Rota Mesafesi", f"{best_distance:.2f} km")
col_m2.metric("Ziyaret Edilen Gölet Sayısı", f"{len(locations)} Gölet")
col_m3.metric("Başlangıç / Bitiş Noktası", locations[start_index]["name"])

# Rota Sıralaması Metni
route_names = [locations[idx]["name"] for idx in best_route]
st.success("**En Kısa Numune Toplama Rotası:**\n\n" + " ➡️ ".join(route_names))

# Görselleştirme: Sol tarafta Harita, Sağ tarafta Yakınsama Grafiği
col1, col2 = st.columns([1.2, 1])

with col1:
    st.subheader("🗺️ Harita Üzerinde Rota Çizimi")
    route_map = create_route_map(locations, best_route)
    st_folium(route_map, width=650, height=450, returned_objects=[])

with col2:
    st.subheader("📈 İterasyonlara Göre Mesafe Değişimi")
    fig = create_convergence_plot(convergence_history)
    st.pyplot(fig)