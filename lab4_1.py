import random
import matplotlib.pyplot as plt

lambda_ = 1.0  # интенсивность потока (автомобилей в час)
mu = 1 / 1.8  # интенсивность обслуживания (обслуживаний в час)
ro = lambda_ / mu  # коэффициент загрузки

P0 = 1 / (1 + ro)  # вероятность того, что система свободна
Potk = ro / (1 + ro)  # вероятность отказа
Q = 1 - Potk  # относительная пропускная способность
A = lambda_ * Q  # абсолютная пропускная способность

nominal_A = 1 / 1.8 # Номинальная пропускная способность

theory = {
    'ro': ro,
    'P0': P0,
    'Potk': Potk,
    'Q': Q,
    'A': A,
    'nominal_A': nominal_A
}

print("Теоретический расчет:")

print(f"Коэффициент загрузки (ρ): {theory['ro']:.4f}")
print(f"Вероятность простоя системы (P0): {theory['P0']:.4f}")
print(f"Вероятность отказа (P_отк): {theory['Potk']:.4f}")
print(f"Относительная пропускная способность (Q): {theory['Q']:.4f}")
print(f"Абсолютная пропускная способность (A): {theory['A']:.4f} авт./час")
print(f"Номинальная пропускная способность: {theory['nominal_A']:.4f} авт./час")
print(f"Фактическая/Номинальная: {theory['A'] / theory['nominal_A']:.4f}")


print("\nСтатистическое моделирование:")
simulation_results = {} # Моделирование с разным количеством повторений
work_time_minutes = 480
num_simulations_list = [10, 50, 100, 200]
mean_service_time = 108  # 1.8 часа в минутах

for num_sim in num_simulations_list:
    all_results = []
    total_post = 0
    total_otk = 0
    total_obsl = 0

    for _ in range(num_sim):
        # Одно моделирование рабочего дня
        post = 0  # количество поступивших заявок
        otk = 0  # количество отказов
        obsl = 0  # количество обслуженных заявок
        t_okon = 0  # время окончания текущего обслуживания

        for t in range(work_time_minutes):
            # Моделирование поступления заявок
            if random.randint(1, 60) == 1:  # +заявка
                post += 1

                if t_okon <= 0:  # канал свободен
                    obsl += 1
                    service_time = random.expovariate(1 / mean_service_time) # Экспоненциально распределенное время обслуживания
                    t_okon = max(1, int(service_time))  # минимум 1 минута
                else:  # канал занят
                    otk += 1

            # Уменьшаем время до окончания обслуживания
            if t_okon > 0:
                t_okon -= 1

        all_results.append((post, otk, obsl))
        total_post += post
        total_otk += otk
        total_obsl += obsl

    # Стат оценки
    avg_post = total_post / num_sim
    avg_otk = total_otk / num_sim
    avg_obsl = total_obsl / num_sim
    avg_Potk = avg_otk / avg_post if avg_post > 0 else 0
    avg_Q = 1 - avg_Potk
    avg_A = (avg_obsl * 60) / work_time_minutes

    simulation_results[num_sim] = {
        'avg_post': avg_post,
        'avg_otk': avg_otk,
        'avg_obsl': avg_obsl,
        'avg_Potk': avg_Potk,
        'avg_Q': avg_Q,
        'avg_A': avg_A,
        'all_results': all_results
    }

    print(f"\n{num_sim} повторений:")
    print(f"Среднее число поступивших за смену: {avg_post:.2f}")
    print(f"Среднее число обслуженных за смену: {avg_obsl:.2f}")
    print(f"Среднее число отказов за смену: {avg_otk:.2f}")
    print(f"Статистическая P_отк: {avg_Potk:.4f}")
    print(f"Статистическая Q: {avg_Q:.4f}")
    print(f"Статистическая A: {avg_A:.4f} авт./час")
    print(f"Отклонение P_отк от теоретической: {abs(avg_Potk - theory['Potk']):.4f}")

print("\nГрафики зависимости Pотк от времени обслуживания для теоретически"
      " и экспериментально полученных данных для случая экспоненциально"
      " распределенного времени обслуживания.")

# Теоретическая зависимость
lambda_ = 1.0
service_times = [t / 10 for t in range(10, 36)]  # от 1.0 до 3.5 часов
theoretical_Potk = []
experimental_Potk = []

for t_service in service_times:
    # Теоретическое значение
    mu = 1 / t_service
    ro = lambda_ / mu
    theoretical_Potk.append(ro / (1 + ro))

    # Экспериментальное значение (упрощенное моделирование для одного значения)
    post_exp = 0
    otk_exp = 0
    obsl_exp = 0
    t_okon_exp = 0

    # Моделируем 80 часов для статистики (4800 минут)
    for t in range(4800):
        # Моделирование поступления заявок
        if random.randint(1, 60) == 1:  # +заявка
            post_exp += 1

            if t_okon_exp <= 0:  # канал свободен
                obsl_exp += 1
                service_time_minutes = t_service * 60
                service_time = random.expovariate(1 / service_time_minutes)
                t_okon_exp = max(1, int(service_time))
            else:  # канал занят
                otk_exp += 1

        # Уменьшаем время до окончания обслуживания
        if t_okon_exp > 0:
            t_okon_exp -= 1

    experimental_Potk.append(otk_exp / post_exp if post_exp > 0 else 0)

plt.figure(figsize=(12, 8))

plt.plot(service_times, theoretical_Potk, 'b-', linewidth=2, label='Теоретическая')
plt.plot(service_times, experimental_Potk, 'ro--', linewidth=1, label='Экспериментальная')
plt.xlabel('Среднее время обслуживания (часы)', fontsize=12)
plt.ylabel('Вероятность отказа (P_отк)', fontsize=12)
plt.title('Зависимость вероятности отказа от времени обслуживания', fontsize=14)
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.show()

print("\nАнализ результатов:")

best_stats = simulation_results[200]  # используем результаты 200 повторений

print("\n1. Сравнение теоретических и экспериментальных значений:")
print(f"   Теоретическая P_отк: {theory['Potk']:.4f}")
print(f"   Экспериментальная P_отк: {best_stats['avg_Potk']:.4f}")
print(f"   Относительная погрешность: {abs(best_stats['avg_Potk'] - theory['Potk']) / theory['Potk'] * 100:.2f}%")

print(f"\n2. Сравнение пропускных способностей:")
print(f"   Теоретическая A: {theory['A']:.4f} авт./час")
print(f"   Экспериментальная A: {best_stats['avg_A']:.4f} авт./час")
print(f"   Номинальная A: {theory['nominal_A']:.4f} авт./час")

print(f"\n3. Эффективность использования системы:")
print(f"   Фактическая/Номинальная: {theory['A'] / theory['nominal_A']:.4f}")
print(f"   Это означает, что система работает с эффективностью {theory['A'] / theory['nominal_A'] * 100:.1f}%")
print(f"   от максимально возможной при непрерывном обслуживании.")

print(f"\n4. Нагрузка на систему:")
print(f"   Коэффициент загрузки ρ = {theory['ro']:.4f}")
print(f"   Это означает, что система загружена на {theory['ro'] * 100:.1f}% (при ρ=1 - 100% загрузка)")
