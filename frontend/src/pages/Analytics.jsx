// frontend/src/pages/Analytics.jsx
import React, { useState, useEffect } from 'react';
import { analyticsAPI } from '../services/api';
import { TrendingUp, Activity, Target, Award } from 'lucide-react';

export default function Analytics() {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMetrics();
  }, []);

  const fetchMetrics = async () => {
    try {
      const response = await analyticsAPI.getPerformanceMetrics();
      setMetrics(response.data);
    } catch (error) {
      console.error('Failed to fetch metrics:', error);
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
        <h1 className="text-3xl font-bold text-gray-900">Performance Analytics</h1>
        <p className="text-gray-600 mt-1">Detailed analysis of your investment performance</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="card">
          <div className="flex items-center gap-3 mb-2">
            <TrendingUp className="w-8 h-8 text-primary-600" />
            <h3 className="font-semibold text-gray-700">XIRR</h3>
          </div>
          <p className="text-3xl font-bold text-primary-600">{metrics?.xirr?.toFixed(2) || 0}%</p>
          <p className="text-sm text-gray-600 mt-1">Annualized Returns</p>
        </div>

        <div className="card">
          <div className="flex items-center gap-3 mb-2">
            <Activity className="w-8 h-8 text-green-600" />
            <h3 className="font-semibold text-gray-700">CAGR</h3>
          </div>
          <p className="text-3xl font-bold text-green-600">{metrics?.cagr?.toFixed(2) || 0}%</p>
          <p className="text-sm text-gray-600 mt-1">Compound Growth</p>
        </div>

        <div className="card">
          <div className="flex items-center gap-3 mb-2">
            <Target className="w-8 h-8 text-purple-600" />
            <h3 className="font-semibold text-gray-700">Total Returns</h3>
          </div>
          <p className="text-3xl font-bold text-purple-600">{metrics?.percentage_returns?.toFixed(2) || 0}%</p>
          <p className="text-sm text-gray-600 mt-1">Overall Performance</p>
        </div>

        <div className="card">
          <div className="flex items-center gap-3 mb-2">
            <Award className="w-8 h-8 text-orange-600" />
            <h3 className="font-semibold text-gray-700">Absolute Gain</h3>
          </div>
          <p className="text-3xl font-bold text-orange-600">₹{metrics?.absolute_returns?.toLocaleString() || 0}</p>
          <p className="text-sm text-gray-600 mt-1">Total Profit</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Investment Summary</h3>
          <div className="space-y-3">
            <div className="flex justify-between items-center pb-3 border-b">
              <span className="text-gray-600">Total Invested</span>
              <span className="font-semibold text-gray-900">₹{metrics?.total_invested?.toLocaleString() || 0}</span>
            </div>
            <div className="flex justify-between items-center pb-3 border-b">
              <span className="text-gray-600">Current Value</span>
              <span className="font-semibold text-gray-900">₹{metrics?.current_value?.toLocaleString() || 0}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Profit/Loss</span>
              <span className={`font-semibold ${metrics?.absolute_returns >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                ₹{metrics?.absolute_returns?.toLocaleString() || 0}
              </span>
            </div>
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Key Insights</h3>
          <div className="space-y-3 text-sm">
            <div className="p-3 bg-blue-50 rounded-lg">
              <p className="text-blue-900">
                📈 Your portfolio has grown at a CAGR of <strong>{metrics?.cagr?.toFixed(2) || 0}%</strong>
              </p>
            </div>
            <div className="p-3 bg-green-50 rounded-lg">
              <p className="text-green-900">
                💰 You've earned <strong>₹{metrics?.absolute_returns?.toLocaleString() || 0}</strong> in total returns
              </p>
            </div>
            <div className="p-3 bg-purple-50 rounded-lg">
              <p className="text-purple-900">
                🎯 XIRR of <strong>{metrics?.xirr?.toFixed(2) || 0}%</strong> shows your time-weighted returns
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}