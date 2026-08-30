from flask import Flask, request, jsonify
from flask_cors import CORS
import pymysql
import openpyxl
import io

app = Flask(__name__)
CORS(app)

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
    return pymysql.connect(**DB_CONFIG)


# ========== ★ 教师登录 ==========
@app.route('/api/teacher/login', methods=['POST'])
def teacher_login():
    # ★ 打印原始请求信息
    print('Content-Type:', request.content_type)
    print('Raw body:', request.get_data(as_text=True))

    data = request.get_json(silent=True)  # silent=True 防止解析失败时抛异常
    print('Parsed JSON:', data)

    if not data:
        return jsonify({'success': False, 'message': '请求数据为空或格式错误'}), 400

    teacher_id = str(data.get('teacher_id', '')).strip()
    password   = str(data.get('password', '')).strip()

    print(f'提取后: teacher_id=[{teacher_id}] password=[{password}]')

    if not teacher_id or not password:
        return jsonify({'success': False, 'message': '工号和密码不能为空'}), 400

    conn = get_db()
    try:
        c = conn.cursor()
        c.execute(
            'SELECT name FROM teachers WHERE id = %s AND password = %s',
            (teacher_id, password)
        )
        row = c.fetchone()
    finally:
        conn.close()

    if row:
        return jsonify({
            'success': True,
            'message': '登录成功',
            'data': {
                'teacher_id': teacher_id,
                'name': row[0]
            }
        })
    else:
        return jsonify({'success': False, 'message': '工号或密码错误'}), 401


# ========== 学生登录 ==========
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    student_id = data.get('id', '').strip()
    password   = data.get('password', '').strip()

    if not student_id or not password:
        return jsonify({'success': False, 'message': '学号和密码不能为空'}), 400

    conn = get_db()
    c = conn.cursor()
    c.execute(
        'SELECT name, age, hobby FROM students WHERE student_id = %s AND password = %s',
        (student_id, password)
    )
    row = c.fetchone()
    conn.close()

    if row:
        return jsonify({
            'success': True,
            'message': '登录成功',
            'data': {
                'student_id': student_id,
                'name': row[0],
                'age': row[1],
                'hobby': row[2]
            }
        })
    else:
        return jsonify({'success': False, 'message': '学号或密码错误'}), 401


