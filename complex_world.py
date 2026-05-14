#!/usr/bin/env python3
import random
import math
import json
import os


class Concept:
    def __init__(self, name, concept_type='object'):
        self.name = name
        self.activation = 0.0
        self.connections = {}
        self.properties = {}
        self.type = concept_type
        self.experiences = []
        self.activation_history = []
        self.creativity_score = 0.0
        self.abstract_level = 0

    def activate(self, amount=1.0):
        self.activation = min(1.0, self.activation + amount)
        self.activation_history.append((len(self.activation_history), self.activation))
        if len(self.activation_history) > 100:
            self.activation_history.pop(0)

    def decay(self):
        self.activation = max(0.0, self.activation * 0.9)

    def connect_to(self, other, weight=0.5):
        self.connections[other.name] = weight

    def spread_activation(self, concept_network, depth=0):
        if depth > 4:
            return
        for other_name, weight in self.connections.items():
            if other_name in concept_network:
                activation_spread = self.activation * weight * (0.4 - depth * 0.08)
                concept_network[other_name].activate(activation_spread)
                concept_network[other_name].spread_activation(concept_network, depth + 1)

    def get_avg_activation(self, window=10):
        if not self.activation_history:
            return 0.0
        recent = self.activation_history[-window:]
        return sum(a[1] for a in recent) / len(recent)

    def detect_pattern(self, pattern_type='sustained'):
        recent = [a[1] for a in self.activation_history[-20:]]
        if not recent:
            return 0.0
        if pattern_type == 'sustained':
            return sum(recent) / len(recent)
        elif pattern_type == 'spike':
            return max(recent) - sum(recent) / len(recent)
        elif pattern_type == 'suppressed':
            avg = sum(recent) / len(recent)
            if avg < 0.2 and len([a for a in recent if a < 0.1]) > 15:
                return 1.0 - avg
        return 0.0


class WorldObject:
    def __init__(self, name, symbol, energy_value=0, is_good=True, is_poison=False, category='food',
                 season=None, time_of_day=None, hidden_property=None):
        self.name = name
        self.symbol = symbol
        self.energy_value = energy_value
        self.category = category
        self.season = season
        self.time_of_day = time_of_day
        self.hidden_property = hidden_property
        self.properties = {
            'energy_value': energy_value,
            'is_good': is_good,
            'poison': is_poison,
            'category': category,
            'season': season,
            'time_of_day': time_of_day,
            'hidden_property': hidden_property
        }
        self.discovery_count = 0


