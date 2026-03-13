import numpy as np

def black_box_core(params, hidden_state):
    """
    Детерминированное ядро черного ящика
    """
    params = np.asarray(params).flatten()
    
    # Распаковываем состояние (теперь с state_sequence)
    n_states, change_interval, noise_level, optima, sigmas, call_count, seed, state_sequence = hidden_state
    
    # ИСПОЛЬЗУЕМ ДЕТЕРМИНИРОВАННУЮ ПОСЛЕДОВАТЕЛЬНОСТЬ
    current_state = state_sequence[call_count] if call_count < len(state_sequence) else 0
    
    # Вычисление
    diff = params - optima[current_state]
    weighted = np.sum((diff / sigmas[current_state])**2)
    result = 10.0 * np.exp(-0.5 * weighted)
    
    # Шум (детерминированный)
    rng = np.random.RandomState((seed + call_count + 1000) % (2**32))
    noisy = result + rng.normal(0, noise_level)
    
    call_count += 1
    
    # Новое состояние
    new_state = (n_states, change_interval, noise_level, optima, sigmas, 
                 call_count, seed, state_sequence)
    
    return noisy, new_state