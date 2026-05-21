import random
import math
import matplotlib.pyplot as plt


# Тестова функція
def test_function(x):
    return x ** 4


# Основна функція
def main_function(x):
    return math.exp(x ** 4)


def exact_test_integral():
    return 1 / 3


def generate_random_point(a, b, y_max):
    x = random.uniform(a, b)      
    y = random.uniform(0, y_max)  
    return x, y


def get_function_value(x, mode="test"):
    if mode == "test":
        return test_function(x)
    elif mode == "main":
        return main_function(x)


# Метод Монте-Карло
def monte_carlo_integration(a, b, y_max, n_points, mode="test"):
    hits = 0  

    inside_x = []
    inside_y = []
    outside_x = []
    outside_y = []

    for _ in range(n_points):

        x, y = generate_random_point(a, b, y_max)  
        f_x = get_function_value(x, mode)          

        if y <= f_x:
            hits += 1
            inside_x.append(x)
            inside_y.append(y)
        else:
            outside_x.append(x)
            outside_y.append(y)

    rectangle_area = (b - a) * y_max

    integral = rectangle_area * hits / n_points

    return integral, inside_x, inside_y, outside_x, outside_y


def plot_results(a, b, y_max, inside_x, inside_y, outside_x, outside_y, mode="test"):

    x_vals = [a + (b - a) * i / 500 for i in range(501)]
    y_vals = [get_function_value(x, mode) for x in x_vals]

    plt.figure(figsize=(10, 6))

    plt.plot(x_vals, y_vals, label="f(x)")  
    plt.scatter(inside_x, inside_y, s=10, label="під графіком")
    plt.scatter(outside_x, outside_y, s=10, label="поза графіком")

    plt.xlim(a, b)
    plt.ylim(0, y_max)

    plt.legend()
    plt.grid()
    plt.show()


def main():

    random.seed(42) 
    n_points = 1000000

    # -------- ТЕСТ --------
    a = 0
    b = 1
    y_max = 1  

    result, in_x, in_y, out_x, out_y = monte_carlo_integration(
        a, b, y_max, n_points, mode="test"
    )

    exact = exact_test_integral()

    # ✅ ДОДАНО ПОХИБКИ
    absolute_error = abs(result - exact)
    relative_error = absolute_error / exact
    percent_error = relative_error * 100

    print("ТЕСТ")
    print(f"Монте-Карло: {result:.6f}")
    print(f"Точно: {exact:.6f}")
    print(f"Абсолютна похибка: {absolute_error:.6f}")
    print(f"Відносна похибка: {relative_error:.6f}")
    print(f"Похибка у %: {percent_error:.2f}%")

    plot_results(a, b, y_max, in_x, in_y, out_x, out_y, mode="test")


    # -------- ОСНОВНА ЗАДАЧА --------
    a = 1
    b = 2
    y_max = math.exp(4)

    result, in_x, in_y, out_x, out_y = monte_carlo_integration(
        a, b, y_max, n_points, mode="main"
    )

    print("\nОСНОВНА ЗАДАЧА")
    print(f"Монте-Карло: {result:.6f}")

    plot_results(a, b, y_max, in_x, in_y, out_x, out_y, mode="main")


if __name__ == "__main__":
    main()