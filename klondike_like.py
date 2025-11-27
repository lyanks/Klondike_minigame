"""
Adventure-economy game module for the world of Velaris.

This module implements the full game logic for a trading adventure where the
player travels between cities, buys and sells items, manages inventory, and
attempts to earn enough money to free a wrongly imprisoned relative.
"""

import random
import math


def read_cities(filename: str = 'cities_velaris.csv') -> dict[tuple, tuple]:
    """
    Reads csv file with a structure
    city,population,lat,lon,region_climate,gdp_type,description
    forms a dictionary with all the cities and their properties

    :param filename: str, name of the file with cities info, default = 'cities_velaris.csv'
    :return: dictionary with structure:
    (lat,lon):city,population,region_climate,gdp_type,description.

#     >>> read_cities()[(44.9083, 17.0675)]
#     ('Лавірон', 58100, 'Східні Пагорби, континентальний клімат', \
# 'Адміністративний центр', 'Столиця регіону Східні Пагорби')
#     >>> len(read_cities()) == 250
#     True
    """
    with open(filename, 'r', encoding='utf-8') as cities_file:
        cities_file.readline()
        cities_data = {}
        for line in cities_file:
            line = line.strip('\n.').split(',')
            city, population, lat, lon, *region_climate, gdp_type, \
                description = line

            region_climate = ','.join(region_climate).strip('"')
            # is_admin_center = admin_center == 'yes'
            cities_data[(float(lat), float(lon))] = city, int(population), region_climate, \
                gdp_type, description
    return cities_data


def city_choice(cities_dict: dict) -> dict:
    """
    Chooses 1 city from a given dictionary, returns its properties
    :param cities_dict: dict with all cities in the country
    :return: dict with keys: (city,population,coordinates,region_climate,
                            gdp_type,description)
    # >>> cities = read_cities()
    # >>> city = city_choice(cities)
    # >>> city['coordinates'] in cities
    # True
    """
    cities_list = list(cities_dict.keys())
    current_city_co = random.choice(cities_list)
    name, population, region_climate, gdp_type, description = cities_dict[current_city_co]
    city_stat = {"coordinates": current_city_co, 'name': name, 'population': population,
                 'region_climate': region_climate, 'gdp_type': gdp_type, 'description': description}
    return city_stat


def determine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> int:
    """
    Converts coordinates to radians and measures the distance by formula
    a = sin²((φ₂ – φ₁)/2) + cos(φ₁) * cos(φ₂) * sin²((λ₂ – λ₁)/2)
    c = 2 * atan2( √a, √(1−a) )

    :param lat1: float, 1-st place's distance north or south of the equator
    :param lon1: float, distance 1 east or west of the prime meridian
    :param lat2: float, 2-nd place's distance north or south of the equator
    :param lon2: float, distance 2 east or west of the prime meridian
    :return: int, the approximate distance of the trip
    # >>> determine_distance(44.3497,16.7431,45.5653,15.4286)
    # 170
    """
    radius = 6371  # радіус Землі в км

    # x * pi / 180
    lat1, lon1 = math.radians(lat1), math.radians(lon1)
    lat2, lon2 = math.radians(lat2), math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    # a = sin²((φ₂ – φ₁)/2) + cos(φ₁) * cos(φ₂) * sin²((λ₂ – λ₁)/2)
    # c = 2 * atan2( √a, √(1−a) )

    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return round(radius * c)


def read_items(filename: str = 'items_velaris.csv') -> dict:
    """
    Reads csv file with a structure
    name,base_price,rarity,specialization,feature
    forms a dictionary with all the items and their properties

    :param filename: str, name of the file with items info
    :return: dict, with structure:
    name:base_price,rarity,specialization,feature
    # >>> read_items().get('Багаторазова Сітка для Ловлі')
    # (20, 'Common', 'Рибальство', 'inventory+1')
    # >>> len(read_items())
    # 47
    """
    with open(filename, 'r', encoding='utf-8') as items_file:
        items_dict = {}
        items_file.readline()
        for line in items_file:
            line = line.strip().split(',')
            name, base_price, rarity, specialization, feature = line
            items_dict[name] = int(base_price), rarity, specialization, feature
    return items_dict


