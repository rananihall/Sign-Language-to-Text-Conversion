import { NavLink } from 'react-router-dom';
import { Home, UserPlus, Camera, History, Users, Monitor } from 'lucide-react';

const Navbar = () => {
  const navItems = [
    { to: '/', icon: Home, label: 'Dashboard' },
    { to: '/register', icon: UserPlus, label: 'Register' },
    { to: '/attendance', icon: Camera, label: 'Mark Attendance' },
    { to: '/proctor', icon: Monitor, label: 'Meet Proctoring' },
    { to: '/records', icon: History, label: 'Records' },
  ];

  return (
    <nav className="fixed left-0 top-0 h-screen w-64 glass-card border-l-0 rounded-l-none z-50 p-6 flex flex-col gap-8">
      <div className="flex items-center gap-3 px-2">
        <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center">
          <Camera className="text-white w-6 h-6" />
        </div>
        <h1 className="text-xl font-bold tracking-tight">FaceAI</h1>
      </div>

      <div className="flex flex-col gap-2">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
          >
            <item.icon size={20} />
            <span className="font-medium">{item.label}</span>
          </NavLink>
        ))}
      </div>

      <div className="mt-auto pt-6 border-t border-slate-800">
        <div className="flex items-center gap-3 px-2 text-slate-400">
          <Users size={20} />
          <span className="text-sm">System Ready</span>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
