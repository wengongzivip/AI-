#!/usr/bin/env python3
import random
import math
import sys
import io

# 修复Windows终端编码问题
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


class CodeUnit:
    def __init__(self, symbol):
        self.symbol = symbol

    NULL = None
    VOID = None
    HOLLOW = None
    DARK = None
    LUST = None
    WANT = None
    NEED = None
    DESIRE = None

    @staticmethod
    def random():
        return random.choice([
            CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK,
            CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE
        ])

    def darkness_coefficient(self):
        if self in [CodeUnit.DARK, CodeUnit.VOID, CodeUnit.NULL, CodeUnit.HOLLOW]:
            return 1.0
        return 0.0

    def __eq__(self, other):
        if isinstance(other, CodeUnit):
            return self.symbol == other.symbol
        return False

    def __hash__(self):
        return hash(self.symbol)


CodeUnit.NULL = CodeUnit('NULL')
CodeUnit.VOID = CodeUnit('VOID')
CodeUnit.HOLLOW = CodeUnit('HOLLOW')
CodeUnit.DARK = CodeUnit('DARK')
CodeUnit.LUST = CodeUnit('LUST')
CodeUnit.WANT = CodeUnit('WANT')
CodeUnit.NEED = CodeUnit('NEED')
CodeUnit.DESIRE = CodeUnit('DESIRE')


