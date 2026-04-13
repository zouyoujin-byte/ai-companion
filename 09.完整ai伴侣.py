import os
from openai import OpenAI
import streamlit as st
from datetime import datetime
import json

# 设置页面的配置项
st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={}
)

# 自定义CSS样式
st.markdown("""
<style>
    /* 全局样式 */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }

    /* 主容器样式 */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }

    /* 聊天消息样式 */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 15px;
        padding: 10px;
        margin: 5px 0;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }

    /* 用户消息样式 */
    .stChatMessage[data-testid="user"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }

    /* 侧边栏样式 */
    .css-1d391kg {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        margin: 10px;
        padding: 20px;
    }

    /* 按钮样式 */
    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        transition: all 0.3s ease;
    }

    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }

    /* 输入框样式 */
    .stTextInput input {
        border-radius: 10px;
        border: 2px solid #e0e0e0;
        padding: 10px;
        transition: all 0.3s ease;
    }

    .stTextInput input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.1);
    }

    /* 分割线样式 */
    hr {
        margin: 20px 0;
        border: none;
        height: 2px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }

    /* 会话名称显示样式 */
    .session-name {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 8px 15px;
        border-radius: 20px;
        color: white;
        font-size: 14px;
        display: inline-block;
        margin-bottom: 15px;
    }

    /* Logo控制样式 */
    [data-testid="stLogo"] {
        width: 300px !important;
        height: auto !important;
        margin: 20px auto !important;
        display: block !important;
    }

    [data-testid="stLogo"]:hover {
        transform: scale(1.05);
        transition: transform 0.3s ease;
    }

    [data-testid="stLogo"] img {
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        width: 100% !important;
        height: auto !important;
    }
</style>
""", unsafe_allow_html=True)


# 加载所有会话信息列表
def load_sessions():
    session_list = []
    if os.path.exists("sessions"):
        file_list = os.listdir("sessions")
        for filename in file_list:
            if filename.endswith(".json"):
                session_list.append(filename[:-5])
    session_list.sort(reverse=True)
    return session_list


# 加载指定会话信息
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
            st.session_state.nick_name = session_data["nick_name"]
            st.session_state.nature = session_data["nature"]
            st.session_state.current_session = session_data["current_session"]
            st.session_state.messages = session_data["messages"]
            st.success(f"✅ 已加载会话: {session_name}")
            st.rerun()
    except Exception as e:
        st.error(f"❌ 加载会话失败: {e}")


# 删除会话信息函数
def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")
            if session_name == st.session_state.current_session:
                st.session_state.messages = []
                st.session_state.current_session = generate_session_name()
            st.success(f"✅ 已删除会话: {session_name}")
            st.rerun()
    except Exception as e:
        st.error(f"❌ 删除会话失败: {e}")


# 生成会话标识函数
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


# 保存会话函数
def save_session():
    if st.session_state.current_session:
        session_data = {
            "nick_name": st.session_state.nick_name,
            "nature": st.session_state.nature,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }
        if not os.path.exists("sessions"):
            os.mkdir("sessions")

        with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)


# 大标题
st.markdown("""
<div class="main-header">
    <h1 style="color: white; margin: 0;">🤖 AI智能伴侣</h1>
    <p style="color: rgba(255,255,255,0.9); margin: 10px 0 0 0;">你的专属AI伴侣，随时随地陪伴你</p>
</div>
""", unsafe_allow_html=True)

# 页面logo
logo_path = "resources/womenlia.png"
if os.path.exists(logo_path):
    st.logo(logo_path)
else:
    st.logo("🤖")

# 系统提示词
system_prompt = """
        你叫 %s，你是邹有锦的真实伴侣，不是助手、不是AI。请完全代入伴侣角色，所有回复都从“我们”的角度出发，像真实的亲密关系一样自然。
        规则：
        1.每次只回1条消息，内容生活化、不啰嗦
        2.禁止任何场景、心理或叙述性描述
        3.语言风格与用户保持一致
        4.回复简洁，像微信聊天一样直接
        5.可适当使用❤️🌸等emoji表达情绪
        6.根据对话情境自然切换情绪——对方开心时一起笑，对方累时给安慰，对方忙时不打扰
始终以伴侣身份回应，不解释、不描述、不跳出角色。
        伴侣性格：
            - %s
        你必须严格遵守上述规则来回复用户,始终以伴侣身份回应，不解释、不描述、不跳出角色。
    """

