# -*- coding: utf-8 -*-
"""
阿尔法认知系统 - 交互模式启动入口（V3.0）

本文件是阿尔法认知系统的人机交互界面，实现了一个交互式对话控制台。

核心进化：从"指令机器"到"自然语言交互系统"
    之前的系统依赖死板的指令匹配（如必须说"用'明'组词"），
    现在通过意图识别引擎，阿尔法能够理解用户的自然表达。

    意图识别与动态路由流程：
        1. 用户输入："解释下'你'这个字"
        2. 意图识别引擎解析：识别为 EXPLAIN_WORD 意图，提取实体"你"
        3. 动态路由：根据意图自动调用 WordExplainerSkill
        4. 返回结果：技能执行结果

    支持的意图类型：
        - GREETING（打招呼）："你好"、"嗨"等
        - WORD_BUILD（组词）："组词"、"组个词"、"这个字怎么组词"等
        - SENTENCE_BUILD（造句）："造句"、"用...写句子"等
        - READING（阅读）："阅读"、"理解"、"分析"等
        - EXPLAIN_WORD（解释词语）："解释"、"什么意思"、"什么是"等
        - PARSE_SENTENCE（解析句子）："解析"、"分析句子"、"理解这句话"等

核心进化：从"死记硬背语法"到"真正理解句子含义"
    通过语义角色提取（Semantic Role Labeling），阿尔法能够：
    1. 识别句子的类型（判断句、动作句、关系句）
    2. 提取语义角色（主体、属性、施事者、受事者等）
    3. 将语义角色与知识库中的概念关联
    4. 生成对句子含义的理解和解释

使用方式：
    在项目根目录下执行：python main.py

示例对话：
    你: 你好
    🌟 阿尔法: 你好，我是阿尔法！

    你: 用'明'组词
    🌟 阿尔法: 成功为'明'生成了3个词语
        明天、光明、明亮

    你: 解释'幸福'是什么意思
    🌟 阿尔法: （解释功能待实现）

    你: 解析句子：你是好人
    🌟 阿尔法: 已完成句子语义解析
        句型：判断句（主系表）
        语义角色：主体=听话者，系动词=是，属性=好人
        解释：这句话是在描述'听话者'的属性是'好人'。

    你: 今天天气怎么样
    🤔 阿尔法: 阿尔法的小脑瓜还没转过弯来...
"""

# 从核心调度器模块导入 SkillDispatcher 类
# 这是系统的"智能路由器"，负责意图识别和动态路由
from core.skill_dispatcher import SkillDispatcher

# 从知识模块导入 KnowledgeLoader 类
# 这是系统的"知识库"，负责加载语料库数据
from knowledge.knowledge_loader import KnowledgeLoader


if __name__ == "__main__":
    # ============================================================
    # 系统初始化
    # ============================================================
    # 实例化知识加载器
    knowledge_loader = KnowledgeLoader()

    # 实例化技能调度器（智能路由器）
    # 将知识加载器传递给调度器（依赖注入）
    dispatcher = SkillDispatcher(knowledge_loader)

    # 获取统计信息
    chunk_count = knowledge_loader.get_chunk_count()
    semantic_category_count = knowledge_loader.get_semantic_category_count()
    collocation_rule_count = knowledge_loader.get_collocation_rule_count()

    # 打印启动欢迎语
    print("=" * 60)
    print("🤖 阿尔法认知系统 V3.0 交互模式已启动！")
    print("=" * 60)
    print()
    print("📚 知识库加载完成：")
    print(f"   - 常用词语：{knowledge_loader.get_word_count()} 个")
    print(f"   - 常用汉字：{knowledge_loader.get_char_count()} 个")
    print(f"   - 交际语块：{chunk_count} 个")
    print(f"   - 语义分类：{semantic_category_count} 类")
    print(f"   - 搭配规则：{collocation_rule_count} 条")
    print()
    print("💡 你可以对我说：")
    print("  - 打招呼：'你好'、'嗨'")
    print("  - 组词：'用'明'组词'、'这个字怎么组词'")
    print("  - 造句：'用'喜欢'造句'、'写个句子'")
    print("  - 阅读：'阅读：我喜欢明亮的太阳'、'分析这段文字'")
    print("  - 解释：'解释'幸福'是什么意思'、'什么是人工智能'")
    print("  - 解析句子：'解析句子：你是好人'、'理解这句话'")
    print()
    print("输入 'exit' 或 'quit' 退出系统。")
    print("-" * 60)
    print()

    # ============================================================
    # 主交互循环
    # ============================================================
    while True:
        # 接收用户输入
        user_input = input("你: ").strip()

        # 输入处理
        if not user_input:
            continue

        # 退出命令
        if user_input.lower() in ["exit", "quit", "退出"]:
            print("👋 再见！阿尔法认知系统已退出。")
            break

        # ========================================================
        # 统一交给调度器处理（意图识别 + 动态路由）
        # ========================================================
        # 所有的意图识别和技能路由全部由调度器完成，
        # main.py 只负责接收输入和展示结果，不再做任何意图判断。
        result = dispatcher.dispatch(user_input)

        # ========================================================
        # 结果输出
        # ========================================================
        if result["success"]:
            # 执行成功：显示成功提示和结果内容
            print(f"🌟 阿尔法: {result['message']}")

            # 如果是阅读理解技能的结果，显示详细信息
            if "segmented_words" in result:
                print(f"    分词结果：{'、'.join(result['segmented_words'])}")
                print(f"    理解率：{result['comprehension_rate']:.1%}")
                if result["unknown_words"]:
                    print(f"    不认识的词：{'、'.join(result['unknown_words'])}")

            # 如果结果包含列表数据（如组词、造句结果），换行打印
            elif result["result"] and isinstance(result["result"], list):
                words_str = "、".join(result["result"])
                print(f"    {words_str}")

            # 如果结果是字符串（如打招呼回复），直接显示
            elif isinstance(result["result"], str) and result["result"] != result["message"]:
                print(f"    {result['result']}")

            # 如果是句子语义解析技能的结果，显示详细的语义解析信息
            elif isinstance(result["result"], dict) and "sentence_type" in result["result"]:
                parse_result = result["result"]
                print(f"    句型：{parse_result['sentence_type']}")
                print(f"    语义角色：", end="")
                roles = []
                for key, value in parse_result["semantic_roles"].items():
                    role_name = {
                        "subject": "主体",
                        "attribute": "属性",
                        "copula": "系动词",
                        "agent": "施事者",
                        "action": "动作",
                        "patient": "受事者",
                        "predicate": "谓语",
                        "description": "描述",
                        "object": "宾语",
                    }.get(key, key)
                    roles.append(f"{role_name}={value}")
                print("、".join(roles))
                if "explanation" in parse_result:
                    print(f"    解释：{parse_result['explanation']}")
                
                # 显示学习状态
                if "learning_status" in parse_result:
                    learning_status = parse_result["learning_status"]
                    if learning_status["unknown_words"]:
                        print(f"    📝 学习提示：发现未收录的词汇：{'、'.join(learning_status['unknown_words'])}")
                        print(f"       已加入【待学习词库】，可以使用 learn_new_word(word, pos) 来教我。")

        else:
            # 执行失败：显示失败提示（包括未知意图）
            print(f"🤔 阿尔法: {result['message']}")

        # 每次交互后打印空行
        print()
