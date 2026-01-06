import random
import math

lambda_ = 2.5  # механизмов в сутки
mu = 1 / 0.5   # обслуживаний в сутки
ro = lambda_ / mu

print("Теоретический расчет:")
print(f"Интенсивность потока: {lambda_} мех./сут")
print(f"Интенсивность обслуживания: {mu:.1f} мех./сут")
print(f"Коэффициент загрузки: {ro:.4f}")

n = 3  # количество постов

# Вероятность нулевого состояния
sum1 = sum((ro ** k) / math.factorial(k) for k in range(n))
sum2 = (ro ** n) / (math.factorial(n) * (1 - ro/n))
P0 = 1 / (sum1 + sum2)

# Вероятности состояний
P = []
for k in range(n):
    P.append(((ro ** k) / math.factorial(k)) * P0)
for k in range(n, n + 6):
    P.append(((ro ** k) / (math.factorial(n) * (n ** (k - n)))) * P0)

# Характеристики
L_queue = (P0 * (ro ** n) * ro/n) / (math.factorial(n) * ((1 - ro/n) ** 2))
L_system = L_queue + ro

W_queue = L_queue / lambda_
W_system = L_system / lambda_

print(f"\nВероятности состояний:")
for k in range(min(8, len(P))):
    print(f"  P{k} ({k} мех. в системе): {P[k]:.6f}")

print("\nТаблица характеристик:")
print(f"{'Характеристика':<40} {'Значение':<15} {'Единица':<10}")
print("-" * 65)
print(f"{'Вероятность простоя P0':<40} {P[0]:<15.6f} {'':<10}")
print(f"{'Среднее число в очереди L_оч':<40} {L_queue:<15.6f} {'мех.':<10}")
print(f"{'Среднее число в системе L':<40} {L_system:<15.6f} {'мех.':<10}")
print(f"{'Среднее время в очереди W_оч':<40} {W_queue:<15.6f} {'сут.':<10}")
print(f"{'Среднее время в системе W':<40} {W_system:<15.6f} {'сут.':<10}")


print("\n2. Статистическое моделирование:")
def simulate_smo(num_channels, queue_capacity, work_time_hours, lambda_per_hour, mean_service_hours):
    busy_channels = [0] * num_channels
    queue = []

    post = 0
    otk = 0
    obsl = 0

    total_in_system = 0
    total_in_queue = 0
    total_system_time = 0
    total_queue_time = 0

    arrival_times = []
    service_start_times = []
    queue_start_times = []

    for t in range(work_time_hours):
        if random.random() < lambda_per_hour:
            post += 1
            arrival_times.append(t)

            if len(queue) < queue_capacity:
                queue.append(len(arrival_times) - 1)
                queue_start_times.append(t)
            else:
                otk += 1
                queue_start_times.append(None)

        for i in range(num_channels):
            if busy_channels[i] <= 0 and queue:
                req_idx = queue.pop(0)
                service_start_times.append(t)

                service_time = random.expovariate(1 / mean_service_hours)
                busy_channels[i] = max(1, int(service_time))
                obsl += 1

        for i in range(num_channels):
            if busy_channels[i] > 0:
                busy_channels[i] -= 1

        current_queue = len(queue)
        current_system = current_queue + sum(1 for ch in busy_channels if ch > 0)
        total_in_system += current_system
        total_in_queue += current_queue

    # Расчет времени пребывания
    total_wait_time = 0
    total_service_time = 0
    served_count = 0

    for i in range(len(arrival_times)):
        if i < len(service_start_times):
            wait_time = service_start_times[i] - arrival_times[i]
            service_time = random.expovariate(1 / mean_service_hours)
            system_time = wait_time + service_time

            total_wait_time += wait_time
            total_service_time += service_time
            served_count += 1

    # Характеристики
    P_otk = otk / post if post > 0 else 0
    Q = 1 - P_otk
    A = obsl / (work_time_hours / 24)

    avg_in_system = total_in_system / work_time_hours
    avg_in_queue = total_in_queue / work_time_hours

    avg_queue_time = total_wait_time / served_count if served_count > 0 else 0
    avg_system_time = (total_wait_time + total_service_time) / served_count if served_count > 0 else 0

    return {
        'post': post, 'obsl': obsl, 'otk': otk,
        'P_otk': P_otk, 'Q': Q, 'A': A,
        'L_system': avg_in_system, 'L_queue': avg_in_queue,
        'W_system': avg_system_time / 24,
        'W_queue': avg_queue_time / 24
    }


lambda_per_hour_2 = 2.5 / 24 #Интенсивность поступления заявок
mean_service_hours_2 = 12 #среднее время ремонта одного механизма
queue_capacity_2 = 4 #длина очереди
work_time_hours_2 = 1000 #время испытания

result_2 = simulate_smo(3, queue_capacity_2, work_time_hours_2, lambda_per_hour_2, mean_service_hours_2)

print(f"Параметры моделирования:")
print(f"  Время: {work_time_hours_2} часов")
print(f"  Очередь: {queue_capacity_2} места")
print(f"  Интенсивность поступления заявок: {lambda_per_hour_2 * 24:.1f} мех./сут")
print(f"  t_обсл: {mean_service_hours_2} часов")

print(f"\nРезультаты:")
print(f"  Поступило: {result_2['post']} мех.")
print(f"  Обслужено: {result_2['obsl']} мех.")
print(f"  Отказов: {result_2['otk']} мех.")
print(f"  P_отк: {result_2['P_otk']:.4f}")
print(f"  Q: {result_2['Q']:.4f}")
print(f"  A: {result_2['A']:.4f} мех./сут")
print(f"  L (среднее в системе): {result_2['L_system']:.4f} мех.")
print(f"  L_оч (среднее в очереди): {result_2['L_queue']:.4f} мех.")
print(f"  W (среднее время в системе): {result_2['W_system']:.4f} сут")
print(f"  W_оч (среднее время в очереди): {result_2['W_queue']:.4f} сут")


