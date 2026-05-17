import { useState, useEffect } from 'react';
import api from '../api/api';
import '../index.css';

function User() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const userId = window.location.pathname.split('/').pop();
    const fetchUser = async () => {
      try {
        const response = await api.get(`/users/${userId}`);
        setUser(response.data);
      } catch {
        setError('Пользователь не найден');
      } finally {
        setLoading(false);
      }
    };
    fetchUser();
  }, []);

  if (loading) return <div className="container"><p>Загрузка...</p></div>;
  if (error) return <div className="container error">{error}</div>;
  if (!user) return <div className="container"><p>Пользователь не найден</p></div>;

  return (
    <div className="container user-container">
      <h2>Профиль пользователя</h2>
      <div className="user-info">
        {user.avatar_url && (
          <div className="user-avatar">
            <img src={user.avatar_url} alt="Аватар" />
          </div>
        )}
        <div className="user-details">
          <p><strong>ID:</strong> {user.id}</p>
          <p><strong>Email:</strong> {user.email}</p>
          <p><strong>Имя пользователя:</strong> {user.username}</p>
          <p><strong>Активен:</strong> {user.is_active ? 'Да' : 'Нет'}</p>
          <p><strong>Дата создания:</strong> {new Date(user.created_at).toLocaleDateString('ru-RU')}</p>
        </div>
      </div>
    </div>
  );
}

export default User;