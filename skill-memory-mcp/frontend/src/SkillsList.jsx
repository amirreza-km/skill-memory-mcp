import { useState, useEffect } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom';

export default function SkillsList() {
  const [skills, setSkills] = useState([]);

  useEffect(() => {
    fetchSkills();
  }, []);

  const fetchSkills = () => {
    axios.get('http://localhost:8000/api/skills')
      .then(res => setSkills(res.data))
      .catch(err => console.error(err));
  };

  const toggleStatus = (id) => {
    axios.post(`http://localhost:8000/api/skills/${id}/toggle`)
      .then(() => fetchSkills())
      .catch(err => console.error(err));
  };

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Skills Library</h1>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Name</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Uses</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Success Rate</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {skills.map(skill => (
              <tr key={skill.id}>
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="text-sm font-medium text-indigo-600">
                    <Link to={`/skills/${skill.id}`}>{skill.name}</Link>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{skill.uses}</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{(skill.success_rate * 100).toFixed(1)}%</td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${skill.active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                    {skill.active ? 'Active' : 'Inactive'}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                  <button onClick={() => toggleStatus(skill.id)} className="text-indigo-600 hover:text-indigo-900 ml-4">
                    {skill.active ? 'Deactivate' : 'Activate'}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
