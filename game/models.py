from django.db import models
from django.contrib.auth.models import User
import uuid

class Card(models.Model):
    """База всех карт в игре (мастер-таблица)"""
    RARITY_CHOICES = [
        ('common', 'Обычная'),
        ('rare', 'Редкая'),
        ('epic', 'Эпическая'),
        ('legendary', 'Легендарная'),
    ]
    TYPE_CHOICES = [
        ('fire', 'Огонь'), ('water', 'Вода'), ('grass', 'Трава'),
        ('electric', 'Электричество'), ('ice', 'Лёд'),
        ('dark', 'Тьма'), ('light', 'Свет'), ('earth', 'Земля'),
    ]
    
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    hp = models.IntegerField()
    atk = models.IntegerField()
    rarity = models.CharField(max_length=20, choices=RARITY_CHOICES)
    attack_name = models.CharField(max_length=100, default='Атака')
    # image = models.ImageField(upload_to='cards/', blank=True, null=True)
    image = models.URLField(max_length=500, blank=True, null=True, help_text="Ссылка на картинку из интернета")

    ABILITY_CHOICES = [
        ('none', 'Нет'),
        ('lifesteal', 'Вампиризм (Лечение при атаке)'),
        ('taunt', 'Провокация (Принимает удар на себя)'),
        ('deathrattle', 'Смертельный хрип (Урон врагу при смерти)'),
    ]
    
    ability = models.CharField(
        max_length=20, 
        choices=ABILITY_CHOICES, 
        default='none', 
        verbose_name="Способность"
    )
    
    # Очки за редкость
    @property
    def points(self):
        return {'common': 1, 'rare': 3, 'epic': 5, 'legendary': 10}[self.rarity]

     # Цена продажи (НОВЫЙ МЕТОД)
    @property
    def sell_price(self):
        return {'common': 5, 'rare': 15, 'epic': 30, 'legendary': 50}[self.rarity]
    
    # Шанс переворота
    @property
    def flip_chance(self):
        base = 0.55
        bonus = {'common': 0.15, 'rare': 0.05, 'epic': -0.05, 'legendary': -0.15}
        return max(0.25, min(0.8, base + bonus.get(self.rarity, 0)))
    
    def __str__(self):
        return f"{self.name} ({self.get_rarity_display()})"


class Profile(models.Model):
    """Профиль игрока — монеты, обложки"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    coins = models.IntegerField(default=150)
    booster_skin = models.CharField(max_length=20, default='classic')
    custom_skin_image = models.ImageField(upload_to='skins/', blank=True, null=True)
    
    def __str__(self):
        return f"Профиль {self.user.username}"


class PlayerCard(models.Model):
    """Карта игрока — экземпляр карты в коллекции"""
    uid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='player_cards')
    card = models.ForeignKey(Card, on_delete=models.CASCADE)
    obtained_at = models.DateTimeField(auto_now_add=True)
    
    # НОВОЕ ПОЛЕ: уровень карты
    level = models.IntegerField(default=1)
    
    def __str__(self):
        return f"{self.card.name} (Ур. {self.level})"
    
    @property
    def current_hp(self):
        """Текущее HP с учётом уровня"""
        # Каждый уровень добавляет +2 к максимальному HP
        return self.card.hp + (self.level - 1) * 2
    
    @property
    def current_atk(self):
        """Текущая атака с учётом уровня"""
        # Каждый уровень добавляет +1 к атаке
        return self.card.atk + (self.level - 1) * 1
    
    @property
    def upgrade_cost(self):
        """Сколько карт нужно для следующего уровня"""
        # Уровень 1→2: 2 карты, 2→3: 3 карты, 3→4: 4 карты и т.д.
        return self.level + 1
    
    @property
    def max_level(self):
        """Максимальный уровень зависит от редкости"""
        max_levels = {
            'common': 5,
            'rare': 7,
            'epic': 10,
            'legendary': 15,
        }
        return max_levels.get(self.card.rarity, 5)


class Deck(models.Model):
    """Колода игрока"""
    owner = models.OneToOneField(User, on_delete=models.CASCADE, related_name='deck')
    
    @property
    def cards_count(self):
        return self.slots.count()


class DeckSlot(models.Model):
    """Слот в колоде (от 1 до 5)"""
    deck = models.ForeignKey(Deck, on_delete=models.CASCADE, related_name='slots')
    position = models.IntegerField()  # 1-5
    card = models.ForeignKey(PlayerCard, on_delete=models.CASCADE, null=True, blank=True)
    
    class Meta:
        unique_together = ('deck', 'position')


class Battle(models.Model):
    """Запись о бое (для истории)"""
    player = models.ForeignKey(User, on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    player_points = models.IntegerField(default=0)
    enemy_points = models.IntegerField(default=0)
    coins_earned = models.IntegerField(default=0)
    won = models.BooleanField(null=True)


