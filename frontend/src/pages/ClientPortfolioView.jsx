import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { ArrowLeft, Send } from 'lucide-react';

export default function ClientPortfolioView() {
  const { clientId } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showProposalModal, setShowProposalModal] = useState(false);

  useEffect(() => {
    fetchClientPortfolio();
  }, [clientId]);

  const fetchClientPortfolio = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get(`http://localhost:8000/api/rm/clients/${clientId}/portfolio`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setData(response.data);
    } catch (error) {
      console.error('Failed to fetch client portfolio:', error);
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

  const { client, holdings, summary } = data || {};

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/rm/clients')} className="btn-secondary">
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{client?.name}</h1>
            <p className="text-gray-600">{client?.email}</p>
          </div>
        </div>
        <button onClick={() => setShowProposalModal(true)} className="btn-primary flex items-center gap-2">
          <Send className="w-4 h-4" />
          Propose Change
        </button>
      </div>

      {/* Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card">
          <p className="text-sm text-gray-600">Total Invested</p>
          <p className="text-3xl font-bold text-gray-900">₹{summary?.total_invested?.toLocaleString() || 0}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Current Value</p>
          <p className="text-3xl font-bold text-gray-900">₹{summary?.current_value?.toLocaleString() || 0}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Returns</p>
          <p className={`text-3xl font-bold ${summary?.total_pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
            {summary?.returns_pct?.toFixed(2)}%
          </p>
        </div>
      </div>

      {/* Holdings */}
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Holdings</h3>
        {holdings?.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Symbol</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Quantity</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Avg Price</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Current Value</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">P&L</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {holdings.map((h, i) => (
                  <tr key={i}>
                    <td className="px-6 py-4">{h.symbol}</td>
                    <td className="px-6 py-4 text-right">{h.quantity}</td>
                    <td className="px-6 py-4 text-right">₹{h.average_buy_price}</td>
                    <td className="px-6 py-4 text-right">₹{h.current_value.toLocaleString()}</td>
                    <td className={`px-6 py-4 text-right ${h.unrealized_pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      ₹{h.unrealized_pnl.toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-gray-500 text-center py-8">No holdings</p>
        )}
      </div>

      {showProposalModal && (
        <ProposalModal
          clientId={clientId}
          onClose={() => setShowProposalModal(false)}
          onSuccess={() => {
            setShowProposalModal(false);
            alert('Proposal sent to client for approval');
          }}
        />
      )}
    </div>
  );
}

function ProposalModal({ clientId, onClose, onSuccess }) {
  const [formData, setFormData] = useState({
    change_type: 'buy',
    product_type: 'CNC',
    symbol: '',
    quantity: '',
    price: '',
    target_allocation: '',
    reason: ''
  });

  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const token = localStorage.getItem('token');
      await axios.post(
        'http://localhost:8000/api/rm/proposals',
        {
          client_id: parseInt(clientId),
          change_type: formData.change_type,
          reason: formData.reason,
          details: JSON.stringify({
            symbol: formData.symbol,
            quantity: Number(formData.quantity),
            price: Number(formData.price),
            product_type: formData.product_type,
            target_allocation: formData.target_allocation
              ? Number(formData.target_allocation)
              : undefined
          })
        },
        {
          headers: { Authorization: `Bearer ${token}` }
        }
      );

      onSuccess();
    } catch (error) {
      alert('Failed to create proposal');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-md w-full p-6">
        <h2 className="text-2xl font-bold mb-6">Propose Change</h2>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">Change Type</label>
            <select
              value={formData.change_type}
              onChange={(e) => setFormData({ ...formData, change_type: e.target.value })}
              className="input-field"
            >
              <option value="buy">Buy</option>
              <option value="sell">Sell</option>
              <option value="rebalance">Rebalance</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Product Type</label>
            <select
              value={formData.product_type}
              onChange={(e) =>
                setFormData({ ...formData, product_type: e.target.value })
              }
              className="input-field"
            >
              <option value="CNC">Delivery (CNC)</option>
              <option value="MIS">Intraday (MIS)</option>
              <option value="FUT">Futures</option>
              <option value="OPT">Options</option>
            </select>
          </div>


          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

            <div>
              <label className="block text-sm font-medium mb-1">Symbol</label>
              <input
                type="text"
                value={formData.symbol}
                onChange={(e) => setFormData({ ...formData, symbol: e.target.value })}
                className="input-field"
                placeholder="RELIANCE"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Quantity</label>
              <input
                type="number"
                value={formData.quantity}
                onChange={(e) => setFormData({ ...formData, quantity: e.target.value })}
                className="input-field"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Price</label>
              <input
                type="number"
                value={formData.price}
                onChange={(e) => setFormData({ ...formData, price: e.target.value })}
                className="input-field"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">
                Target Allocation (%)
              </label>
              <input
                type="number"
                value={formData.target_allocation}
                onChange={(e) =>
                  setFormData({ ...formData, target_allocation: e.target.value })
                }
                className="input-field"
                placeholder="Optional"
              />
            </div>

          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Reason</label>
            <textarea
              value={formData.reason}
              onChange={(e) => setFormData({ ...formData, reason: e.target.value })}
              className="input-field"
              rows={2}
              placeholder="Why are you proposing this change?"
            />
          </div>

          <div className="flex gap-3 pt-4">
            <button type="button" onClick={onClose} className="flex-1 btn-secondary">Cancel</button>
            <button type="submit" disabled={loading} className="flex-1 btn-primary">
              {loading ? 'Sending...' : 'Send Proposal'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}