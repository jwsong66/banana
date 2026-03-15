from flask import jsonify, request
from flask_restx import Namespace, Resource
from ..services.user_service import user_service
from ..services.jwt_service import token_required
import os
import sqlite3
import json
from datetime import datetime

api = Namespace('game', description='游戏相关操作')


def load_levels_from_db(db_path=None):
    try:
        base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        db = db_path or os.path.join(base, 'banana_adventure.db')
        if not os.path.exists(db):
            return {}

        conn = sqlite3.connect(db)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute('SELECT id, level_number, title, description, reward_coins FROM levels')
        rows = cur.fetchall()
        if not rows:
            conn.close()
            return {}

        levels = {}
        for r in rows:
            lid = int(r['level_number']) if r['level_number'] is not None else int(r['id'])
            level_obj = {
                'id': lid,
                'title': r['title'],
                'description': r['description'] or '',
                'reward_coins': r['reward_coins'] or 0,
                'questions': []
            }

            cur.execute('''
                SELECT id, question_type, question_text, options, correct_answer, explanation, points
                FROM questions WHERE level_id = ? ORDER BY id
            ''', (r['id'],))
            qs = cur.fetchall()
            for q in qs:
                try:
                    opts = json.loads(q['options']) if q['options'] else None
                except Exception:
                    opts = None

                qobj = {
                    'id': str(q['id']),
                    'type': q['question_type'],
                    'question_text': q['question_text'],
                    'options': opts,
                    'correct_answer': q['correct_answer'],
                    'points': q['points'] or 0,
                    'explanation': q['explanation'] or ''
                }
                level_obj['questions'].append(qobj)

            levels[lid] = level_obj

        conn.close()
        return levels
    except Exception:
        return {}


def load_levels_from_files(levels_dir=None):
    try:
        base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        levels_dir = levels_dir or os.path.join(base, 'levels')
        if not os.path.isdir(levels_dir):
            return {}

        levels = {}
        for fname in os.listdir(levels_dir):
            if not fname.endswith('.json'):
                continue
            path = os.path.join(levels_dir, fname)
            try:
                with open(path, 'r', encoding='utf-8') as fh:
                    data = json.load(fh)
            except Exception:
                continue

            lvl_num = int(data.get('level_number') or data.get('id') or 0)
            if not lvl_num:
                continue

            level_obj = {
                'id': lvl_num,
                'title': data.get('title', ''),
                'description': data.get('description', ''),
                'reward_coins': data.get('reward_coins', 0),
                'questions': []
            }

            for q in data.get('questions', []):
                qobj = {
                    'id': str(q.get('id')),
                    'type': q.get('question_type') or q.get('type') or 'choice',
                    'question_text': q.get('question_text') or q.get('text') or '',
                    'options': q.get('options') or [],
                    'correct_answer': q.get('correct_answer'),
                    'points': q.get('points', 10),
                    'explanation': q.get('explanation', '')
                }
                level_obj['questions'].append(qobj)

            levels[lvl_num] = level_obj

        return levels
    except Exception:
        return {}


