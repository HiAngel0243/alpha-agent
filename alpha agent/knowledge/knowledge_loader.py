# -*- coding: utf-8 -*-
"""
阿尔法认知系统 - 知识加载器

本模块实现了 KnowledgeLoader 类，负责加载和管理系统的基础语料库。

核心进化：从"扁平化词库"到"特征属性图谱"
    传统的词库只是简单的词语列表，无法解决"符号接地问题"——词语本身没有意义。
    通过引入特征属性图谱，每个名词都拥有多维度的属性映射：
    - category（类别）：建立分类认知
    - visual（视觉特征）：模拟视觉感知
    - tactile_taste（触觉/味觉）：模拟感官体验
    - actions（可交互动作）：模拟行为认知
    - related_words（关联词）：建立语义网络

    这种多维度属性映射，使阿尔法能够在没有物理身体的情况下，
    通过语言特征在逻辑上"理解"事物，而不仅仅是"记忆"词语。

设计思想：
    - 语料库与技能分离：语料库作为独立的知识资源，不依赖于具体的技能实现
    - 只读加载：语料库在系统启动时一次性加载，运行时不修改
    - 快速查找：将语料库数据存储在集合中，支持 O(1) 时间复杂度的查找
    - 依赖注入：通过构造函数接收知识路径，便于测试和扩展
    - 词性支持：为词语添加词性标注，支持基于语法规则的造句
    - 属性图谱：为名词提供多维度属性，支持概念理解

在认知系统中的作用：
    本类在动态组词、造句和阅读理解技能中发挥关键作用：
    1. 模仿阶段：提供 daily_chars 和按词性分类的词语作为组合素材来源
    2. 纠错阶段：提供 word_set 和 idiom_set 作为验证词语有效性的依据
    3. 理解阶段：提供对象属性图谱，支持概念级别的语义理解
"""

import json
import os

from knowledge.object_attributes import ObjectAttributeGraph


