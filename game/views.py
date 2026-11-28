from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db import transaction
from .models import Card, Profile, PlayerCard, Deck, DeckSlot, Battle
import random
import uuid
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User


def ensure_profile(user):
    """Создаёт профиль и колоду, если их нет"""
    Profile.objects.get_or_create(user=user)
    Deck.objects.get_or_create(owner=user)


@login_required
def shop(request):
    ensure_profile(request.user)
    profile = request.user.profile
    return render(request, 'game/shop.html', {
        'coins': profile.coins,
        'skin': profile.booster_skin,
    })


@login_required
@require_POST
def open_booster(request):
    """Открытие бустера — вся логика на сервере!"""
    profile = request.user.profile
    
    if profile.coins < 50:
        return JsonResponse({'error': 'Недостаточно монет'}, status=400)
    
    with transaction.atomic():
        profile.coins -= 50
        profile.save()
        
        new_cards = []
        for _ in range(4):
            r = random.random()
            if r < 0.60: rarity = 'common'
            elif r < 0.85: rarity = 'rare'
            elif r < 0.97: rarity = 'epic'
            else: rarity = 'legendary'
            
            card = Card.objects.filter(rarity=rarity).order_by('?').first()
            player_card = PlayerCard.objects.create(owner=request.user, card=card)
            new_cards.append({
                'id': player_card.uid,
                'name': card.name,
                'type': card.type,
                'hp': card.hp,
                'atk': card.atk,
                'rarity': card.rarity,
                'attack_name': card.attack_name,
                'image': card.image if card.image else '',
            })
    
    return JsonResponse({
        'cards': new_cards,
        'coins': profile.coins
    })

@login_required
@require_POST
def open_case(request):
    """Открытие кейса с анимацией рулетки"""
    profile = request.user.profile
    case_price = 10
    
    if profile.coins < case_price:
        return JsonResponse({'error': 'Недостаточно монет! Нужно 10 💰'}, status=400)
    
    with transaction.atomic():
        profile.coins -= case_price
        profile.save()
        
        # Определяем выигрышную карту
        r = random.random()
        if r < 0.50: rarity = 'common'
        elif r < 0.80: rarity = 'rare'
        elif r < 0.95: rarity = 'epic'
        else: rarity = 'legendary'
        
        winning_card = Card.objects.filter(rarity=rarity).order_by('?').first()
        if not winning_card:
            return JsonResponse({'error': 'Ошибка генерации карты'}, status=500)
        
        player_card = PlayerCard.objects.create(owner=request.user, card=winning_card)
        
        # Генерируем массив случайных карт для рулетки (60 карт)
        roulette_cards = []
        all_cards = list(Card.objects.all())
        for i in range(60):
            if i == 45:  # Позиция выигрышной карты
                card = winning_card
            else:
                card = random.choice(all_cards)
            
            roulette_cards.append({
                'name': card.name,
                'type': card.type,
                'rarity': card.rarity,
                'image': card.image if card.image else '',
            })
    
    return JsonResponse({
        'card': {
            'id': str(player_card.uid),
            'name': winning_card.name,
            'type': winning_card.type,
            'hp': winning_card.hp,
            'atk': winning_card.atk,
            'rarity': winning_card.rarity,
            'attack_name': winning_card.attack_name,
            'image': winning_card.image if winning_card.image else '',
        },
        'roulette_cards': roulette_cards,
        'coins': profile.coins
    })


@login_required
def collection(request):
    ensure_profile(request.user)
    cards = PlayerCard.objects.filter(owner=request.user).select_related('card')
    return render(request, 'game/collection.html', {
        'cards': cards,
        'coins': request.user.profile.coins,
    })