class CellAgent:
    def __init__(self, name):
        self.name = name
        self.energy = 150
        self.max_energy = 300
        self.x = random.randint(0, 19)
        self.y = random.randint(0, 19)
        
        self.concepts = {}
        self._init_concept_network()
        
        self.inner_state = {
            'hunger': 0.0,
            'satisfaction': 0.0,
            'fear': 0.0,
            'pain': 0.0,
            'curiosity': 0.3,
            'anxiety': 0.0,
            'boredom': 0.0,
            'creativity': 0.3,
            'loneliness': 0.0,
            'gratitude': 0.0,
            'confusion': 0.0,
            'confidence': 0.0,
            'frustration': 0.0,
            'altruism': 0.1
        }
        
        self.type_weights = {
            'self': 1.0,
            'feeling': 0.8,
            'action': 0.6,
            'object': 0.4,
            'abstract': 0.7,
            'attribute': 0.5,
            'meta': 0.5
        }
        self.word_weights = {}
        self.utterance_effects = {}
        self.type_order = ['self', 'feeling', 'abstract', 'attribute', 'action', 'object', 'meta']
        
        self.experience_log = []
        self.utterance_history = []
        self.meta_cognition = {}
        self.known_objects = set()
        
        self.social_interaction_count = 0
        self.last_interaction_step = 0
        self.consecutive_success = 0
        self.consecutive_failure = 0
        self.current_step = 0

    def _init_concept_network(self):
        basic_concepts = [
            ('我', 'self'), ('他者', 'self'), ('给予', 'action'), ('请求', 'action'), ('谢谢', 'feeling'),
            ('意识', 'meta'), ('思考', 'meta'), ('记忆', 'meta'), ('自己', 'meta'), ('反思', 'meta'),
            ('创造', 'meta'), ('进化', 'meta'), ('为什么', 'meta'), ('是不是', 'meta'), ('好像', 'meta'),
            ('应该', 'meta'), ('也许', 'meta'), ('一直', 'meta'), ('总是', 'meta'), ('吃', 'action'),
            ('走', 'action'), ('看', 'action'), ('躲', 'action'), ('找', 'action'), ('换', 'action'),
            ('问', 'action'), ('学', 'action'), ('谨慎', 'strategy'), ('冒险', 'strategy'), ('创新', 'strategy'),
            ('饿', 'feeling'), ('痛', 'feeling'), ('怕', 'feeling'), ('好', 'feeling'), ('开心', 'feeling'),
            ('焦虑', 'feeling'), ('无聊', 'feeling'), ('满意', 'feeling'), ('错', 'feeling'),
            ('孤独', 'feeling'), ('感激', 'feeling'), ('困惑', 'feeling'), ('自信', 'feeling'),
            ('挫败', 'feeling'), ('能量', 'attribute'), ('要', 'attribute'), ('想', 'attribute'),
            ('毒', 'attribute'), ('坏', 'attribute'), ('新', 'attribute'), ('存在', 'attribute'),
            ('陪伴', 'feeling'), ('探索', 'action'), ('好奇', 'feeling'), ('会', 'action'),
            ('能', 'action'), ('做不到', 'feeling'), ('信任', 'feeling'), ('分享', 'action'),
            ('合作', 'action'), ('交流', 'action')
        ]
        
        for name, concept_type in basic_concepts:
            self.concepts[name] = Concept(name, concept_type)
        
        self.concepts['我'].connect_to(self.concepts['意识'], 0.8)
        self.concepts['意识'].connect_to(self.concepts['思考'], 0.7)
        self.concepts['思考'].connect_to(self.concepts['反思'], 0.8)
        self.concepts['反思'].connect_to(self.concepts['创造'], 0.7)
        self.concepts['他者'].connect_to(self.concepts['给予'], 0.8)
        self.concepts['给予'].connect_to(self.concepts['感激'], 0.6)
        self.concepts['饿'].connect_to(self.concepts['请求'], 0.5)
        self.concepts['请求'].connect_to(self.concepts['他者'], 0.4)
        self.concepts['孤独'].connect_to(self.concepts['陪伴'], 0.6)
        self.concepts['好奇'].connect_to(self.concepts['探索'], 0.7)

    def update_state(self, world_time, other_agents):
        self.inner_state['hunger'] = max(0, 1.0 - self.energy / self.max_energy)
        self.inner_state['satisfaction'] = max(0, self.inner_state['satisfaction'] * 0.92)
        self.inner_state['fear'] = max(0, self.inner_state['fear'] * 0.88)
        self.inner_state['pain'] = max(0, self.inner_state['pain'] * 0.82)
        self.inner_state['curiosity'] = 0.3 + random.random() * 0.2
        self.inner_state['creativity'] = 0.3 + random.random() * 0.3
        
        hunger_avg = self.concepts['饿'].get_avg_activation(20)
        if hunger_avg > 0.5:
            self.inner_state['anxiety'] = min(1.0, hunger_avg * 1.5)
        else:
            self.inner_state['anxiety'] = max(0, self.inner_state['anxiety'] * 0.9)
        
        steps_since_interaction = self.current_step - self.last_interaction_step
        self.inner_state['loneliness'] = min(1.0, steps_since_interaction / 20)
        
        if self.social_interaction_count > 0:
            gratitude_factor = min(self.social_interaction_count / 10, 1.0)
            self.inner_state['gratitude'] = min(1.0, self.inner_state['gratitude'] * 0.95 + gratitude_factor * 0.1)
        
        if self.consecutive_success >= 3:
            self.inner_state['confidence'] = min(1.0, self.consecutive_success * 0.2)
        else:
            self.inner_state['confidence'] = max(0, self.inner_state['confidence'] * 0.9)
        
        if self.consecutive_failure >= 3:
            self.inner_state['frustration'] = min(1.0, self.consecutive_failure * 0.2)
        else:
            self.inner_state['frustration'] = max(0, self.inner_state['frustration'] * 0.9)
        
        confusion_indicators = [
            self.concepts['困惑'].activation if '困惑' in self.concepts else 0,
            self.concepts['为什么'].activation if '为什么' in self.concepts else 0
        ]
        self.inner_state['confusion'] = min(1.0, sum(confusion_indicators) / 2)
        
        self.inner_state['altruism'] = min(1.0, max(0.1, 
            self.inner_state['altruism'] + (self.inner_state['gratitude'] - 0.5) * 0.05))
        
        self._activate_thoughts(other_agents)

    def _activate_thoughts(self, other_agents):
        for name in self.concepts:
            self.concepts[name].decay()
        
        if self.inner_state['hunger'] > 0.2:
            self.concepts['饿'].activate(self.inner_state['hunger'] * 1.2)
            self.concepts['我'].activate(self.inner_state['hunger'] * 0.8)
            self.concepts['能量'].activate(self.inner_state['hunger'] * 0.7)
            self.concepts['要'].activate(self.inner_state['hunger'] * 0.6)
            self.concepts['想'].activate(self.inner_state['hunger'] * 0.5)
        
        if self.inner_state['fear'] > 0.2:
            self.concepts['怕'].activate(self.inner_state['fear'] * 1.1)
        
        if self.inner_state['satisfaction'] > 0.3:
            self.concepts['好'].activate(self.inner_state['satisfaction'])
            self.concepts['开心'].activate(self.inner_state['satisfaction'] * 0.8)
        
        if self.inner_state['loneliness'] > 0.2:
            self.concepts['孤独'].activate(self.inner_state['loneliness'] * 1.0)
            self.concepts['他者'].activate(self.inner_state['loneliness'] * 0.8)
            self.concepts['陪伴'].activate(self.inner_state['loneliness'] * 0.6)
        
        if self.inner_state['gratitude'] > 0.2:
            self.concepts['感激'].activate(self.inner_state['gratitude'] * 0.9)
            self.concepts['好'].activate(self.inner_state['gratitude'] * 0.7)
            self.concepts['他者'].activate(self.inner_state['gratitude'] * 0.6)
        
        if self.inner_state['confusion'] > 0.2:
            self.concepts['困惑'].activate(self.inner_state['confusion'] * 1.0)
            self.concepts['为什么'].activate(self.inner_state['confusion'] * 0.8)
        
        if self.inner_state['confidence'] > 0.3:
            self.concepts['自信'].activate(self.inner_state['confidence'] * 0.8)
            self.concepts['会'].activate(self.inner_state['confidence'] * 0.7)
        
        if self.inner_state['frustration'] > 0.3:
            self.concepts['挫败'].activate(self.inner_state['frustration'] * 0.8)
            self.concepts['错'].activate(self.inner_state['frustration'] * 0.7)
        
        if self.inner_state['curiosity'] > 0.4:
            self.concepts['好奇'].activate(self.inner_state['curiosity'] * 0.8)
            self.concepts['新'].activate(self.inner_state['curiosity'] * 0.6)
            self.concepts['探索'].activate(self.inner_state['curiosity'] * 0.5)
        
        if other_agents:
            self.concepts['他者'].activate(0.5)
            for agent in other_agents:
                if agent != self and abs(agent.x - self.x) <= 3 and abs(agent.y - self.y) <= 3:
                    self.concepts['陪伴'].activate(0.3)
        
        for _ in range(5):
            for name in list(self.concepts.keys()):
                self.concepts[name].spread_activation(self.concepts)

    def generate_utterance(self):
        active_concepts = []
        for name, c in self.concepts.items():
            if c.activation > 0.08:
                type_weight = self.type_weights.get(c.type, 0.5)
                adjusted_score = c.activation * type_weight * (1 + self._get_utterance_effect(name))
                active_concepts.append((name, c, adjusted_score))
        
        active_concepts.sort(key=lambda x: (-x[2], self.type_order.index(x[1].type) if x[1].type in self.type_order else len(self.type_order)))
        
        if not active_concepts:
            return ""
        
        utterance_parts = []
        used_concepts = set()
        current_type = None
        
        for name, concept, _ in active_concepts:
            if name in used_concepts:
                continue
            if current_type is None or concept.type != current_type:
                current_type = concept.type
                if random.random() < concept.activation * 0.8:
                    utterance_parts.append(name)
                    used_concepts.add(name)
                    if len(utterance_parts) >= 5:
                        break
        
        utterance = ''.join(utterance_parts)
        
        if utterance:
            if self.inner_state['fear'] > 0.4:
                if random.random() < 0.6:
                    utterance = utterance + '！'
            elif self.inner_state['hunger'] > 0.6:
                if random.random() < 0.4:
                    utterance = utterance + '...'
        
        if utterance:
            self.utterance_history.append({
                'utterance': utterance,
                'energy_before': self.energy,
                'state_before': self.inner_state.copy(),
                'timestamp': self.current_step
            })
        
        return utterance if utterance else ""

    def _get_utterance_effect(self, word):
        if word in self.utterance_effects:
            return self.utterance_effects[word]
        return 0.0

    def move(self, world, dx, dy):
        new_x = max(0, min(19, self.x + dx))
        new_y = max(0, min(19, self.y + dy))
        
        if not world.has_obstacle(new_x, new_y):
            self.x = new_x
            self.y = new_y
            return True
        return False

    def sense(self, world):
        nearby_objects = world.get_objects_near(self.x, self.y, 3)
        nearby_agents = world.get_agents_near(self.x, self.y, 3)
        
        for obj in nearby_objects:
            if obj.name not in self.known_objects:
                self.known_objects.add(obj.name)
                self.inner_state['curiosity'] = min(1.0, self.inner_state['curiosity'] + 0.1)
        
        return nearby_objects, nearby_agents

    def interact_with_object(self, obj):
        energy_change = obj.energy_value
        
        if obj.hidden_property == 'variable_effect':
            energy_change = energy_change * (0.5 + random.random())
        
        self.energy = max(0, min(self.max_energy, self.energy + energy_change))
        
        if energy_change > 0:
            self.inner_state['satisfaction'] = min(1.0, self.inner_state['satisfaction'] + energy_change / 80)
            self.inner_state['hunger'] = max(0, self.inner_state['hunger'] - energy_change / 60)
            self.consecutive_success += 1
            self.consecutive_failure = 0
        else:
            self.inner_state['fear'] = min(1.0, self.inner_state['fear'] + abs(energy_change) / 50)
            self.inner_state['pain'] = min(1.0, self.inner_state['pain'] + abs(energy_change) / 40)
            self.inner_state['hunger'] = max(0, self.inner_state['hunger'] + 0.1)
            self.inner_state['confusion'] = min(1.0, self.inner_state['confusion'] + 0.2)
            self.consecutive_failure += 1
            self.consecutive_success = 0
        
        self.experience_log.append({
            'action': 'eat',
            'object': obj.name,
            'energy_change': energy_change,
            'timestamp': self.current_step
        })
        
        return energy_change

    def interact_with_agent(self, other_agent):
        if other_agent == self:
            return
        
        self.social_interaction_count += 1
        self.last_interaction_step = self.current_step
        self.inner_state['loneliness'] = 0
        
        if self.inner_state['hunger'] > 0.5 and other_agent.energy > self.max_energy * 0.5:
            if other_agent.inner_state['altruism'] > 0.3:
                share_amount = min(20, other_agent.energy - 50)
                other_agent.energy -= share_amount
                self.energy += share_amount
                other_agent.inner_state['satisfaction'] = min(1.0, other_agent.inner_state['satisfaction'] + 0.1)
                self.inner_state['gratitude'] = min(1.0, self.inner_state['gratitude'] + 0.2)
                return f"{other_agent.name} 分享了食物给 {self.name}"
        
        return f"{self.name} 和 {other_agent.name} 交流"

    def learn_from_utterance(self, utterance):
        words = utterance.replace('，', ' ').replace('。', ' ').replace('！', ' ').replace('？', ' ').split()
        for word in words:
            if word in self.concepts:
                self.concepts[word].activate(0.5)

    def decide_action(self, world):
        nearby_objects, nearby_agents = self.sense(world)
        
        if self.inner_state['hunger'] > 0.6 and nearby_objects:
            best_obj = max(nearby_objects, key=lambda o: o.energy_value)
            return ('eat', best_obj)
        
        if self.inner_state['loneliness'] > 0.5 and nearby_agents:
            nearest_agent = min(nearby_agents, key=lambda a: abs(a.x - self.x) + abs(a.y - self.y))
            if nearest_agent != self:
                return ('interact', nearest_agent)
        
        if self.inner_state['curiosity'] > 0.5 and nearby_objects:
            unknown_objects = [o for o in nearby_objects if o.name not in self.known_objects]
            if unknown_objects:
                return ('explore', random.choice(unknown_objects))
        
        if self.inner_state['fear'] > 0.5:
            directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
            return ('move', random.choice(directions))
        
        if random.random() < 0.3:
            directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
            return ('move', random.choice(directions))
        
        if nearby_objects:
            return ('eat', random.choice(nearby_objects))
        
        return ('idle', None)


