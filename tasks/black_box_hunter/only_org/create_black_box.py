import numpy as np
import pickle
import json
import py_compile
import os

class SecretBlackBox:
    """
    Детерминированная реализация черного ящика
    """
    
    def __init__(self, seed=42):
        # Параметры распределения
        self.n_states = 5
        self.change_interval = 37
        self.noise_level = 0.1
        self.seed = seed
        
        # Генерируем секретные данные
        init_rng = np.random.RandomState(seed)
        self.optima = init_rng.uniform(-4, 4, size=(self.n_states, 3))
        self.sigmas = init_rng.uniform(1.0, 2.0, size=(self.n_states, 3))
        
        # Генерируем детерминированную последовательность состояний
        self.state_sequence = self._generate_state_sequence(seed)
        
        # Состояние
        self.current_state = 0
        self.call_count = 0
        self.history = []
    
    def _generate_state_sequence(self, seed, max_steps=1000):
        """Генерирует детерминированную последовательность состояний"""
        seq_rng = np.random.RandomState(seed)
        sequence = []
        current_state = 0
        
        for step in range(max_steps):
            if step > 0 and step % self.change_interval == 0:
                possible = [s for s in range(self.n_states) if s != current_state]
                current_state = seq_rng.choice(possible)
            sequence.append(current_state)
        
        return sequence
    
    def _function(self, params, state):
        """Внутренняя функция вычисления"""
        diff = params - self.optima[state]
        weighted_dist = np.sum((diff / self.sigmas[state])**2)
        return 10 * np.exp(-0.5 * weighted_dist)
    
    def call(self, params):
        """Публичный метод - его будет вызывать участник"""
        params = np.asarray(params).flatten()
        
        # ИСПОЛЬЗУЕМ ДЕТЕРМИНИРОВАННУЮ ПОСЛЕДОВАТЕЛЬНОСТЬ
        self.current_state = self.state_sequence[self.call_count]
        
        # Вычисление
        true_value = self._function(params, self.current_state)
        
        # Шум (детерминированный)
        rng = np.random.RandomState(self.seed + self.call_count + 1000)
        noisy_value = true_value + rng.normal(0, self.noise_level)
        
        # Сохраняем историю
        self.history.append({
            'params': params.tolist(),
            'true_value': true_value,
            'noisy_value': noisy_value,
            'state': self.current_state,
            'step': self.call_count
        })
        
        self.call_count += 1
        return noisy_value
    
    def get_hidden_state(self):
        """Возвращает скрытое состояние для ядра"""
        return (
            self.n_states,
            self.change_interval,
            self.noise_level,
            self.optima,
            self.sigmas,
            self.call_count,
            self.seed,
            self.state_sequence
        )
    
    def get_params(self):
        """Для сохранения параметров (только организатору)"""
        return {
            'n_states': self.n_states,
            'change_interval': self.change_interval,
            'noise_level': self.noise_level,
            'optima': self.optima.tolist(),
            'sigmas': self.sigmas.tolist(),
            'seed': self.seed,
            'state_sequence': [int(s) for s in self.state_sequence[:500]]
        }


# Создаем black box
bb = SecretBlackBox(seed=42)

# Сохраняем параметры для себя
with open('secret_params.json', 'w') as f:
    json.dump(bb.get_params(), f, indent=2)

# Сохраняем black box в pickle
with open('new_ctf/black_box.pkl', 'wb') as f:
    pickle.dump(bb, f)

print("✅ Black box создан и сохранен в black_box.pkl")
print("📊 Параметры сохранены в secret_params.json")
print(f"\n📈 Первые 10 состояний: {bb.state_sequence[:10]}")