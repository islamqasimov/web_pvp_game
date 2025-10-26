from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import random
import json

# Данные героев
HEROES = {
    'knight': {
        'name': 'Рыцарь',
        'health': 100,
        'attack_power': 15,
        'image': 'knight.png',
        'description': 'Благородный воин с мечом и щитом'
    },
    'mage': {
        'name': 'Маг',
        'health': 80,
        'attack_power': 20,
        'image': 'mage.png',
        'description': 'Владеет мощной магией огня'
    },
    'archer': {
        'name': 'Лучник',
        'health': 90,
        'attack_power': 18,
        'image': 'archer.png',
        'description': 'Быстрый и точный стрелок'
    },
    'warrior': {
        'name': 'Воин',
        'health': 120,
        'attack_power': 12,
        'image': 'warrior.png',
        'description': 'Сильный и выносливый боец'
    }
}

# Данные монстров
MONSTERS = {
    'goblin': {
        'name': 'Гоблин',
        'type': 'Слабый',
        'health': 60,
        'attack_power': 10,
        'image': 'goblin.png'
    },
    'orc': {
        'name': 'Орк',
        'type': 'Обычный',
        'health': 100,
        'attack_power': 15,
        'image': 'orc.png'
    },
    'dragon': {
        'name': 'Дракон',
        'type': 'Сильный',
        'health': 150,
        'attack_power': 20,
        'image': 'dragon.png'
    }
}


def index_view(request):
    """Главное меню игры"""
    return render(request, 'game/index.html')


@require_http_methods(["GET", "POST"])
def choose_view(request):
    """Выбор персонажа"""
    if request.method == 'POST':
        hero_id = request.POST.get('hero_id')
        player_name = request.POST.get('player_name', 'Герой')
        
        if hero_id in HEROES:
            hero = HEROES[hero_id].copy()
            hero['player_name'] = player_name
            hero['id'] = hero_id
            
            # Сохраняем в сессию
            request.session['hero'] = hero
            return redirect('enemy')
    
    return render(request, 'game/choose.html', {'heroes': HEROES})


@require_http_methods(["GET", "POST"])
def enemy_view(request):
    """Выбор противника"""
    if 'hero' not in request.session:
        return redirect('choose')
    
    if request.method == 'POST':
        monster_id = request.POST.get('monster_id')
        
        if monster_id in MONSTERS:
            monster = MONSTERS[monster_id].copy()
            monster['id'] = monster_id
            monster['current_health'] = monster['health']
            
            # Инициализируем здоровье героя
            hero = request.session['hero']
            hero['current_health'] = hero['health']
            request.session['hero'] = hero
            
            # Сохраняем монстра в сессию
            request.session['monster'] = monster
            request.session['battle_log'] = []
            request.session['turn_count'] = 0
            request.session['special_cooldown'] = 0
            
            return redirect('battle')
    
    return render(request, 'game/enemy.html', {'monsters': MONSTERS})


def battle_view(request):
    """Экран боя"""
    if 'hero' not in request.session or 'monster' not in request.session:
        return redirect('choose')
    
    hero = request.session['hero']
    monster = request.session['monster']
    battle_log = request.session.get('battle_log', [])
    special_cooldown = request.session.get('special_cooldown', 0)
    
    context = {
        'hero': hero,
        'monster': monster,
        'battle_log': battle_log,
        'special_cooldown': special_cooldown
    }
    
    return render(request, 'game/battle.html', context)


@require_http_methods(["POST"])
def attack_view(request):
    """Обработка атаки (AJAX)"""
    if 'hero' not in request.session or 'monster' not in request.session:
        return JsonResponse({'error': 'No active battle'}, status=400)
    
    hero = request.session['hero']
    monster = request.session['monster']
    battle_log = request.session.get('battle_log', [])
    turn_count = request.session.get('turn_count', 0)
    special_cooldown = request.session.get('special_cooldown', 0)
    
    data = json.loads(request.body)
    attack_type = data.get('type', 'normal')
    
    # Герой атакует
    if attack_type == 'special' and special_cooldown == 0:
        damage = random.randint(hero['attack_power'] * 2, hero['attack_power'] * 3)
        special_cooldown = 3
        battle_log.append(f"💥 {hero['player_name']} использует СПЕЦАТАКУ и наносит {damage} урона!")
    else:
        damage = random.randint(hero['attack_power'] - 3, hero['attack_power'] + 5)
        battle_log.append(f"⚔️ {hero['player_name']} атакует и наносит {damage} урона!")
    
    monster['current_health'] -= damage
    monster['current_health'] = max(0, monster['current_health'])
    
    # Проверка победы
    if monster['current_health'] <= 0:
        request.session['result'] = 'victory'
        request.session['hero'] = hero
        request.session['monster'] = monster
        request.session['battle_log'] = battle_log
        return JsonResponse({
            'hero_health': hero['current_health'],
            'monster_health': 0,
            'log': battle_log,
            'game_over': True,
            'result': 'victory',
            'special_cooldown': special_cooldown
        })
    
    # Монстр атакует
    monster_damage = random.randint(monster['attack_power'] - 2, monster['attack_power'] + 4)
    battle_log.append(f"🔥 {monster['name']} атакует и наносит {monster_damage} урона!")
    hero['current_health'] -= monster_damage
    hero['current_health'] = max(0, hero['current_health'])
    
    # Проверка поражения
    if hero['current_health'] <= 0:
        request.session['result'] = 'defeat'
        request.session['hero'] = hero
        request.session['monster'] = monster
        request.session['battle_log'] = battle_log
        return JsonResponse({
            'hero_health': 0,
            'monster_health': monster['current_health'],
            'log': battle_log,
            'game_over': True,
            'result': 'defeat',
            'special_cooldown': special_cooldown
        })
    
    # Обновляем кулдаун
    if special_cooldown > 0:
        special_cooldown -= 1
    
    turn_count += 1
    
    # Сохраняем состояние
    request.session['hero'] = hero
    request.session['monster'] = monster
    request.session['battle_log'] = battle_log
    request.session['turn_count'] = turn_count
    request.session['special_cooldown'] = special_cooldown
    
    return JsonResponse({
        'hero_health': hero['current_health'],
        'monster_health': monster['current_health'],
        'log': battle_log,
        'game_over': False,
        'special_cooldown': special_cooldown
    })


def result_view(request):
    """Результат боя"""
    if 'result' not in request.session:
        return redirect('index')
    
    result = request.session['result']
    hero = request.session.get('hero')
    monster = request.session.get('monster')
    battle_log = request.session.get('battle_log', [])
    
    context = {
        'result': result,
        'hero': hero,
        'monster': monster,
        'battle_log': battle_log
    }
    
    return render(request, 'game/result.html', context)
