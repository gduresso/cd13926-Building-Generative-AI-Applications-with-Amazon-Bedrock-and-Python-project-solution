import os
import re
import streamlit as st
from botocore.exceptions import BotoCoreError, ClientError
from bedrock_utils import answer

st.set_page_config(page_title="Equipment reference")
st.title("Equipment reference")
st.caption("Ask about the equipment in your spec sheets. Check the listed sources before use.")
kb = st.sidebar.text_input("Knowledge base ID", os.getenv("KB_ID", "")).strip()
temp = st.sidebar.slider("Temperature", 0.0, 1.0, 0.2, 0.05)
top = st.sidebar.slider("Top P", 0.01, 1.0, 0.9, 0.01)
if st.sidebar.button("Clear chat") or st.session_state.get("kb") != kb:
    st.session_state.update(kb=kb, messages=[])
ready = bool(re.fullmatch("[a-zA-Z0-9]{10}", kb))
if not ready:
    st.info("Enter the 10-character knowledge base ID from Stack 2 to start.")
for role, text in st.session_state.messages:
    st.chat_message(role).text(text)
if question := st.chat_input("What is the FL250 lifting capacity?", disabled=not ready,
                             max_chars=1500):
    st.chat_message("user").text(question)
    try:
        with st.spinner("Checking the equipment sheets…"):
            result = answer(question, kb, temp, top)
    except ClientError as exc:
        result = f"AWS returned {exc.response['Error']['Code']}. Check lab access and the knowledge base ID."
    except BotoCoreError:
        result = "Check the AWS session and network connection."
    st.chat_message("assistant").text(result)
    st.session_state.messages.extend([("user", question), ("assistant", result)])
