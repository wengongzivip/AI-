#!/usr/bin/env python3

class CausalReasoning:
    def __init__(self):
        self.causal_chains = {}
        self.observed_sequences = []
        self.predictions = {}
        self.confidence = {}
    
    def record_sequence(self, event_a, event_b, context=None):
        key = (event_a, event_b)
        if key not in self.causal_chains:
            self.causal_chains[key] = {
                'count': 0,
                'contexts': [],
                'confidence': 0.0
            }
        
        self.causal_chains[key]['count'] += 1
        if context:
            self.causal_chains[key]['contexts'].append(context)
        
        total = sum(c['count'] for c in self.causal_chains.values() 
                    if c['contexts'] and c['contexts'][0] == context)
        if total > 0:
            self.causal_chains[key]['confidence'] = self.causal_chains[key]['count'] / total
        
        self.observed_sequences.append({
            'cause': event_a,
            'effect': event_b,
            'context': context,
            'timestamp': len(self.observed_sequences)
        })
        
        if len(self.observed_sequences) > 100:
            self.observed_sequences.pop(0)
    
    def predict(self, current_event, context=None):
        predictions = []
        for (cause, effect), data in self.causal_chains.items():
            if cause == current_event and data['confidence'] > 0.5:
                if context is None or context in data['contexts']:
                    predictions.append({
                        'event': effect,
                        'confidence': data['confidence'],
                        'reasoning': f'{cause} 导致 {effect}'
                    })
        
        predictions.sort(key=lambda x: -x['confidence'])
        return predictions
    
    def get_causal_chain(self, event):
        chains = []
        for (cause, effect), data in self.causal_chains.items():
            if cause == event or effect == event:
                chains.append({
                    'from': cause,
                    'to': effect,
                    'confidence': data['confidence'],
                    'count': data['count']
                })
        return chains


class CrossContextTransfer:
    def __init__(self):
        self.situation_patterns = {}
        self.transferred_knowledge = []
    
    def abstract_pattern(self, experience, situation):
        pattern = {
            'situation_type': situation.get('type', 'unknown'),
            'key_features': situation.get('features', []),
            'outcome': experience.get('outcome'),
            'action': experience.get('action'),
            'result': experience.get('result'),
            'success': experience.get('success', False)
        }
        
        pattern_key = self._generate_pattern_key(situation)
        if pattern_key not in self.situation_patterns:
            self.situation_patterns[pattern_key] = []
        self.situation_patterns[pattern_key].append(pattern)
        
        return pattern
    
    def _generate_pattern_key(self, situation):
        features = sorted(situation.get('features', []))
        return f"{situation.get('type', 'unknown')}:{','.join(features[:3])}"
    
    def find_similar_situation(self, current_situation):
        current_key = self._generate_pattern_key(current_situation)
        
        best_match = None
        best_score = 0
        
        for pattern_key, patterns in self.situation_patterns.items():
            if pattern_key == current_key:
                continue
            
            current_features = set(current_situation.get('features', []))
            pattern_features = set()
            for p in patterns:
                pattern_features.update(p.get('key_features', []))
            
            if current_features and pattern_features:
                overlap = len(current_features & pattern_features)
                total = len(current_features | pattern_features)
                score = overlap / total if total > 0 else 0
                
                if score > best_score and score > 0.3:
                    best_score = score
                    best_match = {
                        'pattern_key': pattern_key,
                        'patterns': patterns,
                        'similarity': score
                    }
        
        return best_match
    
    def transfer_knowledge(self, current_situation, cell):
        similar = self.find_similar_situation(current_situation)
        if not similar:
            return None
        
        transferred = []
        for pattern in similar['patterns']:
            if pattern['success']:
                knowledge = {
                    'action': pattern['action'],
                    'outcome': pattern['outcome'],
                    'confidence': similar['similarity'],
                    'from_situation': similar['pattern_key']
                }
                transferred.append(knowledge)
                self.transferred_knowledge.append(knowledge)
        
        return transferred if transferred else None
    
    def get_action_recommendation(self, situation, cell):
        similar = self.find_similar_situation(situation)
        if not similar:
            return None
        
        successful_actions = [p for p in similar['patterns'] if p['success']]
        if not successful_actions:
            return None
        
        best = max(successful_actions, key=lambda x: x.get('count', 1))
        return {
            'action': best['action'],
            'outcome': best['outcome'],
            'confidence': similar['similarity'],
            'reasoning': f'在类似情境"{similar["pattern_key"]}"中成功过'
        }


