import pandas as pd
import streamlit as st

from src.eventhub import publish_feedback
from src.rag import answer_question, generate_customer_reply
from src.settings import settings
from src.clients import get_search_client

st.set_page_config(page_title=settings.app_title, page_icon="🤖", layout="wide")

st.title("🤖 Real-Time Customer Feedback Intelligence")
st.caption(
    "Azure Event Hubs + Azure Functions + Blob Storage + Azure AI Search + Azure OpenAI + Streamlit"
)

with st.sidebar:
    st.header("System")
    st.write("**Mode:** Retrieval-Augmented Generation (RAG)")
    st.write(f"**Search index:** `{settings.search_index}`")
    st.write(f"**Top-K evidence:** {settings.top_k}")
    missing = settings.missing_for_rag()
    if missing:
        st.warning("Missing configuration: " + ", ".join(missing))

tab1, tab2, tab3 = st.tabs(
    ["Ask the feedback", "Explore indexed feedback", "Send live feedback"]
)

with tab1:
    st.subheader("Ask questions grounded in customer feedback")
    question = st.text_area(
        "Question",
        value="What are the main reasons customers are dissatisfied, and what should be improved first?",
        height=100,
    )
    if st.button("Generate grounded answer", type="primary"):
        if settings.missing_for_rag():
            st.error("Configure the missing Azure environment variables first.")
        else:
            with st.spinner("Retrieving evidence and generating answer..."):
                answer, docs = answer_question(question)
            st.markdown(answer)
            st.divider()
            st.subheader("Retrieved evidence")
            for i, doc in enumerate(docs, start=1):
                with st.expander(
                    f"R{i} | rating={doc.get('rating')} | "
                    f"{doc.get('sentiment','')} | {doc.get('topic','')}"
                ):
                    st.write(doc.get("content", ""))
                    st.caption(
                        f"Product: {doc.get('product_id','')} | Time: {doc.get('timestamp','')}"
                    )

with tab2:
    st.subheader("Latest indexed feedback")
    if settings.search_endpoint and settings.search_key:
        try:
            rows = list(
                get_search_client().search(
                    search_text="*",
                    select=[
                        "id", "title", "content", "rating", "sentiment",
                        "topic", "product_id", "timestamp"
                    ],
                    order_by=["timestamp desc"],
                    top=50,
                )
            )
            if rows:
                df = pd.DataFrame([dict(r) for r in rows])
                st.dataframe(df, use_container_width=True, hide_index=True)

                if "sentiment" in df.columns:
                    st.subheader("Sentiment distribution")
                    counts = df["sentiment"].fillna("unknown").value_counts()
                    st.bar_chart(counts)
            else:
                st.info("The search index is empty. Replay sample events first.")
        except Exception as ex:
            st.error(f"Could not query Azure AI Search: {ex}")
    else:
        st.info("Configure Azure AI Search environment variables.")

with tab3:
    st.subheader("Publish a new event to Azure Event Hubs")
    title = st.text_input("Review title", "Demo feedback")
    product_id = st.text_input("Product ID", "demo-product")
    rating = st.slider("Rating", 1, 5, 3)
    text = st.text_area(
        "Feedback",
        "The product quality is good, but delivery was slower than expected.",
        height=120,
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Send to Event Hub"):
            if not settings.eventhub_connection:
                st.error("EVENT_HUB_CONNECTION is not configured.")
            elif not text.strip():
                st.error("Feedback cannot be empty.")
            else:
                with st.spinner("Publishing event..."):
                    event_id = publish_feedback(text, rating, title, product_id)
                st.success(f"Published event `{event_id}`.")

    with col2:
        if st.button("Draft AI response"):
            if settings.missing_for_rag():
                st.error("Configure Azure OpenAI first.")
            else:
                with st.spinner("Generating response..."):
                    reply = generate_customer_reply(text, rating)
                st.write(reply)

st.divider()
st.caption(
    "Academic prototype: AI output should be treated as decision support. "
    "Grounding evidence is displayed so users can verify generated conclusions."
)
