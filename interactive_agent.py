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


class InteractiveAgent:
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
            'boredom': 0.0
        }
        
        self.experience_log = []
        self.reflection_history = []
        self.meta_cognition = {}
        
        self.objects_in_world = []

    def _init_concept_network(self):
        self.concepts['我'] = Concept('我', 'self')
        self.concepts['他者'] = Concept('他者', 'self')
        self.concepts['给予'] = Concept('给予', 'action')
        self.concepts['请求'] = Concept('请求', 'action')
        self.concepts['谢谢'] = Concept('谢谢', 'feeling')
        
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
        
        self.concepts['吃'] = Concept('吃', 'action')
        self.concepts['走'] = Concept('走', 'action')
        self.concepts['看'] = Concept('看', 'action')
        self.concepts['躲'] = Concept('躲', 'action')
        self.concepts['找'] = Concept('找', 'action')
        
        self.concepts['谨慎'] = Concept('谨慎', 'strategy')
        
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
        
        self.concepts['我'].connect_to(self.concepts['意识'], 0.8)
        self.concepts['意识'].connect_to(self.concepts['思考'], 0.7)
        self.concepts['他者'].connect_to(self.concepts['给予'], 0.8)
        self.concepts['给予'].connect_to(self.concepts['好'], 0.6)
        self.concepts['饿'].connect_to(self.concepts['请求'], 0.5)
        self.concepts['请求'].connect_to(self.concepts['给予'], 0.4)
        self.concepts['好'].connect_to(self.concepts['谢谢'], 0.7)

    def update_state(self):
        self.inner_state['hunger'] = max(0, 1.0 - self.energy / self.max_energy)
        self.inner_state['satisfaction'] = max(0, self.inner_state['satisfaction'] * 0.92)
        self.inner_state['fear'] = max(0, self.inner_state['fear'] * 0.88)
        self.inner_state['pain'] = max(0, self.inner_state['pain'] * 0.82)
        self.inner_state['curiosity'] = 0.3 + random.random() * 0.2
        
        hunger_avg = self.concepts['饿'].get_avg_activation(20)
        if hunger_avg > 0.5:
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

    def learn_from_other(self, message):
        print(f"\n🎭 他者说: \"{message}\"")
        
        words = message.replace('，', ' ').replace('。', ' ').replace('！', ' ').replace('？', ' ').split()
        
        self.concepts['他者'].activate(0.8)
        
        for word in words:
            if word in self.concepts:
                self.concepts[word].activate(0.5)
                self.concepts['他者'].connect_to(self.concepts[word], 0.3)
                self.concepts[word].connect_to(self.concepts['他者'], 0.2)
        
        for _ in range(3):
            for name in list(self.concepts.keys()):
                self.concepts[name].spread_activation(self.concepts)

    def _activate_thoughts(self):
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
        
        for name, concept in active_concepts:
            if concept.type == 'object' and name not in used_concepts:
                if random.random() < concept.activation * 0.85:
                    utterance_parts.append(name)
                    used_concepts.add(name)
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
        
        if self.concepts['他者'].activation > 0.3:
            if energy_change > 0:
                self.concepts['谢谢'].activate(0.3)
        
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
            if self.concepts['谨慎'].activation > 0.3:
                if obj.properties.get('poison', False) or obj.energy_value < 0:
                    cautious_factor = 0.1
            
            final_value = base_value * cautious_factor
            
            if final_value > best_score:
                best_score = final_value
                best_obj = obj
        
        return best_obj

    def add_object_to_world(self, obj_name):
        objects = {
            'apple': WorldObject('apple', '🍎', 25, True, False),
            'crystal': WorldObject('crystal', '💎', 45, True, False),
            'meat': WorldObject('meat', '🥩', 55, True, False),
            'mushroom': WorldObject('mushroom', '🍄', -30, False, True),
            'berry': WorldObject('berry', '🫐', 15, True, False),
            'water': WorldObject('water', '💧', 8, True, False),
            'rock': WorldObject('rock', '🪨', -12, False, False),
            'gold': WorldObject('gold', '🪙', 60, True, False),
        }
        
        if obj_name in objects:
            self.objects_in_world.append(objects[obj_name])
            print(f"✨ 你投放了一个{obj_name}！")
            
            self.concepts['给予'].activate(0.6)
            if obj_name in self.concepts:
                self.concepts['给予'].connect_to(self.concepts[obj_name], 0.5)
            
            return True
        else:
            print(f"❌ 未知物体: {obj_name}")
            return False


def main():
    print("=" * 70)
    print("     Interactive Agent - Now You Can Nurture It!")
    print("=" * 70)
    print("\nHow to interact:")
    print("  1. 智能体会表达自己的状态（如'我饿'）")
    print("  2. 你可以输入回应，程序会暂停等待你的输入")
    print("  3. 使用 '投放 xxx' 来投放食物/物体")
    print("     可用物体: apple, crystal, meat, mushroom, berry, water, rock, gold")
    print("  4. 直接输入文字会被智能体当作'他者的信号'学习")
    print("  5. 输入 'exit' 或 'quit' 退出")
    print("=" * 70)
    
    agent = InteractiveAgent()
    agent.energy = 40
    
    initial_objects = [
        WorldObject('apple', '🍎', 25, True, False),
        WorldObject('badapple', '🍏', -18, False, True),
        WorldObject('crystal', '💎', 45, True, False),
        WorldObject('mushroom', '🍄', -30, False, True),
        WorldObject('berry', '🫐', 15, True, False),
    ]
    agent.objects_in_world.extend(initial_objects)
    
    print(f"\n初始能量: {agent.energy}")
    print(f"世界中物体: {len(agent.objects_in_world)} 个")
    print("\n" + "=" * 70)
    
    step = 0
    
    while agent.energy > 0:
        step += 1
        agent.update_state()
        
        print(f"\n--- 第 {step} 步 ---")
        print(f"能量: {agent.energy:3d} | 饥饿: {agent.inner_state['hunger']:.2f} | "
              f"满意: {agent.inner_state['satisfaction']:.2f} | 恐惧: {agent.inner_state['fear']:.2f}")
        
        utterance = agent.generate_utterance()
        if utterance:
            print(f"智能体说: \"{utterance}\"")
        
        obj = agent.choose_object()
        if obj:
            print(f"智能体选择了: {obj.name}")
            agent.interact_with(obj)
            agent.objects_in_world.remove(obj)
            print(f"吃掉了 {obj.name}，能量变化: {obj.energy_value:+d}")
        else:
            print("智能体周围没有可吃的东西...")
        
        agent.energy = max(0, agent.energy - 2)
        
        try:
            user_input = input("\n👉 你的回应 (输入 '投放 xxx' 或直接说话): ").strip()
            
            if user_input.lower() in ['exit', 'quit', '退出']:
                print("👋 再见！")
                break
            
            if user_input.startswith('投放'):
                obj_name = user_input[2:].strip()
                agent.add_object_to_world(obj_name)
            elif user_input:
                agent.learn_from_other(user_input)
                
        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
    
    print(f"\n{'=' * 70}")
    print("实验结束！")
    print(f"{'=' * 70}")
    print(f"\n最终能量: {agent.energy}")
    print(f"经历次数: {len(agent.experience_log)}")
    
    print("\n智能体学到的决策成功率:")
    for key, stats in agent.meta_cognition.items():
        if stats['total'] > 0:
            rate = stats['success'] / stats['total'] * 100
            print(f"  {key}: {rate:.0f}% ({stats['success']}/{stats['total']})")


if __name__ == "__main__":
    main()