@login_required
def deck_builder(request):
    ensure_profile(request.user)
    deck, _ = Deck.objects.get_or_create(owner=request.user)
    player_cards = PlayerCard.objects.filter(owner=request.user).select_related('card')
    deck_slots = {slot.position: slot.card for slot in deck.slots.all() if slot.card}
    
    # Собираем список UID карт, которые уже в колоде (для подсветки)
    deck_uids = [str(slot.card.uid) for slot in deck.slots.all() if slot.card]
    
    return render(request, 'game/deck.html', {
        'cards': player_cards,
        'deck_slots': deck_slots,
        'deck_uids': deck_uids,  # ← ДОБАВИЛ ЭТУ СТРОКУ
        'coins': request.user.profile.coins,
    })


@login_required
@require_POST
def toggle_deck_card(request):
    """Добавить/убрать карту из колоды"""
    uid = request.POST.get('uid')
    player_card = PlayerCard.objects.get(uid=uid, owner=request.user)
    deck, _ = Deck.objects.get_or_create(owner=request.user)
    
    # Ищем, есть ли уже в колоде
    existing = DeckSlot.objects.filter(deck=deck, card=player_card).first()
    
    if existing:
        existing.card = None
        existing.save()
    else:
        # Находим пустой слот
        for pos in range(1, 6):
            slot, _ = DeckSlot.objects.get_or_create(deck=deck, position=pos)
            if slot.card is None:
                slot.card = player_card
                slot.save()
                break
    
    return JsonResponse({'status': 'ok'})


@login_required
def battle_menu(request):
    ensure_profile(request.user)
    deck = Deck.objects.get(owner=request.user)
    cards_in_deck = deck.slots.filter(card__isnull=False).count()
    return render(request, 'game/battle_menu.html', {
        'cards_in_deck': cards_in_deck,
        'coins': request.user.profile.coins,
    })

@login_required
def battle(request):
    """Экран активного боя"""
    if 'battle' not in request.session:
        return redirect('battle_menu')
    
    battle_data = request.session['battle']
    
    return render(request, 'game/battle.html', {
        'coins': request.user.profile.coins,
        'is_player_turn': battle_data.get('is_player_turn', True),  # ← ДОБАВИЛ
    })

@login_required
@require_POST
def start_battle(request):
    """Начинаем бой: создаём колоду противника, сохраняем состояние"""
    deck = Deck.objects.get(owner=request.user)
    player_cards = [slot.card for slot in deck.slots.filter(card__isnull=False)]
    
    if len(player_cards) < 5:
        return JsonResponse({'error': 'Нужно 5 карт'}, status=400)
    
    # Получаем результат КНБ из запроса
    player_first_str = request.POST.get('player_first', 'true')
    player_first = player_first_str.lower() == 'true'
    
    # Создаём колоду противника
    enemy_cards = []
    for _ in range(5):
        card = Card.objects.order_by('?').first()
        enemy_cards.append({
            'uid': str(uuid.uuid4()),
            'name': card.name, 'type': card.type,
            'hp': card.hp, 'atk': card.atk,
            'rarity': card.rarity, 'attack_name': card.attack_name,
            'flip_chance': card.flip_chance,
            'points': card.points,
            'image': card.image if card.image else '',
            'owner': 'enemy',
        })
    
    # Формируем стопку
    stack = []
    for pc in player_cards:
        stack.append({
            'uid': str(pc.uid),
            'name': pc.card.name, 'type': pc.card.type,
            'hp': pc.card.hp, 'atk': pc.card.atk,
            'rarity': pc.card.rarity,
            'flip_chance': pc.card.flip_chance,
            'points': pc.card.points,
            'image': pc.card.image if pc.card.image else '',
            'owner': 'player',
            'player_card_id': pc.id,
        })
    for ec in enemy_cards:
        stack.append(ec)
    
    random.shuffle(stack)
    
    # Сохраняем состояние боя в сессии
    request.session['battle'] = {
        'stack': stack,
        'player_collected': [],
        'enemy_collected': [],
        'player_points': 0,
        'enemy_points': 0,
        'player_card_ids': [pc.id for pc in player_cards],
        'is_player_turn': player_first,  # ← ВАЖНО: сохраняем, чей ход
    }
    request.session.modified = True
    
    return JsonResponse({
        'stack_size': len(stack),
        'player_first': player_first,
    })


