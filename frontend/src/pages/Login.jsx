import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/api';
import '../index.css';

function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const response = await api.post('/auth/login', { email, password });
      const { access_token, refresh_token } = response.data;
      
      // Decode JWT to get user info
      const payload = JSON.parse(atob(access_token.split('.')[1]));

      console.log(payload);
      
      localStorage.setItem('accessToken', access_token);
      localStorage.setItem('refreshToken', refresh_token);
      localStorage.setItem('user', JSON.stringify({
        id: payload.sub_id,
        email: payload.sub || email,
        username: payload.username || 'Пользователь',
        role: payload.role || 'user'
      }));
      
      navigate('/messages', { replace: true });
    } catch (err) {
      setError(err.response?.data?.detail || 'Неверные учетные данные');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container login-container">
      <h2>Вход</h2>
      {error && <p className="error">⚠️ {error}</p>}
      <form onSubmit={handleSubmit} className="login-form">
        <div className="form-group">
          <label>Электронная почта</label>
          <input
            type="email"
            placeholder="Введите email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            disabled={loading}
          />
        </div>
        <div className="form-group">
          <label>Пароль</label>
          <input
            type="password"
            placeholder="Введите пароль"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            disabled={loading}
          />
        </div>
        <button type="submit" disabled={loading} className="btn">
          {loading ? 'Вход...' : 'Войти'}
        </button>
      </form>
      <div className="text-center mt-2">
        <p>Нет аккаунта? <a href="/register">Зарегистрироваться</a></p>
      </div>
    </div>
  );
}

export default Login;