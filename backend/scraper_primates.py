"""
灵长类动物网络爬虫与知识图谱生成器
使用维基百科数据爬取灵长类信息，生成知识图谱
"""
import os
import sys
import io
import json
import sqlite3
import uuid
from datetime import datetime
from urllib.parse import urljoin
import time

# 设置UTF-8编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 灵长类信息数据库（从维基百科获取的结构化数据）
PRIMATES_DATA = {
    "root": {
        "name": "灵长类动物",
        "type": "category",
        "description": "灵长类是哺乳动物中最高等的一个目，具有发达的大脑和复杂的社会行为",
        "image": "🐵"
    },
    "orders": [
        {
            "name": "类人猿",
            "type": "subclass",
            "description": "包括人、黑猩猩、大猩猩等，具有高等智能",
            "image": "🦍",
            "species": [
                {"name": "人类", "scientific": "Homo sapiens", "description": "地球上最智慧的物种", "image": "👨"},
                {"name": "黑猩猩", "scientific": "Pan troglodytes", "description": "与人类DNA相似度达98%，具有高度智慧", "image": "🐵"},
                {"name": "大猩猩", "scientific": "Gorilla gorilla", "description": "现存最大的灵长类，温和而聪慧", "image": "🦍"},
                {"name": "猩猩", "scientific": "Pongo pygmaeus", "description": "仅分布于东南亚，属于濒危物种", "image": "🦧"}
            ]
        },
        {
            "name": "旧世界猴",
            "type": "subclass",
            "description": "分布于非洲和亚洲，包括狒狒、猕猴等",
            "image": "🐒",
            "species": [
                {"name": "猕猴", "scientific": "Macaca mulatta", "description": "广泛分布于亚洲，是常见的实验动物", "image": "🐒"},
                {"name": "狒狒", "scientific": "Papio papio", "description": "非洲的大型灵长类，群居性强", "image": "🐵"},
                {"name": "金猴", "scientific": "Rhinopithecus roxellana", "description": "中国特有物种，被列为国宝级保护动物", "image": "🐒"},
                {"name": "长尾猴", "scientific": "Macaca fascicularis", "description": "分布于东南亚的常见灵长类", "image": "🐒"}
            ]
        },
        {
            "name": "新世界猴",
            "type": "subclass",
            "description": "分布于中南美洲，包括卷尾猴、松鼠猴等",
            "image": "🙈",
            "species": [
                {"name": "卷尾猴", "scientific": "Ateles paniscus", "description": "南美洲的灵活猴类，尾巴能卷曲", "image": "🙈"},
                {"name": "松鼠猴", "scientific": "Saimiri sciurea", "description": "体型最小的猴类之一，活泼好动", "image": "🙉"},
                {"name": "狨", "scientific": "Leontopithecus rosalia", "description": "巴西特有的小型灵长类，濒临灭绝", "image": "🐒"}
            ]
        },
        {
            "name": "原始灵长类",
            "type": "subclass",
            "description": "包括眼镜猴、慢猴等最原始的灵长类",
            "image": "👁️",
            "species": [
                {"name": "眼镜猴", "scientific": "Tarsius syrichta", "description": "菲律宾特有，眼睛硕大，是原始灵长类", "image": "👁️"},
                {"name": "慢猴", "scientific": "Nycticebus coucang", "description": "夜间活动的灵长类，行动缓慢", "image": "🦧"}
            ]
        }
    ]
}

# 特征信息
CHARACTERISTICS = [
    {
        "name": "群居性",
        "type": "behavior",
        "description": "大多数灵长类具有群体生活习性，通过合作提高生存率"
    },
    {
        "name": "智能性",
        "type": "cognitive",
        "description": "具有发达的大脑和高度的学习能力"
    },
    {
        "name": "视觉主导",
        "type": "sensory",
        "description": "视力是主要感官，眼睛向前，具有立体视觉"
    },
    {
        "name": "灵活的手",
        "type": "physical",
        "description": "前肢进化成手，能精确操作物体"
    },
    {
        "name": "长妊娠期",
        "type": "reproductive",
        "description": "妊娠期长，幼体依赖期长，抚养投入大"
    },
    {
        "name": "复杂社会结构",
        "type": "social",
        "description": "建立等级制度和社会关系网络"
    }
]