# 默认内置示例（会被文件或数据库覆盖）
LEVELS = {
    1: {
        'id': 1,
        'title': '看图认种',
        'description': '通过图片识别常见灵长类物种的外形与学名',
        'mechanics': ['choice','true_false','fill_blank'],
        'reward_coins': 20,
        'questions': [
            {'id': '1-1', 'type': 'choice', 'question_text': '下列哪一个是黑猩猩的学名？', 'options': ['Pan troglodytes','Gorilla gorilla','Pongo pygmaeus'], 'correct_answer': 'Pan troglodytes', 'points': 10, 'explanation': '黑猩猩的学名为 Pan troglodytes。', 'media': {'image': '/media/species/chimp.png'}},
            {'id': '1-2', 'type': 'true_false', 'question_text': '这张图片显示的是长臂猿。', 'correct_answer': 'false', 'points': 10, 'explanation': '图片为猕猴类，不是长臂猿。', 'media': {'image': '/media/species/sample2.png'}},
            {'id': '1-3', 'type': 'fill_blank', 'question_text': '黑猩猩属于 ______ 科（填写学名所属科名）。', 'correct_answer': 'Hominidae', 'points': 10, 'explanation': '黑猩猩属于人科（Hominidae）。'}
        ]
    },
    2: {
        'id': 2,
        'title': '栖息地拼图',
        'description': '把生态要素拖放到合适栖息地，理解物种生态位',
        'mechanics': ['drag','matching','multiple_choice'],
        'reward_coins': 30,
        'questions': [
            {'id': '2-1', 'type': 'matching', 'question_text': '将动物与其典型栖息地配对', 'pairs': [{'left':'猕猴','right':'森林'},{'left':'长臂猿','right':'热带雨林'},{'left':'狒狒','right':'草原'}], 'points': 15, 'explanation': '配对题强调物种与其栖息地的匹配。'},
            {'id': '2-2', 'type': 'drag', 'question_text': '把以下资源拖到热带雨林中（拖放水果、树冠、溪流）', 'options': ['水果','沙漠','溪流','树冠'], 'correct_answer': "['水果','溪流','树冠']", 'points': 15, 'explanation': '热带雨林通常有树冠层、丰富水果和水源。'}
        ]
    },
    3: {
        'id': 3,
        'title': '行为侦探',
        'description': '通过短视频或图片序列推断行为目的',
        'mechanics': ['video','choice','short_answer'],
        'reward_coins': 40,
        'questions': [
            {'id': '3-1', 'type': 'video', 'question_text': '观看视频并选择该行为最可能的目的', 'options': ['觅食','社交','求偶'], 'correct_answer': '觅食', 'points': 20, 'explanation': '视频显示个体在尝试获取食物。', 'media': {'video': '/media/videos/foraging1.mp4'}},
            {'id': '3-2', 'type': 'choice', 'question_text': '若看到多个个体互相梳理毛发，这通常表示？', 'options': ['攻击','社交联系','觅食'], 'correct_answer': '社交联系', 'points': 20, 'explanation': '梳理毛发通常是建立/维护社交关系的行为。'}
        ]
    },
    4: {
        'id': 4,
        'title': '演化之旅',
        'description': '理解灵长类主要演化里程碑与谱系关系',
        'mechanics': ['ordering','matching','choice'],
        'reward_coins': 50,
        'questions': [
            {'id': '4-1', 'type': 'ordering', 'question_text': '将以下事件按时间先后排序：A. 猿类与猴类分化；B. 直立行走出现；C. 首次使用工具', 'items': ['A','B','C'], 'correct_answer': "['A','B','C']", 'points': 25, 'explanation': '示例顺序强调演化事件时间线。'},
            {'id': '4-2', 'type': 'choice', 'question_text': '下列哪一特征对灵长类的手眼协调尤为重要？', 'options': ['抓握手','大脑体积小','嗅觉极强'], 'correct_answer': '抓握手', 'points': 25, 'explanation': '抓握手和视觉配合支持精细操作与树栖生活。'}
        ]
    },
    5: {
        'id': 5,
        'title': '生态守护挑战',
        'description': '模拟保护项目，综合决策与权衡',
        'mechanics': ['simulation','multiple_choice','short_answer'],
        'reward_coins': 80,
        'questions': [
            {'id': '5-1', 'type': 'multiple_choice', 'question_text': '你有有限预算，优先用于哪项以最大化种群恢复？', 'options': ['反偷猎','栖息地恢复','公众教育'], 'correct_answer': ['栖息地恢复'], 'points': 40, 'explanation': '长期来看栖息地恢复对种群恢复影响最大。'},
            {'id': '5-2', 'type': 'short_answer', 'question_text': '简述一个可行的社区参与保护方案（40字以内）', 'points': 40, 'explanation': '开放题以评估综合理解与可行性。'}
        ]
    }
}


# 尝试从数据库或文件加载覆盖默认 LEVELS
file_levels = load_levels_from_files()
if file_levels:
    LEVELS.update(file_levels)

db_levels = load_levels_from_db()
if db_levels:
    for k, v in db_levels.items():
        if k not in LEVELS:
            LEVELS[k] = v


@api.route('/levels')
class GameLevels(Resource):
    def get(self):
        return jsonify([
            {
                'id': v['id'],
                'title': v['title'],
                'description': v['description'],
                'reward_coins': v.get('reward_coins', 0),
                'mechanics': v.get('mechanics', []),
                'unlocked': True if v['id'] in [1,2] else False,
                'completed': False
            }
            for k,v in LEVELS.items()
        ])


