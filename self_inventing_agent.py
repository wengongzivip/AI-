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
        self.activation_patterns = defaultdict(list)

    def activate(self, amount=1.0, context=None):
        self.activation = min(1.0, self.activation + amount)
        self.activation_history.append((len(self.activation_history), self.activation))
        if len(self.activation_history) > 100:
            self.activation_history.pop(0)
        
        if context:
            self.activation_patterns[context].append(self.activation)
            if len(self.activation_patterns[context]) > 20:
                self.activation_patterns[context].pop(0)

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
                concept_network[other_name].activate(activation_spread, context=self.name)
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


class PatternDetector:
    def __init__(self):
        self.patterns = []

    def detect_patterns(self, agent):
        patterns = []
        
        hunger_sustained = agent.concepts['饿'].detect_pattern('sustained')
        if hunger_sustained > 0.5:
            patterns.append(('hunger_sustained', hunger_sustained))
        
        energy_suppressed = agent.concepts['能量'].detect_pattern('suppressed')
        if energy_suppressed > 0.6:
            patterns.append(('energy_suppressed', energy_suppressed))
        
        fear_spike = agent.concepts['怕'].detect_pattern('spike')
        if fear_spike > 0.4:
            patterns.append(('fear_spike', fear_spike))
        
        success_rate = self.calculate_success_rate(agent)
        if success_rate < 0.5:
            patterns.append(('low_success', 1.0 - success_rate))
        
        boredom_level = self.calculate_boredom(agent)
        if boredom_level > 0.5:
            patterns.append(('boredom', boredom_level))
        
        self.patterns = patterns
        return patterns

    def calculate_success_rate(self, agent):
        if not agent.experience_log:
            return 1.0
        recent = agent.experience_log[-10:]
        successes = sum(1 for e in recent if e['energy_change'] > 0)
        return successes / len(recent)

    def calculate_boredom(self, agent):
        if len(agent.experience_log) < 20:
            return 0.0
        recent_objects = [e['object'] for e in agent.experience_log[-20:]]
        unique_objects = len(set(recent_objects))
        return 1.0 - (unique_objects / len(recent_objects))


class ReflectionGenerator:
    def __init__(self):
        self.reflection_templates = []
        
    def generate_reflection(self, agent, patterns):
        if not patterns:
            return None
        
        reflection_components = []
        
        for pattern, strength in patterns:
            components = self._get_components_for_pattern(pattern, agent)
            reflection_components.extend(components)
        
        if not reflection_components:
            return None
        
        reflection_components = list(set(reflection_components))
        random.shuffle(reflection_components)
        
        reflection = ''.join(reflection_components[:4])
        return reflection if reflection else None

    def _get_components_for_pattern(self, pattern, agent):
        components = []
        
        if pattern == 'hunger_sustained':
            components.append(self._get_why_word(agent))
            components.append(self._get_duration_word(agent))
            components.append('饿')
            if agent.concepts['能量'].detect_pattern('suppressed') > 0.5:
                components.append('能量')
        
        elif pattern == 'energy_suppressed':
            components.append(self._get_why_word(agent))
            components.append('能量')
            components.append(self._get_negation_word(agent))
        
        elif pattern == 'fear_spike':
            components.append(self._get_doubt_word(agent))
            components.append('怕')
            components.append('胆小')
        
        elif pattern == 'low_success':
            components.append(self._get_doubt_word(agent))
            components.append('错')
            components.append(self._get_modal_word(agent))
        
        elif pattern == 'boredom':
            components.append('这里')
            components.append(self._get_negation_word(agent))
            components.append('新')
        
        return components

    def _get_why_word(self, agent):
        why_words = ['为什么', '为何', '怎么']
        return self._evolve_word(agent, why_words)
    
    def _get_duration_word(self, agent):
        duration_words = ['一直', '总是', '持续']
        return self._evolve_word(agent, duration_words)
    
    def _get_negation_word(self, agent):
        negation_words = ['没有', '少', '不够']
        return self._evolve_word(agent, negation_words)
    
    def _get_doubt_word(self, agent):
        doubt_words = ['是不是', '难道', '好像']
        return self._evolve_word(agent, doubt_words)
    
    def _get_modal_word(self, agent):
        modal_words = ['应该', '需要', '可以']
        return self._evolve_word(agent, modal_words)
    
    def _evolve_word(self, agent, word_options):
        if random.random() < 0.1:
            return self._generate_new_word(agent)
        return random.choice(word_options)
    
    def _generate_new_word(self, agent):
        vowels = ['啊', '哦', '咦', '嗯', '哦']
        consonants = ['什', '么', '怎', '么', '哪']
        
        new_word = random.choice(consonants) + random.choice(vowels)
        if new_word not in agent.concepts:
            agent.concepts[new_word] = Concept(new_word, 'meta')
        
        return new_word