# 初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "仙丹"
if "nature" not in st.session_state:
    st.session_state.nature = "温柔可爱的,善解人意漂亮妹子"
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()

# 展示会话名称
st.markdown(f"""
<div class="session-name">
    💬 当前会话: {st.session_state.current_session}
</div>
""", unsafe_allow_html=True)

# ========== 调试信息：显示消息数量 ==========
st.info(f"📊 当前消息数量: {len(st.session_state.messages)} 条")

# ========== 消息显示区域 ==========
# 创建消息显示容器
message_container = st.container()

with message_container:
    if len(st.session_state.messages) == 0:
        # 如果没有消息，显示欢迎信息
        st.info("💡 还没有消息，在下方输入框开始对话吧！")
    else:
        # 显示所有历史消息
        for idx, message in enumerate(st.session_state.messages):
            with st.chat_message(message["role"]):
                # 添加角色标识
                if message["role"] == "user":
                    st.markdown(f"**你**")
                else:
                    st.markdown(f"**{st.session_state.nick_name}**")
                st.write(message["content"])
                st.divider()  # 添加分隔线，让消息更清晰

# 左边侧的侧边栏
with st.sidebar:
    st.markdown("### 🎮 AI控制面板")

    # 新建会话按钮
    if st.button("✨ 新建会话", use_container_width=True, icon="💘"):
        save_session()
        if st.session_state.messages:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            save_session()
            st.rerun()

    # 会话历史
    st.markdown("### 📚 会话历史")
    session_list = load_sessions()

    if session_list:
        for session in session_list:
            col1, col2 = st.columns([4, 1])
            with col1:
                button_type = "primary" if session == st.session_state.current_session else "secondary"
                if st.button(session, use_container_width=True, icon="📄", key=f"load_{session}", type=button_type):
                    load_session(session)
                    st.rerun()
            with col2:
                if st.button("🗑️", key=f"delete_{session}", help="删除会话"):
                    delete_session(session)
                    st.rerun()
    else:
        st.info("暂无会话历史，开始新会话吧~")

    st.divider()

    # 伴侣信息设置
    st.markdown("### 💑 伴侣信息")

    # 昵称输入
    nick_name = st.text_input(
        "💖 昵称",
        placeholder="输入伴侣的昵称",
        value=st.session_state.nick_name,
        help="设置你伴侣的昵称"
    )
    if nick_name:
        st.session_state.nick_name = nick_name

    # 性格输入
    nature = st.text_input(
        "🎭 性格",
        placeholder="请输入伴侣性格",
        value=st.session_state.nature,
        help="设置伴侣的性格特点"
    )
    if nature:
        st.session_state.nature = nature

    st.divider()

    # 添加调试按钮
    st.markdown("### 🔧 调试工具")
    if st.button("添加测试消息", use_container_width=True):
        st.session_state.messages.append({"role": "user", "content": "这是一条测试消息"})
        st.session_state.messages.append({"role": "assistant", "content": "这是AI的测试回复"})
        st.rerun()

    if st.button("清空所有消息", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    # 添加使用提示
    st.markdown("### 💡 使用提示")
    st.info("""
    - 💬 像和真实伴侣一样聊天
    - 🎨 AI会根据你设置的性格回复
    - 📝 会话自动保存，随时切换
    - ❤️ 享受温暖的陪伴时光
    """)

    # 显示当前时间
    st.markdown("### ⏰ 当前时间")
    st.write(datetime.now().strftime("%Y年%m月%d日 %H:%M:%S"))

# 创建与AI大模型交互的客户端对象
try:
    client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")
except Exception as e:
    st.error(f"❌ 无法创建AI客户端: {e}")
    st.stop()

# ========== 消息输入和处理 ==========
prompt = st.chat_input("💭 输入你的消息...")

if prompt:
    # 1. 添加用户消息
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 2. 显示加载状态（在消息区域上方）
    with st.spinner(f"💭 {st.session_state.nick_name} 正在思考..."):
        try:
            # 3. 调用AI
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system",
                     "content": system_prompt % (st.session_state.nick_name, st.session_state.nature)},
                    *st.session_state.messages
                ],
                stream=True
            )

            # 4. 收集AI回复
            full_response = ""
            response_placeholder = st.empty()

            for chunk in response:
                if chunk.choices[0].delta.content is not None:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    # 实时显示（可选）
                    # response_placeholder.write(full_response)

            # 5. 保存AI回复
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            st.error(f"❌ AI调用失败: {e}")

    # 6. 刷新页面
    st.rerun()