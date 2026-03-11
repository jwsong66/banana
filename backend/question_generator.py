#!/usr/bin/env python3
"""
基于知识图谱自动生成多样化题目的工具
支持多种题型：选择题、填空题、拖拽题、视频题、音频题
"""

import json
import random
from typing import List, Dict, Any

class QuestionGenerator:
    """基于知识图谱自动生成题目"""
    
    def __init__(self, nodes: List[Dict], edges: List[Dict]):
        """
        初始化题目生成器
        :param nodes: 知识图谱节点列表
        :param edges: 知识图谱关系列表
        """
        self.nodes = nodes
        self.edges = edges
        self._decode_properties = lambda props: json.loads(props) if isinstance(props, str) else (props or {})
        self._organize_nodes()
        
    def _organize_nodes(self):
        """组织节点便于查询"""
        self.species = [n for n in self.nodes if n['type'] == 'species']
        self.genus = [n for n in self.nodes if n['type'] == 'genus']
        self.regions = [n for n in self.nodes if n['type'] == 'region']
        self.habitats = [n for n in self.nodes if n['type'] == 'habitat']
        self.threats = [n for n in self.nodes if n['type'] == 'threat']
        self.behaviors = [n for n in self.nodes if n['type'] in ['social_behavior', 'behavior']]
        self.conservation = [n for n in self.nodes if n['type'] == 'conservation_action']
        self.adaptations = [n for n in self.nodes if n['type'] in ['adaptation', 'morphology', 'communication']]
        self.values = [n for n in self.nodes if n['type'] == 'value']
        
        # 创建节点ID到节点的映射
        self.node_map = {n['id']: n for n in self.nodes}
        
        # 创建物种到相关信息的映射
        self._build_species_relationships()
        
    def _get_node_properties(self, node: Dict) -> Dict:
        """获取节点属性"""
        return self._decode_properties(node.get('properties'))
    
    def _build_species_relationships(self):
        """构建物种与其他节点的关系映射"""
        self.species_regions = {}
        self.species_habitats = {}
        self.species_threats = {}
        
        for species in self.species:
            species_id = species['id']
            self.species_regions[species_id] = []
            self.species_habitats[species_id] = []
            self.species_threats[species_id] = []
            
            # 查找与该物种相关的区域
            for edge in self.edges:
                if edge.get('source') == species_id or edge.get('target') == species_id:
                    other_id = edge.get('target') if edge.get('source') == species_id else edge.get('source')
                    if other_id in self.node_map:
                        node = self.node_map[other_id]
                        if node['type'] == 'region':
                            self.species_regions[species_id].append(node)
                        elif node['type'] == 'habitat':
                            self.species_habitats[species_id].append(node)
                        elif node['type'] == 'threat':
                            self.species_threats[species_id].append(node)
    
    def _find_edges(self, source_id: str = None, target_id: str = None) -> List[Dict]:
        """查找符合条件的关系"""
        result = []
        for edge in self.edges:
            if source_id and edge.get('source') != source_id:
                continue
            if target_id and edge.get('target') != target_id:
                continue
            result.append(edge)
        return result
    
    def generate_species_questions(self) -> List[Dict]:
        """生成物种相关题目"""
        questions = []
        
        # 1. 物种总数选择题
        species_count = len(self.species)
        questions.append({
            "type": "choice",
            "text": "中国灵长类知识图谱中包含了多少个物种节点？",
            "options": [
                str(species_count - 2),
                str(species_count - 1),
                str(species_count),
                str(species_count + 1)
            ],
            "correct": str(species_count),
            "explanation": f"图谱中共有 {species_count} 个物种节点。",
            "points": 10
        })
        
        # 2. 物种名称匹配题
        if self.species:
            sample_species = random.sample(self.species, min(3, len(self.species)))
            for species in sample_species:
                props = self._get_node_properties(species)
                scientific_name = props.get('scientific_name', '')
                
                if scientific_name:
                    other_species = [s for s in random.sample(self.species, min(3, len(self.species))) if s['id'] != species['id']]
                    other_names = [self._get_node_properties(s).get('scientific_name', '未知') for s in other_species]
                    
                    questions.append({
                        "type": "choice",
                        "text": f"哪个是 {species['label']} 的学名？",
                        "options": [scientific_name] + other_names[:3],
                        "correct": scientific_name,
                        "explanation": f"{species['label']} 的学名是 {scientific_name}。",
                        "points": 8
                    })
        
        # 3. 物种保护等级题
        endangered_species = [s for s in self.species if 'EN' in self._get_node_properties(s).get('status', '')]
        critical_species = [s for s in self.species if 'CR' in self._get_node_properties(s).get('status', '')]
        
        if critical_species:
            species = random.choice(critical_species)
            props = self._get_node_properties(species)
            status = props.get('status', '')
            
            questions.append({
                "type": "choice",
                "text": f"{species['label']} 的IUCN保护等级是什么？",
                "options": ["濒危 (EN)", "极危 (CR)", "易危 (VU)", "无危 (LC)"],
                "correct": "极危 (CR)",
                "explanation": f"{species['label']} 处于极危 (CR) 状态，是全球最濒危的灵长类之一。",
                "points": 12
            })
        
        return questions
    
    def generate_distribution_questions(self) -> List[Dict]:
        """生成分布地理相关题目"""
        questions = []
        
        if not self.regions:
            return questions
        
        # 1. 地区物种多样性题
        region_species_map = {}
        for species in self.species:
            # 通过边查找分布地
            for edge in self._find_edges(target_id=species['id']):
                source = next((n for n in self.nodes if n['id'] == edge['source']), None)
                if source and source['type'] == 'region':
                    if source['id'] not in region_species_map:
                        region_species_map[source['id']] = []
                    region_species_map[source['id']].append(species['label'])
        
        if region_species_map:
            max_region = max(region_species_map.items(), key=lambda x: len(x[1]))
            region_node = next(n for n in self.regions if n['id'] == max_region[0])
            
            questions.append({
                "type": "choice",
                "text": f"哪个地区的灵长类物种数量最多？",
                "options": [region_node['label']] + [r['label'] for r in random.sample([x for x in self.regions if x['id'] != max_region[0]], min(3, len(self.regions)-1))],
                "correct": region_node['label'],
                "explanation": f"{region_node['label']} 拥有 {len(max_region[1])} 个物种，是灵长类多样性最丰富的地区。",
                "points": 10
            })
        
        # 2. 物种分布地题
        for species in random.sample(self.species, min(2, len(self.species))):
            # 查找此物种的分布地
            distributed_regions = []
            for edge in self.edges:
                if edge.get('target') == species['id'] and edge.get('label') in ['分布于', '栖息于']:
                    source = next((n for n in self.regions if n['id'] == edge.get('source')), None)
                    if source:
                        distributed_regions.append(source['label'])
            
            if distributed_regions:
                other_regions = [r['label'] for r in self.regions if r['label'] not in distributed_regions]
                options = distributed_regions + random.sample(other_regions, min(2, len(other_regions)))
                
                questions.append({
                    "type": "choice",
                    "text": f"{species['label']} 主要分布在以下哪个地区？",
                    "options": options[:4],
                    "correct": distributed_regions[0],
                    "explanation": f"{species['label']} 分布在 {', '.join(distributed_regions)}。",
                    "points": 10
                })
        
        return questions
    
    def generate_habitat_questions(self) -> List[Dict]:
        """生成栖息地相关题目"""
        questions = []
        
        if not self.habitats:
            return questions
        
        # 1. 栖息地类型选择题
        habitat_count = len(self.habitats)
        questions.append({
            "type": "choice",
            "text": f"图谱中定义了多少种灵长类栖息地类型？",
            "options": [str(habitat_count-1), str(habitat_count), str(habitat_count+1), str(habitat_count+2)],
            "correct": str(habitat_count),
            "explanation": f"知识图谱中包含 {habitat_count} 种栖息地类型。",
            "points": 8
        })
        
        # 2. 物种-栖息地匹配题
        species_with_habitat = []
        for species in self.species:
            edges = self._find_edges(target_id=species['id'])
            habitats = [next((h for h in self.habitats if h['id'] == e.get('source')), None) for e in edges if any(h['id'] == e.get('source') for h in self.habitats)]
            habitats = [h for h in habitats if h]
            if habitats:
                species_with_habitat.append((species, habitats))
        
        for species, habitats in random.sample(species_with_habitat, min(2, len(species_with_habitat))):
            habitat_names = [h['label'] for h in habitats]
            all_habitats = [h['label'] for h in self.habitats]
            other_habitats = [h for h in all_habitats if h not in habitat_names]
            
            options = habitat_names + random.sample(other_habitats, min(2, len(other_habitats)))
            questions.append({
                "type": "choice",
                "text": f"{species['label']} 适应的栖息地是？",
                "options": options[:4],
                "correct": habitat_names[0],
                "explanation": f"{species['label']} 主要栖息在 {', '.join(habitat_names)}。",
                "points": 10
            })
        
        return questions
    
    def generate_threat_questions(self) -> List[Dict]:
        """生成威胁相关题目"""
        questions = []
        
        if not self.threats:
            return questions
        
        # 1. 威胁类型题
        threat_count = len(self.threats)
        questions.append({
            "type": "choice",
            "text": "灵长类面临的主要威胁有多少种被记录在图谱中？",
            "options": [str(threat_count-1), str(threat_count), str(threat_count+1), str(threat_count+2)],
            "correct": str(threat_count),
            "explanation": f"知识图谱识别了 {threat_count} 种主要威胁因素。",
            "points": 10
        })
        
        # 2. 威胁原因题
        major_threats = self.threats[:min(3, len(self.threats))]
        for threat in major_threats:
            threat_names = [t['label'] for t in self.threats]
            other_threats = [t for t in threat_names if t != threat['label']]
            
            questions.append({
                "type": "choice",
                "text": f"以下哪个不是图谱中记录的灵长类威胁？",
                "options": random.sample(threat_names, min(3, len(threat_names))) + random.sample(other_threats, 1),
                "correct": random.sample(other_threats, 1)[0],
                "explanation": f"图谱中记录的主要威胁包括：{', '.join(threat_names)}。",
                "points": 10
            })
            break  # 只生成一个
        
        return questions
    
    def generate_behavior_questions(self) -> List[Dict]:
        """生成行为学相关题目"""
        questions = []
        
        if not self.behaviors:
            return questions
        
        # 1. 社会结构题
        behavior_count = len(self.behaviors)
        questions.append({
            "type": "choice",
            "text": f"灵长类在图谱中被定义了多少种社会结构类型？",
            "options": [str(behavior_count-1), str(behavior_count), str(behavior_count+1), str(behavior_count+2)],
            "correct": str(behavior_count),
            "explanation": f"知识图谱定义了 {behavior_count} 种社会结构。",
            "points": 8
        })
        
        # 2. 行为特征题
        for behavior in random.sample(self.behaviors, min(2, len(self.behaviors))):
            behavior_labels = [b['label'] for b in self.behaviors]
            other_behaviors = [b for b in behavior_labels if b != behavior['label']]
            
            questions.append({
                "type": "choice",
                "text": f"以下哪个是灵长类社会结构的一种？",
                "options": [behavior['label']] + random.sample(other_behaviors, min(3, len(other_behaviors))),
                "correct": behavior['label'],
                "explanation": f"{behavior['label']} 是灵长类常见的社会组织形式。",
                "points": 9
            })
        
        return questions
    
    def generate_conservation_questions(self) -> List[Dict]:
        """生成保护行动相关题目"""
        questions = []
        
        if not self.conservation:
            return questions
        
        # 1. 保护行动数量题
        conservation_count = len(self.conservation)
        questions.append({
            "type": "choice",
            "text": f"图谱中记录了多少种灵长类保护行动？",
            "options": [str(conservation_count-1), str(conservation_count), str(conservation_count+1), str(conservation_count+2)],
            "correct": str(conservation_count),
            "explanation": f"知识图谱包含 {conservation_count} 种保护行动方案。",
            "points": 10
        })
        
        # 2. 保护措施题
        for action in random.sample(self.conservation, min(3, len(self.conservation))):
            action_labels = [c['label'] for c in self.conservation]
            other_actions = [c for c in action_labels if c != action['label']]
            
            questions.append({
                "type": "choice",
                "text": f"以下哪项是灵长类保护的重要措施？",
                "options": [action['label']] + random.sample(other_actions, min(3, len(other_actions))),
                "correct": action['label'],
                "explanation": f"{action['label']} 是有效的灵长类保护行动。",
                "points": 11
            })
        
        return questions
    
    def generate_comprehensive_questions(self) -> List[Dict]:
        """生成综合推理题目"""
        questions = []
        
        if self.species and self.threats and self.conservation:
            species = random.choice(self.species)
            threat = random.choice(self.threats)
            action = random.choice(self.conservation)
            
            questions.append({
                "type": "choice",
                "text": f"为了应对 {species['label']} 面临的 {threat['label']}, 最合适的保护措施应该是？",
                "options": [action['label']] + [c['label'] for c in random.sample([x for x in self.conservation if x['id'] != action['id']], min(3, len(self.conservation)-1))],
                "correct": action['label'],
                "explanation": f"采取 {action['label']} 能有效缓解 {threat['label']} 对 {species['label']} 的影响。",
                "points": 15
            })
        
        # 添加物种比较题
        if len(self.species) >= 2:
            species_sample = random.sample(self.species, 2)
            s1, s2 = species_sample[0], species_sample[1]
            props1 = self._get_node_properties(s1)
            props2 = self._get_node_properties(s2)
            
            status1 = props1.get('status', '未知')
            status2 = props2.get('status', '未知')
            
            questions.append({
                "type": "choice",
                "text": f"比较 {s1['label']} 和 {s2['label']}, 哪个物种的保护等级更高？",
                "options": [s1['label'], s2['label'], "两者相同", "无法比较"],
                "correct": s1['label'] if 'CR' in status1 or ('EN' in status1 and 'CR' not in status2) else s2['label'],
                "explanation": f"{s1['label']} 为 {status1}, {s2['label']} 为 {status2}。",
                "points": 12
            })
        
        # 添加栖息地适应性题
        if self.species and self.habitats:
            species = random.choice(self.species)
            habitats = self.species_habitats.get(species['id'], [])
            if habitats:
                correct_habitat = habitats[0]
                other_habitats = [h for h in self.habitats if h['id'] != correct_habitat['id']]
                
                questions.append({
                    "type": "choice",
                    "text": f"{species['label']} 最适应以下哪种生态环境？",
                    "options": [correct_habitat['label']] + [h['label'] for h in random.sample(other_habitats, min(3, len(other_habitats)))],
                    "correct": correct_habitat['label'],
                    "explanation": f"{species['label']} 主要栖息在 {correct_habitat['label']} 中。",
                    "points": 13
                })
        
        return questions
    
    def generate_adaptation_questions(self) -> List[Dict]:
        """生成适应性特征相关题目"""
        questions = []
        
        if not self.adaptations:
            return questions
        
        # 适应特征题
        for adaptation in random.sample(self.adaptations, min(3, len(self.adaptations))):
            # 找到具有该适应特征的物种或类群
            related_nodes = []
            for edge in self.edges:
                if edge.get('target') == adaptation['id']:
                    source_node = self.node_map.get(edge.get('source'))
                    if source_node and source_node['type'] in ['species', 'genus']:
                        related_nodes.append(source_node)
            
            if related_nodes:
                node = related_nodes[0]
                other_adaptations = [a['label'] for a in self.adaptations if a['id'] != adaptation['id']]
                
                questions.append({
                    "type": "choice",
                    "text": f"{node['label']} 具有以下哪种适应性特征？",
                    "options": [adaptation['label']] + random.sample(other_adaptations, min(3, len(other_adaptations))),
                    "correct": adaptation['label'],
                    "explanation": f"{node['label']} 具有 {adaptation['label']} 的特征，使其能更好地适应环境。",
                    "points": 11
                })
        
        return questions
    
    def generate_region_diversity_questions(self) -> List[Dict]:
        """生成地区生物多样性相关题目"""
        questions = []
        
        if not self.regions:
            return questions
        
        # 统计各地区的物种数量
        region_species_count = {}
        for region in self.regions:
            count = len(self.species_regions.get(region['id'], []))
            if count > 0:
                region_species_count[region['id']] = count
        
        if region_species_count:
            # 找出物种最多的地区
            richest_region_id = max(region_species_count, key=region_species_count.get)
            richest_region = self.node_map[richest_region_id]
            max_count = region_species_count[richest_region_id]
            
            other_regions = [self.node_map[rid]['label'] for rid in region_species_count if rid != richest_region_id]
            
            questions.append({
                "type": "choice",
                "text": "哪个地区的灵长类物种多样性最丰富？",
                "options": [richest_region['label']] + random.sample(other_regions, min(3, len(other_regions))),
                "correct": richest_region['label'],
                "explanation": f"{richest_region['label']} 拥有最丰富的灵长类物种资源。",
                "points": 12
            })
        
        return questions
    
    def generate_threat_severity_questions(self) -> List[Dict]:
        """生成威胁严重程度相关题目"""
        questions = []
        
        if not self.threats:
            return questions
        
        # 找出最严重的威胁
        for threat in self.threats:
            props = self._get_node_properties(threat)
            severity = props.get('severity', '')
            
            if severity:
                questions.append({
                    "type": "choice",
                    "text": f"{threat['label']} 对灵长类的威胁程度是？",
                    "options": ["低", "中", "高", "极高"],
                    "correct": severity if severity in ["低", "中", "高", "极高"] else "中",
                    "explanation": f"{threat['label']} 的威胁等级为 {severity}。",
                    "points": 10
                })
                break  # 只生成一道
        
        return questions
    
    def generate_value_questions(self) -> List[Dict]:
        """生成价值相关题目"""
        questions = []
        
        if not self.values:
            return questions
        
        # 价值类型题
        value_count = len(self.values)
        questions.append({
            "type": "choice",
            "text": f"灵长类动物具有多少种重要价值？",
            "options": [str(value_count-1), str(value_count), str(value_count+1), str(value_count+2)],
            "correct": str(value_count),
            "explanation": f"灵长类具有 {value_count} 种重要价值：科学、文化、生态等。",
            "points": 9
        })
        
        # 价值内容题
        for value in random.sample(self.values, min(2, len(self.values))):
            value_labels = [v['label'] for v in self.values]
            other_values = [v for v in value_labels if v != value['label']]
            
            questions.append({
                "type": "choice",
                "text": f"以下哪项是灵长类的重要价值之一？",
                "options": [value['label']] + random.sample(other_values, min(3, len(other_values))),
                "correct": value['label'],
                "explanation": f"{value['label']} 是灵长类动物的重要价值体现。",
                "points": 8
            })
        
        return questions
    
    def generate_fill_blank_questions(self) -> List[Dict]:
        """生成填空题"""
        questions = []
        
        # 物种学名填空题
        for species in random.sample(self.species, min(3, len(self.species))):
            props = self._get_node_properties(species)
            scientific_name = props.get('scientific_name', '')
            
            if scientific_name:
                # 提取属名和种名
                parts = scientific_name.split()
                if len(parts) >= 2:
                    genus = parts[0]
                    species_name = parts[1] if len(parts) > 1 else '___'
                    
                    questions.append({
                        "type": "fill_blank",
                        "text": f"{species['label']} 的学名是 {genus} {species_name}，请填空："
                               f" {genus} 是属名，{species_name.replace(species_name, '___')} 是___。",
                        "blank": "种名",
                        "correct": "种名",
                        "explanation": f"生物学名的第二部分是种名。{species['label']} 的完整学名是 {scientific_name}。",
                        "points": 10
                    })
        
        # 保护等级填空题
        endangered_species = [s for s in self.species if 'CR' in self._get_node_properties(s).get('status', '')]
        if endangered_species:
            sp = endangered_species[0]
            props = self._get_node_properties(sp)
            status = props.get('status', '')
            
            questions.append({
                "type": "fill_blank",
                "text": f"{sp['label']} 的IUCN保护等级是___，种群数量为___。",
                "blank": "保护等级",
                "correct": status.split()[0],  # 提取 CR/EN 等
                "explanation": f"{sp['label']} 处于 {status} 状态，需要最高级别保护。",
                "points": 11
            })
        
        # 地理分布填空题
        for region in random.sample(self.regions, min(2, len(self.regions))):
            props = self._get_node_properties(region)
            species_count = props.get('灵长类物种数', 0)
            
            questions.append({
                "type": "fill_blank",
                "text": f"{region['label']} 地区有___个灵长类物种分布。",
                "blank": "物种数",
                "correct": str(species_count),
                "explanation": f"{region['label']} 是中国重要的灵长类分布地，拥有丰富的物种多样性。",
                "points": 9
            })
        
        return questions
    
    def generate_true_false_questions(self) -> List[Dict]:
        """生成判断题"""
        questions = []
        
        # 物种信息判断
        if self.species:
            # 真判断题
            species = random.choice(self.species)
            props = self._get_node_properties(species)
            
            questions.append({
                "type": "true_false",
                "text": f"{species['label']} 是中国特有的灵长类物种。",
                "correct": "true",
                "explanation": f"是。{species['label']} 是中国境内发现的灵长类。",
                "points": 8
            })
            
            # 假判断题
            false_statement = random.choice([
                f"{random.choice(self.species)['label']} 是猫科动物。",
                f"灵长类都是完全树栖的。",
                f"所有灵长类都很容易人工饲养。"
            ])
            
            questions.append({
                "type": "true_false",
                "text": false_statement,
                "correct": "false",
                "explanation": f"错误。{false_statement} 这个说法不正确。",
                "points": 8
            })
        
        # 保护信息判断
        critically_endangered = [s for s in self.species if 'CR' in self._get_node_properties(s).get('status', '')]
        if critically_endangered:
            sp = critically_endangered[0]
            
            questions.append({
                "type": "true_false",
                "text": f"{sp['label']} 是极危物种，需要最高级别的保护。",
                "correct": "true",
                "explanation": f"是。{sp['label']} 的保护等级为极危(CR)，是全球最濒危的灵长类之一。",
                "points": 9
            })
        
        # 地理分布判断
        yunnan_species = [s for s in self.species if '云南' in self._get_node_properties(s).get('distribution', '')]
        if yunnan_species:
            questions.append({
                "type": "true_false",
                "text": "云南地区是中国灵长类物种最集中的地区。",
                "correct": "true",
                "explanation": "是。云南拥有最丰富的灵长类物种资源，是生物多样性最丰富的地区。",
                "points": 10
            })
        
        return questions
    
    def generate_multiple_choice_questions(self) -> List[Dict]:
        """生成多选题"""
        questions = []
        
        # 物种特征多选题
        if len(self.species) >= 3:
            species_sample = random.sample(self.species, min(3, len(self.species)))
            all_species = [s['label'] for s in self.species]
            
            species_labels = [s['label'] for s in species_sample]
            other_species = [s for s in all_species if s not in species_labels]
            
            questions.append({
                "type": "multiple_choice",
                "text": "以下哪些是中国灵长类物种？(选择所有正确答案)",
                "options": species_labels + random.sample(other_species, min(2, len(other_species))) + ["狮子", "老鼠"],
                "correct": species_labels,
                "explanation": f"中国灵长类物种包括: {', '.join(species_labels)}。",
                "points": 15
            })
        
        # 保护措施多选题
        if len(self.conservation) >= 3:
            actions = random.sample(self.conservation, min(4, len(self.conservation)))
            action_labels = [a['label'] for a in actions]
            fake_actions = ["猎杀种群控制", "破坏栖息地", "禁止研究", "商业贸易"]
            
            questions.append({
                "type": "multiple_choice",
                "text": "以下哪些是有效的灵长类保护措施？(选择所有正确答案)",
                "options": action_labels + random.sample(fake_actions, 2),
                "correct": action_labels,
                "explanation": f"有效的保护措施包括: {', '.join(action_labels)}。",
                "points": 16
            })
        
        # 威胁因素多选题
        if len(self.threats) >= 3:
            threats = random.sample(self.threats, min(4, len(self.threats)))
            threat_labels = [t['label'] for t in threats]
            fake_threats = ["航空污染", "电磁波干扰", "月光减少"]
            
            questions.append({
                "type": "multiple_choice",
                "text": "以下哪些是灵长类面临的主要威胁？(选择所有正确答案)",
                "options": threat_labels + random.sample(fake_threats, 2),
                "correct": threat_labels,
                "explanation": f"灵长类面临的主要威胁包括: {', '.join(threat_labels)}。",
                "points": 14
            })
        
        return questions
    
    def generate_matching_questions(self) -> List[Dict]:
        """生成配对题"""
        questions = []
        
        # 物种与学名配对
        if len(self.species) >= 4:
            species_sample = random.sample(self.species, min(4, len(self.species)))
            
            pairs = []
            for sp in species_sample:
                props = self._get_node_properties(sp)
                scientific_name = props.get('scientific_name', '未知')
                if scientific_name != '未知':
                    pairs.append({
                        "left": sp['label'],
                        "right": scientific_name
                    })
            
            if len(pairs) >= 3:
                # 打乱右侧选项
                right_options = [p['right'] for p in pairs]
                shuffled_right = random.sample(right_options, len(right_options))
                
                questions.append({
                    "type": "matching",
                    "text": "请将中文名与学名正确配对：",
                    "pairs": pairs,
                    "correct": {p['left']: p['right'] for p in pairs},
                    "explanation": "物种的学名是国际通用的科学名称，由属名和种名组成。",
                    "points": 18
                })
        
        # 地区与特有物种配对
        if len(self.regions) >= 3 and len(self.species) >= 3:
            region_sample = random.sample(self.regions, min(3, len(self.regions)))
            
            pairs = []
            for region in region_sample:
                # 查找该地区的特有物种
                species_in_region = [s for s in self.species if region['label'] in self._get_node_properties(s).get('distribution', '')]
                if species_in_region:
                    pairs.append({
                        "left": region['label'],
                        "right": random.choice(species_in_region)['label']
                    })
            
            if len(pairs) >= 2:
                questions.append({
                    "type": "matching",
                    "text": "请将地区与其代表物种配对：",
                    "pairs": pairs,
                    "correct": {p['left']: p['right'] for p in pairs},
                    "explanation": "中国不同地区拥有不同的灵长类物种。",
                    "points": 17
                })
        
        return questions
    
    def generate_ordering_questions(self) -> List[Dict]:
        """生成排序题"""
        questions = []
        
        # 保护等级排序（从危险到安全）
        if self.species:
            # 选取不同保护等级的物种
            species_by_status = {}
            for sp in self.species:
                props = self._get_node_properties(sp)
                status = props.get('status', '').split()[0]  # 提取 CR, EN, VU, NT, LC
                if status not in species_by_status:
                    species_by_status[status] = sp
            
            if len(species_by_status) >= 3:
                # 按危险程度排序: CR > EN > VU > NT > LC
                status_order = {'CR': 5, 'EN': 4, 'VU': 3, 'NT': 2, 'LC': 1}
                
                items_to_order = []
                for status in ['CR', 'EN', 'VU', 'NT', 'LC']:
                    if status in species_by_status:
                        items_to_order.append({
                            "item": f"{species_by_status[status]['label']} ({status})",
                            "order": status_order[status]
                        })
                
                if len(items_to_order) >= 3:
                    shuffled = random.sample(items_to_order, len(items_to_order))
                    
                    questions.append({
                        "type": "ordering",
                        "text": "请按保护等级从高到低排序：",
                        "items": [item['item'] for item in shuffled],
                        "correct": [item['item'] for item in sorted(items_to_order, key=lambda x: -x['order'])],
                        "explanation": "灵长类保护等级从高到低依次为：极危(CR) > 濒危(EN) > 易危(VU) > 近危(NT) > 无危(LC)。",
                        "points": 20
                    })
        
        # 海拔梯度排序
        if self.habitats:
            habitats_with_altitude = []
            altitude_order = {
                "0-1000m": 1,
                "500-2000m": 2,
                "1000-3000m": 3,
                "2000-4000m": 4
            }
            
            for habitat in self.habitats:
                props = self._get_node_properties(habitat)
                altitude = props.get('altitude', '')
                if altitude in altitude_order:
                    habitats_with_altitude.append({
                        "item": f"{habitat['label']} ({altitude})",
                        "order": altitude_order[altitude]
                    })
            
            if len(habitats_with_altitude) >= 3:
                shuffled = random.sample(habitats_with_altitude, len(habitats_with_altitude))
                
                questions.append({
                    "type": "ordering",
                    "text": "请按海拔高度从低到高排序栖息地：",
                    "items": [item['item'] for item in shuffled],
                    "correct": [item['item'] for item in sorted(habitats_with_altitude, key=lambda x: x['order'])],
                    "explanation": "不同的灵长类物种适应不同海拔的栖息地环境。",
                    "points": 19
                })
        
        return questions
    
    def generate_all_questions(self) -> List[Dict]:
        """生成所有类型的题目"""
        all_questions = []
        
        all_questions.extend(self.generate_species_questions())
        all_questions.extend(self.generate_distribution_questions())
        all_questions.extend(self.generate_habitat_questions())
        all_questions.extend(self.generate_threat_questions())
        all_questions.extend(self.generate_behavior_questions())
        all_questions.extend(self.generate_conservation_questions())
        all_questions.extend(self.generate_comprehensive_questions())
        all_questions.extend(self.generate_adaptation_questions())
        all_questions.extend(self.generate_region_diversity_questions())
        all_questions.extend(self.generate_threat_severity_questions())
        all_questions.extend(self.generate_value_questions())
        all_questions.extend(self.generate_fill_blank_questions())
        all_questions.extend(self.generate_true_false_questions())
        all_questions.extend(self.generate_multiple_choice_questions())
        all_questions.extend(self.generate_matching_questions())
        all_questions.extend(self.generate_ordering_questions())
        
        return all_questions
    
    def generate_questions_for_level(self, level: int, num_questions: int = 3) -> List[Dict]:
        """为指定关卡生成题目
        
        :param level: 关卡号 (1-5)
        :param num_questions: 每个关卡的题目数
        :return: 题目列表
        """
        # 不同难度的题型分布
        if level == 1:
            # 第一关：基础识别 - 主要选择题和判断题
            questions = (self.generate_species_questions() + 
                        self.generate_true_false_questions()[:2])
        elif level == 2:
            # 第二关：知识理解 - 选择题、填空题
            questions = (self.generate_species_questions() + 
                        self.generate_distribution_questions() +
                        self.generate_fill_blank_questions()[:2] +
                        self.generate_true_false_questions()[:1])
        elif level == 3:
            # 第三关：应用分析 - 填空题、多选题、配对题
            questions = (self.generate_distribution_questions() + 
                        self.generate_habitat_questions() +
                        self.generate_fill_blank_questions()[:1] +
                        self.generate_matching_questions()[:1])
        elif level == 4:
            # 第四关：综合推理 - 多选题、排序题、填空题
            questions = (self.generate_threat_questions() + 
                        self.generate_behavior_questions() +
                        self.generate_multiple_choice_questions()[:1] +
                        self.generate_ordering_questions()[:1])
        elif level == 5:
            # 第五关：专家挑战 - 综合题、配对题、排序题
            questions = (self.generate_conservation_questions() + 
                        self.generate_comprehensive_questions() +
                        self.generate_value_questions() +
                        self.generate_multiple_choice_questions()[:1] +
                        self.generate_matching_questions()[:1] +
                        self.generate_ordering_questions()[:1])
        else:
            questions = self.generate_all_questions()
        
        # 随机选择指定数量的题目
        if len(questions) > num_questions:
            questions = random.sample(questions, num_questions)
        elif len(questions) < num_questions:
            # 如果题目不够，补充综合题
            additional = self.generate_all_questions()
            questions.extend(additional)
            if len(questions) > num_questions:
                questions = random.sample(questions, num_questions)
        
        return questions
