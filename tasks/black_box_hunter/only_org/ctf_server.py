"""
CTF Black Box Server - Детерминированная версия
"""

import pickle
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify, render_template_string
import os
import time
from datetime import datetime
import secrets
from functools import wraps
import threading
import importlib.util
import sys

app = Flask(__name__)

# ============================================================================
# КОНФИГУРАЦИЯ
# ============================================================================

class Config:
    BLACK_BOX_PKL = 'black_box.pkl'
    BLACK_BOX_PYC = 'black_box_core.pyc'
    FLAG = "MIPT{hunter_aboba_brut_sosiski_y5g16_t}" # Мб надо куда-то запрятать хз
    REWARD_THRESHOLD = 1500
    MAX_FILE_SIZE = 2 * 1024 * 1024
    MAX_STEPS = 600
    MIN_STEPS = 400
    RATE_LIMIT = 10
    COOLDOWN_MINUTES = 5
    UPLOAD_FOLDER = 'uploads'
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

config = Config()

# ============================================================================
# ЗАЩИТА ОТ DDOS
# ============================================================================

class RateLimiter:
    def __init__(self):
        self.requests = {}
        self.blocked = {}
        self.lock = threading.Lock()
    
    def is_allowed(self, ip):
        with self.lock:
            now = time.time()
            if ip in self.blocked:
                if now < self.blocked[ip]:
                    return False
                del self.blocked[ip]
            if ip in self.requests:
                self.requests[ip] = [t for t in self.requests[ip] if now - t < 60]
            else:
                self.requests[ip] = []
            if len(self.requests[ip]) >= config.RATE_LIMIT:
                self.blocked[ip] = now + config.COOLDOWN_MINUTES * 60
                del self.requests[ip]
                return False
            self.requests[ip].append(now)
            return True

rate_limiter = RateLimiter()

