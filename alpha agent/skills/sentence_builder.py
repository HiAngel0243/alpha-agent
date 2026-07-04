# -*- coding: utf-8 -*-
"""
阿尔法认知系统 - 造句技能

本模块实现了 SentenceBuilderSkill 类，负责基于语法规则生成中文句子。

与"模板填空"的本质区别：
    模板填空：预先定义固定的句子框架（如"我____喜欢____"），只能填入特定内容。
              这种方式缺乏灵活性，生成的句子模式化严重。

    基于语法规则生成：定义抽象的词性组合规则（如"名词+动词+名词"），
                      根据规则从知识库中动态筛选符合词性的词语进行组合。
                      这种方式具有真正的"创造性"，可以生成无限多种可能的句子。

设计思想：
    1. 语法规则库：定义基础的中文语法结构（主谓、主谓宾、偏正等）
    2. 模仿阶段：根据规则要求的词性，从知识库中筛选词语进行组合
    3. 纠错阶段：对组合出的句子进行逻辑校验，标记问题但不轻易丢弃
    4. 结果输出：返回所有句子，标记包含未知词汇的句子
    5. 兜底机制：确保至少返回一个包含目标词的基础句子

核心原理：
    - 语法规则是抽象的，只定义词性之间的组合关系
    - 词语是具体的，从知识库中按词性筛选
    - 验证规则确保句子的语法正确性，但不过度限制创造性
    - 未知词汇被标记但不丢弃，体现阿尔法的学习过程
"""

import random
from skills.base_skill import BaseSkill


