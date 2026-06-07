export interface User {
  id: string;
  name: string;
  studentId: string;
  department: string;
  faceDescriptors: number[][];
  registeredAt: string;
}

export interface AttendanceRecord {
  id: string;
  userId: string;
  userName: string;
  studentId: string;
  timestamp: string;
  date: string;
}

const STORAGE_KEYS = {
  USERS: 'face_recognition_users',
  ATTENDANCE: 'face_recognition_attendance',
};

export const getStoredUsers = (): User[] => {
  const users = localStorage.getItem(STORAGE_KEYS.USERS);
  return users ? JSON.parse(users) : [];
};

export const saveUser = (user: User) => {
  const users = getStoredUsers();
  users.push(user);
  localStorage.setItem(STORAGE_KEYS.USERS, JSON.stringify(users));
};

export const getStoredAttendance = (): AttendanceRecord[] => {
  const attendance = localStorage.getItem(STORAGE_KEYS.ATTENDANCE);
  return attendance ? JSON.parse(attendance) : [];
};

export const saveAttendance = (record: AttendanceRecord) => {
  const attendance = getStoredAttendance();
  // Prevent duplicate attendance for the same user on the same day
  const alreadyMarked = attendance.some(
    (r) => r.userId === record.userId && r.date === record.date
  );

  if (!alreadyMarked) {
    attendance.unshift(record);
    localStorage.setItem(STORAGE_KEYS.ATTENDANCE, JSON.stringify(attendance));
    return true;
  }
  return false;
};

export const clearAllData = () => {
  localStorage.removeItem(STORAGE_KEYS.USERS);
  localStorage.removeItem(STORAGE_KEYS.ATTENDANCE);
};
