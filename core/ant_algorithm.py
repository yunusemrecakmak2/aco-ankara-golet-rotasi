import numpy as np

class AntColonyOptimizer:
    def __init__(self, distance_matrix, num_ants=20, num_iterations=100, alpha=1.0, beta=2.0, evaporation_rate=0.5, q=100.0):
        self.distances = distance_matrix
        self.num_cities = len(distance_matrix)
        self.num_ants = num_ants
        self.num_iterations = num_iterations
        self.alpha = alpha
        self.beta = beta
        self.evaporation_rate = evaporation_rate
        self.q = q

        # Başlangıçta tüm kenarlara eşit miktarda feromon (1.0) ata
        self.pheromones = np.ones((self.num_cities, self.num_cities))
        
        # Sezgisel bilgi matrisi (eta = 1 / mesafe). Sıfıra bölünme hatasını önlemek için küçük bir epsilon eklenir.
        with np.errstate(divide='ignore'):
            self.heuristic = np.where(self.distances > 0, 1.0 / self.distances, 0.0)

    def run(self, start_city=0):
        best_route = None
        best_distance = float('inf')
        convergence_history = []

        for iteration in range(self.num_iterations):
            all_routes = []
            all_distances = []

            # Her karınca için bir tur oluştur
            for _ in range(self.num_ants):
                route = self._construct_route(start_city)
                dist = self._calculate_route_distance(route)
                all_routes.append(route)
                all_distances.append(dist)

                # En iyi rotayı güncelle
                if dist < best_distance:
                    best_distance = dist
                    best_route = route

            # Feromonları güncelle (Buharlaşma + Yeni feromon ekleme)
            self._update_pheromones(all_routes, all_distances)
            
            # Yakınsama grafiği için bu iterasyondaki en iyi mesafeyi kaydet
            convergence_history.append(best_distance)

        return best_route, best_distance, convergence_history

    def _construct_route(self, start_city):
        """Bir karıncanın başlangıç noktasından çıkıp tüm göletleri gezerek geri dönmesini sağlar."""
        visited = [start_city]
        current_city = start_city

        while len(visited) < self.num_cities:
            next_city = self._select_next_city(current_city, visited)
            visited.append(next_city)
            current_city = next_city

        # Başlangıç noktasına geri dönüşü ekle (TSP döngüsü)
        visited.append(start_city)
        return visited

    def _select_next_city(self, current_city, visited):
        """Rulet tekerleği (olasılıksal seçim) yöntemiyle bir sonraki göleti seçer."""
        unvisited = [city for city in range(self.num_cities) if city not in visited]
        
        pheromone_values = np.array([self.pheromones[current_city][city] ** self.alpha for city in unvisited])
        heuristic_values = np.array([self.heuristic[current_city][city] ** self.beta for city in unvisited])
        
        probabilities = pheromone_values * heuristic_values
        total = np.sum(probabilities)

        # Eğer tüm olasılıklar 0 çıkarsa (çok ekstrem parametrelerde) rastgele birini seç
        if total == 0:
            return np.random.choice(unvisited)

        probabilities = probabilities / total
        return np.random.choice(unvisited, p=probabilities)

    def _calculate_route_distance(self, route):
        """Verilen rotanın toplam kilometre uzunluğunu hesaplar."""
        total_dist = 0.0
        for i in range(len(route) - 1):
            total_dist += self.distances[route[i]][route[i + 1]]
        return total_dist

    def _update_pheromones(self, all_routes, all_distances):
        """Mevcut feromonları buharlaştırır ve karıncaların bıraktığı yeni feromonları ekler."""
        # 1. Buharlaşma
        self.pheromones *= (1.0 - self.evaporation_rate)

        # 2. Yeni feromon ekleme
        for route, dist in zip(all_routes, all_distances):
            if dist > 0:
                deposit = self.q / dist
                for i in range(len(route) - 1):
                    u, v = route[i], route[i + 1]
                    self.pheromones[u][v] += deposit
                    self.pheromones[v][u] += deposit  # Simetrik katkı