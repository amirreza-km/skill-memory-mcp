import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import { ArrowLeft } from 'lucide-react';

export default function SkillDetail() {
  const { id } = useParams();
  const [skill, setSkill] = useState(null);

  useEffect(() => {
    axios.get(`http://localhost:8000/api/skills/${id}`)
      .then(res => setSkill(res.data))
      .catch(err => console.error(err));
  }, [id]);

  if (!skill) return <div>Loading...</div>;

  return (
    <div>
      <div className="mb-6 flex items-center">
        <Link to="/skills" className="text-gray-500 hover:text-gray-700 mr-4">
          <ArrowLeft className="w-5 h-5" />
        </Link>
        <h1 className="text-2xl font-bold text-gray-900">{skill.name}</h1>
        <span className={`ml-4 px-2 py-1 text-xs font-semibold rounded-full ${skill.active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
          {skill.active ? 'Active' : 'Inactive'}
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-200">
              <h3 className="text-lg font-medium text-gray-900">Skill Content (Markdown)</h3>
            </div>
            <div className="p-6 bg-gray-50">
              <pre className="whitespace-pre-wrap text-sm text-gray-800 font-mono">
                {skill.content}
              </pre>
            </div>
          </div>
        </div>

        <div>
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 mb-6">
            <div className="px-6 py-4 border-b border-gray-200">
              <h3 className="text-lg font-medium text-gray-900">Metrics</h3>
            </div>
            <div className="p-6 space-y-4">
              <div>
                <p className="text-sm font-medium text-gray-500">Total Uses</p>
                <p className="mt-1 text-2xl font-bold text-gray-900">{skill.uses}</p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">Success Rate</p>
                <p className="mt-1 text-2xl font-bold text-indigo-600">{(skill.success_rate * 100).toFixed(1)}%</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200">
            <div className="px-6 py-4 border-b border-gray-200">
              <h3 className="text-lg font-medium text-gray-900">Version History</h3>
            </div>
            <div className="p-6">
              <ul className="space-y-4">
                {skill.versions.map(v => (
                  <li key={v.version} className="flex justify-between items-center text-sm">
                    <span className="font-medium text-gray-900">v{v.version}</span>
                    <span className="text-gray-500">{new Date(v.created_at).toLocaleDateString()}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
