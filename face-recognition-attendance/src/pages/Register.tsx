import React, { useRef, useState, useEffect } from 'react';
import { Camera, User, Hash, Briefcase, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react';
import { loadModels, detectFace } from '../utils/faceApi';
import { saveUser } from '../utils/storage';
import { useNavigate } from 'react-router-dom';

const Register = () => {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [isModelLoading, setIsModelLoading] = useState(true);
  const [isCapturing, setIsCapturing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    studentId: '',
    department: '',
  });
  const navigate = useNavigate();

  useEffect(() => {
    const init = async () => {
      try {
        await loadModels();
        setIsModelLoading(false);
        startVideo();
      } catch (err) {
        setError('Failed to load face recognition models');
      }
    };
    init();
    return () => stopVideo();
  }, []);

  const startVideo = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    } catch (err) {
      setError('Could not access webcam. Please ensure permissions are granted.');
    }
  };

  const stopVideo = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      const stream = videoRef.current.srcObject as MediaStream;
      stream.getTracks().forEach((track) => track.stop());
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!videoRef.current) return;

    setIsCapturing(true);
    setError(null);

    try {
      const detection = await detectFace(videoRef.current);
      if (!detection) {
        setError('No face detected. Please position yourself in front of the camera.');
        setIsCapturing(false);
        return;
      }

      const newUser = {
        id: crypto.randomUUID(),
        ...formData,
        faceDescriptors: [Array.from(detection.descriptor)],
        registeredAt: new Date().toLocaleString(),
      };

      saveUser(newUser);
      setSuccess(true);
      setTimeout(() => navigate('/'), 2000);
    } catch (err) {
      setError('An error occurred during registration.');
    } finally {
      setIsCapturing(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      <div>
        <h2 className="text-3xl font-bold">Register User</h2>
        <p className="text-slate-400 mt-2">Create a new profile by capturing face data.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="glass-card overflow-hidden">
          <div className="aspect-video relative bg-slate-900 flex items-center justify-center">
            {isModelLoading ? (
              <div className="flex flex-col items-center gap-3">
                <Loader2 className="w-8 h-8 text-blue-500 animate-spin" />
                <p className="text-sm text-slate-400">Loading AI Models...</p>
              </div>
            ) : (
              <>
                <video
                  ref={videoRef}
                  autoPlay
                  muted
                  playsInline
                  className="w-full h-full object-cover grayscale-[0.3]"
                />
                <div className="absolute inset-0 border-[20px] border-slate-950/30 pointer-events-none" />
                <div className="absolute top-4 right-4 px-3 py-1 bg-red-500/20 text-red-500 text-xs rounded-full flex items-center gap-2">
                  <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
                  Live Camera
                </div>
              </>
            )}
          </div>
          <div className="p-6 bg-slate-900/50">
            <h4 className="font-bold flex items-center gap-2 mb-2">
              <AlertCircle size={18} className="text-amber-500" />
              Registration Tips
            </h4>
            <ul className="text-sm text-slate-400 space-y-1 list-disc list-inside">
              <li>Ensure good lighting on your face</li>
              <li>Keep a neutral expression</li>
              <li>Look directly into the camera</li>
              <li>Avoid wearing glasses or masks</li>
            </ul>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="glass-card p-8 space-y-6">
          <div className="space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-medium text-slate-400 flex items-center gap-2">
                <User size={16} /> Full Name
              </label>
              <input
                required
                type="text"
                placeholder="John Doe"
                className="w-full bg-slate-800 border border-slate-700 rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              />
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium text-slate-400 flex items-center gap-2">
                <Hash size={16} /> Student/Staff ID
              </label>
              <input
                required
                type="text"
                placeholder="ID-12345"
                className="w-full bg-slate-800 border border-slate-700 rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all"
                value={formData.studentId}
                onChange={(e) => setFormData({ ...formData, studentId: e.target.value })}
              />
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium text-slate-400 flex items-center gap-2">
                <Briefcase size={16} /> Department
              </label>
              <select
                required
                className="w-full bg-slate-800 border border-slate-700 rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all appearance-none"
                value={formData.department}
                onChange={(e) => setFormData({ ...formData, department: e.target.value })}
              >
                <option value="">Select Department</option>
                <option value="AI">AI</option>
                <option value="AIML">AIML</option>
                <option value="CSE">CSE</option>
                <option value="IT">IT</option>
                <option value="MECHANICAL">MECHANICAL</option>
                <option value="ELECTRICAL">ELECTRICAL</option>
                <option value="TEACHER">TEACHER</option>
                <option value="ADMINISTRATION">ADMINISTRATION</option>
              </select>
            </div>
          </div>

          {error && (
            <div className="p-4 bg-red-500/10 border border-red-500/20 text-red-500 rounded-xl text-sm flex items-center gap-3">
              <AlertCircle size={18} /> {error}
            </div>
          )}

          {success && (
            <div className="p-4 bg-emerald-500/10 border border-emerald-500/20 text-emerald-500 rounded-xl text-sm flex items-center gap-3">
              <CheckCircle2 size={18} /> Registration successful! Redirecting...
            </div>
          )}

          <button
            type="submit"
            disabled={isCapturing || isModelLoading || success}
            className="btn-primary w-full justify-center py-4 text-lg"
          >
            {isCapturing ? (
              <>
                <Loader2 className="animate-spin" /> Capturing Data...
              </>
            ) : (
              <>
                <Camera size={20} /> Register & Capture Face
              </>
            )}
          </button>
        </form>
      </div>
    </div>
  );
};

export default Register;
