# -*- coding: utf-8 -*-
"""
阿尔法认知系统 - 阅读理解技能

本模块实现了 ReadingSkill 类，这是阿尔法自主阅读与理解能力的核心。

与"造句"的本质关系：
    造句是"正向过程"：从词语组合生成句子（规则驱动）
    阅读是"逆向过程"：从句子拆解出词语（理解驱动）

设计思想：
    - 基于自身知识库的分词：不依赖外部分词库（如 jieba），
      而是使用阿尔法自己的知识库进行分词，这是自主阅读的基础
    - 正向最大匹配算法（Forward Maximum Matching）：从左到右，
      每次尝试匹配最长的词，这是中文分词的经典算法
    - 理解率统计：通过统计认识的词汇比例，评估对文本的理解程度
    - 未知词汇收集：记录不认识的词汇，为后续自我进化提供目标

在认知系统中的作用：
    本技能是阿尔法"感知层"的高级形式。如果说造句是"创造"，
    那么阅读就是"理解"。通过逆向拆解，阿尔法能够理解外部输入的文本，
    并识别出自己不认识的词汇，为后续的学习和进化提供方向。

核心原理：
    1. 分词阶段：使用正向最大匹配算法将文本拆分为词语
    2. 理解阶段：检查每个词语是否在知识库中
    3. 评估阶段：计算理解率，收集未知词汇
"""

from skills.base_skill import BaseSkill
from skills.dynamic_word_builder import DynamicWordBuilderSkill


