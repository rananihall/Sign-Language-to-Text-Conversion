import React, { useRef, useState, useEffect, useCallback } from 'react';
import { Camera, CheckCircle2, AlertCircle, Loader2, UserCheck, ShieldCheck, Play, Pause } from 'lucide-react';
import { loadModels, detectFace, getFaceMatcher } from '../utils/faceApi';
import { getStoredUsers, saveAttendance } from '../utils/storage';
import { motion, AnimatePresence } from 'framer-motion';

const Attendance = () => {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [isModelLoading, setIsModelLoading] = useState(true);
  const [isAutoScanning, setIsAutoScanning] = useState(false);
  const [status, setStatus] = useState<{ type: 'idle' | 'success' | 'error'; message: string }>({
    type: 'idle',
    message: 'Position your face in front of the camera',
  });
  const [identifiedUser, setIdentifiedUser] = useState<any>(null);
  const scanIntervalRef = useRef<number | null>(null);

  useEffect(() => {
    const init = async () => {
      try {
        await loadModels();
        setIsModelLoading(false);
        startVideo();
      } catch (err) {
        setStatus({ type: 'error', message: 'Failed to load face recognition models' });
      }
    };
    init();
    return () => {
      stopVideo();
      stopAutoScan();
    };
  }, []);

  const startVideo = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    } catch (err) {
      setStatus({ type: 'error', message: 'Webcam access denied' });
    }
  };

  const stopVideo = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      const stream = videoRef.current.srcObject as MediaStream;
      stream.getTracks().forEach((track) => track.stop());
    }
  };

  const processFrame = useCallback(async () => {
    if (!videoRef.current) return;

    try {
      const detection = await detectFace(videoRef.current);
      if (!detection) {
        setStatus({ type: 'idle', message: 'Scanning for faces...' });
        return;
      }

      const users = getStoredUsers();
      if (users.length === 0) {
        setStatus({ type: 'error', message: 'No registered users found.' });
        return;
      }

      const faceMatcher = getFaceMatcher(users);
      const bestMatch = faceMatcher.findBestMatch(detection.descriptor);

      if (bestMatch.label !== 'unknown') {
        const user = users.find((u) => u.id === bestMatch.label);
        if (user) {
          const success = saveAttendance({
            id: crypto.randomUUID(),
            userId: user.id,
            userName: user.name,
            studentId: user.studentId,
            timestamp: new Date().toLocaleString(),
            date: new Date().toISOString().split('T')[0],
          });

          setIdentifiedUser(user);
          if (success) {
            setStatus({ type: 'success', message: `Attendance marked: ${user.name}` });
          } else {
            setStatus({ type: 'success', message: `Already marked today: ${user.name}` });
          }
          
          // Pause scanning briefly after a successful detection
          stopAutoScan();
          setTimeout(() => {
            if (isAutoScanning) {
              setIdentifiedUser(null);
              startAutoScan();
            }
          }, 3000);
        }
      } else {
        setStatus({ type: 'error', message: 'Face not recognized.' });
      }
    } catch (err) {
      console.error(err);
    }
  }, [isAutoScanning]);

  const startAutoScan = () => {
    if (scanIntervalRef.current) clearInterval(scanIntervalRef.current);
    setIsAutoScanning(true);
    setStatus({ type: 'idle', message: 'Auto-scan active. Looking for faces...' });
    scanIntervalRef.current = window.setInterval(processFrame, 1000);
  };

  const stopAutoScan = () => {
    if (scanIntervalRef.current) {
      clearInterval(scanIntervalRef.current);
      scanIntervalRef.current = null;
    }
    setIsAutoScanning(false);
    if (!identifiedUser) {
      setStatus({ type: 'idle', message: 'Auto-scan paused.' });
    }
  };

  const toggleAutoScan = () => {
    if (isAutoScanning) {
      stopAutoScan();
    } else {
      setIdentifiedUser(null);
      startAutoScan();
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold">Mark Attendance</h2>
          <p className="text-slate-400 mt-2">Continuous scanning for automatic verification.</p>
        </div>
        <div className="px-4 py-2 bg-blue-500/10 text-blue-500 rounded-full text-sm font-medium flex items-center gap-2">
          <ShieldCheck size={18} /> Secure Local Processing
        </div>
      </div>

      <div className="grid grid-cols-1 gap-8">
        <div className="glass-card overflow-hidden relative">
          <div className="aspect-[16/9] bg-slate-900 relative">
            {isModelLoading ? (
              <div className="absolute inset-0 flex flex-col items-center justify-center gap-3">
                <Loader2 className="w-10 h-10 text-blue-500 animate-spin" />
                <p className="text-slate-400">Initializing Biometric Module...</p>
              </div>
            ) : (
              <>
                <video
                  ref={videoRef}
                  autoPlay
                  muted
                  playsInline
                  className="w-full h-full object-cover grayscale-[0.2]"
                />
                
                {/* Recognition Overlay */}
                <div className="absolute inset-0 flex items-center justify-center">
                  <div className={`w-64 h-64 border-2 rounded-3xl relative transition-colors duration-300 ${isAutoScanning ? 'border-blue-500/50' : 'border-slate-500/50'}`}>
                    <div className={`absolute top-0 left-0 w-8 h-8 border-t-4 border-l-4 -ml-1 -mt-1 rounded-tl-lg transition-colors duration-300 ${isAutoScanning ? 'border-blue-500' : 'border-slate-500'}`} />
                    <div className={`absolute top-0 right-0 w-8 h-8 border-t-4 border-r-4 -mr-1 -mt-1 rounded-tr-lg transition-colors duration-300 ${isAutoScanning ? 'border-blue-500' : 'border-slate-500'}`} />
                    <div className={`absolute bottom-0 left-0 w-8 h-8 border-b-4 border-l-4 -ml-1 -mb-1 rounded-bl-lg transition-colors duration-300 ${isAutoScanning ? 'border-blue-500' : 'border-slate-500'}`} />
                    <div className={`absolute bottom-0 right-0 w-8 h-8 border-b-4 border-r-4 -mr-1 -mb-1 rounded-br-lg transition-colors duration-300 ${isAutoScanning ? 'border-blue-500' : 'border-slate-500'}`} />
                    
                    {isAutoScanning && (
                      <motion.div 
                        initial={{ top: 0 }}
                        animate={{ top: '100%' }}
                        transition={{ duration: 1.5, repeat: Infinity, ease: "linear" }}
                        className="absolute left-0 right-0 h-1 bg-blue-500 shadow-[0_0_15px_#3b82f6]"
                      />
                    )}
                  </div>
                </div>

                <div className="absolute bottom-6 left-1/2 -translate-x-1/2 w-full max-w-md px-6">
                  <AnimatePresence mode="wait">
                    <motion.div
                      key={status.message}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -10 }}
                      className={`p-4 rounded-2xl backdrop-blur-md flex items-center gap-3 shadow-2xl border ${
                        status.type === 'success' 
                          ? 'bg-emerald-500/20 border-emerald-500/30 text-emerald-400' 
                          : status.type === 'error'
                          ? 'bg-red-500/20 border-red-500/30 text-red-400'
                          : 'bg-slate-900/80 border-slate-700 text-slate-300'
                      }`}
                    >
                      {status.type === 'success' ? <CheckCircle2 size={20} /> : status.type === 'error' ? <AlertCircle size={20} /> : <UserCheck size={20} />}
                      <span className="font-medium text-sm">{status.message}</span>
                    </motion.div>
                  </AnimatePresence>
                </div>
              </>
            )}
          </div>
          
          <div className="p-6 bg-slate-900/80 flex items-center justify-between border-t border-slate-800">
            <div className="flex items-center gap-4">
              {identifiedUser && (
                <motion.div 
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="flex items-center gap-3 px-4 py-2 bg-slate-800 rounded-xl border border-slate-700"
                >
                  <div className="w-8 h-8 rounded-full bg-blue-500 flex items-center justify-center font-bold text-xs">
                    {identifiedUser.name.charAt(0)}
                  </div>
                  <div>
                    <p className="text-xs text-slate-400">Recognized</p>
                    <p className="text-sm font-bold">{identifiedUser.name}</p>
                  </div>
                </motion.div>
              )}
            </div>
            
            <button
              onClick={toggleAutoScan}
              disabled={isModelLoading}
              className={`btn-primary flex items-center gap-2 ${isAutoScanning ? 'bg-red-500 hover:bg-red-600 border-red-500/50' : 'bg-blue-500 hover:bg-blue-600'}`}
            >
              {isAutoScanning ? (
                <>
                  <Pause size={20} /> Stop Auto-Scan
                </>
              ) : (
                <>
                  <Play size={20} /> Start Auto-Scan
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Attendance;
