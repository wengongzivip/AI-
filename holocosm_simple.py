#!/usr/bin/env python3
import random
import math

class Concept:
    def __init__(self, name, concept_type='object'):
        self.name = name
        self.activation = 0.0
        self.connections = {}
        self.type = concept_type
        self.activation_history = []
        self.emergence_level = 0

    def activate(self, amount=1.0):
        self.activation = min(1.0, self.activation + amount)
        self.activation_history.append((len(self.activation_history), self.activation))
        if len(self.activation_history) > 100:
            self.activation_history.pop(0)

    def decay(self):
        self.activation = max(0.0, self.activation * 0.85)

    def connect_to(self, other, weight=0.5):
        self.connections[other.name] = weight

    def spread_activation(self, concept_network, depth=0, visited=None):
        if visited is None:
            visited = set()
        if depth > 4 or self.name in visited:
            return
        visited.add(self.name)
        for other_name, weight in self.connections.items():
            if other_name in concept_network:
                activation_spread = self.activation * weight * (0.4 - depth * 0.07)
                concept_network[other_name].activate(activation_spread)
                concept_network[other_name].spread_activation(concept_network, depth + 1, visited)

class WorldObject:
    def __init__(self, name, symbol, x, y, z, energy_value=0, is_good=True, is_poison=False):
        self.name = name
        self.symbol = symbol
        self.x = x
        self.y = y
        self.z = z
        self.energy_value = energy_value
        self.is_good = is_good
        self.is_poison = is_poison

