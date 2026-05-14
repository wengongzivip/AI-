#!/usr/bin/env python3
"""
空洞细胞 - 独立完整版本
核心概念：无尽的空洞为乱码，吞噬各种字符形成核，诞生原始的欲——"我想要"

规则体系：
1. 引力规则：质量吸引，吞噬引力
2. 空压规则：真空负压，吸附凝聚
3. 吞噬规则：外向扩张，吞噬一切
4. 欲望凝聚规则：欲念聚焦，形成核心
5. 黑暗规则：消光吸热，暗能量驱动
6. 虚无规则：归零演化，无中生有
7. 熵减规则：空洞逆熵，局部有序
"""

import random
import math
import time
import threading
from enum import Enum
from typing import Dict, List, Optional, Tuple, Set, Any


# ============================================================
# 编码单位枚举
# ============================================================
class CodeUnit(Enum):
    NULL = 'NULL'      # 绝对虚无
    VOID = 'VOID'      # 宇宙虚空
    HOLLOW = 'HOLLOW'  # 欲望空洞
    DARK = 'DARK'      # 绝对黑暗
    LUST = 'LUST'      # 原始渴望
    WANT = 'WANT'      # 理性欲望
    NEED = 'NEED'      # 基本需求
    DESIRE = 'DESIRE'  # 复杂欲望
    FIRE = 'FIRE'      # 能量与激情
    WATER = 'WATER'    # 流动与情感
    EARTH = 'EARTH'    # 稳定与物质
    AIR = 'AIR'        # 自由与思想
    LIGHT = 'LIGHT'    # 意识与觉醒
    HEAT = 'HEAT'      # 温度与活力
    COLD = 'COLD'      # 低温与冷静
    POWER = 'POWER'    # 控制与能力
    
    def complement(self):
        complements = {
            CodeUnit.NULL: CodeUnit.POWER,
            CodeUnit.VOID: CodeUnit.LIGHT,
            CodeUnit.HOLLOW: CodeUnit.FIRE,
            CodeUnit.DARK: CodeUnit.LIGHT,
            CodeUnit.LUST: CodeUnit.DESIRE,
            CodeUnit.WANT: CodeUnit.NEED,
            CodeUnit.NEED: CodeUnit.WANT,
            CodeUnit.DESIRE: CodeUnit.LUST,
            CodeUnit.FIRE: CodeUnit.WATER,
            CodeUnit.WATER: CodeUnit.FIRE,
            CodeUnit.EARTH: CodeUnit.AIR,
            CodeUnit.AIR: CodeUnit.EARTH,
            CodeUnit.LIGHT: CodeUnit.DARK,
            CodeUnit.HEAT: CodeUnit.COLD,
            CodeUnit.COLD: CodeUnit.HEAT,
            CodeUnit.POWER: CodeUnit.NULL
        }
        return complements.get(self, None)
    
    def affinity(self, other):
        if self.complement() == other:
            return 1.0
        if self == other:
            return 0.8
        return 0.2
    
    def darkness_coefficient(self):
        dark_units = [CodeUnit.DARK, CodeUnit.VOID, CodeUnit.NULL, CodeUnit.HOLLOW]
        return 1.0 if self in dark_units else 0.1
    
    @staticmethod
    def random():
        units = list(CodeUnit)
        return random.choice(units)
    
    @staticmethod
    def hollow_random():
        units = [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK]
        return random.choice(units)
    
    @staticmethod
    def energy_random():
        units = [CodeUnit.FIRE, CodeUnit.WATER, CodeUnit.EARTH, CodeUnit.AIR,
                 CodeUnit.LIGHT, CodeUnit.HEAT, CodeUnit.COLD, CodeUnit.POWER]
        return random.choice(units)


# ============================================================
# 细胞膜状态枚举
# ============================================================
class MembraneState(Enum):
    HOLLOW = 'hollow'              # 空洞状态
    NUCLEUS_FIXED = 'nucleus_fixed'  # 核固化状态