def item_stat(name: str, base_price: int, feature: str, specialization: bool,
              inventory_count: bool | int = False) -> dict:
    """
    Forms a dictionary for an item: name,defined price,quantity,price range,feature

    :param name: str, name of the item
    :param base_price: the default price for an item
    :param feature: str, the special bonus of an item
    :param specialization: bool, True if the region specialization
    matches the item specialization
    :param inventory_count: None|int, default = False, if the item is for sale, not to buy
    :return: dict, containing item's name,defined price,quantity,price range,feature
    # >>> i = item_stat("Терези Точного Зважування", 15, 'barter+5', False)
    # >>> i['price_variety']
    # (5.4, 24.8)
    # >>> set(i.keys()) == {'name', 'price', 'quantity', 'price_variety', 'feature'}
    # True
    # >>> i['price_variety'][0] <= i['price'] <= i['price_variety'][1]
    # True
    """
    k = inventory_count if inventory_count else 20
    quantity = random.randint(1, k)
    price = define_price(base_price, quantity, specialization)
    price_range = define_price_range(base_price)
    return {
        'name': name,
        'price': price,
        'quantity': quantity,
        'price_variety': price_range,
        'feature': feature
    }


def item_choice(items_with_rarity: list[tuple[str, str, str]], specialization: str) -> str|None:
    """
    From a list of item tuples(item_name, rariry, specialization) chooses
    one item, based on its rarity and specialization.

    :param items_with_rarity: list of tuples, (item_name, rarity)
    :param specialization: str, typpe of district
    :return: str, a randomly selected item
#     >>> res = item_choice([('Магічний Кинджал Купця', 'Rare', 'Торгівля'),\
# ("Мотузка для Випасу Худоби",\
# 'Common', 'Тваринництво'), ('Шкіряний Фартух', 'Uncommon', 'Ремесла')], 'Торгівля')
#     >>> res in ['Магічний Кинджал Купця', 'Мотузка для Випасу Худоби', 'Шкіряний Фартух']
#     True
#     >>> item_choice([('Пляшка Sprite', 'Common', 'Напої')], '')
#     'Пляшка Sprite'
    """
    rarity_chance = {
        "Common": 10,
        "Uncommon": 5,
        "Rare": 2,
        "Legendary": 1
    }
    if not items_with_rarity:
        return None
    names = []
    weights = []
    for nm, rar, sp in items_with_rarity:
        names.append(nm)
        f = 10 if sp == specialization and specialization != 'Адміністративний центр' else 1
        weights.append(rarity_chance[rar] * f)

    a = random.choices(names, weights=weights, k=1)[0]
    return a


def form_market_buy(item_dict: dict, district: str, inventory: list) -> dict:
    """
    Forms a market with 2-4 randomly selected items for a player to buy
    and randomly selected item from the inventory to sell.

    :param district: str, the current district where player is located
    :param item_dict: The dictionary with all items in the game
    :param inventory: the items in players inventory
    :return: dict: representing item that is available to buy for a player
    # >>> buy = form_market_buy(read_items(), 'Виноробство', [('Пляшка Sprite', 1), \
    # ("Тризубець Посейдона", 2), ('Виноградний Прес', 1)])
    # >>> isinstance(buy, dict)
    # True
    # >>> set(buy.keys()) == {'name', 'price', 'quantity', 'price_variety', 'feature'}
    # True
    # >>> 1 <= buy['quantity'] <= 2
    # True
    """

    inventory_items = [(name, item_dict[name][1], item_dict[name][2]) for name, _ in inventory if name is not None]

    buy_name = item_choice(inventory_items, district)
    if buy_name is None:
        return None

    count = next(cnt for (nm, cnt) in inventory if nm == buy_name)
    base_price, _, specialization, feature = item_dict[buy_name]

    region = specialization == district
    buy_item_stat = item_stat(buy_name, base_price, feature, region, count)

    return buy_item_stat