@login_required
@require_POST
def slap_stack(request):
    """Хлопок по стопке — вся логика на сервере!"""
    battle = request.session.get('battle')
    if not battle or not battle['stack']:
        return JsonResponse({'error': 'Бой не идёт'}, status=400)
    
    who = request.POST.get('who')  # 'player' или 'enemy'
    
    # Берём 3 верхние карты
    cards_to_fly = battle['stack'][-3:]
    results = []
    
    for card in cards_to_fly:
        will_flip = random.random() < card['flip_chance']
        results.append({
            'card': card,
            'will_flip': will_flip,
        })
        
        if will_flip:
            # Удаляем из стопки
            battle['stack'].remove(card)
            
            if who == 'player':
                battle['player_collected'].append(card)
                battle['player_points'] += card['points']
            else:
                battle['enemy_collected'].append(card)
                battle['enemy_points'] += card['points']
    
    # Передаём ход
    # (в реальности ход определяется на фронте, но здесь просто возвращаем состояние)
    
    request.session['battle'] = battle
    request.session.modified = True
    
    return JsonResponse({
        'results': results,
        'stack_size': len(battle['stack']),
        'player_points': battle['player_points'],
        'enemy_points': battle['enemy_points'],
        'game_over': len(battle['stack']) == 0,
    })


@login_required
@require_POST
def finish_battle(request):
    """Завершаем бой: начисляем монеты, удаляем/добавляем карты"""
    battle = request.session.get('battle')
    if not battle:
        return JsonResponse({'error': 'Нет боя'}, status=400)
    
    profile = request.user.profile
    
    # Определяем результат
    if battle['player_points'] > battle['enemy_points']:
        reward = 100
        won = True
    elif battle['player_points'] < battle['enemy_points']:
        reward = 15
        won = False
    else:
        reward = 30
        won = None
    
    with transaction.atomic():
        profile.coins += reward
        profile.save()
        
        # Удаляем карты игрока, которые забрал противник
        enemy_got_player_cards = [
            c for c in battle['enemy_collected'] if c['owner'] == 'player'
        ]
        for c in enemy_got_player_cards:
            if 'player_card_id' in c:
                PlayerCard.objects.filter(id=c['player_card_id']).delete()
        
        # Добавляем в коллекцию карты, которые забрал игрок
        for c in battle['player_collected']:
            if c['owner'] == 'enemy':
                # Находим мастер-карту по имени
                master_card = Card.objects.filter(name=c['name']).first()
                if master_card:
                    PlayerCard.objects.create(owner=request.user, card=master_card)
        
        # Сохраняем историю боя
        Battle.objects.create(
            player=request.user,
            player_points=battle['player_points'],
            enemy_points=battle['enemy_points'],
            coins_earned=reward,
            won=won,
        )
    
    # Очищаем сессию
    del request.session['battle']
    
    return JsonResponse({
        'reward': reward,
        'won': won,
        'coins': profile.coins,
        'player_points': battle['player_points'],
        'enemy_points': battle['enemy_points'],
    })

def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        if password1 != password2:
            return render(request, 'registration/signup.html', {'error': 'Пароли не совпадают'})
        
        if User.objects.filter(username=username).exists():
            return render(request, 'registration/signup.html', {'error': 'Имя пользователя занято'})
        
        # from django.contrib.auth.models import User
        user = User.objects.create_user(username=username, password=password1)
        user.save()
        login(request, user)
        return redirect('shop')
    
    return render(request, 'registration/signup.html')

@login_required
@require_POST
def clear_deck(request):
    """Очищает всю колоду игрока"""
    deck, _ = Deck.objects.get_or_create(owner=request.user)
    deck.slots.all().update(card=None)
    return JsonResponse({'status': 'ok'})

