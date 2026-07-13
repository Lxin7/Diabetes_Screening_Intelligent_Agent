import React, { useState } from 'react';
import ScreeningForm from './components/ScreeningForm';
import ChatPanel from './components/ChatPanel';
import './styles/App.css';

const TABS = [
  { key: 'screening', label: '🔬 糖尿病风险评估' },
  { key: 'chat', label: '💬 智能问答' },
];

function App() {
  const [activeTab, setActiveTab] = useState('screening');

  return (
    <div className="app">
      <header className="app-header">
        <h1>🩺 糖尿病筛查智能助手</h1>
        <p className="subtitle">基于 RAG 与大语言模型的辅助筛查系统</p>
      </header>

      <nav className="tab-nav">
        {TABS.map((tab) => (
          <button
            key={tab.key}
            className={`tab-btn ${activeTab === tab.key ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.key)}
          >
            {tab.label}
          </button>
        ))}
      </nav>

      <main className="app-main">
        {activeTab === 'screening' && <ScreeningForm />}
        {activeTab === 'chat' && <ChatPanel />}
      </main>
    </div>
  );
}

export default App;
