from datetime import datetime
import streamlit as st
import requests

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="🤖",
    layout="wide"
)

API_URL = API_URL = "https://documind-ai-backend-8lst.onrender.com"


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background-color: #f5f8fc;
    color: #1e293b;
}

[data-testid="stAppViewContainer"] {
    background-color: #f5f8fc;
}

[data-testid="stMain"] {
    color: #1e293b;
}

h1, h2, h3, h4, h5, h6 {
    color: #17365d !important;
}

p, label, span, li {
    color: #334155;
}

[data-testid="stSidebar"] {
    background-color: #10243e;
}

[data-testid="stSidebar"] * {
    color: white;
}

[data-testid="stMetricLabel"] {
    color: #475569 !important;
}

[data-testid="stMetricValue"] {
    color: #17365d !important;
}

[data-testid="stChatMessage"] {
    background-color: #ffffff;
    color: #1e293b !important;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}

[data-testid="stChatMessage"] p {
    color: #1e293b !important;
}

.stTextInput input {
    color: #1e293b !important;
    background-color: white !important;
}

[data-testid="stChatInput"] textarea {
    color: #ffffff !important;
    background-color: #10243e !important;
    caret-color: #ffffff !important;
    font-size: 16px !important;
}

[data-testid="stFileUploader"] button {
    background-color: #2563eb !important;
    color: #ffffff !important;
    border: 1px solid #2563eb !important;
    border-radius: 8px !important;
}

[data-testid="stFileUploader"] button span {
    color: #ffffff !important;
}

[data-testid="stFileUploader"] button:hover {
    background-color: #1d4ed8 !important;
}

.search-info {
    background-color: #10243e;
    color: #ffffff !important;
    padding: 20px;
    border-radius: 10px;
    font-size: 17px;
    font-weight: 500;
    line-height: 1.6;
}

.search-info * {
    color: #ffffff !important;
}

[data-testid="stFileUploader"] section {
    background-color: #ffffff !important;
    border: 1px dashed #94a3b8 !important;
}

[data-testid="stFileUploader"] section * {
    color: #334155 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #cbd5e1 !important;
    opacity: 1 !important;
}

[data-testid="stChatInput"] {
    background-color: #10243e !important;
    border: 1px solid #2563eb !important;
    border-radius: 12px !important;
}

.stButton button {
    background-color: #2563eb;
    color: white !important;
    border-radius: 8px;
    border: none;
}

.info-banner {
    background-color: #e8f1ff;
    color: #17365d !important;
    padding: 22px;
    border: 1px solid #b8d2f5;
    border-left: 5px solid #2563eb;
    border-radius: 10px;
    font-size: 17px;
    font-weight: 500;
    line-height: 1.6;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

st.sidebar.title("🧠 DocuMind")
st.sidebar.caption("Enterprise Knowledge Assistant")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "AI Assistant",
        "Documents",
        "Search",
        "Chat History",
        "Settings"
    ]
)

st.sidebar.markdown("---")
st.sidebar.success("Backend: Connected")


# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------- OVERVIEW ----------------

if page == "Overview":

    st.markdown(
        '<div class="main-title">Welcome to DocuMind AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Your intelligent enterprise knowledge assistant.</div>',
        unsafe_allow_html=True
    )

    st.markdown("")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("AI Assistant", "Active")

    with col2:
        st.metric("Vector Database", "ChromaDB")

    with col3:
        st.metric("Backend API", "FastAPI")

    st.markdown("""
    <div class="info-banner">
        📄 Upload organizational PDFs and ask questions to retrieve
        AI-generated answers with source references.
    </div>
    """, unsafe_allow_html=True)


# ---------------- AI ASSISTANT ----------------

