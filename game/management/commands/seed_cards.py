from django.core.management.base import BaseCommand
from game.models import Card

class Command(BaseCommand):
    help = 'Заполняет БД начальными картами из аниме'

    def handle(self, *args, **kwargs):
        cards_data = [
            # === ОГНЕННЫЕ ===
            {"name": "Мегумин", "type": "fire", "hp": 30, "atk": 10, "rarity": "common", "image": "https://i.pinimg.com/originals/4c/61/93/4c61932b145149de9641fcccabce8ca6.png", "attack_name": "Огненный укус", "ability": "none"},
            {"name": "Мегумин в готовности", "type": "fire", "hp": 29, "atk": 8, "rarity": "common", "image": "https://i.pinimg.com/originals/d4/7a/de/d47ade0ae08cdff406ab841bcb0adb5f.jpg?nii=t", "attack_name": "Искры", "ability": "none"},
            {"name": "Нозоми с зонтом", "type": "fire", "hp": 45, "atk": 12, "rarity": "rare", "image": "https://avatars.mds.yandex.net/i?id=bf306ec5caf4e30cf5b92c97c81ab016_l-4480798-images-thumbs&n=13", "attack_name": "Лавовый удар", "ability": "none"},
            {"name": "Огненный дракончик", "type": "fire", "hp": 44, "atk": 12, "rarity": "rare", "image": "", "attack_name": "Пламенный выдох", "ability": "none"},
            {"name": "Инферно", "type": "fire", "hp": 70, "atk": 18, "rarity": "epic", "image": "", "attack_name": "Адское пламя", "ability": "none"},
            {"name": "Пламенный феникс", "type": "fire", "hp": 68, "atk": 19, "rarity": "epic", "image": "", "attack_name": "Возрождение в огне", "ability": "none"},
            {"name": "Повелитель Пепла", "type": "fire", "hp": 100, "atk": 25, "rarity": "legendary", "image": "", "attack_name": "Апокалипсис", "ability": "none"},
            
            # === ВОДНЫЕ ===
            {"name": "Аква", "type": "water", "hp": 35, "atk": 7, "rarity": "common", "image": "https://avatars.mds.yandex.net/i?id=2a9337fd9f10c4582fefef8b04cbe7e1_l-9214146-images-thumbs&n=13", "attack_name": "Водяной плевок", "ability": "none"},
            {"name": "Ёу", "type": "water", "hp": 34, "atk": 7, "rarity": "common", "image": "https://static.wikia.nocookie.net/love-live/images/3/3d/SR_401052002_You_Idolized.png/revision/latest?cb=20200622141813", "attack_name": "Водяной импульс", "ability": "none"},
            {"name": "Приливный змей", "type": "water", "hp": 50, "atk": 10, "rarity": "rare", "image": "", "attack_name": "Водоворот", "ability": "none"},
            {"name": "Морской конек", "type": "water", "hp": 49, "atk": 10, "rarity": "rare", "image": "", "attack_name": "Морской удар", "ability": "none"},
            {"name": "Левиафан", "type": "water", "hp": 80, "atk": 15, "rarity": "epic", "image": "", "attack_name": "Цунами", "ability": "none"},
            {"name": "Кракен", "type": "water", "hp": 78, "atk": 16, "rarity": "epic", "image": "", "attack_name": "Щупальца бездны", "ability": "none"},
            {"name": "Бог Океанов", "type": "water", "hp": 120, "atk": 20, "rarity": "legendary", "image": "", "attack_name": "Гнев океана", "ability": "none"},
            
            # === ТРАВЯНЫЕ ===
            {"name": "Казума", "type": "grass", "hp": 32, "atk": 7, "rarity": "common", "image": "https://avatars.mds.yandex.net/i?id=13a242ae44644f696b25abf40a4bd35e_l-5338760-images-thumbs&n=13", "attack_name": "Листовой рез", "ability": "none"},
            {"name": "Маки", "type": "grass", "hp": 33, "atk": 7, "rarity": "common", "image": "https://images-s.kinorium.com/movie/shot/681369/w1500_38934254.jpg", "attack_name": "Корневой удар", "ability": "none"},
            {"name": "Рико в юкате", "type": "grass", "hp": 55, "atk": 9, "rarity": "rare", "image": "https://i.pinimg.com/originals/65/08/ab/6508abe12cbeae998b46c899a6642bdd.jpg?nii=t", "attack_name": "Лоза-хлыст", "ability": "none"},
            {"name": "Цветочная фея", "type": "grass", "hp": 53, "atk": 9, "rarity": "rare", "image": "", "attack_name": "Пыльца сна", "ability": "none"},
            {"name": "Древень", "type": "grass", "hp": 90, "atk": 14, "rarity": "epic", "image": "", "attack_name": "Гнев леса", "ability": "none"},
            {"name": "Энт-хранитель", "type": "grass", "hp": 88, "atk": 15, "rarity": "epic", "image": "", "attack_name": "Древесный кулак", "ability": "none"},
            {"name": "Мировое Древо", "type": "grass", "hp": 150, "atk": 18, "rarity": "legendary", "image": "", "attack_name": "Жизнь земли", "ability": "none"},
            
            # === ЭЛЕКТРИЧЕСКИЕ ===
            {"name": "Канан", "type": "electric", "hp": 28, "atk": 9, "rarity": "common", "image": "https://img.goodfon.ru/wallpaper/nbig/2/b9/love-live-school-idol-project-zhivaia-liubov-devochka-vzgl-3.webp", "attack_name": "Разряд", "ability": "none"},
            {"name": "Нозоми на сцене", "type": "electric", "hp": 27, "atk": 9, "rarity": "common", "image": "https://c.wallhere.com/photos/cd/fe/Toujou_Nozomi_Love_Live-2265696.jpg!d", "attack_name": "Электрощелчок", "ability": "none"},
            {"name": "Грозовая птица", "type": "electric", "hp": 40, "atk": 14, "rarity": "rare", "image": "", "attack_name": "Громовой пики", "ability": "none"},
            {"name": "Электрический скат", "type": "electric", "hp": 41, "atk": 14, "rarity": "rare", "image": "", "attack_name": "Парализующий удар", "ability": "none"},
            {"name": "Тор", "type": "electric", "hp": 65, "atk": 22, "rarity": "epic", "image": "", "attack_name": "Молот грома", "ability": "none"},
            {"name": "Грозовой гигант", "type": "electric", "hp": 67, "atk": 21, "rarity": "epic", "image": "", "attack_name": "Буря", "ability": "none"},
            {"name": "Зевс-Молния", "type": "electric", "hp": 90, "atk": 30, "rarity": "legendary", "image": "", "attack_name": "Олимпийский гром", "ability": "none"},
            
            # === ЛЕДЯНЫЕ ===
            {"name": "Луна", "type": "ice", "hp": 33, "atk": 7, "rarity": "common", "image": "https://avatars.dzeninfra.ru/get-zen_doc/230574/pub_613dc24b24a814192e10b2cc_613e3a7bd4109e7944fc22f2/scale_1200", "attack_name": "Снежный комок", "ability": "none"},
            {"name": "Нозоми и Эли", "type": "ice", "hp": 32, "atk": 7, "rarity": "common", "image": "https://i.pinimg.com/originals/65/52/1d/65521dd5b90a38734dc84177d790e071.jpg", "attack_name": "Ледяной луч", "ability": "none"},
            {"name": "Ледяной волк", "type": "ice", "hp": 48, "atk": 11, "rarity": "rare", "image": "", "attack_name": "Морозный укус", "ability": "none"},
            {"name": "Снежный медведь", "type": "ice", "hp": 52, "atk": 10, "rarity": "rare", "image": "", "attack_name": "Ледяная лапа", "ability": "none"},
            {"name": "Ледяной король", "type": "ice", "hp": 75, "atk": 17, "rarity": "epic", "image": "", "attack_name": "Абсолютный ноль", "ability": "none"},
            {"name": "Метельный дух", "type": "ice", "hp": 73, "atk": 18, "rarity": "epic", "image": "", "attack_name": "Вечная метель", "ability": "none"},
            {"name": "Вечная Зима", "type": "ice", "hp": 110, "atk": 23, "rarity": "legendary", "image": "", "attack_name": "Ледниковый период", "ability": "none"},
            
            # === ТЕМНЫЕ ===
            {"name": "Виз", "type": "dark", "hp": 30, "atk": 8, "rarity": "common", "image": "https://avatars.mds.yandex.net/i?id=b17473a6f134248ea622f5feb017dfc3_l-4614052-images-thumbs&n=13", "attack_name": "Теневой удар", "ability": "none"},
            {"name": "Дайя", "type": "dark", "hp": 29, "atk": 8, "rarity": "common", "image": "https://static.wikia.nocookie.net/love-live/images/b/b8/SR_401042001_Dia_Idolized.png/revision/latest?cb=20200619060541", "attack_name": "Призрачный вой", "ability": "none"},
            {"name": "Йошико", "type": "dark", "hp": 42, "atk": 13, "rarity": "rare", "image": "https://static.wikia.nocookie.net/love-live/images/d/d9/UR_301063002_Yoshiko.png/revision/latest?cb=20200622103737", "attack_name": "Удар из темноты", "ability": "none"},
            {"name": "Теневой кот", "type": "dark", "hp": 43, "atk": 13, "rarity": "rare", "image": "", "attack_name": "Ночные когти", "ability": "none"},
            {"name": "Властелин тьмы", "type": "dark", "hp": 68, "atk": 20, "rarity": "epic", "image": "", "attack_name": "Поглощение души", "ability": "none"},
            {"name": "Демон бездны", "type": "dark", "hp": 70, "atk": 19, "rarity": "epic", "image": "", "attack_name": "Бездна", "ability": "none"},
            {"name": "Князь Теней", "type": "dark", "hp": 95, "atk": 28, "rarity": "legendary", "image": "", "attack_name": "Вечная тьма", "ability": "none"},
            
            # === СВЕТЛЫЕ ===
            {"name": "Даркнесс", "type": "light", "hp": 31, "atk": 7, "rarity": "common", "image": "https://i.pinimg.com/originals/1d/80/8e/1d808ef8d1e0f2fa68c639d8b0e208e4.png?nii=t", "attack_name": "Световой луч", "ability": "none"},
            {"name": "Хонока", "type": "light", "hp": 30, "atk": 7, "rarity": "common", "image": "https://get.wallhere.com/photo/Love-Live-Series-Love-Live-Love-Live-Sunshine-anime-girls-1963303.jpg", "attack_name": "Звездная пыль", "ability": "none"},
            {"name": "Солнечный рыцарь", "type": "light", "hp": 47, "atk": 11, "rarity": "rare", "image": "", "attack_name": "Святой меч", "ability": "none"},
            {"name": "Светлый ангел", "type": "light", "hp": 46, "atk": 11, "rarity": "rare", "image": "", "attack_name": "Небесное копье", "ability": "none"},
            {"name": "Сияющий маг", "type": "light", "hp": 72, "atk": 18, "rarity": "epic", "image": "", "attack_name": "Святое сияние", "ability": "none"},
            {"name": "Небесный страж", "type": "light", "hp": 74, "atk": 17, "rarity": "epic", "image": "", "attack_name": "Ангельский суд", "ability": "none"},
            {"name": "Архангел Света", "type": "light", "hp": 105, "atk": 24, "rarity": "legendary", "image": "", "attack_name": "Божественный свет", "ability": "none"},
            
            # === ЗЕМЛЯНЫЕ ===
            {"name": "Эли", "type": "earth", "hp": 36, "atk": 6, "rarity": "common", "image": "https://static.wikia.nocookie.net/love-live/images/f/f8/SR_300022001_Eli.png/revision/latest?cb=20200624082451", "attack_name": "Бросок камня", "ability": "none"},
            {"name": "Сетцуна", "type": "earth", "hp": 35, "atk": 6, "rarity": "common", "image": "https://static.wikia.nocookie.net/love-live-all-stars/images/c/c8/Peridot_Power_Charge%21_%28Idolized%29.png/revision/latest?cb=20241013175152", "attack_name": "Песчаный вихрь", "ability": "none"},
            {"name": "Каменный великан", "type": "earth", "hp": 60, "atk": 8, "rarity": "rare", "image": "", "attack_name": "Каменный кулак", "ability": "none"},
            {"name": "Горный тролль", "type": "earth", "hp": 58, "atk": 9, "rarity": "rare", "image": "", "attack_name": "Скальный бросок", "ability": "none"},
            {"name": "Земной титан", "type": "earth", "hp": 100, "atk": 13, "rarity": "epic", "image": "", "attack_name": "Землетрясение", "ability": "none"},
            {"name": "Горный дракон", "type": "earth", "hp": 95, "atk": 14, "rarity": "epic", "image": "", "attack_name": "Горный обвал", "ability": "none"},
            {"name": "Мать-Земля", "type": "earth", "hp": 140, "atk": 19, "rarity": "legendary", "image": "", "attack_name": "Сила природы", "ability": "none"}
        ]

        # Добавим несколько карт с реальными способностями для теста
        special_cards = [
            {"name": "Вампиресса", "type": "dark", "hp": 45, "atk": 12, "rarity": "rare", "image": "", "attack_name": "Поглощение жизни", "ability": "lifesteal"},
            {"name": "Каменный голем", "type": "earth", "hp": 80, "atk": 8, "rarity": "rare", "image": "", "attack_name": "Защитная стойка", "ability": "taunt"},
            {"name": "Призрачный волк", "type": "dark", "hp": 40, "atk": 15, "rarity": "epic", "image": "", "attack_name": "Удар из тени", "ability": "deathrattle"},
        ]
        
        # Объединяем списки
        all_cards = cards_data + special_cards
        processed_count = 0

        for data in all_cards:
            obj, created = Card.objects.update_or_create(
                name=data['name'],
                defaults={
                    'type': data['type'],
                    'hp': data['hp'],
                    'atk': data['atk'],
                    'rarity': data['rarity'],
                    'image': data.get('image', ''),
                    'attack_name': data.get('attack_name', 'Атака'),
                    'ability': data.get('ability', 'none'),
                }
            )
            processed_count += 1
        
        self.stdout.write(self.style.SUCCESS(f'✅ Успешно добавлено/обновлено {processed_count} карт в базу данных!'))