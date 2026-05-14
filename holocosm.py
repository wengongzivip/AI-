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
        if depth > 5 or self.name in visited:
            return
        visited.add(self.name)
        for other_name, weight in self.connections.items():
            if other_name in concept_network:
                activation_spread = self.activation * weight * (0.4 - depth * 0.07)
                concept_network[other_name].activate(activation_spread)
                concept_network[other_name].spread_activation(concept_network, depth + 1, visited)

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
    def __init__(self, name, symbol, x, y, z, energy_value=0, is_good=True, is_poison=False, 
                 category='food', season=None, time_of_day=None, hidden_property=None):
        self.name = name
        self.symbol = symbol
        self.x = x
        self.y = y
        self.z = z
        self.energy_value = energy_value
        self.category = category
        self.season = season
        self.time_of_day = time_of_day
        self.hidden_property = hidden_property
        self.discovery_count = 0
        self.properties = {
            'energy_value': energy_value,
            'is_good': is_good,
            'poison': is_poison,
            'category': category,
            'season': season,
            'time_of_day': time_of_day,
            'hidden_property': hidden_property
        }

class HollowCell:
    def __init__(self, name):
        self.name = name
        self.x = random.randint(0, 39)
        self.y = random.randint(0, 39)
        self.z = random.randint(0, 9)
        
        self.energy = 200
        self.max_energy = 500
        self.mass = 1.0
        self.charge = 0.0
        self.spin = 0.0
        
        self.gravity_well = {}
        self.absorption_radius = 3
        self.desire_condensation = {}
        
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
            'altruism': 0.1,
            'excitement': 0.0,
            'sadness': 0.0,
            'surprise': 0.0,
            'disgust': 0.0,
            'trust': 0.2,
            'anticipation': 0.2,
            'joy': 0.0,
            'sorrow': 0.0,
            'pride': 0.0,
            'shame': 0.0,
            'envy': 0.0,
            'guilt': 0.0,
            'hope': 0.2,
            'despair': 0.0,
            'wonder': 0.0,
            'awe': 0.0,
            'contempt': 0.0,
            'admiration': 0.0,
            'nostalgia': 0.0,
            'boredom': 0.0,
            'interest': 0.3,
            'doubt': 0.0,
            'certainty': 0.0,
            'hesitation': 0.0,
            'determination': 0.0,
            'ambivalence': 0.0
        }
        
        self.type_weights = {
            'self': 1.0,
            'feeling': 0.8,
            'action': 0.6,
            'object': 0.4,
            'abstract': 0.7,
            'attribute': 0.5,
            'meta': 0.5,
            'social': 0.75,
            'emotion': 0.85
        }
        self.word_weights = {}
        self.utterance_effects = {}
        self.type_order = ['self', 'emotion', 'feeling', 'abstract', 'social', 'attribute', 'action', 'object', 'meta']
        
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
            ('陪伴', 'social'), ('探索', 'action'), ('好奇', 'feeling'), ('会', 'action'),
            ('能', 'action'), ('做不到', 'feeling'), ('信任', 'social'), ('分享', 'action'),
            ('合作', 'action'), ('交流', 'action'), ('爱', 'emotion'), ('恨', 'emotion'),
            ('快乐', 'emotion'), ('悲伤', 'emotion'), ('愤怒', 'emotion'), ('平静', 'emotion'),
            ('期待', 'emotion'), ('失望', 'emotion'), ('希望', 'emotion'), ('绝望', 'emotion'),
            ('敬畏', 'emotion'), ('惊奇', 'emotion'), ('厌恶', 'emotion'), ('羡慕', 'emotion'),
            ('骄傲', 'emotion'), ('羞愧', 'emotion'), ('内疚', 'emotion'), ('同情', 'emotion'),
            ('喜悦', 'emotion'), ('忧郁', 'emotion'), ('思念', 'emotion'), ('决心', 'emotion'),
            ('犹豫', 'emotion'), ('确定', 'emotion'), ('怀疑', 'emotion'), ('兴趣', 'feeling'),
            ('世界', 'abstract'), ('生命', 'abstract'), ('时间', 'abstract'), ('空间', 'abstract'),
            ('意义', 'abstract'), ('真理', 'abstract'), ('美', 'abstract'), ('善', 'abstract'),
            ('自由', 'abstract'), ('命运', 'abstract'), ('选择', 'abstract'), ('责任', 'abstract'),
            ('关系', 'social'), ('群体', 'social'), ('个体', 'social'), ('归属', 'social'),
            ('尊重', 'social'), ('背叛', 'social'), ('忠诚', 'social'), ('牺牲', 'social')
        ]
        
        for name, concept_type in basic_concepts:
            self.concepts[name] = Concept(name, concept_type)
        
        self._establish_concept_connections()

    def _establish_concept_connections(self):
        connections = [
            ('我', '意识', 0.8), ('意识', '思考', 0.7), ('思考', '反思', 0.8), ('反思', '创造', 0.7),
            ('他者', '给予', 0.8), ('给予', '感激', 0.6), ('饿', '请求', 0.5), ('请求', '他者', 0.4),
            ('孤独', '陪伴', 0.6), ('好奇', '探索', 0.7), ('快乐', '满意', 0.8), ('悲伤', '孤独', 0.6),
            ('爱', '给予', 0.7), ('信任', '合作', 0.8), ('希望', '行动', 0.6), ('恐惧', '逃避', 0.7),
            ('思考', '意义', 0.5), ('存在', '意义', 0.6), ('时间', '生命', 0.5), ('空间', '世界', 0.5),
            ('自由', '选择', 0.7), ('责任', '选择', 0.6), ('关系', '他者', 0.8), ('归属', '群体', 0.7),
            ('美', '喜悦', 0.6), ('善', '感激', 0.6), ('真理', '思考', 0.7), ('创造', '创新', 0.8),
            ('进化', '适应', 0.6), ('适应', '学习', 0.7), ('学习', '好奇', 0.6), ('好奇', '新', 0.7)
        ]
        
        for src, dst, weight in connections:
            if src in self.concepts and dst in self.concepts:
                self.concepts[src].connect_to(self.concepts[dst], weight)

    def update_state(self, world_time, other_cells):
        self.inner_state['hunger'] = max(0, 1.0 - self.energy / self.max_energy)
        self.inner_state['satisfaction'] = max(0, self.inner_state['satisfaction'] * 0.92)
        self.inner_state['fear'] = max(0, self.inner_state['fear'] * 0.88)
        self.inner_state['pain'] = max(0, self.inner_state['pain'] * 0.82)
        
        hunger_avg = self.concepts['饿'].get_avg_activation(20)
        if hunger_avg > 0.5:
            self.inner_state['anxiety'] = min(1.0, hunger_avg * 1.5)
        else:
            self.inner_state['anxiety'] = max(0, self.inner_state['anxiety'] * 0.9)
        
        steps_since_interaction = self.current_step - self.last_interaction_step
        self.inner_state['loneliness'] = min(1.0, steps_since_interaction / 25)
        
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
        
        confusion_indicators = [
            self.concepts['困惑'].activation if '困惑' in self.concepts else 0,
            self.concepts['为什么'].activation if '为什么' in self.concepts else 0
        ]
        self.inner_state['confusion'] = min(1.0, sum(confusion_indicators) / 2)
        self.inner_state['doubt'] = self.inner_state['confusion'] * 0.7
        
        self.inner_state['altruism'] = min(1.0, max(0.1, 
            self.inner_state['altruism'] + (self.inner_state['gratitude'] - 0.5) * 0.05))
        
        self.inner_state['joy'] = self.inner_state['satisfaction'] * 0.8 + random.random() * 0.1
        self.inner_state['sadness'] = self.inner_state['loneliness'] * 0.7 + self.inner_state['frustration'] * 0.5
        
        nearby_cells = [c for c in other_cells if self._distance_to(c) <= 5]
        self.inner_state['excitement'] = min(1.0, len(nearby_cells) * 0.2 + random.random() * 0.1)
        
        self._activate_thoughts(other_cells)
        self._apply_gravity_rules(other_cells)
        self._update_desire_condensation()

    def _distance_to(self, other):
        dx = self.x - other.x
        dy = self.y - other.y
        dz = self.z - other.z
        return math.sqrt(dx*dx + dy*dy + dz*dz)

    def _apply_gravity_rules(self, other_cells):
        for cell in other_cells:
            if cell == self:
                continue
            dist = self._distance_to(cell)
            if dist < 10:
                gravity_force = (cell.mass + self.mass) / (dist * dist) * 0.5
                self.gravity_well[cell.name] = gravity_force

    def _update_desire_condensation(self):
        desires = ['food', 'safety', 'social', 'exploration']
        for desire in desires:
            strength = 0.0
            if desire == 'food':
                strength = self.inner_state['hunger']
            elif desire == 'safety':
                strength = self.inner_state['fear']
            elif desire == 'social':
                strength = self.inner_state['loneliness']
            elif desire == 'exploration':
                strength = self.inner_state['curiosity']
            self.desire_condensation[desire] = strength

    def _activate_thoughts(self, other_cells):
        for name in self.concepts:
            self.concepts[name].decay()
        
        state_mappings = [
            ('hunger', ['饿', '能量', '要', '想', '吃']),
            ('fear', ['怕', '躲', '安全']),
            ('satisfaction', ['好', '开心', '快乐', '满意']),
            ('loneliness', ['孤独', '他者', '陪伴']),
            ('gratitude', ['感激', '感谢', '好', '他者']),
            ('confusion', ['困惑', '为什么', '什么']),
            ('confidence', ['自信', '会', '能']),
            ('frustration', ['挫败', '错', '做不到']),
            ('curiosity', ['好奇', '新', '探索']),
            ('joy', ['喜悦', '快乐', '美好']),
            ('sadness', ['悲伤', '难过']),
            ('hope', ['希望', '期待']),
            ('despair', ['绝望', '放弃']),
            ('excitement', ['兴奋', '期待']),
            ('trust', ['信任', '相信']),
            ('love', ['爱', '喜欢'])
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
                if cell != self and self._distance_to(cell) <= 5:
                    self.concepts['陪伴'].activate(0.3)
        
        for _ in range(6):
            visited = set()
            for name in list(self.concepts.keys()):
                if name not in visited:
                    self.concepts[name].spread_activation(self.concepts, visited=visited)
        
        self._generate_emergent_concepts()

    def _generate_emergent_concepts(self):
        high_activation = [(n, c) for n, c in self.concepts.items() if c.activation > 0.5]
        if len(high_activation) >= 3:
            combinations = [(c1, c2) for i, c1 in enumerate(high_activation) for c2 in high_activation[i+1:]]
            for (n1, c1), (n2, c2) in combinations[:5]:
                combined_name = n1 + n2
                if combined_name not in self.concepts and random.random() < 0.1:
                    new_concept = Concept(combined_name, 'emergent')
                    new_concept.abstract_level = max(c1.abstract_level, c2.abstract_level) + 1
                    new_concept.emergence_level = 1
                    self.concepts[combined_name] = new_concept
                    self.concepts[n1].connect_to(new_concept, 0.5)
                    self.concepts[n2].connect_to(new_concept, 0.5)

    def generate_utterance(self):
        active_concepts = []
        for name, c in self.concepts.items():
            if c.activation > 0.08:
                type_weight = self.type_weights.get(c.type, 0.5)
                adjusted_score = c.activation * type_weight * (1 + self._get_utterance_effect(name))
                if c.emergence_level > 0:
                    adjusted_score *= 1.2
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
                    if len(utterance_parts) >= 7:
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
                'state_before': self.inner_state.copy(),
                'timestamp': self.current_step
            })
        
        return utterance if utterance else ""

    def _get_utterance_effect(self, word):
        if word in self.utterance_effects:
            return self.utterance_effects[word]
        return 0.0

    def move(self, world, dx, dy, dz=0):
        new_x = max(0, min(39, self.x + dx))
        new_y = max(0, min(39, self.y + dy))
        new_z = max(0, min(9, self.z + dz))
        
        if not world.has_obstacle(new_x, new_y, new_z):
            self.x = new_x
            self.y = new_y
            self.z = new_z
            return True
        return False

    def sense(self, world):
        nearby_objects = world.get_objects_near(self.x, self.y, self.z, 4)
        nearby_cells = world.get_cells_near(self.x, self.y, self.z, 5)
        
        for obj in nearby_objects:
            if obj.name not in self.known_objects:
                self.known_objects.add(obj.name)
                self.inner_state['curiosity'] = min(1.0, self.inner_state['curiosity'] + 0.15)
        
        return nearby_objects, nearby_cells

    def interact_with_object(self, obj):
        energy_change = obj.energy_value
        
        if obj.hidden_property == 'variable_effect':
            energy_change = energy_change * (0.3 + random.random() * 0.9)
        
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
                share_amount = min(30, other_cell.energy - 60)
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
        self.grid_size_x = 40
        self.grid_size_y = 40
        self.grid_size_z = 10
        self.objects = []
        self.cells = []
        self.time = 0
        self.day_length = 150
        self.season = 'spring'
        self.obstacles = set()
        self.temperature = 20.0
        self.weather = 'sunny'
        self._generate_world()

    def _generate_world(self):
        for i in range(8):
            x, y, z = random.randint(0, 39), random.randint(0, 39), random.randint(0, 5)
            for dx in range(2):
                for dy in range(2):
                    for dz in range(2):
                        self.obstacles.add((x+dx, y+dy, z+dz))
        
        self._spawn_objects()

    def _spawn_objects(self):
        self.objects = []
        
        object_templates = [
            ('apple', '🍎', 30, True, False, 'food', 'summer'),
            ('apple', '🍎', 30, True, False, 'food', 'summer'),
            ('apple', '🍎', 30, True, False, 'food', 'summer'),
            ('bad_apple', '🍏', -20, False, True, 'food'),
            ('crystal', '💎', 50, True, False, 'crystal'),
            ('crystal', '💎', 50, True, False, 'crystal'),
            ('mushroom', '🍄', -35, False, True, 'food'),
            ('good_mushroom', '🍄', 25, True, False, 'food', 'autumn'),
            ('berry', '🫐', 18, True, False, 'food', 'spring'),
            ('berry', '🫐', 18, True, False, 'food', 'spring'),
            ('poison_berry', '🫐', -22, False, True, 'food'),
            ('meat', '🥩', 60, True, False, 'food'),
            ('rotten_meat', '🥩', -28, False, True, 'food'),
            ('water', '💧', 10, True, False, 'water'),
            ('water', '💧', 10, True, False, 'water'),
            ('water', '💧', 10, True, False, 'water'),
            ('gold', '🪙', 70, True, False, 'treasure'),
            ('rock', '🪨', -15, False, False, 'obstacle'),
            ('mystery_fruit', '🔮', 35, True, False, 'food', None, None, 'variable_effect'),
            ('mystery_fruit', '🔮', 35, True, False, 'food', None, None, 'variable_effect'),
            ('flower', '🌸', 8, True, False, 'food', 'spring'),
            ('flower', '🌸', 8, True, False, 'food', 'spring'),
            ('herb', '🌿', 12, True, False, 'food'),
            ('fish', '🐟', 40, True, False, 'food'),
            ('honey', '🍯', 45, True, False, 'food'),
            ('bread', '🍞', 35, True, False, 'food'),
            ('cheese', '🧀', 38, True, False, 'food'),
            ('wine', '🍷', 25, True, False, 'food'),
            ('gem', '💎', 55, True, False, 'crystal'),
            ('diamond', '💎', 80, True, False, 'crystal'),
            ('lava', '🔥', -40, False, True, 'danger'),
            ('ice', '🧊', -5, False, False, 'obstacle'),
            ('tree', '🌳', 0, False, False, 'obstacle'),
            ('bush', '🌿', 5, True, False, 'food'),
            ('cactus', '🌵', -5, False, False, 'obstacle'),
            ('seaweed', '🌿', 10, True, False, 'food'),
            ('shell', '🐚', 15, True, False, 'food'),
            ('pearl', '🪨', 65, True, False, 'treasure'),
        ]
        
        for template in object_templates:
            while True:
                x, y, z = random.randint(0, 39), random.randint(0, 39), random.randint(0, 9)
                if (x, y, z) not in self.obstacles and not self._has_object_at(x, y, z):
                    obj = WorldObject(*template)
                    obj.x, obj.y, obj.z = x, y, z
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
        self.season = season_cycle[(self.time // 500) % 4]
        
        hour = (self.time % self.day_length) / self.day_length
        if hour < 0.25:
            self.temperature = 15 + hour * 20
        elif hour < 0.5:
            self.temperature = 35 - (hour - 0.25) * 10
        elif hour < 0.75:
            self.temperature = 25 - (hour - 0.5) * 15
        else:
            self.temperature = 10 + (hour - 0.75) * 5
        
        if random.random() < 0.02:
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
    print("=" * 90)
    print("                    HOLOCOSM - 空洞细胞宇宙")
    print("=" * 90)
    print("\n核心特性:")
    print("  - 40x40x10 三维网格世界")
    print("  - 日夜循环与季节变化")
    print("  - 温度与天气系统")
    print("  - 多个空洞细胞智能体")
    print("  - 丰富的内在状态值 (40+种)")
    print("  - 概念涌现机制")
    print("  - 社交行为与信任系统")
    print("  - 隐藏属性与变量效果")
    print("=" * 90)
    
    world = HoloCosm()
    
    cell1 = HollowCell('晨曦')
    cell2 = HollowCell('暮雨')
    cell3 = HollowCell('星渊')
    
    world.cells.append(cell1)
    world.cells.append(cell2)
    world.cells.append(cell3)
    
    print(f"\n初始能量: {cell1.name}={cell1.energy}, {cell2.name}={cell2.energy}, {cell3.name}={cell3.energy}")
    print("=" * 90)
    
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
            print(f"  位置: ({cell.x},{cell.y},{cell.z}) | 能量: {cell.energy:3d} | 质量: {cell.mass:.2f}")
            print(f"  饥饿: {cell.inner_state['hunger']:.2f} | 孤独: {cell.inner_state['loneliness']:.2f} | 喜悦: {cell.inner_state['joy']:.2f}")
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
            print(f"  活跃概念数: {sum(1 for c in cell1.concepts.values() if c.activation > 0.1)}")
        
        try:
            if step % 5 == 0:
                user_input = input("\n👉 输入 '继续' 或命令 (投放 apple/gold/berry): ").strip()
                if user_input.lower() in ['exit', 'quit', '退出']:
                    print("👋 再见！")
                    break
                if user_input.startswith('投放'):
                    obj_name = user_input.replace('投放', '').strip()
                    obj_map = {
                        'apple': ('apple', '🍎', 30, True, False, 'food'),
                        'gold': ('gold', '🪙', 70, True, False, 'treasure'),
                        'berry': ('berry', '🫐', 18, True, False, 'food'),
                        'meat': ('meat', '🥩', 60, True, False, 'food'),
                        'water': ('water', '💧', 10, True, False, 'water'),
                    }
                    if obj_name in obj_map:
                        obj = WorldObject(*obj_map[obj_name])
                        obj.x, obj.y, obj.z = random.randint(0, 39), random.randint(0, 39), random.randint(0, 9)
                        world.objects.append(obj)
                        print(f"✨ 投放了一个 {obj_name}")
        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
    
    print(f"\n{'=' * 90}")
    print("模拟结束!")
    print(f"{'=' * 90}")
    print(f"\n最终状态:")
    for cell in world.cells:
        print(f"{cell.name}: 能量={cell.energy}, 经验={len(cell.experience_log)}, 概念数={len(cell.concepts)}")

if __name__ == "__main__":
    main()