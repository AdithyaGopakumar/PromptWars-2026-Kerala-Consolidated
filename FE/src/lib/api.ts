/**
 * Frontend API client for RecoveryAI Backend.
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export function getStoredToken(): string | null {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem('recovery_token');
}

export function setStoredToken(token: string): void {
  if (typeof window !== 'undefined') {
    localStorage.setItem('recovery_token', token);
  }
}

export function removeStoredToken(): void {
  if (typeof window !== 'undefined') {
    localStorage.removeItem('recovery_token');
    localStorage.removeItem('recovery_user');
  }
}

export function getStoredUser(): any | null {
  if (typeof window === 'undefined') return null;
  const data = localStorage.getItem('recovery_user');
  return data ? JSON.parse(data) : null;
}

export function setStoredUser(user: any): void {
  if (typeof window !== 'undefined') {
    localStorage.setItem('recovery_user', JSON.stringify(user));
  }
}

async function request<T = any>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string>),
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const baseUrl = (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1').replace(/\/+$/, '');
  const path = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;

  const response = await fetch(`${baseUrl}${path}`, {
    ...options,
    headers,
  });

  const json = await response.json();

  if (!response.ok || !json.success) {
    throw new Error(json.error?.message || json.message || 'API request failed');
  }

  return json.data;
}

export const api = {
  // Auth
  register: (data: any) => request('/auth/register', { method: 'POST', body: JSON.stringify(data) }),
  login: (data: any) => request('/auth/login', { method: 'POST', body: JSON.stringify(data) }),
  getProfile: () => request('/auth/profile'),
  updateProfile: (data: any) => request('/auth/profile', { method: 'PUT', body: JSON.stringify(data) }),

  // Crisis
  panic: (location = 'Browser Web App') => request('/crisis/panic', { method: 'POST', body: JSON.stringify({ location }) }),
  generateScript: (situation_type: string) => request('/crisis/emergency-script', { method: 'POST', body: JSON.stringify({ situation_type }) }),
  getHotlines: () => request('/crisis/hotlines'),
  getCrisisHistory: () => request('/crisis/history'),

  // Companion AI
  chat: (message: string, session_id?: string) => request('/companion/chat', { method: 'POST', body: JSON.stringify({ message, session_id }) }),
  getSessions: () => request('/companion/sessions'),
  getSessionDetail: (sessionId: string) => request(`/companion/sessions/${sessionId}`),

  // Interventions & Check-in
  checkIn: (data: any) => request('/interventions/check-in', { method: 'POST', body: JSON.stringify(data) }),
  getMoodHistory: (limit = 30) => request(`/interventions/mood-history?limit=${limit}`),

  // Education (RAG)
  askQuestion: (question: string) => request('/education/ask', { method: 'POST', body: JSON.stringify({ question }) }),
  getTopics: () => request('/education/topics'),

  // Caregiver
  linkUser: (linking_code: string) => request('/caregiver/link', { method: 'POST', body: JSON.stringify({ linking_code }) }),
  getCaregiverAlerts: () => request('/caregiver/alerts'),
  getCaregiverGuidance: (question: string) => request('/caregiver/guidance', { method: 'POST', body: JSON.stringify({ question }) }),

  // Safety Plan
  saveSafetyPlan: (data: any) => request('/safety/plan', { method: 'POST', body: JSON.stringify(data) }),
  getSafetyPlan: () => request('/safety/plan'),
};
