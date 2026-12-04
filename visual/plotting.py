import folium
import matplotlib.pyplot as plt

def create_route_map(locations, best_route):
    """
    Bulunan en kısa rotayı Folium kullanarak interaktif Ankara haritası üzerinde çizer.
    """
    # Haritayı başlangıç göletinin koordinatına ortala
    start_loc = locations[best_route[0]]
    route_map = folium.Map(location=[start_loc["lat"], start_loc["lng"]], zoom_start=10)

    # Rota üzerindeki her durağı haritaya pin olarak ekle
    route_coords = []
    for step, city_idx in enumerate(best_route[:-1]):  # Son eleman başlangıcın tekrarı olduğu için hariç
        loc = locations[city_idx]
        coord = [loc["lat"], loc["lng"]]
        route_coords.append(coord)

        # Başlangıç noktası kırmızı, diğer göletler mavi olsun
        marker_color = "red" if step == 0 else "blue"
        icon_type = "home" if step == 0 else "tint"

        folium.Marker(
            location=coord,
            popup=f"<b>{step + 1}. Durak:</b> {loc['name']}",
            tooltip=f"{step + 1}. {loc['name']}",
            icon=folium.Icon(color=marker_color, icon=icon_type)
        ).add_to(route_map)

    # Başlangıç noktasına dönüş çizgisini tamamlamak için ilk koordinatı sona ekle
    route_coords.append(route_coords[0])

    # Duraklar arası en kısa rota çizgisini çiz
    folium.PolyLine(
        locations=route_coords,
        color="#e63946",
        weight=4,
        opacity=0.85,
        tooltip="En Kısa Numune Toplama Rotası"
    ).add_to(route_map)

    return route_map

def create_convergence_plot(convergence_history):
    """
    İterasyonlara göre en kısa mesafenin değişimini (yakınsama grafiği) çizer.
    """
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(range(1, len(convergence_history) + 1), convergence_history, color="#1d3557", linewidth=2)
    ax.set_title("İterasyonlara Göre En Kısa Mesafe Değişimi (ACO Yakınsama Grafiği)", fontsize=12, fontweight="bold")
    ax.set_xlabel("İterasyon Sayısı", fontsize=10)
    ax.set_ylabel("En Kısa Mesafe (km)", fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()
    return fig