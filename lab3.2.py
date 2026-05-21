import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import AgglomerativeClustering
import warnings

# Вимикаємо зайві попередження від sklearn
warnings.filterwarnings('ignore')

# --- Етап 2: Генерація тестової послідовності ---
def generate_data(n_points):
    """Генерує N пар дійсних чисел на одиничному квадраті [0, 1] x [0, 1]"""
    return np.random.rand(n_points, 2)

# --- Етап 3: Допоміжна функція для обчислення міри віддалі ---
def euclidean_distance(p1, p2):
    """Обчислює Евклідову відстань між двома точками"""
    return np.sqrt(np.sum((p1 - p2) ** 2))

# --- Етап 4: Реалізація алгоритму K-means ---
def k_means(data, k, max_iters=100):
    """Власна реалізація алгоритму K-середніх"""
    # Ініціалізація центроїдів випадковими точками з набору даних
    np.random.seed(42)
    random_indices = np.random.choice(data.shape[0], k, replace=False)
    centroids = data[random_indices]
    
    labels = np.zeros(data.shape[0], dtype=int)
    
    for _ in range(max_iters):
        clusters = [[] for _ in range(k)]
        
        # Призначення точок до найближчого центроїда
        for i, point in enumerate(data):
            distances = [euclidean_distance(point, centroid) for centroid in centroids]
            cluster_idx = np.argmin(distances)
            clusters[cluster_idx].append(point)
            labels[i] = cluster_idx
            
        # Перерахунок центроїдів
        new_centroids = np.zeros((k, data.shape[1]))
        for i, cluster in enumerate(clusters):
            if cluster:
                new_centroids[i] = np.mean(cluster, axis=0)
            else:
                # Якщо кластер порожній, призначаємо випадкову точку
                new_centroids[i] = data[np.random.choice(data.shape[0])]
                
        # Умова зупинки: якщо центроїди більше не рухаються
        if np.allclose(centroids, new_centroids):
            break
        centroids = new_centroids
        
    return labels, centroids

# --- Етап 5: Реалізація другого алгоритму (Ієрархічна кластеризація) ---
def hierarchical_clustering(data, k):
    """Використання ієрархічної (агломеративної) кластеризації"""
    model = AgglomerativeClustering(n_clusters=k, metric='euclidean', linkage='ward')
    labels = model.fit_predict(data)
    
    # Знаходимо центроїди для візуалізації та порівняння
    centroids = np.zeros((k, data.shape[1]))
    for i in range(k):
        cluster_points = data[labels == i]
        if len(cluster_points) > 0:
            centroids[i] = np.mean(cluster_points, axis=0)
            
    return labels, centroids

# --- Етап 7: Порівняння та оцінка якості ---
def evaluate_clustering(data, labels, centroids, k):
    """Обчислює середньо-зважену відстань від точок до центрів їх кластерів"""
    total_distance = 0
    for i in range(k):
        cluster_points = data[labels == i]
        if len(cluster_points) > 0:
            distances = [euclidean_distance(p, centroids[i]) for p in cluster_points]
            total_distance += np.sum(distances)
    # Повертаємо середнє значення на одну точку
    return total_distance / len(data)

# --- Головна функція з перевірками вводу ---
def main():
    print("=== Лабораторна робота №3: Кластеризація даних ===")
    
    # Безпечний ввід кількості точок
    while True:
        try:
            n_points = int(input("Введіть кількість точок N (рекомендовано >= 1000): "))
            if n_points <= 0:
                print("Помилка: Кількість точок має бути більшою за 0.")
                continue
            elif n_points < 1000:
                print("Попередження: За умовою завдання бажано ввести N >= 1000, але продовжуємо роботу.")
            break
        except ValueError:
            print("Помилка вводу: Будь ласка, введіть ціле число.")

    # Безпечний ввід кількості кластерів
    while True:
        try:
            k = int(input("Введіть кількість кластерів K: "))
            if k <= 1 or k > n_points:
                print(f"Помилка: Кількість кластерів має бути в межах від 2 до {n_points}.")
                continue
            break
        except ValueError:
            print("Помилка вводу: Будь ласка, введіть ціле число.")

    # Етап 6: Безпосереднє виконання алгоритмів
    print(f"\nГенеруємо {n_points} точок...")
    data = generate_data(n_points)

    print("Виконуємо кластеризацію K-means...")
    kmeans_labels, kmeans_centroids = k_means(data, k)
    kmeans_score = evaluate_clustering(data, kmeans_labels, kmeans_centroids, k)

    print("Виконуємо Ієрархічну кластеризацію...")
    hier_labels, hier_centroids = hierarchical_clustering(data, k)
    hier_score = evaluate_clustering(data, hier_labels, hier_centroids, k)

    # Вивід результатів порівняння
    print("\n=== Результати порівняння (якість) ===")
    print(f"K-means середньо-зважена відстань: {kmeans_score:.5f}")
    print(f"Ієрархічна середньо-зважена відстань: {hier_score:.5f}")
    print("*(Менше значення означає щільніші та якісніші кластери)*")

    # Візуалізація результатів
    plt.figure(figsize=(14, 6))

    # Графік K-means
    plt.subplot(1, 2, 1)
    plt.scatter(data[:, 0], data[:, 1], c=kmeans_labels, cmap='viridis', s=15, alpha=0.6)
    plt.scatter(kmeans_centroids[:, 0], kmeans_centroids[:, 1], c='red', marker='X', s=150, edgecolor='black', label='Центроїди')
    plt.title('Метод K-середніх (K-means)')
    plt.xlabel('X')
    plt.ylabel('Y')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)

    # Графік Ієрархічної кластеризації
    plt.subplot(1, 2, 2)
    plt.scatter(data[:, 0], data[:, 1], c=hier_labels, cmap='viridis', s=15, alpha=0.6)
    plt.scatter(hier_centroids[:, 0], hier_centroids[:, 1], c='red', marker='X', s=150, edgecolor='black', label='Центроїди')
    plt.title('Ієрархічна кластеризація (Ward)')
    plt.xlabel('X')
    plt.ylabel('Y')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()