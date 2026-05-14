#!/usr/bin/env python3

WORLD_KNOWLEDGE = {
    '雨': {
        'temperature': 'cold',
        'wetness': 'high',
        'danger': 'low',
        'effect': 'moisture',
        'on_ground': '水',
        'on_body': '湿',
        'description': '从天空落下的水珠，凉的，会让物体变湿'
    },
    '水': {
        'temperature': 'cold',
        'wetness': 'high',
        'danger': 'low',
        'effect': 'moisture',
        'description': '液态的，无色无味，生命体需要水'
    },
    '火': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'burn',
        'description': '热的，会燃烧物体，触摸会烫伤，需要谨慎'
    },
    '热': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'burn',
        'description': '温度高，会让人感到烫'
    },
    '凉': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'cool',
        'description': '温度低，让人感到凉爽'
    },
    '温度': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'sense',
        'description': '物体冷热的程度'
    },
    '湿': {
        'temperature': 'neutral',
        'wetness': 'high',
        'danger': 'low',
        'effect': 'moisture',
        'description': '含有水分的感觉'
    },
    '干': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'dry',
        'description': '没有水分'
    },
    '燃烧': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'destroy',
        'description': '物体被火烤焦，损坏'
    },
    '烫': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'pain',
        'description': '温度很高，接触会疼痛'
    },
    '太阳': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'light',
        'description': '天上的光源，温暖，照亮世界'
    },
    '月亮': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'light',
        'description': '夜间的光源，凉爽'
    },
    '星星': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'light',
        'description': '夜空中闪烁的光点'
    },
    '风': {
        'temperature': 'cold',
        'wetness': 'low',
        'danger': 'low',
        'effect': 'move',
        'description': '流动的空气，凉的，能吹动物体'
    },
    '云': {
        'temperature': 'neutral',
        'wetness': 'medium',
        'danger': 'low',
        'effect': 'shade',
        'description': '天上的白色物体，可以遮蔽阳光'
    },
    '雪': {
        'temperature': 'cold',
        'wetness': 'high',
        'danger': 'low',
        'effect': 'cold_moisture',
        'description': '冰冻的水珠，从天空落下，凉的'
    },
    '冰': {
        'temperature': 'cold',
        'wetness': 'high',
        'danger': 'medium',
        'effect': 'freeze',
        'description': '冻结的水，硬而凉'
    },
    '土地': {
        'temperature': 'neutral',
        'wetness': 'low',
        'danger': 'low',
        'effect': 'support',
        'description': '地面上承载万物的固体'
    },
    '石头': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'hard',
        'description': '硬的固体，不可食用'
    },
    '树': {
        'temperature': 'neutral',
        'wetness': 'low',
        'danger': 'low',
        'effect': 'grow',
        'description': '生长的植物，有枝叶'
    },
    '花': {
        'temperature': 'neutral',
        'wetness': 'low',
        'danger': 'low',
        'effect': 'beauty',
        'description': '美丽的植物部分'
    },
    '草': {
        'temperature': 'neutral',
        'wetness': 'low',
        'danger': 'low',
        'effect': 'soft',
        'description': '地面上柔软的绿色植物'
    },
    '动物': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'meat',
        'description': '会移动的生命，可以提供食物'
    },
    '鸟': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'fly',
        'description': '会飞的动物'
    },
    '鱼': {
        'temperature': 'cold',
        'wetness': 'high',
        'danger': 'low',
        'effect': 'food',
        'description': '水中的动物，可以食用'
    },
    '虫': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'small',
        'description': '小型的动物'
    },
    '光': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'see',
        'description': '让人能看见东西'
    },
    '暗': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'blind',
        'description': '没有光，看不见东西'
    },
    '声音': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'hear',
        'description': '空气振动，可以听到'
    },
    '安静': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'peace',
        'description': '没有声音，很安静'
    },
    '饥饿': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'need_food',
        'description': '需要吃东西的感觉'
    },
    '口渴': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'need_water',
        'description': '需要喝水的感觉'
    },
    '疼痛': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'warning',
        'description': '身体受伤的信号'
    },
    '快乐': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'good',
        'description': '愉快的感觉'
    },
    '悲伤': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'bad',
        'description': '难过的感觉'
    },
    '害怕': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'danger',
        'description': '遇到危险的感觉'
    },
    '安全': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'none',
        'effect': 'peace',
        'description': '没有危险的感觉'
    },
    '危险': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'warning',
        'description': '可能受伤的感觉'
    },
    '朋友': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'trust',
        'description': '可以信任的人'
    },
    '敌人': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'attack',
        'description': '会伤害自己的'
    },
    '家': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'none',
        'effect': 'safe',
        'description': '安全的地方'
    },
    '外面': {
        'temperature': 'neutral',
        'wetness': 'varies',
        'danger': 'medium',
        'effect': 'expose',
        'description': '不安全的地方'
    },
    '高': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'fall',
        'description': '在上面的位置'
    },
    '低': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'ground',
        'description': '在下面的位置'
    },
    '快': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'speed',
        'description': '速度很快'
    },
    '慢': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'speed',
        'description': '速度很慢'
    },
    '大': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'varies',
        'effect': 'size',
        'description': '体积大'
    },
    '小': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'size',
        'description': '体积小'
    },
    '重': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'pressure',
        'description': '重量大'
    },
    '轻': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'float',
        'description': '重量小'
    },
    '新': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'curiosity',
        'description': '从未见过的东西'
    },
    '旧': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'familiar',
        'description': '见过很久的东西'
    },
    '好': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'positive',
        'description': '对自己有利的'
    },
    '坏': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'negative',
        'description': '对自己有害的'
    },
    '美': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'pleasure',
        'description': '让人愉快的感觉'
    },
    '丑': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'disgust',
        'description': '让人不舒服的感觉'
    },
    '香': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'appetite',
        'description': '好闻的味道'
    },
    '臭': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'reject',
        'description': '难闻的味道'
    },
    '甜': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'like',
        'description': '好吃的味道'
    },
    '苦': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'dislike',
        'description': '不好吃的味道'
    },
    '酸': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'face',
        'description': '刺激的味道'
    },
    '辣': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'burn_mouth',
        'description': '刺激口腔的味道'
    },
    '硬': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'pressure',
        'description': '不容易变形的'
    },
    '软': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'compress',
        'description': '容易变形的'
    },
    '光滑': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'slip',
        'description': '表面平整的'
    },
    '粗糙': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'grip',
        'description': '表面不平整的'
    },
    '深': {
        'temperature': 'neutral',
        'wetness': 'varies',
        'danger': 'high',
        'effect': 'fall_in',
        'description': '很往下'
    },
    '浅': {
        'temperature': 'neutral',
        'wetness': 'varies',
        'danger': 'low',
        'effect': 'wade',
        'description': '不太往下'
    },
    '远': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'travel',
        'description': '距离很长的'
    },
    '近': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'reach',
        'description': '距离很短的'
    },
    '黑': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'dark',
        'description': '黑暗的颜色'
    },
    '白': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'bright',
        'description': '明亮的颜色'
    },
    '红': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'alert',
        'description': '鲜艳的颜色'
    },
    '蓝': {
        'temperature': 'cold',
        'wetness': 'high',
        'danger': 'low',
        'effect': 'calm',
        'description': '冷静的颜色'
    },
    '绿': {
        'temperature': 'neutral',
        'wetness': 'medium',
        'danger': 'low',
        'effect': 'nature',
        'description': '自然的颜色'
    },
    '黄': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'warning',
        'description': '明亮的颜色'
    },
    '圆': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'roll',
        'description': '圆形的形状'
    },
    '方': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'stable',
        'description': '方形的形状'
    },
    '长': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'reach',
        'description': '长度大的'
    },
    '短': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'compact',
        'description': '长度小的'
    },
    '生命': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'alive',
        'description': '活着的东西'
    },
    '死亡': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'end',
        'description': '生命结束'
    },
    '时间': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'pass',
        'description': '流逝的感觉'
    },
    '空间': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'exist',
        'description': '存在的地方'
    },
    '学习': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'know',
        'description': '获取知识的过程'
    },
    '忘记': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'lose',
        'description': '失去记忆'
    },
    '记得': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'keep',
        'description': '保持记忆'
    },
    '思考': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'brain',
        'description': '用脑子想'
    },
    '做梦': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'imagine',
        'description': '睡眠中的想象'
    },
    '醒来': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'aware',
        'description': '从睡梦中清醒'
    },
    '睡觉': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'rest',
        'description': '休息的状态'
    },
    '跑': {
        'temperature': 'hot',
        'wetness': 'medium',
        'danger': 'medium',
        'effect': 'fast_move',
        'description': '快速移动'
    },
    '走': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'slow_move',
        'description': '慢速移动'
    },
    '跳': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'up_move',
        'description': '向上移动'
    },
    '飞': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'air_move',
        'description': '在空中移动'
    },
    '游': {
        'temperature': 'cold',
        'wetness': 'high',
        'danger': 'medium',
        'effect': 'water_move',
        'description': '在水中移动'
    },
    '爬': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'slow_move',
        'description': '慢慢移动'
    },
    '吃': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'varies',
        'effect': 'energy',
        'description': '获取能量的行为'
    },
    '喝': {
        'temperature': 'neutral',
        'wetness': 'high',
        'danger': 'low',
        'effect': 'water',
        'description': '获取水分的行为'
    },
    '呼吸': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'oxygen',
        'description': '获取空气的行为'
    },
    '说话': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'communicate',
        'description': '用声音交流'
    },
    '听': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'hear',
        'description': '接收声音'
    },
    '看': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'see',
        'description': '接收光线'
    },
    '闻': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'smell',
        'description': '接收气味'
    },
    '摸': {
        'temperature': 'neutral',
        'wetness': 'varies',
        'danger': 'varies',
        'effect': 'touch',
        'description': '接触物体'
    },
    '给': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'share',
        'description': '把自己的东西给别人'
    },
    '拿': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'hold',
        'description': '用手握住物体'
    },
    '扔': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'throw',
        'description': '把物体丢出去'
    },
    '打': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'hurt',
        'description': '伤害别人的行为'
    },
    '爱': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'like',
        'description': '很深的好感'
    },
    '恨': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'dislike',
        'description': '很深的厌恶'
    },
    '希望': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'want',
        'description': '期待好的结果'
    },
    '绝望': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'give_up',
        'description': '觉得没有希望'
    },
    '相信': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'trust',
        'description': '觉得对方说的是真的'
    },
    '怀疑': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'doubt',
        'description': '觉得对方说的可能是假的'
    },
    '知道': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'understand',
        'description': '了解某件事'
    },
    '不知道': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'unknowing',
        'description': '不了解某件事'
    },
    '懂': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'comprehend',
        'description': '理解某件事的意义'
    },
    '不懂': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'confused',
        'description': '不理解某件事的意义'
    },
    '真': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'real',
        'description': '实际存在的'
    },
    '假': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'fake',
        'description': '不存在的'
    },
    '开始': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'start',
        'description': '做某件事的开头'
    },
    '结束': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'end',
        'description': '做某件事的结尾'
    },
    '赢': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'success',
        'description': '获得胜利'
    },
    '输': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'failure',
        'description': '遭遇失败'
    },
    '生病': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'weak',
        'description': '身体不舒服'
    },
    '健康': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'strong',
        'description': '身体很好的状态'
    },
    '休息': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'recover',
        'description': '放松恢复体力'
    },
    '工作': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'produce',
        'description': '付出劳动'
    },
    '玩': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'happy',
        'description': '开心的活动'
    },
    '哭': {
        'temperature': 'cold',
        'wetness': 'high',
        'danger': 'low',
        'effect': 'sad',
        'description': '表达悲伤'
    },
    '笑': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'happy',
        'description': '表达开心'
    },
    '等待': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'patience',
        'description': '期待某件事发生'
    },
    '寻找': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'search',
        'description': '努力找到某样东西'
    },
    '发现': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'found',
        'description': '找到了某样东西'
    },
    '丢失': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'lost',
        'description': '找不到某样东西'
    },
    '保护': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'defend',
        'description': '不让东西受伤'
    },
    '伤害': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'hurt',
        'description': '让东西受伤'
    },
    '建造': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'create',
        'description': '制作某样东西'
    },
    '破坏': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'destroy',
        'description': '毁坏某样东西'
    },
    '干净': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'clean',
        'description': '没有脏东西'
    },
    '脏': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'dirty',
        'description': '有脏东西'
    },
    '满': {
        'temperature': 'neutral',
        'wetness': 'varies',
        'danger': 'low',
        'effect': 'full',
        'description': '容器装满了'
    },
    '空': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'empty',
        'description': '容器里什么都没有'
    },
    '强': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'powerful',
        'description': '力量很大'
    },
    '弱': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'weak',
        'description': '力量很小'
    },
    '勇敢': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'brave',
        'description': '不怕危险'
    },
    '胆小': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'fearful',
        'description': '害怕危险'
    },
    '聪明': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'smart',
        'description': '脑子很好用'
    },
    '笨': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'stupid',
        'description': '脑子不太好用'
    },
    '忙碌': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'busy',
        'description': '有很多事要做'
    },
    '空闲': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'free',
        'description': '没有事要做'
    },
    '拥挤': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'crowded',
        'description': '很多人在一起'
    },
    '吵': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'noise',
        'description': '很多声音'
    },
    '简单': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'easy',
        'description': '不复杂'
    },
    '复杂': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'hard',
        'description': '很复杂'
    },
    '重要': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'key',
        'description': '很关键'
    },
    '努力': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'hardwork',
        'description': '认真做事'
    },
    '懒惰': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'lazy',
        'description': '不想做事'
    },
    '骄傲': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'proud',
        'description': '觉得自己很厉害'
    },
    '自私': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'selfish',
        'description': '只顾自己'
    },
    '大方': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'generous',
        'description': '愿意分享'
    },
    '诚实': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'honest',
        'description': '说真话'
    },
    '撒谎': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'lie',
        'description': '说假话'
    },
    '守信用': {
        'temperature': 'warm',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'keep_promise',
        'description': '说到做到'
    },
    '不守信用': {
        'temperature': 'cold',
        'wetness': 'none',
        'danger': 'high',
        'effect': 'break_promise',
        'description': '说到做不到'
    },
    '浪费': {
        'temperature': 'hot',
        'wetness': 'none',
        'danger': 'medium',
        'effect': 'waste',
        'description': '无意义地消耗'
    },
    '节约': {
        'temperature': 'neutral',
        'wetness': 'none',
        'danger': 'low',
        'effect': 'save',
        'description': '节省使用'
    }
}

