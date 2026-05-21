import random
import math

# 1. Генерація тестових даних
def generate_points(n):
    points = []
    for _ in range(n):
        x = random.random()   # число від 0 до 1
        y = random.random()   # число від 0 до 1
        points.append((x, y))
    return points

# 2. Функція віддалі
def distance(p1, p2):
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

# 3. Обчислення центру кластера
def centroid(cluster):
    x_sum = 0
    y_sum = 0
    for p in cluster:
        x_sum += p[0]
        y_sum += p[1]
    return (x_sum / len(cluster), y_sum / len(cluster))

# 4. K-means
def k_means(points, k, max_iter=100):
    # випадково вибираємо початкові центри
    centers = random.sample(points, k)

    for _ in range(max_iter):
        clusters = [[] for _ in range(k)]

        # розподіл точок по найближчих центрах
        for p in points:
            min_dist = distance(p, centers[0])
            cluster_index = 0

            for i in range(1, k):
                d = distance(p, centers[i])
                if d < min_dist:
                    min_dist = d
                    cluster_index = i

            clusters[cluster_index].append(p)

        # обчислюємо нові центри
        new_centers = []
        for i in range(k):
            if len(clusters[i]) > 0:
                new_centers.append(centroid(clusters[i]))
            else:
                # якщо кластер порожній, беремо випадкову точку
                new_centers.append(random.choice(points))

        # перевірка на зупинку
        if new_centers == centers:
            break

        centers = new_centers

    return clusters, centers

# 5. Ієрархічна кластеризація (злиття за центроїдами) - ОПТИМІЗОВАНО
def hierarchical_clustering(points, k):
    # спочатку кожна точка - окремий кластер
    clusters = [[p] for p in points]
    # Зберігаємо центроїди, щоб не перераховувати їх мільйони разів
    current_centroids = [p for p in points]

    print("Початок ієрархічного злиття ...")
    while len(clusters) > k:
        min_dist = float('inf')
        pair_i = 0
        pair_j = 1

        # шукаємо дві найближчі групи за їхніми центроїдами
        for i in range(len(clusters)):
            for j in range(i + 1, len(clusters)):
                d = distance(current_centroids[i], current_centroids[j])

                if d < min_dist:
                    min_dist = d
                    pair_i = i
                    pair_j = j

        # об'єднуємо їх
        clusters[pair_i].extend(clusters[pair_j])
        current_centroids[pair_i] = centroid(clusters[pair_i]) # оновлюємо центр лише для нового кластера
        
        del clusters[pair_j]
        del current_centroids[pair_j]

        # Виводимо прогрес, щоб було видно, що програма не зависла
        if len(clusters) % 100 == 0:
            print(f"Залишилося з'єднати до {len(clusters)} кластерів...")

    return clusters, current_centroids

# 6. Оцінка якості кластеризації
def clustering_quality(clusters):
    total_distance = 0
    total_points = 0

    for cluster in clusters:
        c = centroid(cluster)
        for p in cluster:
            total_distance += distance(p, c)
            total_points += 1

    if total_points == 0:
        return 0

    return total_distance / total_points

# 7. Розміри кластерів
def cluster_sizes(clusters):
    return [len(cluster) for cluster in clusters]

# 8. Головна програма
def main():
    random.seed(42)

    print("=== Кластеризація даних ===")
    try:
        N = int(input("Введіть кількість точок N (рекомендовано 1000): "))
        K = int(input("Введіть кількість кластерів K: "))
    except ValueError:
        print("Помилка вводу. Використовуються значення за замовчуванням: N=1000, K=4")
        N = 1000
        K = 4

    points = generate_points(N)

    print(f"\nЗгенеровано точок: {N}")
    print(f"Шукаємо кластерів: {K}\n")

    # K-means
    print("--- 1. Метод K-means ---")
    km_clusters, km_centers = k_means(points, K)
    km_quality = clustering_quality(km_clusters)

    print("Розміри кластерів:", cluster_sizes(km_clusters))
    for i, c in enumerate(km_centers, start=1):
        print(f"Центр {i}: ({c[0]:.4f}, {c[1]:.4f})")
    print(f"Якість (середня віддаль): {km_quality:.6f}\n")

    # Ієрархічний метод
    print("--- 2. Ієрархічний метод ---")
    h_clusters, h_centers = hierarchical_clustering(points, K)
    h_quality = clustering_quality(h_clusters)

    print("Розміри кластерів:", cluster_sizes(h_clusters))
    for i, c in enumerate(h_centers, start=1):
        print(f"Центр {i}: ({c[0]:.4f}, {c[1]:.4f})")
    print(f"Якість (середня віддаль): {h_quality:.6f}\n")

    # Порівняння
    print("--- 3. Порівняння методів ---")
    if km_quality < h_quality:
        print("K-means показав кращу якість кластеризації (менша середня віддаль).")
    elif h_quality < km_quality:
        print("Ієрархічний метод показав кращу якість кластеризації.")
    else:
        print("Обидва методи дали однакову якість кластеризації.")

if __name__ == "__main__":
    main()