import React from 'react';
import { useSceneStore } from '../store/useSceneStore';
import styles from './MicIndicator.module.css';

const MicIndicator: React.FC = () => {
  const { playbackState, isRecording } = useSceneStore();

  const getMicStatus = () => {
    switch (playbackState) {
      case 'user_ready':
        return { text: '듣고 있어요', color: '#656EE3', pulse: true };
      case 'listening':
        return { text: '읽고 계세요', color: '#4CAF50', pulse: true };
      case 'paused':
        return { text: '일시정지', color: '#FF9800', pulse: false };
      default:
        return null;
    }
  };

  const status = getMicStatus();
  
  if (!status) return null;

  return (
    <div className={styles.micIndicator}>
      <div 
        className={`${styles.micBadge} ${status.pulse ? styles.pulse : ''}`}
        style={{ backgroundColor: status.color }}
      >
        <span className={styles.micIcon}>🎤</span>
        <span>{status.text}</span>
      </div>
    </div>
  );
};

export default MicIndicator;