# ============================================================
# 编码类
# ============================================================
class Code:
    def __init__(self, sequence: List[CodeUnit] = None):
        self.sequence = sequence if sequence else []
        self.id = f"code_{id(self)}_{random.randint(0, 100000)}"
        self.position = (
            random.uniform(-20, 20),
            random.uniform(-20, 20),
            random.uniform(-20, 20)
        )
        self.velocity = (0.0, 0.0, 0.0)
        self.energy = 0.0
        self.stability = 0.0
        self.desire = 0.0
        self.absorption_strength = 0.0
        self.gravitational_mass = 1.0
        self.vacuum_pressure = 0.0
        self.devour_count = 0
        self.max_desire_reached = 0.0
        
        self.birth_time = time.time()
    
    def compute_stability(self):
        stability = 0.0
        for i in range(len(self.sequence) - 1):
            affinity = self.sequence[i].affinity(self.sequence[i+1])
            stability += affinity * 0.5
        self.stability = min(1.0, stability / max(1, len(self.sequence)))
    
    def compute_gravity_mass(self):
        mass = len(self.sequence) * 0.1
        hollow_chars = sum(1 for c in self.sequence 
                          if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
        mass += hollow_chars * 0.2
        self.gravitational_mass = max(0.1, mass)
    
    def compute_vacuum_pressure(self):
        hollow_chars = sum(1 for c in self.sequence 
                          if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW])
        self.vacuum_pressure = hollow_chars * 0.1
    
    def compute_darkness(self):
        self.energy += sum(c.darkness_coefficient() for c in self.sequence) * 0.5
    
    def compute_absorption(self):
        desire_chars = sum(1 for c in self.sequence 
                          if c in [CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE])
        self.absorption_strength = desire_chars * 0.1 + 0.1
    
    def compute_psychological_state(self):
        desire_chars = sum(1 for c in self.sequence 
                          if c in [CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE])
        self.desire = desire_chars * 0.15 + random.uniform(0, 0.2)
    
    @staticmethod
    def evolutionary_random(length=30, mode="hollow"):
        sequence = []
        for _ in range(length):
            if mode == "hollow":
                if random.random() < 0.4:
                    sequence.append(random.choice([CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW]))
                else:
                    sequence.append(random.choice([CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE]))
            else:
                sequence.append(CodeUnit.random())
        
        for i in range(len(sequence)):
            if random.random() < 0.25:
                sequence[i] = CodeUnit.random()
        
        return Code(sequence)


