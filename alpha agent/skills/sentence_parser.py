# -*- coding: utf-8 -*-
"""
阿尔法认知系统 - 句子语义解析技能（升级版）

本模块实现了 SentenceParserSkill 类，负责解析句子的深层语义结构。

核心进化：从"死记硬背语法"到"动态学习与理解语法"
    传统的语法分析依赖预设的关键词列表（如"是"、"吃"），遇到复杂句子就会失败。
    通过引入"词性识别 + 动词核心提取 + 动态学习"机制，阿尔法能够：
    
    1. 词性识别：建立基础词性字典，识别名词、动词、形容词等
    2. 动词核心提取：找到句子中的核心动词，以此为中心提取主干结构
    3. 动态学习：遇到未知词汇或复杂结构时，触发学习模式，记录待学习内容
    
    这种机制模拟了人类学生从"死记硬背"走向"理解语法"的过程：
    - 初期：只能识别少量固定词汇和句型
    - 学习中：遇到新词汇时主动记录，等待老师教导
    - 成长后：通过学习积累，能够理解越来越复杂的句子

语义角色体系：
    - 动作句（主谓宾结构）：Subject(主体) + Action(动作) + Object(宾语)
      示例："阿尔法具备能力" → Subject="阿尔法", Action="具备", Object="能力"
    
    - 判断句（主系表结构）：Subject(主体) + Copula(系动词) + Attribute(属性)
      示例："你是好人" → Subject="你", Copula="是", Attribute="好人"

    - 关系句（主谓结构）：Subject(主体) + Predicate(谓语)
      示例："太阳升起" → Subject="太阳", Predicate="升起"

在认知系统中的作用：
    句子语义解析技能是阿尔法从"语言理解"进化到"语义理解"的关键一步：
    1. 接收一个完整的句子（如："阿尔法现在真正具备了句子语义解析能力"）
    2. 分词并标注词性
    3. 寻找核心动词（"具备"）
    4. 提取主干结构（主体="阿尔法"，宾语="句子语义解析能力"）
    5. 识别未知词汇并触发学习模式
    6. 生成语义解释
"""

import re

from skills.base_skill import BaseSkill


