import graphviz
from automaton import NFA, DFA, State
from typing import Set, Dict, List, Tuple, Optional

def state_label(state_id: int) -> str:
    """Возвращает метку состояния в формате q0, q1, q2..."""
    return f"q{state_id}"

def visualize_nfa(nfa: NFA, title: str = "НКА") -> graphviz.Digraph:
    """
    Визуализирует НКА с помощью graphviz
    Состояния: q0, q1, q2...
    Начальное: стрелка от невидимой точки
    Конечное: двойной кружок
    """
    dot = graphviz.Digraph(name=title)
    dot.attr(rankdir='LR')  # Слева направо
    
    # Добавляем невидимый стартовый узел (ТОЛЬКО ОДИН!)
    dot.node('start', '', shape='point', width='0.1', height='0.1')
    
    # Множество для отслеживания, к каким состояниям уже добавили стрелку
    start_connected = False
    
    # Добавляем все состояния
    for state in nfa.states:
        label = state_label(state.id)
        
        # Определяем форму узла
        if state.is_accept:
            # Конечное состояние - двойной кружок
            dot.node(label, label, shape='doublecircle')
        else:
            # Обычное состояние - круг
            dot.node(label, label, shape='circle')
        
        # Если это начальное состояние - соединяем со стартовой точкой
        if state.is_start and not start_connected:
            dot.edge('start', label)
            start_connected = True
    
    # Добавляем все переходы
    for (from_state, symbol), to_states in nfa.transitions.items():
        from_label = state_label(from_state.id)
        for to_state in to_states:
            to_label = state_label(to_state.id)
            label = 'λ' if symbol == 'λ' else symbol
            dot.edge(from_label, to_label, label=label)
    
    return dot

def visualize_dfa(dfa: DFA, title: str = "ДКА") -> graphviz.Digraph:
    """
    Визуализирует ДКА с помощью graphviz
    """
    dot = graphviz.Digraph(name=title)
    dot.attr(rankdir='LR')
    
    # Невидимый стартовый узел
    dot.node('start', '', shape='point', width='0.1', height='0.1')
    
    start_connected = False
    
    # Добавляем все состояния
    for state in dfa.states:
        label = state_label(state.id)
        
        if state.is_accept:
            dot.node(label, label, shape='doublecircle')
        else:
            dot.node(label, label, shape='circle')
        
        if state.is_start and not start_connected:
            dot.edge('start', label)
            start_connected = True
    
    # Добавляем все переходы
    for (from_state, symbol), to_state in dfa.transitions.items():
        dot.edge(
            state_label(from_state.id), 
            state_label(to_state.id), 
            label=symbol
        )
    
    return dot
def visualize_dfa(dfa: DFA, title: str = "ДКА") -> graphviz.Digraph:
    """
    Визуализирует ДКА с помощью graphviz
    """
    dot = graphviz.Digraph(name=title)
    dot.attr(rankdir='LR')
    
    # Невидимый стартовый узел
    dot.node('start', '', shape='point', width='0.1', height='0.1')
    
    start_connected = False
    
    # Добавляем все состояния
    for state in dfa.states:
        label = state_label(state.id)
        
        if state.is_accept:
            dot.node(label, label, shape='doublecircle')
        else:
            dot.node(label, label, shape='circle')
        
        if state.is_start and not start_connected:
            dot.edge('start', label)
            start_connected = True
    
    # Добавляем все переходы
    for (from_state, symbol), to_state in dfa.transitions.items():
        dot.edge(
            state_label(from_state.id), 
            state_label(to_state.id), 
            label=symbol
        )
    
    return dot