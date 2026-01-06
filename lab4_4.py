import random
import math

lambda_ = 1.0  # интенсивность потока (задач в час)
mu = 1 / 1.8  # интенсивность обслуживания (обслуживаний в час)
n = 3  # ПЭВМ

ro = lambda_ / mu  # общий коэффициент загрузки
ro_i = lambda_ / (n * mu)  # коэффициент загрузки на один канал

# Финальные вероятности для многоканальной СМО с отказами
sum_terms = sum((ro ** k) / math.factorial(k) for k in range(n + 1))
P0 = 1 / sum_terms
P = [(ro ** k) / math.factorial(k) * P0 for k in range(n + 1)]

# Характеристики
Potk = P[n]  # вероятность отказа
Q = 1 - Potk  # относительная пропускная способность
A = lambda_ * Q  # абсолютная пропускная способность
K_z = ro * Q  # среднее число занятых каналов

theory = {
    'ro': ro,
    'ro_i': ro_i,
    'P': P,
    'Potk': Potk,
    'Q': Q,
    'A': A,
    'K_z': K_z
}

print("Теоретический расчет:")
print(f"Общий коэффициент загрузки (ρ): {theory['ro']:.4f}")
print(f"Коэффициент загрузки на 1 ПЭВМ (ρ/3): {theory['ro_i']:.4f}")

print(f"\nФинальные вероятности:")
for k in range(n + 1):
    print(f"  P{k} (работает {k} ПЭВМ): {theory['P'][k]:.4f}")

print(f"\nВероятность отказа (P_отк): {theory['Potk']:.4f}")
print(f"Относительная пропускная способность (Q): {theory['Q']:.4f}")
print(f"Абсолютная пропускная способность (A): {theory['A']:.4f} задач/час")
print(f"Среднее число занятых ПЭВМ: {theory['K_z']:.2f}")


print("\n2. Увеличение пропускной способности в 2 раза:")
print(f"Текущая A: {A:.4f} задач/час")
print(f"Целевая A: {A * 2:.4f} задач/час")

# Проверка возможности
if A * 2 > lambda_:
    print(f"Невозможно! Максимальная A = λ = {lambda_} задач/час")
    print("(абсолютная пропускная способность не может превысить интенсивность потока)")

    # Найдем максимально достижимую
    best_A = 0
    best_m = n
    for m in range(n, 10):
        sum_m = sum((ro ** k) / math.factorial(k) for k in range(m + 1))
        P0_m = 1 / sum_m
        A_m = lambda_ * (1 - ((ro ** m) / math.factorial(m)) * P0_m)
        if A_m > best_A:
            best_A = A_m
            best_m = m

    print(f"\nМаксимальная достижимая A = {best_A:.4f} при {best_m} ПЭВМ")
    print(f"Увеличение в {best_A / A:.2f} раза")
else:
    # Подбор количества ПЭВМ
    for m in range(n, 10):
        sum_m = sum((ro ** k) / math.factorial(k) for k in range(m + 1))
        P0_m = 1 / sum_m
        A_m = lambda_ * (1 - ((ro ** m) / math.factorial(m)) * P0_m)
        if A_m >= A * 2:
            print(f"Необходимо {m} ПЭВМ (добавить {m - n})")
            break

print("\n3. Сокращение отказов в 10 раз")

target_Potk = theory['Potk'] / 10
print(f"Текущая P_отк: {theory['Potk']:.4f}")
print(f"Целевая P_отк: {target_Potk:.4f}")

results = []
for m in range(1, 10):
    sum_terms_m = sum((ro ** k) / math.factorial(k) for k in range(m + 1))
    P0_m = 1 / sum_terms_m
    Potk_m = ((ro ** m) / math.factorial(m)) * P0_m
    Q_m = 1 - Potk_m
    A_m = lambda_ * Q_m
    K_z_m = ro * Q_m

    results.append({
        'm': m,
        'P_otk': Potk_m,
        'Q': Q_m,
        'A': A_m,
        'K_z': K_z_m
    })

    if Potk_m <= target_Potk and m > n:
        print(f"Достигнуто при {m} ПЭВМ: P_отк = {Potk_m:.4f}")
        break

print("\nТаблица для разного количества ПЭВМ:")
print(f"{'m':<4} {'P_отк':<10} {'Q':<10} {'A':<10} {'K_z':<10}")
print("-" * 44)
for res in results:
    print(f"{res['m']:<4} {res['P_otk']:<10.4f} {res['Q']:<10.4f} {res['A']:<10.4f} {res['K_z']:<10.2f}")

print("\n4.Статистическое моделирование")

