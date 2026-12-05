from pathlib import Path
import random
import time
import click
import matplotlib.pyplot as plt

data = {
    'start': 3,
    'end': 25,
    'step': 1,
    'trials': 25,
    'w_min': 1,
    'w_max': 100,
    'v_min': 1,
    'v_max': 100,
    'val_min': 1,
    'val_max': 1000,
    'cap_ratio': 0.5,
    'seed': 0,
}

#Тип предмета задаётся кортежем; формат значений (weight, volume, value)
ItemTuple = tuple[int, int, int]


def show_menu():
    click.clear()
    click.secho("=== Задача о рюкзаке ===", bold=True)
    click.echo("\t\t<Меню>")
    click.echo("1. Текущие параметры")
    click.echo("2. Ввод параметров")
    click.echo("3. Расчёт")
    click.echo("4. Выход")
    click.echo("=========================================")

def show_data():
    click.clear()
    click.secho("\t\t<Текущие параметры>", bold=True)
    names = {
        'start': 'Начальное число предметов (n_min)',
        'end': 'Конечное число предметов (n_max)',
        'step': 'Шаг изменения числа предметов',
        'trials': 'Число прогонов для усреднения',
        'w_min': 'Минимальный вес предмета',
        'w_max': 'Максимальный вес предмета',
        'v_min': 'Минимальный объём предмета',
        'v_max': 'Максимальный объём предмета',
        'val_min': 'Минимальная ценность предмета',
        'val_max': 'Максимальная ценность предмета',
        'cap_ratio': 'Доля вместимости рюкзака (0...1)',
        'seed': 'Начальное зерно генератора (seed)',
    }
    for key, name in names.items():
        click.echo(f"{name}:\t{data[key]}")
    click.echo("-" * 45)

def input_data():
    click.clear()
    click.secho("--- ВВОД ПАРАМЕТРОВ ---", bold=True)
    click.echo("<ENTER без ввода значения — оставить текущее>\n")

    while True:
        new_start = click.prompt("Начальное число предметов (start), int", default=data['start'], type=click.IntRange(min=1))
        new_end = click.prompt("Конечное число предметов (end), int", default=data['end'], type=click.IntRange(min=1))
        if new_end >= new_start:
            break
        click.secho("end должно быть больше или равно start")

    new_step = click.prompt("Шаг изменения n (step), int", default=data['step'], type=click.IntRange(min=1))
    new_trials = click.prompt("Число прогонов для усреднения (trials), int", default=data['trials'], type=click.IntRange(min=1))

    while True:
        new_w_min = click.prompt("Минимальный вес (w_min), int", default=data['w_min'], type=click.IntRange(min=1))
        new_w_max = click.prompt("Максимальный вес (w_max), int", default=data['w_max'], type=click.IntRange(min=1))
        if new_w_max >= new_w_min:
            break
        click.secho("w_max должно быть больше или равно w_min")

    while True:
        new_v_min = click.prompt("Минимальный объём (v_min), int", default=data['v_min'], type=click.IntRange(min=1))
        new_v_max = click.prompt("Максимальный объём (v_max), int", default=data['v_max'], type=click.IntRange(min=1))
        if new_v_max >= new_v_min:
            break
        click.secho("v_max должно быть больше или равно v_min")

    while True:
        new_val_min = click.prompt("Минимальная ценность (val_min), int", default=data['val_min'], type=click.IntRange(min=1))
        new_val_max = click.prompt("Максимальная ценность (val_max), int", default=data['val_max'], type=click.IntRange(min=1))
        if new_val_max >= new_val_min:
            break
        click.secho("val_max должно быть больше или равно val_min")

    new_cap = click.prompt(
        "Доля вместимости рюкзака (cap_ratio), float",
        default=data['cap_ratio'],
        type=click.FloatRange(min=0.05, max=0.95),
    )
    new_seed = click.prompt("Базовое зерно генератора (seed), int", default=data['seed'], type=int)

    data['start'], data['end'], data['step'], data['trials'] = new_start, new_end, new_step, new_trials
    data['w_min'], data['w_max'] = new_w_min, new_w_max
    data['v_min'], data['v_max'] = new_v_min, new_v_max
    data['val_min'], data['val_max'] = new_val_min, new_val_max
    data['cap_ratio'], data['seed'] = new_cap, new_seed

    click.secho("\n<Данные обновлены>")

def gen_items(n, seed):
    rng = random.Random(seed)
    items: list[ItemTuple] = [
        (
            rng.randint(data['w_min'], data['w_max']),
            rng.randint(data['v_min'], data['v_max']),
            rng.randint(data['val_min'], data['val_max']),
        )
        for i in range(n)
    ]
    max_w = max(1, int(sum(w for w, i, i in items) * data['cap_ratio']))
    max_V = max(1, int(sum(v for j, v, j in items) * data['cap_ratio']))
    return items, max_w, max_V

def default(items, max_w, max_v):
    sort_it = sorted(items, key=lambda x: x[0] + x[1], reverse=True)
    n = len(sort_it)
    best_val = 0

    def cutoff(idx, cur_w, cur_v, cur_val):
        nonlocal best_val
        if cur_val > best_val:
            best_val = cur_val
        if idx == n:
            return

        w, v, val = sort_it[idx]
        if cur_w + w <= max_w and cur_v + v <= max_v:
            cutoff(idx + 1, cur_w + w, cur_v + v, cur_val + val)
        cutoff(idx + 1, cur_w, cur_v, cur_val)

    cutoff(0, 0, 0, 0)
    return best_val

