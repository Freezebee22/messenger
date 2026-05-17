import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/api';
import '../index.css';

function Register() {
  const [email, setEmail] = useState('');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      await api.post('/auth/register', { email, username, password });
      navigate('/login', { replace: true });
    } catch (err) {
      const msg = err.response?.data?.detail || 'Регистрация не удалась';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container register-container">
      <h2>Регистрация</h2>
      {error && <p className="error">⚠️ {error}</p>}
      <form onSubmit={handleSubmit} className="register-form">
        <div className="form-group">
          <label htmlFor="email">Электронная почта</label>
          <input
            type="email"
            id="email"
            placeholder="Введите email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            disabled={loading}
          />
        </div>
        <div className="form-group">
          <label htmlFor="username">Имя пользователя</label>
          <input
            type="text"
            id="username"
            placeholder="Выберите имя"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
            disabled={loading}
          />
        </div>
        <div className="form-group">
          <label htmlFor="password">Пароль</label>
          <input
            type="password"
            id="password"
            placeholder="Придумайте пароль"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            disabled={loading}
          />
        </div>
        <button type="submit" disabled={loading} className="btn">
          {loading ? 'Регистрация...' : 'Зарегистрироваться'}
        </button>
      </form>
      <div className="text-center mt-2">
        <p>Уже есть аккаунт? <a href="/login">Войти</a></p>
      </div>
    </div>
  );
}

export default Register;