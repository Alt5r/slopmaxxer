import { AnalysisResult, LeaderboardEntry } from './types';

const API_BASE = '/api';

export interface SessionStatus {
  has_session: boolean;
  message: string;
}

export async function analyzeProfile(username: string): Promise<AnalysisResult> {
  const response = await fetch(`${API_BASE}/analyze`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ username }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  return response.json();
}

export async function getLeaderboard(): Promise<LeaderboardEntry[]> {
  const response = await fetch(`${API_BASE}/leaderboard`);
  if (!response.ok) {
    throw new Error('Failed to fetch leaderboard');
  }
  return response.json();
}

export async function checkHealth(): Promise<{ status: string; session_active: boolean }> {
  const response = await fetch(`${API_BASE}/health`);
  if (!response.ok) {
    throw new Error('Backend not available');
  }
  return response.json();
}

export async function getSessionStatus(): Promise<SessionStatus> {
  const response = await fetch(`${API_BASE}/session/status`);
  if (!response.ok) {
    throw new Error('Failed to check session status');
  }
  return response.json();
}

export async function createSession(): Promise<{ success: boolean; message: string }> {
  const response = await fetch(`${API_BASE}/session/create`, {
    method: 'POST',
  });
  
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }
  
  return response.json();
}

export async function loginWithCredentials(email: string, password: string): Promise<{ success: boolean; message: string }> {
  const response = await fetch(`${API_BASE}/session/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ email, password }),
  });
  
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }
  
  return response.json();
}

export async function deleteSession(): Promise<{ success: boolean; message: string }> {
  const response = await fetch(`${API_BASE}/session`, {
    method: 'DELETE',
  });
  return response.json();
}
