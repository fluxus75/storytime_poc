import React, { useEffect, useState } from 'react';
import { useSceneStore } from '../store/useSceneStore';
import { useAudioManager } from '../hooks/useAudioManager';
import { recordApi, ttsApi } from '../services/api';
import MicIndicator from './MicIndicator';
import styles from './SceneView.module.css';

const SceneView: React.FC = () => {
  const {
    story,
    currentSceneIndex,
    sessionId,
    playbackState,
    setPlaybackState,
    setIsRecording,
    nextScene,
    startCooldown,
    addRecordedScene,
    getCurrentScene,
    isUserScene,
    isLastScene,
  } = useSceneStore();

  const { playAudio, stopAudio, startRecording, stopRecording } = useAudioManager();
  const [silenceTimer, setSilenceTimer] = useState<NodeJS.Timeout | null>(null);

  const currentScene = getCurrentScene();

  useEffect(() => {
    if (!currentScene) return;

    const handleSceneTransition = async () => {
      if (currentScene.speaker_type === 'AI') {
        setPlaybackState('ai_playing');
        
        try {
          const audioUrl = `http://localhost:8000${currentScene.ai_audio_url}`;
          await playAudio(audioUrl);
          
          // 오디오 재생 완료 후 3초 대기 상태로 전환
          setPlaybackState('ai_waiting');
          setTimeout(() => {
            if (isLastScene()) {
              setPlaybackState('completed');
            } else {
              nextScene();
            }
          }, 3000);
        } catch (error) {
          console.error('Failed to play AI audio:', error);
        }
      } else {
        setTimeout(() => {
          setPlaybackState('user_ready');
          setTimeout(() => {
            handleStartRecording();
          }, 1000);
        }, 1000);
      }
    };

    if (playbackState === 'idle') {
      handleSceneTransition();
    }
  }, [currentScene, playbackState]);

  const handleStartRecording = async () => {
    try {
      await startRecording();
      setPlaybackState('listening');
      setIsRecording(true);
      startSilenceTimer();
    } catch (error) {
      console.error('Failed to start recording:', error);
    }
  };

  const handleStopRecording = async () => {
    if (silenceTimer) {
      clearTimeout(silenceTimer);
      setSilenceTimer(null);
    }

    try {
      const audioBlob = await stopRecording();
      setIsRecording(false);
      
      if (sessionId && currentScene) {
        const uploadResult = await recordApi.upload(sessionId, currentScene.scene_id, audioBlob);
        await recordApi.runSTT(sessionId, currentScene.scene_id, uploadResult.raw_audio_url);
        await ttsApi.run(sessionId, currentScene.scene_id, currentScene.text, currentScene.character_voice_id);
        
        addRecordedScene(currentScene.scene_id);
        startCooldown();
      }
    } catch (error) {
      console.error('Failed to process recording:', error);
    }
  };

  const startSilenceTimer = () => {
    if (silenceTimer) clearTimeout(silenceTimer);
    
    const timer = setTimeout(() => {
      setPlaybackState('paused');
    }, 3000);
    
    setSilenceTimer(timer);
  };

  const handleContinueReading = () => {
    setPlaybackState('listening');
    startSilenceTimer();
  };

  const handleFinishReading = () => {
    handleStopRecording();
  };

  if (!currentScene) {
    return <div>Loading...</div>;
  }

  return (
    <div className={styles.sceneContainer}>
      <div className={styles.imageSection}>
        <img 
          src={`/images/scene${currentScene.scene_id}.png`}
          alt={`Scene ${currentScene.scene_id}`}
          className={styles.sceneImage}
        />
      </div>
      
      <div className={styles.contentSection}>
        <MicIndicator />
        
        <div className={styles.textArea}>
          <div className={styles.sceneHeader}>
            <h2 className={styles.storyTitle}>{story?.title}</h2>
            <span className={styles.sceneNumber}>Scene {currentScene.scene_id}</span>
          </div>
          
          <div className={styles.dialogueContainer}>
            <div className={styles.characterName}>
              {currentScene.role === 'narration' ? '나레이션' : 
               currentScene.role === 'mother' ? '엄마' : 
               currentScene.role === 'tiger' ? '호랑이' : currentScene.role}
            </div>
            <p className={styles.dialogueText}>{currentScene.text}</p>
          </div>
        </div>
        
        <div className={styles.controlArea}>
          {playbackState === 'ai_waiting' && (
            <div className={styles.statusMessage}>
              <div className={styles.progressBar}>
                <div className={styles.progressFill}></div>
              </div>
              <p>3초 후 넘어갑니다</p>
            </div>
          )}
          
          {playbackState === 'user_ready' && (
            <div className={styles.statusMessage}>
              <p>잠시 후 녹음이 시작됩니다...</p>
            </div>
          )}
          
          {playbackState === 'listening' && (
            <div className={styles.recordingControls}>
              <button 
                className={styles.finishButton}
                onClick={handleFinishReading}
              >
                읽기 완료
              </button>
            </div>
          )}
          
          {playbackState === 'paused' && (
            <div className={styles.pauseControls}>
              <button 
                className={styles.continueButton}
                onClick={handleContinueReading}
              >
                계속 읽기
              </button>
              <button 
                className={styles.finishButton}
                onClick={handleFinishReading}
              >
                읽기 완료
              </button>
            </div>
          )}
          
          {playbackState === 'user_cooldown' && (
            <div className={styles.statusMessage}>
              <p>다음 장면으로 이동합니다... ({useSceneStore.getState().cooldownTimer}초)</p>
            </div>
          )}
          
          {playbackState === 'completed' && (
            <div className={styles.completionControls}>
              <button className={styles.replayButton}>
                전체 이야기 듣기
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default SceneView;