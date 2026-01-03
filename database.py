from os import getenv
import psycopg2
from dotenv import load_dotenv
from psycopg2.extensions import connection
from datetime import date

load_dotenv()

sql_monthly_goals_table = """
CREATE TABLE IF NOT EXISTS monthly_goals (
    id SERIAL PRIMARY KEY,
    year_month DATE NOT NULL,
    goal_text TEXT
);
"""

sql_daily_tasks_table = """
CREATE TABLE IF NOT EXISTS daily_tasks (
    id SERIAL PRIMARY KEY,
    monthly_goal_id INTEGER NOT NULL,
    day INTEGER NOT NULL,
    task_text TEXT,
    is_completed BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (monthly_goal_id) REFERENCES monthly_goals(id)
);
"""

def get_connection() -> connection:
    db_url = getenv("DATABASE_URL")
    return psycopg2.connect(db_url)

def create_tables():
    with get_connection() as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(sql_monthly_goals_table)
            cur.execute(sql_daily_tasks_table)
            print("✅ テーブル作成完了")


def add_monthly_goal(year_month: date, monthly_goal: str) -> str:
    """
    add_monthly_goal の Docstring

    :param year_manth: 年月（例：'2025-01-01'）
    :type year_manth: date
    :param monthly_goal: 月の目標
    :type monthly_goal: str
    :return: 実行したSQL文（ログ用）
    """
    sql = """
    INSERT INTO monthly_goals (year_month, goal_text)
    VALUES (%s, %s)
    RETURNING id;
    """
    with get_connection() as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(sql, (year_month, monthly_goal))
            
            # 挿入されたレコードのIDを取得
            new_id = cur.fetchone()[0]
            
            # ログ用にSQL文を返す（実際の値を埋め込んだもの）
            executed_sql = f"INSERT INTO monthly_goals (year_month, goal_text) VALUES ('{year_month}', '{monthly_goal}') RETURNING id={new_id};"
            
            print(f"✅ 月の目標を追加しました（ID: {new_id}）")
            return executed_sql
        
def add_daily_task(
        monthly_goal_id: int,
        day: int,
        task_text: str,
        is_completed: bool
        ) -> str:
    """
    add_daily_task の Docstring
    
    :param monthly_goal_id: 親テーブルのID
    :type monthly_goal_id: int
    :param day: 1-31日
    :type day: int
    :param task_text: その日のタスク
    :type task_text: str
    :param is_completed: 達成の有無
    :type is_completed: bool
    """
    sql = """
    INSERT INTO daily_tasks (monthly_goal_id, day, task_text, is_completed)
    VALUES (%s, %s, %s, %s)
    RETURNING id;
    """
    with get_connection() as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(sql, (monthly_goal_id, day, task_text, is_completed))
            
            # 挿入されたレコードのIDを取得
            new_id = cur.fetchone()[0]
            
            # ログ用にSQL文を返す（実際の値を埋め込んだもの）
            executed_sql = f"INSERT INTO daily_tasks (monthly_goal_id, date, task_text, is_completed) VALUES ('{monthly_goal_id}', '{day}', '{task_text}', '{is_completed}') RETURNING id={new_id};"
            
            print(f"✅ タスクを追加しました（ID: {new_id}）")
            return executed_sql
        
def toggle_task_completion(task_id) -> bool:
    """
    toggle_task_completion の Docstring
    
    :param task_id: 当日のID
    :return: タスクの達成状況の切り替え
    :rtype: bool
    """
    sql = """
    UPDATE daily_tasks
    SET is_completed = NOT is_completed
    WHERE id = %s
    RETURNING is_completed;
    """
    with get_connection() as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(sql, (task_id,))
            
            # 更新後の状態を取得
            new_status = cur.fetchone()[0]
            
            status_text = "達成済み" if new_status else "未達成"
            print(f"✅ タスク（ID: {task_id}）を{status_text}に更新しました")
            
            return new_status

def get_monthly_goal(year_month: date) -> dict:
    """
    get_monthly_goal の Docstring
    
    :param year_month: 該当年月
    :type year_month: text
    :return: 該当年月のid, 該当年月, 月の目標
    :rtype: dict
    """
    sql = """
    SELECT id, year_month, goal_text
    FROM monthly_goals
    WHERE year_month = %s;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (year_month,))
            result = cur.fetchone()
            
            if result:
                return {
                    'id': result[0],
                    'year_month': result[1],
                    'goal_text': result[2]
                }
            else:
                # 見つからない場合
                return None


def get_daily_task(monthly_goal_id: int, day: int) -> dict:
    """
    get_daily_task の Docstring
    
    :param monthly_goal_id: 該当月ID
    :type monthly_goal_id: int
    :param day: 当日
    :type day: int
    :return: 当日タスク
    :rtype: dict
    """
    sql = """
    SELECT id, monthly_goal_id, day, task_text, is_completed
    FROM daily_tasks
    WHERE monthly_goal_id = %s AND day = %s;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (monthly_goal_id, day))
            result = cur.fetchone()
            
            if result:
                return {
                    'id': result[0],
                    'monthly_goal_id': result[1],
                    'day': result[2],
                    'task_text': result[3],
                    'is_completed': result[4]
                }
            else:
                return None

def get_daily_tasks_by_month(monthly_goal_id: int) -> list:
    """
    指定した月の全タスクを取得
    
    Args:
        monthly_goal_id: 月の目標のID
    
    Returns:
        タスクのリスト（日付順）
    """
    sql = """
    SELECT id, monthly_goal_id, day, task_text, is_completed
    FROM daily_tasks
    WHERE monthly_goal_id = %s
    ORDER BY day;
    """
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (monthly_goal_id,))
            results = cur.fetchall()  
            
            tasks = []
            for row in results:
                tasks.append({
                    'id': row[0],
                    'monthly_goal_id': row[1],
                    'day': row[2],
                    'task_text': row[3],
                    'is_completed': row[4]
                })
            
            return tasks


if __name__ == "__main__":
#     # テーブル作成
#     create_tables()
    
#     # 月の目標を追加してテスト
#     # sql = add_monthly_goal('2025-01-01', '毎日運動する')
#     # print(f"実行したSQL: {sql}")
    
#     # sql = add_monthly_goal('2025-02-01', '読書習慣をつける')
#     # print(f"実行したSQL: {sql}")
#     # 日々のタスクを追加（monthly_goal_id = 1 を想定）
#     # sql = add_daily_task(1, 1, '腕立て伏せ30回', False)
#     # print(f"実行したSQL: {sql}")
    
#     # sql = add_daily_task(1, 2, 'ランニング5km', False)
#     # print(f"実行したSQL: {sql}")
#     # タスクの状態を反転（False → True）
#     status = toggle_task_completion(1)
#     print(f"新しい状態: {status}")
    january_goal = get_monthly_goal("2025-01-01")
    print(january_goal)

    task = get_daily_task(1, 1)
    print(task)