print("\n3. Измененные параметры")

lambda_per_hour_3 = 10 / 24 #интенсивность
queue_capacity_3 = 2 # длина очереди
work_time_hours_3 = 1000 #длительность
num_repeats = 20 #кол-во повторов испытания

print(f"Параметры моделирования:")
print(f"  Интенсивность: {lambda_per_hour_3 * 24:.1f} мех./сут")
print(f"  Очередь: {queue_capacity_3} места")
print(f"  Повторений: {num_repeats}")

all_results_3 = []
for repeat in range(num_repeats):
    result = simulate_smo(3, queue_capacity_3, work_time_hours_3, lambda_per_hour_3, mean_service_hours_2)
    all_results_3.append(result)

avg_P_otk = sum(r['P_otk'] for r in all_results_3) / num_repeats
avg_Q = sum(r['Q'] for r in all_results_3) / num_repeats
avg_A = sum(r['A'] for r in all_results_3) / num_repeats
avg_L_system = sum(r['L_system'] for r in all_results_3) / num_repeats
avg_L_queue = sum(r['L_queue'] for r in all_results_3) / num_repeats
avg_W_system = sum(r['W_system'] for r in all_results_3) / num_repeats
avg_W_queue = sum(r['W_queue'] for r in all_results_3) / num_repeats

total_post = sum(r['post'] for r in all_results_3)
total_obsl = sum(r['obsl'] for r in all_results_3)
total_otk = sum(r['otk'] for r in all_results_3)

print(f"\nСредние за {num_repeats} повторений:")
print(f"  Поступило: {total_post / num_repeats:.1f} мех.")
print(f"  Обслужено: {total_obsl / num_repeats:.1f} мех.")
print(f"  Отказов: {total_otk / num_repeats:.1f} мех.")
print(f"  P_отк: {avg_P_otk:.4f}")
print(f"  Q: {avg_Q:.4f}")
print(f"  A: {avg_A:.4f} мех./сут")
print(f"  L (среднее в системе): {avg_L_system:.4f} мех.")
print(f"  L_оч (среднее в очереди): {avg_L_queue:.4f} мех.")
print(f"  W (среднее время в системе): {avg_W_system:.4f} сут")
print(f"  W_оч (среднее время в очереди): {avg_W_queue:.4f} сут")


print("\n3.1 Рзные интенсивности обслуживания:")

def simulate_smo_different_mu(num_channels, queue_capacity, work_time_hours, lambda_per_hour, mean_service_hours_list):
    busy_channels = [0] * num_channels
    queue = []

    post = 0
    otk = 0
    obsl = 0

    total_in_system = 0
    total_in_queue = 0

    for t in range(work_time_hours):
        if random.random() < lambda_per_hour:
            post += 1

            if len(queue) < queue_capacity:
                queue.append(t)
            else:
                otk += 1

        for i in range(num_channels):
            if busy_channels[i] <= 0 and queue:
                queue.pop(0)
                service_time = random.expovariate(1 / mean_service_hours_list[i])
                busy_channels[i] = max(1, int(service_time))
                obsl += 1

        for i in range(num_channels):
            if busy_channels[i] > 0:
                busy_channels[i] -= 1

        current_queue = len(queue)
        current_system = current_queue + sum(1 for ch in busy_channels if ch > 0)
        total_in_system += current_system
        total_in_queue += current_queue

    P_otk = otk / post if post > 0 else 0
    Q = 1 - P_otk
    A = obsl / (work_time_hours / 24)

    avg_in_system = total_in_system / work_time_hours
    avg_in_queue = total_in_queue / work_time_hours

    return {
        'post': post, 'obsl': obsl, 'otk': otk,
        'P_otk': P_otk, 'Q': Q, 'A': A,
        'L_system': avg_in_system, 'L_queue': avg_in_queue
    }


mean_service_hours_list = [10, 12, 14]

result_diff = simulate_smo_different_mu(3, queue_capacity_3, work_time_hours_3,
                                        lambda_per_hour_3, mean_service_hours_list)

print(f"Разные интенсивности обслуживания:")
print(f"  Средние времена обслуживания: {mean_service_hours_list} часов")
print(f"  Поступило: {result_diff['post']} мех.")
print(f"  Обслужено: {result_diff['obsl']} мех.")
print(f"  Отказов: {result_diff['otk']} мех.")
print(f"  P_отк: {result_diff['P_otk']:.4f}")
print(f"  Q: {result_diff['Q']:.4f}")
print(f"  A: {result_diff['A']:.4f} мех./сут")
print(f"  L (среднее в системе): {result_diff['L_system']:.4f} мех.")
print(f"  L_оч (среднее в очереди): {result_diff['L_queue']:.4f} мех.")

print(f"\nСравнение с одинаковыми интенсивностями:")
print(f"{'Характеристика':<30} {'Одинаковые μ':<15} {'Разные μ':<15} {'Разница':<10}")
print("-" * 70)
print(f"{'P_отк':<30} {avg_P_otk:<15.4f} {result_diff['P_otk']:<15.4f} {abs(avg_P_otk - result_diff['P_otk']):<10.4f}")
print(f"{'Q':<30} {avg_Q:<15.4f} {result_diff['Q']:<15.4f} {abs(avg_Q - result_diff['Q']):<10.4f}")
print(f"{'A (мех./сут)':<30} {avg_A:<15.4f} {result_diff['A']:<15.4f} {abs(avg_A - result_diff['A']):<10.4f}")