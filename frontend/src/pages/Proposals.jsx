// frontend/src/pages/Proposals.jsx

import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { CheckCircle, XCircle, Clock, FileText } from 'lucide-react';

export default function Proposals() {
  const [proposals, setProposals] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProposals();
  }, []);

  const fetchProposals = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get('http://localhost:8000/api/rm/proposals', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setProposals(response.data);
    } catch (error) {
      console.error('Failed to fetch proposals:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status) => {
    const styles = {
      pending: 'bg-yellow-100 text-yellow-800',
      approved: 'bg-green-100 text-green-800',
      rejected: 'bg-red-100 text-red-800',
      executed: 'bg-blue-100 text-blue-800'
    };

    const icons = {
      pending: Clock,
      approved: CheckCircle,
      rejected: XCircle,
      executed: CheckCircle
    };

    const Icon = icons[status] || Clock;

    return (
      <span className={`px-3 py-1 text-xs font-medium rounded-full flex items-center gap-1 w-fit ${styles[status]}`}>
        <Icon className="w-3 h-3" />
        {status.charAt(0).toUpperCase() + status.slice(1)}
      </span>
    );
  };

  const parseDetails = (details) => {
    if (!details) return {};
    if (typeof details === 'object') return details;
    try {
        return JSON.parse(details);
    } catch {
        return {};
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
        <h1 className="text-3xl font-bold text-gray-900">Proposals</h1>
        <p className="text-gray-600 mt-1">Track all client proposals and their status</p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="card">
          <p className="text-sm text-gray-600">Total Proposals</p>
          <p className="text-2xl font-bold text-gray-900">{proposals.length}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Pending</p>
          <p className="text-2xl font-bold text-yellow-600">
            {proposals.filter(p => p.status === 'pending').length}
          </p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Approved</p>
          <p className="text-2xl font-bold text-green-600">
            {proposals.filter(p => p.status === 'approved' || p.status === 'executed').length}
          </p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Rejected</p>
          <p className="text-2xl font-bold text-red-600">
            {proposals.filter(p => p.status === 'rejected').length}
          </p>
        </div>
      </div>

      {/* Proposals List */}
      <div className="card">
        {proposals.length > 0 ? (
          <div className="space-y-4">
            {proposals.map((proposal) => {
              const details = parseDetails(proposal.details);
              
              return (
                <div key={proposal.id} className="border rounded-lg p-4 hover:bg-gray-50">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-start gap-3">
                      <div className="p-2 bg-primary-100 rounded-lg">
                        <FileText className="w-5 h-5 text-primary-600" />
                      </div>
                      <div>
                        <h3 className="font-semibold text-gray-900 capitalize">
                          {proposal.change_type.replace('_', ' ')}
                        </h3>
                        <p className="text-sm text-gray-600">
                          Proposed on {new Date(proposal.proposed_at).toLocaleDateString()}
                        </p>
                      </div>
                    </div>
                    {getStatusBadge(proposal.status)}
                  </div>

                  {/* Proposal Details */}
                  <div className="bg-gray-50 rounded-lg p-3 mb-3">
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                      {details.symbol && (
                        <div>
                          <p className="text-gray-600">Symbol</p>
                          <p className="font-semibold text-gray-900">{details.symbol}</p>
                        </div>
                      )}
                      {details.quantity && (
                        <div>
                          <p className="text-gray-600">Quantity</p>
                          <p className="font-semibold text-gray-900">{details.quantity}</p>
                        </div>
                      )}
                      {details.price && (
                        <div>
                          <p className="text-gray-600">Price</p>
                          <p className="font-semibold text-gray-900">₹{details.price}</p>
                        </div>
                      )}
                      {details.target_allocation && (
                        <div>
                          <p className="text-gray-600">Target Allocation</p>
                          <p className="font-semibold text-gray-900">{details.target_allocation}%</p>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Reason */}
                  {proposal.reason && (
                    <div className="mb-3">
                      <p className="text-xs text-gray-600 mb-1">Reason:</p>
                      <p className="text-sm text-gray-700 italic">{proposal.reason}</p>
                    </div>
                  )}

                  {/* Timeline */}
                  <div className="flex items-center gap-4 text-xs text-gray-600">
                    <span>Client ID: {proposal.client_id}</span>
                    {proposal.reviewed_at && (
                      <span>Reviewed: {new Date(proposal.reviewed_at).toLocaleDateString()}</span>
                    )}
                    {proposal.executed_at && (
                      <span>Executed: {new Date(proposal.executed_at).toLocaleDateString()}</span>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="text-center py-12">
            <FileText className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500">No proposals yet</p>
          </div>
        )}
      </div>
    </div>
  );
}