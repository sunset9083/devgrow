import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface GenerateContentRequest {
  event_type: 'pr_merged' | 'release' | 'push';
  github_data: Record<string, any>;
  templates?: Record<string, string>;
}

export interface GenerateContentResponse {
  tweet?: string;
  linkedin?: string;
  changelog?: string;
}

export async function generateContent(
  request: GenerateContentRequest
): Promise<GenerateContentResponse> {
  const response = await api.post<GenerateContentResponse>(
    '/social/generate',
    request
  );
  return response.data;
}

export async function getTwitterOAuthUrl(): Promise<{ auth_url: string; state: string }> {
  const response = await api.get('/social/oauth/twitter');
  return response.data;
}

export async function getLinkedInOAuthUrl(): Promise<{ auth_url: string; state: string }> {
  const response = await api.get('/social/oauth/linkedin');
  return response.data;
}

export async function publishToTwitter(
  accessToken: string,
  content: string
): Promise<{ status: string; tweet_id: string }> {
  const response = await api.post('/social/publish/twitter', {
    access_token: accessToken,
    content,
  });
  return response.data;
}

export async function publishToLinkedIn(
  accessToken: string,
  content: string
): Promise<{ status: string; post_id: string }> {
  const response = await api.post('/social/publish/linkedin', {
    access_token: accessToken,
    content,
  });
  return response.data;
}
