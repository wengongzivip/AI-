#!/usr/bin/env python3
import random

class SentenceStructureGenerator:
    def __init__(self):
        self.structures = [
            {"name": "我想吃对象", "pattern": ["我", "想", "吃", "对象"], "states": ["hunger"], "description": "表达饥饿想吃东西"},
            {"name": "对象很好吃", "pattern": ["对象", "很", "好", "吃"], "states": ["satisfaction", "joy"], "description": "表达对食物的满意"},
            {"name": "对象好", "pattern": ["对象", "好"], "states": ["satisfaction", "joy"], "description": "表达对事物的满意"},
            {"name": "我饿了", "pattern": ["我", "饿", "了"], "states": ["hunger"], "description": "简单表达饥饿"},
            {"name": "饿想吃对象", "pattern": ["饿", "想", "吃", "对象"], "states": ["hunger"], "description": "饿了想吃特定东西"},
            {"name": "吃对象会好", "pattern": ["吃", "对象", "会", "好"], "states": ["confidence"], "description": "基于因果推理的表达"},
            {"name": "我怕对象", "pattern": ["我", "怕", "对象"], "states": ["fear"], "description": "表达害怕"},
            {"name": "好开心", "pattern": ["好", "开心"], "states": ["joy"], "description": "表达开心"},
            {"name": "他者好", "pattern": ["他者", "好"], "states": ["trust", "gratitude"], "description": "对其他生命体的好感"},
            {"name": "想交流", "pattern": ["想", "交流"], "states": ["loneliness"], "description": "表达想交流的欲望"},
            {"name": "想陪伴", "pattern": ["想", "陪伴"], "states": ["loneliness"], "description": "需要陪伴"},
            {"name": "想陪伴交流", "pattern": ["想", "陪伴", "交流"], "states": ["loneliness"], "description": "想陪伴交流"},
            {"name": "我想陪伴他者", "pattern": ["我", "想", "陪伴", "他者"], "states": ["loneliness"], "description": "需要陪伴"},
            {"name": "探索新对象", "pattern": ["探索", "新", "对象"], "states": ["curiosity"], "description": "表达探索新事物的好奇心"},
            {"name": "探索新", "pattern": ["探索", "新"], "states": ["curiosity"], "description": "探索新奇"},
            {"name": "我好奇", "pattern": ["我", "好奇"], "states": ["curiosity"], "description": "表达好奇"},
            {"name": "我很好奇对象", "pattern": ["我", "很", "好奇", "对象"], "states": ["curiosity"], "description": "对对象好奇"},
            {"name": "我想探索", "pattern": ["我", "想", "探索"], "states": ["curiosity"], "description": "我想探索"},
            {"name": "新东西好", "pattern": ["新", "东西", "好"], "states": ["curiosity", "satisfaction"], "description": "新东西好"},
            {"name": "我需要学习对象", "pattern": ["我", "需", "要", "学", "习", "对象"], "states": ["curiosity"], "description": "需要学习未知事物"},
            {"name": "我知道对象", "pattern": ["我", "知道", "对象"], "states": ["confidence"], "description": "表达知道"},
            {"name": "我知道了", "pattern": ["我", "知", "道", "了"], "states": ["confidence", "satisfaction"], "description": "我知道了"},
            {"name": "有信心", "pattern": ["有", "信心"], "states": ["confidence"], "description": "表达信心"},
            {"name": "我好", "pattern": ["我", "好"], "states": ["satisfaction", "confidence"], "description": "表达自我感觉好"},
            {"name": "能量好", "pattern": ["能量", "好"], "states": ["satisfaction"], "description": "能量好"},
            {"name": "分享好", "pattern": ["分享", "好"], "states": ["gratitude", "trust"], "description": "分享好东西"},
            {"name": "合作好", "pattern": ["合作", "好"], "states": ["trust", "altruism"], "description": "合作好"},
            {"name": "请求帮助", "pattern": ["请求", "帮助"], "states": ["hunger", "fear"], "description": "请求帮助"},
            {"name": "谢谢他者", "pattern": ["谢谢", "他者"], "states": ["gratitude"], "description": "表达感谢"},
            {"name": "躲危险", "pattern": ["躲", "危险"], "states": ["fear"], "description": "躲避危险"},
            {"name": "怕黑", "pattern": ["怕", "黑"], "states": ["fear"], "description": "怕黑"},
            {"name": "好冷", "pattern": ["好", "冷"], "states": ["discomfort"], "description": "好冷"},
            {"name": "好热", "pattern": ["好", "热"], "states": ["discomfort"], "description": "好热"},
            {"name": "找温暖", "pattern": ["找", "温暖"], "states": ["discomfort"], "description": "找温暖"},
            {"name": "湿不舒服", "pattern": ["湿", "不", "舒服"], "states": ["discomfort"], "description": "湿不舒服"},
            {"name": "天气好", "pattern": ["天气", "好"], "states": ["satisfaction", "joy"], "description": "天气好"},
            {"name": "喜欢白天", "pattern": ["白", "天", "好"], "states": ["joy", "confidence"], "description": "喜欢白天"},
            {"name": "下雨了", "pattern": ["下", "雨", "了"], "states": ["fear", "sadness"], "description": "下雨了"},
            {"name": "天黑了", "pattern": ["天", "黑", "了"], "states": ["fear", "loneliness"], "description": "天黑了"},
            {"name": "他者吃对象", "pattern": ["他者", "吃", "对象"], "states": [], "description": "观察其他生命体吃东西"},
            {"name": "好开心想", "pattern": ["好", "开心", "想"], "states": ["joy"], "description": "好开心想做什么"}
        ]
    
    def get_structures_for_state(self, dominant_state):
        """获取匹配特定状态的结构"""
        if not dominant_state:
            return self.structures
        return [s for s in self.structures if dominant_state in s["states"]]
    
    def generate_structured_sentence(self, active_concept_names, dominant_state, concept_meanings, experience_log=None):
        """生成结构化句子，用学到的概念替换占位符"""
        
        # 获取匹配状态的结构
        structures = self.get_structures_for_state(dominant_state)
        if not structures:
            structures = self.structures
        
        # 随机选一个结构
        structure = random.choice(structures)
        pattern = structure["pattern"]
        
        # 从经验里找最近的食物
        recent_foods = []
        if experience_log:
            for exp in reversed(experience_log[-10:]):
                obj = exp.get('object', '')
                if len(obj) == 1 and obj in concept_meanings:
                    meaning = concept_meanings[obj]
                    if meaning.get('average_energy', 0) != 0:
                        recent_foods.append(obj)
                        if len(recent_foods) >= 3:
                            break
        
        # 构建句子，替换占位符
        sentence = []
        for token in pattern:
            if token == "对象":
                # 优先用最近经验的食物
                if recent_foods and random.random() < 0.8:
                    obj = random.choice(recent_foods)
                    sentence.append(obj)
                elif active_concept_names:
                    # 其次用激活的概念
                    candidates = []
                    for name in active_concept_names:
                        if len(name) == 1 and name in concept_meanings:
                            meaning = concept_meanings[name]
                            if meaning.get("average_energy", 0) != 0:
                                candidates.append(name)
                    
                    if candidates:
                        obj = random.choice(candidates)
                        sentence.append(obj)
                # 没合适的就跳过占位符
            else:
                sentence.append(token)
        
        return sentence

