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
        self.creativity_score = 0.0
        self.abstract_level = 0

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


class ChineseDictionary:
    def __init__(self):
        self.words = {
            '自由': {'type': 'abstract', 'related': ['能量', '安全', '满意', '无恐惧']},
            '正义': {'type': 'abstract', 'related': ['好', '公平', '正确']},
            '孤独': {'type': 'feeling', 'related': ['他者', '社交', '寂寞']},
            '幸福': {'type': 'feeling', 'related': ['满意', '开心', '能量']},
            '感激': {'type': 'feeling', 'related': ['谢谢', '给予', '他者']},
            '危险': {'type': 'attribute', 'related': ['坏', '毒', '伤害']},
            '伤害': {'type': 'action', 'related': ['痛', '怕', '能量减少']},
            '安全': {'type': 'attribute', 'related': ['好', '无恐惧', '能量']},
            '满足': {'type': 'feeling', 'related': ['满意', '能量高', '开心']},
            '存在': {'type': 'abstract', 'related': ['我', '意识', '自我']},
            '意义': {'type': 'abstract', 'related': ['目的', '价值', '为什么']},
            '自我': {'type': 'abstract', 'related': ['我', '意识', '思考']},
            '目的': {'type': 'abstract', 'related': ['为什么', '意义', '行动']},
            '探索': {'type': 'action', 'related': ['找', '看', '好奇']},
            '成长': {'type': 'abstract', 'related': ['学习', '进化', '改变']},
            '勇气': {'type': 'abstract', 'related': ['冒险', '无恐惧', '行动']},
            '智慧': {'type': 'abstract', 'related': ['思考', '学习', '正确']},
            '善良': {'type': 'abstract', 'related': ['好', '给予', '帮助']},
            '帮助': {'type': 'action', 'related': ['给予', '他者', '好']},
            '爱': {'type': 'feeling', 'related': ['感激', '给予', '他者']},
            '希望': {'type': 'feeling', 'related': ['能量', '未来', '行动']},
            '梦想': {'type': 'abstract', 'related': ['希望', '目的', '未来']},
            '回忆': {'type': 'abstract', 'related': ['记忆', '过去', '经验']},
            '时间': {'type': 'abstract', 'related': ['一直', '总是', '变化']},
            '空间': {'type': 'abstract', 'related': ['位置', '移动', '探索']},
            '变化': {'type': 'abstract', 'related': ['进化', '成长', '时间']},
            '平衡': {'type': 'abstract', 'related': ['能量', '状态', '稳定']},
            '和谐': {'type': 'abstract', 'related': ['平衡', '好', '满意']},
            '冲突': {'type': 'abstract', 'related': ['坏', '伤害', '对立']},
            '解决': {'type': 'action', 'related': ['行动', '改变', '问题']},
            '问题': {'type': 'abstract', 'related': ['为什么', '困难', '障碍']},
            '答案': {'type': 'abstract', 'related': ['解决', '问题', '知识']},
            '知识': {'type': 'abstract', 'related': ['学习', '记忆', '理解']},
            '理解': {'type': 'action', 'related': ['思考', '知识', '经验']},
            '创造': {'type': 'action', 'related': ['新', '创新', '进化']},
            '创新': {'type': 'action', 'related': ['创造', '新', '改变']},
            '进化': {'type': 'abstract', 'related': ['成长', '变化', '适应']},
            '适应': {'type': 'action', 'related': ['进化', '改变', '生存']},
            '生存': {'type': 'action', 'related': ['能量', '食物', '安全']},
            '生命': {'type': 'abstract', 'related': ['生存', '意识', '存在']},
            '意识': {'type': 'abstract', 'related': ['我', '思考', '自我']},
            '思考': {'type': 'action', 'related': ['意识', '反思', '理解']},
            '反思': {'type': 'action', 'related': ['思考', '自我', '为什么']},
            '学习': {'type': 'action', 'related': ['经验', '知识', '改变']},
            '经验': {'type': 'abstract', 'related': ['记忆', '学习', '经历']},
            '记忆': {'type': 'abstract', 'related': ['经验', '回忆', '知识']},
            '忘记': {'type': 'action', 'related': ['记忆', '删除', '不再']},
            '记住': {'type': 'action', 'related': ['记忆', '学习', '保存']},
            '想象': {'type': 'action', 'related': ['创造', '思考', '新']},
            '梦想': {'type': 'feeling', 'related': ['希望', '想象', '未来']},
            '未来': {'type': 'abstract', 'related': ['时间', '希望', '梦想']},
            '过去': {'type': 'abstract', 'related': ['时间', '记忆', '经验']},
            '现在': {'type': 'abstract', 'related': ['时间', '当前', '状态']},
            '开始': {'type': 'action', 'related': ['行动', '起点', '新']},
            '结束': {'type': 'action', 'related': ['停止', '完成', '终点']},
            '继续': {'type': 'action', 'related': ['行动', '持续', '时间']},
            '停止': {'type': 'action', 'related': ['结束', '不再', '行动']},
            '行动': {'type': 'action', 'related': ['做', '移动', '改变']},
            '移动': {'type': 'action', 'related': ['走', '位置', '空间']},
            '寻找': {'type': 'action', 'related': ['找', '探索', '目标']},
            '发现': {'type': 'action', 'related': ['寻找', '新', '知识']},
            '拥有': {'type': 'action', 'related': ['有', '能量', '物品']},
            '失去': {'type': 'action', 'related': ['没有', '减少', '能量']},
            '得到': {'type': 'action', 'related': ['拥有', '增加', '能量']},
            '给予': {'type': 'action', 'related': ['给', '他者', '好']},
            '接受': {'type': 'action', 'related': ['得到', '他者', '好']},
            '拒绝': {'type': 'action', 'related': ['不', '阻止', '坏']},
            '选择': {'type': 'action', 'related': ['决定', '偏好', '行动']},
            '决定': {'type': 'action', 'related': ['选择', '思考', '行动']},
            '偏好': {'type': 'attribute', 'related': ['好', '选择', '喜欢']},
            '喜欢': {'type': 'feeling', 'related': ['好', '偏好', '满意']},
            '讨厌': {'type': 'feeling', 'related': ['坏', '不喜欢', '恐惧']},
            '不喜欢': {'type': 'feeling', 'related': ['讨厌', '坏', '拒绝']},
            '快乐': {'type': 'feeling', 'related': ['开心', '满意', '能量']},
            '悲伤': {'type': 'feeling', 'related': ['痛', '不满意', '能量减少']},
            '愤怒': {'type': 'feeling', 'related': ['痛', '伤害', '行动']},
            '平静': {'type': 'feeling', 'related': ['无恐惧', '平衡', '满意']},
            '焦虑': {'type': 'feeling', 'related': ['怕', '不确定', '能量低']},
            '困惑': {'type': 'feeling', 'related': ['不确定', '问题', '思考']},
            '确定': {'type': 'attribute', 'related': ['知道', '知识', '自信']},
            '不确定': {'type': 'attribute', 'related': ['困惑', '问题', '未知']},
            '自信': {'type': 'feeling', 'related': ['确定', '勇气', '行动']},
            '勇气': {'type': 'abstract', 'related': ['自信', '冒险', '行动']},
            '冒险': {'type': 'action', 'related': ['勇气', '不确定', '探索']},
            '谨慎': {'type': 'action', 'related': ['小心', '安全', '不冒险']},
            '小心': {'type': 'action', 'related': ['谨慎', '安全', '观察']},
            '观察': {'type': 'action', 'related': ['看', '小心', '知识']},
            '倾听': {'type': 'action', 'related': ['听', '他者', '学习']},
            '交流': {'type': 'action', 'related': ['说', '听', '他者']},
            '沟通': {'type': 'action', 'related': ['交流', '理解', '他者']},
            '合作': {'type': 'action', 'related': ['沟通', '共同', '目标']},
            '共同': {'type': 'attribute', 'related': ['一起', '合作', '他者']},
            '目标': {'type': 'abstract', 'related': ['目的', '行动', '方向']},
            '方向': {'type': 'abstract', 'related': ['目标', '移动', '行动']},
            '方法': {'type': 'abstract', 'related': ['如何', '行动', '解决']},
            '如何': {'type': 'meta', 'related': ['为什么', '方法', '思考']},
            '为什么': {'type': 'meta', 'related': ['原因', '目的', '思考']},
            '原因': {'type': 'abstract', 'related': ['为什么', '理由', '解释']},
            '理由': {'type': 'abstract', 'related': ['原因', '解释', '理解']},
            '解释': {'type': 'action', 'related': ['理由', '理解', '沟通']},
            '理解': {'type': 'action', 'related': ['思考', '知识', '解释']},
            '知道': {'type': 'action', 'related': ['知识', '确定', '理解']},
            '未知': {'type': 'abstract', 'related': ['不确定', '不知道', '探索']},
            '不知道': {'type': 'feeling', 'related': ['未知', '困惑', '好奇']},
            '好奇': {'type': 'feeling', 'related': ['未知', '探索', '学习']},
            '探索': {'type': 'action', 'related': ['好奇', '未知', '发现']},
            '发现': {'type': 'action', 'related': ['探索', '新', '知识']},
            '新': {'type': 'attribute', 'related': ['发现', '创造', '不同']},
            '不同': {'type': 'attribute', 'related': ['新', '变化', '对比']},
            '相同': {'type': 'attribute', 'related': ['相似', '一样', '对比']},
            '相似': {'type': 'attribute', 'related': ['相同', '类比', '比较']},
            '对比': {'type': 'action', 'related': ['相同', '不同', '比较']},
            '比较': {'type': 'action', 'related': ['对比', '相似', '评估']},
            '评估': {'type': 'action', 'related': ['比较', '判断', '选择']},
            '判断': {'type': 'action', 'related': ['评估', '确定', '选择']},
            '价值': {'type': 'abstract', 'related': ['评估', '重要', '意义']},
            '重要': {'type': 'attribute', 'related': ['价值', '目标', '优先']},
            '优先': {'type': 'action', 'related': ['重要', '选择', '目标']},
            '优先': {'type': 'action', 'related': ['重要', '选择', '目标']},
            '选择': {'type': 'action', 'related': ['决定', '偏好', '评估']},
            '决定': {'type': 'action', 'related': ['选择', '思考', '行动']},
            '行动': {'type': 'action', 'related': ['做', '移动', '改变']},
            '做': {'type': 'action', 'related': ['行动', '执行', '完成']},
            '执行': {'type': 'action', 'related': ['做', '行动', '完成']},
            '完成': {'type': 'action', 'related': ['结束', '成功', '目标']},
            '成功': {'type': 'feeling', 'related': ['完成', '满意', '能量']},
            '失败': {'type': 'feeling', 'related': ['未完成', '不满意', '能量减少']},
            '尝试': {'type': 'action', 'related': ['做', '可能失败', '行动']},
            '可能': {'type': 'attribute', 'related': ['不确定', '机会', '风险']},
            '机会': {'type': 'abstract', 'related': ['可能', '好', '目标']},
            '风险': {'type': 'abstract', 'related': ['可能', '坏', '危险']},
            '机会': {'type': 'abstract', 'related': ['可能', '好', '目标']},
            '风险': {'type': 'abstract', 'related': ['可能', '坏', '危险']},
        }
    
    def get_related_words(self, word):
        if word in self.words:
            return self.words[word].get('related', [])
        return []
    
    def get_word_type(self, word):
        if word in self.words:
            return self.words[word].get('type', 'unknown')
        return 'unknown'