class ReadingSkill(BaseSkill):
    """
    阅读理解技能

    基于正向最大匹配算法，使用阿尔法自身的知识库进行分词和理解。

    认知过程：
        1. 接收一段中文文本（如"我喜欢明亮的太阳"）
        2. 使用正向最大匹配算法进行分词
           - 从左到右扫描文本
           - 每次尝试匹配3字、2字、1字
           - 如果匹配到知识库中的词，就切分出来
        3. 检查每个词语是否在知识库中
        4. 计算理解率（认识的词数 / 总词数）
        5. 收集未知词汇，用于后续自我进化
    """

    def __init__(self, knowledge_loader):
        """
        初始化阅读理解技能

        参数：
            knowledge_loader (KnowledgeLoader): 知识加载器实例，用于获取
                词语集合和常用汉字列表，进行分词和验证
        """
        super().__init__("阅读理解技能")
        self.knowledge_loader = knowledge_loader

        # 获取词语集合，用于快速匹配（O(1)时间复杂度）
        # 包含基础词语和成语
        self.word_set = knowledge_loader.word_set
        self.idiom_set = knowledge_loader.idiom_set

        # 获取常用汉字集合
        self.char_set = knowledge_loader.char_set

        # 创建动态组词技能实例（复用组词逻辑）
        self.word_builder = DynamicWordBuilderSkill(knowledge_loader)

    def execute(self, text):
        """
        执行阅读理解任务

        使用正向最大匹配算法对文本进行分词，并评估理解程度。

        参数：
            text (str): 待理解的中文文本（如"我喜欢明亮的太阳"）

        返回：
            dict: 执行结果，包含：
                - success: 是否成功
                - message: 结果描述
                - segmented_words: 切分后的词语列表
                - comprehension_rate: 理解率（0-1之间的浮点数）
                - known_words: 认识的词语列表
                - unknown_words: 不认识的词语列表
                - char_comprehension_rate: 字符级理解率
        """
        print(f"\n📖 [阅读任务] 输入文本：'{text}'")

        # 步骤1：使用正向最大匹配算法进行分词
        segmented_words = self._segment_text(text)
        print(f"   → 分词结果：{segmented_words}")
        print(f"   → 分词数量：{len(segmented_words)} 个词")

        if not segmented_words:
            return {
                "success": False,
                "message": "无法对空文本进行分词",
                "segmented_words": [],
                "comprehension_rate": 0.0,
                "known_words": [],
                "unknown_words": [],
                "char_comprehension_rate": 0.0,
            }

        # 步骤2：检查每个词语是否在知识库中
        known_words, unknown_words = self._check_words(segmented_words)
        print(f"   → 认识的词：{known_words}")
        print(f"   → 不认识的词：{unknown_words}")

        # 步骤3：计算理解率
        comprehension_rate = self._calculate_comprehension_rate(
            len(known_words), len(segmented_words)
        )

        # 步骤4：计算字符级理解率（检查每个字符是否认识）
        char_comprehension_rate = self._calculate_char_comprehension_rate(text)

        # 输出理解程度
        if comprehension_rate == 1.0:
            print(f"   ✅ 完全理解！理解率：{comprehension_rate:.1%}")
        elif comprehension_rate >= 0.8:
            print(f"   👍 基本理解！理解率：{comprehension_rate:.1%}")
        elif comprehension_rate >= 0.5:
            print(f"   🤔 部分理解！理解率：{comprehension_rate:.1%}")
        else:
            print(f"   📚 需要学习！理解率：{comprehension_rate:.1%}")

        # 返回结果
        return {
            "success": True,
            "message": f"完成阅读理解，理解率：{comprehension_rate:.1%}",
            "segmented_words": segmented_words,
            "comprehension_rate": comprehension_rate,
            "known_words": known_words,
            "unknown_words": unknown_words,
            "char_comprehension_rate": char_comprehension_rate,
        }

    def _segment_text(self, text):
        """
        使用正向最大匹配算法（Forward Maximum Matching）对文本进行分词

        算法步骤：
            1. 从文本开头开始
            2. 尝试匹配3个字的词（最大长度）
            3. 如果3字词在知识库中，就切分出来
            4. 如果3字词不在知识库中，尝试匹配2个字的词
            5. 如果2字词也不在知识库中，就当作单字处理
            6. 重复以上步骤直到文本结束

        参数：
            text (str): 待分词的中文文本

        返回：
            list: 切分后的词语列表
        """
        # 移除文本中的空白字符
        text = text.replace(" ", "").replace("\n", "").replace("\t", "")

        if not text:
            return []

        words = []
        index = 0
        text_length = len(text)

        # 最大匹配长度（3个字）
        max_length = 3

        while index < text_length:
            # 确定当前可匹配的最大长度
            # 如果剩余字符不足3个，就匹配剩余的全部字符
            current_max = min(max_length, text_length - index)

            matched = False

            # 从最大长度开始尝试匹配
            for length in range(current_max, 0, -1):
                # 截取当前位置开始的length个字符
                candidate = text[index:index + length]

                # 检查是否在知识库中
                if candidate in self.word_set or candidate in self.idiom_set:
                    # 匹配成功，添加到词语列表
                    words.append(candidate)
                    # 移动索引
                    index += length
                    matched = True
                    break

            # 如果没有匹配到任何词，就当作单字处理
            if not matched:
                words.append(text[index])
                index += 1

        return words

    def _check_words(self, words):
        """
        检查词语列表中的每个词是否在知识库中

        参数：
            words (list): 待检查的词语列表

        返回：
            tuple: (认识的词语列表, 不认识的词语列表)
        """
        known_words = []
        unknown_words = []

        for word in words:
            if self._is_word_known(word):
                known_words.append(word)
            else:
                unknown_words.append(word)

        return known_words, unknown_words

    def _is_word_known(self, word):
        """
        判断单个词语是否在知识库中

        检查顺序：
            1. 先检查是否在词语集合中（base_words）
            2. 再检查是否在成语集合中（idioms）
            3. 最后检查是否是单个汉字且在常用汉字集合中（daily_chars）

        参数：
            word (str): 待检查的词语

        返回：
            bool: 如果词语在知识库中返回 True，否则返回 False
        """
        # 检查是否在词语集合中
        if word in self.word_set:
            return True

        # 检查是否在成语集合中
        if word in self.idiom_set:
            return True

        # 检查是否是单个汉字且在常用汉字集合中
        if len(word) == 1 and word in self.char_set:
            return True

        return False

    def _calculate_comprehension_rate(self, known_count, total_count):
        """
        计算理解率

        参数：
            known_count (int): 认识的词语数量
            total_count (int): 总词语数量

        返回：
            float: 理解率（0-1之间）
        """
        if total_count == 0:
            return 0.0
        return known_count / total_count

    def _calculate_char_comprehension_rate(self, text):
        """
        计算字符级理解率

        检查文本中的每个字符是否在常用汉字集合中。

        参数：
            text (str): 待检查的文本

        返回：
            float: 字符级理解率（0-1之间）
        """
        # 过滤非汉字字符
        chars = [c for c in text if '\u4e00' <= c <= '\u9fff']

        if not chars:
            return 0.0

        # 统计认识的字符数量
        known_chars = [c for c in chars if c in self.char_set]
        return len(known_chars) / len(chars)
