import random

lambda_ = 0.85  # интенсивность потока (автомобилей в час)
mu = 1 / 1.05  # интенсивность обслуживания (обслуживаний в час)
ro = lambda_ / mu  # коэффициент загрузки

P0 = 1 - ro
P_k = lambda k: (1 - ro) * (ro ** k)

# Характеристики
L_system = ro / (1 - ro)  # среднее число автомобилей в системе
W_system = L_system / lambda_  # средняя продолжительность пребывания в системе (часы)

L_queue = (ro ** 2) / (1 - ro)  # среднее число автомобилей в очереди
W_queue = L_queue / lambda_  # средняя продолжительность пребывания в очереди (часы)

theory = {
    'ro': ro,
    'P0': P0,
    'L_system': L_system,
    'W_system': W_system,
    'L_queue': L_queue,
    'W_queue': W_queue
}

print("Теоретический расчет:")
print(f"Коэффициент загрузки (ρ): {theory['ro']:.4f}")
print(f"Вероятность простоя системы (P0): {theory['P0']:.4f}")
print(f"Вероятность, что в системе 1 автомобиль: {P_k(1):.4f}")
print(f"Вероятность, что в системе 2 автомобиля: {P_k(2):.4f}")
print(f"Вероятность, что в системе 3 автомобиля: {P_k(3):.4f}")
print(f"Вероятность, что в системе 4 автомобиля: {P_k(4):.4f}")
print(f"Вероятность, что в системе ≥5 автомобилей: {ro ** 5:.4f}")

print(f"\nСреднее число автомобилей в системе (L): {theory['L_system']:.4f}")
print(f"Средняя продолжительность пребывания в системе (W): {theory['W_system']:.2f} часа")
print(f"Среднее число автомобилей в очереди (L_оч): {theory['L_queue']:.4f}")
print(f"Средняя продолжительность пребывания в очереди (W_оч): {theory['W_queue']:.2f} часа")

print("Статистическое моделирование:")

simulation_results = []
work_time_minutes = 5000
num_simulations = 50
mean_service_time = 65  # 1 час 5 минут

for sim in range(num_simulations):
    sm_t_obs = 0  # всего минут на обслуживание
    post = 0  # прибыло машин
    obsl = 0  # обслужено машин

    total_cars_in_system = 0  # сумма автомобилей в системе по всем минутам
    total_cars_in_queue = 0  # сумма автомобилей в очереди по всем минутам
    total_wait_time = 0  # общее время ожидания всех автомобилей

    arrival_times = []  # время прихода автомобилей (в минутах)
    service_start_times = []  # время начала обслуживания

    queue = 0  # текущая длина очереди
    service_time_left = 0  # время до окончания текущего обслуживания
    is_busy = False  # занят ли пост

    for t in range(work_time_minutes):
        # Моделирование поступления заявок
        t1 = random.randint(1, 1200)
        if 0 <= t1 <= 17:  # интенсивность 0.85 заявки в час = 17/1200 заявки в минуту
            post += 1
            arrival_times.append(t)
            queue += 1

        if not is_busy and queue > 0:  # Начинаем новое обслуживание
            is_busy = True
            # Берем первый автомобиль из очереди
            arrival_time = arrival_times.pop(0)  # время его прихода
            wait_time = t - arrival_time  # сколько он ждал
            total_wait_time += wait_time

            service_time_left = random.expovariate(1 / mean_service_time)
            service_time_left = max(1, int(service_time_left))
            queue -= 1
            obsl += 1

        # Учет времени в системе и очереди
        total_cars_in_system += (1 if is_busy else 0) + queue
        total_cars_in_queue += queue

        # Учет времени обслуживания
        if is_busy:
            sm_t_obs += 1
            service_time_left -= 1
            if service_time_left <= 0:
                is_busy = False

    avg_cars_in_system = total_cars_in_system / work_time_minutes
    avg_cars_in_queue = total_cars_in_queue / work_time_minutes
    avg_wait_time = total_wait_time / obsl if obsl > 0 else 0

    simulation_results.append({
        'sm_t_obs': sm_t_obs, 'post': post, 'obsl': obsl,
        'avg_cars_in_system': avg_cars_in_system,
        'avg_cars_in_queue': avg_cars_in_queue,
        'avg_wait_time': avg_wait_time
    })

