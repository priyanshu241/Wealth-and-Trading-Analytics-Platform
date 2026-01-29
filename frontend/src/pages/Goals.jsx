// frontend/src/pages/Goals.jsx
import React, { useState, useEffect } from 'react';
import { goalsAPI } from '../services/api';
import { Plus, Trash2, Target, TrendingUp, Calendar } from 'lucide-react';
import { format } from 'date-fns';

export default function Goals() {
  const [goals, setGoals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);

  useEffect(() => {
    fetchGoals();
  }, []);

  const fetchGoals = async () => {
    try {
      const response = await goalsAPI.getGoals();
      setGoals(response.data);
    } catch (error) {
      console.error('Failed to fetch goals:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteGoal = async (id) => {
    if (!confirm('Are you sure you want to delete this goal?')) return;
    
    try {
      await goalsAPI.deleteGoal(id);
      await fetchGoals();
    } catch (error) {
      alert('Failed to delete goal');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Financial Goals</h1>
          <p className="text-gray-600 mt-1">Plan and track your financial objectives</p>
        </div>
        <button 
          onClick={() => setShowAddModal(true)}
          className="btn-primary flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          Add Goal
        </button>
      </div>

      {goals.length > 0 ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {goals.map((goal) => {
            const progress = (goal.current_amount / goal.target_amount) * 100;
            const isAchieved = goal.is_achieved;
            const monthsRemaining = Math.max(0, Math.ceil(
              (new Date(goal.target_date) - new Date()) / (1000 * 60 * 60 * 24 * 30)
            ));

            return (
              <div key={goal.id} className="card">
                <div className="flex justify-between items-start mb-4">
                  <div className="flex items-start gap-3">
                    <div className={`p-3 rounded-lg ${isAchieved ? 'bg-green-100' : 'bg-primary-100'}`}>
                      <Target className={`w-6 h-6 ${isAchieved ? 'text-green-600' : 'text-primary-600'}`} />
                    </div>
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">{goal.goal_name}</h3>
                      <p className="text-sm text-gray-600">
                        Target: ₹{goal.target_amount.toLocaleString()}
                      </p>
                    </div>
                  </div>
                  <button
                    onClick={() => handleDeleteGoal(goal.id)}
                    className="text-gray-400 hover:text-red-600"
                  >
                    <Trash2 className="w-5 h-5" />
                  </button>
                </div>

                {/* Progress Bar */}
                <div className="mb-4">
                  <div className="flex justify-between text-sm mb-2">
                    <span className="text-gray-600">Progress</span>
                    <span className="font-semibold text-gray-900">{progress.toFixed(1)}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-3">
                    <div 
                      className={`h-3 rounded-full ${isAchieved ? 'bg-green-600' : 'bg-primary-600'}`}
                      style={{ width: `${Math.min(100, progress)}%` }}
                    ></div>
                  </div>
                </div>

                {/* Stats */}
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div className="bg-gray-50 p-3 rounded-lg">
                    <p className="text-xs text-gray-600 mb-1">Current Amount</p>
                    <p className="text-lg font-bold text-gray-900">₹{goal.current_amount.toLocaleString()}</p>
                  </div>
                  <div className="bg-gray-50 p-3 rounded-lg">
                    <p className="text-xs text-gray-600 mb-1">Monthly SIP</p>
                    <p className="text-lg font-bold text-primary-600">₹{goal.monthly_investment_required.toLocaleString()}</p>
                  </div>
                </div>

                {/* Footer */}
                <div className="flex justify-between items-center pt-4 border-t">
                  <div className="flex items-center gap-2 text-sm text-gray-600">
                    <Calendar className="w-4 h-4" />
                    <span>{format(new Date(goal.target_date), 'MMM dd, yyyy')}</span>
                  </div>
                  <div className="text-sm">
                    {isAchieved ? (
                      <span className="text-green-600 font-semibold">✓ Achieved</span>
                    ) : (
                      <span className="text-gray-600">{monthsRemaining} months left</span>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        <div className="card text-center py-12">
          <Target className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <p className="text-gray-500 mb-4">No financial goals yet</p>
          <button onClick={() => setShowAddModal(true)} className="btn-primary">
            Create Your First Goal
          </button>
        </div>
      )}

      {/* Add Goal Modal */}
      {showAddModal && (
        <AddGoalModal
          onClose={() => setShowAddModal(false)}
          onSuccess={() => {
            setShowAddModal(false);
            fetchGoals();
          }}
        />
      )}
    </div>
  );
}

function AddGoalModal({ onClose, onSuccess }) {
  const [formData, setFormData] = useState({
    goal_name: '',
    target_amount: '',
    target_date: '',
    expected_return_rate: '12'
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      await goalsAPI.createGoal({
        ...formData,
        target_amount: parseFloat(formData.target_amount),
        target_date: new Date(formData.target_date).toISOString(),
        expected_return_rate: parseFloat(formData.expected_return_rate)
      });
      onSuccess();
    } catch (error) {
      alert('Failed to create goal');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-md w-full p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Create New Goal</h2>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Goal Name *
            </label>
            <input
              type="text"
              value={formData.goal_name}
              onChange={(e) => setFormData({ ...formData, goal_name: e.target.value })}
              className="input-field"
              placeholder="e.g., House Down Payment"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Target Amount (₹) *
            </label>
            <input
              type="number"
              value={formData.target_amount}
              onChange={(e) => setFormData({ ...formData, target_amount: e.target.value })}
              className="input-field"
              placeholder="500000"
              min="1"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Target Date *
            </label>
            <input
              type="date"
              value={formData.target_date}
              onChange={(e) => setFormData({ ...formData, target_date: e.target.value })}
              className="input-field"
              min={new Date().toISOString().split('T')[0]}
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Expected Return (% p.a.)
            </label>
            <input
              type="number"
              value={formData.expected_return_rate}
              onChange={(e) => setFormData({ ...formData, expected_return_rate: e.target.value })}
              className="input-field"
              placeholder="12"
              step="0.1"
              min="0"
            />
          </div>

          <div className="flex gap-3 pt-4">
            <button type="button" onClick={onClose} className="flex-1 btn-secondary">
              Cancel
            </button>
            <button type="submit" disabled={loading} className="flex-1 btn-primary">
              {loading ? 'Creating...' : 'Create Goal'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}