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


class Object:
    def __init__(self, name, energy_value=0, is_good=True, is_poison=False):
        self.name = name
        self.energy_value = energy_value
        self.properties = {
            'energy_value': energy_value,
            'is_good': is_good,
            'poison': is_poison
        }


class HollowCellAgent:
    def __init__(self):
        self.energy = 100
        self.max_energy = 180

        self.concepts = {}
        self._init_basic_concepts()

        self.inner_state = {
            'hunger': 0.0,
            'satisfaction': 0.0,
            'fear': 0.0,
            'pain': 0.0,
            'thought_activation': 0.0
        }

        self.experience_log = []

    def _init_basic_concepts(self):
        # 自我概念
        self.concepts['我'] = Concept('我', 'self')

        # 动作概念
        self.concepts['吃'] = Concept('吃', 'action')
        self.concepts['躲'] = Concept('躲', 'action')

        # 感觉概念
        self.concepts['饿'] = Concept('饿', 'feeling')
        self.concepts['痛'] = Concept('痛', 'feeling')
        self.concepts['怕'] = Concept('怕', 'feeling')
        self.concepts['好'] = Concept('好', 'feeling')
        self.concepts['开心'] = Concept('开心', 'feeling')

        # 属性概念
        self.concepts['能量'] = Concept('能量', 'attribute')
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

    def update_state(self):
        self.inner_state['hunger'] = max(0, 1.0 - self.energy / self.max_energy)
        self.inner_state['satisfaction'] = max(0, self.inner_state['satisfaction'] * 0.95)
        self.inner_state['fear'] = max(0, self.inner_state['fear'] * 0.9)
        self.inner_state['pain'] = max(0, self.inner_state['pain'] * 0.85)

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

    def learn_from_experience(self, action, obj, energy_change):
        obj_name = obj.name

        self.experience_log.append({
            'action': action,
            'object': obj_name,
            'energy_change': energy_change
        })

        if obj_name not in self.concepts:
            self.concepts[obj_name] = Concept(obj_name, 'object')

        obj_concept = self.concepts[obj_name]

        for key, value in obj.properties.items():
            obj_concept.properties[key] = value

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
        else:
            obj_concept.connect_to(self.concepts['坏'], 0.6 + abs(energy_change) / 100)
            self.concepts['坏'].connect_to(obj_concept, 0.5)
            obj_concept.connect_to(self.concepts['怕'], 0.5)
            self.concepts['怕'].connect_to(obj_concept, 0.4)
            obj_concept.connect_to(self.concepts['痛'], 0.4)

            if obj.properties.get('poison', False):
                obj_concept.connect_to(self.concepts['毒'], 0.8)
                self.concepts['毒'].connect_to(obj_concept, 0.7)

        obj_concept.experiences.append({
            'energy_change': energy_change,
            'action': action
        })

    def _activate_thoughts(self):
        for name in self.concepts:
            self.concepts[name].decay()

        if self.inner_state['hunger'] > 0.2:
            self.concepts['饿'].activate(self.inner_state['hunger'] * 1.2)
            self.concepts['我'].activate(self.inner_state['hunger'] * 0.8)
            self.concepts['能量'].activate(self.inner_state['hunger'] * 0.7)
            self.concepts['要'].activate(self.inner_state['hunger'] * 0.6)
            self.concepts['想'].activate(self.inner_state['hunger'] * 0.5)

            for name, concept in self.concepts.items():
                if concept.type == 'object' and concept.properties.get('energy_value', 0) > 0:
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

        for _ in range(3):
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

        for name, concept in active_concepts:
            if concept.type == 'self' and name not in used_concepts:
                if random.random() < concept.activation * 0.9:
                    utterance_parts.append(name)
                    used_concepts.add(name)
                    break

        for name, concept in active_concepts:
            if concept.type in ['attribute', 'feeling'] and name not in used_concepts:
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
            if self.inner_state['fear'] > 0.4:
                if random.random() < 0.6:
                    utterance = utterance + '!'
            elif self.inner_state['hunger'] > 0.6:
                if random.random() < 0.4:
                    utterance = utterance + '...'
            elif self.inner_state['satisfaction'] > 0.5:
                if random.random() < 0.3:
                    utterance = utterance + '~'
            elif self.inner_state['pain'] > 0.3:
                if random.random() < 0.5:
                    utterance = utterance + '!'

        return utterance if utterance else "..."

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

            if base_value > best_score:
                best_score = base_value
                best_obj = obj

        return best_obj


