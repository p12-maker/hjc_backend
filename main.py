# from flask import Flask, request, jsonify
# from flask_cors import CORS
# from class_student import Student
#
# app = Flask(__name__)
# CORS(app)
#
#
# @app.route('/api/students', methods=['POST'])
# def add_student():
#     data = request.get_json()
#
#     name = data.get('name', '').strip()
#     age = data.get('age', '').strip()
#     hobby = data.get('hobby', '').strip()
#
#     if not name or not age or not hobby:
#         return jsonify({'message': '请填写完整信息'}), 400
#
#     student = Student(name=name, age=age, hobby=hobby)
#     student.save()
#
#     print(f'[保存] 姓名:{name} 年龄:{age} 爱好:{hobby}')
#     return jsonify({'message': f'{name} 保存成功！'})
#
#
# @app.route('/api/students/<string:name>')
# def find_student(name):
#     student = Student.find_by_name(name)
#
#     if student:
#         return jsonify({
#             'found': True,
#             'name': student.name,
#             'age': student.age,
#             'hobby': student.hobby
#         })
#     else:
#         return jsonify({'found': False})
#
#
# @app.route('/api/students')
# def get_all_students():
#     students = Student.find_all()
#     return jsonify([s.to_dict() for s in students])
#
#
# @app.route('/api/students/<int:id>', methods=['DELETE'])
# def delete_student(id):
#     name = Student.delete_by_id(id)
#
#     if name:
#         print(f'[删除] 编号:{id} 姓名:{name}')
#         return jsonify({'message': f'{name} 已删除'})
#     else:
#         return jsonify({'message': '未找到该学生'}), 404
#
#
# if __name__ == '__main__':
#     print('后端已启动：http://0.0.0.0:5000')
#     app.run(debug=True, port=5000, host='0.0.0.0')
