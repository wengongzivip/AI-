#!/usr/bin/env python3
import random

class World:
    def __init__(self, width=20, height=10):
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
    
    def get_nearby_objects(self, x, y, radius=2):
        nearby = []
        for dy in range(-radius, radius+1):
            for dx in range(-radius, radius+1):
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
    def __init__(self, name, symbol, color='gray'):
        self.name = name
        self.symbol = symbol
        self.color = color
        self.x = 0
        self.y = 0

class Apple(Object):
    def __init__(self, is_good=True):
        super().__init__('apple', '🍎' if is_good else '🍏', 'red' if is_good else 'green')
        self.is_good = is_good
        self.energy_value = 20 if is_good else -15

class Rock(Object):
    def __init__(self):
        super().__init__('rock', '🪨', 'gray')
        self.damage = 10

class CellAgent:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.energy = 100
        self.max_energy = 150
        self.symbol = '🤖'
        
        self.sensory_memory = []
        self.understanding = {}
        self.vocabulary = []
        self.desire = {'eat': 0.0, 'explore': 0.5, 'avoid': 0.0}
        
        self.symbol_meanings = {}
    
    def perceive(self, world):
        nearby = world.get_nearby_objects(self.x, self.y, radius=3)
        perception = {
            'objects': [],
            'energy': self.energy
        }
        
        for obj, dx, dy in nearby:
            obj_info = {
                'name': obj.name,
                'symbol': obj.symbol,
                'color': obj.color,
                'distance': (dx, dy),
                'type': type(obj).__name__
            }
            perception['objects'].append(obj_info)
            
            if obj.name not in self.understanding:
                self.understanding[obj.name] = {
                    'experiences': [],
                    'mean_energy_change': 0.0,
                    'properties': {'colors': set(), 'symbols': set()}
                }
            
            self.understanding[obj.name]['properties']['colors'].add(obj.color)
            self.understanding[obj.name]['properties']['symbols'].add(obj.symbol)
        
        self.sensory_memory.append(perception)
        return perception
    
    def learn_from_experience(self, action, obj_name, energy_change):
        if obj_name not in self.understanding:
            self.understanding[obj_name] = {
                'experiences': [],
                'mean_energy_change': 0.0,
                'properties': {'colors': set(), 'symbols': set()}
            }
        
        self.understanding[obj_name]['experiences'].append({
            'action': action,
            'energy_change': energy_change
        })
        
        experiences = self.understanding[obj_name]['experiences']
        total = sum(e['energy_change'] for e in experiences)
        self.understanding[obj_name]['mean_energy_change'] = total / len(experiences)
        
        if obj_name not in self.vocabulary:
            self.vocabulary.append(obj_name)
        
        if action not in self.vocabulary:
            self.vocabulary.append(action)
        
        self._bind_symbol_meanings(obj_name, energy_change)
    
    def _bind_symbol_meanings(self, obj_name, energy_change):
        if obj_name not in self.symbol_meanings:
            self.symbol_meanings[obj_name] = []
        
        if energy_change > 0:
            self.symbol_meanings[obj_name].extend(['good', 'energy increase', 'eat'])
        else:
            self.symbol_meanings[obj_name].extend(['bad', 'energy decrease', 'avoid'])
        
        self.symbol_meanings[obj_name] = list(set(self.symbol_meanings[obj_name]))
    
    def decide(self):
        self.desire['eat'] = max(0, 1.0 - self.energy / self.max_energy)
        self.desire['explore'] = 0.3 + random.random() * 0.2
        self.desire['avoid'] = 0.0
        
        for obj_name, data in self.understanding.items():
            if data['mean_energy_change'] < -5:
                self.desire['avoid'] = max(self.desire['avoid'], 0.5)
    
    def act(self, world):
        perception = self.perceive(world)
        self.decide()
        
        nearby_objects = []
        for obj_info in perception['objects']:
            dx, dy = obj_info['distance']
            nearby_objects.append((obj_info, dx, dy))
        
        best_target = None
        best_score = float('-inf')
        
        for obj_info, dx, dy in nearby_objects:
            dist = abs(dx) + abs(dy)
            if dist == 0:
                continue
            
            obj = world.grid[self.y + dy][self.x + dx]
            
            if isinstance(obj, Rock):
                continue
            
            if isinstance(obj, Apple):
                value = obj.energy_value / (dist + 1)
                if value > best_score:
                    best_score = value
                    best_target = (obj, dx, dy)
        
        if best_target:
            obj, dx, dy = best_target
            dist = abs(dx) + abs(dy)
            
            if dist <= 1:
                self._eat(world, obj)
            else:
                self._move_towards(obj.x, obj.y, world)
        else:
            self._explore(world)
    
    def _eat(self, world, obj):
        if isinstance(obj, Apple):
            is_bad_apple = random.random() < 0.2
            
            if is_bad_apple and obj.is_good:
                self.energy = max(0, self.energy - 15)
                self.learn_from_experience('eat', 'bad_apple', -15)
                print(f"⚠️ 吃到坏苹果！能量 -15")
            else:
                energy_gained = obj.energy_value
                self.energy = min(self.max_energy, self.energy + energy_gained)
                self.learn_from_experience('eat', obj.name, energy_gained)
                print(f"✅ 吃了{obj.name}，能量 +{energy_gained}")
            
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
            if isinstance(target, Rock):
                self.energy = max(0, self.energy - 10)
                self.learn_from_experience('hit', 'rock', -10)
                print(f"💥 撞到石头！能量 -10")
            elif target is None:
                world.move_agent(self, new_x, new_y)
                self.energy -= 1
    
    def _explore(self, world):
        directions = [(0,1), (0,-1), (1,0), (-1,0)]
        random.shuffle(directions)
        
        for dx, dy in directions:
            new_x, new_y = self.x + dx, self.y + dy
            if 0 <= new_x < world.width and 0 <= new_y < world.height:
                target = world.grid[new_y][new_x]
                if target is None:
                    world.move_agent(self, new_x, new_y)
                    self.energy -= 1
                    return
    
    def generate_sentence(self):
        beneficial = [k for k, v in self.understanding.items() 
                     if v['mean_energy_change'] > 0]
        harmful = [k for k, v in self.understanding.items() 
                  if v['mean_energy_change'] < 0]
        
        best_food = None
        if beneficial:
            best_food = max(beneficial, key=lambda k: self.understanding[k]['mean_energy_change'])
        
        words = []
        
        if self.energy < 50:
            words.append('我')
            words.append('想')
            words.append('吃')
            if best_food:
                words.append(best_food)
            return ' '.join(words) + '...'
        
        elif self.energy > 120:
            if best_food:
                words.append(best_food)
                words.append('是')
                words.append('好的')
            return ' '.join(words) + '！'
        
        else:
            if best_food:
                words.append(best_food)
            if harmful:
                words.append('不要')
                words.append(harmful[0])
            return ' '.join(words) if words else '探索中...'

