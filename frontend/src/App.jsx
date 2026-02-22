/* frontend/src/App.jsx */
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import Portfolio from './pages/Portfolio';
import Goals from './pages/Goals';
import Analytics from './pages/Analytics';
import RMDashboard from './pages/RMDashboard';
import ClientManagement from './pages/ClientManagement';
import ClientPortfolioView from './pages/ClientPortfolioView';
import Proposals from './pages/Proposals';
import Layout from './components/Layout';
import ClientProposals from './pages/ClientProposals';

function PrivateRoute({ children }) {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return isAuthenticated ? children : <Navigate to="/login" />;
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          
          <Route path="/" element={
            <PrivateRoute>
              <Layout />
            </PrivateRoute>
          }>
            <Route index element={<Navigate to="/dashboard" />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="portfolio" element={<Portfolio />} />
            <Route path="goals" element={<Goals />} />
            <Route path="analytics" element={<Analytics />} />

            {/* RM Routes */}
            <Route path="rm/dashboard" element={<RMDashboard />} />
            <Route path="rm/clients" element={<ClientManagement />} />
            <Route path="rm/client/:clientId" element={<ClientPortfolioView />} />
            <Route path="rm/proposals" element={<Proposals />} />
            <Route path="client/proposals" element={<ClientProposals />} />
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;