def rate_limit(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        ip = request.remote_addr
        if ip in ['127.0.0.1', '::1']:
            return f(*args, **kwargs)
        if not rate_limiter.is_allowed(ip):
            return jsonify({'error': 'Rate limit exceeded'}), 429
        return f(*args, **kwargs)
    return decorated

# ============================================================================
# ЗАГЛУШКА ДЛЯ PICKLE
# ============================================================================

class SecretBlackBox:
    pass

sys.modules['__main__'].SecretBlackBox = SecretBlackBox

# ============================================================================
# BLACK BOX
# ============================================================================

class BlackBox:
    def __init__(self):
        self.core = self._load_core()
        self.data = self._load_data()
        self.reset()
    
    def _load_core(self):
        spec = importlib.util.spec_from_file_location("black_box_core", config.BLACK_BOX_PYC)
        core = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(core)
        print("✅ Ядро загружено")
        return core
    
    def _load_data(self):
        with open(config.BLACK_BOX_PKL, 'rb') as f:
            data = pickle.load(f)
        print("✅ Данные загружены")
        return data
    
    def reset(self):
        """Сброс состояния"""
        self.state = (
            self.data.n_states,
            self.data.change_interval,
            self.data.noise_level,
            self.data.optima,
            self.data.sigmas,
            0,  # call_count
            42,  # seed
            self.data.state_sequence  # детерминированная последовательность
        )
        print("🔄 Black box сброшен")
    
    def call(self, params):
        params = np.asarray(params).flatten()
        if np.any(params < -5) or np.any(params > 5):
            raise ValueError(f"Параметры вне [-5, 5]: {params}")
        result, self.state = self.core.black_box_core(params, self.state)
        return result

# Создаем глобальный экземпляр
black_box = BlackBox()

# ============================================================================
# ВАЛИДАЦИЯ CSV
# ============================================================================

def validate_csv(file_path):
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        return False, f"Не удалось прочитать CSV: {e}"
    
    required = ['step', 'param1', 'param2', 'param3']
    for col in required:
        if col not in df.columns:
            return False, f"Отсутствует колонка: {col}"
    
    if len(df) < config.MIN_STEPS or len(df) > config.MAX_STEPS:
        return False, f"Количество шагов должно быть от {config.MIN_STEPS} до {config.MAX_STEPS}"
    
    if not (df['step'] == range(len(df))).all():
        return False, "Колонка step должна быть 0,1,2,..."
    
    for col in ['param1', 'param2', 'param3']:
        if df[col].min() < -5.1 or df[col].max() > 5.1:
            return False, f"Параметры в {col} должны быть в [-5, 5]"
    
    return True, df

# ============================================================================
# HTML СТРАНИЦА
# ============================================================================

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>CTF Black Box Challenge</title>
    <meta charset="utf-8">
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; background: #f5f5f5; }
        .container { background: white; padding: 30px; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        h1 { color: #333; text-align: center; }
        .info { background: #e8f4fd; padding: 15px; border-radius: 5px; margin: 20px 0; }
        .info h3 { margin-top: 0; color: #0066cc; }
        .upload-form { text-align: center; margin: 30px 0; }
        .file-input { padding: 10px; border: 2px dashed #ccc; width: 100%; box-sizing: border-box; }
        .btn { background: #28a745; color: white; border: none; padding: 12px 30px; font-size: 16px; border-radius: 5px; cursor: pointer; }
        .btn:hover { background: #218838; }
        .result { margin: 20px 0; padding: 15px; border-radius: 5px; display: none; }
        .success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        .warning { background: #fff3cd; color: #856404; border: 1px solid #ffeeba; }
        .flag { font-family: monospace; font-size: 18px; background: #333; color: #0f0; padding: 10px; border-radius: 5px; text-align: center; }
        .stats { font-size: 14px; color: #666; margin-top: 30px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 CTF Black Box Challenge</h1>
        
        <div class="info">
            <h3>📋 Правила:</h3>
            <ul>
                <li>Загрузите CSV файл с параметрами для black box</li>
                <li>Файл должен содержать колонки: <code>step, param1, param2, param3</code></li>
                <li>Шаги: от 0 до 499 (всего 500 шагов)</li>
                <li>Параметры должны быть в диапазоне [-5, 5]</li>
                <li>Флаг появится если суммарный reward > 1500</li>
                <li>Лимит: 10 запросов в минуту с одного IP</li>
            </ul>
        </div>
        
        <div class="upload-form">
            <form id="uploadForm" enctype="multipart/form-data">
                <input type="file" name="file" accept=".csv" class="file-input" required>
                <br><br>
                <button type="submit" class="btn">🚀 Отправить на проверку</button>
            </form>
        </div>
        
        <div id="result" class="result"></div>
        
        <div class="stats">
            <p>⚡ Threshold: {{ threshold }} | ⏱️ Rate limit: {{ rate_limit }}/min</p>
        </div>
    </div>
    
    <script>
        document.getElementById('uploadForm').onsubmit = async function(e) {
            e.preventDefault();
            const formData = new FormData();
            formData.append('file', document.querySelector('input[type=file]').files[0]);
            const resultDiv = document.getElementById('result');
            resultDiv.style.display = 'block';
            resultDiv.className = 'result warning';
            resultDiv.innerHTML = '⏳ Проверка...';
            
            try {
                const response = await fetch('/check', { method: 'POST', body: formData });
                const data = await response.json();
                
                if (response.ok) {
                    if (data.flag) {
                        resultDiv.className = 'result success';
                        resultDiv.innerHTML = `
                            <h3>🎉 ПОБЕДА!</h3>
                            <p>Суммарный reward: ${data.total_reward.toFixed(2)}</p>
                            <div class="flag">${data.flag}</div>
                        `;
                    } else {
                        resultDiv.className = 'result error';
                        resultDiv.innerHTML = `
                            <h3>😕 Недостаточно очков</h3>
                            <p>Суммарный reward: ${data.total_reward.toFixed(2)}</p>
                            <p>Нужно: > 1500</p>
                            <p>${data.message || ''}</p>
                        `;
                    }
                } else {
                    resultDiv.className = 'result error';
                    resultDiv.innerHTML = `<h3>❌ Ошибка</h3><p>${data.error}</p>`;
                }
            } catch (error) {
                resultDiv.className = 'result error';
                resultDiv.innerHTML = `<h3>❌ Ошибка соединения</h3><p>${error}</p>`;
            }
        };
    </script>
</body>
</html>
"""

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/')
def index():
    return render_template_string(
        HTML_TEMPLATE,
        threshold=config.REWARD_THRESHOLD,
        rate_limit=config.RATE_LIMIT
    )

@app.route('/check', methods=['POST'])
@rate_limit
def check_solution():
    if 'file' not in request.files:
        return jsonify({'error': 'Файл не найден'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Имя файла пустое'}), 400
    
    if not file.filename.endswith('.csv'):
        return jsonify({'error': 'Файл должен быть в формате CSV'}), 400
    
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    
    if size > config.MAX_FILE_SIZE:
        return jsonify({'error': f'Файл слишком большой (макс {config.MAX_FILE_SIZE/1024/1024} MB)'}), 400
    
    temp_filename = f"temp_{secrets.token_hex(8)}_{int(time.time())}.csv"
    temp_path = os.path.join(config.UPLOAD_FOLDER, temp_filename)
    file.save(temp_path)
    
    try:
        valid, result = validate_csv(temp_path)
        if not valid:
            return jsonify({'error': result}), 400
        
        df = result
        
        black_box.reset()
        total_reward = 0
        results = []
        
        for _, row in df.iterrows():
            params = [row['param1'], row['param2'], row['param3']]
            reward = black_box.call(params)
            total_reward += reward
            results.append({'step': int(row['step']), 'reward': float(reward)})
        
        if total_reward > config.REWARD_THRESHOLD:
            success_dir = os.path.join(config.UPLOAD_FOLDER, 'solutions')
            os.makedirs(success_dir, exist_ok=True)
            success_path = os.path.join(success_dir, f"solution_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{secrets.token_hex(4)}.csv")
            df.to_csv(success_path, index=False)
            
            return jsonify({
                'success': True,
                'total_reward': float(total_reward),
                'flag': config.FLAG,
                'message': 'Поздравляем! Вы получили флаг!'
            })
        else:
            return jsonify({
                'success': False,
                'total_reward': float(total_reward),
                'flag': None,
                'message': f'Нужно еще {config.REWARD_THRESHOLD - total_reward:.2f} очков'
            })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
    finally:
        try:
            os.remove(temp_path)
        except:
            pass

@app.route('/stats')
def stats():
    return jsonify({
        'threshold': config.REWARD_THRESHOLD,
        'max_steps': config.MAX_STEPS,
        'min_steps': config.MIN_STEPS,
        'rate_limit': f"{config.RATE_LIMIT}/minute",
        'server_time': datetime.now().isoformat()
    })

@app.route('/reset', methods=['POST'])
def reset_black_box():
    if request.remote_addr not in ['127.0.0.1', '::1']:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    black_box.reset()
    return jsonify({'message': 'Black box сброшен'})

@app.route('/health')
def health():
    return jsonify({
        'status': 'ok',
        'black_box': 'loaded',
        'core': 'loaded'
    })

# ============================================================================
# ЗАПУСК
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🎯 CTF BLACK BOX SERVER")
    print("="*70)
    print(f"\n📊 Настройки:")
    print(f"  - Порог: {config.REWARD_THRESHOLD}")
    print(f"  - Флаг: {config.FLAG}")
    print(f"  - Rate limit: {config.RATE_LIMIT}/минута")
    print(f"\n📁 Файлы:")
    print(f"  - black_box.pkl: {os.path.exists(config.BLACK_BOX_PKL)}")
    print(f"  - black_box_core.pyc: {os.path.exists(config.BLACK_BOX_PYC)}")
    print(f"\n🚀 Сервер запущен: http://localhost:5000")
    print("="*70)
    
    app.run(host='0.0.0.0', port=5000, debug=False)