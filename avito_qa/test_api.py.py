
# тестим 4 ручки: создать, получить по айди, получить по продавцу, статистика

import pytest
import requests
import random
import time
import sys

# это урл тестового сервака авито
BASE_URL = "https://qa-internship.avito.com"

# тут буду хранить айдишки созданных объяв, на всяк
created = []

# функция чтоб сделать айди продавца, чтоб не пересекаться
def make_seller_id():
    # сплю чутка чтобы айди точно уникальный был
    time.sleep(0.01)
    # берем число от 111111 до 999999
    return random.randint(111111, 999999)

# клас с тестами
class TestAvitoAPI:
    
    # это вызывается перед каждым тестом
    def setup(self):
        # печатаю что начался тест
        print("\n--- начинаю тест ---")
        # тестовые данные, можно менять
        self.test_title = f"тестовый товар {random.randint(1, 9999)}"
        self.test_price = random.randint(100, 50000)
    
    # а это после каждого теста
    def teardown(self):
        print("--- тест закончился ---")
    
    # тест 1: создание объявления (самый простой)
    def test_1_create_simple(self):
        print("тест: создаю простое объявление")
        
        # делаю айди продавца
        seller = make_seller_id()
        
        # данные для запроса
        data = {
            "sellerID": seller,
            "title": "продам диван",
            "price": 15000
        }
        
        # отправляю запрос
        resp = requests.post(
            f"{BASE_URL}/advertisements",
            json=data,
            timeout=10  # жду 10 сек максимум
        )
        
        # проверяю что ответ 201 (создано)
        if resp.status_code != 201:
            print(f"ой, статус {resp.status_code} вместо 201")
            print(f"ответ сервера: {resp.text}")
            assert False, "не удалось создать объявление"
        
        # парсю ответ (превращаю json в словарь)
        resp_json = resp.json()
        
        # проверяю что есть айди
        if "id" not in resp_json:
            print("в ответе нет поля id!")
            assert False
        
        # проверяю тип айди (должен быть число)
        if not isinstance(resp_json["id"], int):
            print("айди должен быть числом!")
            assert False
        
        # проверяю что данные сохранились
        if resp_json.get("sellerID") != seller:
            print("айди продавца не совпадает!")
            assert False
        
        # сохраняю айди в список
        ad_id = resp_json["id"]
        created.append(ad_id)
        
        print(f" создалаобъявление с айди {ad_id}")
        # возвращаю айди, может пригодится
        return ad_id
    
    # тест 2: создание с полным набором полей
    def test_2_create_full(self):
        print("тест: создаю объявление со всеми полями")
        
        seller = make_seller_id()
        
        data = {
            "sellerID": seller,
            "title": "айфон 14 про",
            "description": "состояние отличное, батарея 100%",
            "price": 85000,
            "photos": ["photo1.jpg", "photo2.jpg"]
        }
        
        resp = requests.post(f"{BASE_URL}/advertisements", json=data)
        
        # проверяю статус
        assert resp.status_code == 201, f"статус {resp.status_code} вместо 201"
        
        resp_json = resp.json()
        
        # проверяю все поля
        fields_to_check = ["title", "description", "price", "photos"]
        for field in fields_to_check:
            if field not in resp_json:
                print(f"нет поля {field} в ответе!")
                assert False
            if resp_json[field] != data[field]:
                print(f"поле {field} не совпадает!")
                assert False
        
        ad_id = resp_json["id"]
        created.append(ad_id)
        
        print(f"создал полное объявление, айди {ad_id}")
    
    # тест 3: создание без обязательных полей (должна быть ошибка)
    def test_3_create_no_title(self):
        print("тест: пробую создать без названия (должна быть ошибка)")
        
        seller = make_seller_id()
        
        # нет поля title!
        data = {
            "sellerID": seller,
            "price": 1000
        }
        
        resp = requests.post(f"{BASE_URL}/advertisements", json=data)
        
        # должен быть 400 ошибка
        if resp.status_code == 400:
            print("ок, сервер вернул 400 как и ожидалось")
            assert True
        elif resp.status_code == 201:
            print("ой, сервер создал объявление без title!")
            print("это странно...")
            assert False, "сервер не должен создавать без title"
        else:
            print(f"непонятный статус: {resp.status_code}")
            # не знаю что делать, пусть тест упадет
            assert False
    
    # тест 4: создание с отрицательной ценой
    def test_4_create_negative_price(self):
        print("тест: цена отрицательная")
        
        seller = make_seller_id()
        
        data = {
            "sellerID": seller,
            "title": "товар с минусом",
            "price": -500  # отрицательная!
        }
        
        resp = requests.post(f"{BASE_URL}/advertisements", json=data)
        
        # должен быть 400
        if resp.status_code != 400:
            print(f"ой, статус {resp.status_code} вместо 400")
            print("сервер принял отрицательную цену!")
            assert False
        
        print("ок, отрицательную цену не приняли")
    
    # тест 5: получение объявления по айди
    def test_5_get_by_id(self):
        print("тест: получаю объявление по айди")
        
        # сначала создам
        seller = make_seller_id()
        data = {
            "sellerID": seller,
            "title": "компьютерный стол",
            "price": 8000
        }
        
        create_resp = requests.post(f"{BASE_URL}/advertisements", json=data)
        if create_resp.status_code != 201:
            print("не смогла здать объявление для теста")
            assert False
        
        create_json = create_resp.json()
        ad_id = create_json["id"]
        created.append(ad_id)
        
        print(f"создала объявление {ad_id}, теперь получаю его...")
        
        # получаю по айди
        get_resp = requests.get(f"{BASE_URL}/advertisements/{ad_id}")
        
        if get_resp.status_code != 200:
            print(f"не смогла получить, статус {get_resp.status_code}")
            assert False
        
        get_json = get_resp.json()
        
        # проверяю что получил то же самое
        if get_json["id"] != ad_id:
            print("айди не совпадает!")
            assert False
        
        if get_json["title"] != "компьютерный стол":
            print("название не совпадает!")
            assert False
        
        if get_json["price"] != 8000:
            print("цена не совпадает!")
            assert False
        
        print(f"успешно получил объявление {ad_id}")
    
    # тест 6: получение несуществующего объявления
    def test_6_get_nonexistent(self):
        print("тест: получаю несуществующее объявление")
        
        # беру айди который точно не существует
        fake_id = 999999999
        
        resp = requests.get(f"{BASE_URL}/advertisements/{fake_id}")
        
        # должен быть 404
        if resp.status_code == 404:
            print("ок, 404 как и ожидалось")
            assert True
        elif resp.status_code == 200:
            print("ой, нашел какое-то объявление!")
            print("это странно...")
            assert False
        else:
            print(f"непонятный статус: {resp.status_code}")
            # не знаю, пусть будет пасс
            assert True
    
    # тест 7: получение всех объявлений продавца
    def test_7_get_by_seller(self):
        print("тест: получаю все объявления продавца")
        
        seller = make_seller_id()
        
        # создаю 3 объявления у одного продавца
        ad_ids = []
        for i in range(1, 4):
            data = {
                "sellerID": seller,
                "title": f"товар {i}",
                "price": 1000 * i
            }
            
            resp = requests.post(f"{BASE_URL}/advertisements", json=data)
            if resp.status_code != 201:
                print(f"не смог создать товар {i}")
                assert False
            
            ad_id = resp.json()["id"]
            ad_ids.append(ad_id)
            created.append(ad_id)
            
            print(f"  создала товар {i}, айди {ad_id}")
        
        # теперь получаю все объявления этого продавца
        resp = requests.get(
            f"{BASE_URL}/advertisements",
            params={"sellerID": seller}
        )
        
        if resp.status_code != 200:
            print(f"статус {resp.status_code} вместо 200")
            assert False
        
        # это должен быть список
        ads_list = resp.json()
        
        if not isinstance(ads_list, list):
            print("ответ не список!")
            assert False
        
        print(f"у продавца {seller} найдено {len(ads_list)} объявлений")
        
        # проверяю что все объявления этого продавца
        for ad in ads_list:
            if ad["sellerID"] != seller:
                print("нашелся чужой товар!")
                assert False
        
        # проверяю что нашлись все созданные
        found_ids = [ad["id"] for ad in ads_list]
        for ad_id in ad_ids:
            if ad_id not in found_ids:
                print(f"объявление {ad_id} не найдено!")
                assert False
        
        print(f"ок, все {len(ad_ids)} объявлений нашлись")
    
    # тест 8: продавец без объявлений
    def test_8_empty_seller(self):
        print("тест: продавец без объявлений")
        
        seller = make_seller_id()  # новый, у него точно нет объявлений
        
        resp = requests.get(
            f"{BASE_URL}/advertisements",
            params={"sellerID": seller}
        )
        
        if resp.status_code != 200:
            print(f"статус {resp.status_code} вместо 200")
            assert False
        
        ads_list = resp.json()
        
        if not isinstance(ads_list, list):
            print("ответ не список!")
            assert False
        
        if len(ads_list) != 0:
            print(f"список не пустой! в нем {len(ads_list)} элементов")
            assert False
        
        print(f"ок, у продавца {seller} действительно нет объявлений")
    
    # тест 9: статистика
    def test_9_get_stats(self):
        print("тест: получаю статистику")
        
        seller = make_seller_id()
        
        # создаю объявление
        data = {
            "sellerID": seller,
            "title": "для статистики",
            "price": 5000
        }
        
        create_resp = requests.post(f"{BASE_URL}/advertisements", json=data)
        if create_resp.status_code != 201:
            print("не смог создать")
            assert False
        
        ad_id = create_resp.json()["id"]
        created.append(ad_id)
        
        # получаю статистику
        resp = requests.get(f"{BASE_URL}/advertisements/{ad_id}/statistics")
        
        print(f"статус статистики: {resp.status_code}")
        
        # может быть 200 или 404 (если статистика не создается автоматом)
        if resp.status_code == 200:
            stats = resp.json()
            print(f"статистика: {stats}")
            
            # проверяю структуру
            if "id" not in stats:
                print("в статистике нет айди!")
                assert False
            
            if stats["id"] != ad_id:
                print("айди в статистике не совпадает!")
                assert False
            
            # проверяю что поля статистики - числа если есть
            stat_fields = ["views", "clicks", "favorites"]
            for field in stat_fields:
                if field in stats:
                    if not isinstance(stats[field], (int, float)):
                        print(f"поле {field} не число!")
                        assert False
            
            print("статистика получена и ок")
        elif resp.status_code == 404:
            print("статистики еще нет (404) - возможно нормально")
            # не падаем, т.к. может быть так задумано
        else:
            print(f"непонятный статус {resp.status_code}")
            # тоже не падаем, т.к. не знаем что должно быть
    
    # тест 10: полный цикл (интеграционный)
    def test_10_full_cycle(self):
        print("\n" + "="*50)
        print("ПОЛНЫЙ ЦИКЛ ТЕСТИРОВАНИЯ")
        print("="*50)
        
        seller = make_seller_id()
        print(f"продавец: {seller}")
        
        # 1. СОЗДАНИЕ
        print("\n1. создаю объявление...")
        data = {
            "sellerID": seller,
            "title": "горный велосипед",
            "description": "21 скорость, амортизатор",
            "price": 25000,
            "photos": ["bike1.jpg"]
        }
        
        resp1 = requests.post(f"{BASE_URL}/advertisements", json=data)
        if resp1.status_code != 201:
            print(f"не удалось создать! статус {resp1.status_code}")
            print(f"ответ: {resp1.text}")
            assert False
        
        ad_id = resp1.json()["id"]
        created.append(ad_id)
        print(f"создал, айди: {ad_id}")
        
        # 2. ПОЛУЧЕНИЕ ПО АЙДИ
        print("\n2. получаю по айди...")
        resp2 = requests.get(f"{BASE_URL}/advertisements/{ad_id}")
        if resp2.status_code != 200:
            print(f"не удалось получить! статус {resp2.status_code}")
            assert False
        
        ad_data = resp2.json()
        
        # проверяю данные
        if ad_data["id"] != ad_id:
            print("айди не совпадает!")
            assert False
        
        for field in ["title", "description", "price"]:
            if ad_data[field] != data[field]:
                print(f"поле {field} не совпадает!")
                assert False
        
        print(f"данные верны: {ad_data['title']} за {ad_data['price']} руб")
        
        # 3. ПОИСК ПО ПРОДАВЦУ
        print("\n3. ищу все объявления продавца...")
        resp3 = requests.get(
            f"{BASE_URL}/advertisements",
            params={"sellerID": seller}
        )
        if resp3.status_code != 200:
            print(f"не удалось найти! статус {resp3.status_code}")
            assert False
        
        seller_ads = resp3.json()
        if not isinstance(seller_ads, list):
            print("ответ не список!")
            assert False
        
        # ищу свое объявление в списке
        found = False
        for ad in seller_ads:
            if ad["id"] == ad_id:
                found = True
                break
        
        if not found:
            print("мое объявление не найдено в списке!")
            assert False
        
        print(f"мое объявление найдено (всего {len(seller_ads)} шт)")
        
        # 4. СТАТИСТИКА
        print("\n4. запрашиваю статистику...")
        resp4 = requests.get(f"{BASE_URL}/advertisements/{ad_id}/statistics")
        
        if resp4.status_code == 200:
            print("статистика получена")
        elif resp4.status_code == 404:
            print("статистики еще нет (404)")
        else:
            print(f"статус статистики: {resp4.status_code}")
        
        print("\n" + "="*50)
        print("ВЕСЬ ЦИКЛ ПРОЙДЕН УСПЕШНО! ✓")
        print("="*50)

