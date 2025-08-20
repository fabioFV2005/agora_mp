
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from agora_token_builder import RtcTokenBuilder
import time
import os
import cv2
import mediapipe as mp
import numpy as np
import base64
from PIL import Image
import io
import json
# 🆕 IMPORTAR ANALIZADOR DE EJERCICIOS
from exercise_analyzer import ExerciseAnalyzer

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
socketio = SocketIO(app, cors_allowed_origins="*")

# 🆕 INSTANCIA DEL ANALIZADOR DE EJERCICIOS
exercise_analyzer = ExerciseAnalyzer()

# Inicializar MediaPipe
mp_face_mesh = mp.solutions.face_mesh
mp_hands = mp.solutions.hands
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# Configurar los modelos de MediaPipe
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

pose = mp_pose.Pose(
    static_image_mode=False,
    model_complexity=1,
    smooth_landmarks=True,
    enable_segmentation=False,
    smooth_segmentation=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Configuración de Agora
APP_ID = '4896e004ebb5470cb118fc3ece726720'
APP_CERTIFICATE = 'dad4673d578d453c90d34667ad289403'
CHANNEL_NAME = 'NutriKinesis'
EXPIRATION_TIME_IN_SECONDS = 3600 * 24  # 24 horas

class MediaPipeProcessor:
    """
    Clase profesional para el procesamiento de MediaPipe
    Procesa landmarks de cara, manos y pose en tiempo real
    """
    
    def __init__(self):
        self.face_mesh = mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.pose = mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=True,
            enable_segmentation=False,
            smooth_segmentation=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
    
    def process_frame(self, image_array):
        """
        Procesa un frame de video y extrae todos los landmarks
        
        Args:
            image_array: Array NumPy de la imagen (BGR)
            
        Returns:
            dict: Diccionario con landmarks y imagen procesada
        """
        rgb_image = cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB)
        annotated_image = image_array.copy()
        
        results = {
            'face_landmarks': None,
            'hand_landmarks': None,
            'pose_landmarks': None,
            'landmarks_detected': False
        }
        
        # Procesar Face Mesh
        face_results = self.face_mesh.process(rgb_image)
        if face_results.multi_face_landmarks:
            results['face_landmarks'] = []
            for face_landmarks in face_results.multi_face_landmarks:
                # Dibujar landmarks de cara
                mp_drawing.draw_landmarks(
                    annotated_image,
                    face_landmarks,
                    mp_face_mesh.FACEMESH_CONTOURS,
                    None,
                    mp_drawing_styles.get_default_face_mesh_contours_style()
                )
                
                # Extraer coordenadas de landmarks
                landmarks_coords = []
                for landmark in face_landmarks.landmark:
                    landmarks_coords.append({
                        'x': landmark.x,
                        'y': landmark.y,
                        'z': landmark.z
                    })
                results['face_landmarks'].append(landmarks_coords)
            results['landmarks_detected'] = True
        
        # Procesar Hands
        hand_results = self.hands.process(rgb_image)
        if hand_results.multi_hand_landmarks:
            results['hand_landmarks'] = []
            for hand_landmarks in hand_results.multi_hand_landmarks:
                # Dibujar landmarks de manos
                mp_drawing.draw_landmarks(
                    annotated_image,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing_styles.get_default_hand_landmarks_style(),
                    mp_drawing_styles.get_default_hand_connections_style()
                )
                
                # Extraer coordenadas de landmarks
                landmarks_coords = []
                for landmark in hand_landmarks.landmark:
                    landmarks_coords.append({
                        'x': landmark.x,
                        'y': landmark.y,
                        'z': landmark.z
                    })
                results['hand_landmarks'].append(landmarks_coords)
            results['landmarks_detected'] = True
        
        # Procesar Pose
        pose_results = self.pose.process(rgb_image)
        if pose_results.pose_landmarks:
            # Dibujar landmarks de pose
            mp_drawing.draw_landmarks(
                annotated_image,
                pose_results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                mp_drawing_styles.get_default_pose_landmarks_style()
            )
            
            # Extraer coordenadas de landmarks
            landmarks_coords = []
            for landmark in pose_results.pose_landmarks.landmark:
                landmarks_coords.append({
                    'x': landmark.x,
                    'y': landmark.y,
                    'z': landmark.z,
                    'visibility': landmark.visibility
                })
            results['pose_landmarks'] = landmarks_coords
            results['landmarks_detected'] = True
        
        # Convertir imagen anotada a base64
        _, buffer = cv2.imencode('.jpg', annotated_image)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        results['annotated_image'] = img_base64
        
        return results

