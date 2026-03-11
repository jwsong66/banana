import requests
import json
import time

BASE_URL = "http://localhost:5000/api"


def simulate_frontend_flow(level_id=3):
    print('\n🤖 模拟前端完整流程（登录 → 开始关卡 → 上报媒体进度 → 逐题提交 → 整关提交 → complete）')
    print('=' * 60)

    # 1. 登录
    login_data = {'username': 'demo', 'password': 'demo123'}
    r = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    if r.status_code != 200:
        print('登录失败', r.status_code, r.text)
        return
    token = r.json().get('token')
    headers = {'Authorization': f'Bearer {token}'}
    user = r.json().get('user')
    print('已登录用户:', user.get('username'), 'id=', user.get('id'))

    # 2. 获取关卡列表与关卡详情
    levels = requests.get(f"{BASE_URL}/game/levels", headers=headers).json()
    print('可用关卡数量:', len(levels))
    detail = requests.get(f"{BASE_URL}/game/levels/{level_id}", headers=headers)
    if detail.status_code != 200:
        print('获取关卡详情失败', detail.status_code, detail.text)
        return
    level = detail.json()
    print('开始关卡:', level.get('title'))

    # 3. 模拟 start
    s = requests.post(f"{BASE_URL}/game/levels/{level_id}/start", headers=headers)
    print('start 响应:', s.status_code)

    # 4. 遍历题目，针对 media 题先上报进度（多次模拟 timeupdate），其他题模拟提交
    collected_answers = []
    for q in level.get('questions', []):
        qid = q.get('id')
        qtype = q.get('type')
        print('\n处理题目', qid, '类型', qtype)
        if qtype in ['video', 'audio']:
            # 模拟多次 timeupdate（先不满足，再满足）
            p1 = {'question_id': qid, 'percent': 50.0, 'watched_seconds': 30.0, 'total_seconds': 60.0}
            r1 = requests.post(f"{BASE_URL}/game/levels/{level_id}/media_progress", json=p1, headers=headers)
            print('  上报 50% ->', r1.status_code)
            time.sleep(0.5)
            p2 = {'question_id': qid, 'percent': 99.0, 'watched_seconds': 59.0, 'total_seconds': 60.0}
            r2 = requests.post(f"{BASE_URL}/game/levels/{level_id}/media_progress", json=p2, headers=headers)
            print('  上报 99% ->', r2.status_code)
            # 前端会把 answer 设为 'watched'
            collected_answers.append({'question_id': qid, 'answer': 'watched'})
        else:
            # 模拟提交正确答案（如果 backend 提供 correct_answer 字段）
            ans = q.get('correct_answer')
            if ans is None:
                # 如果没有正确答案信息，尝试取首个 option 或示例值
                if q.get('options'):
                    ans = q.get('options')[0]
                else:
                    ans = ''
            collected_answers.append({'question_id': qid, 'answer': ans})
            # 也模拟逐题 /questions/:id/answer 调用（兼容旧前端）
            try:
                rqa = requests.post(f"{BASE_URL}/questions/{qid}/answer", json={'answer': ans}, headers=headers)
                print('  单题提交 ->', rqa.status_code)
            except Exception as e:
                print('  单题提交失败', e)

    # 5. 整关提交
    print('\n整关提交答案...')
    submit = requests.post(f"{BASE_URL}/game/levels/{level_id}/submit", json={'answers': collected_answers}, headers=headers)
    print(' submit ->', submit.status_code, submit.text)

    # 6. complete
    print('\n调用 complete 接口领取奖励并解锁下一关...')
    comp = requests.post(f"{BASE_URL}/game/levels/{level_id}/complete", headers=headers)
    print(' complete ->', comp.status_code, comp.text)

    # 7. 获取用户信息确认
    profile = requests.get(f"{BASE_URL}/users/profile", headers=headers).json().get('user')
    print('\n最终用户信息：')
    print(' banana_coins:', profile.get('banana_coins'))
    print(' unlocked_levels:', profile.get('unlocked_levels'))


if __name__ == '__main__':
    simulate_frontend_flow(3)
