/**
 * 🏋️ NutriKinesis - Módulo de Ejercicios Frontend
 * Lógica JavaScript para controlar ejercicios con MediaPipe
 */

class ExerciseManager {
    constructor() {
        this.currentExercise = null;
        this.isExerciseMode = false;
        this.exerciseStats = {
            reps: 0,
            currentPosition: 'unknown',
            formFeedback: '',
            angles: {}
        };
        
        // Referencias a elementos DOM
        this.elements = {
            exercisePanel: null,
            repsCounter: null,
            exerciseStatus: null,
            formFeedback: null,
            startBtn: null,
            stopBtn: null,
            resetBtn: null
        };
        
        this.initializeUI();
    }
    
    /**
     * 🎨 Inicializar interfaz de usuario para ejercicios
     */
    initializeUI() {
        // Crear panel de ejercicios si no existe
        this.createExercisePanel();
        
        // Configurar event listeners
        this.setupEventListeners();
        
        console.log('🏋️ ExerciseManager inicializado');
    }
    
    /**
     * 🎨 Crear panel de control de ejercicios
     */
    createExercisePanel() {
        const existingPanel = document.getElementById('exercisePanel');
        if (existingPanel) {
            existingPanel.remove();
        }
        
        const exerciseHTML = `
            <div id="exercisePanel" class="exercise-panel" style="display: none;">
                <div class="exercise-header">
                    <h3><i class="fas fa-dumbbell"></i> Modo Ejercicio</h3>
                    <button id="closeExerciseBtn" class="btn-close">×</button>
                </div>
                
                <div class="exercise-selector">
                    <label>Selecciona un ejercicio:</label>
                    <select id="exerciseSelect" class="exercise-select">
                        <option value="">-- Seleccionar --</option>
                        <option value="pushups">🔥 Flexiones (Push-ups)</option>
                        <option value="pullups">💪 Dominadas (Pull-ups)</option>
                        <option value="dips">🏋️ Fondos (Dips)</option>
                    </select>
                </div>
                
                <div class="exercise-stats">
                    <div class="stat-box">
                        <div class="stat-number" id="repsCounter">0</div>
                        <div class="stat-label">Repeticiones</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-text" id="exerciseStatus">Listo</div>
                        <div class="stat-label">Estado</div>
                    </div>
                </div>
                
                <div class="form-feedback" id="formFeedback">
                    Selecciona un ejercicio para comenzar
                </div>
                
                <div class="angle-display" id="angleDisplay" style="display: none;">
                    <div class="angle-item">
                        <span>Brazo Izq:</span>
                        <span id="leftArmAngle">-°</span>
                    </div>
                    <div class="angle-item">
                        <span>Brazo Der:</span>
                        <span id="rightArmAngle">-°</span>
                    </div>
                    <div class="angle-item">
                        <span>Promedio:</span>
                        <span id="avgAngle">-°</span>
                    </div>
                </div>
                
                <div class="exercise-controls">
                    <button id="startExerciseBtn" class="btn btn-success" disabled>
                        <i class="fas fa-play"></i> Iniciar
                    </button>
                    <button id="stopExerciseBtn" class="btn btn-danger" disabled>
                        <i class="fas fa-stop"></i> Detener
                    </button>
                    <button id="resetExerciseBtn" class="btn btn-secondary" disabled>
                        <i class="fas fa-refresh"></i> Reset
                    </button>
                </div>
            </div>
        `;
        
        // Agregar estilos CSS específicos para ejercicios
        const exerciseCSS = `
            <style>
                .exercise-panel {
                    position: fixed;
                    top: 20px;
                    right: 20px;
                    width: 350px;
                    background: rgba(30, 41, 59, 0.95);
                    backdrop-filter: blur(20px);
                    border: 1px solid rgba(255, 255, 255, 0.1);
                    border-radius: 20px;
                    padding: 20px;
                    color: #f1f5f9;
                    box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
                    z-index: 1000;
                    animation: slideInRight 0.3s ease-out;
                }
                
                @keyframes slideInRight {
                    from { transform: translateX(100%); opacity: 0; }
                    to { transform: translateX(0); opacity: 1; }
                }
                
                .exercise-header {
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    margin-bottom: 20px;
                    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
                    padding-bottom: 10px;
                }
                
                .exercise-header h3 {
                    font-size: 1.25rem;
                    color: #6366f1;
                    margin: 0;
                }
                
                .btn-close {
                    background: none;
                    border: none;
                    color: #cbd5e1;
                    font-size: 1.5rem;
                    cursor: pointer;
                    padding: 5px;
                    line-height: 1;
                }
                
                .btn-close:hover {
                    color: #f472b6;
                }
                
                .exercise-selector {
                    margin-bottom: 20px;
                }
                
                .exercise-selector label {
                    display: block;
                    margin-bottom: 8px;
                    font-weight: 600;
                    color: #cbd5e1;
                }
                
                .exercise-select {
                    width: 100%;
                    padding: 10px 15px;
                    background: rgba(15, 23, 42, 0.8);
                    border: 1px solid rgba(255, 255, 255, 0.2);
                    border-radius: 12px;
                    color: #f1f5f9;
                    font-size: 0.9rem;
                }
                
                .exercise-stats {
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 15px;
                    margin-bottom: 20px;
                }
                
                .stat-box {
                    background: rgba(15, 23, 42, 0.8);
                    border: 1px solid rgba(255, 255, 255, 0.1);
                    border-radius: 12px;
                    padding: 15px;
                    text-align: center;
                }
                
                .stat-number {
                    font-size: 2rem;
                    font-weight: 800;
                    color: #6366f1;
                    line-height: 1;
                }
                
                .stat-text {
                    font-size: 1rem;
                    font-weight: 600;
                    color: #10b981;
                }
                
                .stat-label {
                    font-size: 0.75rem;
                    color: #64748b;
                    margin-top: 5px;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                }
                
                .form-feedback {
                    background: rgba(99, 102, 241, 0.1);
                    border: 1px solid rgba(99, 102, 241, 0.3);
                    border-radius: 12px;
                    padding: 12px 15px;
                    margin-bottom: 20px;
                    font-size: 0.9rem;
                    text-align: center;
                    min-height: 45px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                }
                
                .form-feedback.good {
                    background: rgba(16, 185, 129, 0.1);
                    border-color: rgba(16, 185, 129, 0.3);
                    color: #6ee7b7;
                }
                
                .form-feedback.warning {
                    background: rgba(245, 158, 11, 0.1);
                    border-color: rgba(245, 158, 11, 0.3);
                    color: #fbbf24;
                }
                
                .angle-display {
                    background: rgba(15, 23, 42, 0.8);
                    border: 1px solid rgba(255, 255, 255, 0.1);
                    border-radius: 12px;
                    padding: 15px;
                    margin-bottom: 20px;
                }
                
                .angle-item {
                    display: flex;
                    justify-content: space-between;
                    margin-bottom: 8px;
                    font-size: 0.9rem;
                }
                
                .angle-item:last-child {
                    margin-bottom: 0;
                    font-weight: 600;
                    color: #6366f1;
                }
                
                .exercise-controls {
                    display: grid;
                    grid-template-columns: 1fr 1fr 1fr;
                    gap: 10px;
                }
                
                .exercise-controls .btn {
                    padding: 10px 15px;
                    font-size: 0.8rem;
                    border-radius: 10px;
                }
            </style>
        `;
        
        // Agregar CSS al head
        document.head.insertAdjacentHTML('beforeend', exerciseCSS);
        
        // Agregar HTML al body
        document.body.insertAdjacentHTML('beforeend', exerciseHTML);
        
        // Actualizar referencias
        this.elements = {
            exercisePanel: document.getElementById('exercisePanel'),
            repsCounter: document.getElementById('repsCounter'),
            exerciseStatus: document.getElementById('exerciseStatus'),
            formFeedback: document.getElementById('formFeedback'),
            exerciseSelect: document.getElementById('exerciseSelect'),
            startBtn: document.getElementById('startExerciseBtn'),
            stopBtn: document.getElementById('stopExerciseBtn'),
            resetBtn: document.getElementById('resetExerciseBtn'),
            closeBtn: document.getElementById('closeExerciseBtn'),
            angleDisplay: document.getElementById('angleDisplay'),
            leftArmAngle: document.getElementById('leftArmAngle'),
            rightArmAngle: document.getElementById('rightArmAngle'),
            avgAngle: document.getElementById('avgAngle')
        };
    }
    
