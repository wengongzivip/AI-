#!/usr/bin/env python3
import random
import math


class Concept:
    def __init__(self, name, concept_type='object'):
        self.name = name
        self.activation = 0.0
        self.connections = {}
        self.properties = {}
        self.type = concept_type
        self.experiences = []
        self.activation_history = []

    def activate(self, amount=1.0):
        self.activation = min(1.0, self.activation + amount)
        self.activation_history.append(self.activation)
        if len(self.activation_history) > 50:
            self.activation_history.pop(0)

    def decay(self):
        self.activation = max(0.0, self.activation * 0.9)

    def connect_to(self, other, weight=0.5):
        self.connections[other.name] = weight

    def spread_activation(self, concept_network, depth=0):
        if depth > 3:
            return
        for other_name, weight in self.connections.items():
            if other_name in concept_network:
                activation_spread = self.activation * weight * (0.4 - depth * 0.1)
                concept_network[other_name].activate(activation_spread)
                concept_network[other_name].spread_activation(concept_network, depth + 1)

    def get_avg_activation(self, window=10):
        if not self.activation_history:
            return 0.0
        recent = self.activation_history[-window:]
        return sum(recent) / len(recent)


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


class PositionMemory:
    def __init__(self):
        self.locations = {}

    def record(self, x, y, obj_name, energy_change):
        key = (x, y)
        if key not in self.locations:
            self.locations[key] = {'objects': [], 'total_energy': 0, 'visits': 0}
        self.locations[key]['objects'].append(obj_name)
        self.locations[key]['total_energy'] += energy_change
        self.locations[key]['visits'] += 1

    def get_best_locations(self, n=3):
        locations = [(k, v['total_energy'] / max(v['visits'], 1)) for k, v in self.locations.items()]
        return sorted(locations, key=lambda x: -x[1])[:n]