@api.route('/levels/<int:level_id>')
class GameLevelDetail(Resource):
    def get(self, level_id):
        level = LEVELS.get(level_id)
        if not level:
            return {'message': '关卡未找到'}, 404
        return jsonify({
            'id': level['id'],
            'title': level['title'],
            'description': level['description'],
            'questions': level['questions']
        })


@api.route('/levels/<int:level_id>/start')
class StartLevel(Resource):
    def post(self, level_id):
        return {'message': '开始关卡成功'}, 200


@api.route('/levels/<int:level_id>/submit')
class SubmitLevel(Resource):
    @token_required
    def post(self, level_id):
        payload = request.json or {}
        answers = payload.get('answers', [])
        level = LEVELS.get(level_id)
        if not level:
            return {'message': '关卡未找到'}, 404

        total_points = 0
        earned_points = 0
        question_map = {q['id']: q for q in level['questions']}
        for q in level['questions']:
            total_points += q.get('points', 0)

        for a in answers:
            qid = a.get('question_id')
            ans = a.get('answer')
            q = question_map.get(qid)
            if not q:
                continue
            if str(ans) == str(q.get('correct_answer')):
                earned_points += q.get('points', 0)

        pass_rate = (earned_points / total_points) if total_points > 0 else 0
        passed = pass_rate >= 0.6

        user_id = getattr(request, 'user_id', None)
        if passed and user_id:
            user_service.add_user_coins(user_id, level.get('reward_coins', 0))

        return jsonify({'total_points': total_points, 'earned_points': earned_points, 'pass_rate': round(pass_rate*100,2), 'passed': passed})


@api.route('/levels/<int:level_id>/complete')
class CompleteLevel(Resource):
    @token_required
    def post(self, level_id):
        user_id = getattr(request, 'user_id', None)
        if not user_id:
            return {'message': '未认证的用户'}, 401

        level = LEVELS.get(level_id)
        if not level:
            return {'message': '关卡未找到'}, 404

        reward = level.get('reward_coins', 0)
        coins, err = user_service.add_user_coins(user_id, reward)

        next_level_id = level_id + 1
        next_unlocked = False
        if next_level_id in LEVELS:
            unlocked, uerr = user_service.add_unlocked_level(user_id, next_level_id)
            if unlocked:
                next_unlocked = True

        return jsonify({
            'message': '关卡完成',
            'next_level_unlocked': next_unlocked,
            'reward_coins': reward,
            'badge_earned': True,
            'user_coins': coins
        })


@api.route('/levels/<int:level_id>/media_progress')
class MediaProgress(Resource):
    @token_required
    def post(self, level_id):
        payload = request.json or {}
        qid = payload.get('question_id')
        percent = payload.get('percent')
        watched_seconds = payload.get('watched_seconds')
        total_seconds = payload.get('total_seconds')

        if not qid:
            return {'message': '缺少 question_id'}, 400

        user_id = getattr(request, 'user_id', None)
        if not user_id:
            return {'message': '未认证的用户'}, 401

        record, err = user_service.record_media_progress(user_id, qid, percent=percent, watched_seconds=watched_seconds, total_seconds=total_seconds, timestamp=datetime.utcnow().isoformat())
        if err:
            return {'message': err}, 500
        return jsonify({'message': '已记录播放进度', 'record': record})


@api.route('/shop/avatars')
class ShopAvatarsV2(Resource):
    def get(self):
        avatars = [
            {'id': 1, 'name': '小猴子', 'image_url': 'monkey1.png', 'price': 50, 'rarity': 'common'},
            {'id': 2, 'name': '探险家帽', 'image_url': 'hat_explorer.png', 'price': 120, 'rarity': 'rare'},
            {'id': 3, 'name': '学者眼镜', 'image_url': 'glasses.png', 'price': 80, 'rarity': 'uncommon'}
        ]
        return jsonify(avatars)