@login_required
@require_POST
def sell_card(request):
    """Продажа карты из коллекции"""
    card_uid = request.POST.get('uid')
    
    if not card_uid:
        return JsonResponse({'error': 'Не указан ID карты'}, status=400)
    
    # Находим карту игрока
    try:
        player_card = PlayerCard.objects.get(uid=card_uid, owner=request.user)
    except PlayerCard.DoesNotExist:
        return JsonResponse({'error': 'Карта не найдена'}, status=404)
    
    # Проверяем, не в колоде ли эта карта
    deck = Deck.objects.get(owner=request.user)
    if deck.slots.filter(card=player_card).exists():
        return JsonResponse({'error': 'Нельзя продать карту из колоды! Сначала убери её из колоды.'}, status=400)
    
     # Получаем цену продажи из модели
    price = player_card.card.sell_price
    
    # Удаляем карту и начисляем монеты
    with transaction.atomic():
        player_card.delete()
        profile = request.user.profile
        profile.coins += price
        profile.save()
    
    return JsonResponse({
        'status': 'ok',
        'price': price,
        'new_coins': profile.coins
    })

@login_required
def battle_arena(request):
    """Главный экран арены боя"""
    ensure_profile(request.user)
    deck = Deck.objects.get(owner=request.user)
    deck_cards = [slot.card for slot in deck.slots.filter(card__isnull=False)]
    
    if len(deck_cards) < 5:
        return render(request, 'game/battle_arena.html', {
            'coins': request.user.profile.coins,
            'error': f'Нужно 5 карт в колоде! Сейчас: {len(deck_cards)}/5',
            'deck_count': len(deck_cards),
        })
    
    return render(request, 'game/battle_arena.html', {
        'coins': request.user.profile.coins,
        'deck_count': len(deck_cards),
    })

@login_required
@require_POST
def start_battle_arena(request):
    """Начинаем бой 5 на 5"""
    deck = Deck.objects.get(owner=request.user)
    player_cards = [slot.card for slot in deck.slots.filter(card__isnull=False)]
    
    if len(player_cards) < 5:
        return JsonResponse({'error': 'Нужно 5 карт'}, status=400)
    
    # Создаём карты бота (случайные)
    bot_cards = []
    for _ in range(5):
        card = Card.objects.order_by('?').first()
        bot_cards.append({
            'id': str(uuid.uuid4()),
            'name': card.name,
            'type': card.type,
            'hp': card.hp,
            'max_hp': card.hp,
            'atk': card.atk,
            'rarity': card.rarity,
            'attack_name': card.attack_name,
            'image': card.image if card.image else '',
            'ability': card.ability,
        })
    
    # Формируем карты игрока
    player_cards_data = []
    for pc in player_cards:
        player_cards_data.append({
            'id': str(pc.uid),
            'name': pc.card.name,
            'type': pc.card.type,
            'hp': pc.current_hp,  # ← ИСПРАВЛЕНО
            'max_hp': pc.current_hp,  # ← ИСПРАВЛЕНО
            'atk': pc.current_atk,  # ← ИСПРАВЛЕНО
            'rarity': pc.card.rarity,
            'attack_name': pc.card.attack_name,
            'ability': pc.card.ability,
            'image': pc.card.image if pc.card.image else '',
            'db_id': pc.id,
            'level': pc.level,  # ← ДОБАВЛЕНО
    })
    
    # Сохраняем состояние боя
    request.session['battle_arena'] = {
        'player_cards': player_cards_data,
        'bot_cards': bot_cards,
        'turn': 'player',
        'log': ['⚔️ Бой начался!'],
        'game_over': False,
        'winner': None,
    }
    request.session.modified = True
    
    return JsonResponse({
        'player_cards': player_cards_data,
        'bot_cards': bot_cards,
    })