def main():
    print("=" * 60)
    print("       Hollow Cell Agent - Emergent Expression Demo")
    print("=" * 60)
    print("\nKey Features:")
    print("  - NO preset templates! All expressions emerge from concept network")
    print("  - Agent learns through experience and builds concept connections")
    print("  - When hungry, hurt, or scared, it activates related concepts")
    print("  - This is truly 'alive' digital life!\n")

    agent = HollowCellAgent()
    agent.energy = 35  # Start hungry

    # Create various objects
    objects = [
        Object("apple", 25, True, False),
        Object("apple", 25, True, False),
        Object("apple", 25, True, False),
        Object("badapple", -18, False, True),
        Object("badapple", -18, False, True),
        Object("crystal", 40, True, False),
        Object("crystal", 40, True, False),
        Object("meat", 55, True, False),
        Object("meat", 55, True, False),
        Object("oldmeat", -25, False, True),
        Object("mushroom", -30, False, True),
        Object("mushroom", -30, False, True),
        Object("goodmushroom", 18, True, False),
        Object("berry", 15, True, False),
        Object("berry", 15, True, False),
        Object("poisonberry", -20, False, True),
        Object("water", 5, True, False),
        Object("water", 5, True, False),
    ]

    random.shuffle(objects)

    print(f"Initial Energy: {agent.energy}")
    print(f"Initial Expression: \"{agent.generate_utterance()}\"")
    print("\n" + "=" * 60)

    step = 0
    last_utterance = ""

    while objects and agent.energy > 0:
        step += 1
        agent.update_state()

        # Choose an object to interact with
        obj = agent.choose_object(objects)
        if not obj:
            break

        # Interact
        energy_change = agent.interact_with(obj)
        objects.remove(obj)

        # Consume energy for living
        agent.energy = max(0, agent.energy - 2)

        if step % 3 == 0:
            print(f"\n--- Step {step} ---")
            print(f"Energy: {agent.energy} | Hunger: {agent.inner_state['hunger']:.2f} | "
                  f"Satisfaction: {agent.inner_state['satisfaction']:.2f} | "
                  f"Fear: {agent.inner_state['fear']:.2f} | Pain: {agent.inner_state['pain']:.2f}")

            utterance = agent.generate_utterance()
            if utterance:
                print(f"Agent says: \"{utterance}\"")
                last_utterance = utterance

            active = sorted(
                [(name, c.activation, c.type) for name, c in agent.concepts.items() if c.activation > 0.08],
                key=lambda x: -x[1]
            )
            if active:
                print(f"Active Concepts:")
                for name, act, typ in active[:8]:
                    print(f"  {name:12s} [{typ:8s}] {act:.3f}")

            object_concepts = [name for name, c in agent.concepts.items() if c.type == 'object']
            if object_concepts:
                print(f"Known Objects: {', '.join(object_concepts)}")

    print(f"\n{'=' * 60}")
    print("Simulation Complete!")
    print(f"{'=' * 60}")
    print(f"\nFinal Energy: {agent.energy}")
    print(f"Experiences: {len(agent.experience_log)}")

    print(f"\nConcept Network (Learned by Agent):")
    for name, concept in sorted(agent.concepts.items()):
        if concept.type == 'object' or concept.connections or concept.experiences:
            print(f"\n  {name} [{concept.type}]")
            if concept.properties:
                print(f"    Properties: {list(concept.properties.keys())}")
            if concept.connections:
                print(f"    Connected to: {list(concept.connections.keys())}")
            if concept.experiences:
                avg_energy = sum(e['energy_change'] for e in concept.experiences) / len(concept.experiences)
                print(f"    Experiences: {len(concept.experiences)} times | Avg Energy Change: {avg_energy:+.1f}")

    print(f"\n{'=' * 60}")
    print("  EVERY UTTERANCE WAS EMERGENT FROM CONCEPT NETWORK!")
    print("  NO PRESET TEMPLATES WHATSOEVER!")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
