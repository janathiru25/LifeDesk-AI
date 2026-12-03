# LifeDesk AI 🧠
### Your Personal AI Problem-Solving Assistant

LifeDesk AI is a locally powered personal productivity and knowledge-management application built with Python, Streamlit, Ollama, Retrieval-Augmented Generation (RAG), SQLite, ChromaDB, and the Model Context Protocol (MCP).

It brings document intelligence, task management, AI assistance, and daily planning together in one workspace.

---

## 🚀 Key Features

### 1. AI Document Assistant
- Upload and manage PDF documents.
- Extract and split document content into chunks.
- Generate embeddings using Ollama.
- Store document embeddings in ChromaDB.
- Retrieve relevant document content using semantic search.
- Ask questions and receive AI-generated answers grounded in retrieved documents.
- Display source references for answers.

### 2. Smart Task Manager
- Create, view, complete, and delete tasks.
- Set task priorities: High, Medium, and Low.
- Assign due dates and descriptions.
- Track pending and completed tasks.
- Persist task records using SQLite.

### 3. AI Daily Planner
- Organize tasks by deadlines and priority.
- Identify overdue and upcoming tasks.
- Generate daily recommendations using the local AI model.
- Help users prioritize their workload.

### 4. AI Assistant
- Interact with a locally running AI model.
- Ask general questions.
- Request task-related actions using natural language.
- Retrieve and manage tasks through MCP tools.

### 5. Model Context Protocol (MCP)
LifeDesk AI integrates the Python MCP SDK to expose task-management functionality through MCP tools.

Available tools:
- `add_task`
- `list_tasks`
- `complete_task`

### 6. Productivity Dashboard
- Total documents.
- Total tasks.
- Pending and completed tasks.
- Task completion rate.
- Overdue task tracking.
- Indexed document information.
- Recent task activity.

---

## 🏗️ System Architecture

```text
                 LifeDesk AI
                      |
              Streamlit Dashboard
                      |
       +--------------+--------------+
       |              |              |
   AI Assistant   Task Manager   Document Library
       |              |              |
  Ollama + Qwen     SQLite         PDF Processing
       |                             |
  MCP Integration                Text Chunking
       |                             |
  MCP Task Tools                Embeddings
                                     |
                                  ChromaDB
                                     |
                                RAG Retrieval
```

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Web application interface |
| Ollama | Local AI model execution |
| Qwen3:0.6b | AI language model |
| nomic-embed-text | Text embedding model |
| LangChain | RAG integration |
| ChromaDB | Vector database |
| SQLite | Local task database |
| PyPDF | PDF text extraction |
| MCP Python SDK | AI tool integration |

---

## 📁 Project Structure

```text
LifeDesk_AI/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
│
├── core/
│   ├── __init__.py
│   ├── ollama_engine.py
│   ├── rag_engine.py
│   ├── document_processor.py
│   ├── task_manager.py
│   ├── planner.py
│   └── mcp_assistant.py
│
├── database/
│   ├── __init__.py
│   ├── db_manager.py
│   └── lifedesk.db
│
├── mcp_server/
│   ├── __init__.py
│   └── task_server.py
│
├── uploaded_documents/
│
├── vector_store/
│
├── assets/
│   └── style.css
│
└── venv/
```

*Generated data, the virtual environment, and private uploaded documents should not be committed to GitHub.*

---

## ⚙️ Installation and Setup

### Prerequisites

Install the following:

- Python 3.10 or newer
- Git
- Ollama

Download Ollama: https://ollama.com/

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd LifeDesk_AI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```cmd
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the AI Models

Pull the Qwen language model:

```bash
ollama pull qwen3:0.6b
```

Pull the embedding model:

```bash
ollama pull nomic-embed-text
```

Make sure Ollama is running.

### 5. Launch LifeDesk AI

```bash
python -m streamlit run app.py
```

The application will open in your browser.

---

## 💾 Local Data Storage

LifeDesk AI uses local storage for its core application data.

| Data | Storage |
|---|---|
| Tasks | `database/lifedesk.db` |
| Uploaded PDFs | `uploaded_documents/` |
| Document embeddings | `vector_store/` |
| Application source code | Project directory |

SQLite stores task information such as task ID, title, description, priority, due date, status, and creation timestamp.

The current configuration uses locally running Ollama models for AI inference and embeddings.

**Privacy note:** Local storage and local inference reduce reliance on cloud services. However, users should review any external integrations or network features they add before treating the entire application as offline.

---

## 🧪 Testing

Verify the SQLite task database:

```cmd
python -c "import sqlite3; c=sqlite3.connect('database/lifedesk.db'); print(c.execute('SELECT * FROM tasks').fetchall()); c.close()"
```

Check the Ollama connection:

```cmd
ollama list
```

Verify the MCP integration using the project's MCP test client, if included:

```cmd
python -m mcp_server.test_mcp_client
```

---

## 🎯 Project Objectives

LifeDesk AI was developed to explore and integrate:

- Local Large Language Models (LLMs).
- Retrieval-Augmented Generation (RAG).
- Semantic document search.
- Vector databases and embeddings.
- Persistent relational database storage.
- Model Context Protocol (MCP).
- Natural-language task automation.
- AI-assisted productivity workflows.
- Python application development.

---

## 🔮 Future Improvements

- Automatic database backups and restoration.
- Improved AI task understanding.
- More advanced document analytics.
- User authentication and access control.
- Enhanced planner recommendations.
- Export and import functionality.
- Additional MCP tools and integrations.

---

## 👨‍💻 Developer

**Project:** LifeDesk AI  
**Category:** AI Productivity and Knowledge Management  
**Language:** Python  
**Interface:** Streamlit  
**AI Runtime:** Ollama  

---

## 📜 License

This project can be distributed under the MIT License once the license file is added to the repository.