def get_concept_knowledge(word):
    return WORLD_KNOWLEDGE.get(word, None)

def get_all_concepts():
    return list(WORLD_KNOWLEDGE.keys())

CAUSAL_RELATIONSHIPS = {
    '火_靠近': {'effect': '烫伤', 'probability': 0.9, 'description': '靠近火会被烫'},
    '火_触摸': {'effect': '燃烧', 'probability': 0.95, 'description': '触摸火会被烧伤'},
    '雨_淋': {'effect': '湿', 'probability': 1.0, 'description': '淋雨会变湿'},
    '水_喝': {'effect': '解渴', 'probability': 1.0, 'description': '喝水可以解渴'},
    '食物_吃': {'effect': '饱', 'probability': 0.9, 'description': '吃东西会饱'},
    '坏食物_吃': {'effect': '生病', 'probability': 0.85, 'description': '吃坏的食物会生病'},
    '毒物_吃': {'effect': '死亡', 'probability': 0.95, 'description': '吃毒物会死亡'},
    '分享_食物': {'effect': '信任增加', 'probability': 0.8, 'description': '分享食物会增加信任'},
    '抢夺_食物': {'effect': '敌意', 'probability': 0.9, 'description': '抢夺食物会产生敌意'},
    '帮助_他者': {'effect': '友谊', 'probability': 0.75, 'description': '帮助他人会建立友谊'},
    '欺骗_他者': {'effect': '信任破裂', 'probability': 0.95, 'description': '欺骗会导致信任破裂'},
    '饥饿_持续': {'effect': '虚弱', 'probability': 0.9, 'description': '持续饥饿会变得虚弱'},
    '锻炼_身体': {'effect': '变强', 'probability': 0.8, 'description': '锻炼会让身体变强'},
    '休息_充分': {'effect': '恢复', 'probability': 0.9, 'description': '充分休息会恢复体力'},
    '学习_知识': {'effect': '聪明', 'probability': 0.85, 'description': '学习知识会变聪明'},
    '孤独_长期': {'effect': '悲伤', 'probability': 0.85, 'description': '长期孤独会导致悲伤'},
    '陪伴_他人': {'effect': '快乐', 'probability': 0.8, 'description': '有陪伴会感到快乐'},
    '成功_完成': {'effect': '自信', 'probability': 0.85, 'description': '成功完成会增强自信'},
    '失败_经历': {'effect': '沮丧', 'probability': 0.8, 'description': '经历失败会导致沮丧'},
    '危险_逃避': {'effect': '安全', 'probability': 0.9, 'description': '逃避危险会获得安全'},
    '新环境_探索': {'effect': '发现', 'probability': 0.85, 'description': '探索新环境会有发现'},
    '黑暗_中': {'effect': '恐惧', 'probability': 0.7, 'description': '在黑暗中会感到恐惧'},
    '光明_中': {'effect': '安心', 'probability': 0.8, 'description': '在光明中会感到安心'},
    '信任_给予': {'effect': '被信任', 'probability': 0.85, 'description': '给予信任会被信任'},
    '承诺_兑现': {'effect': '信任', 'probability': 0.9, 'description': '兑现承诺会建立信任'},
    '承诺_违背': {'effect': '不信任', 'probability': 0.95, 'description': '违背承诺会失去信任'},
    '赞美_接受': {'effect': '开心', 'probability': 0.85, 'description': '接受赞美会开心'},
    '批评_接受': {'effect': '难过', 'probability': 0.75, 'description': '接受批评会难过'},
    '竞争_胜利': {'effect': '骄傲', 'probability': 0.85, 'description': '竞争胜利会感到骄傲'},
    '竞争_失败': {'effect': '嫉妒', 'probability': 0.8, 'description': '竞争失败会感到嫉妒'},
    '原谅_他者': {'effect': '和解', 'probability': 0.8, 'description': '原谅他人会和解'},
    '记仇_长期': {'effect': '痛苦', 'probability': 0.85, 'description': '长期记仇会痛苦'},
    '感恩_表达': {'effect': '友谊加深', 'probability': 0.85, 'description': '表达感恩会加深友谊'},
    '道歉_真诚': {'effect': '原谅', 'probability': 0.8, 'description': '真诚道歉会获得原谅'},
}

