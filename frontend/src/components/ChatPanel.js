import React, { useState, useRef, useEffect } from 'react';
import { sendMessage } from '../services/api';

function ChatPanel() {
  const [sessionId] = useState(() => `session_${Date.now()}`);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const chatEndRef = useRef(null);

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMsg = { role: 'user', content: input };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const data = await sendMessage(sessionId, userMsg.content);
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: data.content,
          sources: data.sources,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: '⚠️ 抱歉，请求失败，请检查后端服务。', error: true },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-welcome">
            <h3>👋 欢迎使用糖尿病筛查智能问答</h3>
            <p>您可以问我关于糖尿病预防、筛查指标、饮食建议等相关问题。</p>
            <div className="suggestions">
              {['糖尿病早期有哪些症状？', '空腹血糖多少算正常？', '哪些人群需要定期筛查糖尿病？'].map((q, i) => (
                <button key={i} className="suggestion-btn" onClick={() => setInput(q)}>
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            <div className="message-avatar">{msg.role === 'user' ? '👤' : '🤖'}</div>
            <div className="message-content">
              <p>{msg.content}</p>
              {msg.sources?.length > 0 && (
                <details className="msg-sources">
                  <summary>📚 参考来源 ({msg.sources.length})</summary>
                  {msg.sources.map((s, j) => (
                    <div key={j} className="source-chip">
                      <span>{s.source}</span>
                      {s.page && <span> P.{s.page}</span>}
                    </div>
                  ))}
                </details>
              )}
            </div>
          </div>
        ))}
        {loading && <div className="message assistant"><div className="message-avatar">🤖</div><div className="message-content"><p>思考中...</p></div></div>}
        <div ref={chatEndRef} />
      </div>
      <div className="chat-input-area">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="输入您的问题..."
          rows={2}
          disabled={loading}
        />
        <button onClick={handleSend} disabled={loading || !input.trim()}>
          ➤
        </button>
      </div>
    </div>
  );
}

export default ChatPanel;