def form_market_sell(item_dict: dict, district: str, bought: str) -> list[dict]:
    """
    Forms a market with 2-4 randomly selected items for a player to buy
    and randomly selected item from the inventory to sell.

    :param district: str, the current district where player is located
    :param item_dict: The dictionary with all items in the game
    :param bought: the items player sells to market, thus can't buy
    :return: list od dictionaries: representing items that are available for sale for a player
    # >>> sell = form_market_sell(read_items(), 'Виноробство', 'Виноградний Прес')
    # >>> isinstance(sell, list)
    # True
    # >>> set(sell[0].keys()) == {'name', 'price', 'quantity', 'price_variety', 'feature'}
    # True
    # >>> 1 <= sell[1]['quantity'] <= 20
    True
    """
    # список з предметів які можна виставити на ринок
    all_items = [(name, item_dict[name][1], item_dict[name][2])
                 for name in item_dict.keys() if name != bought]
    sell_items = []

    for _ in range(random.randint(2, 4)):
        sell_name = item_choice(all_items, district)
        base_price, _, specialization, feature = item_dict[sell_name]
        region = specialization == district

        sell_item_stat = item_stat(sell_name, base_price, feature, region)
        sell_items.append(sell_item_stat)

        all_items = [item for item in all_items if item[0] != sell_name]
    return sell_items


def define_price(base_price: int, quantity: int, same_region: bool = False) -> float:
    """
    Randomizes price dependind on
    quantity of items on the market(up to +90% -50%)
    the region specialization (-20%)
    random fartor (+-10%)

    Формула попиту, залежна від ціни Q = a - b * P
    Q — обсяг попиту. P — ціна товару. a — максимальний обсяг попиту. b > 0 — коефіцієнт.
правила
    :param base_price: the original price of the item
    :param quantity: the number of items on the market
    :param same_region: bool, determines if the region
    specializes in producing this item
    :return: tuple, the new price, rounded to 1 digit
    # >>> 2.7 <= define_price(6, 20) <= 3.3
    # True
    """
    demand_f = max(0.5, (16 - quantity) / 10)  # нормальна к-сть = 11

    region_f = 0.8 if same_region else 1

    random_f = random.uniform(0.9, 1.1)

    final_price = base_price * demand_f * region_f * random_f
    return round(final_price, 1)


def define_price_range(base_price: int) -> tuple[float, float]:
    """
    Returns price range depending on the random from func define_price

    :param base_price: the original price of the item
    :return: tuple, the minimum and maximum possible price for the item
    # >>> define_price_range(6)
    # (2.2, 9.9)
    """
    # demand = list(map(lambda quantity: max(0.5, (16 - quantity) / 10), range(1, 21)))
    demand_min = 0.5  # min(demand)
    demand_max = 1.5  # max(demand)

    region_min = 0.8
    region_max = 1

    random_min = 0.9
    random_max = 1.1

    min_price = base_price * demand_min * region_min * random_min
    max_price = base_price * demand_max * region_max * random_max

    return round(min_price, 1), round(max_price, 1)


# ==========================================================================================
def remove_inventory_item(inventory: list, item: str, quantity: int) -> list:
    """

    :param inventory: list of 7 slots: (item_name or None, count)
    :param item: the item player tries to sell
    :param quantity: count of items to sell
    :return: list, changed inventory
    """
    inv = [list(slot) for slot in inventory]

    qty_left = quantity

    total_items = sum(count for name, count in inv if name == item)
    #
    # if total_items < quantity:
    #     return "not enough items", inventory

    for slot in inv:
        if slot[0] == item:
            remove = min(slot[1], qty_left)
            slot[1] -= remove
            qty_left -= remove
            if slot[1] == 0:
                slot[0] = None
        if qty_left == 0:
            break

    full = [(n, c) for n, c in inv if n is not None]
    empty = [(None, 0)] * (len(inv) - len(full))
    new_inventory = full + empty

    return new_inventory