class SentenceParserSkill(BaseSkill):
    """
    句子语义解析技能（升级版）

    负责解析句子的深层语义结构，提取语义角色并生成解释。
    具备动态学习能力，能够识别未知词汇并记录待学习内容。
    """

    def __init__(self, knowledge_loader):
        """
        初始化句子语义解析技能

        参数：
            knowledge_loader (KnowledgeLoader): 知识加载器实例，用于
                查询词语含义和对象属性
        """
        super().__init__("句子语义解析技能")
        self.knowledge_loader = knowledge_loader

        # ============================================================
        # 基础词性字典（POS Dictionary）
        # ============================================================
        # 这是阿尔法的"词汇基础"，包含常见词汇的词性标注
        # 随着学习，这个字典会不断扩大
        self.pos_dictionary = {
            # 名词（n）
            "阿尔法": "n",
            "句子": "n",
            "能力": "n",
            "苹果": "n",
            "太阳": "n",
            "石头": "n",
            "小狗": "n",
            "水": "n",
            "树": "n",
            "书": "n",
            "汽车": "n",
            "面包": "n",
            "房子": "n",
            "人": "n",
            "朋友": "n",
            "老师": "n",
            "学生": "n",
            "医生": "n",
            "知识": "n",
            "技能": "n",
            "语言": "n",
            "文字": "n",
            "词语": "n",
            "语法": "n",
            "语义": "n",
            "解析": "n",
            "理解": "n",
            "学习": "n",
            "提升": "n",
            "苹果汁": "n",
            "果树": "n",
            "果园": "n",

            # 动词（v）
            "具备": "v",
            "学习": "v",
            "提升": "v",
            "吃": "v",
            "喝": "v",
            "打": "v",
            "写": "v",
            "读": "v",
            "看": "v",
            "拿": "v",
            "放": "v",
            "跑": "v",
            "跳": "v",
            "走": "v",
            "说": "v",
            "听": "v",
            "想": "v",
            "做": "v",
            "喜欢": "v",
            "讨厌": "v",
            "爱": "v",
            "恨": "v",
            "买": "v",
            "卖": "v",
            "开": "v",
            "关": "v",
            "学": "v",
            "教": "v",
            "问": "v",
            "答": "v",
            "解析": "v",
            "理解": "v",
            "分析": "v",
            "识别": "v",
            "提取": "v",
            "生成": "v",
            "拥有": "v",
            "获得": "v",
            "形成": "v",
            "发展": "v",
            "变化": "v",
            "出现": "v",
            "消失": "v",
            "存在": "v",
            "发生": "v",
            "生长": "v",
            "死亡": "v",
            "运动": "v",
            "流动": "v",
            "升起": "v",
            "落下": "v",

            # 形容词（adj）
            "真正": "adj",
            "好": "adj",
            "坏": "adj",
            "红": "adj",
            "蓝": "adj",
            "绿": "adj",
            "大": "adj",
            "小": "adj",
            "高": "adj",
            "矮": "adj",
            "长": "adj",
            "短": "adj",
            "快乐": "adj",
            "悲伤": "adj",
            "聪明": "adj",
            "美丽": "adj",
            "善良": "adj",
            "勇敢": "adj",
            "温暖": "adj",
            "寒冷": "adj",
            "明亮": "adj",
            "黑暗": "adj",
            "复杂": "adj",
            "简单": "adj",
            "重要": "adj",
            "有趣": "adj",

            # 副词（adv）
            "现在": "adv",
            "已经": "adv",
            "正在": "adv",
            "将要": "adv",
            "刚刚": "adv",
            "经常": "adv",
            "偶尔": "adv",
            "非常": "adv",
            "很": "adv",
            "太": "adv",
            "更加": "adv",
            "逐渐": "adv",
            "快速": "adv",
            "缓慢": "adv",

            # 代词（pron）
            "我": "pron",
            "你": "pron",
            "他": "pron",
            "她": "pron",
            "它": "pron",
            "我们": "pron",
            "你们": "pron",
            "他们": "pron",

            # 系动词（copula）
            "是": "copula",
            "为": "copula",
            "叫做": "copula",
            "称为": "copula",
            "乃是": "copula",
            "即是": "copula",

            # 助词（aux）
            "的": "aux",
            "了": "aux",
            "过": "aux",
            "着": "aux",
            "吗": "aux",
            "呢": "aux",
            "吧": "aux",
        }

        # ============================================================
        # 同步知识库词汇（Knowledge Synchronization）
        # ============================================================
        # 将知识库中的词汇同步到技能内部的词性字典，确保知识的一致性
        # 技能内部的词性字典是解析的基础，知识库是持久化的知识存储
        # 这种双向同步机制确保了学习的知识不会丢失
        self._sync_knowledge_to_skill()

        # ============================================================
        # 待学习词库（Learning Queue）
        # ============================================================
        # 当阿尔法遇到未收录的词汇时，会将其加入待学习词库
        # 等待外部调用 learn_new_word 方法来学习
        self.learning_queue = {}

        # ============================================================
        # 学习状态记录
        # ============================================================
        # 记录当前解析过程中的学习状态
        self.current_learning_status = {
            "unknown_words": [],
            "complex_structure": False,
            "learning_hints": [],
        }

        # 语义角色类型定义
        self.semantic_roles = {
            "SUBJECT": "主体",
            "ATTRIBUTE": "属性",
            "COPULA": "系动词",
            "AGENT": "施事者",
            "ACTION": "动作",
            "PATIENT": "受事者",
            "OBJECT": "宾语",
            "PREDICATE": "谓语",
            "MODIFIER": "修饰语",
        }

        # 人称代词映射（指代消解）
        self.pronouns = {
            "我": "说话者",
            "你": "听话者",
            "他": "第三人称男性",
            "她": "第三人称女性",
            "它": "第三人称非人类",
            "我们": "说话者们",
            "你们": "听话者们",
            "他们": "第三人称们",
        }

        # 常见属性词的解释（用于语义验证）
        self.attribute_explanations = {
            "好人": "品德高尚、心地善良的人",
            "坏人": "品德败坏、心地邪恶的人",
            "朋友": "关系亲密、彼此信任的人",
            "老师": "传授知识、教育学生的人",
            "学生": "学习知识、接受教育的人",
            "医生": "治病救人、救死扶伤的人",
            "快乐": "感到幸福和满足的状态",
            "悲伤": "感到难过和痛苦的状态",
            "聪明": "智力高、反应快的特质",
            "美丽": "外表好看、令人愉悦的特质",
            "善良": "心地好、乐于助人的特质",
            "勇敢": "不怕困难、敢于担当的特质",
        }

    def execute(self, sentence):
        """
        执行句子语义解析（核心方法）

        接收一个完整的句子，执行以下步骤解析：
        1. 分词并标注词性
        2. 寻找核心动词，识别句子主干
        3. 提取语义角色（主体、动作、宾语等）
        4. 识别未知词汇，触发学习模式
        5. 生成语义解释

        参数：
            sentence (str): 要解析的完整句子，例如：
                - "你是好人"
                - "我吃苹果"
                - "太阳升起"
                - "阿尔法现在真正具备了句子语义解析能力"

        返回：
            dict: 结构化的语义解析结果，包含：
                {
                    "success": bool,
                    "original_sentence": str,
                    "sentence_type": str,
                    "semantic_roles": dict,
                    "explanation": str,
                    "learning_status": dict,
                    "result": dict
                }
        """
        if not sentence or not isinstance(sentence, str):
            return {
                "success": False,
                "result": {},
                "message": "请提供一个完整的句子让我解析。"
            }

        sentence = sentence.strip()

        # 重置学习状态
        self._reset_learning_status()

        # 步骤1：分词并标注词性
        words_with_pos = self._tokenize_and_tag(sentence)

        # 步骤2：寻找核心动词，识别句子主干
        core_verb = self._find_core_verb(words_with_pos)
        sentence_type = self._determine_sentence_type(core_verb)

        # 步骤3：提取语义角色（基于词性的主干提取）
        semantic_roles = self._extract_semantic_roles(sentence, words_with_pos, core_verb)

        # 步骤4：识别未知词汇，触发学习模式
        self._identify_unknown_words(words_with_pos)

        # 步骤5：语义验证与解释
        explanation = self._generate_explanation(sentence, sentence_type, semantic_roles)

        # 构建返回结果（包含学习状态）
        result = {
            "original_sentence": sentence,
            "sentence_type": sentence_type,
            "semantic_roles": semantic_roles,
            "explanation": explanation,
            "learning_status": self.current_learning_status,
            "words_with_pos": words_with_pos,
        }

        # 生成消息（包含学习提示）
        message = f"已完成句子语义解析，句型为：{sentence_type}"
        if self.current_learning_status["unknown_words"]:
            message += f" 📝 学习提示：发现未收录的词汇：{'、'.join(self.current_learning_status['unknown_words'])}"
            message += "，已加入【待学习词库】。"

        return {
            "success": True,
            "result": result,
            "message": message
        }

    def _reset_learning_status(self):
        """
        重置学习状态（私有方法）

        在每次解析前重置学习状态记录。
        """
        self.current_learning_status = {
            "unknown_words": [],
            "complex_structure": False,
            "learning_hints": [],
        }

    def _tokenize_and_tag(self, sentence):
        """
        分词并标注词性（私有方法）

        将句子拆分成词语，并为每个词语标注词性。
        采用"最长匹配优先"策略：先尝试匹配最长的完整词语，
        如果不在字典中，再逐步缩短。

        参数：
            sentence (str): 要分词的句子

        返回：
            list: 包含词语和词性的列表，格式为 [(word, pos), ...]
        """
        words = []
        i = 0
        sentence_length = len(sentence)

        while i < sentence_length:
            # 跳过非中文字符
            if not '\u4e00' <= sentence[i] <= '\u9fff':
                i += 1
                continue

            # 最长匹配：从当前位置开始，尝试匹配最长的词语
            matched = False
            max_len = min(8, sentence_length - i)  # 最长8个字符

            for length in range(max_len, 0, -1):
                candidate = sentence[i:i+length]
                if candidate in self.pos_dictionary:
                    pos = self.pos_dictionary[candidate]
                    words.append((candidate, pos))
                    i += length
                    matched = True
                    break

            if not matched:
                # 如果没有匹配到任何词语，将单个字符作为未知词
                char = sentence[i]
                pos = self.pos_dictionary.get(char, "unknown")
                words.append((char, pos))
                i += 1

        return words

    def _find_core_verb(self, words_with_pos):
        """
        寻找核心动词（私有方法）

        在分词结果中找到核心动词，作为句子的语义中心。
        采用"优先选择第一个动词"策略，因为中文通常把核心动词放在主语后面。
        如果动词后面跟着助词（如"了"、"过"、"着"），则更可能是核心动词。

        参数：
            words_with_pos (list): 分词结果，格式为 [(word, pos), ...]

        返回：
            dict or None: 核心动词信息，包含 word、pos、index
        """
        verbs = []

        for index, (word, pos) in enumerate(words_with_pos):
            # 优先找动词
            if pos == "v":
                # 排除一些辅助动词
                if word not in ["的", "了", "过", "着"]:
                    # 计算得分
                    score = 1.0
                    
                    # 如果动词后面跟着助词"了"，更可能是核心动词
                    if index + 1 < len(words_with_pos):
                        next_word, next_pos = words_with_pos[index + 1]
                        if next_pos == "aux" and next_word in ["了", "过", "着"]:
                            score += 0.5
                    
                    # 如果动词前面有名词或代词（主语），更可能是核心动词
                    if index > 0:
                        prev_word, prev_pos = words_with_pos[index - 1]
                        if prev_pos in ["n", "pron"]:
                            score += 0.3
                    
                    verbs.append({
                        "word": word,
                        "pos": pos,
                        "index": index,
                        "score": score,
                    })
            # 其次找系动词
            elif pos == "copula":
                verbs.append({
                    "word": word,
                    "pos": pos,
                    "index": index,
                    "score": 0.8,
                })

        # 如果找到了动词，返回得分最高的那个
        if verbs:
            verbs.sort(key=lambda x: x["score"], reverse=True)
            return verbs[0]

        return None

    def _determine_sentence_type(self, core_verb):
        """
        判断句子类型（私有方法）

        根据核心动词的类型判断句子类型。

        参数：
            core_verb (dict or None): 核心动词信息

        返回：
            str: 句子类型名称
        """
        if core_verb is None:
            return "未知句型"

        if core_verb["pos"] == "copula":
            return "判断句（主系表）"
        elif core_verb["pos"] == "v":
            return "动作句（主谓宾）"
        else:
            return "关系句（主谓）"

    def _extract_semantic_roles(self, sentence, words_with_pos, core_verb):
        """
        提取语义角色（私有方法）

        基于词性标注和核心动词位置，提取句子的主干结构。

        参数：
            sentence (str): 原始句子
            words_with_pos (list): 分词结果
            core_verb (dict or None): 核心动词信息

        返回：
            dict: 语义角色字典
        """
        roles = {}

        if core_verb is None:
            # 没有找到核心动词，尝试提取最基本的结构
            return self._extract_basic_structure(words_with_pos)

        verb_word = core_verb["word"]
        verb_index = core_verb["index"]

        if core_verb["pos"] == "copula":
            # 判断句：提取主体和属性
            # 主体：动词前面的名词/代词
            subject = self._extract_subject(words_with_pos, verb_index)
            # 属性：动词后面的内容
            attribute = self._extract_attribute(words_with_pos, verb_index)

            roles = {
                "subject": self._resolve_pronoun(subject),
                "copula": verb_word,
                "attribute": attribute,
            }

        elif core_verb["pos"] == "v":
            # 动作句：提取主体和宾语
            # 主体：动词前面的名词/代词
            subject = self._extract_subject(words_with_pos, verb_index)
            # 宾语：动词后面的名词
            obj = self._extract_object(words_with_pos, verb_index)

            roles = {
                "subject": self._resolve_pronoun(subject),
                "action": verb_word,
                "object": obj if obj else "未知",
            }

        return roles

    def _extract_subject(self, words_with_pos, verb_index):
        """
        提取主体（私有方法）

        从动词前面的词语中提取主体（名词或代词）。

        参数：
            words_with_pos (list): 分词结果
            verb_index (int): 动词的位置

        返回：
            str: 主体
        """
        # 从动词前面寻找名词或代词
        for i in range(verb_index - 1, -1, -1):
            word, pos = words_with_pos[i]
            if pos in ["n", "pron"]:
                # 继续向前找，可能有多个名词组成的主语
                subject_words = []
                j = i
                while j >= 0 and words_with_pos[j][1] in ["n", "adj", "pron"]:
                    subject_words.insert(0, words_with_pos[j][0])
                    j -= 1
                return "".join(subject_words)

        # 如果找不到明确的名词，返回动词前面的所有内容
        if verb_index > 0:
            return "".join([word for word, _ in words_with_pos[:verb_index]])

        return "未知"

    def _extract_attribute(self, words_with_pos, verb_index):
        """
        提取属性（私有方法）

        从系动词后面的词语中提取属性。

        参数：
            words_with_pos (list): 分词结果
            verb_index (int): 动词的位置

        返回：
            str: 属性
        """
        if verb_index + 1 < len(words_with_pos):
            return "".join([word for word, _ in words_with_pos[verb_index + 1:]])
        return "未知"

    def _extract_object(self, words_with_pos, verb_index):
        """
        提取宾语（私有方法）

        从动词后面的词语中提取宾语（名词短语）。
        宾语可以是单个名词，也可以是名词短语（名词+形容词+名词等）。

        参数：
            words_with_pos (list): 分词结果
            verb_index (int): 动词的位置

        返回：
            str: 宾语
        """
        # 从动词后面开始提取
        obj_words = []
        in_object = False
        encountered_noun = False
        
        # 跳过动词后面的助词（如"了"、"过"、"着"）
        start_index = verb_index + 1
        while start_index < len(words_with_pos):
            word, pos = words_with_pos[start_index]
            if pos == "aux" and word in ["了", "过", "着"]:
                start_index += 1
            else:
                break

        for i in range(start_index, len(words_with_pos)):
            word, pos = words_with_pos[i]
            
            if pos == "n":
                # 名词：加入宾语
                obj_words.append(word)
                in_object = True
                encountered_noun = True
            elif pos == "adj" and in_object:
                # 形容词：如果已经在宾语中，可以作为修饰语
                obj_words.append(word)
            elif pos == "v" and encountered_noun:
                # 动词：如果已经遇到名词，可以作为宾语的一部分（动名词结构）
                obj_words.append(word)
            elif pos == "adv" and in_object:
                # 副词：如果已经在宾语中，可以作为修饰语
                obj_words.append(word)
            elif in_object and pos not in ["aux"]:
                # 遇到其他词性且已经在宾语中，停止
                break
            elif not in_object:
                # 还没进入宾语，继续找名词
                continue

        if obj_words:
            return "".join(obj_words)

        # 如果找不到明确的名词宾语，返回动词后面的所有内容（跳过助词）
        if start_index < len(words_with_pos):
            return "".join([word for word, _ in words_with_pos[start_index:]])

        return None

    def _extract_basic_structure(self, words_with_pos):
        """
        提取基本结构（私有方法）

        当无法找到核心动词时，尝试提取最基本的语义结构。

        参数：
            words_with_pos (list): 分词结果

        返回：
            dict: 语义角色字典
        """
        roles = {}

        # 找到第一个名词作为主体
        for word, pos in words_with_pos:
            if pos in ["n", "pron"]:
                roles["subject"] = self._resolve_pronoun(word)
                break

        # 其余内容作为描述
        if "subject" in roles:
            subject_found = False
            description_words = []
            for word, pos in words_with_pos:
                if word == roles["subject"] or (pos in ["n", "pron"] and not subject_found):
                    subject_found = True
                    continue
                description_words.append(word)
            if description_words:
                roles["description"] = "".join(description_words)

        return roles

    def _identify_unknown_words(self, words_with_pos):
        """
        识别未知词汇（私有方法）

        检测分词结果中标记为"unknown"的词汇，并将其加入待学习词库。

        参数：
            words_with_pos (list): 分词结果
        """
        unknown_words = []

        for word, pos in words_with_pos:
            if pos == "unknown" and word not in unknown_words:
                unknown_words.append(word)
                # 加入待学习词库
                if word not in self.learning_queue:
                    self.learning_queue[word] = {
                        "occurrences": 1,
                        "contexts": [],
                    }
                else:
                    self.learning_queue[word]["occurrences"] += 1

        if unknown_words:
            self.current_learning_status["unknown_words"] = unknown_words
            self.current_learning_status["learning_hints"].append(
                f"发现 {len(unknown_words)} 个未收录的词汇，已加入待学习词库。"
            )

    def learn_new_word(self, word, pos):
        """
        学习新词汇（公开方法）

        将新词汇及其词性加入词性字典，让阿尔法能够识别和理解这个词。
        同时同步到知识库（knowledge_loader），实现技能与知识的统一。

        参数：
            word (str): 要学习的词汇
            pos (str): 词性，可选值：n(名词)、v(动词)、adj(形容词)、
                       adv(副词)、pron(代词)、copula(系动词)、aux(助词)

        返回：
            bool: 是否学习成功
        """
        # 验证词性是否有效
        valid_pos = ["n", "v", "adj", "adv", "pron", "copula", "aux"]
        if pos not in valid_pos:
            return False

        # 将词汇加入技能内部的词性字典
        self.pos_dictionary[word] = pos

        # 同步到知识库（knowledge_loader）
        # 将 pron/copula/aux 转换为知识库支持的词性
        knowledge_pos = pos
        if pos in ["pron", "copula", "aux"]:
            knowledge_pos = "n"
        self.knowledge_loader.learn_new_word(word, knowledge_pos)

        # 从待学习词库中移除
        if word in self.learning_queue:
            del self.learning_queue[word]

        return True

    def _sync_knowledge_to_skill(self):
        """
        同步知识库词汇到技能（私有方法）

        将知识库（knowledge_loader）中的词汇同步到技能内部的词性字典，
        确保知识的一致性。技能内部的词性字典是解析的基础，知识库是持久化的知识存储。

        这种双向同步机制确保了：
        1. 技能启动时能够获取已学习的词汇
        2. 学习新词汇时能够同步到知识库持久化
        3. 避免重复学习和知识不一致
        """
        # 获取知识库中的所有词汇
        for word_item in self.knowledge_loader.base_words:
            word = word_item["word"]
            pos = word_item["pos"]
            # 如果词汇不在技能内部的词性字典中，添加进去
            if word not in self.pos_dictionary:
                self.pos_dictionary[word] = pos

    def get_learning_queue(self):
        """
        获取待学习词库（公开方法）

        返回：
            dict: 待学习词库，格式为 {word: {occurrences: int, contexts: list}}
        """
        return self.learning_queue

    def clear_learning_queue(self):
        """
        清空待学习词库（公开方法）
        """
        self.learning_queue = {}

    def _generate_explanation(self, sentence, sentence_type, semantic_roles):
        """
        生成语义解释（私有方法）

        根据句子类型和语义角色，生成对句子含义的解释。

        参数：
            sentence (str): 原始句子
            sentence_type (str): 句子类型
            semantic_roles (dict): 语义角色字典

        返回：
            str: 语义解释文本
        """
        if sentence_type == "判断句（主系表）":
            subject = semantic_roles.get("subject", "未知")
            attribute = semantic_roles.get("attribute", "未知")

            attr_explanation = self._get_attribute_explanation(attribute)

            if attr_explanation:
                return f"这句话是在描述'{subject}'的属性是'{attribute}'。{attr_explanation}"
            else:
                return f"这句话是在描述'{subject}'的属性是'{attribute}'。"

        elif sentence_type == "动作句（主谓宾）":
            subject = semantic_roles.get("subject", "未知")
            action = semantic_roles.get("action", "未知")
            obj = semantic_roles.get("object", "未知")

            action_info = self._get_action_info(action)
            obj_info = self._get_object_info(obj)

            parts = []
            parts.append(f"这句话描述了一个动作：'{subject}'正在'{action}'")
            if obj != "未知":
                parts.append(f"'{obj}'")
            if action_info:
                parts.append(f"。{action_info}")
            if obj_info:
                parts.append(f"（{obj_info}）")

            return "".join(parts)

        elif sentence_type == "关系句（主谓）":
            subject = semantic_roles.get("subject", "未知")
            predicate = semantic_roles.get("predicate", "未知")

            return f"这句话描述了'{subject}'的状态或行为：'{predicate}'。"

        else:
            subject = semantic_roles.get("subject", "未知")
            description = semantic_roles.get("description", "")
            return f"这句话的主体是'{subject}'，描述内容是'{description}'。"

    def _get_attribute_explanation(self, attribute):
        """
        获取属性的解释（私有方法）

        从预定义的属性解释字典或知识库中查询属性的含义。

        参数：
            attribute (str): 属性词

        返回：
            str or None: 属性的解释，如果查不到则返回 None
        """
        if attribute in self.attribute_explanations:
            return f"'{attribute}'指的是{self.attribute_explanations[attribute]}。"

        if self.knowledge_loader.has_object(attribute):
            attrs = self.knowledge_loader.get_object_attributes(attribute)
            if attrs:
                category = attrs.get("category", "")
                visual = attrs.get("visual", [])
                if category or visual:
                    desc_parts = []
                    if category:
                        desc_parts.append(f"属于'{category}'类")
                    if visual:
                        desc_parts.append(f"具有以下特征：{', '.join(visual[:3])}")
                    return f"'{attribute}'{''.join(desc_parts)}。"

        pos = self.knowledge_loader.get_pos_of_word(attribute)
        if pos:
            pos_name = self._get_pos_name(pos)
            return f"'{attribute}'是一个{pos_name}。"

        return None

    def _get_action_info(self, action):
        """
        获取动作的信息（私有方法）

        从知识库中查询动作的相关信息。

        参数：
            action (str): 动作动词

        返回：
            str or None: 动作的信息，如果查不到则返回 None
        """
        # 首先检查词性字典
        if action in self.pos_dictionary:
            pos = self.pos_dictionary[action]
            if pos == "v":
                return f"'{action}'是一个动作动词"

        # 然后查询知识库
        pos = self.knowledge_loader.get_pos_of_word(action)
        if pos and pos.startswith("v"):
            return f"'{action}'是一个动作动词"

        return None

    def _get_object_info(self, obj):
        """
        获取宾语的信息（私有方法）

        从对象属性图谱中查询宾语的相关信息。

        参数：
            obj (str): 宾语

        返回：
            str or None: 宾语的信息，如果查不到则返回 None
        """
        if self.knowledge_loader.has_object(obj):
            attrs = self.knowledge_loader.get_object_attributes(obj)
            if attrs:
                category = attrs.get("category", "")
                return f"{obj}是{category}"

        return None

    def _get_pos_name(self, pos):
        """
        获取词性的中文名称（私有方法）

        参数：
            pos (str): 词性代码

        返回：
            str: 词性的中文名称
        """
        pos_names = {
            "n": "名词",
            "v": "动词",
            "adj": "形容词",
            "adv": "副词",
            "pron": "代词",
            "prep": "介词",
            "conj": "连词",
            "num": "数词",
            "quant": "量词",
            "copula": "系动词",
            "aux": "助词",
            "unknown": "未知词性",
        }
        return pos_names.get(pos, pos)

    def _resolve_pronoun(self, word):
        """
        指代消解（私有方法）

        将人称代词转换为更明确的指代对象。

        参数：
            word (str): 可能是代词的词语

        返回：
            str: 消解后的指代对象
        """
        return self.pronouns.get(word, word)

    def get_sentence_type(self, sentence):
        """
        获取句子类型（公开方法）

        参数：
            sentence (str): 要分析的句子

        返回：
            str: 句子类型名称
        """
        words_with_pos = self._tokenize_and_tag(sentence)
        core_verb = self._find_core_verb(words_with_pos)
        return self._determine_sentence_type(core_verb)

    def get_pos_of_word(self, word):
        """
        获取词语的词性（公开方法）

        参数：
            word (str): 要查询的词语

        返回：
            str or None: 词性，如果查不到则返回 None
        """
        return self.pos_dictionary.get(word)