@login_required
@require_POST
def battle_attack(request):
    """Атака картой игрока с учётом способностей"""
    if 'battle_arena' not in request.session:
        return JsonResponse({'error': 'Бой не начат'}, status=400)
    
    battle = request.session['battle_arena']
    
    if battle['game_over']:
        return JsonResponse({'error': 'Бой уже закончен'}, status=400)
    
    if battle['turn'] != 'player':
        return JsonResponse({'error': 'Не ваш ход'}, status=400)
    
    attacker_id = request.POST.get('attacker_id')
    target_id = request.POST.get('target_id')
    
    # Находим карты
    attacker = next((c for c in battle['player_cards'] if c['id'] == attacker_id), None)
    target = next((c for c in battle['bot_cards'] if c['id'] == target_id), None)
    
    print(f" ОТЛАДКА: Атакующий='{attacker['name'] if attacker else None}', Способность='{attacker.get('ability') if attacker else None}'")
    
    if not attacker or not target:
        return JsonResponse({'error': 'Карта не найдена'}, status=400)
    
    if attacker['hp'] <= 0:
        return JsonResponse({'error': 'Эта карта уже выбыла'}, status=400)
    
    # === 1. ПРОВЕРКА ПРОВОКАЦИИ (Taunt) ===
    bot_taunt_cards = [c for c in battle['bot_cards'] if c['hp'] > 0 and c.get('ability') == 'taunt']
    if bot_taunt_cards and target not in bot_taunt_cards:
        return JsonResponse({'error': 'Сначала нужно атаковать карту с Провокацией (🛡️)!'}, status=400)
    
    # === 2. Расчёт урона ===
    type_advantage = get_type_advantage(attacker['type'], target['type'])
    base_damage = attacker['atk']
    damage = int(base_damage * type_advantage)
    
    # Критический удар (10% шанс)
    is_critical = random.random() < 0.1
    if is_critical:
        damage = int(damage * 1.5)
    
    # Наносим урон
    target['hp'] = max(0, target['hp'] - damage)
    
    # === 3. Логируем + ВАМПИРИЗМ ===
    advantage_text = ''
    if type_advantage > 1:
        advantage_text = ' (Супер эффективно!)'
    elif type_advantage < 1:
        advantage_text = ' (Не очень эффективно...)'
    
    critical_text = ' КРИТ!' if is_critical else ''
    log_msg = f'{attacker["name"]} → {target["name"]}: {damage} урона{advantage_text}{critical_text}'
    
    # Вампиризм: лечим атакующего на 50% от урона
    if attacker.get('ability') == 'lifesteal':
        heal_amount = max(1, int(damage * 0.5))
        old_hp = attacker['hp']
        attacker['hp'] = min(attacker['max_hp'], attacker['hp'] + heal_amount)
        log_msg += f' (Вампиризм: +{heal_amount} HP)'
        print(f"💚 ВАМПИРИЗМ: {attacker['name']} HP {old_hp} → {attacker['hp']} (макс: {attacker['max_hp']})")
    
    battle['log'].append(log_msg)
    
    # === 4. СМЕРТЕЛЬНЫЙ ХРИП (Deathrattle) цели ===
    deathrattle_damage = 0
    if target['hp'] <= 0 and target.get('ability') == 'deathrattle':
        alive_player_cards = [c for c in battle['player_cards'] if c['hp'] > 0]
        if alive_player_cards:
            death_target = random.choice(alive_player_cards)
            deathrattle_damage = 5
            death_target['hp'] = max(0, death_target['hp'] - deathrattle_damage)
            battle['log'].append(f'💀 {target["name"]} погибает и наносит {deathrattle_damage} урона {death_target["name"]}!')
        else:
            battle['log'].append(f'💀 {target["name"]} погибает (Смертельный хрип не сработал).')
    elif target['hp'] <= 0:
        battle['log'].append(f'💀 {target["name"]} выбывает!')
    
    # === 5. Передаём ход боту ===
    battle['turn'] = 'bot'
    request.session['battle_arena'] = battle
    request.session.modified = True
    
    # Ход бота
    bot_response = None
    if not battle['game_over']:
        bot_response = bot_turn(battle)
    
    # === 6. Проверка конца игры ===
    player_alive = any(c['hp'] > 0 for c in battle['player_cards'])
    bot_alive = any(c['hp'] > 0 for c in battle['bot_cards'])
    
    if not player_alive:
        battle['game_over'] = True
        battle['winner'] = 'bot'
        battle['log'].append('🏆 Бот победил!')
    elif not bot_alive:
        battle['game_over'] = True
        battle['winner'] = 'player'
        battle['log'].append('🎉 Вы победили!')
        profile = request.user.profile
        profile.coins += 50
        profile.save()
        battle['reward'] = 50
    
    request.session['battle_arena'] = battle
    request.session.modified = True
    
    return JsonResponse({
        'attacker': attacker,
        'target': target,
        'damage': damage,
        'is_critical': is_critical,
        'type_advantage': type_advantage,
        'target_defeated': target['hp'] <= 0,
        'deathrattle_damage': deathrattle_damage,
        'bot_response': bot_response,
        'player_cards': battle['player_cards'],
        'bot_cards': battle['bot_cards'],
        'log': battle['log'][-5:],
        'game_over': battle['game_over'],
        'winner': battle.get('winner'),
        'reward': battle.get('reward', 0),
        'turn': battle['turn'],
    })