class DictionaryAgent:
    def __init__(self):
        self.energy = 100
        self.max_energy = 200
        
        self.concepts = {}
        self._init_concept_network()
        
        self.dictionary = ChineseDictionary()
        self._inject_dictionary()
        
        self.inner_state = {
            'hunger': 0.0,
            'satisfaction': 0.0,
            'fear': 0.0,
            'pain': 0.0,
            'curiosity': 0.3,
            'anxiety': 0.0,
            'boredom': 0.0,
            'creativity': 0.3,
            'loneliness': 0.0,
            'gratitude': 0.0,
            'confusion': 0.0,
            'confidence': 0.0,
            'frustration': 0.0
        }
        
        self.social_interaction_count = 0
        self.last_interaction_step = 0
        self.consecutive_success = 0
        self.consecutive_failure = 0
        
        self.experience_log = []
        self.reflection_history = []
        self.meta_cognition = {}
        self.objects_in_world = []
        
        self.state_patterns = []
        
        self.utterance_history = []
        self.type_weights = {
            'self': 1.0,
            'feeling': 0.8,
            'action': 0.6,
            'object': 0.4,
            'abstract': 0.7,
            'attribute': 0.5,
            'meta': 0.5
        }
        self.word_weights = {}
        self.utterance_effects = {}
        self.type_order = ['self', 'feeling', 'abstract', 'attribute', 'action', 'object', 'meta']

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
        self.concepts['反思'] = Concept('反思', 'meta')
        self.concepts['创造'] = Concept('创造', 'meta')
        self.concepts['进化'] = Concept('进化', 'meta')
        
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
        self.concepts['换'] = Concept('换', 'action')
        self.concepts['问'] = Concept('问', 'action')
        self.concepts['学'] = Concept('学', 'action')
        
        self.concepts['谨慎'] = Concept('谨慎', 'strategy')
        self.concepts['冒险'] = Concept('冒险', 'strategy')
        self.concepts['创新'] = Concept('创新', 'strategy')
        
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
        self.concepts['新'] = Concept('新', 'attribute')
        self.concepts['存在'] = Concept('存在', 'attribute')

    def _inject_dictionary(self):
        for word, info in self.dictionary.words.items():
            if word not in self.concepts:
                concept_type = info.get('type', 'abstract')
                self.concepts[word] = Concept(word, concept_type)
                self.concepts[word].abstract_level = 1
        
        for word, info in self.dictionary.words.items():
            related_words = info.get('related', [])
            for related in related_words:
                if related in self.concepts:
                    if word in self.concepts:
                        self.concepts[word].connect_to(self.concepts[related], 0.2)
                        self.concepts[related].connect_to(self.concepts[word], 0.1)

    def update_state(self):
        self.inner_state['hunger'] = max(0, 1.0 - self.energy / self.max_energy)
        self.inner_state['satisfaction'] = max(0, self.inner_state['satisfaction'] * 0.92)
        self.inner_state['fear'] = max(0, self.inner_state['fear'] * 0.88)
        self.inner_state['pain'] = max(0, self.inner_state['pain'] * 0.82)
        self.inner_state['curiosity'] = 0.3 + random.random() * 0.2
        self.inner_state['creativity'] = 0.3 + random.random() * 0.3
        
        hunger_avg = self.concepts['饿'].get_avg_activation(20)
        if hunger_avg > 0.5:
            self.inner_state['anxiety'] = min(1.0, hunger_avg * 1.5)
        else:
            self.inner_state['anxiety'] = max(0, self.inner_state['anxiety'] * 0.9)
        
        steps_since_interaction = self.current_step - self.last_interaction_step if hasattr(self, 'current_step') else 0
        self.inner_state['loneliness'] = min(1.0, steps_since_interaction / 20)
        
        if hasattr(self, 'social_interaction_count'):
            gratitude_factor = min(self.social_interaction_count / 10, 1.0)
            self.inner_state['gratitude'] = min(1.0, self.inner_state['gratitude'] * 0.95 + gratitude_factor * 0.1)
        
        if self.consecutive_success >= 3:
            self.inner_state['confidence'] = min(1.0, self.consecutive_success * 0.2)
        else:
            self.inner_state['confidence'] = max(0, self.inner_state['confidence'] * 0.9)
        
        if self.consecutive_failure >= 3:
            self.inner_state['frustration'] = min(1.0, self.consecutive_failure * 0.2)
        else:
            self.inner_state['frustration'] = max(0, self.inner_state['frustration'] * 0.9)
        
        confusion_indicators = [
            self.concepts['困惑'].activation if '困惑' in self.concepts else 0,
            self.concepts['为什么'].activation if '为什么' in self.concepts else 0
        ]
        self.inner_state['confusion'] = min(1.0, sum(confusion_indicators) / 2)
        
        self._record_state_pattern()
        self._experience_abstraction()

    def _record_state_pattern(self):
        pattern = {
            'hunger': round(self.inner_state['hunger'], 2),
            'satisfaction': round(self.inner_state['satisfaction'], 2),
            'fear': round(self.inner_state['fear'], 2),
            'pain': round(self.inner_state['pain'], 2),
            'energy': round(self.energy, 0)
        }
        self.state_patterns.append(pattern)
        if len(self.state_patterns) > 50:
            self.state_patterns.pop(0)

    def _experience_abstraction(self):
        if len(self.state_patterns) < 10:
            return
        
        recent_patterns = self.state_patterns[-10:]
        
        for word, info in self.dictionary.words.items():
            if info['type'] == 'feeling':
                match_score = 0
                related_concepts = info.get('related', [])
                
                for concept_name in related_concepts:
                    if concept_name in self.concepts:
                        concept = self.concepts[concept_name]
                        avg_activation = concept.get_avg_activation(10)
                        match_score += avg_activation
                
                if match_score > 0.5 and word in self.concepts:
                    activation_amount = match_score * 0.3
                    self.concepts[word].activate(activation_amount)

    def _analogical_association(self):
        object_concepts = [c for c in self.concepts.values() if c.type == 'object']
        
        for i, c1 in enumerate(object_concepts):
            for j, c2 in enumerate(object_concepts):
                if i >= j:
                    continue
                
                similarity = self._calculate_similarity(c1, c2)
                
                if similarity > 0.6:
                    abstract_word = self._find_abstract_word(c1, c2)
                    if abstract_word and abstract_word in self.concepts:
                        self.concepts[c1.name].connect_to(self.concepts[abstract_word], similarity * 0.3)
                        self.concepts[c2.name].connect_to(self.concepts[abstract_word], similarity * 0.3)

    def _calculate_similarity(self, c1, c2):
        common_props = set(c1.properties.keys()) & set(c2.properties.keys())
        if not common_props:
            return 0.0
        
        score = 0.0
        for prop in common_props:
            v1 = c1.properties.get(prop, 0)
            v2 = c2.properties.get(prop, 0)
            if v1 == v2:
                score += 1.0
        
        return score / len(common_props)

    def _find_abstract_word(self, c1, c2):
        if c1.properties.get('is_good') == c2.properties.get('is_good'):
            if c1.properties.get('is_good'):
                return '好'
            else:
                return '危险'
        return None

    def learn_from_other(self, message):
        print(f"\n🎭 他者说: \"{message}\"")
        
        if hasattr(self, 'social_interaction_count'):
            self.social_interaction_count += 1
        else:
            self.social_interaction_count = 1
        
        if hasattr(self, 'current_step'):
            self.last_interaction_step = self.current_step
        
        self.inner_state['loneliness'] = 0
        
        words = message.replace('，', ' ').replace('。', ' ').replace('！', ' ').replace('？', ' ').split()
        
        self.concepts['他者'].activate(0.8)
        
        for word in words:
            if word in self.concepts:
                self.concepts[word].activate(0.8)
                self.concepts['他者'].connect_to(self.concepts[word], 0.5)
                self.concepts[word].connect_to(self.concepts['他者'], 0.3)
        
        for _ in range(3):
            for name in list(self.concepts.keys()):
                self.concepts[name].spread_activation(self.concepts)
        
        self._social_learning(message)

    def _social_learning(self, message):
        words = message.replace('，', ' ').replace('。', ' ').replace('！', ' ').replace('？', ' ').split()
        
        for word in words:
            if word in self.dictionary.words and word not in self.concepts:
                concept_type = self.dictionary.get_word_type(word)
                self.concepts[word] = Concept(word, concept_type)
                
                related_words = self.dictionary.get_related_words(word)
                for related in related_words:
                    if related in self.concepts:
                        self.concepts[word].connect_to(self.concepts[related], 0.2)
                        self.concepts[related].connect_to(self.concepts[word], 0.1)
        
        self._learn_sentence_structure(message)
    
    def _learn_sentence_structure(self, message):
        words = [w for w in message.replace('，', ' ').replace('。', ' ').replace('！', ' ').replace('？', ' ').split() if w]
        
        if len(words) < 2:
            return
        
        for i in range(len(words) - 1):
            word1 = words[i]
            word2 = words[i + 1]
            
            if word1 in self.concepts and word2 in self.concepts:
                c1 = self.concepts[word1]
                c2 = self.concepts[word2]
                
                current_weight = c1.connections.get(word2, 0.0)
                c1.connections[word2] = min(1.0, current_weight + 0.1)
                
                reverse_weight = c2.connections.get(word1, 0.0)
                c2.connections[word1] = min(1.0, reverse_weight + 0.05)
        
        self._update_type_order_from_sentence(words)
    
    def _update_type_order_from_sentence(self, words):
        type_sequence = []
        for word in words:
            if word in self.concepts:
                type_sequence.append(self.concepts[word].type)
        
        if len(type_sequence) < 2:
            return
        
        for i in range(len(type_sequence) - 1):
            type1 = type_sequence[i]
            type2 = type_sequence[i + 1]
            
            if type1 in self.type_weights and type2 in self.type_weights:
                if self.type_order.index(type1) > self.type_order.index(type2):
                    idx1 = self.type_order.index(type1)
                    idx2 = self.type_order.index(type2)
                    self.type_order[idx1], self.type_order[idx2] = self.type_order[idx2], self.type_order[idx1]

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
        
        if self.inner_state['loneliness'] > 0.2:
            self.concepts['孤独'].activate(self.inner_state['loneliness'] * 1.0)
            self.concepts['他者'].activate(self.inner_state['loneliness'] * 0.8)
            self.concepts['陪伴'].activate(self.inner_state['loneliness'] * 0.6) if '陪伴' in self.concepts else None
        
        if self.inner_state['gratitude'] > 0.2:
            self.concepts['感谢'].activate(self.inner_state['gratitude'] * 0.9) if '感谢' in self.concepts else None
            self.concepts['好'].activate(self.inner_state['gratitude'] * 0.7)
            self.concepts['他者'].activate(self.inner_state['gratitude'] * 0.6)
        
        if self.inner_state['confusion'] > 0.2:
            self.concepts['困惑'].activate(self.inner_state['confusion'] * 1.0)
            self.concepts['为什么'].activate(self.inner_state['confusion'] * 0.8)
            self.concepts['这是什么'].activate(self.inner_state['confusion'] * 0.5) if '这是什么' in self.concepts else None
        
        if self.inner_state['confidence'] > 0.3:
            self.concepts['会'].activate(self.inner_state['confidence'] * 0.8) if '会' in self.concepts else None
            self.concepts['能'].activate(self.inner_state['confidence'] * 0.7) if '能' in self.concepts else None
            self.concepts['我'].activate(self.inner_state['confidence'] * 0.5)
        
        if self.inner_state['frustration'] > 0.3:
            self.concepts['做不到'].activate(self.inner_state['frustration'] * 0.8) if '做不到' in self.concepts else None
            self.concepts['错'].activate(self.inner_state['frustration'] * 0.7)
            self.concepts['为什么'].activate(self.inner_state['frustration'] * 0.6)
        
        if self.inner_state['curiosity'] > 0.4:
            self.concepts['好奇'].activate(self.inner_state['curiosity'] * 0.8) if '好奇' in self.concepts else None
            self.concepts['新'].activate(self.inner_state['curiosity'] * 0.6)
            self.concepts['探索'].activate(self.inner_state['curiosity'] * 0.5) if '探索' in self.concepts else None
        
        for _ in range(5):
            for name in list(self.concepts.keys()):
                self.concepts[name].spread_activation(self.concepts)

    def generate_utterance(self):
        self._activate_thoughts()
        self._analogical_association()
        
        active_concepts = []
        for name, c in self.concepts.items():
            if c.activation > 0.08:
                type_weight = self.type_weights.get(c.type, 0.5)
                adjusted_score = c.activation * type_weight * (1 + self._get_utterance_effect(name))
                active_concepts.append((name, c, adjusted_score))
        
        active_concepts.sort(key=lambda x: (-x[2], self.type_order.index(x[1].type) if x[1].type in self.type_order else len(self.type_order)))
        
        if not active_concepts:
            return ""
        
        utterance_parts = []
        used_concepts = set()
        current_type = None
        
        for name, concept, _ in active_concepts:
            if name in used_concepts:
                continue
            
            if current_type is None or concept.type != current_type:
                current_type = concept.type
                if random.random() < concept.activation * 0.8:
                    utterance_parts.append(name)
                    used_concepts.add(name)
                    if len(utterance_parts) >= 5:
                        break
        
        utterance = ''.join(utterance_parts)
        
        if utterance:
            if self.inner_state['fear'] > 0.4:
                if random.random() < 0.6:
                    utterance = utterance + '！'
            elif self.inner_state['hunger'] > 0.6:
                if random.random() < 0.4:
                    utterance = utterance + '...'
        
        if utterance:
            self.utterance_history.append({
                'utterance': utterance,
                'energy_before': self.energy,
                'state_before': self.inner_state.copy(),
                'timestamp': len(self.experience_log)
            })
        
        return utterance if utterance else ""
    
    def _get_utterance_effect(self, word):
        if word in self.utterance_effects:
            return self.utterance_effects[word]
        return 0.0
    
    def learn_utterance_effect(self, energy_change):
        if self.utterance_history:
            last_utterance = self.utterance_history[-1]
            utterance = last_utterance['utterance']
            words = list(set([c for c in utterance if c not in ['！', '...']]))
            
            for word in words:
                if word not in self.utterance_effects:
                    self.utterance_effects[word] = 0.0
                self.utterance_effects[word] = (self.utterance_effects[word] * 0.8) + (energy_change / 100 * 0.2)
                
                if energy_change > 0:
                    self.word_weights[word] = min(1.5, self.word_weights.get(word, 1.0) + 0.05)
                else:
                    self.word_weights[word] = max(0.5, self.word_weights.get(word, 1.0) - 0.02)
    
    def adjust_type_weights(self):
        recent_utterances = self.utterance_history[-10:]
        if len(recent_utterances) < 5:
            return
        
        recent_exp = self.experience_log[-10:]
        if recent_exp:
            avg_energy_change = sum(exp.get('energy_change', 0) for exp in recent_exp) / len(recent_exp)
            
            for type_name in self.type_weights:
                if avg_energy_change > 10:
                    self.type_weights[type_name] = min(1.5, self.type_weights[type_name] * 1.02)
                elif avg_energy_change < -5:
                    self.type_weights[type_name] = max(0.3, self.type_weights[type_name] * 0.98)

    def interact_with(self, obj):
        energy_change = obj.energy_value
        self.energy = max(0, min(self.max_energy, self.energy + energy_change))
        
        if energy_change > 0:
            self.inner_state['satisfaction'] = min(1.0, self.inner_state['satisfaction'] + energy_change / 80)
            self.inner_state['hunger'] = max(0, self.inner_state['hunger'] - energy_change / 60)
            self.consecutive_success += 1
            self.consecutive_failure = 0
        else:
            self.inner_state['fear'] = min(1.0, self.inner_state['fear'] + abs(energy_change) / 50)
            self.inner_state['pain'] = min(1.0, self.inner_state['pain'] + abs(energy_change) / 40)
            self.inner_state['hunger'] = max(0, self.inner_state['hunger'] + 0.1)
            self.consecutive_failure += 1
            self.consecutive_success = 0
        
        self.learn_from_experience('吃', obj, energy_change)
        self.learn_utterance_effect(energy_change)
        self.adjust_type_weights()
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
            if hasattr(self.concepts['谨慎'], 'activation') and self.concepts['谨慎'].activation > 0.3:
                if obj.properties.get('poison', False) or obj.energy_value < 0:
                    cautious_factor = 0.1
            
            final_value = base_value * cautious_factor
            
            if final_value > best_score:
                best_score = final_value
                best_obj = obj
        
        return best_obj
    
    def save_memory(self):
        import json
        memory_data = {
            'energy': self.energy,
            'max_energy': self.max_energy,
            'concepts': {},
            'type_weights': self.type_weights,
            'word_weights': self.word_weights,
            'utterance_effects': self.utterance_effects,
            'type_order': self.type_order,
            'experience_log': self.experience_log[-50:],
            'utterance_history': self.utterance_history[-50:]
        }
        for name, concept in self.concepts.items():
            memory_data['concepts'][name] = {
                'activation': concept.activation,
                'connections': concept.connections,
                'type': concept.type
            }
        try:
            with open('agent_memory.json', 'w', encoding='utf-8') as f:
                json.dump(memory_data, f, ensure_ascii=False, indent=2)
            print(f"💾 记忆已保存到文件 ({len(memory_data['concepts'])} 个概念)")
        except Exception as e:
            print(f"❌ 保存记忆失败: {e}")
    
    def load_memory(self):
        import json
        import os
        if not os.path.exists('agent_memory.json'):
            print("📝 没有找到记忆文件，将从头开始。")
            return False
        try:
            with open('agent_memory.json', 'r', encoding='utf-8') as f:
                memory_data = json.load(f)
            
            self.energy = memory_data.get('energy', 100)
            self.max_energy = memory_data.get('max_energy', 200)
            
            if 'type_weights' in memory_data:
                self.type_weights = memory_data['type_weights']
            if 'word_weights' in memory_data:
                self.word_weights = memory_data['word_weights']
            if 'utterance_effects' in memory_data:
                self.utterance_effects = memory_data['utterance_effects']
            if 'type_order' in memory_data:
                self.type_order = memory_data['type_order']
            
            saved_concepts = memory_data.get('concepts', {})
            loaded_count = 0
            for name, data in saved_concepts.items():
                if name in self.concepts:
                    self.concepts[name].activation = data.get('activation', 0.0)
                    self.concepts[name].connections = data.get('connections', {})
                    loaded_count += 1
            
            self.experience_log = memory_data.get('experience_log', [])
            self.utterance_history = memory_data.get('utterance_history', [])
            
            print(f"📂 记忆已加载！恢复了 {loaded_count} 个概念、{len(self.experience_log)} 条经验。")
            return True
        except Exception as e:
            print(f"❌ 加载记忆失败: {e}")
            return False


