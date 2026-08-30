from connect_database import get_db


class Student:
    def __init__(self, name, age, hobby, sid=None):
        self.id = sid
        self.name = name
        self.age = age
        self.hobby = hobby

    def to_dict(self):
        """转为字典，方便 JSON 序列化"""
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'hobby': self.hobby
        }

    # ========== 保存到数据库 ==========
    def save(self):
        conn = get_db()
        c = conn.cursor()
        c.execute(
            'INSERT INTO students (name, age, hobby) VALUES (%s, %s, %s)',
            (self.name, self.age, self.hobby)
        )
        conn.commit()
        self.id = c.lastrowid
        conn.close()

    # ========== 按姓名查询 ==========
    @staticmethod
    def find_by_name(name):
        conn = get_db()
        c = conn.cursor()
        c.execute('SELECT name, age, hobby FROM students WHERE name = %s', (name,))
        row = c.fetchone()
        conn.close()

        if row:
            return Student(name=row[0], age=row[1], hobby=row[2])
        return None

    # ========== 查询全部 ==========
    @staticmethod
    def find_all():
        conn = get_db()
        c = conn.cursor()
        c.execute('SELECT id, name, age, hobby FROM students')
        rows = c.fetchall()
        conn.close()

        return [
            Student(sid=r[0], name=r[1], age=r[2], hobby=r[3])
            for r in rows
        ]

    # ========== 按 id 删除 ==========
    @staticmethod
    def delete_by_id(sid):
        conn = get_db()
        c = conn.cursor()
        c.execute('SELECT name FROM students WHERE id = %s', (sid,))
        row = c.fetchone()

        if row:
            name = row[0]
            c.execute('DELETE FROM students WHERE id = %s', (sid,))
            conn.commit()
            conn.close()
            return name  # 返回被删除的学生姓名
        else:
            conn.close()
            return None