def check_purchase(capital: float, inventory: list, item_name: str,
                   quantity: int, price: float) -> tuple[str, list, float]:
    """
    Checks whether the player can buy an item.
    Args:
        capital: the amount of money player has
        inventory: list of 7 slots: (item_name or None, count)
        each slot can hold max 10 items of the same name
        item can span multiple slots if needed
        item_name: the item player tries to buy
        quantity: the amount of items
        price: the price of an item

    Returns:
        ("accepted", new_inventory) OR ("denied", original_inventory), capital

    # >>> check_purchase(500, [(None, 0), (None, 0)], 'Виноградний Прес', 11, 15)
    # ('accepted', [('Виноградний Прес', 10), ('Виноградний Прес', 1)], 335)
    """
    # MAX_SLOT = 10
    total_cost = round(price * quantity, 1)

    if capital < total_cost:
        return "no_money", inventory, capital

    inv = [list(slot) for slot in inventory]  # slot -> [name, count]
    # inv = inventory.copy()

    qty_left = quantity
    money_spent = 0

    for slot in inv:
        name, count = slot
        if name in [item_name, None] and count < 10:
            free_space = 10 - count
            slot[0] = item_name
            to_add = min(free_space, qty_left)
            slot[1] += to_add
            qty_left -= to_add
            money_spent += to_add * price
            if qty_left == 0:
                break

    if qty_left > 0:
        return "no_space", inventory, capital

    f_inv = [(name, count) for name, count in inv]

    return "accepted", f_inv, capital - money_spent


def market_visit_sell(money: float, inventory: list, gdp_type: str, transaction: bool = False,
                      bought_item: str = '') -> tuple[float, list]:
    """
    Displays the items available for player to buy,
    :param money: float, the current amount of money
    :param inventory: list of tuples representing user's inventory
    :param gdp_type: str, type of city specialization
    :param transaction: bool, True if player already bought an item
    :param bought_item: str, the item player sold previously
    :return: tuple, money and inventory
    """
    all_items = read_items('items_velaris.csv')

    sell_items = form_market_sell(all_items, gdp_type, bought_item)
    while True:
        print('===== ПРОПОЗИЦІЯ =====')
        for item in sell_items:
            i_name = item['name']
            price = item['price']
            pv_min, pv_max = item['price_variety']
            quantity = item['quantity']
            print(
                f'''{i_name}: доступно {quantity} шт. Торговець просить {price}$
                    (ціна на ринку варіюється від {pv_min} до {pv_max}).''')
        if transaction:
            print('Бажаєте придбати товар? (y/n)')
            if not y_n_input():
                break
        if all(i["price"] > money for i in sell_items):
            print("""У вас недостатньо коштів для будь-якої покупки.
Ви програли.""")
            exit()

        print('\nОберіть предмет, який бажаєте купити та введіть його точну назву:')
        items_d = {i['name']: i['quantity'] for i in sell_items}
        choose_item = user_input(list(items_d.keys()))
        print(f'''Ви обрали: {choose_item}
\nТепер оберіть кількість, яку бажаєте купити:''')
        choose_quantity = user_input([str(a) for a in range(1, items_d[choose_item] + 1)])
        choose_price = [i['price'] for i in sell_items if i['name'] == choose_item]
        print(f'''Ваша покупка:
        {choose_item}: {choose_quantity} шт.
        До сплати: {round(int(choose_quantity) * choose_price[0], 1)}$.
\nПідтвердіть операцію(y/n)
        ''')
        if y_n_input():
            status, inventory, money = check_purchase(money, inventory, choose_item,
                                                      int(choose_quantity), choose_price[0])
            if status == 'accepted':
                print('Операція успішна. Дякуємо!\n')
                empty = sum(1 for n, _ in inventory if n is None)
                print(f"Вільних слотів: {empty}")
                print('Ваш інвентар: ')
                print_inventory(inventory, all_items)
                print(f'''Ваша готівка: {money}.
''')
                transaction = True
                for i in sell_items:
                    if i['name'] == choose_item:
                        i['quantity'] -= int(choose_quantity)
            elif status == 'no_space':
                print("Інвентар заповнений. Щоб купити — потрібно викинути предмет.")
                for i, (n, c) in enumerate(inventory):
                    print(i, n, c)

                idx = int(user_input([str(x) for x in range(1, len(inventory) + 1)]))
                inventory[idx] = (None, 0)
                full = [(n, c) for n, c in inventory if n is not None]
                empty = [(None, 0)] * (len(inventory) - len(full))
                inventory = full + empty
                continue

    return money, inventory