@api.route('/shop/avatars/<int:avatar_id>/purchase')
class ShopPurchaseV2(Resource):
    @token_required
    def post(self, avatar_id):
        user_id = getattr(request, 'user_id', None)
        if not user_id:
            return {'message': '未认证的用户'}, 401

        avatars = {
            1: {'id': 1, 'name': '小猴子', 'image_url': 'monkey1.png', 'price': 50, 'rarity': 'common'},
            2: {'id': 2, 'name': '探险家帽', 'image_url': 'hat_explorer.png', 'price': 120, 'rarity': 'rare'},
            3: {'id': 3, 'name': '学者眼镜', 'image_url': 'glasses.png', 'price': 80, 'rarity': 'uncommon'}
        }
        avatar = avatars.get(avatar_id)
        if not avatar:
            return {'message': '头像不存在'}, 404

        remaining, err = user_service.add_user_coins(user_id, -int(avatar['price']))
        if err:
            return {'message': err}, 400

        purchased, perr = user_service.add_purchased_avatar(user_id, avatar_id)
        if perr:
            user_service.add_user_coins(user_id, int(avatar['price']))
            return {'message': '购买失败，未记录购买历史'}, 500

        return jsonify({'message': '购买成功', 'avatar': avatar['image_url'], 'remaining_coins': remaining, 'purchased_avatars': purchased})




@api.route('/levels/<int:level_id>')
class GameLevelDetail(Resource):
    def get(self, level_id):
        """获取关卡详情与题目"""
        level = LEVELS.get(level_id)
        if not level:
            return {'message': '关卡未找到'}, 404
        return jsonify({
            'id': level['id'],
            'title': level['title'],
            'description': level['description'],
            'questions': level['questions']
        })


@api.route('/levels/<int:level_id>/start')
class StartLevel(Resource):
    def post(self, level_id):
        """开始关卡 - 可用于记录开始时间或创建会话"""
        # 简化：立即返回成功
        return {'message': '开始关卡成功'}, 200


@api.route('/levels/<int:level_id>/submit')
class SubmitLevel(Resource):
    def post(self, level_id):
        """提交答案并判分。
        请求体示例: { 'answers': [{ 'question_id': '1-1', 'answer': 'Hominidae' }, ...] }
        返回: 得分, 是否通过
        """
        payload = request.json or {}
        answers = payload.get('answers', [])
        level = LEVELS.get(level_id)
        if not level:
            return {'message': '关卡未找到'}, 404

        # 评分逻辑
        total_points = 0
        earned_points = 0
        question_map = {q['id']: q for q in level['questions']}
        for q in level['questions']:
            total_points += q.get('points', 0)

        for a in answers:
            qid = a.get('question_id')
            ans = a.get('answer')
            q = question_map.get(qid)
            if not q:
                continue
            if str(ans) == str(q.get('correct_answer')):
                earned_points += q.get('points', 0)

        pass_rate = (earned_points / total_points) if total_points > 0 else 0
        passed = pass_rate >= 0.6

        # 如果通过，给用户加分与解锁下一关（简化逻辑：假设user demo/admin）
        user = user_service.get_user_by_username('demo') or user_service.get_user_by_username('admin')
        if passed and user:
            # 增加香蕉币
            user_service.add_user_coins(user.id, level.get('reward_coins', 0))

        return jsonify({'total_points': total_points, 'earned_points': earned_points, 'pass_rate': round(pass_rate*100,2), 'passed': passed})


@api.route('/levels/<int:level_id>/complete')
class CompleteLevel(Resource):
    def post(self, level_id):
        """标记关卡完成并解锁下一关（简化示例）"""
        # 返回演示数据
        return jsonify({'message': '关卡完成', 'next_level_unlocked': True, 'reward_coins': LEVELS.get(level_id, {}).get('reward_coins', 0), 'badge_earned': True})
from flask import jsonify, request
from flask_restx import Namespace, Resource
from ..services.user_service import user_service
from ..services.jwt_service import token_required
from datetime import datetime

api = Namespace('game', description='游戏相关操作')

