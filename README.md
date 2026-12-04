# Ankara Göletleri Su Numunesi Rota Optimizasyonu (ACO)

**Senaryo 5:** Çevre Bakanlığı ekiplerinin Ankara'daki 10 farklı göletten en kısa sürede su numunesi toplayabilmesi için **Karınca Kolonisi Algoritması (Ant Colony Optimization - ACO)** ve **Google Maps API / Karayolu Mesafe Matrisi** kullanılarak geliştirilmiş Gezgin Satıcı Problemi (TSP) rota optimizasyonu sistemi.

## Öğrenci Bilgileri
* **Ad Soyad:** Yunus Emre Çakmak
* **Öğrenci No:** 2312721055

## Proje Mimarisi
* `main.py`: Streamlit tabanlı etkileşimli web arayüzü ve parametre kontrol paneli
* `config.py`: Varsayılan ACO algoritma parametreleri
* `data/coordinates.py`: Ankara'daki 10 göletin konum sorguları ve koordinat verileri
* `core/matrix_utils.py`: Google Maps Geocoding API ve karayolu sürüş mesafesi matrisi hesaplama modülü
* `core/ant_algorithm.py`: Karınca Kolonisi Optimizasyonu (ACO) çekirdek algoritması
* `visual/plotting.py`: Folium interaktif rota haritası ve Matplotlib yakınsama grafiği modülü

## Kurulum ve Çalıştırma
1. Gerekli Python kütüphanelerini yükleyin:
   ```bash
   pip install -r requirements.txt