def market_visit_buy(money: float, inventory: list, gdp_type: str) -> tuple[float, list, str]|None:
    """
    Displays the items available for player to buy,
    :param money: float, the current amount of money
    :param inventory: list of tuples representing user's inventory
    :param gdp_type: str, type of city specialization
    :param transaction: bool, True if player already bought an item
    :return:
    """
    all_items = read_items('items_velaris.csv')
    while True:
        print('Ваш інвентар: ')
        print_inventory(inventory, all_items)
        print(f'''Ваша готівка: {money}.
    ''')
        buy_item = form_market_buy(all_items, gdp_type, inventory)
        if buy_item is None:
            i_name = ''
            break

        i_name = buy_item['name']
        price = buy_item['price']
        pv_min, pv_max = buy_item['price_variety']
        quantity = buy_item['quantity']
        print(
            f'''===== ПОПИТ =====
    На ринку торговцям сподобалась річ з вашого інвентаря: {i_name}
    Ви можете продати {quantity} шт. Торговці пропонують {price}$
                (ціна на ринку варіюється від {pv_min} до {pv_max}).''')
        print('\nБажаєте продати товар? (y/n)')
        if not y_n_input():
            return None
        print(f'''Предмет на продаж: {i_name}
    \nТепер оберіть кількість, яку бажаєте продати:''')
        choose_quantity = user_input([str(a) for a in range(1, quantity + 1)])
        # if choose_quantity == 'STOP':
        #     return 'STOP'
        print(f'''Ви продаєте:
        {i_name}: {choose_quantity} шт.
        Ви заробите: {round(int(choose_quantity) * price, 1)}$.
    \nПідтвердіть операцію(y/n):
    ''')
        if y_n_input():
            inventory = remove_inventory_item(inventory, i_name, int(choose_quantity))
            money += round(int(choose_quantity) * price,1)
            print('Операція успішна. Дякуємо!')
            empty = sum(1 for n, _ in inventory if n is None)
            print(f"Вільних слотів: {empty}")
            print('Ваш інвентар: ')
            print_inventory(inventory, all_items)
            print(f'''Ваша готівка: {money}.
    ''')
            break
        else:
            continue
    return money, inventory, i_name


def y_n_input() -> bool | str:
    """
    often used input (y/n)
    :return: bool
    """
    operation = user_input(['y', 'n'])
    # if operation == 'STOP':
    #     return operation
    return operation == 'y'


def city_visit(city: dict, next_city_hint: str, money: float,
               inventory: list, visited: list) -> tuple[float, list]:
    """

    :param city: dict, current city stats
    :param next_city_hint: str, the gdp_type of the next city
    :param money: float, the current amount of money
    :param inventory: list of tuples representing user's inventory
    :param visited: list, already visited cities
    :return: tuple, the amount of money, the inventory
    """
    gdp = city["gdp_type"]
    if city['coordinates'] in visited:
        print('''Ти повертаєшся в місто, яке вже знає твій слід.
Місцеві впізнають тебе, і в поглядах читається пам’ять про попередні візити. 
Це місце пам’ятає твої рішення — і тепер чекає на нові.''')
        print('\nНатисніть Enter для продовження:\n')
        user_input([''])
        print(city_greeting(city, next_city_hint))
        print('''Цього разу, опинившись на ринку, ти помічаєш зміни.
Деякі старі торговці зникли, з’явилися нові обличчя.
Твій досвід підказує дивитись уважніше: серед товарів може бути щось варте ризику.''')
        print('\nНатисніть Enter для продовження:\n')
        user_input([''])
    else:
        print('''Ти входиш у місто, де ніколи не був.
Незнайомі вулиці стишують кроки, а погляди місцевих оцінюють мандрівника.
Тут є свої правила, свої можливості, і ти — новий гравець на їх полі.''')
        print('\nНатисніть Enter для продовження:\n')
        user_input([''])
        print(city_greeting(city, next_city_hint))
        print('\nНатисніть Enter для продовження:\n')
        user_input([''])
        print('''Ти без вагань прямуєш на ринок — все вже знайомо.
Ти знаєш, де шукати корисне, де уникати шахраїв і де можна знайти щось справді рідкісне. 
Розкладаєш поглядом прилавки, готовий до нових угод."
    ''')
    buying = market_visit_buy(money, inventory, gdp)
    if buying is None:
        transaction = False
        item_b = ''
    else:
        money, inventory, item_b = buying
        transaction = True
    money, inventory = market_visit_sell(money, inventory, gdp, transaction, item_b)

    return money, inventory