# Средние значения по 50 повторениям
avg_sm_t_obs = sum(r['sm_t_obs'] for r in simulation_results) / num_simulations
avg_post = sum(r['post'] for r in simulation_results) / num_simulations
avg_obsl = sum(r['obsl'] for r in simulation_results) / num_simulations
avg_cars_in_system = sum(r['avg_cars_in_system'] for r in simulation_results) / num_simulations
avg_cars_in_queue = sum(r['avg_cars_in_queue'] for r in simulation_results) / num_simulations
avg_wait_time = sum(r['avg_wait_time'] for r in simulation_results) / num_simulations

# Расчет времени пребывания в системе
# W_system = W_queue + время обслуживания
avg_service_time = avg_sm_t_obs / avg_obsl if avg_obsl > 0 else 0
avg_system_time = avg_wait_time + avg_service_time

print(f"\nРезультаты 50 повторений по 5000 минут:")
print(f"Среднее число прибывших машин: {avg_post:.2f}")
print(f"Среднее число обслуженных машин: {avg_obsl:.2f}")
print(f"Среднее время обслуживания (мин): {avg_sm_t_obs / avg_obsl if avg_obsl > 0 else 0:.2f}")

print(f"\nСтатистические оценки характеристик:")
print(f"  L (среднее число машин в системе): {avg_cars_in_system:.4f}")
print(f"  L_оч (среднее число машин в очереди): {avg_cars_in_queue:.4f}")
print(f"  W (среднее время в системе): {avg_system_time / 60:.2f} часа")
print(f"  W_оч (среднее время в очереди): {avg_wait_time / 60:.2f} часа")

# сравнение теории и эксперимента
print("Сравнение теоретических и экспереминтальных результатов:")
print(f"\n1. Среднее число автомобилей в системе:")
print(f"   Теоретическое L: {theory['L_system']:.4f}")
print(f"   Экспериментальное L: {avg_cars_in_system:.4f}")
print(f"   Относительная погрешность: {abs(theory['L_system'] - avg_cars_in_system) / theory['L_system'] * 100:.1f}%")

print(f"\n2. Среднее число автомобилей в очереди:")
print(f"   Теоретическое L_оч: {theory['L_queue']:.4f}")
print(f"   Экспериментальное L_оч: {avg_cars_in_queue:.4f}")
print(f"   Относительная погрешность: {abs(theory['L_queue'] - avg_cars_in_queue) / theory['L_queue'] * 100:.1f}%")

print(f"\n3. Средняя продолжительность пребывания в системе:")
print(f"   Теоретическое W: {theory['W_system']:.2f} часа")
print(f"   Экспериментальное W: {avg_system_time / 60:.2f} часа")
print(f"   Относительная погрешность: {abs(theory['W_system'] - avg_system_time / 60) / theory['W_system'] * 100:.1f}%")

print(f"\n4. Средняя продолжительность пребывания в очереди:")
print(f"   Теоретическое W_оч: {theory['W_queue']:.2f} часа")
print(f"   Экспериментальное W_оч: {avg_wait_time / 60:.2f} часа")
print(f"   Относительная погрешность: {abs(theory['W_queue'] - avg_wait_time / 60) / theory['W_queue'] * 100:.1f}%")

print(f"\n5. Вероятность простоя системы:")
print(f"   Теоретическая P0: {theory['P0']:.4f}")
print(f"   Экспериментальная оценка: {1 - (avg_sm_t_obs / work_time_minutes):.4f}")