class SentenceBuilderSkill(BaseSkill):
    """
    造句技能

    基于语法规则生成中文句子，实现"模仿与纠错"机制。

    认知过程：
        1. 接收目标词语（如"喜欢"）
        2. 分析目标词语的词性（如动词）
        3. 遍历语法规则库，找到包含该词性的规则
        4. 根据规则，从知识库中筛选其他词性的候选词语
        5. 组合词语生成候选句子
        6. 对候选句子进行逻辑校验（宽松模式）
        7. 标记包含未知词汇的句子
        8. 如果没有结果，使用兜底规则生成基础句子
        9. 返回所有句子列表
    """

    def __init__(self, knowledge_loader):
        """
        初始化造句技能

        参数：
            knowledge_loader (KnowledgeLoader): 知识加载器实例，
                用于获取按词性分类的词语列表
        """
        super().__init__("造句技能")
        self.knowledge_loader = knowledge_loader

        # 定义语法规则库
        # 每个规则包含：规则名称、规则模式（词性序列）、示例
        # 词性标记：n=名词, v=动词, adj=形容词
        self.grammar_rules = [
            {
                "name": "主谓结构",
                "pattern": ["n", "v"],
                "example": "太阳 升起",
            },
            {
                "name": "主谓宾结构",
                "pattern": ["n", "v", "n"],
                "example": "我 喜欢 苹果",
            },
            {
                "name": "偏正结构",
                "pattern": ["adj", "n"],
                "example": "美丽 风景",
            },
            {
                "name": "主系表结构",
                "pattern": ["n", "v", "adj"],
                "example": "天气 变得 晴朗",
            },
            {
                "name": "动宾结构",
                "pattern": ["v", "n"],
                "example": "学习 知识",
            },
            {
                "name": "动补结构",
                "pattern": ["v", "adj"],
                "example": "跑得 很快",
            },
        ]

        # 定义宽松的验证规则
        # 保留必要的规则，不过度限制创造性
        # 新增：语义搭配验证规则，解决"父亲召开你们"这种搭配不当的问题
        self.validation_rules = [
            self._validate_no_duplicate_words,
            self._validate_min_length,
            self._validate_no_consecutive_same_pos,
            self._validate_reasonable_subject,
            self._validate_semantic_coherence,
            self._validate_collocation,
        ]

    def execute(self, target_word):
        """
        执行造句任务

        根据目标词语，基于语法规则生成符合规则的中文句子。

        参数：
            target_word (str): 目标词语（如"喜欢"）

        返回：
            dict: 执行结果，包含：
                - success: 是否成功
                - message: 结果描述
                - result: 生成的句子列表（包含标记信息）
                - count: 生成的句子数量
                - sentences_with_unknown: 包含未知词汇的句子列表
        """
        print(f"\n📝 [造句任务] 目标词语：'{target_word}'")

        # 步骤1：分析目标词语的词性
        target_pos = self.knowledge_loader.get_pos_of_word(target_word)
        if target_pos is None:
            print(f"   ✗ 目标词语 '{target_word}' 不在知识库中")
            # 如果目标词语不在知识库中，使用兜底规则
            fallback_result = self._generate_fallback_sentence(target_word)
            return fallback_result
        print(f"   → 词性：{self._pos_to_name(target_pos)}")

        # 步骤2：找到包含目标词语词性的语法规则
        applicable_rules = self._find_applicable_rules(target_pos)
        if not applicable_rules:
            print(f"   → 没有找到包含 '{self._pos_to_name(target_pos)}' 的语法规则，使用兜底规则")
            fallback_result = self._generate_fallback_sentence(target_word)
            return fallback_result
        print(f"   → 适用语法规则：{', '.join([r['name'] for r in applicable_rules])}")

        # 步骤3：模仿阶段 - 根据规则组合词语生成候选句子
        candidate_sentences = []
        for rule in applicable_rules:
            sentences = self._generate_sentences_by_rule(rule, target_word, target_pos)
            candidate_sentences.extend(sentences)

        print(f"   → 生成候选句子：{len(candidate_sentences)} 个")

        # 步骤4：纠错阶段 - 验证候选句子的合理性（宽松模式）
        valid_sentences, rejected_info = self._validate_sentences_with_details(candidate_sentences)

        # 打印调试信息：前3个被丢弃的句子及原因
        if rejected_info:
            print(f"   → 验证失败详情（前3个）：")
            for i, (sentence, reason) in enumerate(rejected_info[:3], 1):
                print(f"      {i}. '{sentence}' - {reason}")

        print(f"   → 验证通过：{len(valid_sentences)} 个（丢弃：{len(candidate_sentences) - len(valid_sentences)} 个）")

        # 步骤5：标记包含未知词汇的句子
        sentences_with_unknown = []
        final_sentences = []
        for sentence in valid_sentences:
            unknown_words = self._find_unknown_words(sentence)
            if unknown_words:
                # 标记包含未知词汇的句子，但不丢弃
                marked_sentence = f"{sentence}（含未知词：{','.join(unknown_words)}）"
                sentences_with_unknown.append(marked_sentence)
                final_sentences.append(marked_sentence)
            else:
                final_sentences.append(sentence)

        # 步骤6：兜底机制 - 如果没有生成任何句子，使用兜底规则
        if not final_sentences:
            print(f"   → 没有生成有效句子，使用兜底规则")
            fallback_result = self._generate_fallback_sentence(target_word)
            return fallback_result

        # 限制最终返回的句子数量（最多20个）
        final_sentences = final_sentences[:20]

        # 返回结果
        return {
            "success": True,
            "message": f"成功为 '{target_word}' 生成了 {len(final_sentences)} 个句子",
            "result": final_sentences,
            "count": len(final_sentences),
            "sentences_with_unknown": sentences_with_unknown,
        }

    def _generate_fallback_sentence(self, target_word):
        """
        兜底规则：生成最简单的句子

        如果复杂规则无法生成有效句子，使用最简单的规则：
        [目标词语] + [标点符号]

        参数：
            target_word (str): 目标词语

        返回：
            dict: 执行结果
        """
        print(f"   → 兜底规则：生成基础句子")
        fallback_sentence = f"{target_word}。"
        return {
            "success": True,
            "message": f"使用兜底规则，为 '{target_word}' 生成了基础句子",
            "result": [fallback_sentence],
            "count": 1,
            "sentences_with_unknown": [],
        }

    def _find_applicable_rules(self, target_pos):
        """
        找到包含目标词语词性的语法规则

        参数：
            target_pos (str): 目标词语的词性（n/v/adj）

        返回：
            list: 适用的语法规则列表
        """
        return [rule for rule in self.grammar_rules if target_pos in rule["pattern"]]

    def _generate_sentences_by_rule(self, rule, target_word, target_pos):
        """
        根据语法规则生成句子

        找到目标词语在规则模式中的位置，然后从知识库中筛选其他位置的词语。

        参数：
            rule (dict): 语法规则
            target_word (str): 目标词语
            target_pos (str): 目标词语的词性

        返回：
            list: 根据该规则生成的句子列表
        """
        pattern = rule["pattern"]
        sentences = []

        # 找到目标词语在模式中的位置（可能有多个位置）
        target_indices = [i for i, pos in enumerate(pattern) if pos == target_pos]

        # 对每个位置生成句子
        for target_idx in target_indices:
            # 获取每个位置需要的词性
            pos_requirements = pattern.copy()
            # 标记目标位置为已确定
            pos_requirements[target_idx] = "TARGET"

            # 递归生成所有可能的组合
            combinations = self._generate_combinations(pos_requirements, target_idx, target_word)

            # 将组合转换为句子
            for combo in combinations:
                sentence = "".join(combo)
                sentences.append(sentence)

        # 去重并限制数量（每个规则最多生成30个句子）
        return list(set(sentences))[:30]

    def _generate_combinations(self, requirements, target_idx, target_word, current=None, depth=0):
        """
        递归生成词语组合

        参数：
            requirements (list): 词性需求列表，"TARGET"表示目标位置
            target_idx (int): 目标词语的位置
            target_word (str): 目标词语
            current (list): 当前组合（用于递归）
            depth (int): 当前递归深度

        返回：
            list: 所有可能的词语组合列表
        """
        if current is None:
            current = []

        if depth == len(requirements):
            return [current.copy()]

        combinations = []
        required_pos = requirements[depth]

        if depth == target_idx:
            # 目标位置：使用目标词语
            current.append(target_word)
            combinations.extend(self._generate_combinations(
                requirements, target_idx, target_word, current, depth + 1
            ))
            current.pop()
        else:
            # 其他位置：从知识库中筛选符合词性的词语
            words = self.knowledge_loader.get_words_by_pos(required_pos)
            # 随机选择部分词语（最多15个，避免生成过多）
            sample_size = min(15, len(words))
            if sample_size > 0:
                selected_words = random.sample(words, sample_size)
                for word in selected_words:
                    current.append(word)
                    combinations.extend(self._generate_combinations(
                        requirements, target_idx, target_word, current, depth + 1
                    ))
                    current.pop()

        return combinations

    def _validate_sentences_with_details(self, sentences):
        """
        验证句子的合理性（宽松模式），并记录丢弃原因

        参数：
            sentences (list): 候选句子列表

        返回：
            tuple: (通过验证的句子列表, 被丢弃的句子及原因列表)
        """
        valid_sentences = []
        rejected_info = []

        for sentence in sentences:
            result, reason = self._is_valid_sentence_with_reason(sentence)
            if result:
                valid_sentences.append(sentence)
            else:
                rejected_info.append((sentence, reason))

        return valid_sentences, rejected_info

    def _is_valid_sentence_with_reason(self, sentence):
        """
        检查单个句子是否通过所有验证规则，并返回失败原因

        参数：
            sentence (str): 待验证的句子

        返回：
            tuple: (是否通过验证, 失败原因，如果通过则为None)
        """
        for validator in self.validation_rules:
            if not validator(sentence):
                return False, self._get_validator_name(validator)
        return True, None

    def _get_validator_name(self, validator):
        """
        获取验证器的名称，用于错误信息输出

        参数：
            validator (function): 验证函数

        返回：
            str: 验证器名称
        """
        name_map = {
            self._validate_no_duplicate_words: "包含重复词语",
            self._validate_min_length: "句子过短",
            self._validate_no_consecutive_same_pos: "连续相同词性",
            self._validate_reasonable_subject: "主语不合理",
            self._validate_semantic_coherence: "语义不连贯",
            self._validate_collocation: "语义搭配不当",
        }
        return name_map.get(validator, "未知原因")

    def _find_unknown_words(self, sentence):
        """
        找出句子中阿尔法不认识的词语

        参数：
            sentence (str): 待检查的句子

        返回：
            list: 不认识的词语列表
        """
        words = self._split_sentence(sentence)
        unknown_words = []

        for word in words:
            if not self._is_word_known(word):
                unknown_words.append(word)

        return unknown_words

    def _is_word_known(self, word):
        """
        判断单个词语是否在知识库中

        参数：
            word (str): 待检查的词语

        返回：
            bool: 如果词语在知识库中返回 True，否则返回 False
        """
        if word in self.knowledge_loader.word_set:
            return True
        if word in self.knowledge_loader.idiom_set:
            return True
        if len(word) == 1 and word in self.knowledge_loader.char_set:
            return True
        return False

    def _validate_no_duplicate_words(self, sentence):
        """
        验证规则1：句子中不能有重复的词语

        参数：
            sentence (str): 待验证的句子

        返回：
            bool: 是否通过验证
        """
        words = self._split_sentence(sentence)
        return len(words) == len(set(words))

    def _validate_min_length(self, sentence):
        """
        验证规则2：句子长度至少为2个词语

        参数：
            sentence (str): 待验证的句子

        返回：
            bool: 是否通过验证
        """
        words = self._split_sentence(sentence)
        return len(words) >= 2

    def _validate_no_consecutive_same_pos(self, sentence):
        """
        验证规则3：不能出现两个连续的相同词性

        参数：
            sentence (str): 待验证的句子

        返回：
            bool: 是否通过验证
        """
        words = self._split_sentence(sentence)
        if len(words) < 2:
            return True

        for i in range(len(words) - 1):
            pos1 = self.knowledge_loader.get_pos_of_word(words[i])
            pos2 = self.knowledge_loader.get_pos_of_word(words[i + 1])

            # 两个连续动词通常不合理
            if pos1 == "v" and pos2 == "v":
                return False

            # 两个连续形容词通常不合理
            if pos1 == "adj" and pos2 == "adj":
                return False

        return True

    def _validate_reasonable_subject(self, sentence):
        """
        验证规则4：主语合理性检查（宽松版）

        使用黑名单方式，只排除明显不合理的词语作为主语，
        不要求主语必须在预定义的白名单中。

        参数：
            sentence (str): 待验证的句子

        返回：
            bool: 是否通过验证
        """
        words = self._split_sentence(sentence)
        if len(words) < 1:
            return True

        first_word = words[0]

        # 定义不合理的主语类别（黑名单）
        # 这些词语明显不能作为主语
        unreasonable_subjects = [
            # 副词
            "很", "非常", "特别", "十分", "更加", "越来越", "渐渐", "慢慢",
            "总是", "常常", "经常", "偶尔", "有时", "一直", "始终", "不断",
            "立刻", "马上", "立即", "迅速", "忽然", "突然", "猛然", "骤然",
            "已经", "曾经", "刚刚", "才", "刚刚", "刚刚", "刚刚", "刚刚",
            "还", "仍然", "依然", "依旧", "照旧", "照样", "照常",
            "也", "都", "全", "全部", "所有", "任何", "每", "各",
            "太", "过于", "过分", "足够", "充分", "完全", "彻底",
            "马上", "立刻", "立即", "迅速", "很快", "赶紧", "连忙",
            "特意", "故意", "专门", "特地", "亲自", "亲自", "亲自",
            # 连词
            "和", "与", "及", "以及", "跟", "同", "并且", "而且",
            "但是", "可是", "然而", "却", "不过", "只是", "反而",
            "因为", "由于", "既然", "所以", "因此", "因而", "从而",
            "如果", "假如", "倘若", "要是", "万一", "只要", "只有",
            "除非", "无论", "不管", "尽管", "即使", "就算", "哪怕",
            "或者", "还是", "要么", "宁可", "宁愿", "与其",
            # 助词/语气词
            "的", "地", "得", "了", "着", "过", "啊", "呀", "呢",
            "吗", "吧", "嘛", "呗", "啊", "哇", "哦", "嗯",
            # 介词
            "在", "从", "到", "向", "朝", "往", "沿", "顺着",
            "通过", "经过", "根据", "按照", "依据", "依照",
            "对于", "关于", "至于", "至于", "至于", "至于",
            # 其他
            "不是", "没有", "不能", "不会", "不必", "不用",
            "可以", "能够", "应该", "必须", "需要", "得",
            "以为", "以为", "以为", "以为", "以为",
            "之一", "之一", "之一", "之一", "之一",
        ]

        return first_word not in unreasonable_subjects

    def _validate_semantic_coherence(self, sentence):
        """
        验证规则5：语义连贯性检查（简化版）

        只阻止最明显错误的搭配，不进行复杂的语义分析。

        参数：
            sentence (str): 待验证的句子

        返回：
            bool: 是否通过验证
        """
        words = self._split_sentence(sentence)
        if len(words) < 2:
            return True

        # 检查主谓结构的合理性（名词+动词）
        if len(words) >= 2:
            pos1 = self.knowledge_loader.get_pos_of_word(words[0])
            pos2 = self.knowledge_loader.get_pos_of_word(words[1])

            # 如果第一个是名词，第二个是动词，检查动词是否适合作为谓语
            if pos1 == "n" and pos2 == "v":
                # 排除一些明显不合理的动词作为谓语的情况
                non_predicate_verbs = ["没有", "可以", "能够", "应该", "必须", "成为", "具有", "属于"]
                if words[1] in non_predicate_verbs:
                    return False

        # 检查动宾结构的合理性（动词+名词）
        if len(words) >= 2:
            pos1 = self.knowledge_loader.get_pos_of_word(words[0])
            pos2 = self.knowledge_loader.get_pos_of_word(words[1])

            # 如果第一个是动词，第二个是名词，检查是否合理
            if pos1 == "v" and pos2 == "n":
                # 排除一些明显不合理的动宾搭配
                non_object_verbs = ["成为", "具有", "属于", "没有", "可以", "能够", "应该", "必须"]
                if words[0] in non_object_verbs:
                    return False

        return True

    def _validate_collocation(self, sentence):
        """
        验证规则6：语义搭配验证（新增）

        基于语义搭配规则检查句子中的词语组合是否合理，
        解决"父亲召开你们"这种语法正确但语义搭配不当的问题。

        人类幼儿学习语言时，不仅学习语法规则，还会建立"语感"，
        知道哪些词语可以搭配，哪些不可以。这种搭配知识是通过
        大量的语言输入和模仿逐渐积累起来的。

        本方法实现的正是这种"语义搭配"机制：
            - 动词+名词：检查动词是否能和名词搭配（如"吃"只能搭配食物类）
            - 形容词+名词：检查形容词是否能修饰名词（如"美丽的"只能修饰事物）

        参数：
            sentence (str): 待验证的句子

        返回：
            bool: 是否通过验证
        """
        words = self._split_sentence(sentence)
        if len(words) < 2:
            return True

        for i in range(len(words) - 1):
            word1 = words[i]
            word2 = words[i + 1]

            pos1 = self.knowledge_loader.get_pos_of_word(word1)
            pos2 = self.knowledge_loader.get_pos_of_word(word2)

            # 检查动宾搭配（动词+名词）
            if pos1 == "v" and pos2 == "n":
                if not self.knowledge_loader.is_valid_collocation(word1, word2, "verb_object"):
                    return False

            # 检查修饰搭配（形容词+名词）
            if pos1 == "adj" and pos2 == "n":
                # 将形容词转换为带"的"的形式进行匹配
                adj_with_de = word1 + "的"
                if not self.knowledge_loader.is_valid_collocation(adj_with_de, word2, "adjective_noun"):
                    return False

        return True

    def _split_sentence(self, sentence):
        """
        将句子拆分为词语列表

        使用知识库中的词语进行匹配拆分（简单版本）。

        参数：
            sentence (str): 待拆分的句子

        返回：
            list: 词语列表
        """
        words = []
        remaining = sentence

        while remaining:
            matched = False
            # 优先尝试匹配更长的词语
            for length in range(min(len(remaining), 6), 0, -1):
                candidate = remaining[:length]
                if self.knowledge_loader.is_valid_word(candidate):
                    words.append(candidate)
                    remaining = remaining[length:]
                    matched = True
                    break
            if not matched:
                # 无法匹配，按单个字符拆分
                words.append(remaining[0])
                remaining = remaining[1:]

        return words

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
        return pos_names.get(pos, pos)