# 示例关卡和题目数据（可替换为数据库）
LEVELS = {
    1: {
        'id': 1,
        'title': '看图认种',
        'description': '通过图片识别常见灵长类物种的外形与学名',
        'mechanics': ['choice','true_false','fill_blank'],
        'reward_coins': 20,
        'questions': [
            {'id': '1-1', 'type': 'choice', 'question_text': '下列哪一个是黑猩猩的学名？', 'options': ['Pan troglodytes','Gorilla gorilla','Pongo pygmaeus'], 'correct_answer': 'Pan troglodytes', 'points': 10, 'explanation': '黑猩猩的学名为 Pan troglodytes。', 'media': {'image': '/media/species/chimp.png'}},
            {'id': '1-2', 'type': 'true_false', 'question_text': '这张图片显示的是长臂猿。', 'correct_answer': 'false', 'points': 10, 'explanation': '图片为猕猴类，不是长臂猿。', 'media': {'image': '/media/species/sample2.png'}},
            {'id': '1-3', 'type': 'fill_blank', 'question_text': '黑猩猩属于 ______ 科（填写学名所属科名）。', 'correct_answer': 'Hominidae', 'points': 10, 'explanation': '黑猩猩属于人科（Hominidae）。'}
        ]
    },
    2: {
        'id': 2,
        'title': '栖息地拼图',
        'description': '把生态要素拖放到合适栖息地，理解物种生态位',
        'mechanics': ['drag','matching','multiple_choice'],
        'reward_coins': 30,
        'questions': [
            {'id': '2-1', 'type': 'matching', 'question_text': '将动物与其典型栖息地配对', 'pairs': [{'left':'猕猴','right':'森林'},{'left':'长臂猿','right':'热带雨林'},{'left':'狒狒','right':'草原'}], 'points': 15, 'explanation': '配对题强调物种与其栖息地的匹配。'},
            {'id': '2-2', 'type': 'drag', 'question_text': '把以下资源拖到热带雨林中（拖放水果、树冠、溪流）', 'options': ['水果','沙漠','溪流','树冠'], 'correct_answer': "['水果','溪流','树冠']", 'points': 15, 'explanation': '热带雨林通常有树冠层、丰富水果和水源。'}
        ]
    },
    3: {
        'id': 3,
        'title': '行为侦探',
        'description': '通过短视频或图片序列推断行为目的',
        'mechanics': ['video','choice','short_answer'],
        'reward_coins': 40,
        'questions': [
            {'id': '3-1', 'type': 'video', 'question_text': '观看视频并选择该行为最可能的目的', 'options': ['觅食','社交','求偶'], 'correct_answer': '觅食', 'points': 20, 'explanation': '视频显示个体在尝试获取食物。', 'media': {'video': '/media/videos/foraging1.mp4'}},
            {'id': '3-2', 'type': 'choice', 'question_text': '若看到多个个体互相梳理毛发，这通常表示？', 'options': ['攻击','社交联系','觅食'], 'correct_answer': '社交联系', 'points': 20, 'explanation': '梳理毛发通常是建立/维护社交关系的行为。'}
        ]
    },
    4: {
        'id': 4,
        'title': '演化之旅',
        'description': '理解灵长类主要演化里程碑与谱系关系',
        'mechanics': ['ordering','matching','choice'],
        'reward_coins': 50,
        'questions': [
            {'id': '4-1', 'type': 'ordering', 'question_text': '将以下事件按时间先后排序：A. 猿类与猴类分化；B. 直立行走出现；C. 首次使用工具', 'items': ['A','B','C'], 'correct_answer': "['A','B','C']", 'points': 25, 'explanation': '示例顺序强调演化事件时间线。'},
            {'id': '4-2', 'type': 'choice', 'question_text': '下列哪一特征对灵长类的手眼协调尤为重要？', 'options': ['抓握手','大脑体积小','嗅觉极强'], 'correct_answer': '抓握手', 'points': 25, 'explanation': '抓握手和视觉配合支持精细操作与树栖生活。'}
        ]
    },
    5: {
        'id': 5,
        'title': '生态守护挑战',
        'description': '模拟保护项目，综合决策与权衡',
        'mechanics': ['simulation','multiple_choice','short_answer'],
        'reward_coins': 80,
        'questions': [
            {'id': '5-1', 'type': 'multiple_choice', 'question_text': '你有有限预算，优先用于哪项以最大化种群恢复？', 'options': ['反偷猎','栖息地恢复','公众教育'], 'correct_answer': ['栖息地恢复'], 'points': 40, 'explanation': '长期来看栖息地恢复对种群恢复影响最大。'},
            {'id': '5-2', 'type': 'short_answer', 'question_text': '简述一个可行的社区参与保护方案（40字以内）', 'points': 40, 'explanation': '开放题以评估综合理解与可行性。'}
        ]
    }
}


