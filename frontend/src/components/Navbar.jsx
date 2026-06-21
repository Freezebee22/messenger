import { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import '../index.css';

const Navbar = () => {
  const [user, setUser] = useState(null);
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    const userData = localStorage.getItem('user');
    if (userData) {
      try {
        // eslint-disable-next-line react-hooks/exhaustive-deps
        const parsed = JSON.parse(userData);
        // eslint-disable-next-line react-hooks/set-state-in-effect
        setUser(parsed);
      } catch (e) {
        console.error('Ошибка при загрузке данных пользователя:', e);
      }
    }
  }, [location]);

  const handleLogout = () => {
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
    localStorage.removeItem('user');
    setUser(null);
    navigate('/login', { replace: true });
  };

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <h1 className="logo">💬 Messenger</h1>
      </div>
      
      <ul className="nav-links">
        {!user ? (
          <>
            <li><a href="/login">Вход</a></li>
            <li><a href="/register">Регистрация</a></li>
          </>
        ) : (
          <>
            <li><a href="/messages">Сообщения</a></li>
            <li className="user-menu">
              <span className="user-info">👤 {user.username}</span>
              <button className="btn btn-logout" onClick={handleLogout}>Выход</button>
            </li>
          </>
        )}
      </ul>
    </nav>
  );
};

export default Navbar;