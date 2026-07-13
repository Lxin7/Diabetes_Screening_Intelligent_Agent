import React, { useState } from 'react';
import { submitScreening } from '../services/api';

function ScreeningForm() {
  const [form, setForm] = useState({
    patient_id: '',
    glucose: '',
    bmi: '',
    age: '',
    blood_pressure: '',
    family_history: 0,
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const data = await submitScreening({
        ...form,
        glucose: parseFloat(form.glucose),
        bmi: parseFloat(form.bmi),
        age: parseInt(form.age, 10),
        blood_pressure: parseFloat(form.blood_pressure),
        family_history: parseInt(form.family_history, 10),
      });
      setResult(data);
    } catch (err) {
      setError(err.response?.data?.detail || '请求失败，请检查后端服务是否启动');
    } finally {
      setLoading(false);
    }
  };

  const riskColor = {
    low: '#22c55e',
    medium: '#f59e0b',
    high: '#ef4444',
    unknown: '#6b7280',
  };

  const riskLabel = {
    low: '低风险',
    medium: '中风险',
    high: '高风险',
    unknown: '未知',
  };

  return (
    <div className="screening-container">
      <div className="form-card">
        <h2>📋 患者信息录入</h2>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>患者ID</label>
            <input name="patient_id" value={form.patient_id} onChange={handleChange} required placeholder="如: P001" />
          </div>
          <div className="form-row">
            <div className="form-group">
              <label>血糖值 (mmol/L)</label>
              <input name="glucose" type="number" step="0.1" value={form.glucose} onChange={handleChange} required placeholder="正常空腹: 3.9-6.1" />
            </div>
            <div className="form-group">
              <label>BMI</label>
              <input name="bmi" type="number" step="0.1" value={form.bmi} onChange={handleChange} required placeholder="正常: 18.5-24" />
            </div>
          </div>
          <div className="form-row">
            <div className="form-group">
              <label>年龄</label>
              <input name="age" type="number" value={form.age} onChange={handleChange} required placeholder="岁" />
            </div>
            <div className="form-group">
              <label>收缩压 (mmHg)</label>
              <input name="blood_pressure" type="number" step="0.1" value={form.blood_pressure} onChange={handleChange} required placeholder="正常: 90-140" />
            </div>
          </div>
          <div className="form-group">
            <label>糖尿病家族史</label>
            <select name="family_history" value={form.family_history} onChange={handleChange}>
              <option value={0}>无</option>
              <option value={1}>有</option>
            </select>
          </div>
          <button className="submit-btn" type="submit" disabled={loading}>
            {loading ? '⏳ AI 分析中...' : '🔍 开始筛查'}
          </button>
        </form>
      </div>

      {error && <div className="result-card error">{error}</div>}

      {result && (
        <div className="result-card">
          <h2>📊 筛查结果</h2>
          <div className="risk-indicator" style={{ backgroundColor: riskColor[result.risk_level] }}>
            <span className="risk-label">{riskLabel[result.risk_level]}</span>
            <span className="risk-score">风险评分: {(result.risk_score * 100).toFixed(0)}%</span>
          </div>
          <div className="recommendation">
            <h3>💡 医生建议</h3>
            <p>{result.recommendation}</p>
          </div>
          {result.analysis_detail?.retrieved_docs?.length > 0 && (
            <details className="retrieval-details">
              <summary>📚 参考知识来源 ({result.analysis_detail.retrieved_docs.length}条)</summary>
              {result.analysis_detail.retrieved_docs.map((doc, i) => (
                <div key={i} className="source-item">
                  <span className="source-label">{doc.source}</span>
                  <p>{doc.content}...</p>
                </div>
              ))}
            </details>
          )}
        </div>
      )}
    </div>
  );
}

export default ScreeningForm;