@api.route('/levels')
class GameLevels(Resource):
    def get(self):
        """获取游戏关卡列表（根据用户解锁状态返回）"""
        return jsonify([
            {
                'id': v['id'],
                'title': v['title'],
                'description': v['description'],
                'reward_coins': v.get('reward_coins', 0),
                'mechanics': v.get('mechanics', []),
                'unlocked': True if v['id'] in [1,2] else False,
                'completed': False
            }
            for k,v in LEVELS.items()
        ])


@api.route('/levels/<int:level_id>')
class GameLevelDetail(Resource):
    def get(self, level_id):
        """获取关卡详情与题目"""
        level = LEVELS.get(level_id)
        if not level:
            return {'message': '关卡未找到'}, 404
        return jsonify({
            'id': level['id'],
            'title': level['title'],
            'description': level['description'],
            'questions': level['questions']
        })


@api.route('/levels/<int:level_id>/start')
class StartLevel(Resource):
    def post(self, level_id):
        """开始关卡 - 可用于记录开始时间或创建会话"""
        return {'message': '开始关卡成功'}, 200


@api.route('/levels/<int:level_id>/submit')
class SubmitLevel(Resource):
    @token_required
    def post(self, level_id):
        """提交答案并判分。"""
        payload = request.json or {}
        answers = payload.get('answers', [])
        level = LEVELS.get(level_id)
        if not level:
            return {'message': '关卡未找到'}, 404

        total_points = 0
        earned_points = 0
        question_map = {q['id']: q for q in level['questions']}
        for q in level['questions']:
            total_points += q.get('points', 0)

        for a in answers:
            qid = a.get('question_id')
            ans = a.get('answer')
            q = question_map.get(qid)
            if not q:
                continue
            # 如果题目为视频/音频类型，验证用户已上报足够的播放进度证据
            if q.get('type') in ['video', 'audio']:
                user_id = getattr(request, 'user_id', None)
                if not user_id:
                    # 未认证用户无法提交视频/音频题
                    continue
                progress = user_service.get_media_progress(user_id, qid)
                valid_watch = False
                if progress:
                    try:
                        pct = float(progress.get('percent')) if progress.get('percent') is not None else None
                    except Exception:
                        pct = None
                    try:
                        watched = float(progress.get('watched_seconds')) if progress.get('watched_seconds') is not None else None
                        total = float(progress.get('total_seconds')) if progress.get('total_seconds') is not None else None
                    except Exception:
                        watched = total = None

                    # 验证规则：优先使用 percent >=98；其次使用 watched/total >=0.98
                    if pct is not None and pct >= 98.0:
                        valid_watch = True
                    elif watched is not None and total and total > 0 and (watched / total) >= 0.98:
                        valid_watch = True

                if not valid_watch:
                    # 不满足观看证据，视为未作答或视为错误，不计分
                    continue
            if str(ans) == str(q.get('correct_answer')):
                earned_points += q.get('points', 0)

        pass_rate = (earned_points / total_points) if total_points > 0 else 0
        passed = pass_rate >= 0.6

        # 如果通过，给当前认证用户加分
        user_id = getattr(request, 'user_id', None)
        if passed and user_id:
            user_service.add_user_coins(user_id, level.get('reward_coins', 0))

        return jsonify({'total_points': total_points, 'earned_points': earned_points, 'pass_rate': round(pass_rate*100,2), 'passed': passed})


