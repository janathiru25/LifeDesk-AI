
import streamlit as st
import ollama
from pathlib import Path
from datetime import datetime, date

from core.rag_engine import (
    add_pdf_to_vector_store,
    search_documents,
    get_indexed_documents
)

from database.db_manager import (
    add_task,
    get_all_tasks,
    complete_task,
    delete_task,
    get_task_statistics as get_database_task_statistics
)

from core.mcp_client import call_mcp_tool, get_mcp_tools

from core.mcp_assistant import handle_task_request

from core.planner import (
    get_daily_plan,
    generate_daily_recommendations,
    get_planner_summary
)

# =========================================================
# 1. APPLICATION CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="LifeDesk AI",
    page_icon="L",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
UPLOAD_DIR = BASE_DIR / "uploaded_documents"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

CSS_FILE = ASSETS_DIR / "style.css"

OLLAMA_HOST = "http://localhost:11434"
MODEL_NAME = "qwen3:0.6b"


# =========================================================
# 2. LOAD CUSTOM CSS
# =========================================================

def load_css():
    if CSS_FILE.exists():
        css = CSS_FILE.read_text(encoding="utf-8")
        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )
    else:
        st.error("style.css was not found inside the assets folder.")


load_css()


# =========================================================
# 3. SESSION STATE
# =========================================================

if "page" not in st.session_state:
    st.session_state.page = "Overview"

if "messages" not in st.session_state:
    st.session_state.messages = []


# =========================================================
# 4. OLLAMA CONNECTION
# =========================================================

@st.cache_resource
def get_ollama_client():
    return ollama.Client(host=OLLAMA_HOST)


def check_ollama():
    try:
        get_ollama_client().list()
        return True
    except Exception:
        return False


def generate_ai_response(messages):
    try:
        response = get_ollama_client().chat(
            model=MODEL_NAME,
            messages=messages
        )
        return response.message.content
    except Exception as error:
        return f"AI connection error: {error}"


ollama_online = check_ollama()


# =========================================================
# 5. DASHBOARD DATA
# =========================================================

def get_document_count():
    return len(list(UPLOAD_DIR.glob("*.pdf")))


def get_task_statistics():
    statistics = get_database_task_statistics()
    tasks = get_all_tasks()

    today = sum(
        1 for task in tasks
        if task["due_date"] == str(date.today())
        and task["status"] == "Pending"
    )

    return (
        statistics["pending"],
        statistics["completed"],
        today
    )


# =========================================================
# 6. SIDEBAR NAVIGATION
# =========================================================

NAVIGATION = [
    ("⌂", "Overview"),
    ("◯", "AI Assistant"),
    ("▤", "My Documents"),
    ("✓", "Task Manager"),
    ("▣", "Daily Planner"),
    ("▦", "MCP Tools"),
    ("⚙", "Settings")
]

with st.sidebar:

    st.markdown(
        '<div class="sidebar-brand">'
        '<div class="sidebar-brand-symbol">◇</div>'
        '<div class="sidebar-brand-name">LifeDesk AI</div>'
        '<div class="sidebar-brand-description">'
        'Your Personal<br>Productivity Workspace'
        '</div></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-divider"></div>',
        unsafe_allow_html=True
    )

    for icon, page_name in NAVIGATION:

        is_active = st.session_state.page == page_name

        if st.button(
            f"{icon}     {page_name}",
            key=f"sidebar_{page_name}",
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):
            st.session_state.page = page_name
            st.rerun()

    st.markdown(
        '<div class="sidebar-divider"></div>',
        unsafe_allow_html=True
    )

    if ollama_online:
        status_html = (
            '<div class="sidebar-system-status">'
            '<span class="online">●</span> AI System Online'
            '<br>Qwen3:0.6b'
            '</div>'
        )
    else:
        status_html = (
            '<div class="sidebar-system-status">'
            '<span class="offline">●</span> AI System Offline'
            '<br>Check Ollama'
            '</div>'
        )

    st.markdown(status_html, unsafe_allow_html=True)


# =========================================================
# 7. REUSABLE HERO
# =========================================================

def show_hero(label, title, description):
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-label">{label}</div>
            <h1>{title}</h1>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True
    )



# =========================================================
# 8. OVERVIEW DASHBOARD
# =========================================================

