import pymysql

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '',
    'database': 'hjcdatabase',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.Cursor
}


def get_db():
    """获取数据库连接"""
    return pymysql.connect(**DB_CONFIG)