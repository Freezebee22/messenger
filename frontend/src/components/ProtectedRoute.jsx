import { Navigate } from 'react-router-dom';

function ProtectedRoute({ element }) {
  const accessToken = localStorage.getItem('accessToken');
  const user = localStorage.getItem('user');

  if (!accessToken || !user) {
    return <Navigate to="/login" replace />;
  }

  return element;
}

export default ProtectedRoute;