elif page == "AI Assistant":

    st.markdown(
        '<div class="main-title">💬 AI Assistant</div>',
        unsafe_allow_html=True
    )

    st.caption("Ask questions about your uploaded documents.")

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("sources"):

                st.markdown("**📚 Sources**")

                for source in message["sources"]:

                    st.caption(
                        f"📄 {source['document']} | Page {source['page']}"
                    )

    question = st.chat_input(
        "Ask something about your documents..."
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Searching documents and generating answer..."
            ):

                try:

                    response = requests.post(
                        f"{API_URL}/ask",
                        json={"question": question},
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()

                    answer = result["answer"]
                    sources = result.get("sources", [])

                    st.markdown(answer)

                    if sources:

                        st.markdown("**📚 Sources**")

                        for source in sources:

                            st.caption(
                                f"📄 {source['document']} | Page {source['page']}"
                            )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                except requests.exceptions.RequestException as e:

                    st.error(f"Backend connection error: {e}")

                except Exception as e:

                    st.error(f"Something went wrong: {e}")


# ---------------- DOCUMENTS ----------------

elif page == "Documents":

    st.markdown(
        '<div class="main-title">📁 Document Management</div>',
        unsafe_allow_html=True
    )

    st.write("Manage your enterprise knowledge base.")

    # Fetch documents from FastAPI

    try:

        response = requests.get(
            f"{API_URL}/documents",
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        documents = data.get("documents", [])
        total_documents = data.get("total_documents", 0)

        # Document count

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total Documents", total_documents)

        with col2:
            st.metric("Storage System", "ChromaDB")

        st.markdown("---")

        # Uploaded documents list

        st.subheader("📚 Uploaded Documents")

        if documents:

            for doc in documents:

                with st.container(border=True):

                    col1, col2 = st.columns([3, 1])

                    with col1:

                        st.write(f"📄 **{doc['filename']}**")

                        st.caption(
                            f"Document ID: {doc['id']} | "
                            f"Total Chunks: {doc['total_chunks']}"
                        )

                        st.caption(
                            f"Uploaded At: {doc['uploaded_at']}"
                        )

                    with col2:

                        st.success("Indexed")

                    # Rename Document

                    with st.expander("✏️ Rename"):

                        new_filename = st.text_input(
                            "New filename",
                            value=doc["filename"],
                            key=f"rename_{doc['id']}"
                        )

                        if st.button(
                            "Save Name",
                            key=f"save_{doc['id']}"
                        ):

                            try:

                                rename_response = requests.put(
                                    f"{API_URL}/documents/{doc['id']}",
                                    json={"filename": new_filename},
                                    timeout=30
                                )

                                rename_response.raise_for_status()

                                st.success(
                                    "Document renamed successfully!"
                                )

                                st.rerun()

                            except requests.exceptions.RequestException as e:

                                st.error(f"Rename failed: {e}")

                    # Delete Document

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{doc['id']}"
                    ):

                        try:

                            delete_response = requests.delete(
                                f"{API_URL}/documents/{doc['id']}",
                                timeout=30
                            )

                            delete_response.raise_for_status()

                            st.success(
                                "Document deleted successfully!"
                            )

                            st.rerun()

                        except requests.exceptions.RequestException as e:

                            st.error(f"Delete failed: {e}")

        else:

            st.info("No documents uploaded yet.")

    except requests.exceptions.RequestException as e:

        st.error(f"Unable to fetch documents: {e}")

    # Upload section

    st.markdown("---")

    st.subheader("📤 Upload New Documents")

    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button("Upload Documents"):

        if uploaded_files:

            success_count = 0

            for uploaded_file in uploaded_files:

                try:

                    upload_response = requests.post(
                        f"{API_URL}/upload",
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                "application/pdf"
                            )
                        },
                        timeout=300
                    )

                    upload_response.raise_for_status()

                    st.success(
                        f"{uploaded_file.name} uploaded successfully!"
                    )

                    success_count += 1

                except requests.exceptions.RequestException as e:

                    st.error(
                        f"Upload failed for {uploaded_file.name}: {e}"
                    )

            if success_count > 0:

                st.success("Document upload process completed!")

                st.rerun()

        else:

            st.warning("Please select PDF files first.")


