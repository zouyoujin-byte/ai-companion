# AI智能伴侣

基于Streamlit和DeepSeek API的AI对话助手。

## 功能
- 多会话管理（新建、切换、删除会话）
- 自定义伴侣昵称和性格
- 对话历史自动保存
- 流式输出，响应更快

## 技术栈
- Python
- Streamlit（前端界面）
- DeepSeek API（大模型）
- 文件系统（会话持久化）

## 运行方式

```bash
pip install streamlit openai
streamlit run 09.完整ai伴侣.py


##配置DeepSeek API密钥
本项目需要DeepSeek API密钥。请将你的密钥设置为环境变量 DEEPSEEK_API_KEY。