def bot_turn(battle):
    """Ход бота с учётом способностей"""
    alive_bot_cards = [c for c in battle['bot_cards'] if c['hp'] > 0]
    alive_player_cards = [c for c in battle['player_cards'] if c['hp'] > 0]
    
    if not alive_bot_cards or not alive_player_cards:
        return None
    
    attacker = random.choice(alive_bot_cards)
    
    # Бот обязан атаковать карту с Провокацией, если она есть у игрока
    player_taunt_cards = [c for c in alive_player_cards if c.get('ability') == 'taunt']
    if player_taunt_cards:
        target = random.choice(player_taunt_cards)
    else:
        target = random.choice(alive_player_cards)
    
    # Расчёт урона
    type_advantage = get_type_advantage(attacker['type'], target['type'])
    damage = int(attacker['atk'] * type_advantage)
    
    is_critical = random.random() < 0.1
    if is_critical:
        damage = int(damage * 1.5)
    
    target['hp'] = max(0, target['hp'] - damage)
    
    advantage_text = ''
    if type_advantage > 1:
        advantage_text = ' (Супер эффективно!)'
    elif type_advantage < 1:
        advantage_text = ' (Не очень эффективно...)'
    
    critical_text = ' КРИТ!' if is_critical else ''
    log_msg = f'🤖 {attacker["name"]} → {target["name"]}: {damage} урона{advantage_text}{critical_text}'
    
    # Вампиризм бота
    if attacker.get('ability') == 'lifesteal':
        heal_amount = max(1, int(damage * 0.5))
        attacker['hp'] = min(attacker['max_hp'], attacker['hp'] + heal_amount)
        log_msg += f' (Вампиризм: +{heal_amount} HP)'
    
    battle['log'].append(log_msg)
    
    # Смертельный хрип цели
    if target['hp'] <= 0 and target.get('ability') == 'deathrattle':
        alive_bot = [c for c in battle['bot_cards'] if c['hp'] > 0]
        if alive_bot:
            death_target = random.choice(alive_bot)
            death_target['hp'] = max(0, death_target['hp'] - 5)
            battle['log'].append(f'💀 {target["name"]} наносит 5 урона {death_target["name"]} перед смертью!')
    elif target['hp'] <= 0:
        battle['log'].append(f'💀 {target["name"]} выбывает!')
    
    # Возвращаем ход игроку
    battle['turn'] = 'player'
    
    return {
        'attacker': attacker,
        'target': target,
        'damage': damage,
        'is_critical': is_critical,
        'type_advantage': type_advantage,
        'target_defeated': target['hp'] <= 0,
    }