def simulate_smo(num_channels, work_time_minutes, lambda_per_minute):
    busy_channels = [0] * num_channels  # 0 - свободен, >0 - время до окончания
    post = 0  # поступило заявок
    otk = 0  # отказов
    obsl = 0  # обслужено заявок
    time_busy_channels = [0] * (num_channels + 1)  # время с k занятыми каналами

    for t in range(work_time_minutes):
        # Поступление заявок (1 задача в час = 1/60 задачи в минуту)
        if random.random() < lambda_per_minute:
            post += 1

            # Ищем свободный канал
            channel_found = False
            for i in range(num_channels):
                if busy_channels[i] <= 0:  # канал свободен
                    busy_channels[i] = random.expovariate(1 / 108)  # 1.8 часа = 108 мин
                    busy_channels[i] = max(1, int(busy_channels[i]))
                    obsl += 1
                    channel_found = True
                    break

            if not channel_found:
                otk += 1

        # Уменьшение времени обслуживания и учет состояний
        busy_count = 0
        for i in range(num_channels):
            if busy_channels[i] > 0:
                busy_channels[i] -= 1
                busy_count += 1

        # Учет времени состояний
        time_busy_channels[busy_count] += 1

    # Расчет характеристик
    P_exp = [time / work_time_minutes for time in time_busy_channels]
    Potk_exp = otk / post if post > 0 else 0
    Q_exp = 1 - Potk_exp
    A_exp = obsl * 60 / work_time_minutes  # в задачах/час
    K_z_exp = sum(i * P_exp[i] for i in range(num_channels + 1))

    return {
        'P': P_exp,
        'Potk': Potk_exp,
        'Q': Q_exp,
        'A': A_exp,
        'K_z': K_z_exp,
        'post': post,
        'obsl': obsl,
        'otk': otk
    }


# 4.1: Испытание 500 минут
print("\n4.1: Испытание 500 минут")
lambda_per_min = 1 / 60  # 1 задача в час = 1/60 задачи в минуту
result_500 = simulate_smo(3, 500, lambda_per_min)

print(f"Поступило заявок: {result_500['post']}")
print(f"Обслужено заявок: {result_500['obsl']}")
print(f"Отказов: {result_500['otk']}")
print(f"P_отк (эксп): {result_500['Potk']:.4f}")
print(f"Q (эксп): {result_500['Q']:.4f}")
print(f"A (эксп): {result_500['A']:.4f} задач/час")
print(f"Среднее число занятых ПЭВМ: {result_500['K_z']:.2f}")

# 4.2: Испытание 6000 минут
print("\n4.2: Испытание 6000 минут")

all_results_6000 = []
num_repeats = 50

for repeat in range(num_repeats):
    result = simulate_smo(3, 6000, lambda_per_min)
    all_results_6000.append(result)

# Средние значения
avg_P = [0] * 4
avg_Potk = 0
avg_Q = 0
avg_A = 0
avg_K_z = 0
total_post = 0
total_obsl = 0
total_otk = 0

for res in all_results_6000:
    for i in range(4):
        avg_P[i] += res['P'][i]
    avg_Potk += res['Potk']
    avg_Q += res['Q']
    avg_A += res['A']
    avg_K_z += res['K_z']
    total_post += res['post']
    total_obsl += res['obsl']
    total_otk += res['otk']

avg_P = [p / num_repeats for p in avg_P]
avg_Potk /= num_repeats
avg_Q /= num_repeats
avg_A /= num_repeats
avg_K_z /= num_repeats

print(f"\nСредние за {num_repeats} повторений:")
print(f"Поступило заявок: {total_post / num_repeats:.1f}")
print(f"Обслужено заявок: {total_obsl / num_repeats:.1f}")
print(f"Отказов: {total_otk / num_repeats:.1f}")

print(f"\nВероятности состояний (эксп):")
for k in range(4):
    print(f"  P{k} (работает {k} ПЭВМ): {avg_P[k]:.4f}")

print(f"\nВероятность отказа (эксп): {avg_Potk:.4f}")
print(f"Относительная пропускная способность (эксп): {avg_Q:.4f}")
print(f"Абсолютная пропускная способность (эксп): {avg_A:.4f} задач/час")
print(f"Среднее число занятых ПЭВМ (эксп): {avg_K_z:.2f}")

print(f"\nСравнение с теорией:")
print(f"{'Характеристика':<30} {'Теория':<10} {'Эксперимент':<10} {'Отклонение':<10}")
print("-" * 60)
print(f"{'P0':<30} {theory['P'][0]:<10.4f} {avg_P[0]:<10.4f} {abs(theory['P'][0] - avg_P[0]):<10.4f}")
print(f"{'P1':<30} {theory['P'][1]:<10.4f} {avg_P[1]:<10.4f} {abs(theory['P'][1] - avg_P[1]):<10.4f}")
print(f"{'P2':<30} {theory['P'][2]:<10.4f} {avg_P[2]:<10.4f} {abs(theory['P'][2] - avg_P[2]):<10.4f}")
print(f"{'P3':<30} {theory['P'][3]:<10.4f} {avg_P[3]:<10.4f} {abs(theory['P'][3] - avg_P[3]):<10.4f}")
print(f"{'P_отк':<30} {theory['Potk']:<10.4f} {avg_Potk:<10.4f} {abs(theory['Potk'] - avg_Potk):<10.4f}")
print(f"{'A (задач/час)':<30} {theory['A']:<10.4f} {avg_A:<10.4f} {abs(theory['A'] - avg_A):<10.4f}")


