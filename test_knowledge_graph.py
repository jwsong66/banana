#!/usr/bin/env python3
"""
知识图谱系统完整性测试脚本
"""

import urllib.request
import json
import time
import sys

def test_api():
    """测试后端API"""
    try:
        response = urllib.request.urlopen('http://localhost:5000/api/graph', timeout=5)
        data = json.loads(response.read().decode())
        
        nodes = data.get('nodes', [])
        edges = data.get('edges', [])
        
        print(f"[API Test]")
        print(f"  Nodes: {len(nodes)}")
        print(f"  Edges: {len(edges)}")
        
        if len(nodes) != 24 or len(edges) != 48:
            print(f"  WARNING: Expected 24 nodes and 48 edges, got {len(nodes)} and {len(edges)}")
            return False
        
        # Check edge structure
        if edges:
            edge = edges[0]
            required_keys = {'id', 'label', 'source', 'target'}
            edge_keys = set(edge.keys())
            if not required_keys.issubset(edge_keys):
                print(f"  ERROR: Edge missing keys. Expected {required_keys}, got {edge_keys}")
                return False
        
        print("  Status: OK")
        return True
    except Exception as e:
        print(f"[API Test] ERROR: {e}")
        return False

def test_frontend():
    """测试前端服务"""
    try:
        response = urllib.request.urlopen('http://localhost:3001', timeout=5)
        print(f"[Frontend Test]")
        print(f"  Status Code: {response.getcode()}")
        print(f"  Status: OK")
        return True
    except Exception as e:
        print(f"[Frontend Test] ERROR: {e}")
        return False

def main():
    print("=" * 50)
    print("Knowledge Graph System Test")
    print("=" * 50)
    print()
    
    api_ok = test_api()
    print()
    frontend_ok = test_frontend()
    print()
    
    print("=" * 50)
    if api_ok and frontend_ok:
        print("All tests passed! The system is ready to use.")
        print()
        print("Next steps:")
        print("1. Open http://localhost:3001 in browser")
        print("2. Login with demo/demo123 or admin/admin123")
        print("3. Navigate to 星球地图 (Star Map)")
        print("4. Click 知识图谱 (Knowledge Graph) tab")
        print("5. You should see an animated knowledge graph")
        return 0
    else:
        print("Some tests failed. Please check the errors above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