SITUATION_TYPES = {
    '危险': {'features': ['火', '毒物', '敌人', '高处'], 'urgency': 'high'},
    '安全': {'features': ['家', '朋友', '低处', '光明'], 'urgency': 'low'},
    '社交': {'features': ['他者', '陪伴', '交流'], 'urgency': 'medium'},
    '探索': {'features': ['新', '未知', '好奇'], 'urgency': 'medium'},
    '生存': {'features': ['饥饿', '口渴', '能量'], 'urgency': 'high'},
    '情感': {'features': ['快乐', '悲伤', '恐惧', '愤怒'], 'urgency': 'medium'},
}

def get_causal_effect(cause):
    effects = []
    for key, value in CAUSAL_RELATIONSHIPS.items():
        if key.startswith(cause):
            effects.append({
                'cause': key.split('_')[0],
                'effect': value['effect'],
                'probability': value['probability'],
                'description': value['description']
            })
    return effects

def initialize_knowledge_for_cell(cell):
    for word, attrs in WORLD_KNOWLEDGE.items():
        if word in cell.concepts:
            cell.concept_meanings[word] = {
                'temperature': attrs.get('temperature', 'neutral'),
                'wetness': attrs.get('wetness', 'none'),
                'danger': attrs.get('danger', 'low'),
                'effect': attrs.get('effect', 'none'),
                'description': attrs.get('description', ''),
                'times_experienced': 0,
                'total_energy_change': 0,
                'average_energy': 0,
                'is_good': attrs.get('danger', 'low') in ['low', 'none'] and attrs.get('temperature') != 'hot',
                'causes': [],
                'effects': []
            }
    
    # 补充食物单字
    extra_food_words = {
        '果': {'danger': 'low', 'is_good': True, 'average_energy': 30},
        '晶': {'danger': 'low', 'is_good': True, 'average_energy': 50},
        '蘑': {'danger': 'low', 'is_good': False, 'average_energy': -35},
        '菇': {'danger': 'low', 'is_good': True, 'average_energy': 25},
        '莓': {'danger': 'low', 'is_good': True, 'average_energy': 18},
        '毒': {'danger': 'high', 'is_good': False, 'average_energy': -20},
        '肉': {'danger': 'low', 'is_good': True, 'average_energy': 60},
        '水': {'danger': 'low', 'is_good': True, 'average_energy': 10},
        '金': {'danger': 'low', 'is_good': True, 'average_energy': 70},
        '石': {'danger': 'low', 'is_good': False, 'average_energy': -15},
        '奇': {'danger': 'low', 'is_good': True, 'average_energy': 35},
        '花': {'danger': 'low', 'is_good': True, 'average_energy': 8},
        '鱼': {'danger': 'low', 'is_good': True, 'average_energy': 40},
        '蜜': {'danger': 'low', 'is_good': True, 'average_energy': 45},
        '饼': {'danger': 'low', 'is_good': True, 'average_energy': 35},
        '酪': {'danger': 'low', 'is_good': True, 'average_energy': 38},
        '萝': {'danger': 'low', 'is_good': True, 'average_energy': 22},
        '蕉': {'danger': 'low', 'is_good': True, 'average_energy': 28},
        '桃': {'danger': 'low', 'is_good': True, 'average_energy': 32},
        '糕': {'danger': 'low', 'is_good': True, 'average_energy': 55},
        '酒': {'danger': 'low', 'is_good': True, 'average_energy': 40},
        '巧': {'danger': 'low', 'is_good': True, 'average_energy': 42},
        '冰': {'danger': 'low', 'is_good': True, 'average_energy': 35},
        '刺': {'danger': 'medium', 'is_good': False, 'average_energy': -10},
        '宝': {'danger': 'low', 'is_good': True, 'average_energy': 65}
    }
    
    for word, attrs in extra_food_words.items():
        if word in cell.concepts and word not in cell.concept_meanings:
            cell.concept_meanings[word] = {
                'temperature': 'neutral',
                'wetness': 'none',
                'danger': attrs.get('danger', 'low'),
                'effect': 'food',
                'description': '',
                'times_experienced': 0,
                'total_energy_change': 0,
                'average_energy': attrs.get('average_energy', 0),
                'is_good': attrs.get('is_good', True),
                'causes': [],
                'effects': []
            }
    
    for cause_key, effect_info in CAUSAL_RELATIONSHIPS.items():
        cause = cause_key.split('_')[0]
        effect = effect_info['effect']
        
        if cause in cell.concepts and cause in cell.concept_meanings:
            cell.concept_meanings[cause]['causes'].append({
                'trigger': cause_key,
                'effect': effect,
                'probability': effect_info['probability']
            })
        
        if effect in cell.concepts and effect in cell.concept_meanings:
            cell.concept_meanings[effect]['effects'].append({
                'from': cause_key,
                'probability': effect_info['probability']
            })

def get_environmental_effects(weather, time_of_day, temperature):
    """获取环境对智能体的影响"""
    effects = []
    
    if weather == 'rain':
        effects.append({
            'concept': '湿',
            'type': 'status',
            'intensity': 0.8,
            'energy_change': -5,
            'concepts_affected': ['湿', '冷']
        })
    
    if temperature < 10:
        effects.append({
            'concept': '冷',
            'type': 'temperature',
            'intensity': 0.7,
            'energy_change': -10,
            'concepts_affected': ['冷', '颤抖']
        })
    elif temperature > 30:
        effects.append({
            'concept': '热',
            'type': 'temperature',
            'intensity': 0.6,
            'energy_change': -8,
            'concepts_affected': ['热', '渴']
        })
    
    if time_of_day == 'night':
        effects.append({
            'concept': '黑',
            'type': 'light',
            'intensity': 0.5,
            'energy_change': -3,
            'concepts_affected': ['黑暗', '孤独']
        })
    
    return effects
