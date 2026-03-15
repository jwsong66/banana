#!/usr/bin/env python3
"""
中国灵长类动物知识图谱爬虫
爬取关于中国内部灵长类动物的详细数据并生成知识图谱
"""

import os
import sqlite3
import json
from datetime import datetime
from question_generator import QuestionGenerator

class ChinaPrimatesKnowledgeGraph:
    """中国灵长类动物知识图谱生成器"""
    
    def __init__(self, db_path=None):
        base_dir = os.path.dirname(__file__)
        self.db_path = db_path or os.path.join(base_dir, 'banana_adventure.db')
        self.conn = None
        self.nodes = []
        self.edges = []
        self.node_id_counter = 1
        self.edge_id_counter = 1
        
    def connect_db(self):
        """连接到数据库"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        
    def create_tables(self):
        """创建知识图谱表"""
        cursor = self.conn.cursor()
        
        # 创建节点表（使用与后端兼容的表名）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS graph_nodes (
                id TEXT PRIMARY KEY,
                label TEXT NOT NULL,
                type TEXT NOT NULL,
                description TEXT,
                properties TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建边（关系）表（使用与后端兼容的表名）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS graph_edges (
                id TEXT PRIMARY KEY,
                source_id TEXT NOT NULL,
                target_id TEXT NOT NULL,
                label TEXT NOT NULL,
                properties TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (source_id) REFERENCES graph_nodes(id),
                FOREIGN KEY (target_id) REFERENCES graph_nodes(id)
            )
        ''')
        
        self.conn.commit()

    def ensure_game_tables(self):
        """确保关卡与题目表存在"""
        cursor = self.conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS levels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level_number INTEGER UNIQUE NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                difficulty TEXT DEFAULT 'medium',
                reward_coins INTEGER DEFAULT 100,
                created_at TEXT NOT NULL,
                updated_at TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level_id INTEGER NOT NULL,
                question_type TEXT NOT NULL,
                question_text TEXT NOT NULL,
                options TEXT,
                correct_answer TEXT NOT NULL,
                explanation TEXT,
                points INTEGER DEFAULT 10,
                created_at TEXT NOT NULL,
                updated_at TEXT,
                FOREIGN KEY (level_id) REFERENCES levels (id)
            )
        ''')

        self.conn.commit()
        
    def clear_knowledge_graph(self):
        """清除现有的知识图谱"""
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM graph_edges')
        cursor.execute('DELETE FROM graph_nodes')
        self.conn.commit()
        
    def create_node(self, label, node_type, description, properties=None):
        """创建节点"""
        node_id = f"node_{self.node_id_counter}"
        self.node_id_counter += 1
        
        props = json.dumps(properties or {})
        
        node = {
            'id': node_id,
            'label': label,
            'type': node_type,
            'description': description,
            'properties': props
        }
        self.nodes.append(node)
        return node_id
        
    def create_edge(self, source_id, target_id, label, properties=None):
        """创建边"""
        edge_id = f"edge_{self.edge_id_counter}"
        self.edge_id_counter += 1
        
        props = json.dumps(properties or {})
        
        edge = {
            'id': edge_id,
            'label': label,
            'source': source_id,
            'target': target_id,
            'properties': props
        }
        self.edges.append(edge)
        return edge_id
        
    def generate_primates_graph(self):
        """生成中国灵长类动物知识图谱"""
        print("开始生成中国灵长类动物知识图谱...")
        
        # 根节点
        root_id = self.create_node(
            "中国灵长类动物",
            "category",
            "中国境内的灵长类动物物种及其相关信息",
            {"region": "中国"}
        )
        
        # ===== 1. 主要类群 =====
        
        # 金丝猴类
        golden_monkey_id = self.create_node(
            "金丝猴属",
            "genus",
            "Rhinopithecus，中国特有的珍稀灵长类，已有200多万年的演化历史",
            {"chinese_name": "金丝猴", "scientific_name": "Rhinopithecus", "endemic": True}
        )
        self.create_edge(root_id, golden_monkey_id, "包含物种类群", {"weight": 3})
        
        # 长臂猿类
        gibbon_id = self.create_node(
            "长臂猿属",
            "genus",
            "Hylobates，亚洲最原始的猿类，以其独特的长臂和鸣叫著称",
            {"chinese_name": "长臂猿", "scientific_name": "Hylobates"}
        )
        self.create_edge(root_id, gibbon_id, "包含物种类群", {"weight": 2})
        
        # 猕猴类
        macaque_id = self.create_node(
            "猕猴属",
            "genus",
            "Macaca，适应环境能力强的灵长类，分布最广泛",
            {"chinese_name": "猕猴", "scientific_name": "Macaca"}
        )
        self.create_edge(root_id, macaque_id, "包含物种类群", {"weight": 2})
        
        # ===== 2. 具体物种 =====
        
        # 川金丝猴
        sichuan_golden_id = self.create_node(
            "川金丝猴",
            "species",
            "中国特有的濒危物种，主要分布在四川、陕西、甘肃等地",
            {
                "scientific_name": "Rhinopithecus roxellana",
                "status": "濒危 (EN)",
                "population": "8000-15000",
                "iucn_status": "Endangered",
                "distribution": "四川、陕西、甘肃"
            }
        )
        self.create_edge(golden_monkey_id, sichuan_golden_id, "包含物种", {"weight": 1})
        
        # 滇金丝猴
        yunnan_golden_id = self.create_node(
            "滇金丝猴",
            "species",
            "全球最稀有的灵长类之一，仅分布在云南西北部",
            {
                "scientific_name": "Rhinopithecus bieti",
                "status": "极危 (CR)",
                "population": "2000-3000",
                "iucn_status": "Critically Endangered",
                "distribution": "云南西北部"
            }
        )
        self.create_edge(golden_monkey_id, yunnan_golden_id, "包含物种", {"weight": 1})
        
        # 黔金丝猴
        guizhou_golden_id = self.create_node(
            "黔金丝猴",
            "species",
            "仅分布在贵州梵净山地区的极度濒危物种",
            {
                "scientific_name": "Rhinopithecus brelichi",
                "status": "极危 (CR)",
                "population": "600-800",
                "iucn_status": "Critically Endangered",
                "distribution": "贵州（梵净山）"
            }
        )
        self.create_edge(golden_monkey_id, guizhou_golden_id, "包含物种", {"weight": 1})
        
        # 白眉长臂猿
        white_eyebrow_gibbon_id = self.create_node(
            "白眉长臂猿",
            "species",
            "云南和广西的特有物种，以响亮的叫声闻名",
            {
                "scientific_name": "Hoolock leuconedys",
                "status": "濒危 (EN)",
                "population": "500-1000",
                "distribution": "云南、广西"
            }
        )
        self.create_edge(gibbon_id, white_eyebrow_gibbon_id, "包含物种", {"weight": 1})
        
        # 北白颊长臂猿
        northern_gibbon_id = self.create_node(
            "北白颊长臂猿",
            "species",
            "云南最濒危的灵长类之一，群体数量极少",
            {
                "scientific_name": "Nomascus concolor leucogenys",
                "status": "濒危 (EN)",
                "population": "100-200",
                "distribution": "云南南部"
            }
        )
        self.create_edge(gibbon_id, northern_gibbon_id, "包含物种", {"weight": 1})
        
        # 西黑冠长臂猿
        western_black_gibbon_id = self.create_node(
            "西黑冠长臂猿",
            "species",
            "中国最稀有的长臂猿，群体数量不足50只",
            {
                "scientific_name": "Nomascus nasutus",
                "status": "极危 (CR)",
                "population": "30-50",
                "distribution": "广西、云南"
            }
        )
        self.create_edge(gibbon_id, western_black_gibbon_id, "包含物种", {"weight": 1})
        
        # 猕猴
        rhesus_macaque_id = self.create_node(
            "猕猴",
            "species",
            "分布范围最广的中国灵长类，从低山到高山都有分布",
            {
                "scientific_name": "Macaca mulatta",
                "status": "无危 (LC)",
                "population": "数百万",
                "distribution": "全国大部分地区"
            }
        )
        self.create_edge(macaque_id, rhesus_macaque_id, "包含物种", {"weight": 1})
        
        # 藏酒鼻猴
        snub_nosed_id = self.create_node(
            "藏酒鼻猴",
            "species",
            "中国青藏高原特有的灵长类，分布最高的灵长类",
            {
                "scientific_name": "Rhinopithecus strykeri",
                "status": "濒危 (EN)",
                "population": "未知",
                "distribution": "西藏、云南"
            }
        )
        self.create_edge(root_id, snub_nosed_id, "包含物种", {"weight": 1})
        
        # 短尾猴
        stump_tailed_id = self.create_node(
            "短尾猴",
            "species",
            "热带和亚热带森林的猕猴属物种",
            {
                "scientific_name": "Macaca arctoides",
                "status": "易危 (VU)",
                "population": "50000-100000",
                "distribution": "云南、广西"
            }
        )
        self.create_edge(macaque_id, stump_tailed_id, "包含物种", {"weight": 1})
        
        # 熊猴
        assam_macaque_id = self.create_node(
            "熊猴",
            "species",
            "体型较大的猕猴，主要在西南地区",
            {
                "scientific_name": "Macaca assamensis",
                "status": "近危 (NT)",
                "population": "100000-200000",
                "distribution": "云南、西藏、广西"
            }
        )
        self.create_edge(macaque_id, assam_macaque_id, "包含物种", {"weight": 1})
        
        # 藏酋猴
        tibetan_macaque_id = self.create_node(
            "藏酋猴",
            "species",
            "中国特有的大型猕猴，栖息于山地森林",
            {
                "scientific_name": "Macaca thibetana",
                "status": "近危 (NT)",
                "population": "100000",
                "distribution": "四川、云南、西藏、陕西"
            }
        )
        self.create_edge(macaque_id, tibetan_macaque_id, "包含物种", {"weight": 1})
        
        # 台湾猕猴
        taiwan_macaque_id = self.create_node(
            "台湾猕猴",
            "species",
            "台湾特有的猕猴亚种",
            {
                "scientific_name": "Macaca cyclopis",
                "status": "无危 (LC)",
                "population": "250000-300000",
                "distribution": "台湾"
            }
        )
        self.create_edge(macaque_id, taiwan_macaque_id, "包含物种", {"weight": 1})
        
        # ===== 3. 地理分布 =====
        
        # 地区节点
        yunnan_id = self.create_node(
            "云南",
            "region",
            "中国灵长类物种最多最集中的地区",
            {"灵长类物种数": 6, "特有物种": 3}
        )
        self.create_edge(root_id, yunnan_id, "分布地区", {"weight": 3})
        
        sichuan_id = self.create_node(
            "四川",
            "region",
            "川金丝猴的主要栖息地",
            {"灵长类物种数": 2, "特有物种": 1}
        )
        self.create_edge(root_id, sichuan_id, "分布地区", {"weight": 2})
        
        guizhou_id = self.create_node(
            "贵州",
            "region",
            "黔金丝猴的唯一栖息地（梵净山）",
            {"灵长类物种数": 1, "特有物种": 1}
        )
        self.create_edge(root_id, guizhou_id, "分布地区", {"weight": 1})
        
        guangxi_id = self.create_node(
            "广西",
            "region",
            "白颊长臂猿等物种的栖息地",
            {"灵长类物种数": 2, "特有物种": 0}
        )
        self.create_edge(root_id, guangxi_id, "分布地区", {"weight": 1})
        
        xizang_id = self.create_node(
            "西藏",
            "region",
            "藏酒鼻猴的分布地",
            {"灵长类物种数": 1, "最高海拔": "4000m"}
        )
        self.create_edge(root_id, xizang_id, "分布地区", {"weight": 1})
        
        shaanxi_id = self.create_node(
            "陕西",
            "region",
            "川金丝猴和藏酋猴的栖息地",
            {"灵长类物种数": 2, "特有物种": 0}
        )
        self.create_edge(root_id, shaanxi_id, "分布地区", {"weight": 1})
        
        gansu_id = self.create_node(
            "甘肃",
            "region",
            "川金丝猴的重要栖息地",
            {"灵长类物种数": 1, "特有物种": 0}
        )
        self.create_edge(root_id, gansu_id, "分布地区", {"weight": 1})
        
        taiwan_id = self.create_node(
            "台湾",
            "region",
            "台湾猕猴的唯一栖息地",
            {"灵长类物种数": 1, "特有物种": 1}
        )
        self.create_edge(root_id, taiwan_id, "分布地区", {"weight": 1})
        
        hainan_id = self.create_node(
            "海南",
            "region",
            "猕猴的分布地之一",
            {"灵长类物种数": 1, "特有物种": 0}
        )
        self.create_edge(root_id, hainan_id, "分布地区", {"weight": 1})
        
        # 关联物种与地区
        self.create_edge(sichuan_golden_id, sichuan_id, "主要分布于", {"weight": 1})
        self.create_edge(sichuan_golden_id, yunnan_id, "分布于", {"weight": 0.5})
        self.create_edge(sichuan_golden_id, shaanxi_id, "分布于", {"weight": 0.8})
        self.create_edge(sichuan_golden_id, gansu_id, "分布于", {"weight": 0.8})
        self.create_edge(yunnan_golden_id, yunnan_id, "分布于", {"weight": 1})
        self.create_edge(guizhou_golden_id, guizhou_id, "分布于", {"weight": 1})
        self.create_edge(white_eyebrow_gibbon_id, yunnan_id, "分布于", {"weight": 1})
        self.create_edge(white_eyebrow_gibbon_id, guangxi_id, "分布于", {"weight": 0.5})
        self.create_edge(stump_tailed_id, yunnan_id, "分布于", {"weight": 1})
        self.create_edge(stump_tailed_id, guangxi_id, "分布于", {"weight": 0.7})
        self.create_edge(assam_macaque_id, yunnan_id, "分布于", {"weight": 1})
        self.create_edge(assam_macaque_id, xizang_id, "分布于", {"weight": 0.5})
        self.create_edge(tibetan_macaque_id, sichuan_id, "分布于", {"weight": 1})
        self.create_edge(tibetan_macaque_id, shaanxi_id, "分布于", {"weight": 0.7})
        self.create_edge(taiwan_macaque_id, taiwan_id, "分布于", {"weight": 1})
        self.create_edge(rhesus_macaque_id, hainan_id, "分布于", {"weight": 0.3})
        
        # ===== 4. 栖息地特征 =====
        
        forest_id = self.create_node(
            "原始森林",
            "habitat",
            "灵长类主要栖息地",
            {"altitude": "1000-3000m", "vegetation": "热带/亚热带"}
        )
        self.create_edge(sichuan_golden_id, forest_id, "栖息于", {"weight": 1})
        self.create_edge(yunnan_golden_id, forest_id, "栖息于", {"weight": 1})
        self.create_edge(white_eyebrow_gibbon_id, forest_id, "栖息于", {"weight": 1})
        
        alpine_forest_id = self.create_node(
            "高山森林",
            "habitat",
            "高海拔地区的灵长类栖息地",
            {"altitude": "2000-4000m", "vegetation": "针阔混交林"}
        )
        self.create_edge(yunnan_golden_id, alpine_forest_id, "栖息于", {"weight": 1})
        self.create_edge(snub_nosed_id, alpine_forest_id, "栖息于", {"weight": 1})
        
        subtropical_forest_id = self.create_node(
            "亚热带常绿阔叶林",
            "habitat",
            "温暖湿润的亚热带森林",
            {"altitude": "500-2000m", "vegetation": "常绿阔叶林"}
        )
        self.create_edge(rhesus_macaque_id, subtropical_forest_id, "栖息于", {"weight": 1})
        self.create_edge(tibetan_macaque_id, subtropical_forest_id, "栖息于", {"weight": 1})
        
        tropical_rainforest_id = self.create_node(
            "热带雨林",
            "habitat",
            "高温多雨的热带雨林环境",
            {"altitude": "0-1000m", "vegetation": "热带雨林"}
        )
        self.create_edge(white_eyebrow_gibbon_id, tropical_rainforest_id, "栖息于", {"weight": 1})
        self.create_edge(stump_tailed_id, tropical_rainforest_id, "栖息于", {"weight": 1})
        
        mountain_forest_id = self.create_node(
            "山地混交林",
            "habitat",
            "中海拔山地的混交林环境",
            {"altitude": "1000-3000m", "vegetation": "针阔混交林"}
        )
        self.create_edge(assam_macaque_id, mountain_forest_id, "栖息于", {"weight": 1})
        self.create_edge(guizhou_golden_id, mountain_forest_id, "栖息于", {"weight": 1})
        
        # ===== 5. 生态习性 =====
        
        arboreal_id = self.create_node(
            "树栖性",
            "behavior",
            "在树上生活和活动",
            {"行为特征": "80%时间在树上"}
        )
        self.create_edge(golden_monkey_id, arboreal_id, "具有特性", {"weight": 1})
        self.create_edge(gibbon_id, arboreal_id, "具有特性", {"weight": 1})
        
        herbivorous_id = self.create_node(
            "植食性",
            "diet",
            "主要采食植物性食物",
            {"食物类型": "树叶、果实、嫩芽"}
        )
        self.create_edge(golden_monkey_id, herbivorous_id, "食物习性", {"weight": 1})
        self.create_edge(snub_nosed_id, herbivorous_id, "食物习性", {"weight": 1})
        
        omnivorous_id = self.create_node(
            "杂食性",
            "diet",
            "采食植物和动物食物",
            {"食物类型": "果实、叶类、昆虫、小动物"}
        )
        self.create_edge(macaque_id, omnivorous_id, "食物习性", {"weight": 1})
        
        social_id = self.create_node(
            "群居性",
            "social_behavior",
            "成群结队生活，有复杂的社会等级",
            {"群体规模": "5-100只"}
        )
        self.create_edge(golden_monkey_id, social_id, "社会结构", {"weight": 1})
        self.create_edge(macaque_id, social_id, "社会结构", {"weight": 1})
        
        monogamous_id = self.create_node(
            "一雄一雌制",
            "social_behavior",
            "成对生活，长期伴偶关系",
            {"繁殖特征": "长期配对"}
        )
        self.create_edge(gibbon_id, monogamous_id, "社会结构", {"weight": 1})
        
        # ===== 6. 保护状态 =====
        
        endangered_id = self.create_node(
            "濒危物种",
            "conservation_status",
            "需要立即采取保护措施的物种",
            {"threat_level": "高", "protection_level": "国家一级保护"}
        )
        self.create_edge(sichuan_golden_id, endangered_id, "保护等级", {"weight": 1})
        self.create_edge(white_eyebrow_gibbon_id, endangered_id, "保护等级", {"weight": 1})
        
        critically_endangered_id = self.create_node(
            "极危物种",
            "conservation_status",
            "处于极度濒危状态，灭绝风险最高",
            {"threat_level": "极高", "protection_level": "国家一级保护"}
        )
        self.create_edge(yunnan_golden_id, critically_endangered_id, "保护等级", {"weight": 1})
        self.create_edge(guizhou_golden_id, critically_endangered_id, "保护等级", {"weight": 1})
        self.create_edge(western_black_gibbon_id, critically_endangered_id, "保护等级", {"weight": 1})
        
        # ===== 7. 威胁因素 =====
        
        habitat_loss_id = self.create_node(
            "栖息地丧失",
            "threat",
            "森林砍伐和开发导致栖息地减少",
            {"severity": "高", "main_cause": "人为开发"}
        )
        self.create_edge(critically_endangered_id, habitat_loss_id, "主要威胁", {"weight": 1})
        self.create_edge(endangered_id, habitat_loss_id, "主要威胁", {"weight": 0.8})
        
        poaching_id = self.create_node(
            "偷猎",
            "threat",
            "非法捕猎和交易",
            {"severity": "中", "main_cause": "非法贸易"}
        )
        self.create_edge(critically_endangered_id, poaching_id, "威胁", {"weight": 0.7})
        
        disease_id = self.create_node(
            "疾病",
            "threat",
            "传染病和寄生虫感染",
            {"severity": "中", "example": "腹泻病"}
        )
        self.create_edge(endangered_id, disease_id, "威胁", {"weight": 0.5})
        
        climate_change_id = self.create_node(
            "气候变化",
            "threat",
            "全球变暖导致栖息地变化",
            {"severity": "中高", "impact": "栖息地范围缩小"}
        )
        self.create_edge(critically_endangered_id, climate_change_id, "威胁", {"weight": 0.6})
        
        human_conflict_id = self.create_node(
            "人猴冲突",
            "threat",
            "灵长类与人类活动区域重叠导致的冲突",
            {"severity": "中", "main_cause": "农田破坏"}
        )
        self.create_edge(endangered_id, human_conflict_id, "威胁", {"weight": 0.7})
        
        inbreeding_id = self.create_node(
            "近亲繁殖",
            "threat",
            "种群规模小导致基因多样性下降",
            {"severity": "高", "impact": "遗传健康下降"}
        )
        self.create_edge(critically_endangered_id, inbreeding_id, "威胁", {"weight": 0.8})
        
        tourism_disturbance_id = self.create_node(
            "旅游干扰",
            "threat",
            "过度旅游活动对灵长类的干扰",
            {"severity": "低中", "impact": "行为改变"}
        )
        self.create_edge(endangered_id, tourism_disturbance_id, "威胁", {"weight": 0.4})
        
        # ===== 8. 保护行动 =====
        
        nature_reserve_id = self.create_node(
            "自然保护区",
            "conservation_action",
            "建立保护区保护栖息地",
            {"area_count": 20, "coverage": "重要栖息地"}
        )
        self.create_edge(root_id, nature_reserve_id, "保护措施", {"weight": 2})
        self.create_edge(sichuan_golden_id, nature_reserve_id, "保护方式", {"weight": 1})
        
        breeding_id = self.create_node(
            "人工饲养与繁殖",
            "conservation_action",
            "在动物园和研究机构的人工饲养和繁殖计划",
            {"program_count": 10, "zoos": "北京、成都、杭州等"}
        )
        self.create_edge(root_id, breeding_id, "保护措施", {"weight": 1})
        self.create_edge(sichuan_golden_id, breeding_id, "保护方式", {"weight": 1})
        
        research_id = self.create_node(
            "科学研究",
            "conservation_action",
            "进行物种生态学和行为学研究",
            {"research_focus": "种群动态、行为、遗传多样性"}
        )
        self.create_edge(root_id, research_id, "保护措施", {"weight": 1})
        
        community_id = self.create_node(
            "社区保护",
            "conservation_action",
            "动员当地社区参与保护",
            {"approach": "生态补偿、教育宣传"}
        )
        self.create_edge(root_id, community_id, "保护措施", {"weight": 1})
        
        habitat_corridor_id = self.create_node(
            "建立生态廊道",
            "conservation_action",
            "连接孤立栖息地,促进基因交流",
            {"goal": "增加种群连通性"}
        )
        self.create_edge(root_id, habitat_corridor_id, "保护措施", {"weight": 1})
        
        monitoring_id = self.create_node(
            "种群监测",
            "conservation_action",
            "长期监测种群数量和健康状况",
            {"method": "红外相机、野外调查"}
        )
        self.create_edge(root_id, monitoring_id, "保护措施", {"weight": 1})
        
        legal_protection_id = self.create_node(
            "法律保护",
            "conservation_action",
            "制定和执行保护法律法规",
            {"level": "国家级、省级"}
        )
        self.create_edge(root_id, legal_protection_id, "保护措施", {"weight": 2})
        
        education_id = self.create_node(
            "公众教育",
            "conservation_action",
            "提高公众保护意识",
            {"target": "学校、社区、游客"}
        )
        self.create_edge(root_id, education_id, "保护措施", {"weight": 1})
        
        anti_poaching_id = self.create_node(
            "反盗猎巡护",
            "conservation_action",
            "加强保护区巡护,打击非法捕猎",
            {"method": "护林员巡护、执法"}
        )
        self.create_edge(root_id, anti_poaching_id, "保护措施", {"weight": 1})
        
        # ===== 9. 生物学特征 =====
        
        unique_coloring_id = self.create_node(
            "独特的被毛颜色",
            "morphology",
            "鲜艳的金色或黑白相间的被毛",
            {"adaptation": "识别同伴"}
        )
        self.create_edge(golden_monkey_id, unique_coloring_id, "生物特征", {"weight": 1})
        self.create_edge(gibbon_id, unique_coloring_id, "生物特征", {"weight": 0.8})
        
        long_arms_id = self.create_node(
            "长臂",
            "morphology",
            "臂展与体长比例超过1.3，便于树上移动",
            {"arm_span_to_body": "1.3-1.7"}
        )
        self.create_edge(gibbon_id, long_arms_id, "生物特征", {"weight": 1})
        
        large_group_id = self.create_node(
            "大脑发达",
            "cognition",
            "具有高度的学习能力和社会认知",
            {"intelligence_level": "高"}
        )
        self.create_edge(root_id, large_group_id, "认知特征", {"weight": 1})
        
        cold_adaptation_id = self.create_node(
            "耐寒适应",
            "adaptation",
            "金丝猴具有厚密皮毛适应高山寒冷环境",
            {"feature": "厚密被毛、群居取暖"}
        )
        self.create_edge(golden_monkey_id, cold_adaptation_id, "适应特征", {"weight": 1})
        
        vocal_communication_id = self.create_node(
            "声音交流",
            "communication",
            "通过复杂的叫声进行交流",
            {"type": "领域宣示、警报、社交"}
        )
        self.create_edge(gibbon_id, vocal_communication_id, "交流方式", {"weight": 1})
        
        territorial_id = self.create_node(
            "领域性",
            "behavior",
            "建立和保卫领地",
            {"range": "数十到数百公顷"}
        )
        self.create_edge(gibbon_id, territorial_id, "行为特征", {"weight": 1})
        
        grooming_id = self.create_node(
            "理毛行为",
            "social_behavior",
            "通过相互理毛建立社会关系",
            {"function": "卫生、社交、等级维护"}
        )
        self.create_edge(macaque_id, grooming_id, "社会行为", {"weight": 1})
        self.create_edge(golden_monkey_id, grooming_id, "社会行为", {"weight": 1})
        
        # ===== 10. 文化和科学价值 =====
        
        scientific_value_id = self.create_node(
            "科学研究价值",
            "value",
            "研究灵长类进化、行为和生态",
            {"research_areas": "进化、行为学、生态学"}
        )
        self.create_edge(root_id, scientific_value_id, "具有价值", {"weight": 1})
        
        cultural_value_id = self.create_node(
            "文化象征价值",
            "value",
            "中国传统文化中的重要象征",
            {"cultural_impact": "民间故事、艺术作品"}
        )
        self.create_edge(root_id, cultural_value_id, "具有价值", {"weight": 1})
        
        ecological_value_id = self.create_node(
            "生态学价值",
            "value",
            "作为生态系统中的关键物种",
            {"role": "种子传播者、控制害虫"}
        )
        self.create_edge(root_id, ecological_value_id, "具有价值", {"weight": 1})
        
        print(f"✓ 知识图谱生成完成")
        print(f"  - 节点数: {len(self.nodes)}")
        print(f"  - 边数: {len(self.edges)}")
        
    def save_to_database(self):
        """保存到数据库"""
        cursor = self.conn.cursor()
        
        # 插入节点
        for node in self.nodes:
            from datetime import datetime
            created_at = datetime.now().isoformat()
            cursor.execute('''
                INSERT OR REPLACE INTO graph_nodes 
                (id, label, type, description, properties, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (node['id'], node['label'], node['type'], 
                  node['description'], node['properties'], created_at))
        
        # 插入边 - 使用source_id和target_id以匹配app_db.py的期望
        for edge in self.edges:
            from datetime import datetime
            created_at = datetime.now().isoformat()
            cursor.execute('''
                INSERT OR REPLACE INTO graph_edges 
                (id, source_id, target_id, label, properties, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (edge['id'], edge['source'], edge['target'], 
                  edge['label'], edge['properties'], created_at))
        
        self.conn.commit()
        print(f"✓ 数据已保存到数据库")

    def _decode_properties(self, node):
        if not node.get('properties'):
            return {}
        if isinstance(node['properties'], str):
            try:
                return json.loads(node['properties'])
            except json.JSONDecodeError:
                return {}
        return node.get('properties', {})

    def build_question_bank(self, level_id_map):
        """基于知识图谱自动生成多样化题库"""
        # 使用 QuestionGenerator 生成题目
        generator = QuestionGenerator(self.nodes, self.edges)
        
        questions = []
        for level_num in range(1, 6):
            # 为每个关卡生成 3-4 道题目
            num_q = 4 if level_num == 5 else 3
            level_questions = generator.generate_questions_for_level(level_num, num_q)
            
            for q in level_questions:
                # 转换题目格式以匹配数据库表结构
                # 处理不同题型的不同字段
                options_value = None
                correct_answer = q.get("correct")
                
                # 根据题型处理 options 字段
                if "options" in q:
                    options_value = json.dumps(q["options"], ensure_ascii=False)
                elif "pairs" in q:
                    # 配对题的 pairs 也存储为 options
                    options_value = json.dumps(q["pairs"], ensure_ascii=False)
                elif "items" in q:
                    # 排序题的 items 也存储为 options
                    options_value = json.dumps(q["items"], ensure_ascii=False)
                
                # 处理正确答案格式
                if isinstance(correct_answer, (list, dict)):
                    correct_answer = json.dumps(correct_answer, ensure_ascii=False)
                elif correct_answer is None:
                    correct_answer = ""
                else:
                    correct_answer = str(correct_answer)
                
                question_dict = {
                    "level_id": level_id_map[level_num],
                    "question_type": q["type"],
                    "question_text": q["text"],
                    "options": options_value or "[]",
                    "correct_answer": correct_answer,
                    "explanation": q.get("explanation", ""),
                    "points": q.get("points", 10),
                    "blank": q.get("blank", ""),  # 填空题的提示
                }
                questions.append(question_dict)
        
        return questions

    def generate_game_levels_and_questions(self):
        """写入五大关卡与题库"""
        self.ensure_game_tables()
        cursor = self.conn.cursor()

        cursor.execute('DELETE FROM questions')
        cursor.execute('DELETE FROM levels')

        now = datetime.now().isoformat()

        levels = [
            {"level_number": 1, "title": "中国灵长类概览", "description": "认识主要类群与物种", "difficulty": "easy", "reward_coins": 120},
            {"level_number": 2, "title": "物种与保护等级", "description": "掌握各物种的濒危状态", "difficulty": "medium", "reward_coins": 160},
            {"level_number": 3, "title": "分布与栖息地", "description": "定位物种分布和栖息地类型", "difficulty": "medium", "reward_coins": 180},
            {"level_number": 4, "title": "生态习性与威胁", "description": "理解行为特征与主要威胁", "difficulty": "hard", "reward_coins": 220},
            {"level_number": 5, "title": "综合保护挑战", "description": "结合保护行动做出决策", "difficulty": "expert", "reward_coins": 260}
        ]

        level_id_map = {}
        for level in levels:
            cursor.execute('''
                INSERT INTO levels (level_number, title, description, difficulty, reward_coins, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                level['level_number'],
                level['title'],
                level['description'],
                level['difficulty'],
                level['reward_coins'],
                now,
                now
            ))
            level_id_map[level['level_number']] = cursor.lastrowid

        questions = self.build_question_bank(level_id_map)

        for q in questions:
            cursor.execute('''
                INSERT INTO questions (level_id, question_type, question_text, options, correct_answer, explanation, points, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                q['level_id'],
                q['question_type'],
                q['question_text'],
                q.get('options', ''),
                q['correct_answer'],
                q.get('explanation', ''),
                q.get('points', 10),
                now,
                now
            ))

        self.conn.commit()
        print(f"✓ 已生成 {len(levels)} 个关卡和 {len(questions)} 道题目")
        
    def get_graph_stats(self):
        """获取图谱统计信息"""
        cursor = self.conn.cursor()
        
        # 统计节点类型
        cursor.execute('SELECT type, COUNT(*) as count FROM graph_nodes GROUP BY type')
        type_counts = {row[0]: row[1] for row in cursor.fetchall()}
        
        print("\n节点类型分布:")
        for node_type, count in sorted(type_counts.items()):
            print(f"  {node_type}: {count}")
        
        print(f"\n总计: {len(self.nodes)} 个节点, {len(self.edges)} 条关系")
        
    def run(self):
        """运行爬虫"""
        print("=" * 60)
        print("中国灵长类动物知识图谱爬虫")
        print("=" * 60)
        
        self.connect_db()
        self.create_tables()
        self.clear_knowledge_graph()
        self.generate_primates_graph()
        self.save_to_database()
        self.get_graph_stats()

        # 生成关卡与题目
        self.generate_game_levels_and_questions()
        
        self.conn.close()
        print("\n✓ 爬虫执行完成！")

if __name__ == '__main__':
    scraper = ChinaPrimatesKnowledgeGraph()
    scraper.run()
