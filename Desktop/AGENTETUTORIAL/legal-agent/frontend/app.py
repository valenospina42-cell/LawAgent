import streamlit as st
import requests
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8001")

st.set_page_config(page_title="Agente Legal", layout="wide")
st.title("🤖 Agente Legal RAG")

tab1, tab2 = st.tabs(["🔍 Consultar", "📤 Cargar PDFs"])

with tab1:
    st.subheader("Consulta jurídica")
    question = st.text_area("Pregunta:", height=150)

    if st.button("Consultar", type="primary"):
        if question:
            with st.spinner("Analizando documentos..."):
                try:
                    resp = requests.post(
                        f"{BACKEND_URL}/legal-agent/query",
                        json={"question": question},
                        timeout=180
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        st.markdown("### 📝 Respuesta")
                        st.write(data["answer"])

                        if data["sources"]:
                            st.markdown("### 📚 Fuentes")
                            for s in data["sources"]:
                                st.write(f"• {s.get('source', '?')} (p. {s.get('page', '?')})")
                    else:
                        st.error(f"Error backend: {resp.text}")
                except requests.exceptions.Timeout:
                    st.error("Timeout. Intenta con pregunta más simple.")
                except Exception as e:
                    st.error(f"Error: {e}")

with tab2:
    st.subheader("Subir documentos legales")
    uploaded_files = st.file_uploader(
        "PDFs (leyes, decretos, etc.)",
        type="pdf",
        accept_multiple_files=True
    )

    if st.button("Indexar documentos"):
        if uploaded_files:
            with st.spinner("Procesando PDFs..."):
                files = [("files", (f.name, f.read(), "application/pdf")) for f in uploaded_files]
                resp = requests.post(f"{BACKEND_URL}/legal-agent/ingest", files=files, timeout=300)
                if resp.status_code == 200:
                    data = resp.json()
                    st.success(f"✅ Indexados {data['ingested_chunks']} fragmentos")
                else:
                    st.error(f"Error: {resp.text}")