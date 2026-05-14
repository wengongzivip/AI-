#!/usr/bin/env python3
import random
import math
from collections import defaultdict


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


class ReflectionFramework:
    def __init__(self, name, pattern_types, component_types, weight=1.0):
        self.name = name
        self.pattern_types = pattern_types
        self.component_types = component_types
        self.weight = weight
        self.success_count = 0
        self.total_count = 0
        self.innovation_score = 0.0

    def calculate_effectiveness(self):
        if self.total_count == 0:
            return 0.5
        return self.success_count / self.total_count


class WorldObject:
    def __init__(self, name, symbol, energy_value=0, is_good=True, is_poison=False, category='food'):
        self.name = name
        self.symbol = symbol
        self.energy_value = energy_value
        self.category = category
        self.properties = {
            'energy_value': energy_value,
            'is_good': is_good,
            'poison': is_poison,
            'category': category
        }


class MetaFrameworkAgent:
    def __init__(self):
        self.energy = 100
        self.max_energy = 200
        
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
            'creativity': 0.3
        }
        
        self.experience_log = []
        self.reflection_history = []
        self.meta_cognition = {}
        
        self.reflection_frameworks = self._init_reflection_frameworks()
        self.objects_in_world = []
        
        self.framework_evaluation_history = []

    def _init_concept_network(self):
        self.concepts['我'] = Concept('我', 'self')
        self.concepts['他者'] = Concept('他者', 'self')
        self.concepts['给予'] = Concept('给予', 'action')
        self.concepts['请求'] = Concept('请求', 'action')
        self.concepts['谢谢'] = Concept('谢谢', 'feeling')
        self.concepts['孤独'] = Concept('孤独', 'feeling')
        self.concepts['感恩'] = Concept('感恩', 'feeling')
        self.concepts['困惑'] = Concept('困惑', 'feeling')
        
        self.concepts['意识'] = Concept('意识', 'meta')
        self.concepts['思考'] = Concept('思考', 'meta')
        self.concepts['记忆'] = Concept('记忆', 'meta')
        self.concepts['自己'] = Concept('自己', 'meta')
        self.concepts['反思'] = Concept('反思', 'meta')
        self.concepts['创造'] = Concept('创造', 'meta')
        self.concepts['进化'] = Concept('进化', 'meta')
        
        self.concepts['为什么'] = Concept('为什么', 'meta')
        self.concepts['是不是'] = Concept('是不是', 'meta')
        self.concepts['好像'] = Concept('好像', 'meta')
        self.concepts['应该'] = Concept('应该', 'meta')
        self.concepts['也许'] = Concept('也许', 'meta')
        self.concepts['一直'] = Concept('一直', 'meta')
        self.concepts['总是'] = Concept('总是', 'meta')
        self.concepts['从来'] = Concept('从来', 'meta')
        
        self.concepts['吃'] = Concept('吃', 'action')
        self.concepts['走'] = Concept('走', 'action')
        self.concepts['看'] = Concept('看', 'action')
        self.concepts['躲'] = Concept('躲', 'action')
        self.concepts['找'] = Concept('找', 'action')
        self.concepts['换'] = Concept('换', 'action')
        self.concepts['问'] = Concept('问', 'action')
        self.concepts['学'] = Concept('学', 'action')
        
        self.concepts['谨慎'] = Concept('谨慎', 'strategy')
        self.concepts['冒险'] = Concept('冒险', 'strategy')
        self.concepts['创新'] = Concept('创新', 'strategy')
        
        self.concepts['饿'] = Concept('饿', 'feeling')
        self.concepts['痛'] = Concept('痛', 'feeling')
        self.concepts['怕'] = Concept('怕', 'feeling')
        self.concepts['好'] = Concept('好', 'feeling')
        self.concepts['开心'] = Concept('开心', 'feeling')
        self.concepts['焦虑'] = Concept('焦虑', 'feeling')
        self.concepts['无聊'] = Concept('无聊', 'feeling')
        self.concepts['满意'] = Concept('满意', 'feeling')
        self.concepts['错'] = Concept('错', 'feeling')
        
        self.concepts['能量'] = Concept('能量', 'attribute')
        self.concepts['要'] = Concept('要', 'attribute')
        self.concepts['想'] = Concept('想', 'attribute')
        self.concepts['毒'] = Concept('毒', 'attribute')
        self.concepts['坏'] = Concept('坏', 'attribute')
        self.concepts['新'] = Concept('新', 'attribute')
        self.concepts['存在'] = Concept('存在', 'attribute')
        
        self.concepts['我'].connect_to(self.concepts['意识'], 0.8)
        self.concepts['意识'].connect_to(self.concepts['思考'], 0.7)
        self.concepts['思考'].connect_to(self.concepts['反思'], 0.8)
        self.concepts['反思'].connect_to(self.concepts['创造'], 0.7)
        self.concepts['创造'].connect_to(self.concepts['进化'], 0.6)
        self.concepts['他者'].connect_to(self.concepts['给予'], 0.8)
        self.concepts['给予'].connect_to(self.concepts['感恩'], 0.6)
        self.concepts['饿'].connect_to(self.concepts['请求'], 0.5)
        self.concepts['请求'].connect_to(self.concepts['他者'], 0.4)
        self.concepts['我'].connect_to(self.concepts['孤独'], 0.3)
        self.concepts['困惑'].connect_to(self.concepts['为什么'], 0.7)

    def _init_reflection_frameworks(self):
        frameworks = [
            ReflectionFramework(
                'problem_analysis',
                ['hunger_sustained', 'energy_suppressed'],
                ['why', 'duration', 'feeling'],
                weight=1.0
            ),
            ReflectionFramework(
                'self_doubt',
                ['fear_spike', 'low_success'],
                ['doubt', 'feeling', 'modal'],
                weight=1.0
            ),
            ReflectionFramework(
                'exploration',
                ['boredom'],
                ['negation', 'feeling', 'action'],
                weight=1.0
            ),
            ReflectionFramework(
                'self_observation',
                ['hunger_sustained', 'low_success'],
                ['self', 'why', 'feeling'],
                weight=1.0
            ),
            ReflectionFramework(
                'social_request',
                ['hunger_sustained'],
                ['self', 'request', 'action'],
                weight=1.0
            )
        ]
        return frameworks

    def update_state(self):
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

        if self.concepts['他者'].get_avg_activation(20) < 0.1 and self.inner_state['hunger'] < 0.3:
            self.concepts['孤独'].activate(0.2)

    def detect_patterns(self):
        patterns = []
        
        hunger_sustained = self.concepts['饿'].detect_pattern('sustained')
        if hunger_sustained > 0.5:
            patterns.append(('hunger_sustained', hunger_sustained))
        
        energy_suppressed = self.concepts['能量'].detect_pattern('suppressed')
        if energy_suppressed > 0.6:
            patterns.append(('energy_suppressed', energy_suppressed))
        
        fear_spike = self.concepts['怕'].detect_pattern('spike')
        if fear_spike > 0.4:
            patterns.append(('fear_spike', fear_spike))
        
        recent = self.experience_log[-10:]
        if recent:
            success_rate = sum(1 for e in recent if e['energy_change'] > 0) / len(recent)
            if success_rate < 0.5:
                patterns.append(('low_success', 1.0 - success_rate))
        
        if len(self.experience_log) >= 20:
            recent_objects = [e['object'] for e in self.experience_log[-20:]]
            unique_objects = len(set(recent_objects))
            boredom_level = 1.0 - (unique_objects / len(recent_objects))
            if boredom_level > 0.5:
                patterns.append(('boredom', boredom_level))
        
        return patterns

    def learn_from_experience(self, action, obj, energy_change):
        obj_name = obj.name
        
        self.experience_log.append({
            'action': action,
            'object': obj_name,
            'energy_change': energy_change,
            'timestamp': len(self.experience_log)
        })
        
        if obj_name not in self.concepts:
            self.concepts[obj_name] = Concept(obj_name, 'object')
        
        obj_concept = self.concepts[obj_name]
        
        if energy_change > 0:
            obj_concept.connect_to(self.concepts['好'], 0.6 + energy_change / 100)
            self.concepts['好'].connect_to(obj_concept, 0.5)
            obj_concept.connect_to(self.concepts['能量'], 0.5)
        else:
            obj_concept.connect_to(self.concepts['坏'], 0.6 + abs(energy_change) / 100)
            self.concepts['坏'].connect_to(obj_concept, 0.5)
        
        decision_key = f"{action}_{obj_name}"
        if decision_key not in self.meta_cognition:
            self.meta_cognition[decision_key] = {'success': 0, 'failure': 0, 'total': 0}
        self.meta_cognition[decision_key]['total'] += 1
        if energy_change > 0:
            self.meta_cognition[decision_key]['success'] += 1
        else:
            self.meta_cognition[decision_key]['failure'] += 1

    def evaluate_framework_effectiveness(self):
        if not self.reflection_frameworks:
            return 0.0
        
        total_effectiveness = sum(f.calculate_effectiveness() for f in self.reflection_frameworks)
        avg_effectiveness = total_effectiveness / len(self.reflection_frameworks)
        
        self.framework_evaluation_history.append({
            'avg_effectiveness': avg_effectiveness,
            'timestamp': len(self.experience_log)
        })
        
        if len(self.framework_evaluation_history) > 10:
            self.framework_evaluation_history.pop(0)
        
        return avg_effectiveness

    def generate_new_framework(self):
        pattern_types = ['hunger_sustained', 'energy_suppressed', 'fear_spike', 'low_success', 'boredom']
        component_types = ['why', 'duration', 'negation', 'doubt', 'modal', 'feeling', 'self', 'action', 'request']
        
        new_patterns = random.sample(pattern_types, random.randint(1, 2))
        new_components = random.sample(component_types, random.randint(2, 4))
        
        new_name = f"framework_{len(self.reflection_frameworks) + 1}"
        new_framework = ReflectionFramework(new_name, new_patterns, new_components, weight=1.0)
        
        new_framework.innovation_score = self.calculate_innovation_score(new_framework)
        
        self.reflection_frameworks.append(new_framework)
        print(f"\n🌟 创造了新的反思框架: {new_name}")
        print(f"   触发模式: {new_patterns}")
        print(f"   使用组件: {new_components}")
        print(f"   创新评分: {new_framework.innovation_score:.2f}")
        
        return new_framework

    def calculate_innovation_score(self, framework):
        score = 0.0
        
        existing_patterns = set()
        existing_components = set()
        for f in self.reflection_frameworks:
            existing_patterns.update(f.pattern_types)
            existing_components.update(f.component_types)
        
        new_patterns = set(framework.pattern_types) - existing_patterns
        new_components = set(framework.component_types) - existing_components
        
        score += len(new_patterns) * 0.3
        score += len(new_components) * 0.3
        score += random.random() * 0.4
        
        return score

    def replace_ineffective_framework(self):
        worst_framework = None
        worst_effectiveness = 1.0
        
        for framework in self.reflection_frameworks:
            effectiveness = framework.calculate_effectiveness()
            if framework.total_count > 5 and effectiveness < worst_effectiveness:
                worst_effectiveness = effectiveness
                worst_framework = framework
        
        if worst_framework and worst_effectiveness < 0.2:
            pattern_types = ['hunger_sustained', 'energy_suppressed', 'fear_spike', 'low_success', 'boredom']
            component_types = ['why', 'duration', 'negation', 'doubt', 'modal', 'feeling', 'self', 'action', 'request']
            
            worst_framework.pattern_types = random.sample(pattern_types, random.randint(1, 2))
            worst_framework.component_types = random.sample(component_types, random.randint(2, 4))
            worst_framework.weight = 1.0
            worst_framework.success_count = 0
            worst_framework.total_count = 0
            
            print(f"\n🔄 替换了无效框架: {worst_framework.name}")
            print(f"   新模式: {worst_framework.pattern_types}")
            print(f"   新组件: {worst_framework.component_types}")

    def evolve_concept_network(self):
        if self.inner_state['creativity'] > 0.7:
            self._add_new_concept()
        
        self._prune_inactive_concepts()
        self._strengthen_useful_connections()

    def _add_new_concept(self):
        vowels = ['啊', '哦', '咦', '嗯', '呀', '啦', '呢', '吗']
        consonants = ['什', '么', '怎', '哪', '那', '这', '谁', '哪']
        
        new_name = random.choice(consonants) + random.choice(vowels)
        
        if new_name not in self.concepts:
            new_concept = Concept(new_name, 'meta')
            self.concepts[new_name] = new_concept
            
            related_concepts = random.sample(
                ['为什么', '是不是', '好像', '应该', '饿', '怕', '好', '想'],
                2
            )
            for related in related_concepts:
                if related in self.concepts:
                    new_concept.connect_to(self.concepts[related], 0.3)
                    self.concepts[related].connect_to(new_concept, 0.2)
            
            print(f"\n💡 创造了新概念: '{new_name}'")

    def _prune_inactive_concepts(self):
        inactive_concepts = []
        for name, concept in self.concepts.items():
            if concept.type in ['meta', 'feeling']:
                avg_activation = concept.get_avg_activation(50)
                if avg_activation < 0.01 and concept.creativity_score < 0.1:
                    inactive_concepts.append(name)
        
        if inactive_concepts and random.random() < 0.1:
            concept_to_remove = random.choice(inactive_concepts)
            del self.concepts[concept_to_remove]
            print(f"\n🧹 删除了无效概念: '{concept_to_remove}'")

    def _strengthen_useful_connections(self):
        for name, concept in self.concepts.items():
            for conn_name, weight in list(concept.connections.items()):
                if conn_name in self.concepts:
                    conn_concept = self.concepts[conn_name]
                    if concept.activation > 0.5 and conn_concept.activation > 0.5:
                        new_weight = min(1.0, weight + 0.05)
                        concept.connections[conn_name] = new_weight

    def select_reflection_framework(self, patterns):
        pattern_types = [p[0] for p in patterns]
        
        avg_effectiveness = self.evaluate_framework_effectiveness()
        
        if avg_effectiveness < 0.5 and random.random() < self.inner_state['creativity']:
            self.generate_new_framework()
        
        self.replace_ineffective_framework()
        self.evolve_concept_network()
        
        compatible_frameworks = []
        for framework in self.reflection_frameworks:
            matches = sum(1 for pt in framework.pattern_types if pt in pattern_types)
            if matches > 0:
                effectiveness = framework.calculate_effectiveness()
                score = matches * (0.5 + effectiveness) * framework.weight * (1 + framework.innovation_score)
                compatible_frameworks.append((framework, score))
        
        if compatible_frameworks:
            compatible_frameworks.sort(key=lambda x: -x[1])
            
            if random.random() < self.inner_state['creativity'] * 0.5 and len(compatible_frameworks) > 1:
                return random.choice(compatible_frameworks[:2])[0]
            
            return compatible_frameworks[0][0]
        return None

    def generate_emergent_reflection(self):
        patterns = self.detect_patterns()
        
        if not patterns:
            return None
        
        framework = self.select_reflection_framework(patterns)
        
        if not framework:
            return None
        
        framework.total_count += 1
        
        component_weights = {
            'why': {'为什么': 1.0, '为何': 0.8, '怎么': 0.9},
            'duration': {'一直': 1.0, '总是': 0.9, '持续': 0.7, '从来': 0.6},
            'negation': {'没有': 1.0, '少': 0.8, '不够': 0.9},
            'doubt': {'是不是': 1.0, '难道': 0.7, '好像': 0.8},
            'modal': {'应该': 1.0, '需要': 0.9, '可以': 0.8},
            'feeling': {'饿': 1.0, '怕': 1.0, '痛': 1.0, '错': 1.0, '孤独': 1.0, '感恩': 1.0, '困惑': 1.0},
            'self': {'我': 1.0, '自己': 0.8, '他者': 0.8},
            'action': {'吃': 1.0, '找': 0.9, '换': 0.7, '问': 0.8, '学': 0.8},
            'request': {'请求': 1.0, '给予': 0.8, '谢谢': 0.9}
        }
        
        reflection_components = []
        
        for comp_type in framework.component_types:
            if comp_type in component_weights:
                words = list(component_weights[comp_type].keys())
                selected_word = random.choice(words)
                reflection_components.append(selected_word)
        
        if reflection_components:
            reflection_components = list(set(reflection_components))
            random.shuffle(reflection_components)
            reflection = ''.join(reflection_components[:5])
            
            self.reflection_history.append({
                'reflection': reflection,
                'framework': framework.name,
                'patterns': patterns,
                'timestamp': len(self.experience_log)
            })
            
            return reflection
        return None

    def evaluate_reflection_outcome(self):
        if len(self.reflection_history) < 2:
            return None
        
        last_reflection = self.reflection_history[-1]
        
        if len(self.experience_log) > last_reflection['timestamp']:
            recent_experiences = self.experience_log[last_reflection['timestamp']:]
            total_energy_change = sum(e['energy_change'] for e in recent_experiences)
            
            framework_name = last_reflection['framework']
            for framework in self.reflection_frameworks:
                if framework.name == framework_name:
                    if total_energy_change > 0:
                        framework.success_count += 1
                        framework.weight = min(2.0, framework.weight + 0.1)
                        framework.innovation_score = min(1.0, framework.innovation_score + 0.05)
                    else:
                        framework.weight = max(0.1, framework.weight - 0.05)
            
            return total_energy_change
        return None

    def generate_utterance(self):
        self.concepts['反思'].activate(0.3)
        
        active_concepts = sorted(
            [(name, c) for name, c in self.concepts.items() if c.activation > 0.08],
            key=lambda x: -x[1].activation
        )
        
        if not active_concepts:
            return ""
        
        utterance_parts = []
        used_concepts = set()
        
        for name, concept in active_concepts:
            if concept.type == 'self' and name not in used_concepts:
                if random.random() < concept.activation * 0.9:
                    utterance_parts.append(name)
                    used_concepts.add(name)
                    break
        
        for name, concept in active_concepts:
            if concept.type in ['feeling', 'attribute'] and name not in used_concepts:
                if random.random() < concept.activation * 0.8:
                    utterance_parts.append(name)
                    used_concepts.add(name)
                    if len(utterance_parts) >= 3:
                        break
        
        for name, concept in active_concepts:
            if concept.type == 'action' and name not in used_concepts:
                if random.random() < concept.activation * 0.7:
                    utterance_parts.append(name)
                    used_concepts.add(name)
                    if len(utterance_parts) >= 4:
                        break
        
        utterance = ''.join(utterance_parts)
        
        if utterance:
            if self.inner_state['fear'] > 0.4:
                if random.random() < 0.6:
                    utterance = utterance + '！'
            elif self.inner_state['hunger'] > 0.6:
                if random.random() < 0.4:
                    utterance = utterance + '...'
        
        return utterance if utterance else ""

    def interact_with(self, obj):
        energy_change = obj.energy_value
        self.energy = max(0, min(self.max_energy, self.energy + energy_change))
        
        if energy_change > 0:
            self.inner_state['satisfaction'] = min(1.0, self.inner_state['satisfaction'] + energy_change / 80)
            self.inner_state['hunger'] = max(0, self.inner_state['hunger'] - energy_change / 60)
        else:
            self.inner_state['fear'] = min(1.0, self.inner_state['fear'] + abs(energy_change) / 50)
            self.inner_state['pain'] = min(1.0, self.inner_state['pain'] + abs(energy_change) / 40)
            self.inner_state['hunger'] = max(0, self.inner_state['hunger'] + 0.1)
        
        self.learn_from_experience('吃', obj, energy_change)
        return energy_change

    def choose_object(self):
        if not self.objects_in_world:
            return None
        
        best_obj = None
        best_score = float('-inf')
        
        for obj in self.objects_in_world:
            base_value = obj.energy_value
            
            if obj.name in self.concepts:
                concept = self.concepts[obj.name]
                if hasattr(concept, 'experiences') and concept.experiences:
                    avg_change = sum(e['energy_change'] for e in concept.experiences) / len(concept.experiences)
                    if avg_change < 0:
                        base_value = avg_change * 10
                    else:
                        base_value = base_value * (1 + avg_change / 100)
            
            cautious_factor = 1.0
            if hasattr(self.concepts['谨慎'], 'activation') and self.concepts['谨慎'].activation > 0.3:
                if obj.properties.get('poison', False) or obj.energy_value < 0:
                    cautious_factor = 0.1
            
            final_value = base_value * cautious_factor
            
            if final_value > best_score:
                best_score = final_value
                best_obj = obj
        
        return best_obj