class ReflectiveAgent:
    def __init__(self):
        self.energy = 100
        self.max_energy = 200
        self.x = 0
        self.y = 0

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
            'thought_activation': 0.0
        }

        self.position_memory = PositionMemory()
        self.experience_log = []
        self.decision_history = []
        self.meta_cognition = {}

    def _init_concept_network(self):
        # 自我概念
        self.concepts['我'] = Concept('我', 'self')
        self.concepts['意识'] = Concept('意识', 'meta')
        self.concepts['思考'] = Concept('思考', 'meta')
        self.concepts['记忆'] = Concept('记忆', 'meta')

        # 动作概念
        self.concepts['吃'] = Concept('吃', 'action')
        self.concepts['走'] = Concept('走', 'action')
        self.concepts['看'] = Concept('看', 'action')
        self.concepts['躲'] = Concept('躲', 'action')
        self.concepts['找'] = Concept('找', 'action')

        # 策略概念
        self.concepts['找食物'] = Concept('找食物', 'strategy')
        self.concepts['规划路线'] = Concept('规划路线', 'strategy')
        self.concepts['谨慎'] = Concept('谨慎', 'strategy')
        self.concepts['冒险'] = Concept('冒险', 'strategy')
        self.concepts['记忆位置'] = Concept('记忆位置', 'strategy')

        # 感觉概念
        self.concepts['饿'] = Concept('饿', 'feeling')
        self.concepts['痛'] = Concept('痛', 'feeling')
        self.concepts['怕'] = Concept('怕', 'feeling')
        self.concepts['好'] = Concept('好', 'feeling')
        self.concepts['开心'] = Concept('开心', 'feeling')
        self.concepts['焦虑'] = Concept('焦虑', 'feeling')
        self.concepts['无聊'] = Concept('无聊', 'feeling')
        self.concepts['满意'] = Concept('满意', 'feeling')

        # 属性概念
        self.concepts['能量'] = Concept('能量', 'attribute')
        self.concepts['要'] = Concept('要', 'attribute')
        self.concepts['想'] = Concept('想', 'attribute')
        self.concepts['毒'] = Concept('毒', 'attribute')
        self.concepts['坏'] = Concept('坏', 'attribute')
        self.concepts['多'] = Concept('多', 'attribute')
        self.concepts['少'] = Concept('少', 'attribute')

        # 基础连接
        self.concepts['我'].connect_to(self.concepts['意识'], 0.8)
        self.concepts['意识'].connect_to(self.concepts['思考'], 0.7)
        self.concepts['思考'].connect_to(self.concepts['记忆'], 0.6)
        
        self.concepts['我'].connect_to(self.concepts['饿'], 0.6)
        self.concepts['我'].connect_to(self.concepts['要'], 0.5)
        self.concepts['我'].connect_to(self.concepts['想'], 0.5)
        
        self.concepts['饿'].connect_to(self.concepts['吃'], 0.7)
        self.concepts['饿'].connect_to(self.concepts['能量'], 0.6)
        self.concepts['饿'].connect_to(self.concepts['找食物'], 0.8)
        
        self.concepts['吃'].connect_to(self.concepts['能量'], 0.5)
        self.concepts['找食物'].connect_to(self.concepts['走'], 0.6)
        self.concepts['找食物'].connect_to(self.concepts['规划路线'], 0.5)
        self.concepts['找食物'].connect_to(self.concepts['记忆位置'], 0.5)
        
        self.concepts['怕'].connect_to(self.concepts['躲'], 0.6)
        self.concepts['怕'].connect_to(self.concepts['谨慎'], 0.7)
        self.concepts['毒'].connect_to(self.concepts['怕'], 0.7)
        self.concepts['毒'].connect_to(self.concepts['坏'], 0.8)
        self.concepts['坏'].connect_to(self.concepts['怕'], 0.5)
        
        self.concepts['好'].connect_to(self.concepts['开心'], 0.7)
        self.concepts['好'].connect_to(self.concepts['满意'], 0.6)

    def update_state(self):
        self.inner_state['hunger'] = max(0, 1.0 - self.energy / self.max_energy)
        self.inner_state['satisfaction'] = max(0, self.inner_state['satisfaction'] * 0.92)
        self.inner_state['fear'] = max(0, self.inner_state['fear'] * 0.88)
        self.inner_state['pain'] = max(0, self.inner_state['pain'] * 0.82)
        self.inner_state['curiosity'] = 0.3 + random.random() * 0.2
        
        self._update_meta_state()

    def _update_meta_state(self):
        hunger_avg = self.concepts['饿'].get_avg_activation(20)
        fear_avg = self.concepts['怕'].get_avg_activation(20)
        pain_avg = self.concepts['痛'].get_avg_activation(20)
        
        if hunger_avg > 0.5 and self.concepts['能量'].get_avg_activation(20) < 0.3:
            self.inner_state['anxiety'] = min(1.0, hunger_avg * 1.5)
        else:
            self.inner_state['anxiety'] = max(0, self.inner_state['anxiety'] * 0.9)
        
        satisfaction_avg = self.concepts['满意'].get_avg_activation(30)
        if satisfaction_avg < 0.1 and self.inner_state['hunger'] < 0.3:
            self.inner_state['boredom'] = min(1.0, self.inner_state['boredom'] + 0.05)
        else:
            self.inner_state['boredom'] = max(0, self.inner_state['boredom'] * 0.95)

    def learn_from_experience(self, action, obj, energy_change):
        obj_name = obj.name

        self.experience_log.append({
            'action': action,
            'object': obj_name,
            'energy_change': energy_change,
            'position': (self.x, self.y),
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
            
            self.position_memory.record(self.x, self.y, obj_name, energy_change)
        else:
            obj_concept.connect_to(self.concepts['坏'], 0.6 + abs(energy_change) / 100)
            self.concepts['坏'].connect_to(obj_concept, 0.5)
            obj_concept.connect_to(self.concepts['怕'], 0.5)
            self.concepts['怕'].connect_to(obj_concept, 0.4)
            obj_concept.connect_to(self.concepts['痛'], 0.4)
            
            self.position_memory.record(self.x, self.y, obj_name, energy_change)
            self.concepts['谨慎'].activate(0.3)

        obj_concept.experiences.append({
            'energy_change': energy_change,
            'action': action
        })

        self._learn_from_decision(action, obj_name, energy_change)

    def _learn_from_decision(self, action, obj_name, energy_change):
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
            self.concepts['记忆位置'].activate(self.inner_state['anxiety'] * 0.4)

        if self.inner_state['boredom'] > 0.4:
            self.concepts['无聊'].activate(self.inner_state['boredom'])
            self.concepts['找食物'].activate(self.inner_state['boredom'] * 0.3)

        for _ in range(4):
            for name in list(self.concepts.keys()):
                self.concepts[name].spread_activation(self.concepts)

        self.inner_state['thought_activation'] = sum(c.activation for c in self.concepts.values())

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

        meta_concepts = [c for c in active_concepts if c[1].type in ['meta', 'strategy']]
        if meta_concepts and random.random() < 0.3:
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

        if len(utterance_parts) < 2:
            for name, concept in active_concepts:
                if name not in used_concepts and random.random() < concept.activation * 0.6:
                    utterance_parts.append(name)
                    used_concepts.add(name)
                    if len(utterance_parts) >= 3:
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
            elif self.inner_state['boredom'] > 0.5:
                if random.random() < 0.3:
                    utterance = utterance + '?'

        return utterance if utterance else "..."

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

    def reflect_on_self(self):
        reflections = []
        
        hunger_avg = self.concepts['饿'].get_avg_activation(30)
        if hunger_avg > 0.6:
            reflections.append("为什么我一直这么饿？")
        
        fear_avg = self.concepts['怕'].get_avg_activation(30)
        if fear_avg > 0.5:
            reflections.append("我是不是太胆小了？")
        
        recent_failures = sum(1 for e in self.experience_log[-10:] if e['energy_change'] < 0)
        if recent_failures > 3:
            reflections.append("我的选择好像总是错的...")
        
        if self.inner_state['boredom'] > 0.6:
            reflections.append("这里没什么新东西了")
        
        if reflections:
            return random.choice(reflections)
        return None


def main():
    print("=" * 70)
    print("     Reflective Agent - Self-Aware Digital Life")
    print("=" * 70)
    print("\nCore Features:")
    print("  1. Incremental Learning: Continues learning new objects")
    print("  2. Spread Activation: Concepts activate related concepts (strategies, emotions)")
    print("  3. Recursive Nesting: Meta-cognition, self-monitoring, self-correction")
    print("  4. Behavioral Learning: Learns from decision outcomes")
    print("\nThe agent can now ask: 'Why am I always hungry?'")
    print("=" * 70)

    agent = ReflectiveAgent()
    agent.energy = 40

    objects = [
        WorldObject("apple", "🍎", 25, True, False),
        WorldObject("apple", "🍎", 25, True, False),
        WorldObject("apple", "🍎", 25, True, False),
        WorldObject("badapple", "🍏", -18, False, True),
        WorldObject("badapple", "🍏", -18, False, True),
        WorldObject("crystal", "💎", 45, True, False),
        WorldObject("crystal", "💎", 45, True, False),
        WorldObject("meat", "🥩", 55, True, False),
        WorldObject("meat", "🥩", 55, True, False),
        WorldObject("oldmeat", "🦴", -25, False, True),
        WorldObject("mushroom", "🍄", -30, False, True),
        WorldObject("mushroom", "🍄", -30, False, True),
        WorldObject("goodmushroom", "🍄", 20, True, False),
        WorldObject("berry", "🫐", 15, True, False),
        WorldObject("berry", "🫐", 15, True, False),
        WorldObject("poisonberry", "🍇", -20, False, True),
        WorldObject("water", "💧", 8, True, False),
        WorldObject("water", "💧", 8, True, False),
        WorldObject("tree", "🌳", -15, False, False, 'obstacle'),
        WorldObject("rock", "🪨", -12, False, False, 'obstacle'),
        WorldObject("gold", "🪙", 60, True, False),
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
                  f"Pain: {agent.inner_state['pain']:.2f} | Anxiety: {agent.inner_state['anxiety']:.2f} | "
                  f"Boredom: {agent.inner_state['boredom']:.2f}")

            utterance = agent.generate_utterance()
            if utterance:
                print(f"Agent says: \"{utterance}\"")

            reflection = agent.reflect_on_self()
            if reflection and reflection != last_reflection:
                print(f"💭 Reflection: \"{reflection}\"")
                last_reflection = reflection

            active = sorted(
                [(name, c.activation, c.type) for name, c in agent.concepts.items() if c.activation > 0.1],
                key=lambda x: -x[1]
            )
            if active:
                print(f"\nActive Concepts (top 10):")
                for name, act, typ in active[:10]:
                    print(f"  {name:12s} [{typ:10s}] {act:.3f}")

            object_concepts = [name for name, c in agent.concepts.items() if c.type == 'object']
            if object_concepts:
                print(f"\nKnown Objects: {', '.join(object_concepts)}")

            if agent.meta_cognition:
                print("\nDecision History (success rate):")
                for key, stats in agent.meta_cognition.items():
                    rate = stats['success'] / max(stats['total'], 1) * 100
                    print(f"  {key:20s} Success: {rate:.0f}% ({stats['success']}/{stats['total']})")

    print(f"\n{'=' * 70}")
    print("Simulation Complete!")
    print(f"{'=' * 70}")
    print(f"\nFinal Energy: {agent.energy}")
    print(f"Experiences: {len(agent.experience_log)}")

    print(f"\nMeta-Cognition (Learned about own decisions):")
    for key, stats in agent.meta_cognition.items():
        rate = stats['success'] / max(stats['total'], 1) * 100
        print(f"  {key}: Success rate = {rate:.0f}% ({stats['success']}/{stats['total']})")

    print(f"\n{'=' * 70}")
    print("  THE AGENT CAN NOW REFLECT ON ITS OWN THOUGHTS!")
    print("  It asks 'Why am I always hungry?'")
    print("  This is the emergence of self-awareness!")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    main()
