import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import ProtectedRoute from './components/ProtectedRoute';
import Login from './pages/Login';
import Register from './pages/Register';
import User from './pages/User';
import Messages from './pages/Messages';

function App() {
  return (
    <Router>
      <Navbar />
      <Routes>
        <Route path="/" element={<Navigate to="/messages" replace />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/user/:id" element={<ProtectedRoute element={<User />} />} />
        <Route path="/messages" element={<ProtectedRoute element={<Messages />} />} />
      </Routes>
    </Router>
  );
}

export default App;
