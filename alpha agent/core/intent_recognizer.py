# -*- coding: utf-8 -*-
"""
阿尔法认知系统 - 意图识别引擎

本模块实现了 IntentRecognizer 类，负责将用户的自然语言输入转换为结构化的意图标签。

设计思想：
    - 从"指令机器"到"自然语言交互系统"的关键进化：
      传统的技能调度依赖死板的指令匹配（如必须说"用'明'组词"），
      而意图识别引擎能够理解用户的自然表达（如"帮我组个词"、"这个字怎么组词"）。

    - 意图分类体系：定义明确的意图标签（GREETING、WORD_BUILD、SENTENCE_BUILD等），
      将用户的各种表达方式映射到统一的意图标签上。

    - 实体提取：不仅识别意图，还从用户输入中提取关键参数（目标汉字、词语、文本），
      为后续技能执行提供必要的输入。

    - 可扩展性：意图规则可以动态添加，支持未来扩展新的意图类型。

在认知系统中的作用：
    意图识别引擎是阿尔法从"指令机器"进化为"自然语言交互系统"的核心组件：
    1. 接收用户的自然语言输入（如："解释下'你'这个字"）
    2. 解析意图（识别为 EXPLAIN_WORD）
    3. 提取实体（提取目标字"你"）
    4. 将结构化的意图和实体传递给技能调度器
    5. 调度器根据意图自动路由到对应的技能

    这种设计使得阿尔法能够理解用户的真实意图，而不是死板地匹配特定指令格式。
"""

import re


class Intent:
    """
    意图标签枚举类

    定义系统支持的所有意图类型，为意图识别提供统一的标签体系。
    """
    GREETING = "GREETING"
    WORD_BUILD = "WORD_BUILD"
    SENTENCE_BUILD = "SENTENCE_BUILD"
    READING = "READING"
    EXPLAIN_WORD = "EXPLAIN_WORD"
    PARSE_SENTENCE = "PARSE_SENTENCE"
    UNKNOWN = "UNKNOWN"


