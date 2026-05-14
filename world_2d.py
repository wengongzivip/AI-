#!/usr/bin/env python3
import random
import math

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
                    obj = world.grid[ny][nx]
                    if obj and obj not in self.agents:
                        nearby.append((obj, dx, dy))
        return nearby
    
    def update(self):
        for agent in self.agents:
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
        self.speed = 1
        
        self.sensory_memory = []
        self.action_history = []
        
        self.desire = {
            'eat': 0.0,
            'explore': 0.5,
            'avoid': 0.0
        }
        
        self.understanding = {}
        
        self.vocabulary = []
        self.sentence_patterns = [
            "{subject} {verb} {object}",
            "{object} {verb}",
            "{verb} {object}"
        ]
    
    def sense(self, world):
        nearby = world.get_nearby_objects(self.x, self.y, radius=5)
        self.sensory_memory.append({
            'objects': nearby,
            'energy': self.energy
        })
        
        for obj, dx, dy in nearby:
            dist = math.sqrt(dx*dx + dy*dy)
            if dist > 0:
                obj_name = obj.name
                if isinstance(obj, Obstacle):
                    obj_name = 'obstacle'
                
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
        bad_food = []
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
                else:
                    bad_food.append((obj, dx, dy, dist))
        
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
        closest_obstacle = None
        
        for obj, dx, dy in obstacles:
            dist = math.sqrt(dx*dx + dy*dy)
            if dist < min_dist:
                min_dist = dist
                closest_obstacle = (dx, dy)
        
        if closest_obstacle:
            dx, dy = closest_obstacle
            new_x = self.x - dx
            new_y = self.y - dy
            
            if 0 <= new_x < world.width and 0 <= new_y < world.height:
                target_cell = world.grid[new_y][new_x]
                if target_cell is None or isinstance(target_cell, EnergySource):
                    world.move_object(self, new_x, new_y)
                    self.energy -= 0.5
                else:
                    self._explore(world)
            else:
                self._explore(world)
    
    def _move_towards(self, tx, ty, world):
        dx = tx - self.x
        dy = ty - self.y
        
        primary_new_x = self.x + (1 if dx > 0 else -1) if abs(dx) > abs(dy) else self.x
        primary_new_y = self.y if abs(dx) > abs(dy) else self.y + (1 if dy > 0 else -1)
        
        secondary_new_x = self.x if abs(dx) > abs(dy) else self.x + (1 if dx > 0 else -1)
        secondary_new_y = self.y + (1 if dy > 0 else -1) if abs(dx) > abs(dy) else self.y
        
        moved = False
        
        if 0 <= primary_new_x < world.width and 0 <= primary_new_y < world.height:
            target_cell = world.grid[primary_new_y][primary_new_x]
            if target_cell is None or isinstance(target_cell, EnergySource):
                world.move_object(self, primary_new_x, primary_new_y)
                self.energy -= 0.5
                moved = True
        
        if not moved and 0 <= secondary_new_x < world.width and 0 <= secondary_new_y < world.height:
            target_cell = world.grid[secondary_new_y][secondary_new_x]
            if target_cell is None or isinstance(target_cell, EnergySource):
                world.move_object(self, secondary_new_x, secondary_new_y)
                self.energy -= 0.5
    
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
        
        self._learn_word(obj_name, energy_gained)
    
    def _learn_word(self, word, energy_change):
        if word not in self.vocabulary:
            self.vocabulary.append(word)
        
        if 'eat' not in self.vocabulary:
            self.vocabulary.append('eat')
        if 'good' not in self.vocabulary:
            self.vocabulary.append('good')
        if 'bad' not in self.vocabulary:
            self.vocabulary.append('bad')
        if 'want' not in self.vocabulary:
            self.vocabulary.append('want')
    
    def express(self):
        if not self.understanding:
            return "我还不认识任何东西..."
        
        beneficial = [k for k, v in self.understanding.items() 
                     if not v['is_obstacle'] and v['mean_energy_change'] > 0]
        harmful = [k for k, v in self.understanding.items() 
                  if not v['is_obstacle'] and v['mean_energy_change'] < 0]
        
        if beneficial:
            best_food = max(beneficial, key=lambda k: self.understanding[k]['mean_energy_change'])
        else:
            best_food = None
        
        return self._generate_sentence(best_food, harmful)
    
    def _generate_sentence(self, best_food, harmful):
        if self.energy < 50:
            if best_food:
                return f"我 want eat {best_food}..."
            else:
                return "我 want eat..."
        elif self.energy > 150:
            if best_food:
                return f"{best_food} is good!"
            else:
                return "energy is good!"
        else:
            parts = []
            if best_food:
                parts.append(best_food)
            if harmful:
                parts.append(f"not {harmful[0]}")
            if parts:
                return " ".join(parts)
            return "exploring..."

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
    
    print("=== 2D世界初始化完成 ===")
    print("符号说明: 🤖=智能体 🍎=苹果(+15能量) 🍏=坏苹果(-20能量) 💎=水晶(+30能量) 🪨=石头(障碍物)")
    print(render_world(world))
    print(f"\n智能体能量: {agent.energy}")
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
    print(f"已学词汇: {agent.vocabulary}")
    print(f"行为历史: {len(agent.action_history)}个动作")