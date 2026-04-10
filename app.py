import streamlit as st
import graphviz
from parser import Parser
from automaton import NFA, DFA, State
from thompson import ThompsonConstructor
from visualize import visualize_nfa, visualize_dfa
from determinize import Determinizer

st.set_page_config(
    page_title="Автоматы из регулярных выражений",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Построение автоматов по регулярному выражению")
st.markdown("---")

# Боковая панель с информацией
with st.sidebar:
    st.header("📘 О программе")
    st.info(
        """
        Данное приложение позволяет:
        1. Построить синтаксическое дерево регулярного выражения
        2. Построить НКА (алгоритм Томпсона)
        3. Детерминизировать НКА в ДКА
        4. Минимизировать ДКА
        
        **Формат регулярных выражений:**
        - `a`, `b`, `c` — символы
        - `(a+b)` — объединение
        - `ab` — конкатенация
        - `a*` — звезда Клини
        """
    )
    
    st.header("⚙️ Настройки")
    show_tree = st.checkbox("Показать дерево разбора", True)

# Основная область
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📝 Входные данные")
    
    # Примеры для выбора
    example = st.selectbox(
        "Выберите пример или введите своё выражение:",
        ["(a+b)*abb", "a(b+c)*", "(aa+bb)*", "(a+b)*", "a*", "ab*"]
    )
    
    regex = st.text_input("Регулярное выражение:", value=example)
    
    if st.button("🚀 Построить автоматы", type="primary"):
        try:
            # Парсинг
            parser = Parser(regex)
            tree = parser.parse()
            
            # Сохраняем в сессию
            st.session_state['tree'] = tree
            st.session_state['regex'] = regex
            st.session_state['parsed'] = True
            
            st.success(f"✓ Выражение успешно разобрано")
            
        except Exception as e:
            st.error(f"Ошибка в выражении: {e}")
            st.session_state['parsed'] = False

with col2:
    st.subheader("📊 Результаты")
    
    if st.session_state.get('parsed', False):
        st.write(f"**Выражение:** `{st.session_state['regex']}`")
        
        if show_tree:
            st.write("**Дерево разбора:**")
            st.code(str(st.session_state['tree']))
    else:
        st.info("👈 Введите выражение и нажмите кнопку")

# Нижняя панель для будущих автоматов
st.markdown("---")
st.subheader("🔄 Этапы преобразования")

if st.session_state.get('parsed', False):
    # Создаем вкладки
    tab1, tab2, tab3, tab4 = st.tabs(["🌲 Дерево", "⚡ НКА", "🎯 ДКА", "📉 Минимизированный"])
    
    with tab1:
        st.write("Синтаксическое дерево:")
        st.code(str(st.session_state['tree']))
    
# В app.py, вкладка с НКА:
    with tab2:
        st.subheader("⚡ Недетерминированный конечный автомат (НКА)")
    
    # Создаем НКА
        constructor = ThompsonConstructor()
        nfa = constructor.build(st.session_state['tree'])
        st.session_state['nfa'] = nfa
    
    # Показываем информацию об автомате
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Состояний", len(nfa.states))
        with col2:
            st.metric("Переходов", sum(len(t) for t in nfa.transitions.values()))
        with col3:
            st.metric("Символов", len(nfa.alphabet))
    
    # Визуализируем
        dot = visualize_nfa(nfa)
        st.graphviz_chart(dot.source)
    
        with st.expander("Показать детали"):
            st.code(str(nfa))

            
    
    with tab3:
        st.subheader("🎯 Детерминированный конечный автомат (ДКА)")
        
        if 'nfa' in st.session_state:
            
            determinizer = Determinizer()
            dfa = determinizer.determinize(st.session_state['nfa'])
            st.session_state['dfa'] = dfa
            
            # Показываем информацию об автомате
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Состояний", len(dfa.states))
            with col2:
                st.metric("Переходов", len(dfa.transitions))
            with col3:
                st.metric("Символов", len(dfa.alphabet))
            
            # Визуализируем
            dot = visualize_dfa(dfa)
            st.graphviz_chart(dot.source)
            
            with st.expander("Показать детали преобразования"):
                st.write("**Алгоритм построения подмножеств:**")
                st.info("""
                Каждое состояние ДКА соответствует МНОЖЕСТВУ состояний НКА.
                Например, состояние q0 в ДКА может означать {1,2,3} в НКА.
                """)
                st.code(str(dfa))
        else:
            st.info("Сначала постройте НКА")
    
    with tab4:
        st.subheader("📉 Минимизированный ДКА")
        
        if 'dfa' in st.session_state:
            from minimize import Minimizer
            
            dfa = st.session_state['dfa']
            
            st.write("### 🔍 Исходный ДКА")
            st.write(f"Состояний: {len(dfa.states)}")
            
            minimizer = Minimizer()
            min_dfa = minimizer.minimize(dfa)
            st.session_state['min_dfa'] = min_dfa
            
            st.write("### ✅ Минимизированный ДКА")
            
            # Показываем информацию об автомате
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Состояний", len(min_dfa.states), delta=len(dfa.states) - len(min_dfa.states))
            with col2:
                st.metric("Переходов", len(min_dfa.transitions))
            with col3:
                st.metric("Символов", len(min_dfa.alphabet))
            
            # Визуализируем
            dot = visualize_dfa(min_dfa, "Минимизированный ДКА")
            st.graphviz_chart(dot.source)
            
            with st.expander("Показать детали минимизации"):
                st.info("""
                **Алгоритм Хопкрофта:**
                1. Начальное разбиение: допускающие / недопускающие состояния
                2. Итеративно разбиваем классы по символам
                3. Склеиваем неразличимые состояния
                """)
                st.code(str(min_dfa))
        else:
            st.info("Сначала постройте ДКА")
else:
    st.info("Введите регулярное выражение для начала работы")