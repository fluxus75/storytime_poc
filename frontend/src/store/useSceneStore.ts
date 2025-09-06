import { create } from 'zustand';
import type { Scene, Story, PlaybackState } from '../types';

interface SceneStore {
  story: Story | null;
  currentSceneIndex: number;
  sessionId: string | null;
  playbackState: PlaybackState;
  isRecording: boolean;
  recordedScenes: Set<number>;
  cooldownTimer: number;
  userHasInteracted: boolean;
  
  setStory: (story: Story) => void;
  setSessionId: (sessionId: string) => void;
  setPlaybackState: (state: PlaybackState) => void;
  setIsRecording: (recording: boolean) => void;
  setUserHasInteracted: (interacted: boolean) => void;
  nextScene: () => void;
  startCooldown: () => void;
  addRecordedScene: (sceneId: number) => void;
  reset: () => void;
  
  getCurrentScene: () => Scene | null;
  isUserScene: () => boolean;
  isLastScene: () => boolean;
}

export const useSceneStore = create<SceneStore>((set, get) => ({
  story: null,
  currentSceneIndex: 0,
  sessionId: null,
  playbackState: 'waiting_start',
  isRecording: false,
  recordedScenes: new Set(),
  cooldownTimer: 0,
  userHasInteracted: false,
  
  setStory: (story) => set({ story }),
  setSessionId: (sessionId) => set({ sessionId }),
  setPlaybackState: (state) => set({ playbackState: state }),
  setIsRecording: (recording) => set({ isRecording: recording }),
  setUserHasInteracted: (interacted) => set({ userHasInteracted: interacted }),
  
  nextScene: () => {
    const { story, currentSceneIndex } = get();
    if (story && currentSceneIndex < story.scenes.length - 1) {
      set({ 
        currentSceneIndex: currentSceneIndex + 1,
        playbackState: 'idle'
      });
    } else {
      set({ playbackState: 'completed' });
    }
  },
  
  startCooldown: () => {
    set({ playbackState: 'user_cooldown', cooldownTimer: 3 });
    const timer = setInterval(() => {
      const { cooldownTimer } = get();
      if (cooldownTimer <= 1) {
        clearInterval(timer);
        get().nextScene();
      } else {
        set({ cooldownTimer: cooldownTimer - 1 });
      }
    }, 1000);
  },
  
  addRecordedScene: (sceneId) => {
    const { recordedScenes } = get();
    const newSet = new Set(recordedScenes);
    newSet.add(sceneId);
    set({ recordedScenes: newSet });
  },
  
  reset: () => set({
    story: null,
    currentSceneIndex: 0,
    sessionId: null,
    playbackState: 'waiting_start',
    isRecording: false,
    recordedScenes: new Set(),
    cooldownTimer: 0,
    userHasInteracted: false,
  }),
  
  getCurrentScene: () => {
    const { story, currentSceneIndex } = get();
    return story?.scenes[currentSceneIndex] || null;
  },
  
  isUserScene: () => {
    const scene = get().getCurrentScene();
    return scene?.speaker_type === 'USER';
  },
  
  isLastScene: () => {
    const { story, currentSceneIndex } = get();
    return story ? currentSceneIndex >= story.scenes.length - 1 : false;
  },
}));