import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { adminAPI } from '../utils/api';
import { LineChart, Line, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import './AdminDashboard.css';

const COLORS = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#43e97b'];

const DEPARTMENTS = [
  'ALL',
  'CSE AI & Robotics (BRS)',
  'CSE Core (BCE)',
  'Electronics (BEE)',
  'CSE AI & ML (BAI)',
  'Cybersecurity (BYB)',
  'Cyber Physical Systems (BPS)'
];

const DESIGNATIONS = [
  'Dean',
  'Associate Dean',
  'Assistant Dean',
  'Head of Department (HOD)',
  'Professor',
  'Associate Professor',
  'Assistant Professor',
  'Controller of Examinations',
  'Academic Coordinator',
  'Placement Officer',
  'Training Officer',
  'Librarian',
  'Technical Officer',
  'Administrative Officer',
  'Hostel Warden',
  'Accountant',
  'Finance Officer'
];

const AdminDashboard = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [stats, setStats] = useState(null);
  const [qaPairs, setQaPairs] = useState([]);
  const [notHelpfulQueries, setNotHelpfulQueries] = useState([]);
  const [reports, setReports] = useState([]);
  const [trends, setTrends] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);
  const [editingQA, setEditingQA] = useState(null);
  
  const { user, logout } = useAuth();

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [statsRes, qaRes, notHelpfulRes, reportsRes, trendsRes] = await Promise.all([
        adminAPI.getDashboard(),
        adminAPI.getQAPairs(),
        adminAPI.getNotHelpful(50),
        adminAPI.getReports(),
        adminAPI.getTrends(7),
      ]);

      setStats(statsRes.data);
      setQaPairs(qaRes.data.qa_pairs);
      setNotHelpfulQueries(notHelpfulRes.data.queries);
      setReports(reportsRes.data.reports);
      setTrends(trendsRes.data.trends);
    } catch (error) {
      console.error('Error loading data:', error);
    }
    setLoading(false);
  };

  const handleLogout = () => {
    logout();
  };

  if (loading) {
    return <div className="loading">Loading dashboard...</div>;
  }

  return (
    <div className="admin-container">
      <div className="admin-header">
        <div>
          <h1>V-GPT Admin Dashboard</h1>
          <p>Logged in as {user.email}</p>
        </div>
        <button onClick={handleLogout} className="btn btn-secondary">
          Logout
        </button>
      </div>

      <div className="admin-tabs">
        <button
          className={`tab ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          Overview
        </button>
        <button
          className={`tab ${activeTab === 'qa' ? 'active' : ''}`}
          onClick={() => setActiveTab('qa')}
        >
          Q&A Management
        </button>
        <button
          className={`tab ${activeTab === 'feedback' ? 'active' : ''}`}
          onClick={() => setActiveTab('feedback')}
        >
          Not Helpful ({notHelpfulQueries.length})
        </button>
        <button
          className={`tab ${activeTab === 'complaints' ? 'active' : ''}`}
          onClick={() => setActiveTab('complaints')}
        >
          Complaints ({reports.length})
        </button>
        <button
          className={`tab ${activeTab === 'analytics' ? 'active' : ''}`}
          onClick={() => setActiveTab('analytics')}
        >
          Analytics
        </button>
      </div>

      <div className="admin-content">
        {activeTab === 'overview' && (
          <OverviewTab stats={stats} trends={trends} />
        )}
        {activeTab === 'qa' && (
          <QAManagementTab
            qaPairs={qaPairs}
            onRefresh={loadData}
            showAddModal={showAddModal}
            setShowAddModal={setShowAddModal}
            editingQA={editingQA}
            setEditingQA={setEditingQA}
            departments={DEPARTMENTS}
            designations={DESIGNATIONS}
          />
        )}
        {activeTab === 'feedback' && (
          <FeedbackTab 
            queries={notHelpfulQueries} 
            onRefresh={loadData}
            setEditingQA={setEditingQA}
            setShowAddModal={setShowAddModal}
            setActiveTab={setActiveTab}
          />
        )}
        {activeTab === 'complaints' && (
          <ComplaintsTab reports={reports} onRefresh={loadData} />
        )}
        {activeTab === 'analytics' && (
          <AnalyticsTab stats={stats} trends={trends} />
        )}
      </div>
    </div>
  );
};

// Overview Tab Component
const OverviewTab = ({ stats, trends }) => {
  return (
    <div className="overview-tab">
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon">📚</div>
          <div className="stat-info">
            <h3>{stats.total_qa}</h3>
            <p>Total Q&A Pairs</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon">💬</div>
          <div className="stat-info">
            <h3>{stats.total_queries}</h3>
            <p>Total Queries</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon">👍</div>
          <div className="stat-info">
            <h3>{stats.helpful_rate}%</h3>
            <p>Helpful Rate</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon">❓</div>
          <div className="stat-info">
            <h3>{stats.unanswered_count}</h3>
            <p>Unanswered</p>
          </div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-card">
          <h3>Q&A by Department</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={stats.qa_by_department}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="department" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#667eea" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-card">
          <h3>Query Trends (Last 7 Days)</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={trends}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="total" stroke="#667eea" name="Total" />
              <Line type="monotone" dataKey="answered" stroke="#28a745" name="Answered" />
              <Line type="monotone" dataKey="helpful" stroke="#764ba2" name="Helpful" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

// Q&A Management Tab Component
const QAManagementTab = ({ qaPairs, onRefresh, showAddModal, setShowAddModal, editingQA, setEditingQA, departments, designations }) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [formData, setFormData] = useState({
    question: '',
    answer: '',
    department: '',
    designation: '',
    tags: '',
  });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const filteredQA = qaPairs.filter(
    (qa) =>
      qa.question.toLowerCase().includes(searchTerm.toLowerCase()) ||
      qa.answer.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleAddQA = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    try {
      const tags = formData.tags.split(',').map((t) => t.trim()).filter((t) => t);
      
      if (editingQA) {
        await adminAPI.updateQA(editingQA.id, {
          ...formData,
          tags,
        });
        setSuccess('Q&A updated successfully!');
      } else {
        await adminAPI.createQA(
          formData.question,
          formData.answer,
          formData.department,
          formData.designation,
          tags
        );
        setSuccess('Q&A created successfully!');
      }

      setFormData({ question: '', answer: '', department: '', designation: '', tags: '' });
      setShowAddModal(false);
      setEditingQA(null);
      onRefresh();
    } catch (error) {
      if (error.response?.data?.duplicate) {
        setError(`Similar question already exists: "${error.response.data.duplicate.question}"`);
      } else {
        setError(error.response?.data?.error || 'Failed to save Q&A');
      }
    }
  };

  const handleEdit = (qa) => {
    setEditingQA(qa);
    setFormData({
      question: qa.question,
      answer: qa.answer,
      department: qa.department || '',
      designation: qa.designation || '',
      tags: qa.tags.join(', '),
    });
    setShowAddModal(true);
  };

  const handleDelete = async (qaId) => {
    if (!window.confirm('Are you sure you want to delete this Q&A pair?')) return;

    try {
      await adminAPI.deleteQA(qaId);
      onRefresh();
    } catch (error) {
      alert('Failed to delete Q&A');
    }
  };

  return (
    <div className="qa-management-tab">
      <div className="qa-header">
        <input
          type="text"
          placeholder="Search Q&A pairs..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="search-input"
        />
        <button onClick={() => setShowAddModal(true)} className="btn btn-primary">
          + Add New Q&A
        </button>
      </div>

      {success && <div className="success-message">{success}</div>}

      <div className="qa-list">
        {filteredQA.map((qa) => (
          <div key={qa.id} className="qa-item">
            <div className="qa-content">
              <h4>Q: {qa.question}</h4>
              <p>A: {qa.answer}</p>
              <div className="qa-meta">
                <span className="badge">{qa.department || 'General'}</span>
                {qa.tags && qa.tags.map((tag, idx) => (
                  <span key={idx} className="badge badge-secondary">{tag}</span>
                ))}
              </div>
            </div>
            <div className="qa-actions">
              <button onClick={() => handleEdit(qa)} className="btn btn-secondary btn-sm">
                Edit
              </button>
              <button onClick={() => handleDelete(qa.id)} className="btn btn-danger btn-sm">
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>

      {showAddModal && (
        <div className="modal-overlay" onClick={() => setShowAddModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h2>{editingQA ? 'Edit Q&A Pair' : 'Add New Q&A Pair'}</h2>
            
            {error && <div className="error-message">{error}</div>}
            
            <form onSubmit={handleAddQA}>
              <div className="form-group">
                <label>Question</label>
                <textarea
                  value={formData.question}
                  onChange={(e) => setFormData({ ...formData, question: e.target.value })}
                  required
                  rows="3"
                />
              </div>

              <div className="form-group">
                <label>Answer</label>
                <textarea
                  value={formData.answer}
                  onChange={(e) => setFormData({ ...formData, answer: e.target.value })}
                  required
                  rows="5"
                />
              </div>

              <div className="form-group">
                <label>Department *</label>
                <select
                  value={formData.department}
                  onChange={(e) => setFormData({ ...formData, department: e.target.value })}
                  required
                >
                  <option value="">Select department</option>
                  {departments.map((dept) => (
                    <option key={dept} value={dept}>
                      {dept}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Designation *</label>
                <select
                  value={formData.designation}
                  onChange={(e) => setFormData({ ...formData, designation: e.target.value })}
                  required
                >
                  <option value="">Select designation</option>
                  {designations.map((desig) => (
                    <option key={desig} value={desig}>
                      {desig}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Tags (comma-separated)</label>
                <input
                  type="text"
                  value={formData.tags}
                  onChange={(e) => setFormData({ ...formData, tags: e.target.value })}
                  placeholder="e.g., attendance, medical, exam"
                />
              </div>

              <div className="modal-actions">
                <button type="submit" className="btn btn-primary">
                  {editingQA ? 'Update' : 'Create'}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setShowAddModal(false);
                    setEditingQA(null);
                    setFormData({ question: '', answer: '', department: '', tags: '' });
                  }}
                  className="btn btn-secondary"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

// Unanswered Tab Component
// Feedback Tab Component
const FeedbackTab = ({ queries, onRefresh, setEditingQA, setShowAddModal, setActiveTab }) => {
  
  const handleEditQA = async (qaId) => {
    try {
      const response = await adminAPI.getQA(qaId);
      setEditingQA(response.data);
      setShowAddModal(true);
      setActiveTab('qa');
    } catch (error) {
      console.error('Error fetching Q&A:', error);
      alert('Failed to load Q&A for editing');
    }
  };
  
  return (
    <div className="queries-tab">
      <h2>Not Helpful Queries</h2>
      <p>Students marked these answers as not helpful. Review and improve the answers.</p>
      
      <div className="queries-list">
        {queries.length === 0 ? (
          <p className="no-data">No negative feedback! 🎉</p>
        ) : (
          queries.map((query) => (
            <div key={query.id} className="query-item">
              <div className="query-content">
                <p className="query-question"><strong>Q:</strong> {query.question}</p>
                <p className="query-answer"><strong>A:</strong> {query.answer}</p>
                <div className="query-meta">
                  <span>Confidence: {query.confidence ? (query.confidence * 100).toFixed(0) + '%' : 'N/A'}</span>
                  <span>{new Date(query.timestamp).toLocaleString()}</span>
                </div>
              </div>
              {query.matched_qa_id && (
                <div className="query-actions">
                  <button 
                    onClick={() => handleEditQA(query.matched_qa_id)}
                    className="btn btn-secondary btn-sm"
                  >
                    Edit Q&A
                  </button>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};

// Analytics Tab Component
const AnalyticsTab = ({ stats, trends }) => {
  return (
    <div className="analytics-tab">
      <h2>Detailed Analytics</h2>
      
      <div className="analytics-grid">
        <div className="chart-card">
          <h3>Feedback Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={[
                  { name: 'Helpful', value: stats.helpful_count },
                  { name: 'Not Helpful', value: stats.not_helpful_count },
                ]}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {[0, 1].map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="analytics-stats">
          <h3>Performance Metrics</h3>
          <div className="metric">
            <label>Average Confidence:</label>
            <div className="metric-value">{stats.avg_confidence}%</div>
          </div>
          <div className="metric">
            <label>Total Q&A Pairs:</label>
            <div className="metric-value">{stats.total_qa}</div>
          </div>
          <div className="metric">
            <label>Total Queries:</label>
            <div className="metric-value">{stats.total_queries}</div>
          </div>
          <div className="metric">
            <label>Helpful Rate:</label>
            <div className="metric-value">{stats.helpful_rate}%</div>
          </div>
          <div className="metric">
            <label>Unanswered:</label>
            <div className="metric-value">{stats.unanswered_count}</div>
          </div>
        </div>
      </div>
    </div>
  );
};

// Complaints Tab Component
const ComplaintsTab = ({ reports, onRefresh }) => {
  const [statusUpdate, setStatusUpdate] = useState({});

  const handleStatusChange = async (reportId, newStatus) => {
    try {
      await adminAPI.updateReportStatus(reportId, newStatus);
      setStatusUpdate({ [reportId]: newStatus });
      setTimeout(() => onRefresh(), 500);
    } catch (error) {
      console.error('Error updating report status:', error);
      alert('Failed to update report status');
    }
  };

  return (
    <div className="queries-tab">
      <h2>Reported Answers</h2>
      <p>Students have reported these answers as incorrect. Review and take action.</p>
      
      <div className="queries-list">
        {reports.length === 0 ? (
          <p className="no-data">No reports! 🎉</p>
        ) : (
          reports.map((report) => (
            <div key={report.id} className="query-item">
              <div className="query-content">
                <p className="query-question"><strong>Q:</strong> {report.question}</p>
                <p className="query-answer"><strong>A:</strong> {report.answer}</p>
                {report.message && (
                  <p className="report-message"><strong>Report Message:</strong> {report.message}</p>
                )}
                <div className="query-meta">
                  <span>Reported by: {report.reporter_email}</span>
                  <span>{new Date(report.timestamp).toLocaleString()}</span>
                  {report.matched_question && (
                    <span>Original Q&A by: {report.designation || 'Unknown'}, {report.department || 'N/A'}</span>
                  )}
                  <span className={`status-badge status-${report.status}`}>
                    Status: {report.status}
                  </span>
                </div>
              </div>
              <div className="query-actions">
                <select
                  value={statusUpdate[report.id] || report.status}
                  onChange={(e) => handleStatusChange(report.id, e.target.value)}
                  className="status-select"
                >
                  <option value="pending">Pending</option>
                  <option value="resolved">Resolved</option>
                  <option value="dismissed">Dismissed</option>
                </select>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default AdminDashboard;