class HollowCell:
    def __init__(self, name):
        self.name = name
        self.x = random.randint(0, 29)
        self.y = random.randint(0, 29)
        self.z = random.randint(0, 5)
        
        self.energy = 150
        self.max_energy = 400
        self.mass = 1.0
        
        self.concepts = {}
        self._init_concept_network()
        
        self.inner_state = {
            'hunger': 0.0, 'satisfaction': 0.0, 'fear': 0.0, 'pain': 0.0,
            'curiosity': 0.3, 'anxiety': 0.0, 'loneliness': 0.0, 'gratitude': 0.0,
            'confusion': 0.0, 'confidence': 0.0, 'frustration': 0.0, 'altruism': 0.1,
            'excitement': 0.0, 'sadness': 0.0, 'trust': 0.2, 'joy': 0.0,
            'pride': 0.0, 'shame': 0.0, 'envy': 0.0, 'hope': 0.2,
            'despair': 0.0, 'wonder': 0.0, 'doubt': 0.0, 'determination': 0.0
        }
        
        self.type_weights = {
            'self': 1.0, 'feeling': 0.8, 'action': 0.6, 'object': 0.4,
            'abstract': 0.7, 'social': 0.75, 'emotion': 0.85
        }
        self.type_order = ['self', 'emotion', 'feeling', 'abstract', 'social', 'action', 'object']
        
        self.experience_log = []
        self.utterance_history = []
        self.known_objects = set()
        self.social_interaction_count = 0
        self.last_interaction_step = 0
        self.consecutive_success = 0
        self.consecutive_failure = 0
        self.current_step = 0

    def _init_concept_network(self):
        basic_concepts = [
            ('我', 'self'), ('他者', 'self'), ('给予', 'action'), ('请求', 'action'), ('谢谢', 'feeling'),
            ('意识', 'abstract'), ('思考', 'abstract'), ('反思', 'abstract'), ('创造', 'abstract'),
            ('为什么', 'abstract'), ('好像', 'abstract'), ('应该', 'abstract'),
            ('吃', 'action'), ('走', 'action'), ('躲', 'action'), ('找', 'action'),
            ('饿', 'feeling'), ('痛', 'feeling'), ('怕', 'feeling'), ('好', 'feeling'),
            ('开心', 'feeling'), ('焦虑', 'feeling'), ('满意', 'feeling'), ('错', 'feeling'),
            ('孤独', 'feeling'), ('感激', 'feeling'), ('困惑', 'feeling'), ('自信', 'feeling'),
            ('挫败', 'feeling'), ('能量', 'object'), ('要', 'action'), ('想', 'action'),
            ('毒', 'object'), ('坏', 'feeling'), ('新', 'object'),
            ('陪伴', 'social'), ('探索', 'action'), ('好奇', 'feeling'), ('会', 'action'),
            ('能', 'action'), ('做不到', 'feeling'), ('信任', 'social'), ('分享', 'action'),
            ('合作', 'action'), ('交流', 'action'), ('爱', 'emotion'), ('恨', 'emotion'),
            ('快乐', 'emotion'), ('悲伤', 'emotion'), ('愤怒', 'emotion'), ('平静', 'emotion'),
            ('期待', 'emotion'), ('失望', 'emotion'), ('希望', 'emotion'), ('绝望', 'emotion'),
            ('敬畏', 'emotion'), ('惊奇', 'emotion'), ('骄傲', 'emotion'), ('羞愧', 'emotion'),
            ('怀疑', 'emotion'), ('世界', 'abstract'), ('生命', 'abstract'), ('时间', 'abstract'),
            ('空间', 'abstract'), ('意义', 'abstract'), ('美', 'abstract'), ('自由', 'abstract'),
            ('关系', 'social'), ('群体', 'social'), ('个体', 'social'), ('归属', 'social'),
            ('尊重', 'social'), ('忠诚', 'social'), ('牺牲', 'social')
        ]
        
        for name, concept_type in basic_concepts:
            self.concepts[name] = Concept(name, concept_type)
        
        connections = [
            ('我', '意识', 0.8), ('意识', '思考', 0.7), ('思考', '反思', 0.8), ('反思', '创造', 0.7),
            ('他者', '给予', 0.8), ('给予', '感激', 0.6), ('饿', '请求', 0.5), ('请求', '他者', 0.4),
            ('孤独', '陪伴', 0.6), ('好奇', '探索', 0.7), ('快乐', '满意', 0.8), ('悲伤', '孤独', 0.6),
            ('爱', '给予', 0.7), ('信任', '合作', 0.8), ('希望', '探索', 0.6), ('怕', '躲', 0.7),
            ('思考', '意义', 0.5), ('时间', '生命', 0.5), ('空间', '世界', 0.5), ('美', '快乐', 0.6),
            ('善', '感激', 0.6), ('创造', '创新', 0.8), ('学习', '好奇', 0.6), ('好奇', '新', 0.7)
        ]
        
        for src, dst, weight in connections:
            if src in self.concepts and dst in self.concepts:
                self.concepts[src].connect_to(self.concepts[dst], weight)

    def update_state(self, world_time, other_cells):
        self.inner_state['hunger'] = max(0, 1.0 - self.energy / self.max_energy)
        self.inner_state['satisfaction'] = max(0, self.inner_state['satisfaction'] * 0.92)
        self.inner_state['fear'] = max(0, self.inner_state['fear'] * 0.88)
        self.inner_state['pain'] = max(0, self.inner_state['pain'] * 0.82)
        
        hunger_avg = len([h for h in self.experience_log[-20:] if 'hunger' in str(h)]) / 20.0 if self.experience_log else 0
        if hunger_avg > 0.3:
            self.inner_state['anxiety'] = min(1.0, hunger_avg * 2)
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
            self.inner_state['despair'] = min(1.0, self.inner_state['despair'] + 0.1)
        else:
            self.inner_state['frustration'] = max(0, self.inner_state['frustration'] * 0.9)
            self.inner_state['despair'] = max(0, self.inner_state['despair'] * 0.9)
        
        confusion_score = len([e for e in self.experience_log[-10:] if 'failure' in str(e)]) / 10.0 if self.experience_log else 0
        self.inner_state['confusion'] = min(1.0, confusion_score)
        self.inner_state['doubt'] = self.inner_state['confusion'] * 0.7
        
        self.inner_state['altruism'] = min(1.0, max(0.1, 
            self.inner_state['altruism'] + (self.inner_state['gratitude'] - 0.5) * 0.05))
        
        self.inner_state['joy'] = self.inner_state['satisfaction'] * 0.8 + random.random() * 0.1
        self.inner_state['sadness'] = self.inner_state['loneliness'] * 0.7 + self.inner_state['frustration'] * 0.5
        
        nearby_cells = len([c for c in other_cells if self._distance_to(c) <= 4])
        self.inner_state['excitement'] = min(1.0, nearby_cells * 0.25 + random.random() * 0.1)
        
        self._activate_thoughts(other_cells)
        self._generate_emergent_concepts()

    def _distance_to(self, other):
        dx = self.x - other.x
        dy = self.y - other.y
        dz = self.z - other.z
        return math.sqrt(dx*dx + dy*dy + dz*dz)

    def _activate_thoughts(self, other_cells):
        for name in self.concepts:
            self.concepts[name].decay()
        
        state_mappings = [
            ('hunger', ['饿', '能量', '要', '想', '吃']),
            ('fear', ['怕', '躲']),
            ('satisfaction', ['好', '开心', '快乐', '满意']),
            ('loneliness', ['孤独', '他者', '陪伴']),
            ('gratitude', ['感激', '谢谢', '好', '他者']),
            ('confusion', ['困惑', '为什么', '怀疑']),
            ('confidence', ['自信', '会', '能']),
            ('frustration', ['挫败', '错', '做不到']),
            ('curiosity', ['好奇', '新', '探索']),
            ('joy', ['快乐', '满意']),
            ('sadness', ['悲伤', '难过']),
            ('hope', ['希望', '期待']),
            ('despair', ['绝望']),
            ('excitement', ['兴奋', '期待']),
            ('trust', ['信任', '相信']),
            ('pride', ['骄傲', '自信'])
        ]
        
        for state_name, concept_names in state_mappings:
            value = self.inner_state.get(state_name, 0)
            if value > 0.2:
                for concept_name in concept_names:
                    if concept_name in self.concepts:
                        self.concepts[concept_name].activate(value * 0.8)
        
        if other_cells:
            self.concepts['他者'].activate(0.5)
            for cell in other_cells:
                if cell != self and self._distance_to(cell) <= 4:
                    self.concepts['陪伴'].activate(0.3)
        
        for _ in range(5):
            visited = set()
            for name in list(self.concepts.keys()):
                if name not in visited:
                    self.concepts[name].spread_activation(self.concepts, visited=visited)

    def _generate_emergent_concepts(self):
        high_activation = [(n, c) for n, c in self.concepts.items() if c.activation > 0.5]
        if len(high_activation) >= 3:
            combinations = [(c1, c2) for i, c1 in enumerate(high_activation) for c2 in high_activation[i+1:]]
            for (n1, c1), (n2, c2) in combinations[:3]:
                combined_name = n1 + n2
                if combined_name not in self.concepts and random.random() < 0.15:
                    new_concept = Concept(combined_name, 'emergent')
                    new_concept.emergence_level = 1
                    self.concepts[combined_name] = new_concept
                    self.concepts[n1].connect_to(new_concept, 0.5)
                    self.concepts[n2].connect_to(new_concept, 0.5)

    def generate_utterance(self):
        active_concepts = []
        for name, c in self.concepts.items():
            if c.activation > 0.08:
                type_weight = self.type_weights.get(c.type, 0.5)
                adjusted_score = c.activation * type_weight
                if c.emergence_level > 0:
                    adjusted_score *= 1.3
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
            if current_type is None or concept.type != current_type or random.random() < 0.3:
                current_type = concept.type
                if random.random() < concept.activation * 0.8:
                    utterance_parts.append(name)
                    used_concepts.add(name)
                    if len(utterance_parts) >= 6:
                        break
        
        utterance = ''.join(utterance_parts)
        
        if utterance:
            if self.inner_state['fear'] > 0.4:
                if random.random() < 0.6:
                    utterance = utterance + '！'
            elif self.inner_state['hunger'] > 0.6:
                if random.random() < 0.4:
                    utterance = utterance + '...'
            elif self.inner_state['joy'] > 0.5:
                if random.random() < 0.3:
                    utterance = utterance + '！'
        
        if utterance:
            self.utterance_history.append({
                'utterance': utterance,
                'energy_before': self.energy,
                'timestamp': self.current_step
            })
        
        return utterance if utterance else ""

    def move(self, world, dx, dy, dz=0):
        new_x = max(0, min(29, self.x + dx))
        new_y = max(0, min(29, self.y + dy))
        new_z = max(0, min(5, self.z + dz))
        
        if not world.has_obstacle(new_x, new_y, new_z):
            self.x = new_x
            self.y = new_y
            self.z = new_z
            return True
        return False

    def sense(self, world):
        nearby_objects = world.get_objects_near(self.x, self.y, self.z, 4)
        nearby_cells = world.get_cells_near(self.x, self.y, self.z, 4)
        
        for obj in nearby_objects:
            if obj.name not in self.known_objects:
                self.known_objects.add(obj.name)
                self.inner_state['curiosity'] = min(1.0, self.inner_state['curiosity'] + 0.15)
        
        return nearby_objects, nearby_cells

    def interact_with_object(self, obj):
        energy_change = obj.energy_value
        
        self.energy = max(0, min(self.max_energy, self.energy + energy_change))
        
        if energy_change > 0:
            self.inner_state['satisfaction'] = min(1.0, self.inner_state['satisfaction'] + energy_change / 80)
            self.inner_state['hunger'] = max(0, self.inner_state['hunger'] - energy_change / 60)
            self.inner_state['joy'] = min(1.0, self.inner_state['joy'] + 0.1)
            self.consecutive_success += 1
            self.consecutive_failure = 0
        else:
            self.inner_state['fear'] = min(1.0, self.inner_state['fear'] + abs(energy_change) / 50)
            self.inner_state['pain'] = min(1.0, self.inner_state['pain'] + abs(energy_change) / 40)
            self.inner_state['hunger'] = max(0, self.inner_state['hunger'] + 0.1)
            self.inner_state['confusion'] = min(1.0, self.inner_state['confusion'] + 0.2)
            self.inner_state['sadness'] = min(1.0, self.inner_state['sadness'] + 0.1)
            self.consecutive_failure += 1
            self.consecutive_success = 0
        
        self.experience_log.append({
            'action': 'eat',
            'object': obj.name,
            'energy_change': energy_change,
            'timestamp': self.current_step
        })
        
        return energy_change

    def interact_with_cell(self, other_cell):
        if other_cell == self:
            return
        
        self.social_interaction_count += 1
        self.last_interaction_step = self.current_step
        self.inner_state['loneliness'] = 0
        self.inner_state['excitement'] = min(1.0, self.inner_state['excitement'] + 0.1)
        
        if self.inner_state['hunger'] > 0.5 and other_cell.energy > other_cell.max_energy * 0.5:
            if other_cell.inner_state['altruism'] > 0.3:
                share_amount = min(25, other_cell.energy - 50)
                other_cell.energy -= share_amount
                self.energy += share_amount
                other_cell.inner_state['satisfaction'] = min(1.0, other_cell.inner_state['satisfaction'] + 0.15)
                other_cell.inner_state['joy'] = min(1.0, other_cell.inner_state['joy'] + 0.1)
                self.inner_state['gratitude'] = min(1.0, self.inner_state['gratitude'] + 0.25)
                self.inner_state['trust'] = min(1.0, self.inner_state['trust'] + 0.15)
                return f"{other_cell.name} 分享了食物给 {self.name}"
        
        if self.inner_state['trust'] > 0.5 and other_cell.inner_state['trust'] > 0.5:
            return f"{self.name} 和 {other_cell.name} 建立了信任关系"
        
        return f"{self.name} 和 {other_cell.name} 交流"

    def decide_action(self, world):
        nearby_objects, nearby_cells = self.sense(world)
        
        if self.inner_state['hunger'] > 0.6 and nearby_objects:
            best_obj = max(nearby_objects, key=lambda o: o.energy_value)
            return ('eat', best_obj)
        
        if self.inner_state['loneliness'] > 0.5 and nearby_cells:
            nearest_cell = min(nearby_cells, key=lambda c: self._distance_to(c))
            if nearest_cell != self:
                return ('interact', nearest_cell)
        
        if self.inner_state['curiosity'] > 0.5 and nearby_objects:
            unknown_objects = [o for o in nearby_objects if o.name not in self.known_objects]
            if unknown_objects:
                return ('explore', random.choice(unknown_objects))
        
        if self.inner_state['fear'] > 0.5:
            directions = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)]
            return ('move', random.choice(directions))
        
        if random.random() < 0.4:
            directions = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)]
            return ('move', random.choice(directions))
        
        if nearby_objects:
            return ('eat', random.choice(nearby_objects))
        
        return ('idle', None)