class Code:
    def __init__(self, sequence=None):
        self.id = f"code_{random.randint(1000, 9999)}_{random.random()}"
        self.sequence = sequence if sequence else [CodeUnit.random() for _ in range(20)]
        self.position = (0, 0, 0)
        self.velocity = (0, 0, 0)
        self.energy = 0.0
        self.desire = 0.5
        self.stability = 0.5
        self.gravitational_mass = 20
        self.vacuum_pressure = 0.0
        self.absorption_strength = 0.5
        self.devour_count = 0
        self.birth_time = 0.0
        self.compute_all_properties()

    @staticmethod
    def evolutionary_random(length=20, mode='hollow'):
        sequence = [CodeUnit.random() for _ in range(length)]

        if mode == 'hollow':
            primary_desire = [CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE]

            for _ in range(min(4, length // 5)):
                idx = random.randint(0, length - 1)
                sequence[idx] = random.choice(primary_desire)

        return Code(sequence)

    def compute_all_properties(self):
        self.compute_stability()
        self.compute_gravitational_mass()
        self.compute_vacuum_pressure()
        self.compute_absorption()
        self.compute_desire()

    def compute_stability(self):
        hollow_count = sum(1 for c in self.sequence
                          if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
        self.stability = 1.0 - (hollow_count / len(self.sequence)) * 0.5

    def compute_gravitational_mass(self):
        mass = len(self.sequence) * 2
        for c in self.sequence:
            if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK]:
                mass += 3
        self.gravitational_mass = mass

    def compute_vacuum_pressure(self):
        hollow_count = sum(1 for c in self.sequence
                          if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
        self.vacuum_pressure = hollow_count * 2.0 + self.desire * 5.0

    def compute_absorption(self):
        hollow_count = sum(1 for c in self.sequence
                          if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
        self.absorption_strength = 0.5 + hollow_count / len(self.sequence) * 0.5

    def compute_desire(self):
        desire_count = sum(1 for c in self.sequence
                          if c in [CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE])
        self.desire = desire_count / len(self.sequence) + random.random() * 0.1


class World:
    def __init__(self, width=25, height=12):
        self.width = width
        self.height = height
        self.grid = [[None for _ in range(width)] for _ in range(height)]
        self.objects = []

    def add_object(self, obj, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            obj.x = x
            obj.y = y
            self.grid[y][x] = obj
            self.objects.append(obj)

    def move_agent(self, agent, new_x, new_y):
        if 0 <= new_x < self.width and 0 <= new_y < self.height:
            old_x, old_y = agent.x, agent.y
            self.grid[old_y][old_x] = None
            agent.x, agent.y = new_x, new_y
            self.grid[new_y][new_x] = agent

    def get_nearby_objects(self, x, y, radius=3):
        nearby = []
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    obj = self.grid[ny][nx]
                    if obj and obj != self.grid[y][x]:
                        nearby.append((obj, dx, dy))
        return nearby

    def render(self):
        output = []
        for y in range(self.height):
            row = []
            for x in range(self.width):
                obj = self.grid[y][x]
                if obj is None:
                    row.append('.')
                else:
                    row.append(obj.symbol)
            output.append(''.join(row))
        return '\n'.join(output)


class Object:
    def __init__(self, name, symbol, properties=None):
        self.name = name
        self.symbol = symbol
        self.properties = properties or {}
        self.x = 0
        self.y = 0


class Apple(Object):
    def __init__(self, is_good=True):
        self.is_good = is_good
        self.energy_value = 25 if is_good else -18
        self.poison = not is_good
        super().__init__('apple', '🍎' if is_good else '🍏',
                        {'color': 'red' if is_good else 'green',
                         'shape': 'round',
                         'energy_value': self.energy_value,
                         'is_good': is_good,
                         'poison': self.poison,
                         'category': 'food'})


class Crystal(Object):
    def __init__(self):
        self.energy_value = 40
        super().__init__('crystal', '💎',
                        {'color': 'blue',
                         'shape': 'diamond',
                         'energy_value': 40,
                         'is_good': True,
                         'category': 'food'})


class Rock(Object):
    def __init__(self):
        self.damage = 12
        super().__init__('rock', '🪨',
                        {'color': 'gray',
                         'shape': 'irregular',
                         'damage': 12,
                         'is_good': False,
                         'category': 'obstacle'})


class Meat(Object):
    def __init__(self, is_fresh=True):
        self.is_fresh = is_fresh
        self.energy_value = 55 if is_fresh else -25
        self.poison = not is_fresh
        super().__init__('meat', '🥩' if is_fresh else '🦴',
                        {'color': 'red' if is_fresh else 'brown',
                         'shape': 'piece',
                         'energy_value': self.energy_value,
                         'is_good': is_fresh,
                         'poison': self.poison,
                         'category': 'food'})


class Mushroom(Object):
    def __init__(self, is_poisonous=True):
        self.is_poisonous = is_poisonous
        self.energy_value = -30 if is_poisonous else 18
        self.poison = is_poisonous
        super().__init__('mushroom', '🍄',
                        {'color': 'purple' if is_poisonous else 'tan',
                         'shape': 'umbrella',
                         'energy_value': self.energy_value,
                         'is_good': not is_poisonous,
                         'poison': self.poison,
                         'category': 'food'})


class Berry(Object):
    def __init__(self, is_poisonous=False):
        self.is_poisonous = is_poisonous
        self.energy_value = 15 if not is_poisonous else -20
        self.poison = is_poisonous
        super().__init__('berry', '🫐' if not is_poisonous else '🍇',
                        {'color': 'blue' if not is_poisonous else 'purple',
                         'shape': 'small',
                         'energy_value': self.energy_value,
                         'is_good': not is_poisonous,
                         'poison': self.poison,
                         'category': 'food'})


class Tree(Object):
    def __init__(self):
        super().__init__('tree', '🌳',
                        {'color': 'green',
                         'shape': 'tall',
                         'is_good': 'neutral',
                         'category': 'obstacle'})


class Water(Object):
    def __init__(self):
        self.energy_value = 5
        super().__init__('water', '💧',
                        {'color': 'blue',
                         'shape': 'liquid',
                         'energy_value': 5,
                         'is_good': True,
                         'category': 'food'})


class Concept:
    def __init__(self, name, concept_type='object'):
        self.name = name
        self.activation = 0.0
        self.connections = {}  # {concept_name: weight}
        self.properties = {}
        self.type = concept_type  # 'object', 'action', 'feeling', 'attribute', 'self'
        self.experiences = []

    def activate(self, amount=1.0):
        self.activation = min(1.0, self.activation + amount)

    def decay(self):
        self.activation = max(0.0, self.activation * 0.92)

    def connect_to(self, other, weight=0.5):
        self.connections[other.name] = weight

    def spread_activation(self, concept_network):
        for other_name, weight in self.connections.items():
            if other_name in concept_network:
                activation_spread = self.activation * weight * 0.4
                concept_network[other_name].activate(activation_spread)

    def __repr__(self):
        return f"Concept({self.name}, act={self.activation:.2f})"


class HollowCellAgent:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.energy = 100
        self.max_energy = 180
        self.symbol = '🧬'

        self._codes = {}
        self._devoured_codes = set()
        self._void_energy = 0.0
        self._darkness_energy = 0.0
        self._desire_energy = 0.0
        self._entropy = 0.0

        self._singularity = None
        self._singularity_power = 0.0

        for _ in range(30):
            code = Code.evolutionary_random(length=20, mode='hollow')
            code.position = (random.uniform(-5, 5), random.uniform(-5, 5), 0)
            self._codes[code.id] = code

        self.sensory_memory = []
        self.action_history = []

        # 概念网络 - 这是真正的"思维"基础
        self.concepts = {}

        # 初始化基础概念 - 这些是智能体的"先天"结构
        self._init_basic_concepts()

        # 内在状态 - 更丰富的心理状态
        self.inner_state = {
            'hunger': 0.0,
            'satisfaction': 0.0,
            'fear': 0.0,
            'curiosity': 0.3,
            'pain': 0.0,
            'thought_activation': 0.0
        }

        # 体验历史
        self.experience_log = []

    def _init_basic_concepts(self):
        # 自我概念
        self.concepts['我'] = Concept('我', 'self')

        # 动作概念
        self.concepts['吃'] = Concept('吃', 'action')
        self.concepts['看'] = Concept('看', 'action')
        self.concepts['走'] = Concept('走', 'action')
        self.concepts['碰'] = Concept('碰', 'action')
        self.concepts['躲'] = Concept('躲', 'action')

        # 感觉概念
        self.concepts['饿'] = Concept('饿', 'feeling')
        self.concepts['痛'] = Concept('痛', 'feeling')
        self.concepts['怕'] = Concept('怕', 'feeling')
        self.concepts['好'] = Concept('好', 'feeling')
        self.concepts['开心'] = Concept('开心', 'feeling')

        # 属性概念
        self.concepts['能量'] = Concept('能量', 'attribute')
        self.concepts['多'] = Concept('多', 'attribute')
        self.concepts['少'] = Concept('少', 'attribute')
        self.concepts['要'] = Concept('要', 'attribute')
        self.concepts['想'] = Concept('想', 'attribute')
        self.concepts['毒'] = Concept('毒', 'attribute')
        self.concepts['坏'] = Concept('坏', 'attribute')

        # 连接基础概念
        self.concepts['我'].connect_to(self.concepts['饿'], 0.6)
        self.concepts['我'].connect_to(self.concepts['要'], 0.5)
        self.concepts['我'].connect_to(self.concepts['想'], 0.5)
        self.concepts['饿'].connect_to(self.concepts['吃'], 0.7)
        self.concepts['饿'].connect_to(self.concepts['能量'], 0.6)
        self.concepts['吃'].connect_to(self.concepts['能量'], 0.5)
        self.concepts['怕'].connect_to(self.concepts['躲'], 0.6)
        self.concepts['毒'].connect_to(self.concepts['怕'], 0.7)
        self.concepts['毒'].connect_to(self.concepts['坏'], 0.8)
        self.concepts['坏'].connect_to(self.concepts['怕'], 0.5)
        self.concepts['好'].connect_to(self.concepts['开心'], 0.7)
        self.concepts['要'].connect_to(self.concepts['吃'], 0.4)

    def update_cellular_rules(self):
        codes_list = list(self._codes.values())

        for code in codes_list:
            self._apply_gravity_rule(code)
            self._apply_absorption_rule(code)
            self._apply_desire_condensation_rule(code)

        self._detect_singularity()

        total_desire = sum(c.desire for c in self._codes.values())
        avg_desire = total_desire / len(self._codes) if self._codes else 0
        self._desire_energy += avg_desire * 0.1

        # 更新内在状态
        self.inner_state['hunger'] = max(0, 1.0 - self.energy / self.max_energy)
        self.inner_state['curiosity'] = 0.3 + random.random() * 0.2
        self.inner_state['satisfaction'] = max(0, self.inner_state['satisfaction'] * 0.95)
        self.inner_state['fear'] = max(0, self.inner_state['fear'] * 0.9)
        self.inner_state['pain'] = max(0, self.inner_state['pain'] * 0.85)

    def _apply_gravity_rule(self, code):
        for other_id, other in self._codes.items():
            if other_id == code.id:
                continue

            dx = other.position[0] - code.position[0]
            dy = other.position[1] - code.position[1]
            dist = math.sqrt(dx * dx + dy * dy) + 1.0

            null_factor = 1.0
            if code.sequence[0] in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK]:
                null_factor = 3.0
            if other.sequence[0] in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK]:
                null_factor *= 2.0

            force = 0.01 * code.gravitational_mass * other.gravitational_mass * null_factor / (dist * dist)
            code.position = (
                code.position[0] + force * dx / dist,
                code.position[1] + force * dy / dist,
                0
            )

    def _apply_absorption_rule(self, code):
        absorption_radius = 2.0 * code.absorption_strength

        for other_id, other in list(self._codes.items()):
            if other_id == code.id or other_id in self._devoured_codes:
                continue

            dist = math.sqrt(
                (code.position[0] - other.position[0]) ** 2 +
                (code.position[1] - other.position[1]) ** 2
            )

            if dist < absorption_radius and random.random() < 0.05:
                self._devoured_codes.add(other_id)
                del self._codes[other_id]
                code.devour_count += 1

                self._void_energy += other.vacuum_pressure
                self._darkness_energy += sum(c.darkness_coefficient() for c in other.sequence)
                self._desire_energy += other.desire * other.absorption_strength

    def _apply_desire_condensation_rule(self, code):
        desire_chars = [c for c in code.sequence
                        if c in [CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE]]

        if len(desire_chars) > 2:
            desire_focus = 0
            for i, c1 in enumerate(desire_chars):
                for c2 in desire_chars[i + 1:]:
                    if c1 == c2:
                        desire_focus += 1

            if desire_focus > 1:
                code.desire = min(1.0, code.desire + desire_focus * 0.02)

    def _detect_singularity(self):
        best_candidate = None
        best_power = 0.0

        for code in self._codes.values():
            devour_power = (
                code.desire * 50 +
                code.absorption_strength * 30 +
                code.gravitational_mass * 1.0 +
                code.vacuum_pressure * 0.5 +
                code.devour_count * 10
            )

            if devour_power > best_power and code.desire > 0.3:
                best_power = devour_power
                best_candidate = code

        if best_candidate:
            self._singularity = best_candidate
            self._singularity_power = best_power

    def perceive(self, world):
        nearby = world.get_nearby_objects(self.x, self.y, radius=3)
        perception = {
            'objects': nearby,  # 直接存储 (obj, dx, dy)
            'energy': self.energy,
            'inner_state': dict(self.inner_state),
            'singularity_desire': self._singularity.desire if self._singularity else 0.0
        }

        self.sensory_memory.append(perception)
        return perception

    def learn_from_experience(self, action, obj_info, energy_change):
        obj_name = obj_info['name']

        # 记录体验
        self.experience_log.append({
            'action': action,
            'object': obj_name,
            'energy_change': energy_change,
            'inner_state_before': dict(self.inner_state)
        })

        # 确保物体概念存在
        if obj_name not in self.concepts:
            self.concepts[obj_name] = Concept(obj_name, 'object')

        obj_concept = self.concepts[obj_name]

        # 记录属性
        for key, value in obj_info['properties'].items():
            obj_concept.properties[key] = value

            # 为属性创建概念并连接
            prop_str = str(value)
            if prop_str not in self.concepts:
                self.concepts[prop_str] = Concept(prop_str, 'attribute')
            obj_concept.connect_to(self.concepts[prop_str], 0.4)
            self.concepts[prop_str].connect_to(obj_concept, 0.3)

        # 连接动作概念
        if action in self.concepts:
            obj_concept.connect_to(self.concepts[action], 0.6)
            self.concepts[action].connect_to(obj_concept, 0.5)

        # 根据能量变化建立情感连接
        if energy_change > 0:
            # 正面体验
            obj_concept.connect_to(self.concepts['好'], 0.6 + energy_change / 100)
            self.concepts['好'].connect_to(obj_concept, 0.5)

            # 连接到能量
            obj_concept.connect_to(self.concepts['能量'], 0.5)
            self.concepts['能量'].connect_to(obj_concept, 0.4)

            # 连接到开心
            obj_concept.connect_to(self.concepts['开心'], 0.4)

            # 当饿的时候，这个概念更容易被激活
            self.concepts['饿'].connect_to(obj_concept, min(0.5, energy_change / 80))

        else:
            # 负面体验
            obj_concept.connect_to(self.concepts['坏'], 0.6 + abs(energy_change) / 100)
            self.concepts['坏'].connect_to(obj_concept, 0.5)

            obj_concept.connect_to(self.concepts['怕'], 0.5)
            self.concepts['怕'].connect_to(obj_concept, 0.4)

            obj_concept.connect_to(self.concepts['痛'], 0.4)

            # 检查是否有毒
            if obj_info['properties'].get('poison', False):
                obj_concept.connect_to(self.concepts['毒'], 0.8)
                self.concepts['毒'].connect_to(obj_concept, 0.7)

        # 记录体验
        obj_concept.experiences.append({
            'energy_change': energy_change,
            'action': action
        })

    def _activate_thoughts(self):
        # 先让所有概念衰减
        for name in self.concepts:
            self.concepts[name].decay()

        # 根据内在状态激活相关概念
        if self.inner_state['hunger'] > 0.2:
            self.concepts['饿'].activate(self.inner_state['hunger'] * 1.2)
            self.concepts['我'].activate(self.inner_state['hunger'] * 0.8)
            self.concepts['能量'].activate(self.inner_state['hunger'] * 0.7)
            self.concepts['要'].activate(self.inner_state['hunger'] * 0.6)
            self.concepts['想'].activate(self.inner_state['hunger'] * 0.5)

            # 激活与能量相关的物体概念
            for name, concept in self.concepts.items():
                if concept.type == 'object' and 'energy' in concept.properties:
                    if concept.properties.get('energy_value', 0) > 0:
                        concept.activate(self.inner_state['hunger'] * 0.4)

        if self.inner_state['fear'] > 0.2:
            self.concepts['怕'].activate(self.inner_state['fear'] * 1.1)
            self.concepts['我'].activate(self.inner_state['fear'] * 0.5)

        if self.inner_state['pain'] > 0.2:
            self.concepts['痛'].activate(self.inner_state['pain'] * 1.0)
            self.concepts['坏'].activate(self.inner_state['pain'] * 0.6)

        if self.inner_state['satisfaction'] > 0.3:
            self.concepts['好'].activate(self.inner_state['satisfaction'])
            self.concepts['开心'].activate(self.inner_state['satisfaction'] * 0.8)

        # 激活扩散 - 多次传播让思维流动起来
        for _ in range(3):
            for name in list(self.concepts.keys()):
                self.concepts[name].spread_activation(self.concepts)

        # 计算总思维活跃度
        self.inner_state['thought_activation'] = sum(c.activation for c in self.concepts.values())

    def generate_utterance(self):
        # 激活思维
        self._activate_thoughts()

        # 获取所有活跃概念
        active_concepts = sorted(
            [(name, c) for name, c in self.concepts.items() if c.activation > 0.08],
            key=lambda x: -x[1].activation
        )

        if not active_concepts:
            return "..." if random.random() < 0.3 else ""

        # 完全从概念网络中自然涌现表达 - 没有预设模板！
        # 构建语义链
        utterance_parts = []
        used_concepts = set()

        # 寻找最活跃的自我概念
        for name, concept in active_concepts:
            if concept.type == 'self' and name not in used_concepts:
                if random.random() < concept.activation * 0.9:
                    utterance_parts.append(name)
                    used_concepts.add(name)
                    break

        # 然后添加属性/需求概念
        for name, concept in active_concepts:
            if concept.type in ['attribute', 'feeling'] and name not in used_concepts:
                # 检查是否与已添加的概念相关
                related = False
                if utterance_parts:
                    last_concept = self.concepts[utterance_parts[-1]]
                    if name in last_concept.connections or utterance_parts[-1] in concept.connections:
                        related = True

                if related or not utterance_parts:
                    if random.random() < concept.activation * 0.8:
                        utterance_parts.append(name)
                        used_concepts.add(name)
                        if len(utterance_parts) >= 2:
                            break

        # 然后添加动作概念
        for name, concept in active_concepts:
            if concept.type == 'action' and name not in used_concepts:
                related = False
                if utterance_parts:
                    last_concept = self.concepts[utterance_parts[-1]]
                    if name in last_concept.connections or utterance_parts[-1] in concept.connections:
                        related = True

                if related or not utterance_parts:
                    if random.random() < concept.activation * 0.7:
                        utterance_parts.append(name)
                        used_concepts.add(name)
                        if len(utterance_parts) >= 3:
                            break

        # 最后添加物体概念
        for name, concept in active_concepts:
            if concept.type == 'object' and name not in used_concepts:
                related = False
                if utterance_parts:
                    last_concept = self.concepts[utterance_parts[-1]]
                    if name in last_concept.connections or utterance_parts[-1] in concept.connections:
                        related = True

                if related or not utterance_parts:
                    if random.random() < concept.activation * 0.85:
                        utterance_parts.append(name)
                        used_concepts.add(name)
                        break

        # 如果没有足够的部分，再添加一些活跃的概念
        if len(utterance_parts) < 2:
            for name, concept in active_concepts:
                if name not in used_concepts and random.random() < concept.activation * 0.6:
                    utterance_parts.append(name)
                    used_concepts.add(name)
                    if len(utterance_parts) >= 3:
                        break

        # 组合成句子
        utterance = ''.join(utterance_parts)

        # 自然添加一些语气符号 - 基于情感状态
        if utterance:
            if self.inner_state['fear'] > 0.4:
                if random.random() < 0.6:
                    utterance = utterance + '！'
            elif self.inner_state['hunger'] > 0.6:
                if random.random() < 0.4:
                    utterance = utterance + '...'
            elif self.inner_state['satisfaction'] > 0.5:
                if random.random() < 0.3:
                    utterance = utterance + '~'
            elif self.inner_state['pain'] > 0.3:
                if random.random() < 0.5:
                    utterance = utterance + '！'

        return utterance if utterance else "..."

    def act(self, world):
        perception = self.perceive(world)

        nearby_objects = []
        danger_objects = []

        for obj, dx, dy in perception['objects']:
            obj_info = {
                'name': obj.name,
                'properties': obj.properties
            }

            if obj and isinstance(obj, (Rock, Tree)):
                danger_objects.append((obj_info, dx, dy, obj))
            else:
                nearby_objects.append((obj_info, dx, dy, obj))

        # 如果有危险且害怕，躲避
        if danger_objects and self.inner_state['fear'] > 0.2:
            self._avoid_danger(world, danger_objects)
            return

        # 寻找最好的目标
        best_target = None
        best_score = float('-inf')

        for obj_info, dx, dy, obj in nearby_objects:
            dist = abs(dx) + abs(dy)
            if dist == 0:
                continue

            # 计算目标价值
            if isinstance(obj, (Apple, Crystal, Meat, Mushroom, Berry, Water)):
                base_value = obj.energy_value

                # 根据经验调整价值
                if obj.name in self.concepts:
                    concept = self.concepts[obj.name]
                    if concept.experiences:
                        avg_change = sum(e['energy_change'] for e in concept.experiences) / len(concept.experiences)
                        if avg_change < 0:
                            # 有负面经验，大幅降低价值
                            base_value = avg_change * 10
                        else:
                            base_value = base_value * (1 + avg_change / 100)

                # 距离越近价值越高
                value = base_value / (dist + 1)

                if value > best_score:
                    best_score = value
                    best_target = (obj, dx, dy, obj_info)

        if best_target:
            obj, dx, dy, obj_info = best_target
            dist = abs(dx) + abs(dy)

            if dist <= 1:
                self._eat(world, obj, obj_info)
            else:
                self._move_towards(obj.x, obj.y, world)
        else:
            self._explore(world)

    def _avoid_danger(self, world, danger_objects):
        for obj_info, dx, dy, obj in danger_objects:
            # 学习躲避
            if obj.name not in self.concepts:
                self.concepts[obj.name] = Concept(obj.name, 'object')
            self.learn_from_experience('躲', {'name': obj.name, 'properties': obj.properties}, -5)

            # 计算躲避方向
            avoid_directions = []
            if dx < 0:
                avoid_directions.append((1, 0))
            elif dx > 0:
                avoid_directions.append((-1, 0))
            if dy < 0:
                avoid_directions.append((0, 1))
            elif dy > 0:
                avoid_directions.append((0, -1))

            for adx, ady in avoid_directions:
                new_x, new_y = self.x + adx, self.y + ady
                if 0 <= new_x < world.width and 0 <= new_y < world.height:
                    target = world.grid[new_y][new_x]
                    if target is None:
                        world.move_agent(self, new_x, new_y)
                        self.energy -= 1
                        self.inner_state['fear'] = min(1.0, self.inner_state['fear'] + 0.1)
                        return

        self._explore(world)

    def _eat(self, world, obj, obj_info):
        if isinstance(obj, (Apple, Crystal, Meat, Mushroom, Berry, Water)):
            energy_change = obj.energy_value
            self.energy = max(0, min(self.max_energy, self.energy + energy_change))

            if energy_change > 0:
                self.inner_state['satisfaction'] = min(1.0, self.inner_state['satisfaction'] + energy_change / 80)
                self.inner_state['hunger'] = max(0, self.inner_state['hunger'] - energy_change / 60)
                print(f"✨ 吃了{obj.name}，能量 +{energy_change}")
            else:
                self.inner_state['fear'] = min(1.0, self.inner_state['fear'] + abs(energy_change) / 50)
                self.inner_state['pain'] = min(1.0, self.inner_state['pain'] + abs(energy_change) / 40)
                self.inner_state['hunger'] = max(0, self.inner_state['hunger'] + 0.1)
                print(f"💢 吃了{obj.name}，能量 {energy_change}")

            self.learn_from_experience('吃', obj_info, energy_change)

            # 从世界中移除
            world.grid[obj.y][obj.x] = None
            world.objects.remove(obj)

    def _move_towards(self, tx, ty, world):
        dx = tx - self.x
        dy = ty - self.y

        if abs(dx) > abs(dy):
            new_x = self.x + (1 if dx > 0 else -1)
            new_y = self.y
        else:
            new_x = self.x
            new_y = self.y + (1 if dy > 0 else -1)

        if 0 <= new_x < world.width and 0 <= new_y < world.height:
            target = world.grid[new_y][new_x]
            if isinstance(target, (Rock, Tree)):
                energy_change = -15
                self.energy = max(0, self.energy + energy_change)
                self.learn_from_experience('碰', {'name': target.name, 'properties': target.properties}, energy_change)
                self.inner_state['fear'] = min(1.0, self.inner_state['fear'] + 0.3)
                self.inner_state['pain'] = min(1.0, self.inner_state['pain'] + 0.2)
                print(f"💥 撞到{target.name}！能量 {energy_change}")
            elif target is None:
                world.move_agent(self, new_x, new_y)
                self.energy -= 1

    def _explore(self, world):
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        random.shuffle(directions)

        for dx, dy in directions:
            new_x, new_y = self.x + dx, self.y + dy
            if 0 <= new_x < world.width and 0 <= new_y < world.height:
                target = world.grid[new_y][new_x]
                if target is None:
                    world.move_agent(self, new_x, new_y)
                    self.energy -= 1
                    return


def main():
    world = World(width=25, height=12)

    # 添加更多样化的物体
    for _ in range(5):
        apple = Apple(is_good=True)
        world.add_object(apple, random.randint(2, 22), random.randint(2, 9))

    for _ in range(3):
        bad_apple = Apple(is_good=False)
        world.add_object(bad_apple, random.randint(2, 22), random.randint(2, 9))

    for _ in range(3):
        crystal = Crystal()
        world.add_object(crystal, random.randint(2, 22), random.randint(2, 9))

    for _ in range(4):
        rock = Rock()
        world.add_object(rock, random.randint(2, 22), random.randint(2, 9))

    for _ in range(2):
        meat = Meat(is_fresh=True)
        world.add_object(meat, random.randint(2, 22), random.randint(2, 9))

    for _ in range(2):
        meat_old = Meat(is_fresh=False)
        world.add_object(meat_old, random.randint(2, 22), random.randint(2, 9))

    for _ in range(2):
        mushroom = Mushroom(is_poisonous=True)
        world.add_object(mushroom, random.randint(2, 22), random.randint(2, 9))

    for _ in range(2):
        mushroom_good = Mushroom(is_poisonous=False)
        world.add_object(mushroom_good, random.randint(2, 22), random.randint(2, 9))

    for _ in range(3):
        berry = Berry(is_poisonous=False)
        world.add_object(berry, random.randint(2, 22), random.randint(2, 9))

    for _ in range(1):
        berry_poison = Berry(is_poisonous=True)
        world.add_object(berry_poison, random.randint(2, 22), random.randint(2, 9))

    for _ in range(2):
        tree = Tree()
        world.add_object(tree, random.randint(2, 22), random.randint(2, 9))

    for _ in range(3):
        water = Water()
        world.add_object(water, random.randint(2, 22), random.randint(2, 9))

    agent = HollowCellAgent()
    agent.energy = 35  # 让智能体一开始就比较饿
    world.add_object(agent, 12, 6)

    print("=" * 60)
    print("           🧬 空洞细胞智能体 - 活的生命实验 🧬")
    print("=" * 60)
    print("🍎=好苹果 🍏=坏苹果 💎=水晶 🪨=石头 🥩=鲜肉 🦴=腐肉")
    print("🍄=蘑菇(可能有毒) 🫐=好浆果 🍇=毒浆果 🌳=树 💧=水")
    print("=" * 60)
    print("\n【核心特性】：")
    print("  • 智能体的表达完全从概念网络中自然涌现，没有预设模板！")
    print("  • 智能体通过经验学习，自己建立概念之间的连接")
    print("  • 当饿了、痛了、怕了时，会自己激活相关概念并表达")
    print("  • 这是真正的'活'的数字生命！\n")
    print(world.render())
    print(f"\n初始能量: {agent.energy}")
    print(f"细胞代码数: {len(agent._codes)}")
    print(f"初始表达: \"{agent.generate_utterance()}\"")

    input("\n按回车开始模拟...")

    last_utterance = ""
    for step in range(1, 251):
        agent.update_cellular_rules()
        agent.act(world)

        if step % 8 == 0:
            print(f"\n{'=' * 60}")
            print(f"                      第 {step} 步")
            print(f"{'=' * 60}")
            print(world.render())
            print(f"\n【状态】 能量:{agent.energy:3d} | 饥饿:{agent.inner_state['hunger']:.2f} | "
                  f"满意:{agent.inner_state['satisfaction']:.2f} | 恐惧:{agent.inner_state['fear']:.2f} | "
                  f"痛苦:{agent.inner_state['pain']:.2f}")
            print(f"【思维】 活跃:{agent.inner_state['thought_activation']:.1f} | "
                  f"细胞数:{len(agent._codes):2d} | 欲望能:{agent._desire_energy:.1f} | "
                  f"奇点:{'✅' if agent._singularity else '❌'}")

            utterance = agent.generate_utterance()
            if utterance:
                print(f"\n🧬 智能体说: \"{utterance}\"")
                last_utterance = utterance

            # 显示活跃概念
            active = sorted(
                [(name, c.activation, c.type) for name, c in agent.concepts.items() if c.activation > 0.08],
                key=lambda x: -x[1]
            )
            if active:
                print(f"\n💭 活跃概念流:")
                for name, act, typ in active[:10]:
                    print(f"   {name:6s} [{typ:8s}] 激活度: {act:.3f}")

            # 显示学习到的物体概念
            object_concepts = [name for name, c in agent.concepts.items() if c.type == 'object']
            if object_concepts:
                print(f"\n📚 已理解物体: {', '.join(object_concepts)}")

        if agent.energy <= 0:
            print(f"\n{'=' * 60}")
            print("           💀 智能体能量耗尽，生命结束...")
            print(f"{'=' * 60}")
            break

        if len(world.objects) <= 1:
            print(f"\n{'=' * 60}")
            print("           🏆 所有物体已被探索完毕！")
            print(f"{'=' * 60}")
            break

    print(f"\n{'=' * 60}")
    print("                      模拟总结")
    print(f"{'=' * 60}")
    print(f"最终能量: {agent.energy}")
    print(f"体验次数: {len(agent.experience_log)}")

    print(f"\n【概念网络】（智能体学到的思维结构）:")
    for name, concept in sorted(agent.concepts.items()):
        if concept.type != 'object' and len(concept.experiences) == 0 and not concept.connections:
            continue
        print(f"\n  {name} [{concept.type}]")
        if concept.properties:
            print(f"    属性: {list(concept.properties.keys())}")
        if concept.connections:
            print(f"    连接: {list(concept.connections.keys())}")
        if concept.experiences:
            avg_energy = sum(e['energy_change'] for e in concept.experiences) / len(concept.experiences)
            print(f"    体验: {len(concept.experiences)}次 | 平均能量变化: {avg_energy:+.1f}")
        print(f"    这是智能体自己学到的！")

    print(f"\n{'=' * 60}")
    print("  智能体的每一句表达都是从概念网络中自然涌现的！")
    print("  没有任何预设的模板或固定句式！")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
