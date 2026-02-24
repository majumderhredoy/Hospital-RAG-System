# 🏥 Hospital RAG System
### AI-Powered Patient Information Assistant

A professional Retrieval-Augmented Generation (RAG) system built for 
hospitals and diagnostic centers. Patients can ask questions in natural 
language and get instant, accurate answers from hospital documents.

---

## 🌟 Features

- 💬 Natural language chat interface for patients
- 🔍 Intelligent document search using AI embeddings
- 🧠 Conversation memory across multiple questions
- 🚨 Automatic emergency detection & response
- 🛡️ Safety filters for sensitive content
- 📤 Admin panel for uploading new documents
- 🔄 One-click knowledge base rebuild
- 📄 Supports TXT, PDF, and DOCX documents

---

## 🏗️ Project Structure
```
hospital-rag-system/
│
├── documents/                  ← Hospital data files
│   ├── doctors/                ← Doctor profiles & schedules
│   ├── services/               ← Hospital services & pricing
│   └── general/                ← General hospital information
│
├── src/                        ← Core Python code
│   ├── document_loader.py      ← Reads hospital documents
│   ├── embeddings.py           ← Splits text into chunks
│   ├── vector_database.py      ← AI search database
│   ├── rag_chain.py            ← AI answer generation
│   └── utils.py                ← Helper & safety functions
│
├── pages/
│   └── admin.py                ← Admin panel for management
│
├── vector_store/               ← Auto-generated AI database
├── app.py                      ← Main chat interface
├── test_system.py              ← Full system tests
├── requirements.txt            ← Python dependencies
├── .env                        ← Secret API keys (never share!)
└── README.md                   ← This file
```

---

## ⚙️ Setup Instructions

### 1. Clone or download the project

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Create a `.env` file with:
```env
GROQ_API_KEY=your_groq_key_here
HOSPITAL_NAME=Your Hospital Name
HOSPITAL_PHONE=your_phone_number
HOSPITAL_EMAIL=your_email
HOSPITAL_ADDRESS=your_address
```

Get your FREE Groq API key at: https://console.groq.com

### 5. Add your hospital documents
Place your `.txt`, `.pdf`, or `.docx` files inside:
- `documents/doctors/` — Doctor profiles & schedules
- `documents/services/` — Services & pricing
- `documents/general/` — General hospital info

### 6. Build the knowledge base
```bash
streamlit run app.py
```
Then click **Rebuild Knowledge Base** in the sidebar.

### 7. Run tests
```bash
python test_system.py
```

---

## 🚀 Running the Application
```bash
# Activate virtual environment first
venv\Scripts\activate

# Start the app
streamlit run app.py
```

Open your browser at: **http://localhost:8501**

---

## 👨‍💼 Admin Panel

Access the admin panel at: **http://localhost:8501/admin**

Default password: `hospital2026`

⚠️ Change the password in `pages/admin.py` before going live!

Admin features:
- Upload new hospital documents
- Rebuild the AI knowledge base
- Delete outdated documents
- View system status

---

## 🔄 Updating Hospital Information

When management wants to update information:

1. Go to Admin Panel → Upload new document
2. Or edit files directly in the `documents/` folder
3. Click **Rebuild Knowledge Base**
4. AI immediately learns the new information ✅

---

## 🛡️ Safety Features

- 🚨 Emergency keywords trigger immediate helpline display
- 🔒 Sensitive questions are blocked automatically
- ✅ All answers sourced only from hospital documents
- 🚫 AI never makes up information

---

## 🧰 Technology Stack

| Component | Technology |
|---|---|
| AI Framework | LangChain |
| Language Model | Groq (Llama 3.1) — Free |
| Embeddings | HuggingFace sentence-transformers |
| Vector Database | FAISS |
| Web Interface | Streamlit |
| Document Support | TXT, PDF, DOCX |

---

## 📞 Support

For technical issues, contact the development team.
For hospital emergencies: **01711-999000**

---

*Built with ❤️ for better patient experience*