class HoloCosm:
    def __init__(self):
        self.grid_size_x = 30
        self.grid_size_y = 30
        self.grid_size_z = 6
        self.objects = []
        self.cells = []
        self.time = 0
        self.day_length = 120
        self.season = 'spring'
        self.obstacles = set()
        self.temperature = 20.0
        self.weather = 'sunny'
        self._generate_world()

    def _generate_world(self):
        for i in range(6):
            x, y, z = random.randint(0, 29), random.randint(0, 29), random.randint(0, 3)
            for dx in range(2):
                for dy in range(2):
                    for dz in range(2):
                        self.obstacles.add((x+dx, y+dy, z+dz))
        
        self._spawn_objects()

    def _spawn_objects(self):
        self.objects = []
        
        object_templates = [
            ('apple', '🍎', 30, True, False),
            ('apple', '🍎', 30, True, False),
            ('apple', '🍎', 30, True, False),
            ('bad_apple', '🍏', -18, False, True),
            ('crystal', '💎', 50, True, False),
            ('crystal', '💎', 50, True, False),
            ('mushroom', '🍄', -35, False, True),
            ('good_mushroom', '🍄', 25, True, False),
            ('berry', '🫐', 18, True, False),
            ('berry', '🫐', 18, True, False),
            ('poison_berry', '🫐', -22, False, True),
            ('meat', '🥩', 60, True, False),
            ('water', '💧', 10, True, False),
            ('water', '💧', 10, True, False),
            ('water', '💧', 10, True, False),
            ('gold', '🪙', 70, True, False),
            ('rock', '🪨', -15, False, False),
            ('mystery_fruit', '🔮', 35, True, False),
            ('mystery_fruit', '🔮', 35, True, False),
            ('flower', '🌸', 8, True, False),
            ('flower', '🌸', 8, True, False),
            ('fish', '🐟', 40, True, False),
            ('honey', '🍯', 45, True, False),
            ('bread', '🍞', 35, True, False),
            ('cheese', '🧀', 38, True, False)
        ]
        
        for template in object_templates:
            while True:
                x, y, z = random.randint(0, 29), random.randint(0, 29), random.randint(0, 5)
                if (x, y, z) not in self.obstacles and not self._has_object_at(x, y, z):
                    obj = WorldObject(*template, x, y, z)
                    self.objects.append(obj)
                    break

    def _has_object_at(self, x, y, z):
        return any(obj.x == x and obj.y == y and obj.z == z for obj in self.objects)

    def has_obstacle(self, x, y, z):
        return (x, y, z) in self.obstacles

    def get_objects_near(self, x, y, z, radius):
        return [obj for obj in self.objects 
                if abs(obj.x - x) <= radius and abs(obj.y - y) <= radius and abs(obj.z - z) <= radius]

    def get_cells_near(self, x, y, z, radius):
        return [cell for cell in self.cells 
                if abs(cell.x - x) <= radius and abs(cell.y - y) <= radius and abs(cell.z - z) <= radius]

    def remove_object(self, obj):
        if obj in self.objects:
            self.objects.remove(obj)

    def update_time(self):
        self.time += 1
        
        if self.time % self.day_length == 0:
            self._spawn_objects()
        
        season_cycle = ['spring', 'summer', 'autumn', 'winter']
        self.season = season_cycle[(self.time // 400) % 4]
        
        hour = (self.time % self.day_length) / self.day_length
        if hour < 0.25:
            self.temperature = 15 + hour * 20
        elif hour < 0.5:
            self.temperature = 35 - (hour - 0.25) * 10
        elif hour < 0.75:
            self.temperature = 25 - (hour - 0.5) * 15
        else:
            self.temperature = 10 + (hour - 0.75) * 5
        
        if random.random() < 0.03:
            weathers = ['sunny', 'cloudy', 'rainy', 'stormy']
            self.weather = random.choice(weathers)

    def get_time_of_day(self):
        t = self.time % self.day_length
        if t < self.day_length * 0.2:
            return 'dawn'
        elif t < self.day_length * 0.4:
            return 'morning'
        elif t < self.day_length * 0.6:
            return 'noon'
        elif t < self.day_length * 0.8:
            return 'afternoon'
        else:
            return 'night'

def main():
    print("=" * 80)
    print("                    HOLOCOSM - 空洞细胞宇宙")
    print("=" * 80)
    print("\n核心特性:")
    print("  - 30x30x6 三维网格世界")
    print("  - 日夜循环与季节变化")
    print("  - 温度与天气系统")
    print("  - 三个空洞细胞智能体")
    print("  - 24种内在状态值")
    print("  - 概念涌现机制")
    print("  - 社交行为与信任系统")
    print("=" * 80)
    
    world = HoloCosm()
    
    cell1 = HollowCell('晨曦')
    cell2 = HollowCell('暮雨')
    cell3 = HollowCell('星渊')
    
    world.cells.append(cell1)
    world.cells.append(cell2)
    world.cells.append(cell3)
    
    print(f"\n初始能量: {cell1.name}={cell1.energy}, {cell2.name}={cell2.energy}, {cell3.name}={cell3.energy}")
    print("=" * 80)
    
    step = 0
    while all(cell.energy > 0 for cell in world.cells):
        step += 1
        
        world.update_time()
        time_of_day = world.get_time_of_day()
        
        print(f"\n=== 第 {step} 步 | {world.season} | {time_of_day} | 温度: {world.temperature:.1f}°C | 天气: {world.weather} ===")
        
        for cell in world.cells:
            cell.current_step = step
            other_cells = [c for c in world.cells if c != cell]
            cell.update_state(world.time, other_cells)
            
            utterance = cell.generate_utterance()
            
            action_type, target = cell.decide_action(world)
            
            print(f"\n{cell.name}:")
            print(f"  位置: ({cell.x},{cell.y},{cell.z}) | 能量: {cell.energy:3d}")
            print(f"  饥饿: {cell.inner_state['hunger']:.2f} | 孤独: {cell.inner_state['loneliness']:.2f} | 喜悦: {cell.inner_state['joy']:.2f}")
            print(f"  恐惧: {cell.inner_state['fear']:.2f} | 自信: {cell.inner_state['confidence']:.2f} | 信任: {cell.inner_state['trust']:.2f}")
            if utterance:
                print(f"  说: \"{utterance}\"")
            
            if action_type == 'eat' and target:
                result = cell.interact_with_object(target)
                world.remove_object(target)
                print(f"  吃掉了 {target.name}, 能量变化: {result:+d}")
            
            elif action_type == 'move' and target:
                dx, dy, dz = target
                if cell.move(world, dx, dy, dz):
                    print(f"  移动到 ({cell.x},{cell.y},{cell.z})")
                else:
                    print(f"  无法移动")
            
            elif action_type == 'interact' and target:
                result = cell.interact_with_cell(target)
                print(f"  {result}")
            
            elif action_type == 'explore' and target:
                result = cell.interact_with_object(target)
                world.remove_object(target)
                print(f"  探索了 {target.name}, 能量变化: {result:+d}")
            
            cell.energy = max(0, cell.energy - 1)
        
        if step % 10 == 0:
            print("\n世界状态:")
            print(f"  时间: {world.time} | 季节: {world.season} | 天气: {world.weather} | 物体数量: {len(world.objects)}")
            print(f"  {cell1.name} 概念数: {len(cell1.concepts)} | 涌现概念: {len([c for c in cell1.concepts.values() if c.emergence_level > 0])}")
        
        if step % 5 == 0:
            try:
                user_input = input("\n👉 按回车继续，或输入命令 (投放 apple/gold): ").strip()
                if user_input.lower() in ['exit', 'quit', '退出']:
                    print("👋 再见！")
                    break
                if user_input.startswith('投放'):
                    obj_name = user_input.replace('投放', '').strip()
                    obj_map = {
                        'apple': ('apple', '🍎', 30, True, False),
                        'gold': ('gold', '🪙', 70, True, False),
                        'berry': ('berry', '🫐', 18, True, False),
                        'meat': ('meat', '🥩', 60, True, False),
                        'water': ('water', '💧', 10, True, False),
                    }
                    if obj_name in obj_map:
                        obj = WorldObject(*obj_map[obj_name])
                        obj.x, obj.y, obj.z = random.randint(0, 29), random.randint(0, 29), random.randint(0, 5)
                        world.objects.append(obj)
                        print(f"✨ 投放了一个 {obj_name}")
            except KeyboardInterrupt:
                print("\n👋 再见！")
                break
    
    print(f"\n{'=' * 80}")
    print("模拟结束!")
    print(f"{'=' * 80}")
    print(f"\n最终状态:")
    for cell in world.cells:
        print(f"{cell.name}: 能量={cell.energy}, 经验={len(cell.experience_log)}, 概念数={len(cell.concepts)}")
        print(f"  涌现概念: {len([c for c in cell.concepts.values() if c.emergence_level > 0])}")

if __name__ == "__main__":
    main()