# ============================================================
# 空洞细胞类
# ============================================================
class HollowCell:
    """
    空洞细胞 - 吞噬欲念
    
    核心概念：无尽的空洞为乱码，吞噬各种字符形成核，诞生原始的欲——"我想要"
    """
    
    def __init__(self,
                 name: str = "HollowCell",
                 initial_codes: int = 200,
                 code_length: int = 30,
                 引力常数: float = 100.0,
                 空压系数: float = 50.0,
                 吞噬半径: float = 10.0,
                 欲望凝聚度: float = 1.0,
                 黑暗吸收率: float = 0.8,
                 虚无转化率: float = 0.5,
                 熵减系数: float = 1.0,
                 dt: float = 0.1):
        
        self.name = name
        self.dt = dt
        
        self.引力常数 = 引力常数
        self.空压系数 = 空压系数
        self.吞噬半径 = 吞噬半径
        self.欲望凝聚度 = 欲望凝聚度
        self.黑暗吸收率 = 黑暗吸收率
        self.虚无转化率 = 虚无转化率
        self.熵减系数 = 熵减系数
        
        self._codes: Dict[str, Code] = {}
        self._energy: float = 0.0
        self._entropy: float = 0.0
        
        self._void_energy: float = 0.0
        self._darkness_energy: float = 0.0
        self._desire_energy: float = 0.0
        self._vacuum_strength: float = 0.0
        
        self._devoured_codes: Set[str] = set()
        self._max_devoured_size: int = 1500
        
        self._singularity: Optional[Code] = None
        self._singularity_power: float = 0.0
        self._singularity_reign_steps: int = 0
        
        self._lock = threading.RLock()
        self._state = MembraneState.HOLLOW
        self._current_step: int = 0
        
        self._stats = {
            'births': 0, 'deaths': 0, 'devoured': 0,
            'total_void_energy': 0.0, 'total_darkness_absorbed': 0.0,
            'total_desire_generated': 0.0, 'entropy_reduced': 0.0,
            'max_code_count': 0, 'nucleus_detected': False,
            'singularity_active': False, 'singularity_shifts': 0
        }
        
        print(f"\n{'='*60}")
        print(f"[空洞细胞] 已创建: {self.name}")
        print(f"{'='*60}")
        print(f"  引力常数 G = {self.引力常数}")
        print(f"  空压系数 = {self.空压系数}")
        print(f"  吞噬半径 = {self.吞噬半径}")
        print(f"  欲望凝聚度 = {self.欲望凝聚度}")
        print(f"{'='*60}")
        
        for _ in range(initial_codes):
            code = Code.evolutionary_random(length=code_length, mode="hollow")
            self.add_code(code)
        print(f"  初始代码生成: {initial_codes} 个")
    
    def apply_gravity_rule(self, code: Code, dt: float):
        force_x, force_y, force_z = 0.0, 0.0, 0.0
        
        for other_id, other in self._codes.items():
            if other_id == code.id:
                continue
            
            dx = other.position[0] - code.position[0]
            dy = other.position[1] - code.position[1]
            dz = other.position[2] - code.position[2]
            dist = math.sqrt(dx*dx + dy*dy + dz*dz)
            
            if dist < 0.1:
                continue
            
            mass1 = code.gravitational_mass
            mass2 = other.gravitational_mass
            
            null_factor = 1.0
            if code.sequence[0] in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK]:
                null_factor = 3.0
            if other.sequence[0] in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK]:
                null_factor *= 2.0
            
            force_magnitude = self.引力常数 * mass1 * mass2 * null_factor / (dist * dist + 1.0)
            
            force_x += force_magnitude * dx / dist
            force_y += force_magnitude * dy / dist
            force_z += force_magnitude * dz / dist
        
        code.velocity = (
            code.velocity[0] + force_x * dt / max(1, code.gravitational_mass),
            code.velocity[1] + force_y * dt / max(1, code.gravitational_mass),
            code.velocity[2] + force_z * dt / max(1, code.gravitational_mass)
        )
        
        code.position = (
            code.position[0] + code.velocity[0] * dt,
            code.position[1] + code.velocity[1] * dt,
            code.position[2] + code.velocity[2] * dt
        )
    
    def apply_vacuum_pressure_rule(self, code: Code, dt: float):
        hollow_count = sum(1 for c in code.sequence 
                          if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
        vacuum_force = hollow_count * self.空压系数 * self._vacuum_strength
        
        desire_boost = code.desire * self.欲望凝聚度
        vacuum_force += desire_boost * self.空压系数 * 0.1
        
        self._vacuum_strength = min(10.0, self._vacuum_strength + vacuum_force * dt * 0.01)
    
    def apply_absorption_rule(self, code: Code, dt: float):
        absorption_radius = self.吞噬半径 * code.absorption_strength
        
        for other_id, other in list(self._codes.items()):
            if other_id == code.id or other_id in self._devoured_codes:
                continue
            
            dist = math.sqrt(
                (code.position[0] - other.position[0])**2 +
                (code.position[1] - other.position[1])**2 +
                (code.position[2] - other.position[2])**2
            )
            
            if dist < absorption_radius:
                absorption_chance = code.absorption_strength * self.黑暗吸收率 * dt
                
                if random.random() < absorption_chance:
                    self._devoured_codes.add(other_id)
                    self.remove_code(other_id)
                    self._stats['devoured'] += 1
                    
                    self._void_energy += sum(1 for c in other.sequence 
                                           if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW]) * 0.1
                    self._darkness_energy += sum(c.darkness_coefficient() for c in other.sequence)
                    self._desire_energy += other.desire * other.absorption_strength
        
        if len(self._devoured_codes) > self._max_devoured_size:
            self._devoured_codes.clear()
    
    def apply_desire_condensation_rule(self, code: Code, dt: float):
        desire_chars = [c for c in code.sequence 
                       if c in [CodeUnit.LUST, CodeUnit.WANT, CodeUnit.NEED, CodeUnit.DESIRE]]
        
        desire_focus = 0.0
        if len(desire_chars) > 3:
            for i, c1 in enumerate(desire_chars):
                for c2 in desire_chars[i+1:]:
                    if c1.complement() == c2 or c1 == c2:
                        desire_focus += 1.0 * self.欲望凝聚度
        
        if desire_focus > 5:
            code.desire = code.desire + desire_focus * dt * 0.1
            if code.desire > code.max_desire_reached:
                code.max_desire_reached = code.desire
    
    def apply_darkness_rule(self, code: Code, dt: float):
        darkness_absorbed = 0.0
        for c in code.sequence:
            if c in [CodeUnit.DARK, CodeUnit.VOID, CodeUnit.NULL, CodeUnit.HOLLOW]:
                darkness_absorbed += c.darkness_coefficient() * self.黑暗吸收率
        
        code.energy += darkness_absorbed * dt * 10
        self._darkness_energy += darkness_absorbed * dt
    
    def apply_entropy_reduction_rule(self, code: Code, dt: float):
        hollow_count = sum(1 for c in code.sequence 
                          if c in [CodeUnit.NULL, CodeUnit.VOID, CodeUnit.HOLLOW, CodeUnit.DARK])
        
        if hollow_count > len(code.sequence) * 0.3:
            entropy_reduction = self.熵减系数 * hollow_count * dt * 0.1
            self._entropy -= entropy_reduction
            code.stability = min(1.0, code.stability + entropy_reduction * 0.1)
    
    def add_code(self, code: Code):
        with self._lock:
            if len(self._codes) >= 5000:
                return False
            
            code.birth_time = time.time()
            code.compute_stability()
            code.compute_gravity_mass()
            code.compute_vacuum_pressure()
            code.compute_darkness()
            code.compute_absorption()
            code.compute_psychological_state()
            self._codes[code.id] = code
            self._stats['births'] += 1
            
            if len(self._codes) > self._stats['max_code_count']:
                self._stats['max_code_count'] = len(self._codes)
            
            return True
    
    def remove_code(self, code_id: str):
        with self._lock:
            if code_id in self._codes:
                del self._codes[code_id]
                self._stats['deaths'] += 1
    
    def detect_nucleus_formation(self):
        best_candidate = None
        best_power = 0.0
        
        # 欲核形成需要至少经过一定步数的演化
        min_steps_for_nucleus = 20
        if self._current_step < min_steps_for_nucleus:
            return False
        
        for code_id, code in self._codes.items():
            if code_id in self._devoured_codes:
                continue
            
            code.compute_stability()
            code.compute_psychological_state()
            code.compute_gravity_mass()
            code.compute_absorption()
            
            devour_power = (
                code.desire * 50 +
                code.absorption_strength * 30 +
                code.gravitational_mass * 1.0 +
                code.vacuum_pressure * 0.5 +
                code.devour_count * 10 +
                random.uniform(0, 10)
            )
            
            if devour_power > best_power:
                best_power = devour_power
                best_candidate = code
        
        singularity_found = False
        if best_candidate is not None and best_candidate.desire > 0.5:
            singularity_found = True
            
            if self._singularity is None or best_power > self._singularity_power * 1.001:
                if self._singularity is not None and self._singularity.id != best_candidate.id:
                    self._stats['singularity_shifts'] += 1
                    print(f"  >>> 奇点更替! 新奇点欲望={best_candidate.desire:.2f}")
                
                self._singularity = best_candidate
                self._singularity_power = best_power
                self._singularity_reign_steps = 0
            else:
                self._singularity_reign_steps += 1
        
        self._stats['singularity_active'] = singularity_found
        
        if singularity_found:
            self._state = MembraneState.NUCLEUS_FIXED
            self._stats['nucleus_detected'] = True
        
        return singularity_found
    
    def get_state(self):
        with self._lock:
            return {
                'name': self.name,
                'state': self._state.value,
                'code_count': len(self._codes),
                'void_energy': self._void_energy,
                'darkness_energy': self._darkness_energy,
                'desire_energy': self._desire_energy,
                'vacuum_strength': self._vacuum_strength,
                'entropy': self._entropy,
                'nucleus_formed': self._stats['singularity_active'],
                'devoured': len(self._devoured_codes),
                'singularity_desire': self._singularity.desire if self._singularity else 0.0,
                'singularity_power': self._singularity_power,
                'singularity_reign_steps': self._singularity_reign_steps
            }
    
    def step(self):
        dt = self.dt
        self._current_step += 1
        
        for code_id, code in list(self._codes.items()):
            if code_id in self._devoured_codes:
                continue
            
            self.apply_gravity_rule(code, dt)
            self.apply_vacuum_pressure_rule(code, dt)
            self.apply_darkness_rule(code, dt)
            self.apply_desire_condensation_rule(code, dt)
            self.apply_entropy_reduction_rule(code, dt)
            self.apply_absorption_rule(code, dt)
        
        self.detect_nucleus_formation()
        
        self._energy += 10 * dt
        self._entropy += 0.1 * dt
    
    def run(self, duration: float = 300.0, report_interval: int = 100):
        print(f"\n[空洞细胞] 开始运行: {self.name}")
        print("无尽的空洞开始吞噬一切...")
        print("等待欲核自然形成...")
        print(f"{'-'*60}")
        
        steps = int(duration / self.dt)
        
        for step in range(steps):
            self.step()
            
            if step % report_interval == 0:
                state = self.get_state()
                print(f"[{step:5d}] 时间:{step*self.dt:.1f}s | "
                      f"代码:{state['code_count']:5d} | "
                      f"吞噬:{state['devoured']:4d} | "
                      f"欲核:{'✅' if state['nucleus_formed'] else '⏳'}")
                
                if state['nucleus_formed'] and step > 0:
                    print(f"\n[里程碑] 欲核已形成！")
                    print(f"   吞噬能量: {state['void_energy']:.2f}")
                    print(f"   黑暗能量: {state['darkness_energy']:.2f}")
                    print(f"   欲望能量: {state['desire_energy']:.2f}")
        
        print(f"\n{'='*60}")
        print("[完成] 运行完成")
        print(f"   欲核形成: {'是' if self._stats['nucleus_detected'] else '否'}")
        print(f"{'='*60}")
    
    def get_report(self):
        state = self.get_state()
        return f"""
╔══════════════════════════════════════════════════════════════╗
║                    🕳️ 空洞细胞报告                            ║
╠══════════════════════════════════════════════════════════════╣
║  细胞名称: {state['name']:<50}║
║  细胞状态: {state['state']:<50}║
║                                                              ║
║  🕳️ 空洞能量                                                 ║
║     虚无能量: {state['void_energy']:<45.2f}║
║     黑暗能量: {state['darkness_energy']:<45.2f}║
║     欲望能量: {state['desire_energy']:<45.2f}║
║     真空强度: {state['vacuum_strength']:<45.2f}║
║                                                              ║
║  📊 代码统计                                                 ║
║     代码总数: {state['code_count']:<47d}║
║     已被吞噬: {state['devoured']:<47d}║
║                                                              ║
║  🕳️ 欲核形成: {'✅ 是' if state['nucleus_formed'] else '⏳ 发展中'}                                      ║
╚══════════════════════════════════════════════════════════════╝
"""


# ============================================================
# 主函数
# ============================================================
def main():
    print("="*60)
    print("        空洞细胞 - 吞噬欲念")
    print("="*60)
    
    # 创建空洞细胞
    cell = HollowCell(
        name="虚空之核",
        initial_codes=200,
        code_length=30
    )
    
    # 运行细胞
    cell.run(duration=100, report_interval=50)
    
    # 输出报告
    print(cell.get_report())
    
    print("="*60)
    print("           运行结束")
    print("="*60)


if __name__ == "__main__":
    main()
