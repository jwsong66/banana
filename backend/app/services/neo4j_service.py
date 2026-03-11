from neo4j import GraphDatabase
from flask import current_app
import logging

logger = logging.getLogger(__name__)

class Neo4jService:
    """Neo4j数据库服务"""
    
    def __init__(self, app=None):
        self.driver = None
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        """初始化数据库连接"""
        try:
            uri = app.config['NEO4J_URI']
            username = app.config['NEO4J_USERNAME']
            password = app.config['NEO4J_PASSWORD']
            
            self.driver = GraphDatabase.driver(uri, auth=(username, password))
            
            # 测试连接
            with self.driver.session() as session:
                session.run("RETURN 1")
                logger.info("✅ Neo4j连接成功")
                
        except Exception as e:
            logger.error(f"❌ Neo4j连接失败: {e}")
            raise
    
    def close(self):
        """关闭数据库连接"""
        if self.driver:
            self.driver.close()
    
    def execute_query(self, query, parameters=None):
        """执行Cypher查询"""
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return list(result)
    
    def get_session(self):
        """获取数据库会话"""
        return self.driver.session()

# 创建全局实例
neo4j_service = Neo4jService()