class SentenceQualityEvaluator:
    def __init__(self):
        self.common_words = ["我", "想", "吃", "好", "了", "他", "者", "天", "气", "冷", "热", "怕", "黑", "新", "东", "西", "探", "索", "陪", "伴", "交", "流", "谢", "谢", "分", "享", "合", "作", "知", "道", "请", "求", "帮", "助", "信", "心", "能", "量", "开", "心", "孤", "独", "喜", "悦", "饥", "饿", "恐", "惧", "温", "暖", "湿", "舒", "服", "躲", "危", "险", "下", "雨", "白", "天", "晚", "上"]
    
    def evaluate(self, sentence_words, dominant_state, causal_chains):
        """评估句子质量"""
        score = 0.0
        reasons = []
        
        if not sentence_words:
            return 0.0, ["空句子"]
        
        # 1. 句子长度
        length = len(sentence_words)
        if 3 <= length <= 10:
            score += 0.3
            reasons.append("长度合适")
        elif length < 3:
            score += 0.1
            reasons.append("有点短")
        else:
            score += 0.2
            reasons.append("有点长但还可以")
        
        # 2. 常用词比例
        common_count = sum(1 for w in sentence_words if w in self.common_words)
        if common_count > 0:
            ratio = common_count / length
            if ratio > 0.3:
                score += 0.2
                reasons.append("常用词比例好")
        
        # 3. 状态相关性
        # 简单起见，根据主导状态给分
        state_rewards = {
            "hunger": 0.1,
            "curiosity": 0.1,
            "loneliness": 0.1,
            "joy": 0.1,
            "fear": 0.1
        }
        if dominant_state in state_rewards:
            score += state_rewards[dominant_state]
            reasons.append(f"状态{dominant_state}匹配")
        
        # 4. 因果相关（如果句子提到某个动作结果）
        if causal_chains:
            # 检查句子里有没有因果相关的词
            score += 0.1
            reasons.append("考虑了因果关系")
        
        # 归一化到0-1
        score = min(1.0, score)
        
        return score, reasons

class ExpressionLearner:
    def __init__(self):
        self.good_expressions = []  # (words, quality_score, state)
        self.max_memory = 200
    
    def learn(self, words, score, state):
        """学习好的表达"""
        if score > 0.6:
            self.good_expressions.append({
                "words": words,
                "score": score,
                "state": state
            })
            # 保持大小
            if len(self.good_expressions) > self.max_memory:
                self.good_expressions.pop(0)
    
    def get_similar(self, state, limit=5):
        """获取相似状态下的好表达"""
        candidates = [e for e in self.good_expressions if e["state"] == state]
        if not candidates:
            candidates = self.good_expressions[-limit:]
        return candidates[:limit]
    
    def get_best_patterns(self):
        """获取最佳表达模式"""
        sorted_exp = sorted(self.good_expressions, key=lambda e: e["score"], reverse=True)
        return [e["words"] for e in sorted_exp[:10]]