class Metacognition:
    def __init__(self, cell_name):
        self.cell_name = cell_name
        self.known_concepts = set()
        self.unknown_concepts = set()
        self.knowledge_gaps = []
        self.learning_history = []
        self.self_assessment = {
            "confidence_level": 0.5,
            "accuracy_history": [],
            "predictions_made": 0,
            "predictions_correct": 0
        }
        self.beliefs_about_others = {}
        self.understanding_assessment = {}  # 对每个概念的理解程度评估
        self.experience_timeline = []    # 经验时间线
        self.understanding_evolution = {}  # 理解程度的演化历史
    
    def register_knowledge(self, concept, confidence=0.0):
        if confidence > 0.6:
            self.known_concepts.add(concept)
            if concept in self.unknown_concepts:
                self.unknown_concepts.remove(concept)
        elif confidence < 0.3:
            self.unknown_concepts.add(concept)
        
        # 记录理解评估
        if concept not in self.understanding_assessment:
            self.understanding_assessment[concept] = {
            "first_encountered": len(self.experience_timeline),
            "times_encountered": 1,
            "times_understood": confidence
        }
        else:
            self.understanding_assessment[concept]["times_encountered"] += 1
            self.understanding_assessment[concept]["times_understood"] = confidence
    
    def assess_knowledge_level(self, concept):
        if concept in self.known_concepts:
            return "known"
        elif concept in self.unknown_concepts:
            return "unknown"
        else:
            return "uncertain"
    
    def assess_understanding_depth(self, concept):
        """评估对概念的理解深度"""
        if concept not in self.understanding_assessment:
            return 0.0
        
        assessment = self.understanding_assessment[concept]
        times_encountered = assessment.get("times_encountered", 0)
        confidence = assessment.get("times_understood", 0.0)
        
        # 理解深度基于：遇到的次数 × 理解的置信度
        depth = min(1.0, times_encountered / 5.0) * confidence
        return depth
    
    def identify_knowledge_gap(self, needed_concept):
        if needed_concept not in self.known_concepts:
            gap = {
                "concept": needed_concept,
                "urgency": "high" if needed_concept in ["危险", "安全", "食物"] else "medium",
                "timestamp": len(self.learning_history),
                "understanding_depth": self.assess_understanding_depth(needed_concept)
            }
            self.knowledge_gaps.append(gap)
            if len(self.knowledge_gaps) > 20:
                self.knowledge_gaps.pop(0)
    
    def record_prediction(self, prediction, outcome, correct):
        self.self_assessment["predictions_made"] += 1
        if correct:
            self.self_assessment["predictions_correct"] += 1
        
        self.self_assessment["accuracy_history"].append({
            "prediction": prediction,
            "outcome": outcome,
            "correct": correct,
            "accuracy": self.self_assessment["predictions_correct"] / self.self_assessment["predictions_made"]
        })
        
        if len(self.self_assessment["accuracy_history"]) > 50:
            self.self_assessment["accuracy_history"].pop(0)
        
        self.self_assessment["confidence_level"] = (
            self.self_assessment["predictions_correct"] / self.self_assessment["predictions_made"]
            if self.self_assessment["predictions_made"] > 0 else 0.5
        )
        
        self.experience_timeline.append({
            "type": "prediction",
            "prediction": prediction,
            "outcome": outcome,
            "correct": correct,
            "timestamp": len(self.experience_timeline)
        })
    
    def record_experience(self, experience_type, concept, details=None):
        """记录经验记录到时间线"""
        exp = {
            "type": experience_type,
            "concept": concept,
            "details": details,
            "timestamp": len(self.experience_timeline)
        }
        self.experience_timeline.append(exp)
        
        # 更新理解演化
        if concept not in self.understanding_evolution:
            self.understanding_evolution[concept] = []
        
        current_depth = self.assess_understanding_depth(concept)
        self.understanding_evolution[concept].append({
            "depth": current_depth,
            "timestamp": len(self.experience_timeline)
        })
        
        if len(self.understanding_evolution[concept]) > 10:
            self.understanding_evolution[concept].pop(0)
    
    def know_what_knows(self):
        return {
            "known": list(self.known_concepts),
            "unknown": list(self.unknown_concepts),
            "gaps": self.knowledge_gaps[-5:],
            "confidence": self.self_assessment["confidence_level"],
            "accuracy": self.self_assessment["predictions_correct"] / self.self_assessment["predictions_made"]
            if self.self_assessment["predictions_made"] > 0 else 0,
            "total_experiences": len(self.experience_timeline),
            "concepts_assessed": len(self.understanding_assessment)
        }
    
    def express_understanding(self, concept):
        level = self.assess_knowledge_level(concept)
        depth = self.assess_understanding_depth(concept)
        
        if level == "known":
            if depth > 0.8:
                return f"我很了解{concept}"
            elif depth > 0.5:
                return f"我知道{concept}是什么意思"
            else:
                return f"我对{concept}有一点了解"
        elif level == "unknown":
            return f"我不知道{concept}是什么意思，需要学习"
        else:
            return f"我不太确定{concept}是什么意思"
    
    def update_belief_about(self, other_cell_name, belief_type, value):
        if other_cell_name not in self.beliefs_about_others:
            self.beliefs_about_others[other_cell_name] = {}
        self.beliefs_about_others[other_cell_name][belief_type] = value
    
    def get_beliefs_about(self, other_cell_name):
        return self.beliefs_about_others.get(other_cell_name, {})
    
    def reflect_on_understanding(self):
        """反思自己的理解，生成能用来表达的概念"""
        reflections = []
        
        # 检查知识缺口
        urgent_gaps = [g for g in self.knowledge_gaps if g["urgency"] == "high"]
        if urgent_gaps:
            gap = urgent_gaps[-1]
            reflections.append(f"我需要学习{gap['concept']}")
        
        # 检查最近的成功
        if self.experience_timeline[-5:]:
            recent = self.experience_timeline[-1]
            if recent["type"] == "prediction":
                if recent["correct"]:
                    reflections.append("我刚才猜对了！")
                else:
                    reflections.append("我刚才猜错了，需要改进")
        
        return reflections
