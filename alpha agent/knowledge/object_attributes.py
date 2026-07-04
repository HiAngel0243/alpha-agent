# -*- coding: utf-8 -*-
"""
阿尔法认知系统 - 特征属性图谱（Object Attribute Graph）

本模块实现了一个结构化的对象属性图谱，用于解决"符号接地问题"（Symbol Grounding Problem）。

符号接地问题：
    传统的AI系统处理的是纯粹的符号（如"苹果"这个词），但这些符号本身没有意义。
    人类之所以理解"苹果"，是因为我们通过感官体验（视觉、触觉、味觉）将这个词
    与现实世界中的具体事物建立了联系。

特征属性图谱的设计思想：
    通过为每个概念（名词）建立多维度的属性映射，让AI能够在没有物理身体的情况下，
    通过语言特征在逻辑上"模拟"对现实世界的认知。

    每个对象包含以下维度的属性：
    1. category（类别）：事物的分类归属，帮助建立层级认知
    2. visual（视觉特征）：颜色、形状、大小等可见特征，模拟视觉感知
    3. tactile_taste（触觉/味觉）：质地、味道等感官特征，模拟触觉和味觉感知
    4. actions（可交互动作）：可以对该事物执行的动作，模拟行为认知
    5. related_words（关联词）：相关的概念，帮助建立语义网络

在认知系统中的作用：
    特征属性图谱是阿尔法从"词语记忆"进化到"概念理解"的关键一步：
    1. 当阿尔法遇到"苹果"时，不再只是记住这个词的拼写和词性
    2. 它可以查询苹果的完整属性：红色、圆形、甜、脆、可以吃、可以洗...
    3. 这些属性让阿尔法能够理解"苹果"在现实世界中的含义和用途
    4. 通过关联词（如"果树"、"果园"），阿尔法可以建立概念之间的联系

    这种多维度属性映射，使阿尔法能够在逻辑上"理解"事物，而不仅仅是"记忆"词语。
"""

# 特征属性图谱
# 每个对象包含多个维度的属性，用于模拟人类对现实世界的多感官认知
OBJECT_KNOWLEDGE = {
    "苹果": {
        "category": "水果",
        "visual": ["红色", "圆形", "有果柄", "表面光滑", "大小适中"],
        "tactile_taste": ["甜", "脆", "多汁", "口感清爽"],
        "actions": ["吃", "洗", "削皮", "切", "榨汁", "咬"],
        "related_words": ["果树", "果园", "削皮刀", "水果盘", "苹果汁"]
    },
    "太阳": {
        "category": "自然现象",
        "visual": ["圆形", "发光", "金黄色", "刺眼", "巨大"],
        "tactile_taste": ["温暖", "炎热", "明亮"],
        "actions": ["升起", "落下", "照耀", "发光", "发热"],
        "related_words": ["天空", "月亮", "星星", "白天", "阳光"]
    },
    "石头": {
        "category": "自然物体",
        "visual": ["坚硬", "灰色", "不规则形状", "表面粗糙", "大小不一"],
        "tactile_taste": ["冰凉", "沉重", "坚硬", "光滑或粗糙"],
        "actions": ["捡", "扔", "搬", "砸", "砌", "雕刻"],
        "related_words": ["山", "岩石", "石头路", "石匠", "鹅卵石"]
    },
    "小狗": {
        "category": "动物",
        "visual": ["有毛", "四条腿", "有尾巴", "有耳朵", "体型较小"],
        "tactile_taste": ["柔软", "温暖", "毛茸茸"],
        "actions": ["跑", "跳", "叫", "摇尾巴", "吃", "睡觉", "玩耍"],
        "related_words": ["狗", "主人", "骨头", "狗窝", "宠物"]
    },
    "水": {
        "category": "自然物质",
        "visual": ["透明", "无色", "液体", "流动", "可蒸发"],
        "tactile_taste": ["清凉", "无味", "湿润", "光滑"],
        "actions": ["喝", "洗", "浇", "流", "煮沸", "结冰"],
        "related_words": ["河流", "海洋", "杯子", "雨", "水滴"]
    },
    "树": {
        "category": "植物",
        "visual": ["有树干", "有树枝", "有叶子", "绿色", "高大"],
        "tactile_taste": ["粗糙", "坚硬", "有纹理"],
        "actions": ["生长", "落叶", "开花", "结果", "砍", "爬"],
        "related_words": ["树叶", "树根", "森林", "木材", "果实"]
    },
    "书": {
        "category": "物品",
        "visual": ["长方形", "有封面", "有书页", "有文字", "可翻开"],
        "tactile_taste": ["纸质", "轻薄", "有油墨味"],
        "actions": ["读", "写", "翻页", "打开", "合上", "收藏"],
        "related_words": ["阅读", "知识", "图书馆", "书架", "作者"]
    },
    "汽车": {
        "category": "交通工具",
        "visual": ["有轮子", "有车门", "有车窗", "有车灯", "流线型"],
        "tactile_taste": ["金属质感", "坚硬", "光滑"],
        "actions": ["开", "停", "加速", "刹车", "转弯", "加油"],
        "related_words": ["道路", "司机", "加油站", "方向盘", "发动机"]
    },
    "面包": {
        "category": "食物",
        "visual": ["金黄色", "长方体", "有纹路", "松软", "有香气"],
        "tactile_taste": ["松软", "香甜", "有嚼劲", "温暖"],
        "actions": ["吃", "切", "烤", "抹酱", "撕", "咬"],
        "related_words": ["面粉", "烤箱", "面包店", "黄油", "三明治"]
    },
    "房子": {
        "category": "建筑",
        "visual": ["有屋顶", "有墙壁", "有窗户", "有门", "多层"],
        "tactile_taste": ["坚固", "温暖", "安全"],
        "actions": ["住", "建", "装修", "开门", "关门", "打扫"],
        "related_words": ["家", "房间", "家具", "建筑工人", "钥匙"]
    }
}