def first_city_visit(city: dict, next_city_hint: str, money: float,
                     inventory: list) -> tuple[float, list] | None:
    """
    :param city: dict, current city stats
    :param next_city_hint: str, the gdp_type of the next city
    :param money: float, the current amount of money
    :param inventory: list of tuples representing user's inventory
    :return: tuple, the amount of money, the inventory by the end of visit

    # >>> city = {'coordinates': (43.8239, 16.8126), 'name': 'Ферран', 'population': 17406,\
    # 'region_climate': 'Східні Пагорби, континентальний клімат', 'gdp_type': 'Рибальство',\
    # 'description': 'Портове рибальське місто'}
    # >>> first_city_visit(city, 'Рибальство', 500, [(None, 0), (None,0)])
    """
    gdp = city["gdp_type"]
    print('''Ти ступаєш у своє перше місто.
Повітря тут пахне шляхами, що ще не пройдені. Попереду — дорога, де кожен вибір матиме ціну.
Вітаємо в стартовій точці твоєї пригоди.

Натисніть Enter для продовження:
''')
    user_input([''])
    print(city_greeting(city, next_city_hint))
    print('\nНатисніть Enter для продовження:\n')
    user_input([''])
    print('''У першу чергу ти вирушаєш на місцевий ринок.
Шум голосів змішується з ароматами спецій, металу й свіжих тканин.
Торговці вигукують пропозиції, намагаючись привернути увагу новоприбулого мандрівника.
Тут є все — для тих, хто готовий платити. Тобі в очі трапляються:
''')
    return market_visit_sell(money, inventory, gdp)


def city_greeting(city: dict, next_city_hint: str) -> str:
    """
    Displays the information about the city
    :param city: dict, current city stats
    :param next_city_hint: str, the gdp_type of the next city
    :return: the current city stat in user-friendly type
    """
    name = city["name"]
    population = city["population"]
    climate = city["region_climate"]
    desc = city["description"]
    text = (f"""
------------------------------------------------------------------------------------

Перед тобою місто {name}.
Це {desc.lower()}.
Місцевість вирізняється умовами регіону: {climate.lower()}.
Населення становить близько {population} людей."

------------------------------------------------------------------------------------
hint: наступне місто, в яке ти будеш прямувати, спеціалізується на: {next_city_hint}
------------------------------------------------------------------------------------)
""")
    return text


def print_inventory(inventory: list, item_dict: dict):
    """
    prints inventory
    :param inventory: inv of the player
    :param item_dict: dict with all items
    :return: prints inventory
    """
    for i, (n, c) in enumerate(inventory):
        if n is None:
            print(f"{i}: [empty]")
        else:
            print(f"{i}: {n} x{c}")