def greed(items: list[ItemTuple], max_w: int, max_v: int) -> int:
    sort_it = sorted(
        items,
        key=lambda x: x[2] / ((x[0] / max_w) + (x[1] / max_v)),
        reverse=True,
    )
    cur_w, cur_v, total_val = 0, 0, 0
    for w, v, val in sort_it:
        if cur_w + w <= max_w and cur_v + v <= max_v:
            cur_w += w
            cur_v += v
            total_val += val
    return total_val

def greed_mod(items: list[ItemTuple], max_w: int, max_v: int) -> int:
    greedy_val = greed(items, max_w, max_v)

    fitting_indices = [
        i for i, (w, v, _) in enumerate(items) if w <= max_w and v <= max_v
    ]
    if not fitting_indices:
        return greedy_val

    best_idx = max(fitting_indices, key=lambda i: items[i][2])
    cur_w, cur_v, single_plus_val = items[best_idx]

    remaining = [item for i, item in enumerate(items) if i != best_idx]
    remaining.sort(
        key=lambda x: x[2] / ((x[0] / max_w) + (x[1] / max_v)),
        reverse=True,
    )

    for w, v, val in remaining:
        if cur_w + w <= max_w and cur_v + v <= max_v:
            cur_w += w
            cur_v += v
            single_plus_val += val

    return max(greedy_val, single_plus_val)

def save_res(rows: list[dict], folder: Path):
    ns = [r['n'] for r in rows]
    err_g = [r['err_g_p'] for r in rows]
    err_m = [r['err_mod_p'] for r in rows]
    t_def = [r['t_def_ms'] for r in rows]
    t_g = [r['t_g_ms'] for r in rows]
    t_m = [r['t_mod_ms'] for r in rows]

    fig1, ax1 = plt.subplots(figsize=(8, 5))
    ax1.plot(ns, err_g, marker='o', label='Жадный алгоритм')
    ax1.plot(ns, err_m, marker='s', label='Модифицированный жадный алгоритм')
    ax1.set(xlabel='Число предметов (n)', ylabel='Средняя погрешность (%)',
            title='Сравнение точности алгоритмов')
    ax1.grid(alpha=0.3)
    ax1.legend()
    fig1.tight_layout()
    fig1.savefig(folder / 'accuracy.png', dpi=150)
    plt.close(fig1)

    fig2, ax2 = plt.subplots(figsize=(8, 5))
    ax2.plot(ns, t_def, marker='o', color='crimson', label='Полный перебор')
    ax2.plot(ns, t_g, marker='s', color='teal', label='Жадный алгоритм')
    ax2.plot(ns, t_m, marker='^', linestyle='--', color='darkorange', label='Модифицированный жадный')
    ax2.set(xlabel='Число предметов (n)', ylabel='Среднее время работы (мс)',
            title='Зависимость времени расчёта от размерности задачи')
    ax2.grid(alpha=0.3)
    ax2.legend()
    fig2.tight_layout()
    fig2.savefig(folder / 'time.png', dpi=150)
    plt.close(fig2)

def run_calc():
    click.clear()
    click.secho("Расчёт", bold=True)
    folder = Path(__file__).resolve().parent / 'res'
    folder.mkdir(parents=True, exist_ok=True)

    header = (
        f"{'n':>4} | {'T_def (мс)':>12} | {'T_gr (мс)':>13} | {'T_gr_m (мс)':>10} | "
        f"{'Погр. жадн. (%)':>15} | {'Погр. мод.жадн. (%)':>15}"
    )
    click.echo("\n" + header)
    click.echo("-" * len(header))
    res = []
    trials = data['trials']

    for n in range(data['start'], data['end'] + 1, data['step']):
        t_defact_sum, t_geedy_sum, t_mod_sum = 0.0, 0.0, 0.0
        err_greedy_sum, err_mod_sum = 0.0, 0.0

        for t in range(trials):
            items, max_w, max_v = gen_items(n, seed=data['seed'] + n * 1000 + t)

            t0 = time.perf_counter()
            exact_val = default(items, max_w, max_v)
            t_defact_sum += (time.perf_counter() - t0) * 1000

            t0 = time.perf_counter()
            greedy_val = greed(items, max_w, max_v)
            t_geedy_sum += (time.perf_counter() - t0) * 1000

            t0 = time.perf_counter()
            mod_val = greed_mod(items, max_w, max_v)
            t_mod_sum += (time.perf_counter() - t0) * 1000

            if exact_val > 0:
                err_greedy_sum += ((exact_val - greedy_val) / exact_val) * 100
                err_mod_sum += ((exact_val - mod_val) / exact_val) * 100

        row = {
            'n': n,
            't_def_ms': round(t_defact_sum / trials, 4),
            't_g_ms': round(t_geedy_sum / trials, 4),
            't_mod_ms': round(t_mod_sum / trials, 4),
            'err_g_p': round(err_greedy_sum / trials, 4),
            'err_mod_p': round(err_mod_sum / trials, 4),
        }
        res.append(row)

        click.echo(
            f"{n:>4} | {row['t_def_ms']:>12.4f} | {row['t_g_ms']:>13.4f} | {row['t_mod_ms']:>11.4f} | "
            f"{row['err_g_p']:>14.4f}% | {row['err_mod_p']:>15.4f}%"
        )

    if res:
        save_res(res, folder)
        click.secho(f"\nРасчёт завершён")
        
@click.command()
def main():
    click.clear()
    while True:
        show_menu()
        choice = click.prompt("<Ввод>", type=click.Choice(['1', '2', '3', '4']), show_choices=False)
        if choice == '1':
            show_data()
            input("<ENTER для возврата в меню>")
        elif choice == '2':
            input_data()
            input("<ENTER для возврата в меню>")
        elif choice == '3':
            run_calc()
            input("<ENTER для возврата в меню>")
        else:
            click.secho("\nРабота программы завершена")
            break

if __name__ == '__main__':
    main()