class ObjectAttributeGraph:
    """
    对象属性图谱管理器

    提供对特征属性图谱的查询和操作接口。
    """

    def __init__(self):
        """
        初始化对象属性图谱管理器

        加载预定义的对象属性数据。
        """
        self.object_knowledge = OBJECT_KNOWLEDGE

    def get_object_attributes(self, word):
        """
        获取对象的完整属性

        参数：
            word (str): 要查询的对象名称

        返回：
            dict or None: 对象的完整属性字典，如果对象不存在则返回 None
        """
        return self.object_knowledge.get(word)

    def has_object(self, word):
        """
        检查对象是否存在于图谱中

        参数：
            word (str): 要检查的对象名称

        返回：
            bool: 如果对象存在返回 True，否则返回 False
        """
        return word in self.object_knowledge

    def get_category(self, word):
        """
        获取对象的类别

        参数：
            word (str): 要查询的对象名称

        返回：
            str or None: 对象的类别，如果对象不存在则返回 None
        """
        attrs = self.get_object_attributes(word)
        return attrs.get("category") if attrs else None

    def get_visual_features(self, word):
        """
        获取对象的视觉特征

        参数：
            word (str): 要查询的对象名称

        返回：
            list or None: 对象的视觉特征列表，如果对象不存在则返回 None
        """
        attrs = self.get_object_attributes(word)
        return attrs.get("visual") if attrs else None

    def get_tactile_taste(self, word):
        """
        获取对象的触觉/味觉特征

        参数：
            word (str): 要查询的对象名称

        返回：
            list or None: 对象的触觉/味觉特征列表，如果对象不存在则返回 None
        """
        attrs = self.get_object_attributes(word)
        return attrs.get("tactile_taste") if attrs else None

    def get_actions(self, word):
        """
        获取对象的可交互动作

        参数：
            word (str): 要查询的对象名称

        返回：
            list or None: 对象的可交互动作列表，如果对象不存在则返回 None
        """
        attrs = self.get_object_attributes(word)
        return attrs.get("actions") if attrs else None

    def get_related_words(self, word):
        """
        获取对象的关联词

        参数：
            word (str): 要查询的对象名称

        返回：
            list or None: 对象的关联词列表，如果对象不存在则返回 None
        """
        attrs = self.get_object_attributes(word)
        return attrs.get("related_words") if attrs else None

    def get_all_objects(self):
        """
        获取所有对象名称

        返回：
            list: 所有对象名称的列表
        """
        return list(self.object_knowledge.keys())

    def get_objects_by_category(self, category):
        """
        根据类别获取对象列表

        参数：
            category (str): 类别名称

        返回：
            list: 该类别下的所有对象名称列表
        """
        return [word for word, attrs in self.object_knowledge.items()
                if attrs.get("category") == category]

    def add_object(self, word, attributes):
        """
        添加新对象到图谱

        参数：
            word (str): 对象名称
            attributes (dict): 对象的属性字典，包含 category、visual、
                              tactile_taste、actions、related_words

        返回：
            bool: 是否添加成功
        """
        if not isinstance(attributes, dict):
            return False

        # 验证属性完整性
        required_fields = ["category", "visual", "tactile_taste", "actions", "related_words"]
        for field in required_fields:
            if field not in attributes:
                return False

        self.object_knowledge[word] = attributes
        return True

    def update_object(self, word, attributes):
        """
        更新对象的属性

        参数：
            word (str): 对象名称
            attributes (dict): 要更新的属性字典

        返回：
            bool: 是否更新成功
        """
        if word not in self.object_knowledge:
            return False

        self.object_knowledge[word].update(attributes)
        return True

    def get_object_count(self):
        """
        获取对象数量

        返回：
            int: 对象数量
        """
        return len(self.object_knowledge)

    def get_category_count(self):
        """
        获取类别数量

        返回：
            int: 类别数量
        """
        categories = set(attrs["category"] for attrs in self.object_knowledge.values())
        return len(categories)

    def get_categories(self):
        """
        获取所有类别

        返回：
            list: 所有类别的列表
        """
        return list(set(attrs["category"] for attrs in self.object_knowledge.values()))
