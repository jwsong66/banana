from flask import Flask
import sys

app = Flask(__name__)

# 添加一个非常简单的路由
@app.route('/')
def hello():
    return "✅ 最简单的路由 - 如果能看见这个，说明Flask在运行"

@app.route('/test')
def test():
    return "✅ 测试路由 - 工作正常"

if __name__ == '__main__':
    print("诊断模式启动...")
    print("当前Python路径:", sys.path)
    print("Flask版本:", Flask.__version__ if hasattr(Flask, '__version__') else '未知')
    
    # 显示所有已注册的路由
    print("\n已注册的路由:")
    for rule in app.url_map.iter_rules():
        print(f"  {rule.rule} -> {rule.endpoint}")
    
    print("\n启动服务器...")
    app.run(port=5000, debug=True)