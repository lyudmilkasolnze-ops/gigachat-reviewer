import streamlit as st
from reviewer import review_task

st.set_page_config(page_title="AI-ревьюер постановок задач", layout="wide")

if "task_text" not in st.session_state:
    st.session_state.task_text = ""

st.title("🤖 AI-ревьюер постановок задач")
st.markdown("Анализирует задачу и находит критические пробелы для команды разработки Яндекс.Карт")

with st.sidebar:
    st.header("Ввод задачи")
    task_input = st.text_area(
        "Текст задачи:",
        value=st.session_state.task_text,
        height=200,
        placeholder="Например: Ускорить поиск на карте.",
        help="Вставьте текст постановки задачи"
    )
    analyze_button = st.button("🔍 Анализировать", type="primary", use_container_width=True)

    st.markdown("---")
    st.markdown("### Примеры задач")

    if st.button("📝 Сырая задача"):
        st.session_state.task_text = "Ускорить поиск на карте."
        st.rerun()

    if st.button("✅ Gold-задача"):
        st.session_state.task_text = "Добавить кнопку 'Поделиться' в карточку места. Критерий приёмки: ссылка копируется в буфер. Ограничение: только для авторизованных пользователей."
        st.rerun()

    if st.button("⚠️ Противоречие"):
        st.session_state.task_text = "Сделать мгновенный поиск с полной индексацией всех POI мира."
        st.rerun()

if analyze_button and task_input:
    st.session_state.task_text = task_input
    with st.spinner("Анализирую задачу..."):
        result = review_task(task_input)

    st.header("Результат анализа")
    status = result.get("status", "unknown")
    if status == "ready_for_development":
        st.success("✅ **Готово к разработке**")
        st.markdown("Задача описана достаточно полно. Блокёров не найдено.")
    else:
        st.error("⚠️ **Требует уточнений**")
        defects = result.get("defects", [])
        if defects:
            st.markdown(f"### Найдено дефектов: {len(defects)}")
            for i, defect in enumerate(defects, 1):
                severity = defect.get("severity", "unknown")
                icon = "🔴" if severity == "blocker" else ("🟡" if severity == "important" else "🟢")
                with st.expander(f"{icon} Дефект #{i}: {defect.get('category', 'Неизвестно')} [{severity.upper()}]", expanded=(severity == "blocker")):
                    st.markdown(f"**Цитата:** \"{defect.get('quote', '')}\"")
                    st.markdown(f"**Категория:** {defect.get('category', '')}")
                    st.markdown(f"**Критичность:** {severity}")
                    st.markdown(f"**Вопрос:** {defect.get('question', '')}")
        else:
            st.info("Дефекты не найдены.")

    st.markdown("---")
    st.markdown("### 📊 Метрики модели (на тестовом датасете)")
    col1, col2, col3 = st.columns(3)
    col1.metric("Blocker Recall", "86.67%", "Цель: >80%")
    col2.metric("False Positives", "0.00", "Цель: <0.1")
    col3.metric("Noise Ratio", "0.10", "Цель: <1")

elif analyze_button:
    st.warning("Введите текст задачи для анализа.")
else:
    st.info("👈 Нажмите кнопку примера слева, затем '🔍 Анализировать'")