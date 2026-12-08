import psycopg2
from psycopg2.extras import RealDictCursor
import hashlib

DB_CONFIG = {
    "dbname": "db_cursach",
    "user": "postgres",
    "password": "5020272",
    "host": "localhost",
    "port": "5432"
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def md5_hash(password: str) -> str:
    return hashlib.md5(password.encode("utf-8")).hexdigest()

def authenticate_user(login: str, password: str):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute('SELECT id, "Логин", "Пароль_хэш" FROM "Пользователи" WHERE "Логин" = %s', (login,))
        user = cur.fetchone()
        if not user:
            return None
        if user["Пароль_хэш"] == md5_hash(password) or user["Пароль_хэш"] == password:
            return {"id": user["id"], "login": user["Логин"]}
        return None
    finally:
        cur.close()
        conn.close()

def get_user_menu(user_id: int):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        query = """
            SELECT m.id, m.parent_id, m."Название" AS name, m.dll, m."Функция" AS func, m."Порядок" AS order_num,
                   p.r, p.w, p.e, p.d
            FROM "Меню" m
            JOIN "Права_Пользователей" p ON m.id = p."id_Меню"
            WHERE p."id_Пользователь" = %s AND p.r = TRUE
            ORDER BY m."Порядок" NULLS LAST, m.id
        """
        cur.execute(query, (user_id,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def execute_select(sql: str, params: tuple = ()):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def execute_dml(sql: str, params: tuple = ()):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(sql, params)
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"DML error: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def change_password(user_id: int, new_password: str) -> bool:
    return execute_dml('UPDATE "Пользователи" SET "Пароль_хэш" = %s WHERE id = %s', (md5_hash(new_password), user_id))