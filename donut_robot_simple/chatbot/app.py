import streamlit as st
import zmq
from datetime import datetime

# ZeroMQ設定
context = zmq.Context()
socket = context.socket(zmq.PUSH)
socket.connect("tcp://localhost:5555")

st.title("🍩 ドーナツ注文")

# チャット履歴
if "messages" not in st.session_state:
    st.session_state.messages = []

# 履歴表示
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# ユーザー入力
if prompt := st.chat_input("例: チョコレートドーナツ3個ください"):
    # ユーザーメッセージ表示
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)
    
    # State Controllerに送信
    socket.send_json({
        "order": prompt,  # 例: "チョコレートドーナツ3個ください"
        "timestamp": datetime.now().isoformat()
    })
    
    # 受付メッセージ
    st.session_state.messages.append({
        "role": "assistant", 
        "content": "わかりました、少々お待ちください"
    })
    with st.chat_message("assistant"):
        st.write("わかりました、少々お待ちください")
