import { useState } from 'react';
import { getStoredAttendance, clearAllData } from '../utils/storage';
import { Calendar, Search, Download, Trash2, User, Clock, Hash } from 'lucide-react';

const Records = () => {
  const [records, setRecords] = useState(getStoredAttendance());
  const [searchTerm, setSearchTerm] = useState('');
  const [dateFilter, setDateFilter] = useState('');

  const filteredRecords = records.filter((record) => {
    const matchesSearch = record.userName.toLowerCase().includes(searchTerm.toLowerCase()) || 
                         record.studentId.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesDate = dateFilter ? record.date === dateFilter : true;
    return matchesSearch && matchesDate;
  });

  const handleClearData = () => {
    if (window.confirm('Are you sure you want to clear all user data and attendance records? This action cannot be undone.')) {
      clearAllData();
      setRecords([]);
    }
  };

  const downloadCSV = () => {
    const headers = ['User Name', 'Student ID', 'Date', 'Time'];
    const csvData = filteredRecords.map(r => [r.userName, r.studentId, r.date, r.timestamp.split(', ')[1]]);
    
    let csvContent = "data:text/csv;charset=utf-8," 
      + headers.join(",") + "\n"
      + csvData.map(e => e.join(",")).join("\n");

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `attendance_records_${new Date().toLocaleDateString()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-3xl font-bold">Attendance Records</h2>
          <p className="text-slate-400 mt-2">History of all successful biometric authentications.</p>
        </div>
        <div className="flex items-center gap-3">
          <button 
            onClick={downloadCSV}
            className="btn-secondary"
          >
            <Download size={18} /> Export CSV
          </button>
          <button 
            onClick={handleClearData}
            className="px-4 py-2 bg-red-500/10 text-red-500 hover:bg-red-500/20 transition-all rounded-xl border border-red-500/20 flex items-center gap-2"
          >
            <Trash2 size={18} /> Clear System
          </button>
        </div>
      </div>

      <div className="glass-card p-6 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="relative col-span-1 md:col-span-2">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" size={18} />
          <input
            type="text"
            placeholder="Search by name or ID..."
            className="w-full bg-slate-800/50 border border-slate-700 rounded-xl pl-12 pr-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
        <div className="relative">
          <Calendar className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" size={18} />
          <input
            type="date"
            className="w-full bg-slate-800/50 border border-slate-700 rounded-xl pl-12 pr-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all appearance-none"
            value={dateFilter}
            onChange={(e) => setDateFilter(e.target.value)}
          />
        </div>
        <div className="flex items-center justify-center bg-blue-500/10 border border-blue-500/20 text-blue-400 rounded-xl font-bold">
          {filteredRecords.length} Records Found
        </div>
      </div>

      <div className="glass-card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-800/50 text-slate-400 border-b border-slate-800">
                <th className="px-6 py-4 font-semibold text-sm uppercase tracking-wider">
                  <div className="flex items-center gap-2"><User size={14} /> User</div>
                </th>
                <th className="px-6 py-4 font-semibold text-sm uppercase tracking-wider">
                  <div className="flex items-center gap-2"><Hash size={14} /> ID</div>
                </th>
                <th className="px-6 py-4 font-semibold text-sm uppercase tracking-wider">
                  <div className="flex items-center gap-2"><Calendar size={14} /> Date</div>
                </th>
                <th className="px-6 py-4 font-semibold text-sm uppercase tracking-wider">
                  <div className="flex items-center gap-2"><Clock size={14} /> Time</div>
                </th>
                <th className="px-6 py-4 font-semibold text-sm uppercase tracking-wider text-right">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/50">
              {filteredRecords.map((record) => (
                <tr key={record.id} className="hover:bg-slate-800/30 transition-colors group">
                  <td className="px-6 py-5">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-full bg-slate-800 group-hover:bg-slate-700 transition-colors flex items-center justify-center font-bold text-blue-400 border border-slate-700">
                        {record.userName.charAt(0)}
                      </div>
                      <span className="font-semibold text-slate-200">{record.userName}</span>
                    </div>
                  </td>
                  <td className="px-6 py-5 text-slate-400 font-mono text-sm">{record.studentId}</td>
                  <td className="px-6 py-5 text-slate-400">{record.date}</td>
                  <td className="px-6 py-5 text-slate-400">{record.timestamp.split(', ')[1]}</td>
                  <td className="px-6 py-5 text-right">
                    <span className="px-3 py-1 bg-emerald-500/10 text-emerald-500 rounded-full text-xs font-bold border border-emerald-500/20 uppercase tracking-tighter">
                      Authenticated
                    </span>
                  </td>
                </tr>
              ))}
              {filteredRecords.length === 0 && (
                <tr>
                  <td colSpan={5} className="px-6 py-12 text-center text-slate-500 italic">
                    No attendance records match your filters.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Records;
