// frontend/src/pages/Dashboard.jsx
import React, { useState, useEffect } from 'react';
import { analyticsAPI } from '../services/api';
import { 
  TrendingUp, TrendingDown, Wallet, Target, 
  PieChart, BarChart3, ArrowUpRight, ArrowDownRight 
} from 'lucide-react';
import { PieChart as RechartsPie, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

const COLORS = ['#0ea5e9', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444', '#6366f1'];

export default function Dashboard() {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [indices, setIndices] = useState({});

  useEffect(() => {
    fetchDashboardData();
    fetchMarketIndices();
    
    // Refresh every 30 seconds
    const interval = setInterval(() => {
      fetchDashboardData();
      fetchMarketIndices();
    }, 30000);
    
    return () => clearInterval(interval);
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await analyticsAPI.getDashboard();
      setDashboard(response.data);
    } catch (error) {
      console.error('Failed to fetch dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchMarketIndices = async () => {
    try {
      const response = await analyticsAPI.getMarketIndices();
      setIndices(response.data);
    } catch (error) {
      console.error('Failed to fetch indices:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  const { summary, asset_allocation, top_gainers, top_losers, performance_metrics, diversification } = dashboard || {};

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Portfolio Dashboard</h1>
        <p className="text-gray-600 mt-1">Track your wealth and investments in real-time</p>
      </div>

      {/* Market Indices */}
      {Object.keys(indices).length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {Object.entries(indices).map(([name, data]) => (
            <div key={name} className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">{name}</p>
                  <p className="text-2xl font-bold text-gray-900">
                    {data.ltp?.toFixed(2) || '-'}
                  </p>
                </div>
                <div className={`flex items-center ${data.change_percent >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {data.change_percent >= 0 ? <ArrowUpRight className="w-5 h-5" /> : <ArrowDownRight className="w-5 h-5" />}
                  <span className="ml-1 font-semibold">{Math.abs(data.change_percent || 0).toFixed(2)}%</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total Invested</p>
              <p className="text-2xl font-bold text-gray-900">₹{summary?.total_invested?.toLocaleString() || 0}</p>
            </div>
            <Wallet className="w-10 h-10 text-blue-500" />
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Current Value</p>
              <p className="text-2xl font-bold text-gray-900">₹{summary?.current_value?.toLocaleString() || 0}</p>
            </div>
            <TrendingUp className="w-10 h-10 text-green-500" />
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total P&L</p>
              <p className={`text-2xl font-bold ${summary?.total_pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                ₹{summary?.total_pnl?.toLocaleString() || 0}
              </p>
              <p className={`text-sm ${summary?.total_returns_percentage >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {summary?.total_returns_percentage?.toFixed(2) || 0}%
              </p>
            </div>
            {summary?.total_pnl >= 0 ? 
              <TrendingUp className="w-10 h-10 text-green-500" /> :
              <TrendingDown className="w-10 h-10 text-red-500" />
            }
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Today's P&L</p>
              <p className={`text-2xl font-bold ${summary?.today_pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                ₹{summary?.today_pnl?.toLocaleString() || 0}
              </p>
              <p className={`text-sm ${summary?.today_pnl_percentage >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {summary?.today_pnl_percentage?.toFixed(2) || 0}%
              </p>
            </div>
            <BarChart3 className="w-10 h-10 text-purple-500" />
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Asset Allocation */}
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <PieChart className="w-5 h-5 mr-2 text-primary-600" />
            Asset Allocation
          </h3>
          {asset_allocation && asset_allocation.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <RechartsPie>
                <Pie
                  data={asset_allocation}
                  dataKey="percentage"
                  nameKey="asset_type"
                  cx="50%"
                  cy="50%"
                  outerRadius={100}
                  label={(entry) => `${entry.asset_type}: ${entry.percentage.toFixed(1)}%`}
                >
                  {asset_allocation.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => `${value.toFixed(2)}%`} />
                <Legend />
              </RechartsPie>
            </ResponsiveContainer>
          ) : (
            <p className="text-gray-500 text-center py-8">No holdings yet</p>
          )}
        </div>

        {/* Diversification Score */}
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <Target className="w-5 h-5 mr-2 text-primary-600" />
            Portfolio Health
          </h3>
          <div className="space-y-4">
            <div>
              <div className="flex justify-between mb-2">
                <span className="text-sm text-gray-600">Diversification Score</span>
                <span className="text-sm font-semibold">{diversification?.score || 0}/10</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2.5">
                <div 
                  className="bg-primary-600 h-2.5 rounded-full" 
                  style={{ width: `${(diversification?.score || 0) * 10}%` }}
                ></div>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4 pt-4">
              <div className="text-center p-4 bg-gray-50 rounded-lg">
                <p className="text-2xl font-bold text-gray-900">{diversification?.asset_type_diversity || 0}</p>
                <p className="text-xs text-gray-600">Asset Types</p>
              </div>
              <div className="text-center p-4 bg-gray-50 rounded-lg">
                <p className="text-2xl font-bold text-gray-900">{diversification?.concentration_risk?.toFixed(1) || 0}%</p>
                <p className="text-xs text-gray-600">Top 3 Concentration</p>
              </div>
            </div>

            {performance_metrics?.cagr && (
              <div className="pt-4 border-t">
                <div className="flex justify-between items-center">
                  <span className="text-sm text-gray-600">CAGR</span>
                  <span className="text-lg font-bold text-primary-600">{performance_metrics.cagr}%</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Top Gainers and Losers */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Top Gainers */}
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <TrendingUp className="w-5 h-5 mr-2 text-green-600" />
            Top Gainers
          </h3>
          {top_gainers && top_gainers.length > 0 ? (
            <div className="space-y-3">
              {top_gainers.map((holding, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-green-50 rounded-lg">
                  <div>
                    <p className="font-semibold text-gray-900">{holding.symbol}</p>
                    <p className="text-sm text-gray-600">{holding.asset_name}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-semibold text-green-600">+{holding.returns_percentage.toFixed(2)}%</p>
                    <p className="text-sm text-gray-600">₹{holding.pnl.toLocaleString()}</p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500 text-center py-8">No gainers yet</p>
          )}
        </div>

        {/* Top Losers */}
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <TrendingDown className="w-5 h-5 mr-2 text-red-600" />
            Top Losers
          </h3>
          {top_losers && top_losers.length > 0 ? (
            <div className="space-y-3">
              {top_losers.map((holding, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-red-50 rounded-lg">
                  <div>
                    <p className="font-semibold text-gray-900">{holding.symbol}</p>
                    <p className="text-sm text-gray-600">{holding.asset_name}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-semibold text-red-600">{holding.returns_percentage.toFixed(2)}%</p>
                    <p className="text-sm text-gray-600">₹{holding.pnl.toLocaleString()}</p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500 text-center py-8">No losers</p>
          )}
        </div>
      </div>
    </div>
  );
}