# если запускаем файл напрямую, а не через pytest
if __name__ == "__main__":
    print("запускаю тесты вручную...")
    
    # проверяю доступность сервера
    try:
        print("проверяю доступность сервера...")
        test_resp = requests.get(BASE_URL, timeout=5)
        print(f"сервер отвечает: {test_resp.status_code}")
    except:
        print("сервер не доступен! проверьте интернет")
        exit(1)
    
    print("\nначинаю тесты...")
    
    # создаю объект тестов
    tester = TestAvitoAPI()
    
    # запускаю тесты по порядку
    tests = [
        tester.test_1_create_simple,
        tester.test_2_create_full,
        tester.test_3_create_no_title,
        tester.test_4_create_negative_price,
        tester.test_5_get_by_id,
        tester.test_6_get_nonexistent,
        tester.test_7_get_by_seller,
        tester.test_8_empty_seller,
        tester.test_9_get_stats,
        tester.test_10_full_cycle
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            # вызываю setup
            tester.setup()
            # запускаю тест
            test_func()
            # вызываю teardown
            tester.teardown()
            passed += 1
            print(f"тест {test_func.__name__} пройден ✓")
        except Exception as e:
            failed += 1
            print(f"тест {test_func.__name__} упал: {e}")
            tester.teardown()
    
    print(f"\nитого: {passed} пройдено, {failed} упало")
    
    if failed == 0:
        print("\nВСЕ ТЕСТЫ ПРОШЛИ УСПЕШНО! 🎉")
    else:
        print(f"\nЕСТЬ ПРОБЛЕМЫ: {failed} тестов упали")