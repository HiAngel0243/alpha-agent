# -*- coding: utf-8 -*-
"""
阿尔法认知系统 - 技能调度器模块（升级版）

本模块实现了基于意图识别的动态路由引擎，是阿尔法从"指令机器"进化为"自然语言交互系统"的关键组件。

设计思想：
    - 意图识别与技能执行分离：调度器不再依赖死板的关键词匹配，
      而是通过意图识别引擎理解用户的真实意图。

    - 动态路由：根据识别到的意图标签（如 EXPLAIN_WORD），自动路由到
      对应的技能执行，无需用户使用特定的指令格式。

    - 实体提取：意图识别引擎不仅识别意图，还从用户输入中提取关键参数，
      为技能执行提供必要的输入。

    - 可扩展性：通过注册新的意图-技能映射，可以轻松扩展系统能力。

在认知系统中的作用：
    技能调度器是连接"用户意图"和"技能执行"的桥梁。它扮演着"智能路由器"的角色：
    1. 接收用户的自然语言输入（如："解释下'你'这个字"）
    2. 调用意图识别引擎解析意图（识别为 EXPLAIN_WORD）
    3. 获取提取的目标实体（如"你"）
    4. 根据意图标签自动路由到对应的技能（如 WordExplainerSkill）
    5. 将任务交给技能执行，并返回结果
    6. 如果无法识别意图，返回友好的提示信息

    这种设计使得阿尔法能够理解用户的真实意图，而不是死板地匹配特定指令格式。
"""

import re

from skills.dynamic_word_builder import DynamicWordBuilderSkill
from skills.sentence_builder import SentenceBuilderSkill
from skills.reading_skill import ReadingSkill
from skills.word_explainer import WordExplainerSkill
from skills.sentence_parser import SentenceParserSkill
from core.intent_recognizer import IntentRecognizer, Intent


