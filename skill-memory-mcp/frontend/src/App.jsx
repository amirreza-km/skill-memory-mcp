import { Routes, Route, Link } from 'react-router-dom';
import Dashboard from './Dashboard';
import SkillsList from './SkillsList';
import SkillDetail from './SkillDetail';
import { Database, List, Activity } from 'lucide-react';

function App() {
  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <div className="w-64 bg-white border-r border-gray-200">
        <div className="h-16 flex items-center px-6 border-b border-gray-200">
          <Database className="w-6 h-6 text-indigo-600 mr-2" />
          <span className="text-xl font-bold text-gray-900">Skill Memory</span>
        </div>
        <nav className="p-4 space-y-1">
          <Link to="/" className="flex items-center px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-md">
            <Activity className="w-5 h-5 mr-3" />
            Dashboard
          </Link>
          <Link to="/skills" className="flex items-center px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-md">
            <List className="w-5 h-5 mr-3" />
            Skills
          </Link>
        </nav>
      </div>

      {/* Main Content */}
      <div className="flex-1 overflow-auto">
        <main className="p-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/skills" element={<SkillsList />} />
            <Route path="/skills/:id" element={<SkillDetail />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}

export default App;