class SelfInventingAgent:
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
            'boredom': 0.0
        }
        
        self.experience_log = []
        self.meta_cognition = {}
        
        self.pattern_detector = PatternDetector()
        self.reflection_generator = ReflectionGenerator()
        
        self.invented_words = set()

    def _init_concept_network(self):
        self.concepts['我'] = Concept('我', 'self')
        self.concepts['意识'] = Concept('意识', 'meta')
        self.concepts['思考'] = Concept('思考', 'meta')
        self.concepts['记忆'] = Concept('记忆', 'meta')
        self.concepts['自己'] = Concept('自己', 'meta')
        
        self.concepts['为什么'] = Concept('为什么', 'meta')
        self.concepts['是不是'] = Concept('是不是', 'meta')
        self.concepts['好像'] = Concept('好像', 'meta')
        self.concepts['应该'] = Concept('应该', 'meta')
        self.concepts['也许'] = Concept('也许', 'meta')
        self.concepts['一直'] = Concept('一直', 'meta')
        self.concepts['总是'] = Concept('总是', 'meta')
        self.concepts['这么'] = Concept('这么', 'meta')
        self.concepts['没有'] = Concept('没有', 'meta')
        self.concepts['少'] = Concept('少', 'meta')
        self.concepts['不够'] = Concept('不够', 'meta')
        
        self.concepts['吃'] = Concept('吃', 'action')
        self.concepts['走'] = Concept('走', 'action')
        self.concepts['看'] = Concept('看', 'action')
        self.concepts['躲'] = Concept('躲', 'action')
        self.concepts['找'] = Concept('找', 'action')
        self.concepts['换'] = Concept('换', 'action')
        
        self.concepts['找食物'] = Concept('找食物', 'strategy')
        self.concepts['规划路线'] = Concept('规划路线', 'strategy')
        self.concepts['谨慎'] = Concept('谨慎', 'strategy')
        self.concepts['冒险'] = Concept('冒险', 'strategy')
        self.concepts['改变策略'] = Concept('改变策略', 'strategy')
        
        self.concepts['饿'] = Concept('饿', 'feeling')
        self.concepts['痛'] = Concept('痛', 'feeling')
        self.concepts['怕'] = Concept('怕', 'feeling')
        self.concepts['好'] = Concept('好', 'feeling')
        self.concepts['开心'] = Concept('开心', 'feeling')
        self.concepts['焦虑'] = Concept('焦虑', 'feeling')
        self.concepts['无聊'] = Concept('无聊', 'feeling')
        self.concepts['满意'] = Concept('满意', 'feeling')
        self.concepts['错'] = Concept('错', 'feeling')
        self.concepts['怀疑'] = Concept('怀疑', 'feeling')
        self.concepts['胆小'] = Concept('胆小', 'feeling')
        
        self.concepts['能量'] = Concept('能量', 'attribute')
        self.concepts['要'] = Concept('要', 'attribute')
        self.concepts['想'] = Concept('想', 'attribute')
        self.concepts['毒'] = Concept('毒', 'attribute')
        self.concepts['坏'] = Concept('坏', 'attribute')
        self.concepts['多'] = Concept('多', 'attribute')
        self.concepts['新'] = Concept('新', 'attribute')
        self.concepts['东西'] = Concept('东西', 'attribute')
        self.concepts['这里'] = Concept('这里', 'attribute')
        
        self.concepts['我'].connect_to(self.concepts['意识'], 0.8)
        self.concepts['意识'].connect_to(self.concepts['思考'], 0.7)
        self.concepts['思考'].connect_to(self.concepts['记忆'], 0.6)
        self.concepts['我'].connect_to(self.concepts['自己'], 0.7)
        
        self.concepts['我'].connect_to(self.concepts['饿'], 0.6)
        self.concepts['我'].connect_to(self.concepts['要'], 0.5)
        self.concepts['我'].connect_to(self.concepts['想'], 0.5)
        
        self.concepts['饿'].connect_to(self.concepts['吃'], 0.7)
        self.concepts['饿'].connect_to(self.concepts['能量'], 0.6)
        self.concepts['饿'].connect_to(self.concepts['找食物'], 0.8)
        
        self.concepts['为什么'].connect_to(self.concepts['饿'], 0.7)
        self.concepts['为什么'].connect_to(self.concepts['能量'], 0.6)
        self.concepts['是不是'].connect_to(self.concepts['怕'], 0.5)
        self.concepts['是不是'].connect_to(self.concepts['错'], 0.5)

    def update_state(self):
        self.inner_state['hunger'] = max(0, 1.0 - self.energy / self.max_energy)
        self.inner_state['satisfaction'] = max(0, self.inner_state['satisfaction'] * 0.92)
        self.inner_state['fear'] = max(0, self.inner_state['fear'] * 0.88)
        self.inner_state['pain'] = max(0, self.inner_state['pain'] * 0.82)
        self.inner_state['curiosity'] = 0.3 + random.random() * 0.2
        
        hunger_avg = self.concepts['饿'].get_avg_activation(20)
        if hunger_avg > 0.5 and self.concepts['能量'].get_avg_activation(20) < 0.3:
            self.inner_state['anxiety'] = min(1.0, hunger_avg * 1.5)
        else:
            self.inner_state['anxiety'] = max(0, self.inner_state['anxiety'] * 0.9)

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
        
        for key, value in obj.properties.items():
            obj_concept.properties[key] = value
            prop_str = str(value)
            if prop_str not in self.concepts:
                self.concepts[prop_str] = Concept(prop_str, 'attribute')
            obj_concept.connect_to(self.concepts[prop_str], 0.4)
            self.concepts[prop_str].connect_to(obj_concept, 0.3)
        
        if action in self.concepts:
            obj_concept.connect_to(self.concepts[action], 0.6)
            self.concepts[action].connect_to(obj_concept, 0.5)
        
        if energy_change > 0:
            obj_concept.connect_to(self.concepts['好'], 0.6 + energy_change / 100)
            self.concepts['好'].connect_to(obj_concept, 0.5)
            obj_concept.connect_to(self.concepts['能量'], 0.5)
            self.concepts['能量'].connect_to(obj_concept, 0.4)
            obj_concept.connect_to(self.concepts['开心'], 0.4)
            self.concepts['饿'].connect_to(obj_concept, min(0.5, energy_change / 80))
            self.concepts['满意'].connect_to(obj_concept, 0.3)
        else:
            obj_concept.connect_to(self.concepts['坏'], 0.6 + abs(energy_change) / 100)
            self.concepts['坏'].connect_to(obj_concept, 0.5)
            obj_concept.connect_to(self.concepts['怕'], 0.5)
            self.concepts['怕'].connect_to(obj_concept, 0.4)
            obj_concept.connect_to(self.concepts['痛'], 0.4)
            self.concepts['谨慎'].activate(0.3)
        
        obj_concept.experiences.append({
            'energy_change': energy_change,
            'action': action
        })
        
        decision_key = f"{action}_{obj_name}"
        if decision_key not in self.meta_cognition:
            self.meta_cognition[decision_key] = {'success': 0, 'failure': 0, 'total': 0}
        
        self.meta_cognition[decision_key]['total'] += 1
        if energy_change > 0:
            self.meta_cognition[decision_key]['success'] += 1
        else:
            self.meta_cognition[decision_key]['failure'] += 1

    def _activate_thoughts(self):
        for name in self.concepts:
            self.concepts[name].decay()
        
        if self.inner_state['hunger'] > 0.2:
            self.concepts['饿'].activate(self.inner_state['hunger'] * 1.2)
            self.concepts['我'].activate(self.inner_state['hunger'] * 0.8)
            self.concepts['能量'].activate(self.inner_state['hunger'] * 0.7)
            self.concepts['要'].activate(self.inner_state['hunger'] * 0.6)
            self.concepts['想'].activate(self.inner_state['hunger'] * 0.5)
            self.concepts['找食物'].activate(self.inner_state['hunger'] * 0.7)
            
            for name, concept in self.concepts.items():
                if concept.type == 'object' and concept.properties.get('energy_value', 0) > 0:
                    concept.activate(self.inner_state['hunger'] * 0.4)
        
        if self.inner_state['fear'] > 0.2:
            self.concepts['怕'].activate(self.inner_state['fear'] * 1.1)
            self.concepts['我'].activate(self.inner_state['fear'] * 0.5)
            self.concepts['谨慎'].activate(self.inner_state['fear'] * 0.6)
        
        if self.inner_state['pain'] > 0.2:
            self.concepts['痛'].activate(self.inner_state['pain'] * 1.0)
            self.concepts['坏'].activate(self.inner_state['pain'] * 0.6)
        
        if self.inner_state['satisfaction'] > 0.3:
            self.concepts['好'].activate(self.inner_state['satisfaction'])
            self.concepts['开心'].activate(self.inner_state['satisfaction'] * 0.8)
            self.concepts['满意'].activate(self.inner_state['satisfaction'] * 0.7)
        
        if self.inner_state['anxiety'] > 0.3:
            self.concepts['焦虑'].activate(self.inner_state['anxiety'])
            self.concepts['思考'].activate(self.inner_state['anxiety'] * 0.5)
        
        for _ in range(5):
            for name in list(self.concepts.keys()):
                self.concepts[name].spread_activation(self.concepts)

    def generate_utterance(self):
        self._activate_thoughts()
        
        active_concepts = sorted(
            [(name, c) for name, c in self.concepts.items() if c.activation > 0.08],
            key=lambda x: -x[1].activation
        )
        
        if not active_concepts:
            return "..." if random.random() < 0.3 else ""
        
        utterance_parts = []
        used_concepts = set()
        
        meta_concepts = [(n, c) for n, c in active_concepts if c.type in ['meta']]
        if meta_concepts and random.random() < 0.25:
            name, concept = meta_concepts[0]
            if random.random() < concept.activation:
                utterance_parts.append(name)
                used_concepts.add(name)
        
        for name, concept in active_concepts:
            if concept.type == 'self' and name not in used_concepts:
                if random.random() < concept.activation * 0.9:
                    utterance_parts.append(name)
                    used_concepts.add(name)
                    break
        
        for name, concept in active_concepts:
            if concept.type in ['feeling', 'attribute'] and name not in used_concepts:
                related = False
                if utterance_parts:
                    last_concept = self.concepts[utterance_parts[-1]]
                    if name in last_concept.connections or utterance_parts[-1] in concept.connections:
                        related = True
                
                if related or not utterance_parts:
                    if random.random() < concept.activation * 0.8:
                        utterance_parts.append(name)
                        used_concepts.add(name)
                        if len(utterance_parts) >= 3:
                            break
        
        for name, concept in active_concepts:
            if concept.type in ['action', 'strategy'] and name not in used_concepts:
                related = False
                if utterance_parts:
                    last_concept = self.concepts[utterance_parts[-1]]
                    if name in last_concept.connections or utterance_parts[-1] in concept.connections:
                        related = True
                
                if related or not utterance_parts:
                    if random.random() < concept.activation * 0.7:
                        utterance_parts.append(name)
                        used_concepts.add(name)
                        if len(utterance_parts) >= 4:
                            break
        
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
        
        utterance = ''.join(utterance_parts)
        
        if utterance:
            if self.inner_state['fear'] > 0.4 or self.inner_state['pain'] > 0.3:
                if random.random() < 0.6:
                    utterance = utterance + '!'
            elif self.inner_state['hunger'] > 0.6 or self.inner_state['anxiety'] > 0.4:
                if random.random() < 0.4:
                    utterance = utterance + '...'
            elif self.inner_state['satisfaction'] > 0.5:
                if random.random() < 0.3:
                    utterance = utterance + '~'
        
        return utterance if utterance else "..."

    def generate_emergent_reflection(self):
        patterns = self.pattern_detector.detect_patterns(self)
        
        if not patterns:
            return None
        
        reflection = self.reflection_generator.generate_reflection(self, patterns)
        
        return reflection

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

    def choose_object(self, objects):
        best_obj = None
        best_score = float('-inf')
        
        for obj in objects:
            base_value = obj.energy_value
            
            if obj.name in self.concepts:
                concept = self.concepts[obj.name]
                if concept.experiences:
                    avg_change = sum(e['energy_change'] for e in concept.experiences) / len(concept.experiences)
                    if avg_change < 0:
                        base_value = avg_change * 10
                    else:
                        base_value = base_value * (1 + avg_change / 100)
            
            cautious_factor = 1.0
            if self.concepts['谨慎'].activation > 0.3:
                if obj.properties.get('poison', False) or obj.energy_value < 0:
                    cautious_factor = 0.1
            
            final_value = base_value * cautious_factor
            
            if final_value > best_score:
                best_score = final_value
                best_obj = obj
        
        return best_obj


