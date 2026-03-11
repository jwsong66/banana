"""测试所有路由"""
import requests

base_url = "http://localhost:5000"

routes = [
    "/",
    "/home",
    "/api/health",
    "/api/graph",
    "/api/species",
    "/api/test",
]

print("=" * 60)
print("🔍 测试所有路由")
print("=" * 60)

for route in routes:
    url = base_url + route
    try:
        response = requests.get(url, timeout=2)
        status = "✅" if response.status_code == 200 else "❌"
        print(f"{status} {route} - {response.status_code}")
        if response.status_code != 200:
            print(f"   错误: {response.text[:100]}")
    except Exception as e:
        print(f"❌ {route} - 连接失败: {e}")

print("=" * 60)