@api.route('/levels/<int:level_id>/complete')
class CompleteLevel(Resource):
    @token_required
    def post(self, level_id):
        """标记关卡完成：为当前认证用户发放奖励并解锁下一关。"""
        user_id = getattr(request, 'user_id', None)
        if not user_id:
            return {'message': '未认证的用户'}, 401

        level = LEVELS.get(level_id)
        if not level:
            return {'message': '关卡未找到'}, 404

        reward = level.get('reward_coins', 0)

        # 发放奖励香蕉币
        coins, err = user_service.add_user_coins(user_id, reward)

        # 解锁下一关（若存在）
        next_level_id = level_id + 1
        next_unlocked = False
        if next_level_id in LEVELS:
            unlocked, uerr = user_service.add_unlocked_level(user_id, next_level_id)
            if unlocked:
                next_unlocked = True

        # 标记/记录成就（示例：授予 badge）
        # 目前仅返回示例结果；可扩展为真正记录到 user.achievements

        return jsonify({
            'message': '关卡完成',
            'next_level_unlocked': next_unlocked,
            'reward_coins': reward,
            'badge_earned': True,
            'user_coins': coins
        })


@api.route('/levels/<int:level_id>/media_progress')
class MediaProgress(Resource):
    @token_required
    def post(self, level_id):
        """上报视频/音频播放进度证据。
        请求体示例: { 'question_id': '3-1', 'percent': 98.5, 'watched_seconds': 59.0, 'total_seconds': 60.0 }
        """
        payload = request.json or {}
        qid = payload.get('question_id')
        percent = payload.get('percent')
        watched_seconds = payload.get('watched_seconds')
        total_seconds = payload.get('total_seconds')

        if not qid:
            return {'message': '缺少 question_id'}, 400

        # 使用 token 中的用户 id
        user_id = getattr(request, 'user_id', None)
        if not user_id:
            return {'message': '未认证的用户'}, 401

        # 记录播放进度
        record, err = user_service.record_media_progress(user_id, qid, percent=percent, watched_seconds=watched_seconds, total_seconds=total_seconds, timestamp=datetime.utcnow().isoformat())
        if err:
            return {'message': err}, 500
        return jsonify({'message': '已记录播放进度', 'record': record})


@api.route('/shop/avatars')
class ShopAvatarsV2(Resource):
    def get(self):
        """返回可购买的头像列表（示例数据）。"""
        avatars = [
            {'id': 1, 'name': '小猴子', 'image_url': 'monkey1.png', 'price': 50, 'rarity': 'common'},
            {'id': 2, 'name': '探险家帽', 'image_url': 'hat_explorer.png', 'price': 120, 'rarity': 'rare'},
            {'id': 3, 'name': '学者眼镜', 'image_url': 'glasses.png', 'price': 80, 'rarity': 'uncommon'}
        ]
        return jsonify(avatars)


@api.route('/shop/avatars/<int:avatar_id>/purchase')
class ShopPurchaseV2(Resource):
    @token_required
    def post(self, avatar_id):
        user_id = getattr(request, 'user_id', None)
        if not user_id:
            return {'message': '未认证的用户'}, 401

        avatars = {
            1: {'id': 1, 'name': '小猴子', 'image_url': 'monkey1.png', 'price': 50, 'rarity': 'common'},
            2: {'id': 2, 'name': '探险家帽', 'image_url': 'hat_explorer.png', 'price': 120, 'rarity': 'rare'},
            3: {'id': 3, 'name': '学者眼镜', 'image_url': 'glasses.png', 'price': 80, 'rarity': 'uncommon'}
        }
        avatar = avatars.get(avatar_id)
        if not avatar:
            return {'message': '头像不存在'}, 404

        remaining, err = user_service.add_user_coins(user_id, -int(avatar['price']))
        if err:
            return {'message': err}, 400

        purchased, perr = user_service.add_purchased_avatar(user_id, avatar_id)
        if perr:
            user_service.add_user_coins(user_id, int(avatar['price']))
            return {'message': '购买失败，未记录购买历史'}, 500

        return jsonify({'message': '购买成功', 'avatar': avatar['image_url'], 'remaining_coins': remaining, 'purchased_avatars': purchased})


    pass


    # 模块末尾最终覆盖逻辑：确保 `backend/levels` 的 JSON 覆盖一切，其次补全数据库中的关卡
    try:
        final_file_levels = load_levels_from_files()
        if final_file_levels:
            for k, v in final_file_levels.items():
                LEVELS[k] = v

        # 补充数据库中未被文件覆盖的关卡
        db_levels_fill = load_levels_from_db()
        if db_levels_fill:
            for k, v in db_levels_fill.items():
                if k not in LEVELS:
                    LEVELS[k] = v
    except Exception:
        pass
