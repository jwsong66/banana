from flask import jsonify, request
from flask_restx import Namespace, Resource, fields

api = Namespace('knowledge', description='知识图谱相关操作')

# 简易内存图谱数据（后续可改为数据库/Neo4j）
GRAPH = {
    "nodes": [
        {"id": "1", "label": "黑猩猩", "type": "species", "family": "Hominidae", "images": [], "description": "黑猩猩（Pan troglodytes）是类人猿的一种。"},
        {"id": "2", "label": "大猩猩", "type": "species", "family": "Hominidae", "images": [], "description": "大猩猩（Gorilla gorilla）是现存体型最大的灵长类。"},
        {"id": "3", "label": "猩猩", "type": "species", "family": "Hominidae", "images": [], "description": "猩猩（Pongo pygmaeus）是生活在亚洲的类人猿。"},
        {"id": "4", "label": "人类", "type": "species", "family": "Hominidae", "images": [], "description": "人类（Homo sapiens）。"}
    ],
    "edges": [
        {"source": "1", "target": "2", "relation": "same_family"},
        {"source": "2", "target": "3", "relation": "same_family"},
        {"source": "4", "target": "1", "relation": "close_relative"}
    ]
}


def _find_node(node_id):
    for n in GRAPH['nodes']:
        if str(n['id']) == str(node_id):
            return n
    return None


def _neighbors(node_id):
    nbrs = set()
    for e in GRAPH['edges']:
        if str(e['source']) == str(node_id):
            nbrs.add(str(e['target']))
        if str(e['target']) == str(node_id):
            nbrs.add(str(e['source']))
    return list(nbrs)


@api.route('/graph')
class KnowledgeGraph(Resource):
    def get(self):
        """获取完整的知识图谱（节点 + 边）"""
        return jsonify(GRAPH)


@api.route('/graph/search')
class GraphSearch(Resource):
    def get(self):
        """通过名称或标签搜索节点，参数 q="""
        q = request.args.get('q', '').strip().lower()
        if not q:
            return jsonify([])

        matches = []
        for n in GRAPH['nodes']:
            if q in str(n.get('label', '')).lower() or q in str(n.get('description', '')).lower():
                matches.append(n)

        return jsonify(matches)


@api.route('/graph/nodes/<string:node_id>')
class GraphNode(Resource):
    def get(self, node_id):
        """获取单个节点的详细信息（包括直接相连的邻居）"""
        node = _find_node(node_id)
        if not node:
            return {'message': '节点未找到'}, 404

        # 收集直接相连的节点和关系
        neighbors = []
        for e in GRAPH['edges']:
            if str(e['source']) == str(node_id):
                target = _find_node(e['target'])
                if target:
                    neighbors.append({'node': target, 'relation': e['relation']})
            if str(e['target']) == str(node_id):
                source = _find_node(e['source'])
                if source:
                    neighbors.append({'node': source, 'relation': e['relation']})

        return jsonify({'node': node, 'neighbors': neighbors})


    @api.route('/graph/nodes/<string:node_id>/questions')
    class NodeQuestions(Resource):
        def get(self, node_id):
            """基于节点生成示例题目（用于前端演示）"""
            node = _find_node(node_id)
            if not node:
                return {'message': '节点未找到'}, 404

            # 简单示例题
            questions = [
                {
                    'id': f'q-{node_id}-1',
                    'question_text': f"关于{node['label']}的哪个描述是正确的？",
                    'type': 'choice',
                    'options': [
                        '生活在亚洲',
                        '是一种鸟类',
                        '是大型食肉动物',
                        '生活在海洋'
                    ],
                    'correct_answer': '生活在亚洲',
                    'explanation': node.get('description', '')
                },
                {
                    'id': f'q-{node_id}-2',
                    'question_text': f"{node['label']}属于哪个科？",
                    'type': 'choice',
                    'options': ['Hominidae', 'Felidae', 'Canidae', 'Aves'],
                    'correct_answer': 'Hominidae',
                    'explanation': '大多数类人猿属于大猩猩科（Hominidae）。'
                },
                {
                    'id': f'q-{node_id}-3',
                    'question_text': f"{node['label']}的学名是什么？",
                    'type': 'fill_blank',
                    'blank': node.get('label'),
                    'correct_answer': node.get('label'),
                    'explanation': node.get('description', '')
                }
            ]

            return jsonify({'questions': questions})


@api.route('/graph/path')
class GraphPath(Resource):
    def get(self):
        """查询两节点之间的路径，参数 source, target（节点 id）"""
        source = request.args.get('source')
        target = request.args.get('target')
        if not source or not target:
            return {'message': '需要 source 与 target 参数'}, 400

        # BFS 查找最短路径
        from collections import deque

        visited = set()
        q = deque()
        q.append((str(source), [str(source)]))
        visited.add(str(source))

        found_path = None
        while q:
            current, path = q.popleft()
            if current == str(target):
                found_path = path
                break
            for nb in _neighbors(current):
                if nb not in visited:
                    visited.add(nb)
                    q.append((nb, path + [nb]))

        if not found_path:
            return {'message': '未找到路径'}, 404

        # 构建包含节点与边的路径描述
        path_nodes = [_find_node(nid) for nid in found_path]
        path_edges = []
        for i in range(len(found_path) - 1):
            a, b = found_path[i], found_path[i+1]
            # 找到边
            for e in GRAPH['edges']:
                if (str(e['source']) == a and str(e['target']) == b) or (str(e['source']) == b and str(e['target']) == a):
                    path_edges.append(e)
                    break

        return jsonify({'nodes': path_nodes, 'edges': path_edges, 'path': found_path})


@api.route('/species')
class SpeciesList(Resource):
    def get(self):
        """获取物种列表（兼容旧接口）"""
        return jsonify([
            {"id": 1, "name": "黑猩猩", "scientific_name": "Pan troglodytes"},
            {"id": 2, "name": "大猩猩", "scientific_name": "Gorilla gorilla"},
            {"id": 3, "name": "猩猩", "scientific_name": "Pongo pygmaeus"}
        ])