# ---------------- SEARCH ----------------

elif page == "Search":

    st.markdown(
        '<div class="main-title">🔍 Document Search</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        "Search for specific information across your uploaded PDF documents."
    )

    st.markdown("---")

    search_query = st.text_input(
        "Enter your search query",
        placeholder="Example: What projects are listed in this document?"
    )

    if st.button(
        "🔍 Search Documents",
        use_container_width=True
    ):

        if not search_query.strip():

            st.warning("Please enter a search query.")

        else:

            try:

                with st.spinner("Searching documents..."):

                    response = requests.post(
                        f"{API_URL}/search",
                        json={"query": search_query},
                        timeout=60
                    )

                response.raise_for_status()

                data = response.json()

                st.success(
                    f"Found {data['total_results']} results."
                )

                if data["results"]:

                    for index, result in enumerate(
                        data["results"], 1
                    ):

                        with st.container(border=True):

                            st.markdown(f"### Result {index}")

                            st.write(result["content"])

                            st.markdown("---")

                            st.caption(
                                f"📄 Source: {result['source']} | "
                                f"Page: {result['page']} | "
                                f"Distance: {result['distance']}"
                            )

                else:

                    st.info("No matching information found.")

            except requests.exceptions.RequestException as e:

                st.error(f"Unable to connect to backend: {e}")

            except Exception as e:

                st.error(f"Search failed: {e}")


# ---------------- CHAT HISTORY ----------------

elif page == "Chat History":

    st.markdown(
        '<div class="main-title">💬 Chat History</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        "View your previous conversations with DocuMind AI."
    )

    st.markdown("---")

    try:

        response = requests.get(
            f"{API_URL}/chat-history",
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        chat_history = data.get("chat_history", [])

        total_chats = data.get("total_chats", 0)

        st.metric(
            "Total Conversations",
            total_chats
        )

        st.markdown("---")

        if chat_history:

            for chat in chat_history:

                with st.container(border=True):

                    st.markdown(
                        f"### 💬 Conversation #{chat['id']}"
                    )

                    st.caption(
                        f"Date: {chat['created_at']}"
                    )

                    st.markdown("**🙋 Question:**")

                    st.write(chat["question"])

                    st.markdown("**🤖 AI Answer:**")

                    st.write(chat["answer"])

        else:

            st.info(
                "No chat history available. "
                "Start a conversation with DocuMind AI!"
            )

    except requests.exceptions.RequestException as e:

        st.error(f"Unable to fetch chat history: {e}")
# ---------------- SETTINGS ----------------

elif page == "Settings":

    st.markdown(
        '<div class="main-title">⚙️ Settings</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        "Monitor your DocuMind AI application status."
    )

    st.markdown("---")

    # Backend Status

    st.subheader("🔌 Backend Connection")

    try:

        response = requests.get(
            f"{API_URL}/health",
            timeout=10
        )

        if response.status_code == 200:

            st.success("Backend is Connected")

        else:

            st.error("Backend is Not Responding")

    except requests.exceptions.RequestException:

        st.error("Backend is Offline")

    st.markdown("---")

    # Vector Database Status

    st.subheader("🗄️ Vector Database")

    try:

        response = requests.post(
            f"{API_URL}/search",
            json={"query": "database status"},
            timeout=60
        )

        if response.status_code == 200:

            st.success("ChromaDB is Connected")

        else:

            st.error("Vector Database Error")

    except requests.exceptions.RequestException:

        st.error("Unable to connect to Vector Database")

    st.markdown("---")

    # Document Statistics

    st.subheader("📊 Document Statistics")

    try:

        response = requests.get(
            f"{API_URL}/documents",
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Total Documents",
                data["total_documents"]
            )

        with col2:

            st.metric(
                "Database Status",
                "Active"
            )

    except requests.exceptions.RequestException:

        st.error("Unable to fetch statistics.")

    st.markdown("---")

    if st.button(
        "🔄 Refresh Status",
        use_container_width=True
    ):

        st.rerun()