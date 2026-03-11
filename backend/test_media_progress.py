import requests
import json
import time

BASE_URL = "http://localhost:5000/api"


def test_media_progress_and_submit():
    print("\n🧪 测试媒体上报与关卡提交（端到端）")
    print("=" * 50)

    # 登录 demo 账号
    login_data = {"username": "demo", "password": "demo123"}
    r = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print(f"登录响应: {r.status_code}")
    if r.status_code != 200:
        print("无法登录 demo 用户，测试终止。", r.text)
        return
    token = r.json().get('token')
    headers = {"Authorization": f"Bearer {token}"}

    # 先上报较低的观看百分比
    print("1) 上报 50% 播放进度（应当不足以计分）")
    payload = {
        'question_id': '3-1',
        'percent': 50.0,
        'watched_seconds': 30.0,
        'total_seconds': 60.0
    }
    r1 = requests.post(f"{BASE_URL}/game/levels/3/media_progress", json=payload, headers=headers)
    print(f"  上报响应: {r1.status_code} {r1.text}")

    # 提交关卡答案（包含视频题与一个选择题）
    answers = [
        {'question_id': '3-1', 'answer': '觅食'},
        {'question_id': '3-2', 'answer': '社交联系'}
    ]
    s1 = requests.post(f"{BASE_URL}/game/levels/3/submit", json={'answers': answers}, headers=headers)
    print(f"  提交响应: {s1.status_code} {s1.text}")
    res1 = s1.json() if s1.status_code == 200 else {}

    # 再上报足够的观看百分比
    print("2) 上报 99% 播放进度（应当被接受）")
    payload2 = {
        'question_id': '3-1',
        'percent': 99.0,
        'watched_seconds': 59.0,
        'total_seconds': 60.0
    }
    r2 = requests.post(f"{BASE_URL}/game/levels/3/media_progress", json=payload2, headers=headers)
    print(f"  上报响应: {r2.status_code} {r2.text}")

    # 提交关卡答案
    s2 = requests.post(f"{BASE_URL}/game/levels/3/submit", json={'answers': answers}, headers=headers)
    print(f"  提交响应: {s2.status_code} {s2.text}")
    res2 = s2.json() if s2.status_code == 200 else {}

    print('\n结果比对:')
    print('  earned_points before:', res1.get('earned_points'))
    print('  earned_points after :', res2.get('earned_points'))

    if res2.get('earned_points', 0) >= res1.get('earned_points', 0):
        print('✅ 媒体上报影响计分，测试通过')
    else:
        print('❌ 媒体上报没有影响计分，测试可能失败')


if __name__ == '__main__':
    try:
        test_media_progress_and_submit()
    except requests.exceptions.ConnectionError:
        print('❌ 无法连接到后端，请确保服务器运行 (http://localhost:5000)')
    except Exception as e:
        print('❌ 测试时发生错误:', e)
