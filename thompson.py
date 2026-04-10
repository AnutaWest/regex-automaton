from automaton import NFA, State
from parser import Node, CharNode, ConcatNode, UnionNode, StarNode
from typing import Dict, Tuple

class ThompsonConstructor:
    """
    Построение НКА по алгоритму Томпсона
    """
    def __init__(self):
        self.state_counter = 0
    
    def new_state(self) -> State:
        """Создает новое состояние с уникальным ID"""
        state = State(self.state_counter)
        self.state_counter += 1
        return state
    
    def build(self, node: Node) -> NFA:
        """
        Строит НКА для узла синтаксического дерева
        """
        if isinstance(node, CharNode):
            return self._build_char(node)
        elif isinstance(node, ConcatNode):
            return self._build_concat(node)
        elif isinstance(node, UnionNode):
            return self._build_union(node)
        elif isinstance(node, StarNode):
            return self._build_star(node)
        else:
            raise ValueError(f"Неизвестный тип узла: {type(node)}")
    
    def _build_char(self, node: CharNode) -> NFA:
        """Строит НКА для одного символа: --> (q0) --a--> (q1)"""
        nfa = NFA()
        
        start = self.new_state()
        accept = self.new_state()
        
        nfa.add_state(start)
        nfa.add_state(accept)
        nfa.add_transition(start, node.char, accept)
        nfa.set_start(start)
        nfa.set_accept(accept)
        
        return nfa
    
    def _build_concat(self, node: ConcatNode) -> NFA:
        """Строит НКА для конкатенации: NFA(left) + NFA(right)"""
        nfa_left = self.build(node.left)
        nfa_right = self.build(node.right)
        
        nfa = NFA()
        
        # Добавляем все состояния
        all_states = nfa_left.states.union(nfa_right.states)
        for state in all_states:
            nfa.add_state(state)
            # СБРАСЫВАЕМ ФЛАГИ старых состояний
            state.is_start = False
            state.is_accept = False
        
        # Добавляем все переходы из левого автомата
        for (from_state, symbol), to_states in nfa_left.transitions.items():
            for to_state in to_states:
                nfa.add_transition(from_state, symbol, to_state)
        
        # Добавляем все переходы из правого автомата
        for (from_state, symbol), to_states in nfa_right.transitions.items():
            for to_state in to_states:
                nfa.add_transition(from_state, symbol, to_state)
        
        # Соединяем ВСЕ допускающие состояния левого с началом правого через λ
        for accept_left in nfa_left.accept_states:
            nfa.add_transition(accept_left, 'λ', nfa_right.start_state)
        
        # Устанавливаем начальное состояние
        nfa.set_start(nfa_left.start_state)
        
        # Устанавливаем допускающие состояния (только правые)
        for accept_right in nfa_right.accept_states:
            nfa.set_accept(accept_right)
        
        return nfa
    
    def _build_union(self, node: UnionNode) -> NFA:
        """Строит НКА для объединения: два параллельных пути"""
        nfa_left = self.build(node.left)
        nfa_right = self.build(node.right)
        
        # Создаем новые начальное и допускающее состояния
        new_start = self.new_state()
        new_accept = self.new_state()
        
        nfa = NFA()
        
        # Добавляем новые состояния
        nfa.add_state(new_start)
        nfa.add_state(new_accept)
        
        # Добавляем все состояния из левого и правого автоматов
        all_states = nfa_left.states.union(nfa_right.states)
        for state in all_states:
            nfa.add_state(state)
            # СБРАСЫВАЕМ ФЛАГИ старых состояний!
            state.is_start = False
            state.is_accept = False
        
        # Добавляем все переходы из левого автомата
        for (from_state, symbol), to_states in nfa_left.transitions.items():
            for to_state in to_states:
                nfa.add_transition(from_state, symbol, to_state)
        
        # Добавляем все переходы из правого автомата
        for (from_state, symbol), to_states in nfa_right.transitions.items():
            for to_state in to_states:
                nfa.add_transition(from_state, symbol, to_state)
        
        # Добавляем λ-переходы от нового начала к началам обоих автоматов
        nfa.add_transition(new_start, 'λ', nfa_left.start_state)
        nfa.add_transition(new_start, 'λ', nfa_right.start_state)
        
        # Добавляем λ-переходы от допускающих состояний к новому допускающему
        for accept_left in nfa_left.accept_states:
            nfa.add_transition(accept_left, 'λ', new_accept)
        for accept_right in nfa_right.accept_states:
            nfa.add_transition(accept_right, 'λ', new_accept)
        
        nfa.set_start(new_start)
        nfa.set_accept(new_accept)
        
        return nfa

    
    def _build_star(self, node: StarNode) -> NFA:
        """Строит НКА для звезды Клини: повторение ноль или более раз"""
        
        nfa_child = self.build(node.child)
        
        # Создаем новые начальное и допускающее состояния
        new_start = self.new_state()
        new_accept = self.new_state()
        
        nfa = NFA()
        
        # Добавляем новые состояния
        nfa.add_state(new_start)
        nfa.add_state(new_accept)
        
        # Добавляем все состояния из дочернего автомата
        for state in nfa_child.states:
            nfa.add_state(state)
            # Сбрасываем флаги (у вас уже есть)
            state.is_start = False
            state.is_accept = False
        
        # Добавляем все переходы из дочернего автомата
        for (from_state, symbol), to_states in nfa_child.transitions.items():
            for to_state in to_states:
                nfa.add_transition(from_state, symbol, to_state)
        
        # КЛЮЧЕВЫЕ ПЕРЕХОДЫ для звезды Клини:
        
        # 1. Из нового начала можно сразу перейти в новый конец (ноль повторений)
        nfa.add_transition(new_start, 'λ', new_accept)
        
        # 2. Из нового начала можно перейти в начало дочернего (первое повторение)
        nfa.add_transition(new_start, 'λ', nfa_child.start_state)
        
        # 3. Из КАЖДОГО допускающего состояния дочернего:
        for accept_child in nfa_child.accept_states:
            # 3a. Можно вернуться к началу дочернего (ещё одно повторение)
            nfa.add_transition(accept_child, 'λ', nfa_child.start_state)
            # 3b. Можно выйти в новый конец (завершить повторения)
            nfa.add_transition(accept_child, 'λ', new_accept)
        
        nfa.set_start(new_start)
        nfa.set_accept(new_accept)
        return nfa