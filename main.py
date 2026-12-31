import streamlit as st
from google import genai
from pypdf import PdfReader

st.set_page_config(page_title="SiteManual AI", page_icon="🦺")
st.title("🦺 SiteManual AI")
st.caption("Ask any question about your uploaded site & safety manuals.")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

with st.sidebar:
    st.header("📁 Upload Manuals")
    uploaded_files = st.file_uploader("Upload PDF files", type=["pdf"], accept_multiple_files=True)

if uploaded_files:
    chunks = []
    for pdf in uploaded_files:
        reader = PdfReader(pdf)
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            if text.strip():
                chunks.append(f"[{pdf.name} - Page {i+1}]\n{text}")

    question = st.chat_input("Ask a question (e.g., What is the minimum edge protection height?)")
    if question:
        with st.chat_message("user"):
            st.write(question)

        words = set(question.lower().split())
        scored = sorted(chunks, key=lambda c: sum(w in c.lower() for w in words), reverse=True)
        context = "\n\n---\n\n".join(scored[:6])

        prompt = f"""You are a helpful site assistant for construction and trade workers.
Answer the question using ONLY the manual excerpts below.
Always cite the exact PDF filename and page number in brackets like [Manual.pdf - Page 4].
If the answer is not in the excerpts, say: 'I cannot find this in the uploaded manuals.'

EXCERPTS:
{context}

QUESTION: {question}"""

        with st.chat_message("assistant"):
            with st.spinner("Checking manuals..."):
                response = client.models.generate_content(model="gemini-3.5-flash-light", contents=prompt)
                st.write(response.text)
else:
    st.info("👈 Open the sidebar to upload one or more PDF manuals to get started.")
