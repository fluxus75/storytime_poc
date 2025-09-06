import axios from 'axios';
import type { Story } from '../types';

const API_BASE = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE,
});

export const storyApi = {
  getStory: async (storyId: string): Promise<Story> => {
    const response = await api.get(`/story/${storyId}`);
    return response.data;
  },
};

export const sessionApi = {
  start: async (): Promise<{ session_id: string }> => {
    const response = await api.post('/session/start');
    return response.data;
  },
};

export const recordApi = {
  upload: async (sessionId: string, sceneId: number, audioBlob: Blob): Promise<{ raw_audio_url: string }> => {
    const formData = new FormData();
    formData.append('session_id', sessionId);
    formData.append('scene_id', sceneId.toString());
    formData.append('audio', audioBlob, 'recording.webm');
    
    const response = await api.post('/record/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
  
  runSTT: async (sessionId: string, sceneId: number, rawAudioUrl: string) => {
    const response = await api.post('/stt/run', {
      session_id: sessionId,
      scene_id: sceneId,
      raw_audio_url: rawAudioUrl,
    });
    return response.data;
  },
};

export const ttsApi = {
  run: async (sessionId: string, sceneId: number, text: string, voiceId: string) => {
    const response = await api.post('/tts/run', {
      session_id: sessionId,
      scene_id: sceneId,
      text,
      voice_id: voiceId,
    });
    return response.data;
  },
};

export const renderApi = {
  createPlaylist: async (sessionId: string) => {
    const response = await api.post('/render/playlist', { session_id: sessionId });
    return response.data;
  },
  
  concat: async (playlist: string[]) => {
    const response = await api.post('/render/concat', { playlist });
    return response.data;
  },
};