# -*- coding: utf-8 -*-
"""
阿尔法认知系统 - 对象模型模块

本模块定义了阿尔法系统中的"万物"基类 AlphaObject。
在"感知-推理-验证-进化"的自主认知循环中，所有被系统认知的对象
（无论是实体、概念、还是抽象关系）都基于此类构建。

设计思想：
    - 核心逻辑与知识库彻底分离：AlphaObject 仅描述对象本身的结构，
      不负责存储和检索，存储由 knowledge_base 模块独立处理。
    - 属性字典化：使用 attributes 字典存储动态属性，便于系统在进化过程中
      灵活扩展对象的认知维度，而无需修改类定义。
"""


class AlphaObject:
    """
    阿尔法认知系统中的万物基类

    代表系统所能感知、推理、验证的一切对象。无论是物理实体、
    抽象概念还是关系模式，都可以用此类或其子类表示。

    属性说明：
        name (str): 对象的名称标识，用于人类可读的识别
        attributes (dict): 对象的属性集合，键为属性名，值为属性值
        category (str): 对象的分类标签，默认为"未知"
        is_normal_state (bool): 对象是否处于正常状态，默认为 True
    """

    def __init__(self, name, attributes=None, category="未知", is_normal_state=True):
        """
        初始化 AlphaObject 实例

        参数：
            name (str): 对象的名称
            attributes (dict, optional): 对象的初始属性字典，默认为空字典
            category (str, optional): 对象的类别，默认为"未知"
            is_normal_state (bool, optional): 是否处于正常状态，默认为 True
        """
        # 对象名称：用于在认知系统中标识该对象
        self.name = name

        # 属性字典：以键值对形式存储对象的各种属性
        # 使用字典而非固定属性，便于系统在进化过程中动态扩展认知维度
        self.attributes = attributes if attributes is not None else {}

        # 类别标签：用于对对象进行分类管理
        self.category = category

        # 正常状态标记：表示对象当前是否处于正常/稳定状态
        # 在认知循环中，系统可能会标记某些异常对象以便重点关注
        self.is_normal_state = is_normal_state

    def __repr__(self):
        """
        返回对象的友好字符串表示，便于调试和打印查看

        返回：
            str: 格式化的对象描述字符串
        """
        # 状态符号：正常显示 ✓，异常显示 ✗
        state_symbol = "✓" if self.is_normal_state else "✗"

        # 属性数量：显示有多少个属性，避免打印过长
        attr_count = len(self.attributes)

        # 构建友好的表示字符串
        return (
            f"<AlphaObject [{self.category}] {self.name} "
            f"状态:{state_symbol} 属性数:{attr_count}>"
        )