def get_type_advantage(attacker_type, defender_type):
    """Система преимуществ типов"""
    advantages = {
        'fire': {'grass': 1.5, 'water': 0.7, 'ice': 1.2},
        'water': {'fire': 1.5, 'earth': 1.2, 'electric': 0.7},
        'grass': {'water': 1.5, 'earth': 1.2, 'fire': 0.7},
        'electric': {'water': 1.5, 'ice': 1.2},
        'ice': {'grass': 1.3, 'earth': 1.2},
        'earth': {'fire': 1.3, 'electric': 1.5},
        'dark': {'light': 1.5},
        'light': {'dark': 1.5},
    }
    
    if attacker_type in advantages:
        if defender_type in advantages[attacker_type]:
            return advantages[attacker_type][defender_type]
    
    return 1.0

@login_required
def craft_page(request):
    """Страница крафта карт"""
    ensure_profile(request.user)
    
    # Получаем все карты игрока, сгруппированные по редкости
    player_cards = PlayerCard.objects.filter(owner=request.user).select_related('card')
    
    cards_by_rarity = {
        'common': [],
        'rare': [],
        'epic': [],
        'legendary': [],
    }
    
    for pc in player_cards:
        rarity = pc.card.rarity
        if rarity in cards_by_rarity:
            cards_by_rarity[rarity].append({
                'uid': str(pc.uid),
                'name': pc.card.name,
                'type': pc.card.type,
                'image': pc.card.image if pc.card.image else '',
                'rarity': rarity,
            })
    
    return render(request, 'game/craft.html', {
        'coins': request.user.profile.coins,
        'cards_by_rarity': cards_by_rarity,
    })

@login_required
@require_POST
def craft_cards(request):
    """Крафт карт: 3 карты одной редкости → 1 карта следующей редкости"""
    ensure_profile(request.user)
    
    # Получаем список UID карт для крафта
    card_uids = request.POST.getlist('card_uids')
    
    if len(card_uids) != 3:
        return JsonResponse({'error': 'Нужно выбрать ровно 3 карты'}, status=400)
    
    # Получаем карты из базы
    player_cards = PlayerCard.objects.filter(uid__in=card_uids, owner=request.user).select_related('card')
    
    if player_cards.count() != 3:
        return JsonResponse({'error': 'Карты не найдены'}, status=404)
    
    # Проверяем, что все карты одной редкости
    rarities = set(pc.card.rarity for pc in player_cards)
    if len(rarities) > 1:
        return JsonResponse({'error': 'Все карты должны быть одной редкости'}, status=400)
    
    rarity = rarities.pop()
    
    # Определяем следующую редкость
    rarity_upgrade = {
        'common': 'rare',
        'rare': 'epic',
        'epic': 'legendary',
    }
    
    if rarity not in rarity_upgrade:
        return JsonResponse({'error': 'Легендарные карты нельзя улучшить'}, status=400)
    
    new_rarity = rarity_upgrade[rarity]
    
    # Проверяем, что карты не в колоде
    deck = Deck.objects.get(owner=request.user)
    for pc in player_cards:
        if deck.slots.filter(card=pc).exists():
            return JsonResponse({'error': f'Карта "{pc.card.name}" находится в колоде! Уберите её сначала.'}, status=400)
    
    with transaction.atomic():
        # Удаляем 3 карты
        player_cards.delete()
        
        # Создаём новую карту случайной редкости
        new_card = Card.objects.filter(rarity=new_rarity).order_by('?').first()
        if new_card:
            crafted_card = PlayerCard.objects.create(owner=request.user, card=new_card)
            crafted_data = {
                'uid': str(crafted_card.uid),
                'name': new_card.name,
                'type': new_card.type,
                'rarity': new_rarity,
                'image': new_card.image if new_card.image else '',
            }
        else:
            return JsonResponse({'error': 'Ошибка создания карты'}, status=500)
    
    return JsonResponse({
        'status': 'ok',
        'crafted_card': crafted_data,
        'message': f'Успешно скрафчено! Получена карта редкости: {new_rarity}'
    })

