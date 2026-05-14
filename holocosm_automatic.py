#!/usr/bin/env python3
import random
import math
import sys
import io
import time
from world_knowledge import WORLD_KNOWLEDGE, initialize_knowledge_for_cell, CAUSAL_RELATIONSHIPS, SITUATION_TYPES
from cognition_systems import CausalReasoning, CrossContextTransfer, Metacognition
from language_generator import SentenceStructureGenerator, SentenceQualityEvaluator, ExpressionLearner

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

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
    def __init__(self, name, x, y, z, energy_value=0, is_good=True, is_poison=False):
        self.name = name
        self.x = x
        self.y = y
        self.z = z
        self.energy_value = energy_value
        self.is_good = is_good
        self.is_poison = is_poison

class HollowCell:
    def __init__(self, name, spawn_x=15, spawn_y=15):
        self.name = name
        self.x = spawn_x + random.randint(-2, 2)
        self.y = spawn_y + random.randint(-2, 2)
        self.z = random.randint(0, 2)
        
        self.energy = 200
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
        self.concept_meanings = {}
        self.observed_utterances = {}
        self.other_cell_understanding = {}
        self.social_memory = {}
        
        initialize_knowledge_for_cell(self)
        
        self.causal_reasoning = CausalReasoning()
        self.cross_context = CrossContextTransfer()
        self.metacognition = Metacognition(self.name)
        
        self.sentence_generator = SentenceStructureGenerator()
        self.quality_evaluator = SentenceQualityEvaluator()
        self.expression_learner = ExpressionLearner()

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
            ('思考', '意义', 0.5), ('时间', '生命', 0.5), ('空间', '世界', 0.5), ('美', '快乐', 0.6)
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
        # 1. 收集激活的概念和状态
        active_concepts = []
        for name, c in self.concepts.items():
            if c.activation > 0.05:
                type_weight = self.type_weights.get(c.type, 0.5)
                adjusted_score = c.activation * type_weight
                if c.emergence_level > 0:
                    adjusted_score *= 1.5
                if name in self.concept_meanings:
                    meaning = self.concept_meanings[name]
                    experience_count = meaning.get('times_experienced', 0)
                    adjusted_score *= (1 + experience_count * 0.1)
                active_concepts.append((name, c, adjusted_score))
        
        active_concepts.sort(key=lambda x: (-x[2]))
        active_concept_names = [n for n, c, s in active_concepts]
        
        if not active_concepts:
            return ""
        
        dominant_state = self._get_dominant_state()
        
        utterance_parts = []
        energy_change = 0
        reasons = []
        
        # 2. 优先用因果链生成：如果有因果关系，用因果关系说话
        if random.random() < 0.5 and self.causal_reasoning.causal_chains:
            # 转换格式，从字典转成列表
            chain_list = []
            for (cause, effect), data in self.causal_reasoning.causal_chains.items():
                if data.get('count', 0) >= 2:
                    chain_list.append({
                        'cause': cause,
                        'effect': effect,
                        'count': data.get('count', 0),
                        'confidence': data.get('confidence', 0)
                    })
            
            if chain_list:
                # 选高频的因果链
                chain_list.sort(key=lambda x: -x['count'])
                chain = random.choice(chain_list[:5])  # 选前5的随机一个
                cause = chain.get('cause', '')
                effect = chain.get('effect', '')
                
                # 因果关系生成
                if cause.startswith('吃_') and len(cause) > 2:
                    food = cause.split('_')[1]  # 吃_X的X
                    if len(food) == 1:  # 是单字
                        if effect == '能量_增加':
                            utterance_parts = [food, '很', '好', '吃']
                        elif effect == '能量_减少':
                            utterance_parts = [food, '不', '好']
        
        # 3. 用结构化句子生成
        if not utterance_parts and random.random() < 0.7:
            utterance_parts = self.sentence_generator.generate_structured_sentence(
                active_concept_names, 
                dominant_state,
                self.concept_meanings,
                self.experience_log
            )
        
        # 4. 兜底
        if not utterance_parts or random.random() < 0.2:
            utterance_parts = self._generate_enhanced_expression(active_concepts, dominant_state)
        
        utterance = ''.join(utterance_parts)
        
        if utterance:
            quality_score, eval_reasons = self.quality_evaluator.evaluate(
                utterance_parts, 
                dominant_state,
                self.causal_reasoning.causal_chains
            )
            
            reasons.extend(eval_reasons)
            
            if quality_score >= 0.7:
                energy_change = 15
                reasons.append("优秀表达+15")
            elif quality_score >= 0.5:
                energy_change = 8
                reasons.append("良好表达+8")
            elif quality_score >= 0.3:
                energy_change = 2
                reasons.append("一般表达+2")
            else:
                energy_change = -5
                reasons.append("表达欠佳-5")
            
            self.energy = max(0, min(self.max_energy, self.energy + energy_change))
            
            self.expression_learner.learn(utterance_parts, quality_score, dominant_state)
            
            self.utterance_history.append({
                'utterance': utterance,
                'state': dominant_state,
                'quality_score': quality_score,
                'energy_change': energy_change,
                'reasons': reasons,
                'timestamp': self.current_step
            })
        
        return utterance if utterance else ""
    
    def _get_dominant_state(self):
        state_weights = {
            'hunger': self.inner_state['hunger'] * 2,
            'loneliness': self.inner_state['loneliness'] * 1.8,
            'fear': self.inner_state['fear'] * 2,
            'satisfaction': self.inner_state['satisfaction'] * 1.5,
            'curiosity': self.inner_state['curiosity'] * 1.5,
            'gratitude': self.inner_state['gratitude'] * 1.5,
            'joy': self.inner_state.get('joy', 0) * 1.2,
            'sadness': self.inner_state.get('sadness', 0) * 1.2,
        }
        
        max_state = max(state_weights.items(), key=lambda x: x[1])
        if max_state[1] > 0.3:
            return max_state[0]
        return 'neutral'
    
    def _generate_enhanced_expression(self, active_concepts, dominant_state):
        parts = []
        
        used_concepts = set()
        
        if dominant_state == 'hunger' and self.inner_state['hunger'] > 0.5:
            parts = self._hunger_smart()
        elif dominant_state == 'satisfaction' and self.inner_state['satisfaction'] > 0.4:
            parts = self._satisfaction_smart()
        elif dominant_state == 'loneliness' and self.inner_state['loneliness'] > 0.4:
            parts = self._loneliness_smart()
        elif dominant_state == 'fear' and self.inner_state['fear'] > 0.3:
            parts = self._fear_smart()
        elif dominant_state == 'curiosity' and self.inner_state['curiosity'] > 0.4:
            parts = self._curiosity_smart()
        elif dominant_state == 'gratitude' and self.inner_state['gratitude'] > 0.3:
            parts = self._gratitude_smart()
        else:
            best_patterns = self.expression_learner.get_best_patterns()
            if best_patterns and random.random() < 0.4:
                parts = random.choice(best_patterns)[:6]
            else:
                parts = self._random_exp_from_active(active_concepts)
        
        return parts
    
    def _hunger_smart(self):
        parts = []
        
        if self.experience_log:
            # 找最近的吃的经验
            recent_eats = [e for e in self.experience_log[-15:] if e.get('action') == 'eat']
            if recent_eats:
                # 优先选能量高的好食物
                good_eats = [e for e in recent_eats if e.get('energy_change', 0) > 10]
                if good_eats:
                    best_e = max(good_eats, key=lambda x: x['energy_change'])
                    obj = best_e.get('object', '')
                    if len(obj) == 1:  # 确保是单字
                        parts = ['我', '想', '吃', obj]
                        return parts
                # 用最近的食物
                last_eat = recent_eats[-1]
                obj = last_eat.get('object', '')
                if len(obj) == 1:
                    parts = ['我', '想', '吃', obj]
                    return parts
        
        return ['我', '饿', '了']
    
    def _satisfaction_smart(self):
        if self.experience_log and self.experience_log[-1].get('energy_change', 0) > 0:
            last = self.experience_log[-1]
            obj = last.get('object', '')
            if len(obj) == 1:  # 单字食物
                if random.random() < 0.5:
                    return [obj, '很', '好', '吃']
                else:
                    return [obj, '好']
        return ['好', '开心']
    
    def _loneliness_smart(self):
        return ['想', '陪伴', '交流']
    
    def _fear_smart(self):
        return ['怕', '躲', '危险']
    
    def _curiosity_smart(self):
        return ['新', '探索', '好奇']
    
    def _gratitude_smart(self):
        return ['谢谢', '他者', '好']
    
    def _random_exp_from_active(self, active_concepts):
        parts = []
        used = set()
        
        for name, c, s in active_concepts:
            if len(parts) >= 6:
                break
            if name not in used and random.random() < s:
                parts.append(name)
                used.add(name)
        
        return parts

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
        nearby_objects = world.get_objects_near(self.x, self.y, self.z, 6)
        nearby_cells = world.get_cells_near(self.x, self.y, self.z, 6)
        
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
            'timestamp': self.current_step,
            'situation': {
                'type': 'survival',
                'features': ['食物', obj.name],
                'outcome': 'energy_change'
            }
        })
        
        # 1. 如果这个概念不存在，创建它！
        if obj.name not in self.concepts:
            new_concept = Concept(obj.name, 'object')
            self.concepts[obj.name] = new_concept
        
        if obj.name not in self.concept_meanings:
            self.concept_meanings[obj.name] = {
                'temperature': 'neutral',
                'wetness': 'none',
                'danger': 'low' if energy_change > 0 else 'high',
                'effect': 'food',
                'description': '',
                'times_experienced': 0,
                'total_energy_change': 0,
                'average_energy': 0,
                'is_good': energy_change > 0,
                'last_experienced': self.current_step,
                'causes': [],
                'effects': []
            }
        
        self.concept_meanings[obj.name]['times_experienced'] += 1
        self.concept_meanings[obj.name]['total_energy_change'] += energy_change
        self.concept_meanings[obj.name]['average_energy'] = (
            self.concept_meanings[obj.name]['total_energy_change'] / 
            self.concept_meanings[obj.name]['times_experienced']
        )
        self.concept_meanings[obj.name]['is_good'] = energy_change > 0
        self.concept_meanings[obj.name]['last_experienced'] = self.current_step
        
        # 2. 激活这个概念！
        if energy_change > 0:
            self.concepts[obj.name].activate(0.8)
        else:
            self.concepts[obj.name].activate(0.6)
        
        self.causal_reasoning.record_sequence(
            '吃_' + obj.name,
            '能量_' + ('增加' if energy_change > 0 else '减少'),
            context='survival'
        )
        
        situation = {
            'type': 'survival',
            'features': ['食物', obj.name]
        }
        self.cross_context.abstract_pattern({
            'action': '吃',
            'object': obj.name,
            'outcome': '能量变化' if energy_change > 0 else '受伤',
            'result': energy_change,
            'success': energy_change > 0
        }, situation)
        
        if energy_change > 0:
            self.metacognition.register_knowledge(obj.name, 0.8)
            self.metacognition.record_prediction(
                f'吃{obj.name}会增加能量',
                energy_change > 0,
                energy_change > 0
            )
            self.metacognition.record_experience('eating', obj.name, {'energy_boost': energy_change})
        else:
            self.metacognition.register_knowledge(obj.name, 0.2)
            self.metacognition.record_prediction(
                f'吃{obj.name}不会有好处',
                energy_change > 0,
                energy_change > 0
            )
            self.metacognition.record_experience('eating_bad', obj.name, {'pain': abs(energy_change)})
        
        return energy_change

    def interact_with_cell(self, other_cell):
        if other_cell == self:
            return ""
        
        self.social_interaction_count += 1
        self.last_interaction_step = self.current_step
        self.inner_state['loneliness'] = 0
        self.inner_state['excitement'] = min(1.0, self.inner_state['excitement'] + 0.1)
        
        understanding = self.other_cell_understanding.get(other_cell.name, {})
        other_is_hungry = understanding.get('is_hungry', False)
        other_is_grateful = understanding.get('is_grateful', False)
        
        if other_is_hungry and self.energy > self.max_energy * 0.5:
            if self.inner_state['altruism'] > 0.3 or self.inner_state['trust'] > 0.4:
                share_amount = min(25, self.energy - 50)
                self.energy -= share_amount
                other_cell.energy += share_amount
                
                help_bonus = int(share_amount * 0.3)
                self.energy += help_bonus
                
                self.inner_state['satisfaction'] = min(1.0, self.inner_state['satisfaction'] + 0.15)
                self.inner_state['joy'] = min(1.0, self.inner_state['joy'] + 0.1)
                self.inner_state['altruism'] = min(1.0, self.inner_state['altruism'] + 0.05)
                other_cell.inner_state['gratitude'] = min(1.0, other_cell.inner_state['gratitude'] + 0.25)
                other_cell.inner_state['trust'] = min(1.0, other_cell.inner_state['trust'] + 0.15)
                
                if other_cell.name not in other_cell.social_memory:
                    other_cell.social_memory[self.name] = {'times_shared': 0, 'last_shared': 0, 'trust_bonus': 0}
                other_cell.social_memory[self.name]['times_shared'] += 1
                other_cell.social_memory[self.name]['last_shared'] = self.current_step
                other_cell.social_memory[self.name]['trust_bonus'] = min(0.5, other_cell.social_memory[self.name]['trust_bonus'] + 0.1)
                
                return f"{self.name} 分享了食物给 {other_cell.name} +{help_bonus}能量"
        
        if self.inner_state['hunger'] > 0.5 and other_cell.energy > other_cell.max_energy * 0.5:
            if other_cell.inner_state['altruism'] > 0.3:
                share_amount = min(25, other_cell.energy - 50)
                other_cell.energy -= share_amount
                self.energy += share_amount
                
                received_bonus = int(share_amount * 0.25)
                self.energy += received_bonus
                
                other_cell.inner_state['satisfaction'] = min(1.0, other_cell.inner_state['satisfaction'] + 0.15)
                other_cell.inner_state['joy'] = min(1.0, other_cell.inner_state['joy'] + 0.1)
                self.inner_state['gratitude'] = min(1.0, self.inner_state['gratitude'] + 0.25)
                self.inner_state['trust'] = min(1.0, self.inner_state['trust'] + 0.15)
                return f"{other_cell.name} 分享了食物给 {self.name} +{received_bonus}能量"
        
        if self.inner_state['trust'] > 0.5 and other_cell.inner_state['trust'] > 0.5:
            cooperation_bonus = 8
            self.energy = min(self.max_energy, self.energy + cooperation_bonus)
            other_cell.energy = min(other_cell.max_energy, other_cell.energy + cooperation_bonus)
            return f"{self.name} 和 {other_cell.name} 建立了信任关系 +{cooperation_bonus}能量"
        
        basic_social_bonus = 3
        self.energy = min(self.max_energy, self.energy + basic_social_bonus)
        other_cell.energy = min(other_cell.max_energy, other_cell.energy + basic_social_bonus)
        return f"{self.name} 和 {other_cell.name} 交流 +{basic_social_bonus}能量"
    
    def understand_other_cell(self, other_cell, utterance):
        if not utterance:
            return
        
        if other_cell.name not in self.observed_utterances:
            self.observed_utterances[other_cell.name] = []
            self.other_cell_understanding[other_cell.name] = {
                'is_hungry': False,
                'is_lonely': False,
                'is_satisfied': False,
                'is_grateful': False,
                'trust_level': 0.2
            }
        
        self.observed_utterances[other_cell.name].append({
            'utterance': utterance,
            'timestamp': self.current_step,
            'energy': other_cell.energy,
            'hunger': other_cell.inner_state['hunger']
        })
        
        if len(self.observed_utterances[other_cell.name]) > 10:
            self.observed_utterances[other_cell.name].pop(0)
        
        recent = self.observed_utterances[other_cell.name][-3:]
        
        # 1. 关键词识别与内部状态调整
        words = list(utterance)
        
        # 识别食物词并激活对应概念
        for word in words:
            if word in self.concept_meanings and word in self.concepts:
                meaning = self.concept_meanings[word]
                if meaning.get('average_energy', 0) > 0:
                    # 这是好东西！
                    self.concepts[word].activate(0.4)
                elif meaning.get('average_energy', 0) < 0:
                    # 这是坏东西！
                    self.concepts[word].activate(0.3)
        
        # 2. 状态推测
        hungry_count = sum(1 for r in recent if '饿' in r['utterance'] or '吃' in r['utterance'])
        if hungry_count >= 1:
            self.other_cell_understanding[other_cell.name]['is_hungry'] = True
            self.inner_state['altruism'] = min(1.0, self.inner_state['altruism'] + 0.03)
        else:
            self.other_cell_understanding[other_cell.name]['is_hungry'] = False
        
        lonely_count = sum(1 for r in recent if '陪伴' in r['utterance'] or '交流' in r['utterance'] or '孤独' in r['utterance'])
        if lonely_count >= 1:
            self.other_cell_understanding[other_cell.name]['is_lonely'] = True
            self.inner_state['joy'] = min(1.0, self.inner_state['joy'] + 0.02)
        else:
            self.other_cell_understanding[other_cell.name]['is_lonely'] = False
        
        satisfied_count = sum(1 for r in recent if '好' in r['utterance'] or '满意' in r['utterance'] or '开心' in r['utterance'])
        if satisfied_count >= 1:
            self.other_cell_understanding[other_cell.name]['is_satisfied'] = True
            self.inner_state['satisfaction'] = min(1.0, self.inner_state['satisfaction'] + 0.02)
        else:
            self.other_cell_understanding[other_cell.name]['is_satisfied'] = False
        
        grateful_count = sum(1 for r in recent if '谢谢' in r['utterance'])
        if grateful_count >= 1:
            self.other_cell_understanding[other_cell.name]['is_grateful'] = True
            self.inner_state['trust'] = min(1.0, self.inner_state['trust'] + 0.05)
            self.inner_state['joy'] = min(1.0, self.inner_state['joy'] + 0.03)
        
        # 3. 因果学习：如果对方刚说了某个词然后发生了某件事
        if len(recent) >= 2:
            prev_utter = recent[-2]['utterance']
            curr_energy = recent[-1]['energy']
            prev_energy = recent[-2]['energy']
            
            if curr_energy > prev_energy + 10:
                # 对方能量增加了，看看之前说了什么
                for word in list(prev_utter):
                    if word in self.concept_meanings:
                        # 记录：提这个词->能量增加
                        self.causal_reasoning.record_sequence(
                            f'说_{word}',
                            '能量_增加',
                            context='social'
                        )
        
        understanding = self.other_cell_understanding[other_cell.name]
        
        # 4. 根据理解调整行为倾向
        if understanding['is_hungry']:
            self.concepts['他者'].activate(0.5)
            if self.inner_state['altruism'] > 0.5 and self.energy > self.max_energy * 0.6:
                # 更可能分享
                pass
        
        if understanding['is_lonely']:
            self.concepts['陪伴'].activate(0.3)
            self.concepts['交流'].activate(0.2)
    
    def evaluate_and_debate(self, other_cell, utterance, world):
        if not utterance:
            return ""
        
        score = 0
        reasons = []
        
        words = list(utterance)
        for word in words:
            if word in self.concept_meanings:
                meaning = self.concept_meanings[word]
                if meaning['is_good'] and meaning['average_energy'] > 0:
                    score += 1
                    reasons.append(f'{word}是好的')
                elif not meaning['is_good'] and meaning['average_energy'] < 0:
                    score += 1
                    reasons.append(f'{word}是不好的')
                elif meaning['average_energy'] == 0:
                    score += 0.5
                    reasons.append(f'{word}是中性的')
                else:
                    score -= 0.5
                    reasons.append(f'{word}有争议')
        
        total_words = len([w for w in words if w in self.concept_meanings])
        if total_words > 0:
            correctness = score / total_words
        else:
            correctness = 0.5
        
        debate_result = ""
        
        if correctness > 0.7:
            affirmation_bonus = int(correctness * 8)
            other_cell.energy = min(other_cell.max_energy, other_cell.energy + affirmation_bonus)
            learning_bonus = int(correctness * 3)
            self.energy = min(self.max_energy, self.energy + learning_bonus)
            self.inner_state['trust'] = min(1.0, self.inner_state['trust'] + 0.1)
            self.inner_state['joy'] = min(1.0, self.inner_state['joy'] + 0.1)
            debate_result = f"认同 {other_cell.name} +{affirmation_bonus}能量 学到+{learning_bonus}"
        
        elif correctness < 0.3:
            penalty = int((0.5 - correctness) * 20)
            other_cell.energy = max(0, other_cell.energy - penalty)
            
            correction_bonus = int((0.5 - correctness) * 25)
            self.energy = min(self.max_energy, self.energy + correction_bonus)
            
            correction_utterance = self.generate_correction_utterance(other_cell, utterance)
            
            self.inner_state['satisfaction'] = min(1.0, self.inner_state['satisfaction'] + 0.2)
            self.inner_state['confidence'] = min(1.0, self.inner_state['confidence'] + 0.1)
            
            debate_result = f"否定 {other_cell.name} -{penalty}能量, 纠正:+{correction_bonus}能量 \"{correction_utterance}\""
        else:
            debate_result = f"保留意见 {other_cell.name}"
        
        return debate_result
    
    def generate_correction_utterance(self, other_cell, wrong_utterance):
        corrections = []
        
        words = list(wrong_utterance)
        for word in words:
            if word in self.concept_meanings:
                meaning = self.concept_meanings[word]
                if meaning['is_good']:
                    corrections.append(word)
                    corrections.append('好')
                else:
                    corrections.append(word)
                    corrections.append('坏')
        
        if not corrections and self.experience_log:
            recent = self.experience_log[-3:]
            for exp in recent:
                obj = exp.get('object', '')
                if obj and exp.get('energy_change', 0) > 0:
                    corrections.append(obj)
                    corrections.append('好')
                    break
                elif obj and exp.get('energy_change', 0) < 0:
                    corrections.append(obj)
                    corrections.append('坏')
                    break
        
        if not corrections:
            corrections = ['不', '同意', '坏']
        
        return ''.join(corrections[:8])

    def decide_action(self, world):
        nearby_objects, nearby_cells = self.sense(world)
        
        all_cells = [c for c in world.cells if c != self]
        
        if self.inner_state['hunger'] > 0.8 and nearby_objects:
            best_obj = max(nearby_objects, key=lambda o: o.energy_value)
            prediction = self.causal_reasoning.predict('吃_' + best_obj.name)
            if prediction:
                best_obj.predicted_effect = prediction[0]['event'] if prediction else '未知'
            return ('eat', best_obj)
        
        if self.inner_state['loneliness'] > 0.4:
            if nearby_cells:
                nearest_cell = min(nearby_cells, key=lambda c: self._distance_to(c))
                if nearest_cell != self:
                    if self.inner_state['loneliness'] > 0.7 or random.random() < 0.4:
                        return ('interact', nearest_cell)
            
            if all_cells:
                nearest_cell = min(all_cells, key=lambda c: self._distance_to(c))
                dx = nearest_cell.x - self.x
                dy = nearest_cell.y - self.y
                dz = nearest_cell.z - self.z
                if dx != 0:
                    dx = dx // abs(dx)
                if dy != 0:
                    dy = dy // abs(dy)
                if dz != 0:
                    dz = dz // abs(dz)
                return ('move', (dx, dy, dz))
        
        if self.inner_state['curiosity'] > 0.5 and nearby_objects:
            unknown_objects = [o for o in nearby_objects if o.name not in self.known_objects]
            if unknown_objects:
                return ('explore', random.choice(unknown_objects))
        
        current_situation = {
            'type': 'survival',
            'features': ['饥饿'] if self.inner_state['hunger'] > 0.5 else []
        }
        transferred = self.cross_context.transfer_knowledge(current_situation, self)
        
        if self.inner_state['hunger'] > 0.5 and nearby_objects:
            best_obj = max(nearby_objects, key=lambda o: o.energy_value)
            return ('eat', best_obj)
        
        if self.inner_state['fear'] > 0.5:
            directions = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)]
            return ('move', random.choice(directions))
        
        if random.random() < 0.2:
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
        self.time_of_day = 'day'
        self.weather_cycle = ['sunny', 'cloudy', 'rain', 'sunny', 'cloudy', 'sunny']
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
            ('果', 30, True, False),
            ('果', 30, True, False),
            ('果', 30, True, False),
            ('果', 30, True, False),
            ('果', 30, True, False),
            ('毒', -18, False, True),
            ('毒', -18, False, True),
            ('晶', 50, True, False),
            ('晶', 50, True, False),
            ('晶', 50, True, False),
            ('蘑', -35, False, True),
            ('菇', 25, True, False),
            ('菇', 25, True, False),
            ('莓', 18, True, False),
            ('莓', 18, True, False),
            ('莓', 18, True, False),
            ('莓', 18, True, False),
            ('毒', -22, False, True),
            ('毒', -22, False, True),
            ('肉', 60, True, False),
            ('肉', 60, True, False),
            ('水', 10, True, False),
            ('水', 10, True, False),
            ('水', 10, True, False),
            ('水', 10, True, False),
            ('水', 10, True, False),
            ('金', 70, True, False),
            ('金', 70, True, False),
            ('石', -15, False, False),
            ('石', -15, False, False),
            ('奇', 35, True, False),
            ('奇', 35, True, False),
            ('奇', 35, True, False),
            ('花', 8, True, False),
            ('花', 8, True, False),
            ('花', 8, True, False),
            ('鱼', 40, True, False),
            ('鱼', 40, True, False),
            ('鱼', 40, True, False),
            ('蜜', 45, True, False),
            ('蜜', 45, True, False),
            ('饼', 35, True, False),
            ('饼', 35, True, False),
            ('酪', 38, True, False),
            ('酪', 38, True, False),
            ('萝', 22, True, False),
            ('萝', 22, True, False),
            ('蕉', 28, True, False),
            ('蕉', 28, True, False),
            ('桃', 32, True, False),
            ('桃', 32, True, False),
            ('糕', 55, True, False),
            ('糕', 55, True, False),
            ('酒', 40, True, False),
            ('巧', 42, True, False),
            ('巧', 42, True, False),
            ('冰', 35, True, False),
            ('蘑', -40, False, True),
            ('刺', -10, False, False),
            ('宝', 65, True, False),
            ('宝', 65, True, False)
        ]
        
        for template in object_templates:
            while True:
                x, y, z = random.randint(0, 29), random.randint(0, 29), random.randint(0, 5)
                if (x, y, z) not in self.obstacles and not self._has_object_at(x, y, z):
                    obj = WorldObject(template[0], x, y, z, *template[1:])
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
        
        if self.time % (self.day_length // 4) == 0:
            self._spawn_objects()
        
        season_cycle = ['spring', 'summer', 'autumn', 'winter']
        self.season = season_cycle[(self.time // 400) % 4]
        
        hour = (self.time % self.day_length) / self.day_length
        if hour < 0.25:
            self.temperature = 15 + hour * 20
            self.time_of_day = 'morning'
        elif hour < 0.5:
            self.temperature = 35 - (hour - 0.25) * 10
            self.time_of_day = 'day'
        elif hour < 0.75:
            self.temperature = 25 - (hour - 0.5) * 15
            self.time_of_day = 'evening'
        else:
            self.temperature = 10 + (hour - 0.75) * 5
            self.time_of_day = 'night'
        
        # 根据季节调整温度
        if self.season == 'winter':
            self.temperature -= 15
        elif self.season == 'summer':
            self.temperature += 10
        
        # 天气变化
        if self.time % 30 == 0:
            weather_index = (self.time // 30) % len(self.weather_cycle)
            self.weather = self.weather_cycle[weather_index]
    
    def apply_environmental_effects(self, cell):
        """应用环境对细胞的影响"""
        from world_knowledge import get_environmental_effects
        
        effects = get_environmental_effects(self.weather, self.time_of_day, self.temperature)
        
        for effect in effects:
            if effect['energy_change'] != 0:
                cell.energy = max(0, cell.energy + effect['energy_change'])
            
            for concept in effect.get('concepts_affected', []):
                if concept in cell.concepts:
                    cell.concepts[concept].activate(effect['intensity'])
            
            # 记录环境经验
            cell.metacognition.record_experience(
                effect['type'],
                effect['concept'],
                {
                    'weather': self.weather,
                    'time': self.time_of_day,
                    'temp': round(self.temperature, 1)
                }
            )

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
    print("                    HOLOCOSM - 空洞细胞宇宙 (自动运行模式)")
    print("=" * 80)
    print("\n核心特性:")
    print("  - 30x30x6 三维网格世界")
    print("  - 日夜循环与季节变化")
    print("  - 温度与天气系统")
    print("  - 六个空洞细胞智能体")
    print("  - 24种内在状态值")
    print("  - 概念涌现机制")
    print("  - 社交行为与信任系统")
    print("  - 丰富的资源系统")
    print("  - 自动运行1000步，每10步报告状态")
    print("=" * 80)
    
    world = HoloCosm()
    
    cell1 = HollowCell('晨曦')
    cell2 = HollowCell('暮雨')
    cell3 = HollowCell('星渊')
    cell4 = HollowCell('流云')
    cell5 = HollowCell('月影')
    cell6 = HollowCell('极光')
    
    world.cells.append(cell1)
    world.cells.append(cell2)
    world.cells.append(cell3)
    world.cells.append(cell4)
    world.cells.append(cell5)
    world.cells.append(cell6)
    
    print(f"\n初始能量: {cell1.name}={cell1.energy}, {cell2.name}={cell2.energy}, {cell3.name}={cell3.energy}, {cell4.name}={cell4.energy}, {cell5.name}={cell5.energy}, {cell6.name}={cell6.energy}")
    print("=" * 80)
    
    step = 0
    max_steps = 150
    while all(cell.energy > 0 for cell in world.cells) and step < max_steps:
        step += 1
        
        world.update_time()
        time_of_day = world.get_time_of_day()
        
        if step % 10 == 0:
            print(f"\n{'=' * 80}")
            print(f"=== 第 {step} 步 | {world.season} | {time_of_day} | 温度: {world.temperature:.1f}C | 天气: {world.weather} ===")
            print(f"{'=' * 80}")
        else:
            print(f"\n=== 第 {step} 步 ===")
        
        for cell in world.cells:
            cell.current_step = step
            other_cells = [c for c in world.cells if c != cell]
            
            # 应用环境效果
            world.apply_environmental_effects(cell)
            
            cell.update_state(world.time, other_cells)
            
            utterance = cell.generate_utterance()
            
            action_type, target = cell.decide_action(world)
            
            if step % 10 == 0:
                print(f"\n{cell.name}:")
                print(f"  位置: ({cell.x},{cell.y},{cell.z}) | 能量: {cell.energy:.1f}")
                print(f"  饥饿: {cell.inner_state['hunger']:.2f} | 孤独: {cell.inner_state['loneliness']:.2f} | 喜悦: {cell.inner_state['joy']:.2f}")
                print(f"  恐惧: {cell.inner_state['fear']:.2f} | 自信: {cell.inner_state['confidence']:.2f} | 信任: {cell.inner_state['trust']:.2f}")
                if utterance:
                    print(f"  说: \"{utterance}\"")
            
            action_msg = ""
            if action_type == 'eat' and target:
                result = cell.interact_with_object(target)
                world.remove_object(target)
                action_msg = f"吃掉了 {target.name}, 能量变化: {result:+d}"
            
            elif action_type == 'move' and target:
                dx, dy, dz = target
                if cell.move(world, dx, dy, dz):
                    action_msg = f"移动到 ({cell.x},{cell.y},{cell.z})"
                else:
                    action_msg = "无法移动"
            
            elif action_type == 'interact' and target:
                result = cell.interact_with_cell(target)
                action_msg = result
                if hasattr(target, 'utterance_history') and target.utterance_history:
                    last_utterance = target.utterance_history[-1].get('utterance', '')
                    cell.understand_other_cell(target, last_utterance)
                    if last_utterance and random.random() < 0.6:
                        debate_result = cell.evaluate_and_debate(target, last_utterance, world)
                        if debate_result and ("认同" in debate_result or "否定" in debate_result or "保留" in debate_result):
                            action_msg += f" | {debate_result}"
            
            elif action_type == 'explore' and target:
                result = cell.interact_with_object(target)
                world.remove_object(target)
                action_msg = f"探索了 {target.name}, 能量变化: {result:+d}"
            
            if step % 10 == 0 and action_msg:
                print(f"  {action_msg}")
            
            cell.energy = max(0, cell.energy - 0.5)
        
        if step % 10 == 0:
            print(f"\n{'=' * 80}")
            print("世界状态:")
            print(f"  时间: {world.time} | 季节: {world.season} | 天气: {world.weather} | 物体数量: {len(world.objects)}")
            for cell in world.cells:
                print(f"  {cell.name} 概念数: {len(cell.concepts)} | 涌现概念: {len([c for c in cell.concepts.values() if c.emergence_level > 0])}")
                emergent = [c.name for c in cell.concepts.values() if c.emergence_level > 0]
                if emergent:
                    print(f"    涌现概念: {', '.join(emergent[:10])}")
            print(f"{'=' * 80}")
        
        time.sleep(0.1)
    
    print(f"\n{'=' * 80}")
    print("模拟结束!")
    print(f"{'=' * 80}")
    print(f"\n最终状态:")
    for cell in world.cells:
        print(f"\n{cell.name}:")
        print(f"  能量={cell.energy}, 经验={len(cell.experience_log)}, 概念数={len(cell.concepts)}")
        print(f"  涌现概念: {len([c for c in cell.concepts.values() if c.emergence_level > 0])}")
        emergent = [c.name for c in cell.concepts.values() if c.emergence_level > 0]
        if emergent:
            print(f"  涌现概念列表: {', '.join(emergent)}")
        print(f"  内在状态:")
        for key, value in cell.inner_state.items():
            if value > 0.1:
                print(f"    {key}: {value:.2f}")
        
        print(f"  【认知系统状态】:")
        
        causal_count = len(cell.causal_reasoning.causal_chains)
        print(f"    因果推理: 发现 {causal_count} 个因果链")
        if causal_count > 0:
            top_chains = list(cell.causal_reasoning.causal_chains.items())[:3]
            for (cause, effect), data in top_chains:
                print(f"      {cause} → {effect} (置信度:{data['confidence']:.2f}, 次数:{data['count']})")
        
        meta_knowledge = cell.metacognition.know_what_knows()
        print(f"    元认知:")
        print(f"      已知概念数: {len(meta_knowledge['known'])}")
        print(f"      未知概念数: {len(meta_knowledge['unknown'])}")
        print(f"      预测准确度: {meta_knowledge['accuracy']:.2f}")
        print(f"      自我置信度: {meta_knowledge['confidence']:.2f}")
        if meta_knowledge['gaps']:
            print(f"      知识缺口: {', '.join([g['concept'] for g in meta_knowledge['gaps'][:3]])}")
        
        pattern_count = len(cell.cross_context.situation_patterns)
        print(f"    跨情境迁移: 发现 {pattern_count} 个情境模式")

if __name__ == "__main__":
    main()