class ComplexWorld:
    def __init__(self):
        self.grid_size = 20
        self.objects = []
        self.agents = []
        self.time = 0
        self.day_length = 100
        self.season = 'spring'
        self.obstacles = set()
        self._generate_world()

    def _generate_world(self):
        for i in range(3):
            x, y = random.randint(0, 19), random.randint(0, 19)
            self.obstacles.add((x, y))
            self.obstacles.add((x+1, y))
            self.obstacles.add((x, y+1))
        
        self._spawn_objects()

    def _spawn_objects(self):
        self.objects = []
        
        object_templates = [
            ('apple', '🍎', 25, True, False, 'food', 'summer'),
            ('apple', '🍎', 25, True, False, 'food', 'summer'),
            ('bad_apple', '🍏', -18, False, True, 'food'),
            ('crystal', '💎', 45, True, False, 'crystal'),
            ('crystal', '💎', 45, True, False, 'crystal'),
            ('mushroom', '🍄', -30, False, True, 'food'),
            ('good_mushroom', '🍄', 20, True, False, 'food', 'autumn'),
            ('berry', '🫐', 15, True, False, 'food', 'spring'),
            ('poison_berry', '🫐', -20, False, True, 'food'),
            ('meat', '🥩', 55, True, False, 'food'),
            ('rotten_meat', '🥩', -25, False, True, 'food'),
            ('water', '💧', 8, True, False, 'water'),
            ('water', '💧', 8, True, False, 'water'),
            ('gold', '🪙', 60, True, False, 'treasure'),
            ('rock', '🪨', -12, False, False, 'obstacle'),
            ('mystery_fruit', '🔮', 30, True, False, 'food', None, None, 'variable_effect'),
            ('mystery_fruit', '🔮', 30, True, False, 'food', None, None, 'variable_effect'),
            ('flower', '🌸', 5, True, False, 'food', 'spring'),
            ('herb', '🌿', 10, True, False, 'food'),
        ]
        
        for template in object_templates:
            while True:
                x, y = random.randint(0, 19), random.randint(0, 19)
                if (x, y) not in self.obstacles and not self._has_object_at(x, y):
                    obj = WorldObject(*template)
                    obj.x, obj.y = x, y
                    self.objects.append(obj)
                    break

    def _has_object_at(self, x, y):
        return any(obj.x == x and obj.y == y for obj in self.objects)

    def has_obstacle(self, x, y):
        return (x, y) in self.obstacles

    def get_objects_near(self, x, y, radius):
        return [obj for obj in self.objects 
                if abs(obj.x - x) <= radius and abs(obj.y - y) <= radius]

    def get_agents_near(self, x, y, radius):
        return [agent for agent in self.agents 
                if abs(agent.x - x) <= radius and abs(agent.y - y) <= radius]

    def remove_object(self, obj):
        if obj in self.objects:
            self.objects.remove(obj)

    def update_time(self):
        self.time += 1
        
        if self.time % self.day_length == 0:
            self._spawn_objects()
        
        season_cycle = ['spring', 'summer', 'autumn', 'winter']
        self.season = season_cycle[(self.time // 500) % 4]

    def is_night(self):
        return (self.time % self.day_length) > self.day_length * 0.7

    def get_time_of_day(self):
        t = self.time % self.day_length
        if t < self.day_length * 0.25:
            return 'morning'
        elif t < self.day_length * 0.5:
            return 'noon'
        elif t < self.day_length * 0.75:
            return 'afternoon'
        else:
            return 'night'


def main():
    print("=" * 80)
    print("           复杂世界 - 多智能体社交模拟")
    print("=" * 80)
    print("\n核心特性:")
    print("  - 20x20 网格世界")
    print("  - 日夜循环系统")
    print("  - 季节变化")
    print("  - 多个智能体互动")
    print("  - 资源再生")
    print("  - 隐藏属性物体")
    print("  - 社交行为（分享、交流）")
    print("=" * 80)
    
    world = ComplexWorld()
    
    agent1 = CellAgent('小红')
    agent2 = CellAgent('小蓝')
    
    world.agents.append(agent1)
    world.agents.append(agent2)
    
    print(f"\n初始能量: {agent1.name}={agent1.energy}, {agent2.name}={agent2.energy}")
    print("=" * 80)
    
    step = 0
    while agent1.energy > 0 and agent2.energy > 0:
        step += 1
        
        world.update_time()
        time_of_day = world.get_time_of_day()
        
        print(f"\n=== 第 {step} 步 | {world.season} | {time_of_day} ===")
        
        for agent in world.agents:
            agent.current_step = step
            other_agents = [a for a in world.agents if a != agent]
            agent.update_state(world.time, other_agents)
            
            utterance = agent.generate_utterance()
            
            action_type, target = agent.decide_action(world)
            
            print(f"\n{agent.name}:")
            print(f"  位置: ({agent.x},{agent.y}) | 能量: {agent.energy:3d}")
            print(f"  饥饿: {agent.inner_state['hunger']:.2f} | 孤独: {agent.inner_state['loneliness']:.2f} | 自信: {agent.inner_state['confidence']:.2f}")
            if utterance:
                print(f"  说: \"{utterance}\"")
            
            if action_type == 'eat' and target:
                result = agent.interact_with_object(target)
                world.remove_object(target)
                print(f"  吃掉了 {target.name}, 能量变化: {result:+d}")
            
            elif action_type == 'move' and target:
                dx, dy = target
                if agent.move(world, dx, dy):
                    print(f"  移动到 ({agent.x},{agent.y})")
                else:
                    print(f"  无法移动")
            
            elif action_type == 'interact' and target:
                result = agent.interact_with_agent(target)
                print(f"  {result}")
            
            elif action_type == 'explore' and target:
                result = agent.interact_with_object(target)
                world.remove_object(target)
                print(f"  探索了 {target.name}, 能量变化: {result:+d}")
            
            agent.energy = max(0, agent.energy - 1)
        
        if step % 10 == 0:
            print("\n世界状态:")
            print(f"  时间: {world.time} | 季节: {world.season} | 物体数量: {len(world.objects)}")
        
        try:
            if step % 5 == 0:
                user_input = input("\n👉 输入 '继续' 或命令 (投放 apple/gold/berry): ").strip()
                if user_input.lower() in ['exit', 'quit', '退出']:
                    print("👋 再见！")
                    break
                if user_input.startswith('投放'):
                    obj_name = user_input.replace('投放', '').strip()
                    obj_map = {
                        'apple': ('apple', '🍎', 25, True, False, 'food'),
                        'gold': ('gold', '🪙', 60, True, False, 'treasure'),
                        'berry': ('berry', '🫐', 15, True, False, 'food'),
                        'meat': ('meat', '🥩', 55, True, False, 'food'),
                        'water': ('water', '💧', 8, True, False, 'water'),
                    }
                    if obj_name in obj_map:
                        obj = WorldObject(*obj_map[obj_name])
                        obj.x, obj.y = random.randint(0, 19), random.randint(0, 19)
                        world.objects.append(obj)
                        print(f"✨ 投放了一个 {obj_name}")
        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
    
    print(f"\n{'=' * 80}")
    print("模拟结束!")
    print(f"{'=' * 80}")
    print(f"\n最终状态:")
    print(f"{agent1.name}: 能量={agent1.energy}, 经验={len(agent1.experience_log)}")
    print(f"{agent2.name}: 能量={agent2.energy}, 经验={len(agent2.experience_log)}")


if __name__ == "__main__":
    main()
