/*frontend/src/pages/ClientProposals.jsx*/
import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { CheckCircle, XCircle, Clock, FileText } from 'lucide-react';

export default function ClientProposals() {
  const [proposals, setProposals] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProposals();
  }, []);

  const fetchProposals = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await axios.get(
        'http://localhost:8000/api/client/proposals',
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setProposals(res.data);
    } catch (err) {
      console.error(err);
      alert('Failed to load proposals');
    } finally {
      setLoading(false);
    }
  };

  const reviewProposal = async (id, status) => {
    try {
      const token = localStorage.getItem('token');
      await axios.put(
        `http://localhost:8000/api/rm/proposals/${id}/review`,
        { status },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      fetchProposals();
    } catch {
      alert('Action failed');
    }
  };

  if (loading) {
    return <p>Loading proposals...</p>;
  }

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Proposals from RM</h1>

      {proposals.length === 0 && <p>No proposals yet.</p>}

      {proposals.map(p => {
        const details = JSON.parse(p.details || '{}');

        return (
          <div key={p.id} className="card border">
            <div className="flex justify-between">
              <div>
                <h3 className="font-semibold capitalize">{p.change_type}</h3>
                <p className="text-sm text-gray-500">
                  {new Date(p.proposed_at).toLocaleString()}
                </p>
              </div>

              <span className="text-sm capitalize">{p.status}</span>
            </div>

            <div className="grid grid-cols-2 gap-4 mt-4 text-sm">
              {details.symbol && <p><b>Symbol:</b> {details.symbol}</p>}
              {details.quantity && <p><b>Qty:</b> {details.quantity}</p>}
              {details.price && <p><b>Price:</b> ₹{details.price}</p>}
              {details.target_allocation && (
                <p><b>Target %:</b> {details.target_allocation}</p>
              )}
            </div>

            {p.status === 'pending' && (
              <div className="flex gap-3 mt-4">
                <button
                  onClick={() => reviewProposal(p.id, 'approved')}
                  className="btn-primary flex gap-2"
                >
                  <CheckCircle className="w-4 h-4" /> Approve
                </button>
                <button
                  onClick={() => reviewProposal(p.id, 'rejected')}
                  className="btn-secondary flex gap-2"
                >
                  <XCircle className="w-4 h-4" /> Reject
                </button>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
