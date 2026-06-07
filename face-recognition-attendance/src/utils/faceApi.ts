import * as faceapi from '@vladmandic/face-api';

const MODEL_URL = '/models';

export const loadModels = async () => {
  try {
    await Promise.all([
      faceapi.nets.tinyFaceDetector.loadFromUri(MODEL_URL),
      faceapi.nets.faceLandmark68Net.loadFromUri(MODEL_URL),
      faceapi.nets.faceRecognitionNet.loadFromUri(MODEL_URL),
    ]);
    console.log('Models loaded successfully');
  } catch (error) {
    console.error('Error loading models:', error);
    throw error;
  }
};

export const detectFace = async (imageElement: HTMLVideoElement | HTMLImageElement) => {
  const detection = await faceapi
    .detectSingleFace(imageElement, new faceapi.TinyFaceDetectorOptions())
    .withFaceLandmarks()
    .withFaceDescriptor();
  
  return detection;
};

export const getFaceMatcher = (users: any[]) => {
  const labeledDescriptors = users.map((user) => {
    const descriptors = user.faceDescriptors.map(
      (desc: any) => new Float32Array(Object.values(desc))
    );
    return new faceapi.LabeledFaceDescriptors(user.id, descriptors);
  });

  return new faceapi.FaceMatcher(labeledDescriptors, 0.6);
};

export const detectAllFacesMeet = async (imageElement: HTMLVideoElement | HTMLImageElement) => {
  const detections = await faceapi
    .detectAllFaces(imageElement, new faceapi.TinyFaceDetectorOptions())
    .withFaceLandmarks()
    .withFaceDescriptors();
  
  return detections;
};
