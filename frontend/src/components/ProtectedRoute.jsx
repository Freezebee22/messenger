import { Navigate } from 'react-router-dom';

function ProtectedRoute({ element }) {
  const token = localStorage.getItem('token');
  const user = localStorage.getItem('user');

  if (!token || !user) {
    return <Navigate to="/login" replace />;
  }

  return element;
}

export default ProtectedRoute;
