from flask import Flask, request, jsonify
from flask_cors import CORS
import pymysql
import pymysql.cursors
from datetime import datetime

app = Flask(__name__)
app.secret_key = '%tytt65^^&*ubgjGVHFGjkbjk'

CORS(app)

def crear_conexion():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='',
        database='bd_medico',
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route('/api/pacientes', methods=['POST'])
def registrar_paciente():
    try:
        data = request.get_json()
        
        nombre = data.get('nombre')
        cedula = data.get('cedula')
        edad = data.get('edad')
        email = data.get('email')
        sintomas = data.get('sintomas')
        
        connection = crear_conexion()
        try:
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO pacientes (nombre, cedula, edad, email, sintomas) 
                VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (nombre, cedula, edad, email, sintomas))
            connection.commit()
            
            return jsonify({
                'success': True,
                'message': 'Paciente registrado exitosamente'
            }), 201
            
        finally:
            connection.close()
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 400

@app.route('/api/pacientes', methods=['GET'])
def obtener_pacientes():
    try:
        connection = crear_conexion()
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM pacientes ORDER BY fecha_registro DESC")
                pacientes = cursor.fetchall()
                
                for paciente in pacientes:
                    if paciente['fecha_registro']:
                        paciente['fecha_registro'] = paciente['fecha_registro'].strftime('%Y-%m-%d %H:%M:%S')
                
                return jsonify({
                    'success': True,
                    'pacientes': pacientes
                }), 200
                
        finally:
            connection.close()
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 400

@app.route('/api/pacientes/<cedula>', methods=['GET'])
def obtener_paciente(cedula):
    try:
        connection = crear_conexion()
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM pacientes WHERE cedula = %s", (cedula,))
                paciente = cursor.fetchone()
                
                if paciente:
                    if paciente['fecha_registro']:
                        paciente['fecha_registro'] = paciente['fecha_registro'].strftime('%Y-%m-%d %H:%M:%S')
                    
                    return jsonify({
                        'success': True,
                        'paciente': paciente
                    }), 200
                else:
                    return jsonify({
                        'success': False,
                        'message': 'Paciente no encontrado'
                    }), 404
                    
        finally:
            connection.close()
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 400

@app.route('/api/estado', methods=['GET'])
def verificar_estado():
    try:
        connection = crear_conexion()
        connection.ping()
        connection.close()
        return jsonify({'status': 'bien', 'database': 'conectado'})
    except Exception as e:
        return jsonify({'status': 'mal', 'database': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)