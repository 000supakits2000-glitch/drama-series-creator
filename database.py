import os
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
DB_URL = os.getenv("DATABASE_URL")
db_pool = None

def init_pool():
    """สร้าง Connection Pool ใหม่"""
    global db_pool
    try:
        db_pool = psycopg2.pool.ThreadedConnectionPool(1, 20, DB_URL)
    except Exception as e:
        print(f"Error initializing connection pool: {e}")
        db_pool = None

# สร้างครั้งแรกตอนเปิดแอป
init_pool()

def get_db_connection():
    """ดึง Connection จาก Pool พร้อมต่อใหม่อัตโนมัติหากหลุด"""
    global db_pool
    try:
        if db_pool is None:
            init_pool()
        if db_pool:
            conn = db_pool.getconn()
            if conn.closed != 0:
                db_pool.putconn(conn, close=True)
                conn = db_pool.getconn()
            return conn
        return None
    except Exception as e:
        print(f"Database Connection Error: {e}")
        init_pool()
        return None

def release_db_connection(conn):
    """คืน Connection กลับสู่ Pool"""
    try:
        if db_pool and conn:
            db_pool.putconn(conn, close=(conn.closed != 0))
    except Exception as e:
        print(f"Error releasing connection: {e}")
