import os
import streamlit as st
from rag_agent import ask_agent, DOCS_DIR

st.set_page_config(page_title="Document RAG Agent", page_icon="🧠")
st.title("🧠 Enterprise Agent")

os.makedirs(DOCS_DIR, exist_ok=True)

# Initialize session chat memory
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Upload Local Documents")
    uploaded_file = st.file_uploader("Choose a PDF or TXT file", type=["pdf", "txt"])
    if uploaded_file is not None:
        save_path = os.path.join(DOCS_DIR, uploaded_file.name)
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success(f"Saved {uploaded_file.name}")

    st.subheader("Available Files")
    files = os.listdir(DOCS_DIR)
    st.write(files if files else "No files uploaded yet.")

    st.divider()
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Display chat history above the bottom input
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Pinned bottom chat input box
if prompt := st.chat_input("Ask a question about your documents or books database..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Agent is reasoning and calling tools..."):
            answer = ask_agent(prompt, chat_history=st.session_state.messages)
            st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})


#===================================================================================
# import os
# import streamlit as st
# from rag_agent import ask_agent, DOCS_DIR

# st.set_page_config(page_title="Document RAG Agent", page_icon="🧠")
# st.title("🧠 Enterprise Agent")

# os.makedirs(DOCS_DIR, exist_ok=True)

# with st.sidebar:
#     st.header("Upload Local Documents")
#     uploaded_file = st.file_uploader("Choose a PDF or TXT file", type=["pdf", "txt"])
#     if uploaded_file is not None:
#         save_path = os.path.join(DOCS_DIR, uploaded_file.name)
#         with open(save_path, "wb") as f:
#             f.write(uploaded_file.getbuffer())
#         st.success(f"Saved {uploaded_file.name}")

#     st.subheader("Available Files")
#     files = os.listdir(DOCS_DIR)
#     st.write(files if files else "No files uploaded yet.")

# question = st.text_area(
#     "Ask a question about your documents or books database:",
#     height=140,
# )
# if st.button("Ask Agent") and question:
#     with st.spinner("Agent is reasoning and calling tools..."):
#         answer = ask_agent(question)
#         st.markdown("### Answer")
#         st.write(answer)
