# -*- coding: utf-8 -*-
"""
阿尔法认知系统 - 词语解释技能

本模块实现了 WordExplainerSkill 类，负责解释词语的含义。

设计思想：
    词语解释是语言理解的核心能力之一。当用户问"什么是幸福"或"解释'爱'的意思"时，
    系统需要能够给出合理的解释。

    在早期阶段，我们使用基于知识库的规则来解释词语：
    1. 查找词语的词性
    2. 根据词性和语义分类给出解释
    3. 提供示例用法

    随着系统的发展，可以引入更复杂的语义网络和上下文理解能力。

在认知系统中的作用：
    词语解释技能是连接"词汇知识"和"语义理解"的桥梁：
    1. 接收用户的解释请求（如："解释'幸福'是什么意思"）
    2. 分析目标词语的词性和语义分类
    3. 根据预定义的规则生成解释
    4. 返回解释结果
"""

from skills.base_skill import BaseSkill


class WordExplainerSkill(BaseSkill):
    """
    词语解释技能

    基于知识库的规则来解释词语的含义。
    """

    def __init__(self, knowledge_loader):
        """
        初始化词语解释技能

        参数：
            knowledge_loader (KnowledgeLoader): 知识加载器实例
        """
        super().__init__("词语解释技能")
        self.knowledge_loader = knowledge_loader

        # 语义分类的中文名称映射
        self.category_names = {
            "food": "食物",
            "people": "人物",
            "places": "地点",
            "objects": "物品",
            "nature": "自然",
            "actions": "动作",
            "feelings": "情感",
        }

        # 预定义的词语解释（用于常见词语）
        self.word_explanations = {
            "幸福": "幸福是一种美好的情感状态，通常指感到满足、快乐和平安。",
            "爱": "爱是一种深厚的情感，可以是对家人、朋友或事物的喜爱和关怀。",
            "喜欢": "喜欢表示对某人或某物有好感，比爱的程度轻一些。",
            "学习": "学习是通过阅读、听讲、实践等方式获取知识和技能的过程。",
            "发展": "发展指事物由小到大、由简单到复杂、由低级到高级的变化过程。",
            "中国": "中国是一个位于亚洲东部的国家，拥有悠久的历史和灿烂的文化。",
            "太阳": "太阳是太阳系的中心天体，给地球带来光和热。",
            "水": "水是一种无色无味的液体，是生命之源。",
            "工作": "工作指人们为了生活而从事的劳动或职业活动。",
            "生活": "生活指人类为了生存和发展而进行的各种活动。",
            "朋友": "朋友是指有共同兴趣、相互信任和支持的人。",
            "家人": "家人指与自己有血缘关系或婚姻关系的人。",
        }

    def execute(self, target_word):
        """
        执行词语解释任务

        参数：
            target_word (str): 要解释的词语

        返回：
            dict: 执行结果，包含解释内容
        """
        print(f"\n📖 [解释任务] 目标词语：'{target_word}'")

        if not target_word:
            return {
                "success": False,
                "message": "请告诉我你想解释哪个词语",
                "result": [],
            }

        # 步骤1：检查是否有预定义的解释
        if target_word in self.word_explanations:
            explanation = self.word_explanations[target_word]
            print(f"   → 找到预定义解释")
            return {
                "success": True,
                "message": f"关于'{target_word}'的解释",
                "result": explanation,
            }

        # 步骤2：分析词语的词性和语义分类
        pos = self.knowledge_loader.get_pos_of_word(target_word)
        categories = self.knowledge_loader.get_category_of_word(target_word)

        print(f"   → 词性：{self._pos_to_name(pos)}")
        print(f"   → 语义分类：{', '.join([self.category_names.get(c, c) for c in categories]) if categories else '未分类'}")

        # 步骤3：根据词性和语义分类生成解释
        explanation = self._generate_explanation(target_word, pos, categories)

        return {
            "success": True,
            "message": f"关于'{target_word}'的解释",
            "result": explanation,
        }

    def _generate_explanation(self, word, pos, categories):
        """
        根据词性和语义分类生成解释

        参数：
            word (str): 目标词语
            pos (str): 词性
            categories (list): 语义分类列表

        返回：
            str: 生成的解释
        """
        # 根据语义分类生成解释
        if categories:
            category = categories[0]
            category_name = self.category_names.get(category, category)

            if category == "feelings":
                return f"'{word}'是一种{category_name}，用来表达人们的内心感受和情绪。"
            elif category == "actions":
                return f"'{word}'是一个表示{category_name}的词语，描述人们的行为或活动。"
            elif category == "food":
                return f"'{word}'是一种{category_name}，可以用来吃或喝。"
            elif category == "people":
                return f"'{word}'是指{category_name}，是社会中的一员。"
            elif category == "places":
                return f"'{word}'是一个{category_name}，是人们居住、工作或游玩的地方。"
            elif category == "objects":
                return f"'{word}'是一种{category_name}，是人们日常生活中使用的物品。"
            elif category == "nature":
                return f"'{word}'是{category_name}中的事物，是自然界的一部分。"

        # 根据词性生成解释
        if pos == "n":
            return f"'{word}'是一个名词，指某个具体的事物、概念或人。"
        elif pos == "v":
            return f"'{word}'是一个动词，表示某个动作或行为。"
        elif pos == "adj":
            return f"'{word}'是一个形容词，用来描述事物的性质或特征。"

        # 默认解释
        return f"'{word}'是一个中文词语。"

    def _pos_to_name(self, pos):
        """
        将词性标记转换为中文名称

        参数：
            pos (str): 词性标记（n/v/adj）

        返回：
            str: 中文词性名称
        """
        pos_names = {
            "n": "名词",
            "v": "动词",
            "adj": "形容词",
        }
        return pos_names.get(pos, "未知词性")