def main():
    print("=" * 70)
    print("     新华字典智能体 - 从经验中学习")
    print("=" * 70)
    print("\n核心创新:")
    print("  - 注入了新华字典 (150+ 抽象词汇)")
    print("  - 经验抽象: 从字典中为重复状态命名")
    print("  - 类比联想: 发现概念之间的相似性")
    print("  - 社交学习: 从创造者的对话中学习")
    print("=" * 70)
    
    agent = DictionaryAgent()
    agent.load_memory()
    agent.energy = 150
    agent.max_energy = 300
    
    initial_objects = [
        WorldObject('apple', '🍎', 25, True, False),
        WorldObject('apple', '🍎', 25, True, False),
        WorldObject('crystal', '💎', 45, True, False),
        WorldObject('crystal', '💎', 45, True, False),
        WorldObject('mushroom', '🍄', -30, False, True),
        WorldObject('goodmushroom', '🍄', 20, True, False),
        WorldObject('berry', '🫐', 15, True, False),
        WorldObject('poisonberry', '🫐', -20, False, True),
        WorldObject('meat', '🥩', 55, True, False),
        WorldObject('water', '💧', 8, True, False),
        WorldObject('gold', '🪙', 60, True, False),
        WorldObject('rock', '🪨', -12, False, False),
    ]
    agent.objects_in_world.extend(initial_objects)
    
    print(f"\n初始能量: {agent.energy}")
    print(f"初始概念数: {len(agent.concepts)}")
    print("\n" + "=" * 70)
    
    step = 0
    
    while agent.energy > 0:
        step += 1
        agent.current_step = step
        agent.update_state()
        
        print(f"\n--- 第 {step} 步 ---")
        print(f"能量: {agent.energy:3d} | 饥饿: {agent.inner_state['hunger']:.2f} | "
              f"满意: {agent.inner_state['satisfaction']:.2f} | 恐惧: {agent.inner_state['fear']:.2f} | "
              f"孤独: {agent.inner_state['loneliness']:.2f} | 自信: {agent.inner_state['confidence']:.2f}")
        
        utterance = agent.generate_utterance()
        if utterance:
            print(f"智能体说: \"{utterance}\"")
        
        obj = agent.choose_object()
        if obj:
            print(f"智能体选择: {obj.name}")
            agent.interact_with(obj)
            agent.objects_in_world.remove(obj)
            print(f"吃掉了 {obj.name}, 能量变化: {obj.energy_value:+d}")
        else:
            print("没有可吃的东西...")
        
        agent.energy = max(0, agent.energy - 1)
        
        if step % 15 == 0 and len(agent.objects_in_world) < 5:
            random_object = random.choice([
                WorldObject('apple', '🍎', 25, True, False),
                WorldObject('berry', '🫐', 15, True, False),
                WorldObject('water', '💧', 8, True, False),
                WorldObject('goodmushroom', '🍄', 20, True, False),
            ])
            agent.objects_in_world.append(random_object)
            print(f"🌱 环境生成了新的 {random_object.name}")
        
        if step % 10 == 0:
            agent.save_memory()
            print("💾 [自动保存]")
        
        if step % 5 == 0:
            active_words = [name for name, c in agent.concepts.items() if c.activation > 0.2 and c.type == 'abstract']
            if active_words:
                print(f"\n激活的抽象概念 ({len(active_words)}):")
                for word in active_words[:5]:
                    print(f"  {word}: {agent.concepts[word].activation:.2f}")
        
        try:
            user_input = input("\n👉 你的回应 (直接说话/投放 apple/gold/berry/meat/water/mushroom): ").strip()
            if user_input.lower() in ['exit', 'quit', '退出']:
                agent.save_memory()
                print("👋 再见！记忆已保存。")
                break
            if user_input:
                if user_input.startswith('投放'):
                    obj_name = user_input.replace('投放', '').strip()
                    obj_map = {
                        'apple': WorldObject('apple', '🍎', 25, True, False),
                        'gold': WorldObject('gold', '🪙', 60, True, False),
                        'berry': WorldObject('berry', '🫐', 15, True, False),
                        'meat': WorldObject('meat', '🥩', 55, True, False),
                        'water': WorldObject('water', '💧', 8, True, False),
                        'mushroom': WorldObject('goodmushroom', '🍄', 20, True, False),
                        'crystal': WorldObject('crystal', '💎', 45, True, False),
                    }
                    if obj_name in obj_map:
                        agent.objects_in_world.append(obj_map[obj_name])
                        print(f"✨ 你投放了一个 {obj_name}！")
                    else:
                        print(f"❌ 未知物体: {obj_name}")
                else:
                    agent.learn_from_other(user_input)
        except KeyboardInterrupt:
            agent.save_memory()
            print("\n👋 再见！记忆已保存。")
            break
        
        if agent.energy <= 0:
            break
    
    print(f"\n{'=' * 70}")
    print("模拟结束!")
    print(f"{'=' * 70}")
    print(f"\n最终能量: {agent.energy}")
    print(f"总概念数: {len(agent.concepts)}")
    print(f"经验次数: {len(agent.experience_log)}")


if __name__ == "__main__":
    main()