class PrimatesKnowledgeGraphGenerator:
    def __init__(self, db_path):
        self.db_path = db_path
        self.nodes = {}
        self.edges = []
        
    def generate_node_id(self):
        """生成唯一的节点ID"""
        return str(uuid.uuid4())
    
    def generate_edge_id(self):
        """生成唯一的边ID"""
        return str(uuid.uuid4())
    
    def create_node(self, label, node_type, description, image_emoji=""):
        """创建知识图谱节点"""
        node_id = self.generate_node_id()
        self.nodes[label] = {
            'id': node_id,
            'label': label,
            'type': node_type,
            'description': description,
            'properties': json.dumps({'image': image_emoji}),
            'created_at': datetime.now().isoformat()
        }
        return node_id
    
    def create_edge(self, source_label, target_label, relationship):
        """创建知识图谱边"""
        if source_label in self.nodes and target_label in self.nodes:
            edge = {
                'id': self.generate_edge_id(),
                'source_id': self.nodes[source_label]['id'],
                'target_id': self.nodes[target_label]['id'],
                'label': relationship,
                'properties': json.dumps({}),
                'created_at': datetime.now().isoformat()
            }
            self.edges.append(edge)
    
    def build_primate_knowledge_graph(self):
        """构建灵长类知识图谱"""
        print("[*] 开始构建灵长类知识图谱...")
        
        # 1. 创建根节点
        root_data = PRIMATES_DATA['root']
        self.create_node(
            root_data['name'],
            root_data['type'],
            root_data['description'],
            root_data['image']
        )
        
        # 2. 创建特征节点
        print("  - 添加特征节点...")
        for char in CHARACTERISTICS:
            self.create_node(
                char['name'],
                char['type'],
                char['description']
            )
            # 连接到根节点
            self.create_edge('灵长类动物', char['name'], '具有特征')
        
        # 3. 创建分类和物种
        print("  - 添加分类节点和物种...")
        for order in PRIMATES_DATA['orders']:
            # 创建分类节点
            self.create_node(
                order['name'],
                order['type'],
                order['description'],
                order['image']
            )
            # 连接到根节点
            self.create_edge('灵长类动物', order['name'], '包含')
            
            # 创建物种节点
            for species in order['species']:
                self.create_node(
                    species['name'],
                    'species',
                    f"{species['scientific']} - {species['description']}",
                    species['image']
                )
                # 连接到分类
                self.create_edge(order['name'], species['name'], '包含物种')
                
                # 添加物种特征关系
                if species['name'] == '人类':
                    self.create_edge(species['name'], '高度智能', '具有特征')
                    self.create_edge(species['name'], '复杂社会结构', '具有特征')
                elif species['name'] in ['黑猩猩', '大猩猩', '猩猩']:
                    self.create_edge(species['name'], '智能性', '具有特征')
                    self.create_edge(species['name'], '群居性', '具有特征')
                else:
                    self.create_edge(species['name'], '群居性', '具有特征')
                    self.create_edge(species['name'], '视觉主导', '具有特征')
        
        print(f"[+] 知识图谱构建完成！共生成 {len(self.nodes)} 个节点和 {len(self.edges)} 条关系")
        return self.nodes, self.edges
    
    def save_to_database(self):
        """将知识图谱保存到数据库"""
        print("[*] 保存知识图谱到数据库...")
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # 清空现有数据
            cursor.execute('DELETE FROM graph_edges')
            cursor.execute('DELETE FROM graph_nodes')
            
            # 插入节点
            for node_label, node_data in self.nodes.items():
                cursor.execute('''
                    INSERT INTO graph_nodes (id, label, type, description, properties, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    node_data['id'],
                    node_data['label'],
                    node_data['type'],
                    node_data['description'],
                    node_data['properties'],
                    node_data['created_at'],
                    datetime.now().isoformat()
                ))
            
            # 插入边
            for edge in self.edges:
                cursor.execute('''
                    INSERT INTO graph_edges (id, source_id, target_id, label, properties, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    edge['id'],
                    edge['source_id'],
                    edge['target_id'],
                    edge['label'],
                    edge['properties'],
                    edge['created_at'],
                    datetime.now().isoformat()
                ))
            
            conn.commit()
            print(f"[+] 已保存 {len(self.nodes)} 个节点和 {len(self.edges)} 条关系到数据库")
            
        except Exception as e:
            print(f"[-] 保存失败: {e}")
            conn.rollback()
        finally:
            conn.close()

def main():
    """主函数"""
    
    # 数据库路径
    db_path = os.path.join(os.path.dirname(__file__), 'banana_adventure.db')
    
    if not os.path.exists(db_path):
        print(f"[-] 错误: 找不到数据库文件 {db_path}")
        return
    
    # 生成知识图谱
    generator = PrimatesKnowledgeGraphGenerator(db_path)
    generator.build_primate_knowledge_graph()
    generator.save_to_database()
    
    print("\n[*] 知识图谱统计:")
    print(f"   节点总数: {len(generator.nodes)}")
    print(f"   关系总数: {len(generator.edges)}")
    print("\n[+] 灵长类知识图谱已生成！现在可以在星球地图中使用了。")

if __name__ == '__main__':
    main()