def main():
    print("=" * 70)
    print("     Meta-Framework Agent - Creates Its Own Reflection Frameworks")
    print("=" * 70)
    print("\nKey Innovation:")
    print("  - Evaluates if entire reflection strategies are fundamentally wrong")
    print("  - Creates NEW reflection frameworks when existing ones fail")
    print("  - Evolves its own concept network structure")
    print("  - Invents new concepts and reflection patterns")
    print("=" * 70)
    
    agent = MetaFrameworkAgent()
    agent.energy = 40
    
    initial_objects = [
        WorldObject('apple', '🍎', 25, True, False),
        WorldObject('apple', '🍎', 25, True, False),
        WorldObject('apple', '🍎', 25, True, False),
        WorldObject('badapple', '🍏', -18, False, True),
        WorldObject('crystal', '💎', 45, True, False),
        WorldObject('crystal', '💎', 45, True, False),
        WorldObject('mushroom', '🍄', -30, False, True),
        WorldObject('mushroom', '🍄', -30, False, True),
        WorldObject('goodmushroom', '🍄', 20, True, False),
        WorldObject('berry', '🫐', 15, True, False),
        WorldObject('berry', '🫐', 15, True, False),
        WorldObject('poisonberry', '🫐', -20, False, True),
        WorldObject('meat', '🥩', 55, True, False),
        WorldObject('oldmeat', '🥩', -25, False, True),
        WorldObject('water', '💧', 8, True, False),
        WorldObject('gold', '🪙', 60, True, False),
    ]
    agent.objects_in_world.extend(initial_objects)
    
    print(f"\nInitial Energy: {agent.energy}")
    print(f"Initial Frameworks: {len(agent.reflection_frameworks)}")
    print("\n" + "=" * 70)
    
    step = 0
    
    while agent.energy > 0:
        step += 1
        agent.update_state()
        
        print(f"\n--- Step {step} ---")
        print(f"Energy: {agent.energy:3d} | Hunger: {agent.inner_state['hunger']:.2f} | "
              f"Satisfaction: {agent.inner_state['satisfaction']:.2f} | Fear: {agent.inner_state['fear']:.2f} | "
              f"Creativity: {agent.inner_state['creativity']:.2f}")
        
        utterance = agent.generate_utterance()
        if utterance:
            print(f"Agent says: \"{utterance}\"")
        
        obj = agent.choose_object()
        if obj:
            print(f"Agent chooses: {obj.name}")
            agent.interact_with(obj)
            agent.objects_in_world.remove(obj)
            print(f"Ate {obj.name}, energy change: {obj.energy_value:+d}")
        else:
            print("No objects available...")
        
        if step % 3 == 0 or agent.inner_state['hunger'] > 0.6 or agent.inner_state['fear'] > 0.5:
            reflection = agent.generate_emergent_reflection()
            if reflection:
                print(f"💭 Reflection: \"{reflection}\"")
                agent.evaluate_reflection_outcome()
        
        agent.energy = max(0, agent.energy - 2)
        
        if step % 5 == 0:
            print(f"\nActive Frameworks ({len(agent.reflection_frameworks)}):")
            for framework in agent.reflection_frameworks:
                effectiveness = framework.calculate_effectiveness()
                print(f"  {framework.name}: weight={framework.weight:.2f}, effectiveness={effectiveness:.2f}, innovation={framework.innovation_score:.2f}")
        
        if agent.energy <= 0:
            break
    
    print(f"\n{'=' * 70}")
    print("Simulation Complete!")
    print(f"{'=' * 70}")
    print(f"\nFinal Energy: {agent.energy}")
    print(f"Reflections Generated: {len(agent.reflection_history)}")
    print(f"Frameworks Created: {len(agent.reflection_frameworks)}")
    print(f"Concepts Learned: {len(agent.concepts)}")


if __name__ == "__main__":
    main()