class IntentRecognizer:
    """
    意图识别引擎

    负责解析用户输入，识别意图并提取目标实体。
    """

    def __init__(self):
        """
        初始化意图识别引擎

        定义意图识别规则，每个规则包含：
        - 意图标签
        - 关键词列表（用于匹配）
        - 正则表达式（用于更精确的匹配和实体提取）
        - 参数提取类型（char/word/text）
        """
        # 意图规则库
        # 每个规则包含：意图标签、关键词列表、正则表达式、参数提取类型
        self.intent_rules = [
            {
                "intent": Intent.GREETING,
                "keywords": ["你好", "您好", "哈喽", "嗨", "早安", "晚安", "hello", "hi"],
                "patterns": [
                    r'^(你好|您好|哈喽|嗨|早安|晚安|hello|hi)\s*[！!。.]?$',
                    r'^(嗨|哈喽)\s+阿尔法',
                ],
                "param_type": None,
            },
            {
                "intent": Intent.WORD_BUILD,
                "keywords": ["组词", "组个词", "组词语", "组几个词", "搭配", "字组词", "汉字组词"],
                "patterns": [
                    r'(用|给|帮我)\s*["\']([\u4e00-\u9fff])["\']\s*(组词|组个词|组词语)',
                    r'["\']([\u4e00-\u9fff])["\']\s*(组词|组个词)',
                    r'(组词|组个词)\s*["\']([\u4e00-\u9fff])["\']',
                    r'这个\s*(字|汉字)\s*(怎么|如何)\s*(组词|搭配)',
                    r'帮我\s*(用|给)\s*(\S+)\s*(组词|组个词)',
                ],
                "param_type": "char",
            },
            {
                "intent": Intent.SENTENCE_BUILD,
                "keywords": ["造句", "造个句子", "造句子", "写句子", "组句子", "用...写句子"],
                "patterns": [
                    r'(用|给|帮我)\s*["\']([\u4e00-\u9fff]+)["\']\s*(造句|造个句子|写句子)',
                    r'["\']([\u4e00-\u9fff]+)["\']\s*(造句|造个句子)',
                    r'(造句|造个句子)\s*["\']([\u4e00-\u9fff]+)["\']',
                    r'帮我\s*(用|给)\s*(\S+)\s*(造句|造个句子)',
                    r'(用|拿)\s*(\S+)\s*(写|造)\s*(句子|一段话)',
                ],
                "param_type": "word",
            },
            {
                "intent": Intent.PARSE_SENTENCE,
                "keywords": ["解析", "分析句子", "理解这句话", "这句话什么意思", "句子结构", "句法分析"],
                "patterns": [
                    r'(解析|分析)\s*(句子|这句话)',
                    r'(理解|解释)\s*(这句话|这个句子)',
                    r'(这句话|这个句子)\s*(什么意思|怎么理解)',
                    r'(句子|这句话)\s*(结构|语法|句法)',
                    r'帮我\s*(解析|分析|理解)\s*(一下)\s*(句子|这句话)',
                ],
                "param_type": "text",
            },
            {
                "intent": Intent.READING,
                "keywords": ["阅读", "理解", "读", "分析", "看看", "解读", "读懂"],
                "patterns": [
                    r'(阅读|理解|分析)\s*[：:]\s*["\']?([\u4e00-\u9fff]+)["\']?',
                    r'(阅读|理解|分析)\s*(这段|这个)\s*(文字|话|内容)\s*[：:]\s*["\']?([\u4e00-\u9fff]+)["\']?',
                    r'(读|看看)\s*["\']([\u4e00-\u9fff]+)["\']',
                    r'帮我\s*(阅读|理解|分析)\s*(一下|一下下)\s*["\']?([\u4e00-\u9fff]+)["\']?',
                ],
                "param_type": "text",
            },
            {
                "intent": Intent.EXPLAIN_WORD,
                "keywords": ["解释", "什么意思", "啥意思", "什么是", "意思是", "说明", "含义"],
                "patterns": [
                    r'(解释|说明)\s*["\']([\u4e00-\u9fff]+)["\']',
                    r'["\']([\u4e00-\u9fff]+)["\']\s*(什么意思|啥意思|意思是)',
                    r'(什么是|什么叫)\s*["\']?([\u4e00-\u9fff]+)["\']?',
                    r'(解释一下|说明一下)\s*(这个|那个)\s*(字|词|词语)\s*["\']?([\u4e00-\u9fff]+)["\']?',
                    r'["\']([\u4e00-\u9fff]+)["\']\s*(是什么|代表什么|含义是)',
                ],
                "param_type": "word",
            },
        ]

    def parse_intent(self, user_input):
        """
        解析用户输入，识别意图并提取目标实体

        参数：
            user_input (str): 用户的自然语言输入

        返回：
            dict: 包含意图标签和目标实体的字典：
                {
                    "intent": str,      # 意图标签（如 Intent.WORD_BUILD）
                    "entity": str,      # 提取的目标实体（如目标汉字、词语、文本）
                    "confidence": float # 置信度（0-1）
                    "param_type": str   # 参数类型（char/word/text/None）
                }
        """
        user_input = user_input.strip()

        if not user_input:
            return {
                "intent": Intent.UNKNOWN,
                "entity": None,
                "confidence": 0.0,
                "param_type": None,
            }

        # 遍历意图规则，尝试匹配
        for rule in self.intent_rules:
            # 首先检查关键词匹配
            for keyword in rule["keywords"]:
                if keyword in user_input:
                    # 找到了关键词，尝试提取实体
                    entity = self._extract_entity(user_input, rule)
                    confidence = self._calculate_confidence(user_input, rule)

                    return {
                        "intent": rule["intent"],
                        "entity": entity,
                        "confidence": confidence,
                        "param_type": rule["param_type"],
                    }

            # 如果关键词不匹配，尝试正则表达式匹配
            for pattern in rule["patterns"]:
                match = re.search(pattern, user_input)
                if match:
                    # 提取实体（取最后一个捕获组，通常是目标字/词）
                    groups = match.groups()
                    entity = groups[-1] if groups else None
                    confidence = 0.9

                    return {
                        "intent": rule["intent"],
                        "entity": entity,
                        "confidence": confidence,
                        "param_type": rule["param_type"],
                    }

        # 没有匹配到任何意图
        return {
            "intent": Intent.UNKNOWN,
            "entity": None,
            "confidence": 0.0,
            "param_type": None,
        }

    def _extract_entity(self, user_input, rule):
        """
        从用户输入中提取目标实体

        参数：
            user_input (str): 用户输入
            rule (dict): 意图规则

        返回：
            str or None: 提取的目标实体
        """
        param_type = rule["param_type"]

        if param_type == "char":
            # 提取单个汉字
            return self._extract_char(user_input)
        elif param_type == "word":
            # 提取词语
            return self._extract_word(user_input)
        elif param_type == "text":
            # 提取整段文本
            return self._extract_text(user_input)
        else:
            # 不需要提取实体（如 GREETING）
            return None

    def _extract_char(self, user_input):
        """
        从输入中提取单个汉字

        参数：
            user_input (str): 用户输入

        返回：
            str or None: 提取的汉字
        """
        # 优先从引号中提取
        match = re.search(r"['\"]([\u4e00-\u9fff])['\"]", user_input)
        if match:
            return match.group(1)

        # 提取所有汉字，返回最后一个
        chars = re.findall(r'[\u4e00-\u9fff]', user_input)
        if chars:
            return chars[-1]

        return None

    def _extract_word(self, user_input):
        """
        从输入中提取词语

        参数：
            user_input (str): 用户输入

        返回：
            str or None: 提取的词语
        """
        # 优先从引号中提取
        match = re.search(r"['\"]([\u4e00-\u9fff]+)['\"]", user_input)
        if match:
            return match.group(1)

        # 提取连续的汉字
        words = re.findall(r'[\u4e00-\u9fff]+', user_input)
        if words:
            # 返回最长的连续汉字序列（通常是目标词语）
            return max(words, key=len)

        return None

    def _extract_text(self, user_input):
        """
        从输入中提取整段文本

        参数：
            user_input (str): 用户输入

        返回：
            str: 提取的文本
        """
        # 从冒号后面提取
        if "：" in user_input:
            return user_input.split("：", 1)[1].strip()
        if ":" in user_input:
            return user_input.split(":", 1)[1].strip()

        # 从引号中提取
        match = re.search(r"['\"]([\u4e00-\u9fff]+)['\"]", user_input)
        if match:
            return match.group(1)

        # 去掉关键词后返回剩余内容
        for rule in self.intent_rules:
            for keyword in rule["keywords"]:
                if keyword in user_input:
                    text = user_input.replace(keyword, "").strip()
                    # 去掉"用"、"给"、"帮我"等前缀
                    for prefix in ["用", "给", "帮我", "帮你", "一下", "一下下"]:
                        if text.startswith(prefix):
                            text = text[len(prefix):].strip()
                    return text

        return user_input.strip()

    def _calculate_confidence(self, user_input, rule):
        """
        计算意图匹配的置信度

        参数：
            user_input (str): 用户输入
            rule (dict): 意图规则

        返回：
            float: 置信度（0-1）
        """
        # 如果匹配了正则表达式，置信度为 0.9
        for pattern in rule["patterns"]:
            if re.search(pattern, user_input):
                return 0.9

        # 如果匹配了关键词，置信度根据匹配的关键词数量计算
        matched_keywords = 0
        for keyword in rule["keywords"]:
            if keyword in user_input:
                matched_keywords += 1

        if matched_keywords >= 2:
            return 0.85
        elif matched_keywords == 1:
            return 0.7

        return 0.5

    def get_intent_name(self, intent):
        """
        获取意图的中文名称

        参数：
            intent (str): 意图标签

        返回：
            str: 中文名称
        """
        intent_names = {
            Intent.GREETING: "打招呼",
            Intent.WORD_BUILD: "组词",
            Intent.SENTENCE_BUILD: "造句",
            Intent.READING: "阅读",
            Intent.EXPLAIN_WORD: "解释词语",
            Intent.PARSE_SENTENCE: "解析句子",
            Intent.UNKNOWN: "未知",
        }
        return intent_names.get(intent, "未知")
