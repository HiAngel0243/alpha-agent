# -*- coding: utf-8 -*-
"""
阿尔法认知系统 - 记忆管理模块

本模块实现了 MemoryManager 类，专门负责管理知识库中的记忆文件。
它是核心认知逻辑（core）与持久化存储（knowledge_base）之间的桥梁，
确保"感知-推理-验证-进化"循环中的认知结果能够被安全地保存和检索。

设计思想：
    - 核心与存储分离：MemoryManager 作为中间层，隔离了 AlphaObject 的
      业务逻辑与 JSON 文件的存储细节，未来更换存储介质（如数据库）时
      只需修改本模块，不影响上层认知逻辑。
    - 长短时记忆分离：长期记忆用于持久化已验证的知识，短期缓冲用于
      存放待验证或临时的认知结果，符合人类记忆的工作模式。
    - 异常安全：所有文件操作都包含异常处理，文件不存在时自动创建，
      确保系统在任何状态下都能正常运行。
"""

import json
import os

# 导入 AlphaObject 基类，用于序列化和反序列化
from core.object_model import AlphaObject


class MemoryManager:
    """
    记忆管理器

    负责阿尔法认知系统中所有记忆的读写操作，管理长期记忆和短期缓冲
    两个存储区域。它是"感知-推理-验证-进化"循环中"记忆"环节的核心组件。

    在认知循环中的作用：
        - 感知阶段：将感知到的新对象暂存到短期缓冲
        - 验证阶段：将经过验证的知识从短期缓冲晋升到长期记忆
        - 推理阶段：从长期记忆中检索已有知识作为推理基础
        - 进化阶段：更新长期记忆中的对象属性，实现知识进化
    """

    def __init__(self):
        """
        初始化记忆管理器

        设定长期记忆和短期记忆文件的路径。路径基于当前模块的位置计算，
        确保无论从哪个目录启动程序，都能正确找到知识库文件。
        """
        # 获取当前文件所在目录（core 目录），然后定位到 knowledge_base 目录
        # 这样设计的好处是路径不依赖于程序启动时的工作目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        base_dir = os.path.dirname(current_dir)  # 项目根目录

        # 长期记忆文件路径：存放经过验证的、稳定的知识
        # 在认知循环中，这些是系统"确知"的东西
        self.long_term_path = os.path.join(
            base_dir, "knowledge", "long_term_memory.json"
        )

        # 短期特殊存放区文件路径：存放新感知到的、待验证的对象
        # 在认知循环中，这些是系统"正在思考"的东西
        self.short_term_path = os.path.join(
            base_dir, "knowledge", "short_term_buffer.json"
        )

    def _load_json(self, file_path):
        """
        安全地加载 JSON 文件（私有方法）

        这是记忆系统的底层读取操作。如果文件不存在，自动创建一个空字典文件，
        确保系统首次运行时不会报错。

        参数：
            file_path (str): JSON 文件的路径

        返回：
            dict: 文件中的数据字典。文件不存在或损坏时返回空字典。

        在认知系统中的作用：
            相当于"记忆检索"的底层机制，负责从物理存储中提取记忆数据。
        """
        try:
            # 尝试打开并读取文件
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            # 文件不存在：说明系统首次运行或记忆区未初始化
            # 自动创建一个空文件，保证后续写入操作可以正常进行
            self._save_json(file_path, {})
            return {}
        except json.JSONDecodeError:
            # 文件损坏：返回空字典，避免系统崩溃
            # 在更完善的版本中，这里可以加入备份恢复机制
            return {}

    def _save_json(self, file_path, data):
        """
        安全地保存数据到 JSON 文件（私有方法）

        这是记忆系统的底层写入操作。使用 ensure_ascii=False 确保中文能正常存储，
        使用 indent=2 使文件格式化，便于人工查看和调试。

        参数：
            file_path (str): JSON 文件的路径
            data (dict): 要保存的数据字典

        在认知系统中的作用：
            相当于"记忆固化"的底层机制，负责将认知结果持久化到物理存储中。
        """
        # 确保目录存在，如果目录不存在则创建
        # 这是防御性编程，防止 knowledge_base 目录被意外删除
        dir_path = os.path.dirname(file_path)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)

        # 写入文件，ensure_ascii=False 支持中文，indent=2 格式化输出
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _object_to_dict(self, alpha_object):
        """
        将 AlphaObject 实例转换为可序列化的字典（私有辅助方法）

        参数：
            alpha_object (AlphaObject): 要转换的对象

        返回：
            dict: 包含对象所有属性的字典

        在认知系统中的作用：
            相当于"记忆编码"过程，将认知对象转换为可存储的格式。
        """
        return {
            "name": alpha_object.name,
            "attributes": alpha_object.attributes,
            "category": alpha_object.category,
            "is_normal_state": alpha_object.is_normal_state,
        }

    def _dict_to_object(self, data_dict):
        """
        将字典反序列化为 AlphaObject 实例（私有辅助方法）

        参数：
            data_dict (dict): 包含对象数据的字典

        返回：
            AlphaObject: 重建的对象实例

        在认知系统中的作用：
            相当于"记忆唤醒"过程，从存储格式中恢复出认知对象。
        """
        return AlphaObject(
            name=data_dict["name"],
            attributes=data_dict.get("attributes", {}),
            category=data_dict.get("category", "未知"),
            is_normal_state=data_dict.get("is_normal_state", True),
        )

    def save_to_long_term(self, alpha_object):
        """
        将对象保存到长期记忆

        长期记忆中存放的是经过验证的、稳定的知识。对象以 name 为键存储，
        同名对象会被覆盖（相当于知识更新）。

        参数：
            alpha_object (AlphaObject): 要保存的对象

        在认知循环中的作用：
            对应"验证"阶段的输出——当一个认知对象被验证为正确后，
            就会被晋升到长期记忆中，成为系统知识库的永久组成部分。
        """
        # 加载当前长期记忆的全部内容
        memory = self._load_json(self.long_term_path)

        # 将对象转换为字典格式（编码）
        obj_dict = self._object_to_dict(alpha_object)

        # 以对象名称为键存入字典，同名则覆盖（知识更新）
        # 使用 name 作为主键，便于快速检索
        memory[alpha_object.name] = obj_dict

        # 保存回文件
        self._save_json(self.long_term_path, memory)

    def save_to_short_term(self, alpha_object):
        """
        将对象保存到短期特殊存放区

        短期缓冲区用于存放新感知到的、尚未经过充分验证的对象。
        这些对象可能在后续的推理和验证中被修正、淘汰，或晋升到长期记忆。

        参数：
            alpha_object (AlphaObject): 要保存的对象

        在认知循环中的作用：
            对应"感知"阶段的输出——系统刚刚感知到一个新对象，
            先放在短期缓冲里，等待后续的推理和验证处理。
        """
        # 加载当前短期缓冲的全部内容
        buffer = self._load_json(self.short_term_path)

        # 将对象转换为字典格式（编码）
        obj_dict = self._object_to_dict(alpha_object)

        # 以对象名称为键存入短期缓冲
        buffer[alpha_object.name] = obj_dict

        # 保存回文件
        self._save_json(self.short_term_path, buffer)

    def get_from_long_term(self, name):
        """
        根据名称从长期记忆中查找对象

        如果找到对应名称的对象，将其反序列化为 AlphaObject 实例返回；
        如果找不到，返回 None。

        参数：
            name (str): 要查找的对象名称

        返回：
            AlphaObject or None: 找到的对象，未找到返回 None

        在认知循环中的作用：
            对应"推理"阶段的输入——系统在进行推理时，
            需要从长期记忆中检索相关的知识作为推理基础。
        """
        # 加载长期记忆
        memory = self._load_json(self.long_term_path)

        # 按名称查找
        if name in memory:
            # 找到对象，进行反序列化（唤醒记忆）
            return self._dict_to_object(memory[name])

        # 未找到，返回 None
        return None

    def get_all_characters(self):
        """
        获取长期记忆中所有已认识的汉字列表

        返回：
            list: 所有已认识汉字的名称列表

        在认知系统中的作用：
            提供系统当前的知识范围，用于组词等创造性任务。
            当系统学习新词时，会从已认识的汉字中选取组合对象。
        """
        # 加载长期记忆
        memory = self._load_json(self.long_term_path)

        # 返回所有对象的名称（即已认识的汉字）
        return list(memory.keys())