# Instancia global del procesador MediaPipe
mp_processor = MediaPipeProcessor()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_token', methods=['POST'])
def generate_token():
    """
    Genera un token de autenticación para Agora
    
    Returns:
        JSON con token, appId y channel
    """
    try:
        # Generar un token temporal para el usuario
        uid = request.json.get('uid')
        channel_name = request.json.get('channel')

        if not channel_name:
            channel_name = CHANNEL_NAME

        # Generar timestamp para el token
        expiration_time = int(time.time()) + EXPIRATION_TIME_IN_SECONDS

        # Crear el token de acceso
        token = RtcTokenBuilder.buildTokenWithUid(
            APP_ID,
            APP_CERTIFICATE,
            channel_name,
            uid,
            1,  # Role: 1 para host, 2 para invitado
            expiration_time
        )

        return jsonify({
            'success': True,
            'token': token,
            'appId': APP_ID,
            'channel': channel_name
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/process_frame', methods=['POST'])
def process_video_frame():
    """
    Procesa un frame de video con MediaPipe para detectar landmarks
    
    Expected JSON:
    {
        "image": "base64_encoded_image",
        "uid": "user_id"
    }
    
    Returns:
        JSON con landmarks detectados e imagen procesada
    """
    try:
        data = request.json
        image_base64 = data.get('image')
        uid = data.get('uid', 'unknown')
        
        if not image_base64:
            return jsonify({
                'success': False,
                'error': 'No image data provided'
            }), 400
        
        # Decodificar imagen base64
        image_data = base64.b64decode(image_base64.split(',')[1] if ',' in image_base64 else image_base64)
        image_array = np.frombuffer(image_data, np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        
        if image is None:
            emit('error', {'message': 'Invalid image format'})
            return
        
        # Procesar con MediaPipe
        results = mp_processor.process_frame(image)
        
        # Emitir resultados de vuelta al cliente
        emit('landmarks_result', {
            'uid': uid,
            'landmarks': {
                'face': results['face_landmarks'],
                'hands': results['hand_landmarks'],
                'pose': results['pose_landmarks']
            },
            'landmarks_detected': results['landmarks_detected'],
            'annotated_image': results['annotated_image']
        })
        
        # Broadcast a otros usuarios (opcional)
        # emit('user_landmarks', {
        #     'uid': uid,
        #     'landmarks': results
        # }, broadcast=True, include_self=False)
        
    except Exception as e:
        print(f"Error processing WebSocket frame: {str(e)}")
        emit('error', {'message': f'Error processing frame: {str(e)}'})

# WebSocket Events para comunicación en tiempo real
@socketio.on('connect')
def handle_connect():
    """Maneja la conexión de un cliente WebSocket"""
    print(f'Cliente conectado: {request.sid}')
    emit('status', {'message': 'Conectado al servidor MediaPipe'})

@socketio.on('disconnect')
def handle_disconnect():
    """Maneja la desconexión de un cliente WebSocket"""
    print(f'Cliente desconectado: {request.sid}')

@socketio.on('video_frame')
def handle_video_frame(data):
    """
    Procesa frames de video enviados via WebSocket para mejor rendimiento
    🆕 INCLUYE ANÁLISIS DE EJERCICIOS
    
    Args:
        data: Dict con image (base64), uid y exercise_type (opcional)
    """
    try:
        image_base64 = data.get('image')
        uid = data.get('uid', 'unknown')
        exercise_type = data.get('exercise_type', None)  # 🆕 Tipo de ejercicio
        
        if not image_base64:
            emit('error', {'message': 'No image data provided'})
            return
        
        # Decodificar imagen
        image_data = base64.b64decode(image_base64.split(',')[1] if ',' in image_base64 else image_base64)
        image_array = np.frombuffer(image_data, np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        
        if image is None:
            emit('error', {'message': 'Invalid image format'})
            return
        
        # Procesar con MediaPipe
        results = mp_processor.process_frame(image)
        
        # 🆕 ANÁLISIS DE EJERCICIOS
        exercise_results = None
        if exercise_type and results['pose_landmarks']:
            pose_landmarks_list = []
            if results['pose_landmarks']:
                for landmark in results['pose_landmarks'][0]:
                    pose_landmarks_list.append({
                        'x': landmark.get('x', 0),
                        'y': landmark.get('y', 0),
                        'z': landmark.get('z', 0),
                        'visibility': landmark.get('visibility', 0)
                    })
            
            # Analizar ejercicio específico
            if exercise_type == 'pushups':
                exercise_results = exercise_analyzer.analyze_pushups(pose_landmarks_list)
            elif exercise_type == 'pullups':
                exercise_results = exercise_analyzer.analyze_pullups(pose_landmarks_list)
            elif exercise_type == 'dips':
                exercise_results = exercise_analyzer.analyze_dips(pose_landmarks_list)
        
        # Emitir resultados de vuelta al cliente
        response_data = {
            'uid': uid,
            'landmarks': {
                'face': results['face_landmarks'],
                'hands': results['hand_landmarks'],
                'pose': results['pose_landmarks']
            },
            'landmarks_detected': results['landmarks_detected'],
            'annotated_image': results['annotated_image']
        }
        
        # 🆕 AGREGAR RESULTADOS DE EJERCICIOS SI ESTÁN DISPONIBLES
        if exercise_results:
            response_data['exercise_analysis'] = exercise_results
        
        emit('landmarks_result', response_data)
        
    except Exception as e:
        print(f"Error processing WebSocket frame: {str(e)}")
        emit('error', {'message': f'Error processing frame: {str(e)}'})

# 🆕 RUTAS PARA CONTROL DE EJERCICIOS
@app.route('/exercise/start', methods=['POST'])
def start_exercise():
    """Iniciar un ejercicio específico"""
    try:
        data = request.get_json()
        exercise_type = data.get('exercise_type')
        
        if exercise_type not in ['pushups', 'pullups', 'dips']:
            return jsonify({'success': False, 'error': 'Tipo de ejercicio no válido'})
        
        exercise_analyzer.start_exercise(exercise_type)
        
        return jsonify({
            'success': True,
            'message': f'Ejercicio {exercise_type} iniciado',
            'exercise_type': exercise_type
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/exercise/stop', methods=['POST'])
def stop_exercise():
    """Detener el ejercicio actual"""
    try:
        stats = exercise_analyzer.get_exercise_stats()
        exercise_analyzer.reset_exercise()
        
        return jsonify({
            'success': True,
            'message': 'Ejercicio detenido',
            'final_stats': stats
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/exercise/stats', methods=['GET'])
def get_exercise_stats():
    """Obtener estadísticas del ejercicio actual"""
    try:
        stats = exercise_analyzer.get_exercise_stats()
        return jsonify({'success': True, 'stats': stats})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/exercise/reset', methods=['POST'])
def reset_exercise():
    """Resetear contador de repeticiones"""
    try:
        exercise_analyzer.reset_exercise()
        return jsonify({'success': True, 'message': 'Ejercicio reseteado'})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    # Inicializar mensaje de bienvenida
    print("🚀 Servidor NutriKinesis iniciado con MediaPipe")
    print("📱 Landmarks disponibles: Cara (468), Manos (21x2), Pose (33)")
    
    # Configuración para PythonAnywhere y desarrollo local
    import os
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') != 'production'
    
    if debug:
        print("🌐 Desarrollo - Accede a: http://localhost:5000")
    else:
        print("🌍 Producción - Configurado para PythonAnywhere")
    
    # Ejecutar con SocketIO para soportar WebSockets
    socketio.run(app, debug=debug, host='0.0.0.0', port=port)
