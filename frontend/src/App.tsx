import React, { useEffect } from 'react'
import { useSceneStore } from './store/useSceneStore'
import { storyApi, sessionApi } from './services/api'
import SceneView from './components/SceneView'
import './App.css'

function App() {
  const { 
    story, 
    playbackState, 
    userHasInteracted,
    setStory, 
    setSessionId,
    setUserHasInteracted,
    setPlaybackState,
    reset 
  } = useSceneStore();

  useEffect(() => {
    initializeApp();
  }, []);

  const initializeApp = async () => {
    try {
      // 스토리 로드
      const storyData = await storyApi.getStory('tiger_persimmon_kr_v1');
      setStory(storyData);
      
      // 세션 시작
      const sessionData = await sessionApi.start();
      setSessionId(sessionData.session_id);
    } catch (error) {
      console.error('Failed to initialize app:', error);
    }
  };

  const handleRestart = () => {
    reset();
    initializeApp();
  };

  const handleStart = () => {
    setUserHasInteracted(true);
    setPlaybackState('idle');
  };

  if (!story) {
    return (
      <div className="loading-screen">
        <div className="loading-content">
          <h1>StoryTime</h1>
          <p>동화를 불러오는 중...</p>
        </div>
      </div>
    );
  }

  if (!userHasInteracted && playbackState === 'waiting_start') {
    return (
      <div className="start-screen">
        <div className="start-content">
          <h1>🐅 호랑이와 곶감</h1>
          <p>AI와 함께 동화를 읽어보세요!</p>
          <p className="start-description">
            나레이션과 엄마 목소리는 AI가 읽어주고,<br />
            호랑이 대사는 여러분이 직접 읽어주세요.
          </p>
          <button 
            className="start-button"
            onClick={handleStart}
          >
            동화 읽기 시작
          </button>
        </div>
      </div>
    );
  }

  if (playbackState === 'completed') {
    return (
      <div className="completion-screen">
        <div className="completion-content">
          <h1>🎉 동화 읽기 완료!</h1>
          <p>훌륭해요! 모든 장면을 다 읽었어요.</p>
          <div className="completion-actions">
            <button 
              className="restart-button"
              onClick={handleRestart}
            >
              다시 읽기
            </button>
          </div>
        </div>
        
      </div>
    );
  }

  return <SceneView />;
}

export default App
