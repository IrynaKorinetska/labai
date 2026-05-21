import random
import math
import json
from statistics import mean

# ============================================================
# 1. ГЕНЕРАЦІЯ КАРТИ
# ============================================================

def generate_map():
    n = random.randint(25, 35)
    matrix = [[0] * n for _ in range(n)]

    for i in range(n):
        for j in range(i + 1, n):
            dist = random.randint(10, 100)
            matrix[i][j] = dist
            matrix[j][i] = dist

    return matrix


def save_map(matrix, filename="tsp_map.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(matrix, f, ensure_ascii=False, indent=4)


def load_map(filename="tsp_map.json"):
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================================
# 2. ДОПОМІЖНІ ФУНКЦІЇ
# ============================================================

def route_length(route, matrix):
    total = 0
    for i in range(len(route) - 1):
        total += matrix[route[i]][route[i + 1]]
    total += matrix[route[-1]][route[0]]  # повернення в початкове місто
    return total


def format_route(route):
    return " -> ".join(str(city) for city in route) + f" -> {route[0]}"


# ============================================================
# 3. ВИБІР НАСТУПНОГО МІСТА
# ============================================================

def choose_next_city(current_city, unvisited, pheromone, matrix, alpha, beta):
    probabilities = []
    denominator = 0.0

    for city in unvisited:
        tau = pheromone[current_city][city] ** alpha
        eta = (1 / matrix[current_city][city]) ** beta
        value = tau * eta
        probabilities.append((city, value))
        denominator += value

    if denominator == 0:
        return random.choice(list(unvisited))

    r = random.random()
    cumulative = 0.0

    for city, value in probabilities:
        p = value / denominator
        cumulative += p
        if r <= cumulative:
            return city

    return probabilities[-1][0]


# ============================================================
# 4. ПОБУДОВА МАРШРУТУ ОДНІЄЮ МУРАХОЮ
# ============================================================

def build_route(start_city, pheromone, matrix, alpha, beta):
    n = len(matrix)
    route = [start_city]
    unvisited = set(range(n))
    unvisited.remove(start_city)

    current_city = start_city

    while unvisited:
        next_city = choose_next_city(current_city, unvisited, pheromone, matrix, alpha, beta)
        route.append(next_city)
        unvisited.remove(next_city)
        current_city = next_city

    return route


# ============================================================
# 5. МУРАШИНИЙ АЛГОРИТМ
# ============================================================

def ant_colony_optimization(
    matrix,
    ant_count=20,
    iterations=100,
    alpha=1.0,
    beta=3.0,
    rho=0.5,
    q=100
):
    n = len(matrix)

    # початковий рівень феромону
    pheromone = [[1.0 for _ in range(n)] for _ in range(n)]

    best_route = None
    best_length = float("inf")
    history = []

    for iteration in range(iterations):
        all_routes = []
        all_lengths = []

        # кожна мураха будує маршрут
        for _ in range(ant_count):
            start_city = random.randint(0, n - 1)
            route = build_route(start_city, pheromone, matrix, alpha, beta)
            length = route_length(route, matrix)

            all_routes.append(route)
            all_lengths.append(length)

            if length < best_length:
                best_length = length
                best_route = route[:]

        # випаровування феромону
        for i in range(n):
            for j in range(n):
                pheromone[i][j] *= (1 - rho)
                if pheromone[i][j] < 0.0001:
                    pheromone[i][j] = 0.0001

        # нанесення нового феромону
        for route, length in zip(all_routes, all_lengths):
            deposit = q / length
            for i in range(len(route) - 1):
                a = route[i]
                b = route[i + 1]
                pheromone[a][b] += deposit
                pheromone[b][a] += deposit

            # феромон на ребро повернення
            a = route[-1]
            b = route[0]
            pheromone[a][b] += deposit
            pheromone[b][a] += deposit

        history.append(best_length)

    return best_route, best_length, history


# ============================================================
# 6. 10 СИМУЛЯЦІЙ НА ОДНАКОВІЙ КАРТІ
# ============================================================

def run_experiment(
    matrix,
    simulations=10,
    ant_count=20,
    iterations=100,
    alpha=1.0,
    beta=3.0,
    rho=0.5,
    q=100
):
    results = []

    overall_best_route = None
    overall_best_length = float("inf")

    for sim in range(1, simulations + 1):
        best_route, best_length, history = ant_colony_optimization(
            matrix=matrix,
            ant_count=ant_count,
            iterations=iterations,
            alpha=alpha,
            beta=beta,
            rho=rho,
            q=q
        )

        results.append({
            "simulation": sim,
            "best_route": best_route,
            "best_length": best_length,
            "history": history
        })

        if best_length < overall_best_length:
            overall_best_length = best_length
            overall_best_route = best_route[:]

    return results, overall_best_route, overall_best_length


# ============================================================
# 7. АНАЛІЗ РЕЗУЛЬТАТІВ
# ============================================================

def analyze_results(results):
    lengths = [r["best_length"] for r in results]

    print("\n=== РЕЗУЛЬТАТИ 10 СИМУЛЯЦІЙ ===")
    for r in results:
        print(f"Симуляція {r['simulation']:2d}: найкраща довжина маршруту = {r['best_length']}")

    print("\n=== АНАЛІЗ ===")
    print(f"Мінімальна довжина маршруту: {min(lengths)}")
    print(f"Максимальна довжина маршруту: {max(lengths)}")
    print(f"Середня довжина маршруту:   {mean(lengths):.2f}")

    avg_dev = sum(abs(x - mean(lengths)) for x in lengths) / len(lengths)
    print(f"Середнє абсолютне відхилення: {avg_dev:.2f}")


# ============================================================
# 8. ГОЛОВНА ПРОГРАМА
# ============================================================

def main():
    random.seed()

    print("=== Лабораторна робота №4 ===")
    print("=== Мурашиний алгоритм для задачі комівояжера ===\n")

    print("1 - Згенерувати нову карту")
    print("2 - Завантажити карту з файлу")
    choice = input("Ваш вибір: ").strip()

    if choice == "1":
        matrix = generate_map()
        print(f"\nЗгенеровано карту для {len(matrix)} міст.")
        save_choice = input("Зберегти карту у файл? (y/n): ").strip().lower()
        if save_choice == "y":
            filename = input("Введіть ім'я файлу [tsp_map.json]: ").strip()
            if not filename:
                filename = "tsp_map.json"
            save_map(matrix, filename)
            print(f"Карту збережено у файл: {filename}")

    elif choice == "2":
        filename = input("Введіть ім'я файлу [tsp_map.json]: ").strip()
        if not filename:
            filename = "tsp_map.json"
        try:
            matrix = load_map(filename)
            print(f"\nКарту завантажено з файлу: {filename}")
            print(f"Кількість міст: {len(matrix)}")
        except FileNotFoundError:
            print("Файл не знайдено. Буде згенерована нова карта.")
            matrix = generate_map()
            print(f"Згенеровано карту для {len(matrix)} міст.")
    else:
        print("Невірний вибір. Буде згенерована нова карта.")
        matrix = generate_map()
        print(f"Згенеровано карту для {len(matrix)} міст.")

    print("\n=== ПАРАМЕТРИ АЛГОРИТМУ ===")
    try:
        ant_count = int(input("Кількість мурах [20]: ") or "20")
        iterations = int(input("Кількість ітерацій [100]: ") or "100")
        alpha = float(input("alpha (вага феромону) [1.0]: ") or "1.0")
        beta = float(input("beta (вага видимості) [3.0]: ") or "3.0")
        rho = float(input("rho (випаровування феромону) [0.5]: ") or "0.5")
        q = float(input("Q (кількість феромону) [100]: ") or "100")
    except ValueError:
        print("Помилка введення. Використано параметри за замовчуванням.")
        ant_count = 20
        iterations = 100
        alpha = 1.0
        beta = 3.0
        rho = 0.5
        q = 100

    print("\n=== ЗАПУСК 10 СИМУЛЯЦІЙ ===")

    results, overall_best_route, overall_best_length = run_experiment(
        matrix=matrix,
        simulations=10,
        ant_count=ant_count,
        iterations=iterations,
        alpha=alpha,
        beta=beta,
        rho=rho,
        q=q
    )

    analyze_results(results)

    print("\n=== НАЙКРАЩИЙ ЗАГАЛЬНИЙ РЕЗУЛЬТАТ ===")
    print(f"Найкраща довжина маршруту: {overall_best_length}")
    print(f"Найкращий маршрут: {format_route(overall_best_route)}")

    print("\n=== ВИКОРИСТАНІ ПАРАМЕТРИ ===")
    print(f"Кількість міст: {len(matrix)}")
    print(f"Кількість мурах: {ant_count}")
    print(f"Кількість ітерацій: {iterations}")
    print(f"alpha = {alpha}")
    print(f"beta  = {beta}")
    print(f"rho   = {rho}")
    print(f"Q     = {q}")


if __name__ == "__main__":
    main()