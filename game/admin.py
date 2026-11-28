from django.contrib import admin
from .models import Card, Profile, PlayerCard, Deck, DeckSlot, Battle

@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'rarity', 'hp', 'atk')  # Что показывать в списке
    list_filter = ('type', 'rarity')  # Фильтры справа
    search_fields = ('name',)  # Поле для поиска по имени

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'coins', 'booster_skin')

@admin.register(PlayerCard)
class PlayerCardAdmin(admin.ModelAdmin):
    list_display = ('owner', 'card', 'obtained_at')
    list_filter = ('owner', 'card__rarity')

@admin.register(Deck)
class DeckAdmin(admin.ModelAdmin):
    list_display = ('owner',)

@admin.register(DeckSlot)
class DeckSlotAdmin(admin.ModelAdmin):
    list_display = ('deck', 'position', 'card')
    list_filter = ('deck',)

@admin.register(Battle)
class BattleAdmin(admin.ModelAdmin):
    list_display = ('player', 'started_at', 'player_points', 'enemy_points', 'won')
    list_filter = ('won', 'started_at')