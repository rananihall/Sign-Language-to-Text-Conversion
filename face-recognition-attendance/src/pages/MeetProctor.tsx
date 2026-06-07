import React, { useRef, useState, useEffect, useCallback } from 'react';
import { Monitor, AlertTriangle, Users, Loader2, ShieldAlert, StopCircle } from 'lucide-react';
import { loadModels, detectAllFacesMeet, getFaceMatcher } from '../utils/faceApi';
import { getStoredUsers } from '../utils/storage';
import { motion, AnimatePresence } from 'framer-motion';

interface ParticipantStatus {
  id: string;
  name: string;
  status: 'focused' | 'distracted';
  lastSeen: number;
}

const MeetProctor = () => {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [isModelLoading, setIsModelLoading] = useState(true);
  const [isProctoring, setIsProctoring] = useState(false);
  const [participants, setParticipants] = useState<Map<string, ParticipantStatus>>(new Map());
  const [alerts, setAlerts] = useState<{ id: string; message: string; time: string }[]>([]);
  const scanIntervalRef = useRef<number | null>(null);

  useEffect(() => {
    const init = async () => {
      try {
        await loadModels();
        setIsModelLoading(false);
      } catch (err) {
        addAlert('System', 'Failed to load face recognition models');
      }
    };
    init();
    return () => stopProctoring();
  }, []);

  const addAlert = (name: string, message: string) => {
    setAlerts((prev) => {
      const newAlert = { id: crypto.randomUUID(), message: `${name}: ${message}`, time: new Date().toLocaleTimeString() };
      return [newAlert, ...prev].slice(0, 10); // Keep last 10 alerts
    });
  };

  const startScreenShare = async () => {
    try {
      const stream = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: false });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        
        // Handle when user stops sharing via browser UI
        stream.getVideoTracks()[0].onended = () => {
          stopProctoring();
        };

        setIsProctoring(true);
        addAlert('System', 'Proctoring session started');
        startScanning();
      }
    } catch (err) {
      addAlert('System', 'Screen sharing was denied or failed');
    }
  };

  const stopProctoring = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      const stream = videoRef.current.srcObject as MediaStream;
      stream.getTracks().forEach((track) => track.stop());
      videoRef.current.srcObject = null;
    }
    if (scanIntervalRef.current) {
      clearInterval(scanIntervalRef.current);
      scanIntervalRef.current = null;
    }
    setIsProctoring(false);
    addAlert('System', 'Proctoring session ended');
  };

  const processFrame = useCallback(async () => {
    if (!videoRef.current || videoRef.current.readyState !== 4) return;

    try {
      const detections = await detectAllFacesMeet(videoRef.current);
      const users = getStoredUsers();
      const faceMatcher = users.length > 0 ? getFaceMatcher(users) : null;

      const currentTime = Date.now();
      const currentParticipants = new Map<string, ParticipantStatus>();

      detections.forEach((detection, index) => {
        let participantName = `Participant ${index + 1}`;
        let participantId = `unknown_${index}`;

        if (faceMatcher) {
          const bestMatch = faceMatcher.findBestMatch(detection.descriptor);
          if (bestMatch.label !== 'unknown') {
            const user = users.find((u) => u.id === bestMatch.label);
            if (user) {
              participantName = user.name;
              participantId = user.id;
            }
          }
        }

        // Basic attention heuristic:
        // We can analyze landmarks for head pose, but for simplicity:
        // if face is detected with high confidence, they are looking at the screen.
        // We can also check jaw outline or nose position.
        const landmarks = detection.landmarks;
        const nose = landmarks.getNose();
        const jawOutline = landmarks.getJawOutline();
        
        // Check if nose is relatively centered between jaw edges to determine focus
        const leftJaw = jawOutline[0];
        const rightJaw = jawOutline[jawOutline.length - 1];
        const noseTip = nose[3]; // rough tip of nose

        const distLeft = Math.abs(noseTip.x - leftJaw.x);
        const distRight = Math.abs(rightJaw.x - noseTip.x);
        const ratio = distLeft / (distRight || 1); // Avoid div by 0

        // If ratio is extremely skewed (e.g., < 0.4 or > 2.5), they are looking away
        const isDistracted = ratio < 0.3 || ratio > 3.0;

        currentParticipants.set(participantId, {
          id: participantId,
          name: participantName,
          status: isDistracted ? 'distracted' : 'focused',
          lastSeen: currentTime,
        });

        if (isDistracted) {
          addAlert(participantName, 'Appears distracted or looking away');
        }
      });

      setParticipants((prev) => {
        const updated = new Map(prev);
        // Update detected participants
        currentParticipants.forEach((val, key) => updated.set(key, val));
        
        // Mark as distracted if not seen for > 5 seconds
        updated.forEach((val, key) => {
          if (!currentParticipants.has(key) && currentTime - val.lastSeen > 5000) {
            if (val.status !== 'distracted') {
              updated.set(key, { ...val, status: 'distracted' });
              addAlert(val.name, 'No longer visible on screen');
            }
          }
        });
        return updated;
      });

    } catch (err) {
      console.error('Detection error:', err);
    }
  }, []);

  const startScanning = () => {
    if (scanIntervalRef.current) clearInterval(scanIntervalRef.current);
    scanIntervalRef.current = window.setInterval(processFrame, 2000); // scan every 2 seconds
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold">Meet Proctoring</h2>
          <p className="text-slate-400 mt-2">Track participant attention during online classes.</p>
        </div>
        <div className="px-4 py-2 bg-indigo-500/10 text-indigo-500 rounded-full text-sm font-medium flex items-center gap-2">
          <ShieldAlert size={18} /> Active Monitoring
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 glass-card overflow-hidden flex flex-col">
          <div className="aspect-[16/9] bg-slate-950 relative flex-1">
            {isModelLoading ? (
              <div className="absolute inset-0 flex flex-col items-center justify-center gap-3">
                <Loader2 className="w-10 h-10 text-indigo-500 animate-spin" />
                <p className="text-slate-400">Loading AI Models...</p>
              </div>
            ) : (
              <>
                <video
                  ref={videoRef}
                  autoPlay
                  muted
                  playsInline
                  className="w-full h-full object-contain"
                />
                
                {!isProctoring && (
                  <div className="absolute inset-0 flex items-center justify-center bg-slate-900/80 backdrop-blur-sm">
                    <div className="text-center space-y-4">
                      <Monitor className="w-16 h-16 text-slate-500 mx-auto" />
                      <p className="text-slate-400">Share your Google Meet window to start tracking</p>
                      <button onClick={startScreenShare} className="btn-primary bg-indigo-500 hover:bg-indigo-600 border-indigo-500/50 mx-auto">
                        <Monitor size={20} /> Start Proctoring
                      </button>
                    </div>
                  </div>
                )}
              </>
            )}
          </div>
          <div className="p-4 bg-slate-900 border-t border-slate-800 flex justify-between items-center">
            <div className="flex items-center gap-2 text-slate-400 text-sm">
              <Users size={16} /> 
              <span>{Array.from(participants.values()).filter(p => Date.now() - p.lastSeen < 10000).length} Active Participants</span>
            </div>
            {isProctoring && (
              <button onClick={stopProctoring} className="px-4 py-2 bg-red-500/10 text-red-500 hover:bg-red-500/20 rounded-xl text-sm font-medium transition-colors flex items-center gap-2">
                <StopCircle size={18} /> Stop Session
              </button>
            )}
          </div>
        </div>

        <div className="space-y-6">
          <div className="glass-card p-6 flex flex-col h-[300px]">
            <h3 className="font-bold flex items-center gap-2 mb-4 text-indigo-400">
              <AlertTriangle size={20} />
              Live Alerts
            </h3>
            <div className="flex-1 overflow-y-auto space-y-3 pr-2">
              <AnimatePresence>
                {alerts.length === 0 ? (
                  <p className="text-slate-500 text-sm text-center mt-10">No alerts yet.</p>
                ) : (
                  alerts.map((alert) => (
                    <motion.div
                      key={alert.id}
                      initial={{ opacity: 0, x: 20 }}
                      animate={{ opacity: 1, x: 0 }}
                      className="p-3 bg-red-500/10 border border-red-500/20 rounded-xl"
                    >
                      <div className="text-xs text-slate-500 mb-1">{alert.time}</div>
                      <div className="text-sm font-medium text-slate-200">{alert.message}</div>
                    </motion.div>
                  ))
                )}
              </AnimatePresence>
            </div>
          </div>

          <div className="glass-card p-6 flex flex-col h-[300px]">
            <h3 className="font-bold flex items-center gap-2 mb-4">
              <Users size={20} />
              Participant Status
            </h3>
            <div className="flex-1 overflow-y-auto space-y-3 pr-2">
              {participants.size === 0 ? (
                <p className="text-slate-500 text-sm text-center mt-10">Waiting for participants...</p>
              ) : (
                Array.from(participants.values()).map((p) => (
                  <div key={p.id} className="flex items-center justify-between p-3 bg-slate-800/50 rounded-xl border border-slate-700/50">
                    <span className="font-medium text-sm truncate pr-2">{p.name}</span>
                    <span className={`text-xs px-2 py-1 rounded-full ${
                      p.status === 'focused' ? 'bg-emerald-500/10 text-emerald-400' : 'bg-red-500/10 text-red-400'
                    }`}>
                      {p.status}
                    </span>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MeetProctor;
