import requests
import json

BASE_URL = "http://localhost:5000/api"


def test_complete_level():
    print('\n🧪 测试 complete 接口（认证、解锁与发放奖励）')
    print('=' * 50)

    login_data = {'username': 'demo', 'password': 'demo123'}
    r = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print('登录响应:', r.status_code)
    if r.status_code != 200:
        print('登录失败，测试终止', r.text)
        return
    token = r.json().get('token')
    headers = {'Authorization': f'Bearer {token}'}

    # 查询用户信息（完成前）
    profile = requests.get(f"{BASE_URL}/users/profile", headers=headers).json().get('user')
    print('完成前 unlocked_levels:', profile.get('unlocked_levels'))
    print('完成前 banana_coins:', profile.get('banana_coins'))

    # 调用 complete
    resp = requests.post(f"{BASE_URL}/game/levels/1/complete", headers=headers)
    print('complete 响应:', resp.status_code, resp.text)

    # 查询用户信息（完成后）
    profile2 = requests.get(f"{BASE_URL}/users/profile", headers=headers).json().get('user')
    print('完成后 unlocked_levels:', profile2.get('unlocked_levels'))
    print('完成后 banana_coins:', profile2.get('banana_coins'))

    if profile2.get('banana_coins', 0) > profile.get('banana_coins', 0) and (2 in profile2.get('unlocked_levels', [])):
        print('✅ complete 接口工作正常')
    else:
        print('❌ complete 接口可能未正确持久化数据')


if __name__ == '__main__':
    test_complete_level()
