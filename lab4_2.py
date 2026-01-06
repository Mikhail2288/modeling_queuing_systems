import random

lambda_ = 0.85  # интенсивность потока (автомобилей в час)
mu = 1 / 1.05  # интенсивность обслуживания (обслуживаний в час)
ro = lambda_ / mu  # коэффициент загрузки
n = 3  # максимальная длина очереди

# Финальные вероятности
P0 = 1 / sum(ro ** k for k in range(n + 2))
P = [P0 * ro ** k for k in range(n + 2)]

# Вероятностные характеристики
Potk = P[-1]  # вероятность отказа
Q = 1 - Potk  # относительная пропускная способность
A = lambda_ * Q  # абсолютная пропускная способность

L_system = sum(k * P[k] for k in range(n + 2)) # Среднее число заявок в системе

L_queue = sum((k - 1) * P[k] for k in range(2, n + 2)) # Среднее число заявок в очереди

theory = {
    'ro': ro,
    'P': P,
    'Potk': Potk,
    'Q': Q,
    'A': A,
    'L_system': L_system,
    'L_queue': L_queue
}

print("Теоретический расчет:")
print(f"Коэффициент загрузки (ρ): {theory['ro']:.4f}")
print(f"\nФинальные вероятности:")
for k in range(n + 2):
    print(f"  P{k} (в системе {k} машин): {theory['P'][k]:.4f}")
print(f"\nВероятность отказа (P_отк): {theory['Potk']:.4f}")
print(f"Относительная пропускная способность (Q): {theory['Q']:.4f}")
print(f"Абсолютная пропускная способность (A): {theory['A']:.4f} авт./час")
print(f"Среднее число машин в системе (L): {theory['L_system']:.4f}")
print(f"Среднее число машин в очереди (L_оч): {theory['L_queue']:.4f}")

print("Статистическое моделирование:")

simulation_results = []
work_time_minutes = 5000
num_simulations = 50
mean_service_time = 65  # 1 час 5 минут

for sim in range(num_simulations):
    t_och1, t_och2, t_och3 = 0, 0, 0  # время с 1, 2, 3 машинами в очереди
    sm_t_obs = 0  # всего минут на обслуживание
    post = 0  # прибыло машин
    otk = 0  # отказов
    obsl = 0  # обслужено машин

    queue = 0  # текущая длина очереди (0-3)
    service_time_left = 0  # время до окончания текущего обслуживания
    is_busy = False  # занят ли пост

    for t in range(work_time_minutes):
        # Моделирование поступления заявок
        t1 = random.randint(1, 1200)
        if 0 <= t1 <= 17:  # интенсивность 0.85 заявки в час = 17/1200 заявки в минуту
            post += 1

            if queue < 3:  # есть место в очереди
                queue += 1
            else:  # очередь полная
                otk += 1

        # Обслуживание
        if not is_busy and queue > 0: # Начинаем новое обслуживание
            is_busy = True
            service_time_left = random.expovariate(1 / mean_service_time)
            service_time_left = max(1, int(service_time_left))
            queue -= 1
            obsl += 1

        # Учет времени в очередях
        if queue == 1:
            t_och1 += 1
        elif queue == 2:
            t_och2 += 1
        elif queue == 3:
            t_och3 += 1

        # Учет времени обслуживания
        if is_busy:
            sm_t_obs += 1
            service_time_left -= 1
            if service_time_left <= 0:
                is_busy = False

    # Сохранение результатов одного опыта
    simulation_results.append({
        't_och1': t_och1,
        't_och2': t_och2,
        't_och3': t_och3,
        'sm_t_obs': sm_t_obs,
        'post': post,
        'otk': otk,
        'obsl': obsl
    })

# Средние значения по 50 повторения
avg_t_och1 = sum(r['t_och1'] for r in simulation_results) / num_simulations
avg_t_och2 = sum(r['t_och2'] for r in simulation_results) / num_simulations
avg_t_och3 = sum(r['t_och3'] for r in simulation_results) / num_simulations
avg_sm_t_obs = sum(r['sm_t_obs'] for r in simulation_results) / num_simulations
avg_post = sum(r['post'] for r in simulation_results) / num_simulations
avg_otk = sum(r['otk'] for r in simulation_results) / num_simulations
avg_obsl = sum(r['obsl'] for r in simulation_results) / num_simulations

# Вероятностные характеристики
avg_Potk = avg_otk / avg_post if avg_post > 0 else 0
avg_Q = 1 - avg_Potk
avg_A = (avg_obsl * 60) / work_time_minutes  # авт./час

# Вероятности состояний очереди
total_time = work_time_minutes
P_och0 = (total_time - (avg_t_och1 + avg_t_och2 + avg_t_och3)) / total_time
P_och1 = avg_t_och1 / total_time
P_och2 = avg_t_och2 / total_time
P_och3 = avg_t_och3 / total_time

# Среднее число машин в очереди
avg_L_queue = (1 * avg_t_och1 + 2 * avg_t_och2 + 3 * avg_t_och3) / total_time

print(f"\nРезультаты 50 повторений по 5000 минут:")
print(f"Среднее число прибывших машин: {avg_post:.2f}")
print(f"Среднее число обслуженных машин: {avg_obsl:.2f}")
print(f"Среднее число отказов: {avg_otk:.2f}")
print(f"Среднее время обслуживания (мин): {avg_sm_t_obs / avg_obsl if avg_obsl > 0 else 0:.2f}")

print(f"\nВремя с разной длиной очереди (мин):")
print(f"  С 1 машиной в очереди: {avg_t_och1:.2f} ({P_och1 * 100:.1f}%)")
print(f"  С 2 машинами в очереди: {avg_t_och2:.2f} ({P_och2 * 100:.1f}%)")
print(f"  С 3 машинами в очереди: {avg_t_och3:.2f} ({P_och3 * 100:.1f}%)")
print(f"  Без очереди: {P_och0 * 100:.1f}%")

print(f"\nСтатистические оценки характеристик:")
print(f"  P_отк (стат): {avg_Potk:.4f}")
print(f"  Q (стат): {avg_Q:.4f}")
print(f"  A (стат): {avg_A:.4f} авт./час")
print(f"  L_оч (стат): {avg_L_queue:.4f}")

# сравнение теории и эксперимента
print("Сравнение теоретических и экспереминтальных результатов:")
print(f"\n1. Вероятность отказа:")
print(f"   Теоретическая: {theory['Potk']:.4f}")
print(f"   Экспериментальная: {avg_Potk:.4f}")
print(f"   Отклонение: {abs(theory['Potk'] - avg_Potk):.4f}")

print(f"\n2. Пропускная способность:")
print(f"   Теоретическая A: {theory['A']:.4f} авт./час")
print(f"   Экспериментальная A: {avg_A:.4f} авт./час")
print(f"   Относительная погрешность: {abs(theory['A'] - avg_A) / theory['A'] * 100:.1f}%")

print(f"\n3. Очередь:")
print(f"   Теоретическая L_оч: {theory['L_queue']:.4f}")
print(f"   Экспериментальная L_оч: {avg_L_queue:.4f}")