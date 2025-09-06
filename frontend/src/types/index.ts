export interface Scene {
  scene_id: number;
  role: string;
  speaker_type: "AI" | "USER";
  character_voice_id: string;
  text: string;
  ai_audio_url?: string;
}

export interface Story {
  story_id: string;
  title: string;
  language: string;
  scenes: Scene[];
}

export interface SessionRecord {
  scene_id: number;
  raw_audio_url: string;
  stt_text: string;
  stt_confidence: number;
  status: string;
}

export type PlaybackState = "waiting_start" | "idle" | "ai_playing" | "ai_waiting" | "user_ready" | "listening" | "paused" | "user_cooldown" | "completed";