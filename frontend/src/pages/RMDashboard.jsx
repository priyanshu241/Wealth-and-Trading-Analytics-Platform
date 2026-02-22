import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Users, TrendingUp, TrendingDown, DollarSign, AlertCircle } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

export default function RMDashboard() {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboard();
  }, []);

  const fetchDashboard = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get('http://localhost:8000/api/rm/dashboard', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setDashboard(response.data);
    } catch (error) {
      console.error('Failed to fetch RM dashboard:', error);
    } finally {
      setLoading(false);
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
      <div>
        <h1 className="text-3xl font-bold text-gray-900">RM Dashboard</h1>
        <p className="text-gray-600 mt-1">Manage your clients and track performance</p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total Clients</p>
              <p className="text-3xl font-bold text-gray-900">{dashboard?.total_clients || 0}</p>
            </div>
            <Users className="w-10 h-10 text-blue-500" />
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total AUM</p>
              <p className="text-3xl font-bold text-gray-900">₹{dashboard?.total_aum?.toLocaleString() || 0}</p>
            </div>
            <DollarSign className="w-10 h-10 text-green-500" />
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Pending Approvals</p>
              <p className="text-3xl font-bold text-orange-600">{dashboard?.pending_approvals || 0}</p>
            </div>
            <AlertCircle className="w-10 h-10 text-orange-500" />
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Avg Returns</p>
              <p className="text-3xl font-bold text-purple-600">
                {dashboard?.top_performers?.[0]?.returns_pct?.toFixed(2) || 0}%
              </p>
            </div>
            <TrendingUp className="w-10 h-10 text-purple-500" />
          </div>
        </div>
      </div>

      {/* Top Performers */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <TrendingUp className="w-5 h-5 mr-2 text-green-600" />
            Top Performers
          </h3>
          {dashboard?.top_performers?.length > 0 ? (
            <div className="space-y-3">
              {dashboard.top_performers.map((client, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-green-50 rounded-lg">
                  <div>
                    <p className="font-semibold text-gray-900">{client.client_name}</p>
                    <p className="text-sm text-gray-600">Portfolio: ₹{client.portfolio_value.toLocaleString()}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-semibold text-green-600">+{client.returns_pct.toFixed(2)}%</p>
                    <p className="text-sm text-gray-600">₹{client.total_pnl.toLocaleString()}</p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500 text-center py-8">No clients yet</p>
          )}
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <TrendingDown className="w-5 h-5 mr-2 text-red-600" />
            Needs Attention
          </h3>
          {dashboard?.underperformers?.length > 0 ? (
            <div className="space-y-3">
              {dashboard.underperformers.map((client, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-red-50 rounded-lg">
                  <div>
                    <p className="font-semibold text-gray-900">{client.client_name}</p>
                    <p className="text-sm text-gray-600">Portfolio: ₹{client.portfolio_value.toLocaleString()}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-semibold text-red-600">{client.returns_pct.toFixed(2)}%</p>
                    <p className="text-sm text-gray-600">₹{client.total_pnl.toLocaleString()}</p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500 text-center py-8">All clients performing well</p>
          )}
        </div>
      </div>

      {/* Client Performance Chart */}
      {dashboard?.top_performers?.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Client Performance Comparison</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={dashboard.top_performers}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="client_name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="portfolio_value" fill="#0ea5e9" name="Portfolio Value (₹)" />
              <Bar dataKey="returns_pct" fill="#10b981" name="Returns (%)" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}