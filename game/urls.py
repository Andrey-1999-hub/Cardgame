from django.urls import path
from . import views

urlpatterns = [
    path('', views.shop, name='shop'),
    path('signup/', views.signup, name='signup'),
    path('open-booster/', views.open_booster, name='open_booster'),
    path('open-case/', views.open_case, name='open_case'),
    path('collection/', views.collection, name='collection'),
    path('deck/', views.deck_builder, name='deck'),
    path('toggle-deck/', views.toggle_deck_card, name='toggle_deck'),
    path('clear-deck/', views.clear_deck, name='clear_deck'),
    path('sell-card/', views.sell_card, name='sell_card'),
    
    # Старая битва (хлопок по стопке)
    path('battle/', views.battle_menu, name='battle_menu'),
    path('battle/play/', views.battle, name='battle'),
    path('battle/start/', views.start_battle, name='start_battle'),
    path('battle/slap/', views.slap_stack, name='slap_stack'),
    path('battle/finish/', views.finish_battle, name='finish_battle'),
    
    # Новая Арена (пошаговая 5 на 5)
    path('battle-arena/', views.battle_arena, name='battle_arena'),
    path('battle-arena/start/', views.start_battle_arena, name='start_battle_arena'),
    path('battle-arena/attack/', views.battle_attack, name='battle_attack'),

    # Крафт карт
    path('craft/', views.craft_page, name='craft'),
    path('craft/execute/', views.craft_cards, name='craft_execute'),   

    path('upgrade-card/', views.upgrade_card, name='upgrade_card'),
    path('api/cards-by-rarity/<str:rarity>/', views.get_cards_by_rarity, name='get_cards_by_rarity'),
]