def main():
    world = World(width=20, height=10)
    
    for _ in range(5):
        apple = Apple(is_good=True)
        world.add_object(apple, random.randint(2, 17), random.randint(2, 7))
    
    for _ in range(2):
        rock = Rock()
        world.add_object(rock, random.randint(2, 17), random.randint(2, 7))
    
    agent = CellAgent()
    world.add_object(agent, 10, 5)
    
    print("=== 极简世界初始化 ===")
    print("符号: 🤖=智能体 🍎=苹果 🪨=石头")
    print(world.render())
    print(f"\n智能体能量: {agent.energy}")
    print(f"智能体表达: {agent.generate_sentence()}")
    
    input("\n按回车开始模拟...")
    
    for step in range(1, 51):
        agent.act(world)
        
        if step % 5 == 0:
            print(f"\n=== 第 {step} 步 ===")
            print(world.render())
            print(f"能量: {agent.energy}")
            print(f"欲望 - 吃:{agent.desire['eat']:.2f} 探索:{agent.desire['explore']:.2f}")
            print(f"已学词汇: {agent.vocabulary}")
            print(f"智能体表达: {agent.generate_sentence()}")
            
            if agent.symbol_meanings:
                print("\n符号意义绑定:")
                for symbol, meanings in agent.symbol_meanings.items():
                    print(f"  {symbol}: {meanings}")
        
        if agent.energy <= 0:
            print("\n💀 智能体能量耗尽！")
            break
    
    print("\n=== 模拟结束 ===")
    print(f"最终能量: {agent.energy}")
    print(f"已学词汇: {agent.vocabulary}")
    print(f"理解的概念: {list(agent.understanding.keys())}")

if __name__ == "__main__":
    main()