    /**
     * ⚡ Configurar event listeners
     */
    setupEventListeners() {
        // Selector de ejercicio
        this.elements.exerciseSelect.addEventListener('change', (e) => {
            const selectedExercise = e.target.value;
            this.elements.startBtn.disabled = !selectedExercise;
            
            if (selectedExercise) {
                this.elements.formFeedback.textContent = `${this.getExerciseDescription(selectedExercise)} - Listo para comenzar`;
            } else {
                this.elements.formFeedback.textContent = 'Selecciona un ejercicio para comenzar';
            }
        });
        
        // Botones de control
        this.elements.startBtn.addEventListener('click', () => this.startExercise());
        this.elements.stopBtn.addEventListener('click', () => this.stopExercise());
        this.elements.resetBtn.addEventListener('click', () => this.resetExercise());
        this.elements.closeBtn.addEventListener('click', () => this.hideExercisePanel());
    }
    
    /**
     * 🏋️ Iniciar ejercicio
     */
    async startExercise() {
        try {
            const selectedExercise = this.elements.exerciseSelect.value;
            if (!selectedExercise) return;
            
            const response = await fetch('/exercise/start', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ exercise_type: selectedExercise })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.currentExercise = selectedExercise;
                this.isExerciseMode = true;
                
                // Actualizar UI
                this.elements.startBtn.disabled = true;
                this.elements.stopBtn.disabled = false;
                this.elements.resetBtn.disabled = false;
                this.elements.exerciseSelect.disabled = true;
                this.elements.exerciseStatus.textContent = 'Analizando...';
                this.elements.angleDisplay.style.display = 'block';
                
                // Actualizar captura de frames para incluir exercise_type
                this.enableExerciseCapture(selectedExercise);
                
                this.showAlert(`Ejercicio ${selectedExercise} iniciado`, 'success');
            } else {
                this.showAlert(`Error: ${data.error}`, 'error');
            }
            
        } catch (error) {
            console.error('Error starting exercise:', error);
            this.showAlert('Error iniciando ejercicio', 'error');
        }
    }
    
    /**
     * 🛑 Detener ejercicio
     */
    async stopExercise() {
        try {
            const response = await fetch('/exercise/stop', { method: 'POST' });
            const data = await response.json();
            
            if (data.success) {
                this.isExerciseMode = false;
                this.currentExercise = null;
                
                // Actualizar UI
                this.elements.startBtn.disabled = false;
                this.elements.stopBtn.disabled = true;
                this.elements.resetBtn.disabled = true;
                this.elements.exerciseSelect.disabled = false;
                this.elements.exerciseStatus.textContent = 'Detenido';
                this.elements.angleDisplay.style.display = 'none';
                
                // Mostrar estadísticas finales
                const finalStats = data.final_stats;
                this.showAlert(`Ejercicio completado! ${finalStats.repetitions} repeticiones`, 'info');
                
                // Deshabilitar captura de ejercicios
                this.disableExerciseCapture();
            }
            
        } catch (error) {
            console.error('Error stopping exercise:', error);
            this.showAlert('Error deteniendo ejercicio', 'error');
        }
    }
    
    /**
     * 🔄 Reset ejercicio
     */
    async resetExercise() {
        try {
            const response = await fetch('/exercise/reset', { method: 'POST' });
            const data = await response.json();
            
            if (data.success) {
                this.exerciseStats.reps = 0;
                this.elements.repsCounter.textContent = '0';
                this.elements.exerciseStatus.textContent = 'Reseteado';
                this.showAlert('Contador reseteado', 'info');
            }
            
        } catch (error) {
            console.error('Error resetting exercise:', error);
        }
    }
    
    /**
     * 📊 Procesar resultados de ejercicio
     */
    processExerciseResults(exerciseData) {
        if (!exerciseData || !this.isExerciseMode) return;
        
        // Actualizar estadísticas
        this.exerciseStats.reps = exerciseData.reps || 0;
        this.exerciseStats.currentPosition = exerciseData.current_position || 'unknown';
        this.exerciseStats.formFeedback = exerciseData.form_feedback || '';
        
        // Actualizar UI
        this.elements.repsCounter.textContent = this.exerciseStats.reps;
        this.elements.exerciseStatus.textContent = this.exerciseStats.currentPosition.toUpperCase();
        
        // Actualizar feedback de forma
        if (exerciseData.form_feedback) {
            this.elements.formFeedback.textContent = exerciseData.form_feedback;
            this.elements.formFeedback.className = 'form-feedback ' + this.getFeedbackClass(exerciseData.form_feedback);
        }
        
        // Actualizar ángulos si están disponibles
        if (exerciseData.left_arm_angle !== undefined) {
            this.elements.leftArmAngle.textContent = exerciseData.left_arm_angle + '°';
            this.elements.rightArmAngle.textContent = exerciseData.right_arm_angle + '°';
            this.elements.avgAngle.textContent = exerciseData.avg_angle + '°';
        }
    }
    
    /**
     * 🎨 Obtener clase CSS para feedback
     */
    getFeedbackClass(feedback) {
        if (feedback.includes('✅') || feedback.includes('🔥') || feedback.includes('💪')) {
            return 'good';
        } else if (feedback.includes('⚠️')) {
            return 'warning';
        }
        return '';
    }
    
    /**
     * 📝 Obtener descripción del ejercicio
     */
    getExerciseDescription(exercise) {
        const descriptions = {
            pushups: 'Flexiones - Mantén el cuerpo recto',
            pullups: 'Dominadas - Barbilla sobre la barra',
            dips: 'Fondos - Brazos en paralelas'
        };
        return descriptions[exercise] || '';
    }
    
    /**
     * 🔧 Habilitar captura con análisis de ejercicios
     */
    enableExerciseCapture(exerciseType) {
        // Esta función debe integrarse con el sistema existente de captura
        // Modificar la función captureAndProcessFrame para incluir exercise_type
        if (typeof captureAndProcessFrame !== 'undefined') {
            // Guardar referencia al exercise type para usar en captureAndProcessFrame
            window.currentExerciseType = exerciseType;
        }
    }
    
    /**
     * 🔧 Deshabilitar captura de ejercicios
     */
    disableExerciseCapture() {
        window.currentExerciseType = null;
    }
    
    /**
     * 👁️ Mostrar panel de ejercicios
     */
    showExercisePanel() {
        this.elements.exercisePanel.style.display = 'block';
    }
    
    /**
     * 👁️ Ocultar panel de ejercicios
     */
    hideExercisePanel() {
        this.elements.exercisePanel.style.display = 'none';
        if (this.isExerciseMode) {
            this.stopExercise();
        }
    }
    
    /**
     * 💬 Mostrar alerta
     */
    showAlert(message, type = 'info') {
        // Usar el sistema de alertas existente o crear uno básico
        if (typeof showAlert !== 'undefined') {
            showAlert(message, type);
        } else {
            console.log(`${type.toUpperCase()}: ${message}`);
        }
    }
}

// 🚀 Crear instancia global del ExerciseManager
window.exerciseManager = new ExerciseManager();
