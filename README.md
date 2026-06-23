# 🔍 Auto-Ops: Autonomous Data Operations Agent

**Auto-Ops** is an AI-driven observability and self-healing agent designed to revolutionize how data pipelines are monitored and maintained. Instead of just alerting you that a failure occurred, Auto-Ops tells you **why** it failed and provides the **exact code or SQL fix** to resolve the issue instantly.

---

## 📖 Project Overview

Modern data platforms suffer from complex, interconnected pipelines that fail in unpredictable ways. Traditional monitoring (like Airflow or Datadog) alerts you to a crash, but leaves the "root cause analysis" to expensive engineering hours. 

**Auto-Ops** bridges this gap by acting as a 24/7 AI Site Reliability Engineer (SRE). It doesn't just watch; it **learns** and **suggests**. By combining **LLM-based reasoning** with a **persistent knowledge base**, it turns every failure into a future insurance policy.

### Core Value Proposition:
- **Reduces MTTR (Mean Time To Recovery)**: From hours of log-diving to seconds of AI analysis.
- **Collective Intelligence**: Knowledge gained from one developer's fix is immediately available to the entire team.
- **Autonomous Validation**: Built-in simulation tools to prove reliability before production deployment.

---

## 🚀 Key Features

- **🧠 RAG-Powered Reasoning**: Uses Retrieval-Augmented Generation to search past failures and solutions in a local **ChromaDB** vector database.
- **⚡ High-Speed Analysis**: Leverages **Groq (Llama 3)** for near-instant diagnosis and fix generation.
- **🔄 Continuous Learning**: Every new fix generated is saved back into the knowledge base, making the system smarter with every encounter.
- **📊 Interactive Dashboard**: A sleek **Streamlit** dashboard for live analysis, knowledge base management, and autonomous pipeline testing.
- **🛠️ Zero-Config Observability**: Simply use the `@monitor` decorator to enable intelligent error handling for any Python function.

---

## 🛠️ Technology Stack

- **Language**: Python 3.10+
- **LLM Engine**: Groq (Llama 3)
- **Vector Database**: ChromaDB
- **Embeddings**: Sentence Transformers (All-MiniLM-L6-v2)
- **Dashboard**: Streamlit
- **Formatting**: Rich (CLI)

---

## 🚦 Quick Start

### 1. Prerequisites
- Python 3.10 or higher.
- A **Groq API Key** (Get one at [console.groq.com](https://console.groq.com/)).

### 2. Installation
```bash
# Clone the repository
git clone https://github.com/your-username/auto-ops.git
cd auto-ops

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the root directory and add your API key:
```env
GROQ_API_KEY=your_actual_key_here
```

### 4. Running the System
- **CLI Interactive Demo**:
  ```bash
  python main.py
  ```
- **Web Dashboard**:
  ```bash
  streamlit run dashboard/app.py
  ```

---

## 📖 How it Works

1. **Detection**: The `@monitor` decorator catches any unhandled exception in your pipeline step.
2. **Context Retrieval**: The system extracts the error message, type, and stack trace, then searches the **Knowledge Base** for similar historic records.
3. **AI Diagnosis**: The error context + retrieved knowledge is sent to the LLM.
4. **Actionable Fixes**: The AI returns a technical root cause analysis and a "Proposed Fix" code block.
5. **Learning**: The user can verify the fix, which is then stored in ChromaDB for future reference.

---

## 🧪 Simulation & Testing
The **Pipeline Tester** tab in the dashboard allows you to stress-test the agent. It randomly injects hidden failures (e.g., simulated database timeouts, schema mismatches) to demonstrate how Auto-Ops autonomously discovers and repairs "surprise" production issues.

---

## 🤝 Contribution
Contributions are welcome! If you have suggestions for new features or improvements, please open an issue or submit a pull request.

---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
*Built with ❤️ by [Infinytics.ai](https://infinytics.ai)*