@app.route('/api/student/<string:student_id>', methods=['GET'])
def get_student_by_id(student_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT name, age, hobby FROM students WHERE student_id = %s', (student_id,))
    row = c.fetchone()
    conn.close()

    if row:
        return jsonify({'success': True, 'data': {'student_id': student_id, 'name': row[0], 'age': row[1], 'hobby': row[2]}})
    else:
        return jsonify({'success': False, 'message': '未找到该学生'}), 404


@app.route('/api/students', methods=['POST'])
def add_student():
    data = request.get_json()
    name  = data.get('name', '').strip()
    age   = data.get('age', '').strip()
    hobby = data.get('hobby', '').strip()

    if not name or not age or not hobby:
        return jsonify({'message': '请填写完整信息'}), 400

    conn = get_db()
    c = conn.cursor()
    c.execute('INSERT INTO students (name, age, hobby) VALUES (%s, %s, %s)', (name, age, hobby))
    conn.commit()
    conn.close()
    return jsonify({'message': f'{name} 保存成功！'})


@app.route('/api/students/<string:name>')
def find_student(name):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT name, age, hobby FROM students WHERE name = %s', (name,))
    row = c.fetchone()
    conn.close()

    if row:
        return jsonify({'found': True, 'name': row[0], 'age': row[1], 'hobby': row[2]})
    else:
        return jsonify({'found': False})


@app.route('/api/students')
def get_all_students():
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT id, name, age, hobby FROM students')
    rows = c.fetchall()
    conn.close()
    return jsonify([{'id': r[0], 'name': r[1], 'age': r[2], 'hobby': r[3]} for r in rows])


@app.route('/api/students/<int:id>', methods=['DELETE'])
def delete_student(id):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT name FROM students WHERE id = %s', (id,))
    row = c.fetchone()

    if row:
        name = row[0]
        c.execute('DELETE FROM students WHERE id = %s', (id,))
        conn.commit()
        conn.close()
        return jsonify({'message': f'{name} 已删除'})
    else:
        conn.close()
        return jsonify({'message': '未找到该学生'}), 404

# ========== 教师注册 ==========
@app.route('/api/teacher/register', methods=['POST'])
def teacher_register():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({'success': False, 'message': '请求数据为空'}), 400

    teacher_id = str(data.get('teacher_id', '')).strip()
    name = str(data.get('name', '')).strip()
    age = str(data.get('age', '')).strip()           # ← 新增
    subject = str(data.get('subject', '')).strip()    # ← 新增
    password = str(data.get('password', '')).strip()
    confirm_password = str(data.get('confirm_password', '')).strip()

    if not teacher_id or not name or not age or not subject or not password:
        return jsonify({'success': False, 'message': '所有信息都不能为空'}), 400

    if password != confirm_password:
        return jsonify({'success': False, 'message': '两次密码不一致'}), 400

    conn = get_db()
    try:
        c = conn.cursor()

        c.execute('SELECT id FROM teachers WHERE id = %s', (teacher_id,))
        if c.fetchone():
            return jsonify({'success': False, 'message': '该工号已被注册'}), 400

        c.execute(
            'INSERT INTO teachers (id, name, age, subject, password) VALUES (%s, %s, %s, %s, %s)',
            (teacher_id, name, age, subject, password)
        )
        conn.commit()
        return jsonify({'success': True, 'message': f'{name} 注册成功！'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'注册失败：{str(e)}'}), 500
    finally:
        conn.close()

# ========== 查询所有老师 ==========
@app.route('/api/teachers')
def get_all_teachers():
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT id, name, age, subject FROM teachers')
    rows = c.fetchall()
    conn.close()
    return jsonify([{'id': r[0], 'name': r[1], 'age': r[2], 'subject': r[3]} for r in rows])


# ========== 查询排课表 ==========
@app.route('/api/schedules')
def get_schedules():
    conn = get_db()
    c = conn.cursor()
    c.execute('''
        SELECT t.name, t.subject, s.day, s.time_slot, s.classroom
        FROM schedules s
        JOIN teachers t ON s.teacher_id = t.id
        ORDER BY s.day, s.time_slot
    ''')
    rows = c.fetchall()
    conn.close()
    return jsonify([
        {
            'teacher_name': r[0],
            'subject': r[1],
            'day': r[2],
            'time_slot': r[3],
            'classroom': r[4]
        } for r in rows
    ])

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import pymysql
import openpyxl          # ← 新增
import io                # ← 新增

# ... 原有的 DB_CONFIG 和 get_db 不动 ...

# ========== 录入成绩（手动） ==========
@app.route('/api/grades', methods=['POST'])
def add_grade():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({'success': False, 'message': '请求数据为空'}), 400

    student_id = str(data.get('student_id', '')).strip()
    exam_name = str(data.get('exam_name', '')).strip()
    score = str(data.get('score', '')).strip()

    if not student_id or not exam_name or not score:
        return jsonify({'success': False, 'message': '所有信息都不能为空'}), 400

    conn = get_db()
    try:
        c = conn.cursor()

        c.execute('SELECT name FROM students WHERE id = %s', (student_id,))
        student = c.fetchone()
        if not student:
            return jsonify({'success': False, 'message': '该学生不存在'}), 404

        c.execute(
            'INSERT INTO grades (student_id, exam_name, score) VALUES (%s, %s, %s)',
            (student_id, exam_name, float(score))
        )
        conn.commit()
        return jsonify({'success': True, 'message': f'{student[0]} 的成绩录入成功！'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'录入失败：{str(e)}'}), 500
    finally:
        conn.close()


# ========== 查询所有成绩 ==========
@app.route('/api/grades')
def get_all_grades():
    conn = get_db()
    c = conn.cursor()
    c.execute('''
        SELECT g.id, g.student_id, s.name, g.exam_name, g.score
        FROM grades g
        JOIN students s ON g.student_id = s.id
        ORDER BY g.exam_name, s.name
    ''')
    rows = c.fetchall()
    conn.close()
    return jsonify([
        {
            'id': r[0],
            'student_id': r[1],
            'student_name': r[2],
            'exam_name': r[3],
            'score': float(r[4])
        } for r in rows
    ])


# ========== 删除成绩 ==========
@app.route('/api/grades/<int:id>', methods=['DELETE'])
def delete_grade(id):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT id FROM grades WHERE id = %s', (id,))
    row = c.fetchone()

    if row:
        c.execute('DELETE FROM grades WHERE id = %s', (id,))
        conn.commit()
        conn.close()
        return jsonify({'message': '成绩记录已删除'})
    else:
        conn.close()
        return jsonify({'message': '未找到该记录'}), 404


# ========== ★ Excel 批量导入成绩 ==========
@app.route('/api/grades/import', methods=['POST'])
def import_grades():
    # 检查有没有上传文件
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': '没有上传文件'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'success': False, 'message': '文件名为空'}), 400

    # 检查文件格式
    if not file.filename.endswith(('.xlsx', '.xls')):
        return jsonify({'success': False, 'message': '只支持 .xlsx 或 .xls 格式'}), 400

    try:
        # 读取 Excel 文件
        wb = openpyxl.load_workbook(file)
        ws = wb.active

        # 跳过表头，读取数据
        # Excel 格式：学生姓名 | 考试名称 | 成绩
        rows = list(ws.iter_rows(min_row=2, values_only=True))

        if not rows:
            return jsonify({'success': False, 'message': 'Excel 文件为空'}), 400

        conn = get_db()
        c = conn.cursor()

        success_count = 0
        fail_list = []

        for i, row in enumerate(rows, start=2):
            student_name = str(row[0]).strip() if row[0] else ''
            exam_name = str(row[1]).strip() if row[1] else ''
            score = row[2]

            # 跳过空行
            if not student_name or not exam_name or score is None:
                fail_list.append(f'第{i}行：数据不完整，跳过')
                continue

            # 根据学生姓名查找 student_id
            c.execute('SELECT id FROM students WHERE name = %s', (student_name,))
            student = c.fetchone()

            if not student:
                fail_list.append(f'第{i}行：学生"{student_name}"不存在')
                continue

            student_id = student[0]

            try:
                c.execute(
                    'INSERT INTO grades (student_id, exam_name, score) VALUES (%s, %s, %s)',
                    (student_id, exam_name, float(score))
                )
                success_count += 1
            except Exception as e:
                fail_list.append(f'第{i}行：导入失败 - {str(e)}')

        conn.commit()
        conn.close()

        # 返回结果
        message = f'成功导入 {success_count} 条成绩'
        if fail_list:
            message += f'，{len(fail_list)} 条失败'

        return jsonify({
            'success': True,
            'message': message,
            'success_count': success_count,
            'fail_list': fail_list
        })

    except Exception as e:
        return jsonify({'success': False, 'message': f'解析失败：{str(e)}'}), 500





if __name__ == '__main__':
    print('后端已启动：http://0.0.0.0:5000')
    app.run(debug=True, port=5000, host='0.0.0.0')