print("\n4.3: Разные интенсивности обслуживания")

def simulate_smo_different_mu(num_channels, work_time_minutes, lambda_per_minute):
    mu_channels = [1 / 100, 1 / 110, 1 / 120]  # разные средние времена обслуживания в минутах
    busy_channels = [0] * num_channels
    post = 0
    otk = 0
    obsl = 0
    time_busy_channels = [0] * (num_channels + 1)

    for t in range(work_time_minutes):
        if random.random() < lambda_per_minute:
            post += 1

            channel_found = False
            for i in range(num_channels):
                if busy_channels[i] <= 0:
                    # Используем разную интенсивность для разных каналов
                    service_time = random.expovariate(mu_channels[i])
                    busy_channels[i] = max(1, int(service_time))
                    obsl += 1
                    channel_found = True
                    break

            if not channel_found:
                otk += 1

        busy_count = 0
        for i in range(num_channels):
            if busy_channels[i] > 0:
                busy_channels[i] -= 1
                busy_count += 1

        time_busy_channels[busy_count] += 1

    P_exp = [time / work_time_minutes for time in time_busy_channels]
    Potk_exp = otk / post if post > 0 else 0
    Q_exp = 1 - Potk_exp
    A_exp = obsl * 60 / work_time_minutes
    K_z_exp = sum(i * P_exp[i] for i in range(num_channels + 1))

    return {
        'P': P_exp,
        'Potk': Potk_exp,
        'Q': Q_exp,
        'A': A_exp,
        'K_z': K_z_exp,
        'post': post,
        'obsl': obsl,
        'otk': otk
    }


# Моделирование с разными интенсивностями
print("Моделирование с разными интенсивностями обслуживания (6000 мин):")
result_diff = simulate_smo_different_mu(3, 6000, lambda_per_min)

print(f"Поступило заявок: {result_diff['post']}")
print(f"Обслужено заявок: {result_diff['obsl']}")
print(f"Отказов: {result_diff['otk']}")
print(f"P_отк (разные μ): {result_diff['Potk']:.4f}")
print(f"Q (разные μ): {result_diff['Q']:.4f}")
print(f"A (разные μ): {result_diff['A']:.4f} задач/час")
print(f"Среднее число занятых ПЭВМ: {result_diff['K_z']:.2f}")

print(f"\nСравнение с одинаковыми интенсивностями:")
print(f"{'Характеристика':<25} {'Одинаковые μ':<15} {'Разные μ':<15} {'Разница':<10}")
print("-" * 65)
comparison_result = all_results_6000[0] # Берем первое моделирование из списка для сравнения
print(f"{'P_отк':<25} {comparison_result['Potk']:<15.4f} {result_diff['Potk']:<15.4f} {abs(comparison_result['Potk'] - result_diff['Potk']):<10.4f}")
print(f"{'Q':<25} {comparison_result['Q']:<15.4f} {result_diff['Q']:<15.4f} {abs(comparison_result['Q'] - result_diff['Q']):<10.4f}")
print(f"{'A (задач/час)':<25} {comparison_result['A']:<15.4f} {result_diff['A']:<15.4f} {abs(comparison_result['A'] - result_diff['A']):<10.4f}")

print(f"\nСравнение среднего числа занятых ПЭВМ:")
print(f"{'Одинаковые μ':<15} {'Разные μ':<15} {'Разница':<10}")
print("-" * 40)
print(f"{comparison_result['K_z']:<15.2f} {result_diff['K_z']:<15.2f} {abs(comparison_result['K_z'] - result_diff['K_z']):<10.2f}")

print(f"\nСравнение с теоретическими значениями:")
print(f"{'Характеристика':<25} {'Теория':<15} {'Разные μ':<15} {'Разница':<10}")
print("-" * 65)
print(f"{'P_отк':<25} {theory['Potk']:<15.4f} {result_diff['Potk']:<15.4f} {abs(theory['Potk'] - result_diff['Potk']):<10.4f}")
print(f"{'A (задач/час)':<25} {theory['A']:<15.4f} {result_diff['A']:<15.4f} {abs(theory['A'] - result_diff['A']):<10.4f}")
print(f"{'Занятые ПЭВМ':<25} {theory['K_z']:<15.2f} {result_diff['K_z']:<15.2f} {abs(theory['K_z'] - result_diff['K_z']):<10.2f}")