@login_required
@require_POST
def upgrade_card(request):
    """Прокачка карты: жертвуем карты той же редкости для повышения уровня"""
    target_uid = request.POST.get('target_uid')
    sacrifice_uids = request.POST.getlist('sacrifice_uids')
    
    if not target_uid:
        return JsonResponse({'error': 'Не указана карта для прокачки'}, status=400)
    
    # Находим целевую карту
    try:
        target_card = PlayerCard.objects.get(uid=target_uid, owner=request.user)
    except PlayerCard.DoesNotExist:
        return JsonResponse({'error': 'Карта не найдена'}, status=404)
    
    # Проверяем, не в колоде ли она
    deck = Deck.objects.get(owner=request.user)
    if deck.slots.filter(card=target_card).exists():
        return JsonResponse({'error': 'Нельзя прокачать карту, которая в колоде!'}, status=400)
    
    # Проверяем максимальный уровень
    if target_card.level >= target_card.max_level:
        return JsonResponse({'error': f'Карта уже максимального уровня ({target_card.max_level})!'}, status=400)
    
    # Проверяем количество карт для прокачки
    required_cards = target_card.upgrade_cost
    if len(sacrifice_uids) < required_cards:
        return JsonResponse({
            'error': f'Нужно {required_cards} карт для прокачки, выбрано {len(sacrifice_uids)}'
        }, status=400)
    
    # Получаем карты для жертвоприношения
    sacrifice_cards = PlayerCard.objects.filter(
        uid__in=sacrifice_uids[:required_cards], 
        owner=request.user
    ).select_related('card')
    
    if sacrifice_cards.count() < required_cards:
        return JsonResponse({'error': 'Карты не найдены'}, status=404)
    
    # Проверяем, что все карты одной редкости с целевой
    target_rarity = target_card.card.rarity
    for sc in sacrifice_cards:
        if sc.card.rarity != target_rarity:
            return JsonResponse({
                'error': f'Все карты должны быть редкости "{target_rarity}"'
            }, status=400)
        
        # Проверяем, не в колоде ли они
        if deck.slots.filter(card=sc).exists():
            return JsonResponse({
                'error': f'Карта "{sc.card.name}" в колоде! Уберите её сначала.'
            }, status=400)
        
        # Нельзя жертвовать ту же карту
        if sc.uid == target_card.uid:
            return JsonResponse({'error': 'Нельзя жертвовать ту же карту!'}, status=400)
    
    with transaction.atomic():
        # Удаляем жертвенные карты
        sacrifice_cards.delete()
        
        # Повышаем уровень
        target_card.level += 1
        target_card.save()
    
    return JsonResponse({
        'status': 'ok',
        'new_level': target_card.level,
        'new_hp': target_card.current_hp,
        'new_atk': target_card.current_atk,
        'max_level': target_card.max_level,
        'message': f'Карта улучшена до уровня {target_card.level}!'
    })

@login_required
def get_cards_by_rarity(request, rarity):
    """API: получить карты игрока по редкости (для прокачки)"""
    exclude_uid = request.GET.get('exclude')
    
    cards = PlayerCard.objects.filter(
        owner=request.user, 
        card__rarity=rarity
    ).select_related('card')
    
    if exclude_uid:
        cards = cards.exclude(uid=exclude_uid)
    
    cards_data = [{
        'uid': str(pc.uid),
        'name': pc.card.name,
        'rarity': pc.card.rarity,
        'level': pc.level,
        'image': pc.card.image if pc.card.image else '',
    } for pc in cards]
    
    return JsonResponse({'cards': cards_data})