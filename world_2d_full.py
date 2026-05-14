#!/usr/bin/env python3
import random
import math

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
    FIRE = None
    WATER = None
    EARTH = None
    AIR = None
    LIGHT = None
    HEAT = None
    COLD = None
    POWER = None
    
    @staticmethod
    def random():
        return random.choice([
            CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK,
            CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE,
            CodeUnit.FIRE, CodeUnit.WATER, CodeUnit.EARTH, CodeUnit.AIR,
            CodeUnit.LIGHT, CodeUnit.HEAT, CodeUnit.COLD, CodeUnit.POWER
        ])
    
    @staticmethod
    def hollow_random():
        return random.choice([CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
    
    def complement(self):
        complements = {
            CodeUnit.FIRE: CodeUnit.WATER,
            CodeUnit.WATER: CodeUnit.FIRE,
            CodeUnit.EARTH: CodeUnit.AIR,
            CodeUnit.AIR: CodeUnit.EARTH,
            CodeUnit.LIGHT: CodeUnit.DARK,
            CodeUnit.DARK: CodeUnit.LIGHT,
            CodeUnit.HEAT: CodeUnit.COLD,
            CodeUnit.COLD: CodeUnit.HEAT
        }
        return complements.get(self, self)
    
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

CodeUnit.NULL = CodeUnit('N')
CodeUnit.VOID = CodeUnit('V')
CodeUnit.HOLLOW = CodeUnit('H')
CodeUnit.DARK = CodeUnit('D')
CodeUnit.LUST = CodeUnit('L')
CodeUnit.WANT = CodeUnit('W')
CodeUnit.NEED = CodeUnit('N')
CodeUnit.DESIRE = CodeUnit('De')
CodeUnit.FIRE = CodeUnit('F')
CodeUnit.WATER = CodeUnit('Wa')
CodeUnit.EARTH = CodeUnit('E')
CodeUnit.AIR = CodeUnit('Ai')
CodeUnit.LIGHT = CodeUnit('Li')
CodeUnit.HEAT = CodeUnit('He')
CodeUnit.COLD = CodeUnit('C')
CodeUnit.POWER = CodeUnit('P')

class Code:
    def __init__(self, sequence=None):
        self.id = f"code_{random.randint(1000, 9999)}_{time.time()}"
        self.sequence = sequence if sequence else [CodeUnit.random() for _ in range(30)]
        self.position = (0, 0, 0)
        self.velocity = (0, 0, 0)
        self.energy = 0.0
        self.desire = 0.0
        self.max_desire_reached = 0.0
        self.stability = 0.0
        self.gravitational_mass = 0.0
        self.vacuum_pressure = 0.0
        self.absorption_strength = 0.0
        self.devour_count = 0
        self.birth_time = 0.0
        
        self.compute_all_properties()
    
    @staticmethod
    def evolutionary_random(length=30, mode="hollow", seed_count=3, mutation_rate=0.25):
        sequence = [CodeUnit.random() for _ in range(length)]
        
        if mode == "hollow":
            primary_desire_units = [CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE]
            hollow_desire_units = [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK]
            
            for _ in range(min(4, length // 8)):
                idx = random.randint(0, length-1)
                sequence[idx] = random.choice(primary_desire_units)
        
        for i in range(length):
            if random.random() < mutation_rate:
                sequence[i] = CodeUnit.random()
        
        return Code(sequence)
    
    def compute_all_properties(self):
        self.compute_stability()
        self.compute_gravity_mass()
        self.compute_vacuum_pressure()
        self.compute_darkness()
        self.compute_absorption()
        self.compute_desire()
    
    def compute_stability(self):
        hollow_count = sum(1 for c in self.sequence if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
        self.stability = 1.0 - (hollow_count / len(self.sequence)) * 0.5
    
    def compute_gravity_mass(self):
        mass = len(self.sequence) * 2
        for c in self.sequence:
            if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK]:
                mass += 3
        self.gravitational_mass = mass
    
    def compute_vacuum_pressure(self):
        hollow_count = sum(1 for c in self.sequence if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
        self.vacuum_pressure = hollow_count * 2.0 + self.desire * 5.0
    
    def compute_darkness(self):
        darkness = sum(c.darkness_coefficient() for c in self.sequence)
        self.energy += darkness * 0.1
    
    def compute_absorption(self):
        hollow_count = sum(1 for c in self.sequence if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
        self.absorption_strength = 0.5 + hollow_count / len(self.sequence) * 0.5
    
    def compute_desire(self):
        desire_chars = [c for c in self.sequence if c in [CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE]]
        self.desire = len(desire_chars) / len(self.sequence) + random.random() * 0.1
    
    def compute_vacuum_pressure_value(self):
        return self.vacuum_pressure

class World2D:
    def __init__(self, width=50, height=30):
        self.width = width
        self.height = height
        self.grid = [[None for _ in range(width)] for _ in range(height)]
        self.objects = []
        self.agents = []
    
    def add_object(self, obj, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            obj.x = x
            obj.y = y
            self.grid[y][x] = obj
            self.objects.append(obj)
    
    def add_agent(self, agent, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            agent.x = x
            agent.y = y
            self.grid[y][x] = agent
            self.agents.append(agent)
    
    def move_object(self, obj, new_x, new_y):
        if 0 <= new_x < self.width and 0 <= new_y < self.height:
            old_x, old_y = obj.x, obj.y
            self.grid[old_y][old_x] = None
            obj.x, obj.y = new_x, new_y
            self.grid[new_y][new_x] = obj
    
    def get_nearby_objects(self, x, y, radius=5):
        nearby = []
        for dy in range(-radius, radius+1):
            for dx in range(-radius, radius+1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    obj = self.grid[ny][nx]
                    if obj and obj not in self.agents:
                        nearby.append((obj, dx, dy))
        return nearby
    
    def update(self):
        for agent in self.agents:
            agent.update_cellular_rules()
            agent.sense(self)
            agent.decide()
            agent.act(self)

class EnergySource:
    def __init__(self, name, energy_value=10):
        self.name = name
        self.energy_value = energy_value
        self.x = 0
        self.y = 0
        self.consumed = False
    
    def get_char(self):
        if self.name == 'apple':
            return '🍎'
        elif self.name == 'bad_apple':
            return '🍏'
        elif self.name == 'crystal':
            return '💎'
        else:
            return '✨'

class Obstacle:
    def __init__(self, name='rock'):
        self.name = name
        self.x = 0
        self.y = 0
    
    def get_char(self):
        return '🪨'

class HollowCellAgent:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.energy = 100
        self.max_energy = 200
        
        self.gravitational_constant = 100.0
        self.vacuum_pressure_coefficient = 50.0
        self.absorption_radius = 10.0
        self.desire_condensation = 1.0
        self.darkness_absorption = 0.8
        self.void_conversion = 0.5
        self.entropy_reduction = 1.0
        
        self._codes = {}
        self._devoured_codes = set()
        self._void_energy = 0.0
        self._darkness_energy = 0.0
        self._desire_energy = 0.0
        self._entropy = 0.0
        
        self._singularity = None
        self._singularity_power = 0.0
        
        for _ in range(50):
            code = Code.evolutionary_random(length=20, mode="hollow", mutation_rate=0.3)
            code.position = (random.uniform(-10, 10), random.uniform(-10, 10), 0)
            self._codes[code.id] = code
        
        self.sensory_memory = []
        self.action_history = []
        
        self.desire = {
            'eat': 0.0,
            'explore': 0.5,
            'avoid': 0.0
        }
        
        self.understanding = {}
        self.vocabulary = []
        
        self._current_step = 0
    
    def update_cellular_rules(self):
        self._current_step += 1
        
        if self._current_step < 20:
            return
        
        codes_list = list(self._codes.values())
        
        for code in codes_list:
            self._apply_gravity_rule(code)
            self._apply_vacuum_pressure_rule(code)
            self._apply_absorption_rule(code)
            self._apply_desire_condensation_rule(code)
            self._apply_darkness_rule(code)
            self._apply_entropy_reduction_rule(code)
        
        self._detect_singularity()
        
        total_desire = sum(c.desire for c in self._codes.values())
        avg_desire = total_desire / len(self._codes) if self._codes else 0
        self._desire_energy += avg_desire * 0.1
    
    def _apply_gravity_rule(self, code):
        for other_id, other in self._codes.items():
            if other_id == code.id:
                continue
            
            dx = other.position[0] - code.position[0]
            dy = other.position[1] - code.position[1]
            dist = math.sqrt(dx*dx + dy*dy) + 1.0
            
            null_factor = 1.0
            if code.sequence[0] in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK]:
                null_factor = 3.0
            if other.sequence[0] in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK]:
                null_factor *= 2.0
            
            force_magnitude = self.gravitational_constant * code.gravitational_mass * other.gravitational_mass * null_factor / (dist * dist)
            code.position = (
                code.position[0] + force_magnitude * dx / dist * 0.01,
                code.position[1] + force_magnitude * dy / dist * 0.01,
                0
            )
    
    def _apply_vacuum_pressure_rule(self, code):
        hollow_count = sum(1 for c in code.sequence if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
        vacuum_force = hollow_count * self.vacuum_pressure_coefficient
        vacuum_force += code.desire * self.desire_condensation * 5.0
        self._void_energy += vacuum_force * 0.01
    
    def _apply_absorption_rule(self, code):
        absorption_radius = self.absorption_radius * code.absorption_strength
        
        for other_id, other in list(self._codes.items()):
            if other_id == code.id or other_id in self._devoured_codes:
                continue
            
            dist = math.sqrt(
                (code.position[0] - other.position[0])**2 +
                (code.position[1] - other.position[1])**2
            )
            
            if dist < absorption_radius and random.random() < 0.05:
                self._devoured_codes.add(other_id)
                del self._codes[other_id]
                code.devour_count += 1
                
                self._void_energy += other.compute_vacuum_pressure_value()
                self._darkness_energy += sum(c.darkness_coefficient() for c in other.sequence)
                self._desire_energy += other.desire * other.absorption_strength
    
    def _apply_desire_condensation_rule(self, code):
        desire_chars = [c for c in code.sequence if c in [CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE]]
        
        if len(desire_chars) > 2:
            desire_focus = 0
            for i, c1 in enumerate(desire_chars):
                for c2 in desire_chars[i+1:]:
                    if c1.complement() == c2 or c1 == c2:
                        desire_focus += 1
            
            if desire_focus > 2:
                code.desire = min(1.0, code.desire + desire_focus * 0.01)
    
    def _apply_darkness_rule(self, code):
        darkness_absorbed = sum(c.darkness_coefficient() for c in code.sequence) * self.darkness_absorption
        code.energy += darkness_absorbed * 0.1
        self._darkness_energy += darkness_absorbed * 0.01
    
    def _apply_entropy_reduction_rule(self, code):
        hollow_count = sum(1 for c in code.sequence if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
        if hollow_count > len(code.sequence) * 0.3:
            reduction = self.entropy_reduction * hollow_count * 0.01
            self._entropy -= reduction
            code.stability = min(1.0, code.stability + reduction * 0.1)
    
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
    
    def sense(self, world):
        nearby = world.get_nearby_objects(self.x, self.y, radius=5)
        self.sensory_memory.append({
            'objects': nearby,
            'energy': self.energy
        })
        
        for obj, dx, dy in nearby:
            dist = math.sqrt(dx*dx + dy*dy)
            if dist > 0:
                obj_name = obj.name if not isinstance(obj, Obstacle) else 'obstacle'
                if obj_name not in self.understanding:
                    self.understanding[obj_name] = {
                        'experiences': [],
                        'mean_energy_change': 0.0,
                        'is_obstacle': isinstance(obj, Obstacle)
                    }
    
    def decide(self):
        self.desire['eat'] = max(0, 1.0 - self.energy / self.max_energy)
        self.desire['explore'] = 0.3 + random.random() * 0.2
        self.desire['avoid'] = 0.0
        
        if self.energy < 30:
            self.desire['eat'] = 1.0
            self.desire['explore'] = 0.1
        
        for obj_name, data in self.understanding.items():
            if data['mean_energy_change'] < -5:
                self.desire['avoid'] = max(self.desire['avoid'], 0.5)
    
    def act(self, world):
        nearby = world.get_nearby_objects(self.x, self.y, radius=5)
        
        good_food = []
        obstacles = []
        
        for obj, dx, dy in nearby:
            dist = math.sqrt(dx*dx + dy*dy)
            if dist == 0:
                continue
            
            if isinstance(obj, Obstacle):
                obstacles.append((obj, dx, dy))
            elif isinstance(obj, EnergySource) and not obj.consumed:
                if obj.energy_value > 0:
                    good_food.append((obj, dx, dy, dist))
        
        if obstacles and self.desire['avoid'] > 0.5:
            self._avoid_obstacles(obstacles, world)
            return
        
        best_target = None
        best_score = float('-inf')
        
        for obj, dx, dy, dist in good_food:
            value_per_distance = obj.energy_value / (dist + 1)
            if value_per_distance > best_score:
                best_score = value_per_distance
                best_target = (obj, dx, dy, dist)
        
        if best_target:
            obj, dx, dy, dist = best_target
            if dist <= 1:
                self._consume(obj, world)
            else:
                self._move_towards(obj.x, obj.y, world)
        else:
            self._explore(world)
    
    def _avoid_obstacles(self, obstacles, world):
        min_dist = float('inf')
        closest = None
        
        for obj, dx, dy in obstacles:
            dist = math.sqrt(dx*dx + dy*dy)
            if dist < min_dist:
                min_dist = dist
                closest = (dx, dy)
        
        if closest:
            dx, dy = closest
            new_x, new_y = self.x - dx, self.y - dy
            if 0 <= new_x < world.width and 0 <= new_y < world.height:
                target_cell = world.grid[new_y][new_x]
                if target_cell is None or isinstance(target_cell, EnergySource):
                    world.move_object(self, new_x, new_y)
                    self.energy -= 0.5
                    return
        
        self._explore(world)
    
    def _move_towards(self, tx, ty, world):
        dx, dy = tx - self.x, ty - self.y
        
        if abs(dx) > abs(dy):
            new_x, new_y = self.x + (1 if dx > 0 else -1), self.y
        else:
            new_x, new_y = self.x, self.y + (1 if dy > 0 else -1)
        
        if 0 <= new_x < world.width and 0 <= new_y < world.height:
            target_cell = world.grid[new_y][new_x]
            if target_cell is None or isinstance(target_cell, EnergySource):
                world.move_object(self, new_x, new_y)
                self.energy -= 0.5
                return
        
        self._explore(world)
    
    def _explore(self, world):
        directions = [(0,1), (0,-1), (1,0), (-1,0)]
        random.shuffle(directions)
        
        for dx, dy in directions:
            new_x, new_y = self.x + dx, self.y + dy
            if 0 <= new_x < world.width and 0 <= new_y < world.height:
                target_cell = world.grid[new_y][new_x]
                if target_cell is None or isinstance(target_cell, EnergySource):
                    world.move_object(self, new_x, new_y)
                    self.energy -= 0.3
                    return
    
    def _consume(self, obj, world):
        energy_gained = obj.energy_value
        self.energy = max(0, min(self.max_energy, self.energy + energy_gained))
        obj.consumed = True
        world.grid[obj.y][obj.x] = None
        
        obj_name = obj.name
        if obj_name in self.understanding:
            self.understanding[obj_name]['experiences'].append({
                'energy_change': energy_gained,
                'action': 'consumed'
            })
            experiences = self.understanding[obj_name]['experiences']
            total = sum(e['energy_change'] for e in experiences)
            self.understanding[obj_name]['mean_energy_change'] = total / len(experiences)
        
        self.action_history.append({
            'action': 'eat',
            'object': obj_name,
            'energy_gained': energy_gained,
            'new_energy': self.energy
        })
        
        if obj_name not in self.vocabulary:
            self.vocabulary.append(obj_name)
        for word in ['eat', 'good', 'bad', 'want']:
            if word not in self.vocabulary:
                self.vocabulary.append(word)
    
    def express(self):
        if not self.understanding:
            return "我还不认识任何东西..."
        
        beneficial = [k for k, v in self.understanding.items() 
                     if not v['is_obstacle'] and v['mean_energy_change'] > 0]
        harmful = [k for k, v in self.understanding.items() 
                  if not v['is_obstacle'] and v['mean_energy_change'] < 0]
        
        best_food = max(beneficial, key=lambda k: self.understanding[k]['mean_energy_change']) if beneficial else None
        
        if self._singularity:
            singularity_info = f" (奇点欲望: {self._singularity.desire:.2f})"
        else:
            singularity_info = ""
        
        if self.energy < 50:
            if best_food:
                return f"我 want eat {best_food}...{singularity_info}"
            return f"我 want eat...{singularity_info}"
        elif self.energy > 150:
            if best_food:
                return f"{best_food} is good!{singularity_info}"
            return f"energy is good!{singularity_info}"
        else:
            parts = []
            if best_food:
                parts.append(best_food)
            if harmful:
                parts.append(f"not {harmful[0]}")
            if parts:
                return f"{' '.join(parts)}{singularity_info}"
            return f"exploring...{singularity_info}"

def render_world(world):
    output = []
    for y in range(world.height):
        row = []
        for x in range(world.width):
            obj = world.grid[y][x]
            if obj is None:
                row.append('.')
            elif isinstance(obj, HollowCellAgent):
                row.append('🤖')
            else:
                row.append(obj.get_char())
        output.append(''.join(row))
    return '\n'.join(output)

if __name__ == "__main__":
    import time
    
    world = World2D(width=40, height=20)
    
    for _ in range(6):
        apple = EnergySource('apple', energy_value=15)
        world.add_object(apple, random.randint(5, 35), random.randint(5, 15))
    
    for _ in range(3):
        bad_apple = EnergySource('bad_apple', energy_value=-20)
        world.add_object(bad_apple, random.randint(5, 35), random.randint(5, 15))
    
    for _ in range(4):
        crystal = EnergySource('crystal', energy_value=30)
        world.add_object(crystal, random.randint(5, 35), random.randint(5, 15))
    
    for _ in range(5):
        rock = Obstacle('rock')
        world.add_object(rock, random.randint(5, 35), random.randint(5, 15))
    
    agent = HollowCellAgent()
    world.add_agent(agent, 20, 10)
    
    print("=== 2D世界初始化完成（完整空洞细胞智能体）===")
    print("符号说明: 🤖=空洞细胞智能体 🍎=苹果(+15) 🍏=坏苹果(-20) 💎=水晶(+30) 🪨=石头(障碍)")
    print(render_world(world))
    print(f"\n智能体能量: {agent.energy}")
    print(f"细胞代码数: {len(agent._codes)}")
    print(f"智能体表达: {agent.express()}")
    
    input("\n按回车开始模拟...")
    
    step = 0
    while True:
        world.update()
        step += 1
        
        if step % 10 == 0:
            print(f"\n=== 第 {step} 步 ===")
            print(render_world(world))
            print(f"智能体能量: {agent.energy:.1f}")
            print(f"细胞代码数: {len(agent._codes)}")
            print(f"虚无能量: {agent._void_energy:.1f}, 黑暗能量: {agent._darkness_energy:.1f}, 欲望能量: {agent._desire_energy:.1f}")
            print(f"欲望值 - 吃: {agent.desire['eat']:.2f}, 探索: {agent.desire['explore']:.2f}, 躲避: {agent.desire['avoid']:.2f}")
            print(f"智能体表达: {agent.express()}")
            print(f"已学词汇: {', '.join(agent.vocabulary)}")
            
            if agent.understanding:
                print("\n理解的概念:")
                for name, data in agent.understanding.items():
                    status = "⚠️有害" if data['mean_energy_change'] < 0 else "✅有益"
                    status = "🧱障碍" if data['is_obstacle'] else status
                    print(f"  {name}: {len(data['experiences'])}次体验, 平均能量变化: {data['mean_energy_change']:.1f} {status}")
        
        if step >= 150 or agent.energy <= 0:
            break
    
    print("\n=== 模拟结束 ===")
    print(f"最终能量: {agent.energy:.1f}")
    print(f"最终代码数: {len(agent._codes)}")
    print(f"已学词汇: {agent.vocabulary}")
    print(f"行为历史: {len(agent.action_history)}个动作")
    print(f"奇点是否形成: {'是' if agent._singularity else '否'}")