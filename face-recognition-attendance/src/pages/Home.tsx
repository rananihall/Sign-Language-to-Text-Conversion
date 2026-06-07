import { Users, Calendar, CheckCircle, ArrowRight } from 'lucide-react';
import { getStoredUsers, getStoredAttendance } from '../utils/storage';
import { Link } from 'react-router-dom';

const Home = () => {
  const users = getStoredUsers();
  const attendance = getStoredAttendance();
  const today = new Date().toISOString().split('T')[0];
  const todayAttendance = attendance.filter((r) => r.date === today).length;

  const stats = [
    { label: 'Total Users', value: users.length, icon: Users, color: 'text-blue-500' },
    { label: "Today's Attendance", value: todayAttendance, icon: CheckCircle, color: 'text-emerald-500' },
    { label: 'Total Records', value: attendance.length, icon: Calendar, color: 'text-amber-500' },
  ];

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-3xl font-bold">Welcome Back</h2>
        <p className="text-slate-400 mt-2">Monitor and manage your face recognition attendance system.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {stats.map((stat) => (
          <div key={stat.label} className="glass-card p-6 flex items-center gap-6">
            <div className={`w-14 h-14 rounded-2xl bg-slate-800 flex items-center justify-center ${stat.color}`}>
              <stat.icon size={28} />
            </div>
            <div>
              <p className="text-sm text-slate-400 font-medium">{stat.label}</p>
              <p className="text-3xl font-bold mt-1">{stat.value}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="glass-card p-8">
          <h3 className="text-xl font-bold mb-6">Quick Actions</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Link to="/register" className="glass-card p-4 hover:bg-slate-800/50 transition-all flex flex-col gap-3">
              <div className="w-10 h-10 bg-blue-500/10 text-blue-500 rounded-lg flex items-center justify-center">
                <Users size={20} />
              </div>
              <div>
                <p className="font-bold">Register User</p>
                <p className="text-xs text-slate-400 mt-1">Enroll new student/staff face</p>
              </div>
            </Link>
            <Link to="/attendance" className="glass-card p-4 hover:bg-slate-800/50 transition-all flex flex-col gap-3">
              <div className="w-10 h-10 bg-emerald-500/10 text-emerald-500 rounded-lg flex items-center justify-center">
                <CheckCircle size={20} />
              </div>
              <div>
                <p className="font-bold">Mark Attendance</p>
                <p className="text-xs text-slate-400 mt-1">Start real-time recognition</p>
              </div>
            </Link>
          </div>
        </div>

        <div className="glass-card p-8">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-bold">Recent Records</h3>
            <Link to="/records" className="text-blue-400 text-sm hover:underline flex items-center gap-1">
              View All <ArrowRight size={14} />
            </Link>
          </div>
          <div className="space-y-4">
            {attendance.slice(0, 5).map((record) => (
              <div key={record.id} className="flex items-center justify-between p-3 rounded-xl bg-slate-800/30 border border-slate-800">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-slate-700 flex items-center justify-center font-bold text-slate-300">
                    {record.userName.charAt(0)}
                  </div>
                  <div>
                    <p className="font-medium">{record.userName}</p>
                    <p className="text-xs text-slate-500">{record.studentId}</p>
                  </div>
                </div>
                <p className="text-xs text-slate-400">{record.timestamp.split(', ')[1]}</p>
              </div>
            ))}
            {attendance.length === 0 && (
              <div className="text-center py-8 text-slate-500 italic">No recent attendance records</div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Home;