if st.session_state.page == "Overview":

    # -----------------------------------------------------
    # 1. COLLECT REAL APPLICATION DATA
    # -----------------------------------------------------

    document_total = get_document_count()
    pending, completed, today = get_task_statistics()

    all_tasks = get_all_tasks()

    try:
        indexed_documents = get_indexed_documents()
    except Exception:
        indexed_documents = []

    indexed_total = len(indexed_documents)

    total_tasks = pending + completed

    completion_rate = (
        round((completed / total_tasks) * 100)
        if total_tasks > 0 else 0
    )

    today_string = str(date.today())

    overdue_tasks = [
        task for task in all_tasks
        if task.get("status", "").lower() == "pending"
        and task.get("due_date")
        and task["due_date"] < today_string
    ]

    overdue_total = len(overdue_tasks)

    # Sort recent tasks by creation date.
    recent_tasks = sorted(
        all_tasks,
        key=lambda task: task.get("created_at", ""),
        reverse=True
    )[:5]

    # -----------------------------------------------------
    # 2. HERO SECTION
    # -----------------------------------------------------

    show_hero(
        "WELCOME TO LIFEDESK AI",
        "Your Intelligent<br>Productivity Partner",
        "Work smarter, stay organized, and get things done "
        "with the power of local AI."
    )

    # -----------------------------------------------------
    # 3. MAIN METRIC CARDS
    # -----------------------------------------------------

    metric_columns = st.columns(4)

    metric_data = [
        (
            "▤",
            "Total Documents",
            document_total,
            f"{indexed_total} indexed in knowledge base",
            "olive-icon"
        ),
        (
            "✓",
            "Pending Tasks",
            pending,
            "Tasks to complete",
            "taupe-icon"
        ),
        (
            "▣",
            "Today's Plan",
            today,
            f"{overdue_total} overdue tasks",
            "terracotta-icon"
        ),
        (
            "◷",
            "AI Uptime",
            "Online" if ollama_online else "Offline",
            "Ready to help" if ollama_online else "Check Ollama",
            "olive-icon"
        )
    ]

    for column, item in zip(metric_columns, metric_data):

        icon, label, value, description, icon_class = item

        with column:

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-inner">
                        <div class="metric-icon {icon_class}">
                            {icon}
                        </div>
                        <div>
                            <div class="metric-label">{label}</div>
                            <div class="metric-number">{value}</div>
                            <div class="metric-description">
                                {description}
                            </div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")

    # -----------------------------------------------------
    # 4. PRODUCTIVITY ANALYTICS
    # -----------------------------------------------------

    st.subheader("Productivity Analytics")

    analytics_left, analytics_right = st.columns(2)

    with analytics_left:

        with st.container(border=True):

            st.markdown("### Task Completion")

            st.metric(
                "Completion Rate",
                f"{completion_rate}%"
            )

            st.progress(completion_rate / 100)

            st.caption(
                f"{completed} completed out of "
                f"{total_tasks} total tasks."
            )

            chart_data = {
                "Status": ["Completed", "Pending"],
                "Tasks": [completed, pending]
            }

            st.bar_chart(
                chart_data,
                x="Status",
                y="Tasks",
                color="#82916A"
            )

    with analytics_right:

        with st.container(border=True):

            st.markdown("### Task Overview")

            st.metric("Total Tasks", total_tasks)

            task_col1, task_col2 = st.columns(2)

            with task_col1:
                st.metric("Pending", pending)

            with task_col2:
                st.metric("Completed", completed)

            st.divider()

            st.metric(
                "Overdue Tasks",
                overdue_total
            )

            if overdue_total:
                st.warning(
                    "You have tasks that need attention."
                )
            else:
                st.success(
                    "No overdue pending tasks."
                )

    st.write("")

    # -----------------------------------------------------
    # 5. DOCUMENT ANALYTICS
    # -----------------------------------------------------

    st.subheader("Knowledge Library")

    doc_col1, doc_col2 = st.columns(2)

    with doc_col1:

        with st.container(border=True):

            st.markdown("### Document Storage")

            st.metric(
                "Uploaded Documents",
                document_total
            )

            st.caption(
                "Documents available in your upload library."
            )

    with doc_col2:

        with st.container(border=True):

            st.markdown("### Indexed Documents")

            st.metric(
                "Indexed PDFs",
                indexed_total
            )

            st.caption(
                "Documents available in your RAG knowledge base."
            )

    # -----------------------------------------------------
    # 6. INDEXED DOCUMENT LIST
    # -----------------------------------------------------

    st.subheader("Your Knowledge Base")

    if indexed_documents:

        for document in indexed_documents:

            st.markdown(
                f"- **{document}**"
            )

    else:
        st.info(
            "No indexed documents yet. "
            "Upload and index a PDF from My Documents."
        )

    st.write("")

    # -----------------------------------------------------
    # 7. RECENT TASK ACTIVITY
    # -----------------------------------------------------

    st.subheader("Recent Task Activity")

    if recent_tasks:

        for task in recent_tasks:

            with st.container(border=True):

                activity_col1, activity_col2 = st.columns([4, 1])

                with activity_col1:

                    st.markdown(
                        f"**{task['title']}**"
                    )

                    st.caption(
                        f"Task ID: {task['id']} | "
                        f"Priority: {task['priority']} | "
                        f"Due: {task.get('due_date') or 'No deadline'}"
                    )

                with activity_col2:

                    if task["status"].lower() == "completed":
                        st.success("Completed")
                    else:
                        st.warning("Pending")

    else:
        st.info(
            "No task activity yet. Create your first task "
            "from the Task Manager."
        )

    st.write("")

    # -----------------------------------------------------
    # 8. WORKSPACE OVERVIEW
    # -----------------------------------------------------

    left_column, right_column = st.columns([1.08, 0.92])

    with left_column:

        st.markdown(
            """
            <div class="content-card">
                <h2>Workspace Overview</h2>
                <div class="content-description">
                    Your documents, tasks and AI activity at a glance.
                </div>
            """,
            unsafe_allow_html=True
        )

        services = [
            (
                "▤",
                "AI Assistant",
                "Chat with your local AI model.",
                "Available" if ollama_online else "Offline"
            ),
            (
                "▧",
                "Knowledge Library",
                "Manage and search your documents.",
                "Ready"
            ),
            (
                "✓",
                "Task Manager",
                "Track your daily tasks.",
                "Active"
            ),
            (
                "▣",
                "Daily Planner",
                "Plan your day efficiently.",
                "Ready"
            ),
            (
                "⌘",
                "MCP Integration",
                "Connect AI with task management tools.",
                "Active"
            )
        ]

        for icon, title, subtitle, status in services:

            status_class = (
                "status-offline"
                if status == "Offline"
                else "status-pill"
            )

            st.markdown(
                f"""
                <div class="workspace-row">
                    <div class="workspace-icon">{icon}</div>
                    <div style="flex:1;">
                        <div class="workspace-title">{title}</div>
                        <div class="workspace-subtitle">{subtitle}</div>
                    </div>
                    <div class="{status_class}">{status}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("</div>", unsafe_allow_html=True)

    # -----------------------------------------------------
    # 9. QUICK ACTION
    # -----------------------------------------------------

    with right_column:

        st.markdown(
            """
            <div class="feature-panel">
                <h2>
                    A focused mind<br>
                    builds a better tomorrow.
                </h2>
                <p>Make today more productive.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "Start with AI Assistant →",
            key="open_assistant"
        ):

            st.session_state.page = "AI Assistant"
            st.rerun()

    # -----------------------------------------------------
    # 10. FOOTER
    # -----------------------------------------------------

    st.markdown(
        f"""
        <div class="footer">
            <span>
                LifeDesk AI &nbsp; | &nbsp;
                Powered by Ollama &nbsp; • &nbsp; {MODEL_NAME}
            </span>
            <span>
                Local • {datetime.now().strftime("%d %b %Y, %I:%M %p")}
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )



# =========================================================
# 9. AI ASSISTANT WITH MCP TASK MANAGEMENT
# =========================================================

elif st.session_state.page == "AI Assistant":

    show_hero(
        "LOCAL AI WORKSPACE",
        "AI Assistant",
        "Chat with your local AI and manage tasks using MCP."
    )

    if not ollama_online:
        st.warning("Ollama is offline. Please start Ollama first.")

    st.caption(
        "You can chat normally or use commands such as "
        "'Show my pending tasks' and 'Add a task to study Python'."
    )

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask LifeDesk AI anything...")

    if prompt:

        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("Processing your request..."):

                # First check whether this is a task operation.
                answer = handle_task_request(prompt)

                # If not a task operation, use normal Qwen chat.
                if answer is None:

                    if ollama_online:
                        answer = generate_ai_response(
                            st.session_state.messages
                        )
                    else:
                        answer = (
                            "Ollama is offline. "
                            "Please start Ollama to continue chatting."
                        )

                st.markdown(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

# =========================================================
# 10. MY DOCUMENTS - RAG DOCUMENT ASSISTANT
# =========================================================

elif st.session_state.page == "My Documents":

    show_hero(
        "KNOWLEDGE MANAGEMENT",
        "My Documents",
        "Upload documents, build your knowledge library "
        "and ask questions about your files."
    )

    st.subheader("Upload Documents")

    uploaded_files = st.file_uploader(
        "Choose PDF documents",
        type=["pdf"],
        accept_multiple_files=True,
        key="rag_pdf_upload"
    )

    if uploaded_files:

        if st.button("Upload and Index Documents"):

            for uploaded_file in uploaded_files:

                destination = UPLOAD_DIR / Path(
                    uploaded_file.name
                ).name

                try:
                    destination.write_bytes(
                        uploaded_file.getvalue()
                    )

                    with st.spinner(
                        f"Indexing {uploaded_file.name}..."
                    ):

                        result = add_pdf_to_vector_store(destination)

                    st.success(
                        f"{result['filename']} indexed successfully. "
                        f"{result['chunks_indexed']} chunks stored."
                    )

                except Exception as error:
                    st.error(
                        f"Could not index {uploaded_file.name}: {error}"
                    )

    st.divider()

    st.subheader("Indexed Document Library")

    try:
        indexed_documents = get_indexed_documents()

        if indexed_documents:

            for filename in indexed_documents:
                st.markdown(f"**{filename}**")

        else:
            st.info(
                "Your knowledge library is empty. "
                "Upload and index a PDF to begin."
            )

    except Exception as error:
        st.error(f"Could not load document library: {error}")

    st.divider()

    st.subheader("Ask Your Documents")

    st.caption(
        "Answers are generated using information retrieved "
        "from your indexed PDF documents."
    )

    question = st.text_area(
        "Your question",
        placeholder="Example: What does RAG mean?",
        key="document_question"
    )

    if st.button("Ask Documents", type="primary"):

        if not question.strip():
            st.warning("Please enter a question.")

        else:

            try:
                with st.spinner("Searching your documents..."):

                    results = search_documents(question, k=4)

                if not results:

                    st.warning(
                        "No relevant document information was found."
                    )

                else:

                    context_parts = []

                    for result in results:

                        context_parts.append(
                            f"""
                            Source: {result['source']}
                            Page: {result['page']}

                            Content:
                            {result['content']}
                            """
                        )

                    context = "\n\n".join(context_parts)

                    messages = [
                        {
                            "role": "system",
                            "content": (
                                "You are LifeDesk AI's document assistant. "
                                "Answer the user's question using only "
                                "the supplied document context. "
                                "Do not invent facts or use outside knowledge. "
                                "If the answer is not present in the context, "
                                "clearly say that the uploaded documents "
                                "do not contain enough information. "
                                "Keep answers clear and organized."
                            )
                        },
                        {
                            "role": "user",
                            "content": (
                                f"DOCUMENT CONTEXT:\n{context}\n\n"
                                f"QUESTION:\n{question}\n\n"
                                "Answer using the document context only."
                            )
                        }
                    ]

                    with st.spinner("Generating your answer..."):
                        answer = generate_ai_response(messages)

                    st.markdown("### Answer")
                    st.markdown(answer)

                    st.markdown("### Sources")

                    for result in results:
                        st.markdown(
                            f"- **{result['source']}** "
                            f"— Page {result['page']}"
                        )

            except Exception as error:
                st.error(
                    f"Document question-answering failed: {error}"
                )


# =========================================================
# 11. SQLITE-POWERED TASK MANAGER
# =========================================================

elif st.session_state.page == "Task Manager":

    show_hero(
        "PERSONAL ORGANIZATION",
        "Task Manager",
        "Organize your work, manage priorities and track deadlines."
    )

    # Task statistics

    statistics = get_database_task_statistics()

    stat_columns = st.columns(3)

    stat_columns[0].metric(
        "Total Tasks",
        statistics["total"]
    )

    stat_columns[1].metric(
        "Pending",
        statistics["pending"]
    )

    stat_columns[2].metric(
        "Completed",
        statistics["completed"]
    )

    st.divider()

    # Create a new task

    st.subheader("Create a New Task")

    with st.form("sqlite_task_creation_form"):

        task_name = st.text_input(
            "Task title",
            placeholder="Example: Complete Python project"
        )

        task_description = st.text_area(
            "Description",
            placeholder="Add details about this task..."
        )

        form_col1, form_col2 = st.columns(2)

        with form_col1:
            priority = st.selectbox(
                "Priority",
                ["High", "Medium", "Low"],
                index=1
            )

        with form_col2:
            due_date = st.date_input(
                "Due date",
                value=date.today()
            )

        submitted = st.form_submit_button(
            "Save Task",
            use_container_width=True
        )

        if submitted:

            if not task_name.strip():

                st.warning("Please enter a task title.")

            else:

                try:
                    add_task(
                        title=task_name,
                        description=task_description,
                        priority=priority,
                        due_date=str(due_date)
                    )

                    st.success("Task saved permanently in SQLite.")
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not save task: {error}")

    st.divider()

    # Display and filter tasks

    st.subheader("Your Tasks")

    task_filter = st.selectbox(
        "Filter tasks",
        ["All Tasks", "Pending", "Completed"]
    )

    try:
        all_tasks = get_all_tasks()

        if task_filter == "Pending":
            visible_tasks = [
                task for task in all_tasks
                if task["status"] == "Pending"
            ]

        elif task_filter == "Completed":
            visible_tasks = [
                task for task in all_tasks
                if task["status"] == "Completed"
            ]

        else:
            visible_tasks = all_tasks

        if not visible_tasks:

            st.info("No tasks found in this view.")

        else:

            for task in visible_tasks:

                with st.container(border=True):

                    task_col, action_col = st.columns([4, 1.5])

                    with task_col:

                        if task["status"] == "Completed":
                            st.markdown(
                                f"~~**{task['title']}**~~"
                            )
                        else:
                            st.markdown(
                                f"**{task['title']}**"
                            )

                        if task["description"]:
                            st.caption(task["description"])

                        due_text = task["due_date"] or "No due date"

                        st.caption(
                            f"Priority: {task['priority']}  |  "
                            f"Due: {due_text}  |  "
                            f"Status: {task['status']}"
                        )

                    with action_col:

                        if task["status"] == "Pending":

                            if st.button(
                                "Complete",
                                key=f"complete_task_{task['id']}",
                                use_container_width=True
                            ):
                                complete_task(task["id"])
                                st.rerun()

                        if st.button(
                            "Delete",
                            key=f"delete_task_{task['id']}",
                            use_container_width=True
                        ):
                            delete_task(task["id"])
                            st.rerun()

    except Exception as error:
        st.error(f"Could not load tasks: {error}")



# =========================================================
# 12. DAILY PLANNER
# =========================================================

elif st.session_state.page == "Daily Planner":

    show_hero(
        "PLAN YOUR DAY",
        "Daily Planner",
        "Your tasks, priorities and AI-powered daily recommendations."
    )

    try:
        # -------------------------------------------------
        # GET PLANNER DATA
        # -------------------------------------------------

        plan = get_daily_plan()
        summary = get_planner_summary()

        st.subheader("Daily Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Pending Tasks",
                summary["total_pending"]
            )

        with col2:
            st.metric(
                "Overdue",
                summary["overdue"]
            )

        with col3:
            st.metric(
                "Due Today",
                summary["due_today"]
            )

        with col4:
            st.metric(
                "Upcoming",
                summary["upcoming"]
            )

        st.divider()

        # -------------------------------------------------
        # OVERDUE TASKS
        # -------------------------------------------------

        st.subheader("Overdue Tasks")

        if plan["overdue"]:

            for task in plan["overdue"]:
                st.warning(
                    f"**{task['title']}**  \n"
                    f"Task ID: {task['id']} | "
                    f"Due: {task['due_date']} | "
                    f"Priority: {task['priority']}"
                )

        else:
            st.success("You have no overdue pending tasks.")

        st.divider()

        # -------------------------------------------------
        # TASKS DUE TODAY
        # -------------------------------------------------

        st.subheader("Tasks Due Today")

        if plan["due_today"]:

            for task in plan["due_today"]:

                with st.container(border=True):

                    col1, col2 = st.columns([4, 1])

                    with col1:
                        st.markdown(f"**{task['title']}**")
                        st.caption(
                            f"Task ID: {task['id']} | "
                            f"Priority: {task['priority']} | "
                            f"Due: {task['due_date']}"
                        )

                    with col2:
                        st.write("Pending")

        else:
            st.info("No pending tasks are due today.")

        st.divider()

        # -------------------------------------------------
        # UPCOMING TASKS
        # -------------------------------------------------

        st.subheader("Upcoming Tasks")

        if plan["upcoming"]:

            for task in plan["upcoming"]:

                with st.container(border=True):

                    st.markdown(f"**{task['title']}**")

                    st.caption(
                        f"Task ID: {task['id']} | "
                        f"Priority: {task['priority']} | "
                        f"Due: {task['due_date']}"
                    )

        else:
            st.info("There are no upcoming tasks.")

        st.divider()

        # -------------------------------------------------
        # TASKS WITHOUT DEADLINES
        # -------------------------------------------------

        st.subheader("Tasks Without Deadlines")

        if plan["no_deadline"]:

            for task in plan["no_deadline"]:

                st.write(
                    f"- **{task['title']}** "
                    f"(ID: {task['id']}) — "
                    f"{task['priority']} priority"
                )

        else:
            st.caption("No tasks without deadlines.")

        st.divider()

        # -------------------------------------------------
        # AI DAILY RECOMMENDATIONS
        # -------------------------------------------------

        st.subheader("AI Daily Recommendations")

        st.write(
            "Let Qwen analyze your pending tasks and "
            "recommend a practical order for your day."
        )

        st.caption(
            "AI recommendations are suggestions, not confirmed "
            "appointments or changes to your task deadlines."
        )

        if "daily_plan_recommendations" not in st.session_state:
            st.session_state.daily_plan_recommendations = None

        if st.button(
            "Generate My Daily Plan",
            use_container_width=True,
            type="primary"
        ):

            with st.spinner(
                "Qwen is analyzing your tasks and preparing your plan..."
            ):

                st.session_state.daily_plan_recommendations = (
                    generate_daily_recommendations()
                )

        if st.session_state.daily_plan_recommendations:

            st.markdown("---")

            st.markdown(
                st.session_state.daily_plan_recommendations
            )

            if st.button(
                "Regenerate Daily Plan",
                use_container_width=True
            ):

                with st.spinner("Generating a fresh recommendation..."):

                    st.session_state.daily_plan_recommendations = (
                        generate_daily_recommendations()
                    )

                st.rerun()

    except Exception as error:

        st.error(
            f"Could not load the Daily Planner: {error}"
        )


# =========================================================
# 13. MCP TOOLS
# =========================================================

elif st.session_state.page == "MCP Tools":

    show_hero(
        "TOOL INTEGRATION",
        "MCP Tools",
        "Manage your tasks through the Model Context Protocol."
    )

    st.subheader("MCP Server Connection")

    try:
        tools = get_mcp_tools()

        st.success("MCP server connected successfully.")

        st.caption(
            f"{len(tools)} tools discovered from your MCP server."
        )

        with st.expander("Available MCP tools", expanded=True):

            for tool in tools:
                st.markdown(f"**{tool['name']}**")
                st.caption(tool["description"])

    except Exception as error:
        st.error(f"MCP server connection failed: {error}")
        tools = []

    st.divider()

    st.subheader("MCP Task Operations")

    tab1, tab2, tab3 = st.tabs([
        "View Tasks",
        "Create Task",
        "Complete Task"
    ])

    # -----------------------------------------------------
    # VIEW TASKS
    # -----------------------------------------------------

    with tab1:

        st.markdown("**Tasks retrieved through MCP**")

        if st.button(
            "Refresh Tasks",
            key="mcp_refresh_tasks"
        ):

            try:
                with st.spinner("Retrieving tasks through MCP..."):
                    tasks = call_mcp_tool("list_tasks")

                st.session_state["mcp_task_results"] = tasks

            except Exception as error:
                st.error(f"Could not retrieve tasks: {error}")

        tasks = st.session_state.get("mcp_task_results", None)

        if tasks is not None:

            if not tasks:
                st.info("No tasks found.")

            else:

                for task in tasks:

                    if not isinstance(task, dict):
                        continue

                    with st.container(border=True):

                        st.markdown(f"**{task.get('title', 'Untitled')}**")

                        st.caption(
                            f"ID: {task.get('id')} | "
                            f"Priority: {task.get('priority')} | "
                            f"Due: {task.get('due_date') or 'No due date'}"
                        )

                        st.write(
                            f"Status: {task.get('status')}"
                        )

    # -----------------------------------------------------
    # CREATE TASK
    # -----------------------------------------------------

    with tab2:

        st.markdown("**Create a task using the MCP add_task tool**")

        with st.form("mcp_create_task_form"):

            mcp_title = st.text_input(
                "Task title",
                key="mcp_title"
            )

            mcp_description = st.text_area(
                "Description",
                key="mcp_description"
            )

            col1, col2 = st.columns(2)

            with col1:
                mcp_priority = st.selectbox(
                    "Priority",
                    ["High", "Medium", "Low"],
                    index=1,
                    key="mcp_priority"
                )

            with col2:
                mcp_due_date = st.date_input(
                    "Due date",
                    value=date.today(),
                    key="mcp_due_date"
                )

            create_submitted = st.form_submit_button(
                "Create Through MCP",
                use_container_width=True
            )

            if create_submitted:

                if not mcp_title.strip():

                    st.warning("Please enter a task title.")

                else:

                    try:
                        with st.spinner("Creating task through MCP..."):

                            result = call_mcp_tool(
                                "add_task",
                                {
                                    "title": mcp_title,
                                    "description": mcp_description,
                                    "priority": mcp_priority,
                                    "due_date": str(mcp_due_date)
                                }
                            )

                        st.success("Task created successfully through MCP.")
                        st.json(result)

                        st.session_state.pop(
                            "mcp_task_results",
                            None
                        )

                    except Exception as error:
                        st.error(f"MCP task creation failed: {error}")

    # -----------------------------------------------------
    # COMPLETE TASK
    # -----------------------------------------------------

    with tab3:

        st.markdown("**Complete a task using its database ID**")

        try:
            current_tasks = get_all_tasks()

            pending_tasks = [
                task for task in current_tasks
                if task["status"] == "Pending"
            ]

            if pending_tasks:

                task_options = {
                    f"{task['title']} (ID: {task['id']})": task["id"]
                    for task in pending_tasks
                }

                selected_task = st.selectbox(
                    "Select pending task",
                    list(task_options.keys()),
                    key="mcp_complete_selection"
                )

                if st.button(
                    "Complete Through MCP",
                    type="primary",
                    key="mcp_complete_button"
                ):

                    task_id = task_options[selected_task]

                    try:
                        with st.spinner("Completing task through MCP..."):

                            result = call_mcp_tool(
                                "complete_task",
                                {"task_id": task_id}
                            )

                        if result.get("success"):

                            st.success(
                                f"Task ID {task_id} completed through MCP."
                            )

                            st.session_state.pop(
                                "mcp_task_results",
                                None
                            )

                            st.rerun()

                        else:
                            st.warning(result.get("message", "Task not completed."))

                    except Exception as error:
                        st.error(f"MCP completion failed: {error}")

            else:
                st.info("There are no pending tasks to complete.")

        except Exception as error:
            st.error(f"Could not load pending tasks: {error}")

# =========================================================
# 14. SETTINGS
# =========================================================

elif st.session_state.page == "Settings":
    show_hero(
        "WORKSPACE PREFERENCES",
        "Settings",
        "Check your local AI configuration and workspace information.",
    )

    st.subheader("AI Configuration")
    st.write(f"**Ollama host:** `{OLLAMA_HOST}`")
    st.write(f"**Chat model:** `{MODEL_NAME}`")
    st.write(f"**Connection:** {'Online' if ollama_online else 'Offline'}")

    st.divider()
    st.subheader("Document Support")
    st.write("LifeDesk AI currently supports PDF documents for its RAG library.")
    st.write("DOCX files are not required or processed by this application.")