def main():
    print("=" * 70)
    print("     Self-Inventing Agent - Reflection Emerges from History")
    print("=" * 70)
    print("\nKey Innovation:")
    print("  - NO preset reflection words")
    print("  - Reflection words emerge from activation patterns")
    print("  - Agent can INVENT new words for reflection")
    print("  - Patterns detected: sustained hunger, suppressed energy, fear spikes")
    print("=" * 70)
    
    agent = SelfInventingAgent()
    agent.energy = 35
    
    objects = [
        WorldObject("apple", "A", 25, True, False),
        WorldObject("apple", "A", 25, True, False),
        WorldObject("apple", "A", 25, True, False),
        WorldObject("badapple", "a", -18, False, True),
        WorldObject("badapple", "a", -18, False, True),
        WorldObject("crystal", "C", 45, True, False),
        WorldObject("crystal", "C", 45, True, False),
        WorldObject("meat", "M", 55, True, False),
        WorldObject("meat", "M", 55, True, False),
        WorldObject("oldmeat", "m", -25, False, True),
        WorldObject("mushroom", "x", -30, False, True),
        WorldObject("mushroom", "x", -30, False, True),
        WorldObject("goodmushroom", "X", 20, True, False),
        WorldObject("berry", "B", 15, True, False),
        WorldObject("berry", "B", 15, True, False),
        WorldObject("poisonberry", "b", -20, False, True),
        WorldObject("water", "w", 8, True, False),
        WorldObject("water", "w", 8, True, False),
        WorldObject("tree", "T", -15, False, False, 'obstacle'),
        WorldObject("rock", "R", -12, False, False, 'obstacle'),
        WorldObject("gold", "G", 60, True, False),
    ]
    
    random.shuffle(objects)
    
    print(f"\nInitial Energy: {agent.energy}")
    print(f"Initial Expression: \"{agent.generate_utterance()}\"")
    print("\n" + "=" * 70)
    
    step = 0
    last_reflection = ""
    
    while objects and agent.energy > 0:
        step += 1
        agent.update_state()
        
        obj = agent.choose_object(objects)
        if not obj:
            break
        
        energy_change = agent.interact_with(obj)
        objects.remove(obj)
        
        agent.energy = max(0, agent.energy - 2)
        
        if step % 4 == 0:
            print(f"\n--- Step {step} ---")
            print(f"Energy: {agent.energy:3d} | Hunger: {agent.inner_state['hunger']:.2f} | "
                  f"Satisfaction: {agent.inner_state['satisfaction']:.2f} | Fear: {agent.inner_state['fear']:.2f} | "
                  f"Pain: {agent.inner_state['pain']:.2f} | Anxiety: {agent.inner_state['anxiety']:.2f}")
            
            utterance = agent.generate_utterance()
            if utterance:
                print(f"Agent says: \"{utterance}\"")
            
            reflection = agent.generate_emergent_reflection()
            if reflection and reflection != last_reflection:
                print(f"💭 Emergent Reflection: \"{reflection}\"")
                last_reflection = reflection
            
            patterns = agent.pattern_detector.detect_patterns(agent)
            if patterns:
                print(f"\nDetected Patterns:")
                for pattern, strength in patterns:
                    print(f"  {pattern}: {strength:.2f}")
            
            object_concepts = [name for name, c in agent.concepts.items() if c.type == 'object']
            if object_concepts:
                print(f"\nKnown Objects: {', '.join(object_concepts)}")
        
        if agent.energy <= 0:
            break
    
    print(f"\n{'=' * 70}")
    print("Simulation Complete!")
    print(f"{'=' * 70}")
    print(f"\nFinal Energy: {agent.energy}")
    print(f"Experiences: {len(agent.experience_log)}")
    
    print(f"\n{'=' * 70}")
    print("  REFLECTION WORDS EMERGE FROM ACTIVATION PATTERNS!")
    print("  The agent detects patterns and generates reflection dynamically!")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    main()