def user_input(current_stops: list) -> str:
    """
    Checks users input
    :param current_stops: list of str, the text programs expects
    :return: str, if it matches stops
    """
    stops = ['exit', 'quit', 'stop', 'вихід', 'стоп']
    while True:
        try:
            inp = input(">>> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("Невірне введення. Спробуйте ще раз.")
            continue

        if inp.lower() in stops:
            return finish_game()
        if inp not in current_stops:
            print("Невірний ввід. Слідкуйте за інструкціями")
            continue

        return inp


def finish_game():
    """
    Displays the final message
    :return:
    """
    print('''Шкода, що ти завершуєш гру.
З тобою було дуже цікаво.

До зустрічі!
P.S. з любов'ю, ♥♥♥♥''')
    exit()


# ==========================================================================================

def main():
    """
    Displays the game
    :return: None
    """
    inventory = [(None, 0)] * 7
    visited_cities = []
    WIN_MONEY = 5000
    MAX_ITEMS = 10
    stop_word = ['exit', 'quit', 'stop', 'вихід', 'стоп']
    user_stat = {"inventory": inventory, "money": 500}

    print('''
------------------------------------------------------------------------------------
Вітаємо у пригодницькій грі "Шлях Веларісу".
Готові вирушити в мандрівку за свободою?
------------------------------------------------------------------------------------
Натисніть Enter для продовження:
''')
    user_input([''])
    print(f'''====================================================================================

Країна Веларіс стоїть на межі хаосу. Напередодні твого брата звинуватили у злочині,
якого він не скоював, і кинули до центральної в’язниці. Суди тут корумповані, тому
єдине, що може його врятувати - це викуп у {WIN_MONEY}$.

Не маючи іншого вибору, ти сідлаєш свого вірного коня та вирушаєш у торговельну подорож
між містами. Торгівля — твоя єдина надія. Але шлях небезпечний: ресурси обмежені,
кожне місто має свій характер, а з собою ти можеш нести обмежену кількість речей.

Ще гірше те, що ходять чутки про три легендарні артефакти.
Кажуть, хто володіє хоча б одним — може змінити свою долю миттєво…

====================================================================================

Натисніть Enter для продовження:
''')
    user_input([''])
    print(f'''
------------------------------------------------------------------------------------
===== ПРАВИЛА =====

1) У кожному місті ти отримуєш опис міста та шлях, який пройшов.
2) Ти бачиш 2–4 випадкових предмети, які можеш купити.
3) Ти можеш продати один предмет зі свого інвентарю.
4) За один візит потрібно зробити хоча б одну дію: купити або продати.
5) Твій інвентар — лише {len(inventory)} слотів, у які поміщається
по {MAX_ITEMS} предметів одного виду.
6) Якщо немає місця в інвентарі, доведеться щось викинути, слідкуй за цим.
7) Якщо ти не можеш здійснити жодної транзакції — гра завершується програшем.
8) Якщо твій баланс досягає {WIN_MONEY}$, або ти знаходиш легендарний предмет — ти перемагаєш.
9) Щоб завершити гру у будь-який момент, введи будь-яке стоп-слово: {', '.join(stop_word)}.
10) Чітко слідкуйте за інструкціями, та слідкуйте за вводом.
------------------------------------------------------------------------------------

Натисніть Enter для продовження:
''')
    user_input([''])
    all_items = read_items('items_velaris.csv')
    print('Ваш інвентар: ')
    print_inventory(inventory, all_items)
    print(f'''Ваша готівка: {user_stat['money']}$.
------------------------------------------------------------------------------------
''')
    all_cities = read_cities('cities_velaris.csv')
    legendary_items = set(k for k, v in all_items.items() if v[1] == 'Legendary')

    start_city = city_choice(all_cities)
    next_city = city_choice(all_cities)
    hint = next_city['gdp_type']
    user_stat['money'], user_stat['inventory'] = first_city_visit(start_city, hint,
                                                                  user_stat['money'],
                                                                  user_stat['inventory'])
    visited_cities.append(start_city['coordinates'])
    current_city = start_city
    inv_set = set(it for it, _ in inventory)
    while not (inv_set & legendary_items or user_stat['money'] > WIN_MONEY):
        last_coordinates = current_city['coordinates']
        new_coordinates = next_city['coordinates']
        distance = determine_distance(*last_coordinates, *new_coordinates)
        print(f'\nВи подолали близько {distance} км.\n')

        current_city = next_city
        next_city = city_choice(all_cities)

        user_stat['money'], user_stat["inventory"] = city_visit(current_city,
                                                                next_city['gdp_type'],
                                                                round(user_stat['money'], 1),
                                                                user_stat["inventory"],
                                                                visited_cities)
        inv_set = set(it for it, _ in inventory)

    if inv_set & legendary_items:
        print('''===== Вітаємо! =====
Ви знайшли Легендарний артефакт. Ви змогли продати його за шалену суму.
Брат врятований, а ваша відвага та кмітливість залишать слід у легендах цієї країни!''')
    elif user_stat['money'] > WIN_MONEY:
        print('''===== Вітаємо! =====
Ви змогли зібрати достатньо коштів.
Брат врятований, а вас запам'ятали як мудрого та відважного купця по всій країні!''')

if __name__ == '__main__':
    import doctest

    doctest.testmod()
main()
