// frontend/src/components/AddHoldingModal.jsx
import React, { useState } from 'react';
import { portfolioAPI } from '../services/api';
import { X } from 'lucide-react';

export default function AddHoldingModal({ onClose, onSuccess }) {
  const [formData, setFormData] = useState({
    asset_type: 'equity',
    symbol: '',
    asset_name: '',
    quantity: '',
    average_buy_price: '',
    exchange: 'NSE',
    isin: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await portfolioAPI.addHolding({
        ...formData,
        quantity: parseFloat(formData.quantity),
        average_buy_price: parseFloat(formData.average_buy_price)
      });
      onSuccess();
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to add holding');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-md w-full max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          {/* Header */}
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold text-gray-900">Add New Holding</h2>
            <button onClick={onClose} className="text-gray-400 hover:text-gray-600">
              <X className="w-6 h-6" />
            </button>
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-4">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Asset Type *
              </label>
              <select
                name="asset_type"
                value={formData.asset_type}
                onChange={handleChange}
                className="input-field"
                required
              >
                <option value="equity">Equity</option>
                <option value="mutual_fund">Mutual Fund</option>
                <option value="crypto">Crypto</option>
                <option value="fixed_deposit">Fixed Deposit</option>
                <option value="gold">Gold</option>
                <option value="bonds">Bonds</option>
                <option value="etf">ETF</option>
                <option value="other">Other</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Symbol *
              </label>
              <input
                type="text"
                name="symbol"
                value={formData.symbol}
                onChange={handleChange}
                className="input-field"
                placeholder="e.g., RELIANCE, TCS"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Asset Name *
              </label>
              <input
                type="text"
                name="asset_name"
                value={formData.asset_name}
                onChange={handleChange}
                className="input-field"
                placeholder="e.g., Reliance Industries"
                required
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Quantity *
                </label>
                <input
                  type="number"
                  name="quantity"
                  value={formData.quantity}
                  onChange={handleChange}
                  className="input-field"
                  placeholder="10"
                  step="0.01"
                  min="0.01"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Avg Buy Price *
                </label>
                <input
                  type="number"
                  name="average_buy_price"
                  value={formData.average_buy_price}
                  onChange={handleChange}
                  className="input-field"
                  placeholder="2450.50"
                  step="0.01"
                  min="0.01"
                  required
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Exchange
              </label>
              <select
                name="exchange"
                value={formData.exchange}
                onChange={handleChange}
                className="input-field"
              >
                <option value="NSE">NSE</option>
                <option value="BSE">BSE</option>
                <option value="MCX">MCX</option>
                <option value="Other">Other</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                ISIN (Optional)
              </label>
              <input
                type="text"
                name="isin"
                value={formData.isin}
                onChange={handleChange}
                className="input-field"
                placeholder="INE002A01018"
              />
            </div>

            <div className="flex gap-3 pt-4">
              <button
                type="button"
                onClick={onClose}
                className="flex-1 btn-secondary"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading}
                className="flex-1 btn-primary disabled:opacity-50"
              >
                {loading ? 'Adding...' : 'Add Holding'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}