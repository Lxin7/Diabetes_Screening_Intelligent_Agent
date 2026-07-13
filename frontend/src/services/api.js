import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
});

/**
 * 提交糖尿病筛查请求
 */
export async function submitScreening(data) {
  const response = await api.post('/screenings', data);
  return response.data;
}

/**
 * 获取筛查记录
 */
export async function getScreening(id) {
  const response = await api.get(`/screenings/${id}`);
  return response.data;
}

/**
 * 获取筛查记录列表
 */
export async function listScreenings(patientId, skip = 0, limit = 20) {
  const response = await api.get('/screenings', {
    params: { patient_id: patientId, skip, limit },
  });
  return response.data;
}

/**
 * 发送 RAG 问答消息
 */
export async function sendMessage(sessionId, message) {
  const response = await api.post('/chat', { session_id: sessionId, message });
  return response.data;
}

/**
 * 获取会话历史
 */
export async function getChatHistory(sessionId) {
  const response = await api.get(`/chat/${sessionId}/history`);
  return response.data;
}

export default api;
