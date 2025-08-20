"""
🏋️ NutriKinesis - Analizador de Ejercicios con MediaPipe
Lógica para detectar y contar ejercicios: flexiones, dominadas, fondos
"""
import math
import numpy as np
from typing import List, Dict, Any, Optional

class ExerciseAnalyzer:
    def __init__(self):
        """Inicializar el analizador de ejercicios"""
        self.exercise_state = {
            'current_exercise': None,
            'repetitions': 0,
            'last_position': 'unknown',
            'angle_threshold': 30,  # Umbral para detectar movimiento
            'confidence_threshold': 0.7,
            'movement_buffer': [],  # Buffer para suavizar detección
            'buffer_size': 5
        }
        
    def calculate_angle(self, point1: dict, point2: dict, point3: dict) -> float:
        """
        Calcular ángulo entre tres puntos de landmarks
        point2 es el vértice del ángulo
        """
        try:
            # Convertir a arrays numpy
            a = np.array([point1['x'], point1['y']])
            b = np.array([point2['x'], point2['y']])
            c = np.array([point3['x'], point3['y']])
            
            # Calcular vectores
            ba = a - b
            bc = c - b
            
            # Calcular ángulo
            cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
            # Evitar errores de floating point
            cosine_angle = np.clip(cosine_angle, -1.0, 1.0)
            angle = np.arccos(cosine_angle)
            
            return np.degrees(angle)
        except:
            return 0.0
    
    def calculate_distance(self, point1: dict, point2: dict) -> float:
        """Calcular distancia euclidiana entre dos puntos"""
        try:
            dx = point1['x'] - point2['x']
            dy = point1['y'] - point2['y']
            return math.sqrt(dx**2 + dy**2)
        except:
            return 0.0
    
    def analyze_pushups(self, pose_landmarks: List[dict]) -> Dict[str, Any]:
        """
        🔥 ANÁLISIS DE FLEXIONES
        Detecta flexiones usando ángulos de brazos y posición del cuerpo
        """
        try:
            if not pose_landmarks or len(pose_landmarks) < 33:
                return {'exercise': 'pushups', 'status': 'no_pose', 'reps': self.exercise_state['repetitions']}
            
            # Puntos clave para flexiones (índices MediaPipe Pose)
            left_shoulder = pose_landmarks[11]    # Hombro izquierdo
            left_elbow = pose_landmarks[13]       # Codo izquierdo  
            left_wrist = pose_landmarks[15]       # Muñeca izquierda
            right_shoulder = pose_landmarks[12]   # Hombro derecho
            right_elbow = pose_landmarks[14]      # Codo derecho
            right_wrist = pose_landmarks[16]      # Muñeca derecha
            left_hip = pose_landmarks[23]         # Cadera izquierda
            right_hip = pose_landmarks[24]        # Cadera derecha
            
            # Verificar visibilidad de puntos clave
            key_points = [left_shoulder, left_elbow, left_wrist, right_shoulder, right_elbow, right_wrist]
            if any(point.get('visibility', 0) < self.exercise_state['confidence_threshold'] for point in key_points):
                return {'exercise': 'pushups', 'status': 'low_visibility', 'reps': self.exercise_state['repetitions']}
            
            # Calcular ángulos de los brazos
            left_arm_angle = self.calculate_angle(left_shoulder, left_elbow, left_wrist)
            right_arm_angle = self.calculate_angle(right_shoulder, right_elbow, right_wrist)
            
            # Promedio de ambos brazos para mayor precisión
            avg_arm_angle = (left_arm_angle + right_arm_angle) / 2
            
            # Verificar posición horizontal del cuerpo (flexiones requieren estar horizontal)
            shoulder_hip_distance = self.calculate_distance(left_shoulder, left_hip)
            is_horizontal = shoulder_hip_distance > 0.3  # Umbral para posición horizontal
            
            # Lógica de detección de fases
            current_position = 'unknown'
            
            if avg_arm_angle > 160 and is_horizontal:  # Brazos extendidos = posición alta
                current_position = 'up'
            elif avg_arm_angle < 90 and is_horizontal:  # Brazos flexionados = posición baja
                current_position = 'down'
            
            # Añadir a buffer para suavizar
            self.exercise_state['movement_buffer'].append(current_position)
            if len(self.exercise_state['movement_buffer']) > self.exercise_state['buffer_size']:
                self.exercise_state['movement_buffer'].pop(0)
            
            # Contar repetición solo si hay cambio de estado estable
            if len(self.exercise_state['movement_buffer']) >= 3:
                stable_position = max(set(self.exercise_state['movement_buffer']), 
                                    key=self.exercise_state['movement_buffer'].count)
                
                if (self.exercise_state['last_position'] == 'down' and stable_position == 'up'):
                    self.exercise_state['repetitions'] += 1
                    self.exercise_state['last_position'] = 'up'
                elif (self.exercise_state['last_position'] == 'up' and stable_position == 'down'):
                    self.exercise_state['last_position'] = 'down'
                elif self.exercise_state['last_position'] == 'unknown':
                    self.exercise_state['last_position'] = stable_position
            
            return {
                'exercise': 'pushups',
                'status': 'analyzing',
                'reps': self.exercise_state['repetitions'],
                'current_position': current_position,
                'left_arm_angle': round(left_arm_angle, 1),
                'right_arm_angle': round(right_arm_angle, 1),
                'avg_angle': round(avg_arm_angle, 1),
                'is_horizontal': is_horizontal,
                'form_feedback': self._get_pushup_feedback(avg_arm_angle, is_horizontal)
            }
            
        except Exception as e:
            return {'exercise': 'pushups', 'status': 'error', 'error': str(e), 'reps': self.exercise_state['repetitions']}
    
    def analyze_pullups(self, pose_landmarks: List[dict]) -> Dict[str, Any]:
        """
        💪 ANÁLISIS DE DOMINADAS
        Detecta dominadas usando posición vertical y movimiento de brazos
        """
        try:
            if not pose_landmarks or len(pose_landmarks) < 33:
                return {'exercise': 'pullups', 'status': 'no_pose', 'reps': self.exercise_state['repetitions']}
            
            # Puntos clave para dominadas
            left_shoulder = pose_landmarks[11]
            left_elbow = pose_landmarks[13]
            left_wrist = pose_landmarks[15]
            right_shoulder = pose_landmarks[12]
            right_elbow = pose_landmarks[14]
            right_wrist = pose_landmarks[16]
            nose = pose_landmarks[0]
            left_hip = pose_landmarks[23]
            right_hip = pose_landmarks[24]
            
            # Verificar visibilidad
            key_points = [left_shoulder, left_elbow, right_shoulder, right_elbow, nose]
            if any(point.get('visibility', 0) < self.exercise_state['confidence_threshold'] for point in key_points):
                return {'exercise': 'pullups', 'status': 'low_visibility', 'reps': self.exercise_state['repetitions']}
            
            # Calcular ángulos de brazos
            left_arm_angle = self.calculate_angle(left_shoulder, left_elbow, left_wrist)
            right_arm_angle = self.calculate_angle(right_shoulder, right_elbow, right_wrist)
            avg_arm_angle = (left_arm_angle + right_arm_angle) / 2
            
            # Altura relativa de la barbilla respecto a las manos
            avg_wrist_y = (left_wrist['y'] + right_wrist['y']) / 2
            chin_height = nose['y']  # Aproximación de barbilla
            
            # Detectar posiciones
            current_position = 'unknown'
            
            # Posición baja: brazos extendidos, barbilla debajo de manos
            if avg_arm_angle > 150 and chin_height > avg_wrist_y + 0.1:
                current_position = 'down'
            # Posición alta: brazos flexionados, barbilla cerca/sobre la barra
            elif avg_arm_angle < 90 and chin_height <= avg_wrist_y + 0.05:
                current_position = 'up'
            
            # Buffer y conteo similar a flexiones
            self.exercise_state['movement_buffer'].append(current_position)
            if len(self.exercise_state['movement_buffer']) > self.exercise_state['buffer_size']:
                self.exercise_state['movement_buffer'].pop(0)
            
            if len(self.exercise_state['movement_buffer']) >= 3:
                stable_position = max(set(self.exercise_state['movement_buffer']), 
                                    key=self.exercise_state['movement_buffer'].count)
                
                if (self.exercise_state['last_position'] == 'down' and stable_position == 'up'):
                    self.exercise_state['repetitions'] += 1
                    self.exercise_state['last_position'] = 'up'
                elif (self.exercise_state['last_position'] == 'up' and stable_position == 'down'):
                    self.exercise_state['last_position'] = 'down'
                elif self.exercise_state['last_position'] == 'unknown':
                    self.exercise_state['last_position'] = stable_position
            
            return {
                'exercise': 'pullups',
                'status': 'analyzing',
                'reps': self.exercise_state['repetitions'],
                'current_position': current_position,
                'left_arm_angle': round(left_arm_angle, 1),
                'right_arm_angle': round(right_arm_angle, 1),
                'avg_angle': round(avg_arm_angle, 1),
                'chin_to_bar_distance': round(abs(chin_height - avg_wrist_y), 3),
                'form_feedback': self._get_pullup_feedback(avg_arm_angle, chin_height, avg_wrist_y)
            }
            
        except Exception as e:
            return {'exercise': 'pullups', 'status': 'error', 'error': str(e), 'reps': self.exercise_state['repetitions']}
    
    def analyze_dips(self, pose_landmarks: List[dict]) -> Dict[str, Any]:
        """
        🔥 ANÁLISIS DE FONDOS (DIPS)
        Detecta fondos usando ángulos de brazos y posición vertical del cuerpo
        """
        try:
            if not pose_landmarks or len(pose_landmarks) < 33:
                return {'exercise': 'dips', 'status': 'no_pose', 'reps': self.exercise_state['repetitions']}
            
            # Puntos clave para fondos
            left_shoulder = pose_landmarks[11]
            left_elbow = pose_landmarks[13]
            left_wrist = pose_landmarks[15]
            right_shoulder = pose_landmarks[12]
            right_elbow = pose_landmarks[14]
            right_wrist = pose_landmarks[16]
            left_hip = pose_landmarks[23]
            right_hip = pose_landmarks[24]
            
            # Verificar visibilidad
            key_points = [left_shoulder, left_elbow, left_wrist, right_shoulder, right_elbow, right_wrist]
            if any(point.get('visibility', 0) < self.exercise_state['confidence_threshold'] for point in key_points):
                return {'exercise': 'dips', 'status': 'low_visibility', 'reps': self.exercise_state['repetitions']}
            
            # Calcular ángulos
            left_arm_angle = self.calculate_angle(left_shoulder, left_elbow, left_wrist)
            right_arm_angle = self.calculate_angle(right_shoulder, right_elbow, right_wrist)
            avg_arm_angle = (left_arm_angle + right_arm_angle) / 2
            
            # Verificar que las manos estén por debajo de los hombros (característica de fondos)
            avg_shoulder_y = (left_shoulder['y'] + right_shoulder['y']) / 2
            avg_wrist_y = (left_wrist['y'] + right_wrist['y']) / 2
            hands_below_shoulders = avg_wrist_y > avg_shoulder_y
            
            # Detectar posiciones
            current_position = 'unknown'
            
            if avg_arm_angle > 160 and hands_below_shoulders:  # Brazos extendidos = posición alta
                current_position = 'up'
            elif avg_arm_angle < 90 and hands_below_shoulders:  # Brazos flexionados = posición baja
                current_position = 'down'
            
            # Lógica de conteo similar
            self.exercise_state['movement_buffer'].append(current_position)
            if len(self.exercise_state['movement_buffer']) > self.exercise_state['buffer_size']:
                self.exercise_state['movement_buffer'].pop(0)
            
            if len(self.exercise_state['movement_buffer']) >= 3:
                stable_position = max(set(self.exercise_state['movement_buffer']), 
                                    key=self.exercise_state['movement_buffer'].count)
                
                if (self.exercise_state['last_position'] == 'down' and stable_position == 'up'):
                    self.exercise_state['repetitions'] += 1
                    self.exercise_state['last_position'] = 'up'
                elif (self.exercise_state['last_position'] == 'up' and stable_position == 'down'):
                    self.exercise_state['last_position'] = 'down'
                elif self.exercise_state['last_position'] == 'unknown':
                    self.exercise_state['last_position'] = stable_position
            
            return {
                'exercise': 'dips',
                'status': 'analyzing',
                'reps': self.exercise_state['repetitions'],
                'current_position': current_position,
                'left_arm_angle': round(left_arm_angle, 1),
                'right_arm_angle': round(right_arm_angle, 1),
                'avg_angle': round(avg_arm_angle, 1),
                'hands_below_shoulders': hands_below_shoulders,
                'form_feedback': self._get_dips_feedback(avg_arm_angle, hands_below_shoulders)
            }
            
        except Exception as e:
            return {'exercise': 'dips', 'status': 'error', 'error': str(e), 'reps': self.exercise_state['repetitions']}
    
    def _get_pushup_feedback(self, angle: float, horizontal: bool) -> str:
        """Feedback de forma para flexiones"""
        if not horizontal:
            return "⚠️ Mantén el cuerpo recto y horizontal"
        elif angle > 170:
            return "✅ Extiende completamente los brazos"
        elif 90 <= angle <= 170:
            return "🔥 ¡Buen rango de movimiento!"
        elif angle < 90:
            return "💪 ¡Excelente profundidad!"
        else:
            return "👍 Continúa así"
    
    def _get_pullup_feedback(self, angle: float, chin_y: float, wrist_y: float) -> str:
        """Feedback de forma para dominadas"""
        if chin_y <= wrist_y:
            return "🔥 ¡Barbilla sobre la barra!"
        elif angle < 100:
            return "💪 ¡Casi llegas arriba!"
        elif angle > 150:
            return "📈 Extiende completamente al bajar"
        else:
            return "⬆️ Sube un poco más"
    
    def _get_dips_feedback(self, angle: float, hands_below: bool) -> str:
        """Feedback de forma para fondos"""
        if not hands_below:
            return "⚠️ Coloca las manos por debajo de los hombros"
        elif angle > 170:
            return "✅ Extensión completa"
        elif 90 <= angle <= 170:
            return "🔥 ¡Buen rango de movimiento!"
        elif angle < 90:
            return "💪 ¡Excelente profundidad!"
        else:
            return "👍 Mantén la forma"
    
    def start_exercise(self, exercise_type: str):
        """Iniciar un nuevo ejercicio"""
        self.exercise_state['current_exercise'] = exercise_type
        self.exercise_state['repetitions'] = 0
        self.exercise_state['last_position'] = 'unknown'
        self.exercise_state['movement_buffer'] = []
    
    def reset_exercise(self):
        """Resetear el estado del ejercicio"""
        self.exercise_state = {
            'current_exercise': None,
            'repetitions': 0,
            'last_position': 'unknown',
            'angle_threshold': 30,
            'confidence_threshold': 0.7,
            'movement_buffer': [],
            'buffer_size': 5
        }
    
    def get_exercise_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas del ejercicio actual"""
        return {
            'exercise': self.exercise_state['current_exercise'],
            'repetitions': self.exercise_state['repetitions'],
            'current_position': self.exercise_state['last_position'],
            'buffer_size': len(self.exercise_state['movement_buffer'])
        }