class SkillDispatcher:
    """
    技能调度器（基于意图识别的动态路由）

    负责将用户意图路由到对应的技能执行，是阿尔法系统中技能执行的入口。
    """

    def __init__(self, knowledge_loader):
        """
        初始化技能调度器

        参数：
            knowledge_loader (KnowledgeLoader): 知识加载器实例，用于
                初始化需要知识库的技能

        创建意图识别引擎和技能注册表。
        技能注册表采用字典结构：意图标签 → (技能实例, 参数提取类型)，便于快速路由。
        """
        # 意图识别引擎
        self.intent_recognizer = IntentRecognizer()

        # 技能注册表：存储意图标签到技能实例的映射
        # key: 意图标签（如 Intent.WORD_BUILD）
        # value: (技能实例, 参数提取类型)，参数提取类型为 "char"、"word" 或 "text"
        self.skill_registry = {}

        # 接收知识加载器实例（依赖注入）
        self.knowledge_loader = knowledge_loader

        # 注册初始技能
        self._register_initial_skills()

    def _register_initial_skills(self):
        """
        注册初始技能（私有方法）

        在系统启动时，自动注册所有内置技能。
        每个技能与一个意图标签关联，实现意图到技能的动态路由。
        """
        # 注册动态组词技能
        # 关联意图：WORD_BUILD
        # 需要提取单个汉字作为参数
        word_builder = DynamicWordBuilderSkill(self.knowledge_loader)
        self.register_skill(
            skill=word_builder,
            intent=Intent.WORD_BUILD,
            param_type="char"
        )

        # 注册造句技能
        # 关联意图：SENTENCE_BUILD
        # 需要提取词语作为参数
        sentence_builder = SentenceBuilderSkill(self.knowledge_loader)
        self.register_skill(
            skill=sentence_builder,
            intent=Intent.SENTENCE_BUILD,
            param_type="word"
        )

        # 注册阅读理解技能
        # 关联意图：READING
        # 需要提取整段文本作为参数
        reading_skill = ReadingSkill(self.knowledge_loader)
        self.register_skill(
            skill=reading_skill,
            intent=Intent.READING,
            param_type="text"
        )

        # 注册词语解释技能
        # 关联意图：EXPLAIN_WORD
        # 需要提取词语作为参数
        word_explainer = WordExplainerSkill(self.knowledge_loader)
        self.register_skill(
            skill=word_explainer,
            intent=Intent.EXPLAIN_WORD,
            param_type="word"
        )

        # 注册句子语义解析技能
        # 关联意图：PARSE_SENTENCE
        # 需要提取整段文本（句子）作为参数
        sentence_parser = SentenceParserSkill(self.knowledge_loader)
        self.register_skill(
            skill=sentence_parser,
            intent=Intent.PARSE_SENTENCE,
            param_type="text"
        )

    def register_skill(self, skill, intent, param_type="char"):
        """
        注册技能（公开方法）

        将一个技能实例与一个意图标签关联，加入技能注册表。
        这是未来扩展技能的主要方式——只需创建新的 Skill 子类，
        然后调用此方法注册即可。

        参数：
            skill (BaseSkill): 要注册的技能实例，必须继承自 BaseSkill
            intent (str): 与此技能关联的意图标签（如 Intent.WORD_BUILD）
            param_type (str): 参数提取类型，"char" 表示提取单个汉字，
                "word" 表示提取词语，"text" 表示提取整段文本，默认为 "char"
        """
        self.skill_registry[intent] = (skill, param_type)

    def _extract_entity(self, user_input, param_type):
        """
        根据参数类型从用户输入中提取目标实体

        参数：
            user_input (str): 用户的自然语言输入
            param_type (str): 参数类型（char/word/text）

        返回：
            str or None: 提取到的目标实体
        """
        if param_type == "char":
            return self._extract_char(user_input)
        elif param_type == "word":
            return self._extract_word(user_input)
        elif param_type == "text":
            return self._extract_text(user_input)
        else:
            return None

    def _extract_char(self, task_description):
        """
        从任务描述中提取目标汉字（私有方法）

        参数：
            task_description (str): 用户的自然语言指令

        返回：
            str or None: 提取到的目标汉字
        """
        match = re.search(r"['\"]([\u4e00-\u9fff])['\"]", task_description)
        if match:
            return match.group(1)

        chars = re.findall(r'[\u4e00-\u9fff]', task_description)
        if chars:
            return chars[-1]

        return None

    def _extract_word(self, task_description):
        """
        从任务描述中提取目标词语（私有方法）

        参数：
            task_description (str): 用户的自然语言指令

        返回：
            str or None: 提取到的目标词语
        """
        match = re.search(r"['\"]([\u4e00-\u9fff]+)['\"]", task_description)
        if match:
            return match.group(1)

        words = self.knowledge_loader.get_all_words()
        sorted_words = sorted(words, key=lambda x: len(x), reverse=True)
        for word in sorted_words:
            if word in task_description:
                return word

        chars = re.findall(r'[\u4e00-\u9fff]+', task_description)
        if chars:
            return max(chars, key=len)

        return None

    def _extract_text(self, task_description):
        """
        从任务描述中提取整段文本（私有方法）

        参数：
            task_description (str): 用户的自然语言指令

        返回：
            str: 提取到的文本内容
        """
        if "：" in task_description:
            return task_description.split("：", 1)[1].strip()
        if ":" in task_description:
            return task_description.split(":", 1)[1].strip()

        match = re.search(r"['\"]([\u4e00-\u9fff]+)['\"]", task_description)
        if match:
            return match.group(1)

        for keyword in ["阅读", "理解", "分析", "读", "看看", "解析", "句子", "这句话"]:
            if keyword in task_description:
                text = task_description.replace(keyword, "").strip()
                for prefix in ["用", "给", "帮我", "这段", "这个", "一下"]:
                    if text.startswith(prefix):
                        text = text[len(prefix):].strip()
                return text

        return task_description.strip()

    def dispatch(self, user_input):
        """
        核心调度方法（基于意图识别的动态路由）

        接收用户的自然语言输入，通过意图识别引擎理解用户意图，
        并自动路由到对应的技能执行任务。

        参数：
            user_input (str): 用户的自然语言输入，例如：
                - "你好"
                - "用'明'组词"
                - "帮我组个词"
                - "这个字怎么组词"
                - "用'喜欢'造句"
                - "解释下'你'这个字"
                - "什么是'幸福'"
                - "阅读：我喜欢明亮的太阳"

        返回：
            dict: 技能执行结果，或无法识别意图时的提示信息。
                  格式与技能 execute 方法的返回格式一致：
                  {
                      "success": bool,
                      "result": any,
                      "message": str
                  }

        意图识别与动态路由流程：
            1. 调用意图识别引擎解析用户输入
            2. 获取意图标签和目标实体
            3. 根据意图标签查找对应的技能
            4. 调用技能执行任务
            5. 返回执行结果
        """
        # 步骤1：调用意图识别引擎解析用户输入
        intent_result = self.intent_recognizer.parse_intent(user_input)
        intent = intent_result["intent"]
        entity = intent_result["entity"]
        confidence = intent_result["confidence"]
        param_type = intent_result["param_type"]

        # 打印调试信息（可选）
        intent_name = self.intent_recognizer.get_intent_name(intent)
        print(f"\n🎯 [意图识别] 意图：{intent_name} ({intent})，实体：{entity}，置信度：{confidence:.2f}")

        # 步骤2：根据意图标签路由到对应的技能
        if intent == Intent.GREETING:
            # 打招呼意图，直接返回问候回复
            return self._handle_greeting(user_input)

        if intent in self.skill_registry:
            # 找到对应的技能
            skill, required_param_type = self.skill_registry[intent]

            # 步骤3：提取目标实体
            if required_param_type:
                # 如果技能需要参数，从用户输入中提取
                target = self._extract_entity(user_input, required_param_type)
                if target is None and required_param_type != "text":
                    return {
                        "success": False,
                        "result": [],
                        "message": f"🤔 我理解你的意图是'{intent_name}'，但我没找到目标{'字' if required_param_type == 'char' else '词'}。你可以说：'{self._get_example(intent)}'"
                    }
                if not target and required_param_type == "text":
                    return {
                        "success": False,
                        "result": [],
                        "message": "🤔 我理解你的意图是'阅读'，但我没找到要阅读的文本。你可以说：'阅读：我喜欢读书'"
                    }
            else:
                target = None

            # 步骤4：调用技能执行任务
            return skill.execute(target)

        # 步骤5：无法识别意图
        return self._handle_unknown_intent()

    def _handle_greeting(self, user_input):
        """
        处理打招呼意图

        参数：
            user_input (str): 用户输入

        返回：
            dict: 问候回复
        """
        greetings_map = {
            "你好": "你好，我是阿尔法！",
            "您好": "您好！很高兴见到您。",
            "哈喽": "哈喽！有什么我可以帮助你的吗？",
            "嗨": "嗨！你好呀。",
            "早安": "早安！新的一天开始了。",
            "晚安": "晚安！祝你做个好梦。",
            "hello": "Hello! I'm Alpha.",
            "hi": "Hi there!",
        }

        for greeting, response in greetings_map.items():
            if greeting in user_input.lower():
                return {
                    "success": True,
                    "result": response,
                    "message": response
                }

        return {
            "success": True,
            "result": "你好！我是阿尔法，很高兴认识你。",
            "message": "你好！我是阿尔法，很高兴认识你。"
        }

    def _handle_unknown_intent(self):
        """
        处理未知意图

        返回：
            dict: 友好的提示信息
        """
        return {
            "success": False,
            "result": [],
            "message": "🤔 阿尔法的小脑瓜还没转过弯来，你可以试试让我'组词'、'造句'或者'解释'某个字哦。"
        }

    def _get_example(self, intent):
        """
        获取意图的示例输入

        参数：
            intent (str): 意图标签

        返回：
            str: 示例输入
        """
        examples = {
            Intent.WORD_BUILD: "用'明'组词",
            Intent.SENTENCE_BUILD: "用'喜欢'造句",
            Intent.READING: "阅读：我喜欢读书",
            Intent.EXPLAIN_WORD: "解释'幸福'是什么意思",
            Intent.PARSE_SENTENCE: "解析句子：你是好人",
        }
        return examples.get(intent, "")

    def get_intent_recognizer(self):
        """
        获取意图识别引擎实例

        返回：
            IntentRecognizer: 意图识别引擎实例
        """
        return self.intent_recognizer