class KnowledgeLoader:
    """
    知识加载器

    负责加载基础语料库，提供词语验证能力、常用汉字列表和按词性筛选词语的能力。
    """

    def __init__(self, knowledge_path=None):
        """
        初始化知识加载器

        加载基础语料库文件，构建词语集合、成语集合、常用汉字列表和按词性分类的词语字典，
        为后续的词语验证、组词和造句提供快速查找能力。

        参数：
            knowledge_path (str, optional): 语料库文件路径。
                如果不提供，默认从 knowledge 目录下读取 knowledge_base.json
        """
        # 获取语料库文件路径
        if knowledge_path is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            knowledge_path = os.path.join(current_dir, "knowledge_base.json")
        self.knowledge_path = knowledge_path

        # 加载语料库数据
        self.base_words, self.idioms, self.daily_chars = self._load_knowledge()

        # 将词语和成语存入集合，便于快速查找（O(1) 时间复杂度）
        # base_words 现在是字典列表，需要提取词语部分
        self.word_set = set(item["word"] for item in self.base_words)
        self.idiom_set = set(self.idioms)

        # 将常用汉字存入集合，便于快速查找
        self.char_set = set(self.daily_chars)

        # 构建按词性分类的词语字典，便于造句时按词性筛选
        # 结构: {'n': ['词语1', '词语2', ...], 'v': [...], 'adj': [...]}
        self.words_by_pos = self._build_pos_index()

        # 加载交际语块（Chunks）- 用于日常交际
        self.chunks = self._load_chunks()

        # 加载语义分类（Semantic Categories）- 用于语义搭配验证
        self.semantic_categories = self._load_semantic_categories()

        # 加载搭配规则（Collocation Rules）- 用于语义搭配验证
        self.collocation_rules = self._load_collocation_rules()

        # 初始化特征属性图谱（Object Attribute Graph）- 用于概念理解
        # 这是解决"符号接地问题"的关键，让阿尔法能够"理解"事物而非仅仅"记忆"词语
        self.object_graph = ObjectAttributeGraph()

    def _load_knowledge(self):
        """
        加载基础语料库（私有方法）

        从 JSON 文件中读取语料库数据，如果文件不存在则返回空列表。
        支持两种格式的 base_words：
            旧格式：字符串列表 ["中国", "我们", ...]
            新格式：字典列表 [{"word": "中国", "pos": "n"}, ...]

        返回：
            tuple: (基础词语列表, 成语列表, 常用汉字列表)
        """
        try:
            with open(self.knowledge_path, "r", encoding="utf-8") as f:
                data = json.load(f)

                # 处理 base_words 的两种格式
                base_words_raw = data.get("base_words", [])
                if base_words_raw and isinstance(base_words_raw[0], str):
                    # 旧格式：字符串列表，转换为新格式（默认名词）
                    base_words = [{"word": w, "pos": "n"} for w in base_words_raw]
                else:
                    # 新格式：字典列表
                    base_words = base_words_raw

                return (
                    base_words,
                    data.get("idioms", []),
                    data.get("daily_chars", [])
                )
        except FileNotFoundError:
            # 文件不存在，返回空列表
            return [], [], []
        except json.JSONDecodeError:
            # 文件损坏，返回空列表
            return [], [], []

    def _build_pos_index(self):
        """
        构建按词性分类的词语索引（私有方法）

        将 base_words 按词性分类，便于造句时快速筛选符合特定词性的词语。

        返回：
            dict: 按词性分类的词语字典，键为词性（n/v/adj），值为词语列表
        """
        pos_index = {
            "n": [],    # 名词
            "v": [],    # 动词
            "adj": [],  # 形容词
        }

        for item in self.base_words:
            word = item["word"]
            pos = item["pos"]

            # 确保词性在预定义范围内
            if pos in pos_index:
                pos_index[pos].append(word)

        return pos_index

    def is_valid_word(self, word):
        """
        验证词语是否有效

        检查给定的词语是否在基础语料库中（包括基础词语和成语）。

        参数：
            word (str): 要验证的词语

        返回：
            bool: 如果词语在语料库中返回 True，否则返回 False
        """
        return word in self.word_set or word in self.idiom_set

    def get_words_by_pos(self, pos):
        """
        根据词性获取词语列表

        用于造句时按语法规则筛选符合特定词性的词语。

        参数：
            pos (str): 词性标记，支持 "n"（名词）、"v"（动词）、"adj"（形容词）

        返回：
            list: 指定词性的词语列表，如果词性无效则返回空列表
        """
        return self.words_by_pos.get(pos, [])

    def get_pos_of_word(self, word):
        """
        获取词语的词性

        参数：
            word (str): 要查询词性的词语

        返回：
            str or None: 如果词语在语料库中，返回其词性（n/v/adj）；否则返回 None
        """
        for item in self.base_words:
            if item["word"] == word:
                return item["pos"]
        return None

    def get_all_words(self):
        """
        获取所有词语（不含词性）

        返回：
            list: 所有基础词语和成语的列表
        """
        words = [item["word"] for item in self.base_words]
        return words + self.idioms

    def get_word_count(self):
        """
        获取词语总数

        返回：
            int: 基础词语和成语的总数
        """
        return len(self.base_words) + len(self.idioms)

    def get_char_count(self):
        """
        获取常用汉字数量

        返回：
            int: 常用汉字的数量
        """
        return len(self.daily_chars)

    def get_pos_distribution(self):
        """
        获取词性分布统计

        返回：
            dict: 各词性的词语数量
        """
        return {
            "n": len(self.words_by_pos["n"]),
            "v": len(self.words_by_pos["v"]),
            "adj": len(self.words_by_pos["adj"]),
        }

    def _load_chunks(self):
        """
        加载交际语块（Chunks）

        交际语块是人类日常对话中常用的固定表达，
        如"你好"、"谢谢"等，用于快速响应日常交际场景。

        返回：
            list: 交际语块列表，每个元素包含 input 和 response
        """
        try:
            with open(self.knowledge_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                chunks_data = data.get("chunks", {})
                # 展平所有类别的语块
                all_chunks = []
                for category in chunks_data.values():
                    all_chunks.extend(category)
                return all_chunks
        except Exception:
            return []

    def _load_semantic_categories(self):
        """
        加载语义分类（Semantic Categories）

        将词语按照语义分为不同类别，如食物类、人物类、地点类等，
        用于语义搭配验证，确保生成的句子符合语义逻辑。

        返回：
            dict: 语义分类字典，键为类别名称，值为词语列表
        """
        try:
            with open(self.knowledge_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("semantic_categories", {})
        except Exception:
            return {}

    def _load_collocation_rules(self):
        """
        加载搭配规则（Collocation Rules）

        定义词语之间的语义搭配关系，如"吃"只能搭配食物类名词，
        "美丽的"只能搭配风景/事物类名词，用于验证句子的语义合理性。

        返回：
            dict: 搭配规则字典，包含 verb_object 和 adjective_noun 规则
        """
        try:
            with open(self.knowledge_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("collocation_rules", {})
        except Exception:
            return {}

    def find_chunk_response(self, input_text):
        """
        根据输入文本查找对应的交际语块响应

        参数：
            input_text (str): 用户输入的文本

        返回：
            str or None: 如果找到匹配的语块，返回响应；否则返回 None
        """
        for chunk in self.chunks:
            if chunk["input"] == input_text:
                return chunk["response"]
        return None

    def get_chunk_list(self):
        """
        获取所有交际语块的输入列表

        返回：
            list: 所有语块输入的列表
        """
        return [chunk["input"] for chunk in self.chunks]

    def get_chunk_count(self):
        """
        获取交际语块的数量

        返回：
            int: 语块数量
        """
        return len(self.chunks)

    def get_semantic_category_count(self):
        """
        获取语义分类的数量

        返回：
            int: 语义分类数量
        """
        return len(self.semantic_categories)

    def get_collocation_rule_count(self):
        """
        获取搭配规则的数量

        返回：
            int: 搭配规则数量（动词+形容词规则总数）
        """
        verb_rules = len(self.collocation_rules.get("verb_object", {}))
        adj_rules = len(self.collocation_rules.get("adjective_noun", {}))
        return verb_rules + adj_rules

    def get_category_of_word(self, word):
        """
        获取词语所属的语义类别

        参数：
            word (str): 要查询的词语

        返回：
            list: 词语所属的语义类别列表，如果不属于任何类别返回空列表
        """
        categories = []
        for category_name, words in self.semantic_categories.items():
            if word in words:
                categories.append(category_name)
        return categories

    def is_valid_collocation(self, word1, word2, relation="verb_object"):
        """
        检查两个词语是否符合语义搭配规则

        参数：
            word1 (str): 第一个词语（动词或形容词）
            word2 (str): 第二个词语（名词）
            relation (str): 搭配关系类型，"verb_object" 或 "adjective_noun"

        返回：
            bool: 如果符合搭配规则返回 True，否则返回 False
        """
        rules = self.collocation_rules.get(relation, {})
        if word1 not in rules:
            return True

        required_categories = rules[word1]
        word2_categories = self.get_category_of_word(word2)

        # 如果第二个词语属于任何一个允许的类别，则搭配有效
        for category in word2_categories:
            if category in required_categories:
                return True

        return False

    # ============================================================
    # 对象属性图谱相关方法（Object Attribute Graph）
    # ============================================================
    # 这些方法用于查询对象的多维度属性，是阿尔法从"词语记忆"进化到"概念理解"的关键
    # 通过特征属性图谱，阿尔法能够在没有物理身体的情况下"理解"事物

    def get_object_attributes(self, word):
        """
        获取对象的完整属性

        这是解决"符号接地问题"的核心方法。当阿尔法遇到一个词语时，
        通过查询其完整属性，能够在逻辑上"理解"这个词语代表的事物。

        参数：
            word (str): 要查询的对象名称

        返回：
            dict or None: 对象的完整属性字典，包含：
                - category（类别）
                - visual（视觉特征）
                - tactile_taste（触觉/味觉）
                - actions（可交互动作）
                - related_words（关联词）
                如果对象不存在则返回 None
        """
        return self.object_graph.get_object_attributes(word)

    def has_object(self, word):
        """
        检查对象是否存在于属性图谱中

        参数：
            word (str): 要检查的对象名称

        返回：
            bool: 如果对象存在返回 True，否则返回 False
        """
        return self.object_graph.has_object(word)

    def get_object_category(self, word):
        """
        获取对象的类别

        参数：
            word (str): 要查询的对象名称

        返回：
            str or None: 对象的类别，如果对象不存在则返回 None
        """
        return self.object_graph.get_category(word)

    def get_object_visual(self, word):
        """
        获取对象的视觉特征（模拟视觉感知）

        参数：
            word (str): 要查询的对象名称

        返回：
            list or None: 对象的视觉特征列表，如果对象不存在则返回 None
        """
        return self.object_graph.get_visual_features(word)

    def get_object_tactile(self, word):
        """
        获取对象的触觉/味觉特征（模拟感官体验）

        参数：
            word (str): 要查询的对象名称

        返回：
            list or None: 对象的触觉/味觉特征列表，如果对象不存在则返回 None
        """
        return self.object_graph.get_tactile_taste(word)

    def get_object_actions(self, word):
        """
        获取对象的可交互动作（模拟行为认知）

        参数：
            word (str): 要查询的对象名称

        返回：
            list or None: 对象的可交互动作列表，如果对象不存在则返回 None
        """
        return self.object_graph.get_actions(word)

    def get_object_related(self, word):
        """
        获取对象的关联词（建立语义网络）

        参数：
            word (str): 要查询的对象名称

        返回：
            list or None: 对象的关联词列表，如果对象不存在则返回 None
        """
        return self.object_graph.get_related_words(word)

    def get_all_objects(self):
        """
        获取属性图谱中所有对象名称

        返回：
            list: 所有对象名称的列表
        """
        return self.object_graph.get_all_objects()

    def get_objects_by_category(self, category):
        """
        根据类别获取对象列表

        参数：
            category (str): 类别名称

        返回：
            list: 该类别下的所有对象名称列表
        """
        return self.object_graph.get_objects_by_category(category)

    def get_object_count(self):
        """
        获取属性图谱中的对象数量

        返回：
            int: 对象数量
        """
        return self.object_graph.get_object_count()

    def get_object_category_count(self):
        """
        获取属性图谱中的类别数量

        返回：
            int: 类别数量
        """
        return self.object_graph.get_category_count()

    def get_object_categories(self):
        """
        获取属性图谱中的所有类别

        返回：
            list: 所有类别的列表
        """
        return self.object_graph.get_categories()

    # ============================================================
    # 动态学习相关方法（Dynamic Learning）
    # ============================================================
    # 这些方法用于动态学习新词汇和知识，是阿尔法从"静态知识"进化到"动态成长"的关键
    # 学习到的知识会同步更新到内存中的数据结构，并可以选择持久化到磁盘

    def learn_new_word(self, word, pos):
        """
        学习新词汇（公开方法）

        将新词汇及其词性添加到知识库中，同步更新所有相关的数据结构。

        参数：
            word (str): 要学习的词汇
            pos (str): 词性，可选值：n(名词)、v(动词)、adj(形容词)、adv(副词)

        返回：
            bool: 是否学习成功
        """
        # 验证词汇和词性
        if not word or not pos:
            return False

        # 验证词性是否有效
        valid_pos = ["n", "v", "adj", "adv"]
        if pos not in valid_pos:
            return False

        # 检查词汇是否已存在
        if word in self.word_set:
            # 如果已存在，更新词性
            for item in self.base_words:
                if item["word"] == word:
                    item["pos"] = pos
                    break
            # 更新索引
            self._update_pos_index()
            return True

        # 添加新词汇到基础词库
        self.base_words.append({"word": word, "pos": pos})

        # 更新词语集合
        self.word_set.add(word)

        # 更新词性索引
        self._update_pos_index()

        return True

    def _update_pos_index(self):
        """
        更新词性索引（私有方法）

        重新构建 words_by_pos 索引，确保新增词汇能被正确分类。
        """
        self.words_by_pos = {
            "n": [],    # 名词
            "v": [],    # 动词
            "adj": [],  # 形容词
            "adv": [],  # 副词
        }

        for item in self.base_words:
            word = item["word"]
            pos = item["pos"]

            if pos in self.words_by_pos:
                self.words_by_pos[pos].append(word)

    def learn_new_object(self, word, attributes):
        """
        学习新对象（公开方法）

        将新对象及其多维度属性添加到特征属性图谱中。

        参数：
            word (str): 对象名称
            attributes (dict): 对象的属性字典，包含：
                - category（类别）
                - visual（视觉特征列表）
                - tactile_taste（触觉/味觉特征列表）
                - actions（可交互动作列表）
                - related_words（关联词列表）

        返回：
            bool: 是否学习成功
        """
        return self.object_graph.add_object(word, attributes)

    def update_object(self, word, attributes):
        """
        更新对象的属性（公开方法）

        参数：
            word (str): 对象名称
            attributes (dict): 要更新的属性字典

        返回：
            bool: 是否更新成功
        """
        return self.object_graph.update_object(word, attributes)

    def save_knowledge(self, file_path=None):
        """
        保存知识到文件（公开方法）

        将当前学习到的所有知识持久化到 JSON 文件中，下次启动时可以加载。

        参数：
            file_path (str, optional): 保存路径，如果不提供则保存到原文件

        返回：
            bool: 是否保存成功
        """
        if file_path is None:
            file_path = self.knowledge_path

        try:
            # 读取原文件内容
            original_data = {}
            if os.path.exists(file_path):
                with open(file_path, "r", encoding="utf-8") as f:
                    original_data = json.load(f)

            # 更新 base_words
            original_data["base_words"] = self.base_words

            # 写回文件
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(original_data, f, ensure_ascii=False, indent=2)

            return True
        except Exception as e:
            return False

    def get_learning_statistics(self):
        """
        获取学习统计信息（公开方法）

        返回：
            dict: 学习统计信息，包含词汇数量、对象数量、词性分布等
        """
        return {
            "total_words": len(self.base_words),
            "total_objects": self.get_object_count(),
            "pos_distribution": {
                "n": len(self.words_by_pos.get("n", [])),
                "v": len(self.words_by_pos.get("v", [])),
                "adj": len(self.words_by_pos.get("adj", [])),
                "adv": len(self.words_by_pos.get("adv", [])),
            },
            "category_count": self.get_object_category_count(),
        }
