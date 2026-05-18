/* eslint-disable react-hooks/immutability */
import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/api';
import '../index.css';

function Messages() {
  const [conversations, setConversations] = useState([]);
  const [messages, setMessages] = useState([]);
  const [content, setContent] = useState('');
  const [selectedConversation, setSelectedConversation] = useState(null);
  const [currentUser, setCurrentUser] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [allUsers, setAllUsers] = useState([]);
  const [showNewConversation, setShowNewConversation] = useState(false);
  const [newConvName, setNewConvName] = useState('');
  const [selectedParticipants, setSelectedParticipants] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [editContent, setEditContent] = useState('');
  
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);
  const navigate = useNavigate();

  // Load current user from localStorage
  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    const userData = localStorage.getItem('user');
    if (!userData) {
      navigate('/login', { replace: true });
      return;
    }
    
    try {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setCurrentUser(JSON.parse(userData));
    } catch (e) {
      console.error('Error loading user:', e);
      navigate('/login', { replace: true });
    }
  }, [navigate]);

  // Load conversations when user is ready
  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (currentUser) {
      fetchConversations();
      fetchAllUsers();
    }
  }, [currentUser]);

  const fetchConversations = async () => {
    if (!currentUser) return;
    console.log('Fetching conversations for user:', currentUser);
    
    try {
      const response = await api.get('/conversations', {
        params: { user_id: currentUser.id }
      });
      setConversations(response.data);
      
      // Auto-select first conversation if none selected
      if (response.data.length > 0 && !selectedConversation) {
        setSelectedConversation(response.data[0]);
      }
    } catch (err) {
      console.error('Error loading conversations:', err);
      setError('Не удалось загрузить диалоги');
    }
  };

  const fetchAllUsers = async () => {
    try {
      const response = await api.get('/users');
      // Filter out current user
      const filtered = response.data.filter(u => u.id !== currentUser?.id);
      setAllUsers(filtered);
    } catch (err) {
      console.error('Error loading users:', err);
    }
  };

  const fetchMessages = async (convId) => {
    if (!convId) return;
    
    setLoading(true);
    setError('');
    try {
      const response = await api.get('/messages', {
        params: { conversation_id: convId }
      });
      setMessages(response.data);
    } catch (err) {
      setError('Не удалось загрузить сообщения');
      console.error('Error loading messages:', err);
    } finally {
      setLoading(false);
    }
  };

  // Load messages when conversation changes
  useEffect(() => {
    if (selectedConversation?.id) {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      fetchMessages(selectedConversation.id);
    }
  }, [selectedConversation]);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 120)}px`;
    }
  }, [content]);

  const handleCreateConversation = async (e) => {
    e.preventDefault();
    if (selectedParticipants.length === 0) {
      setError('Выберите хотя бы одного участника');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const participantIds = [currentUser.id, ...selectedParticipants];
      const response = await api.post('/conversations', {
        name: newConvName || null,
        is_group: selectedParticipants.length > 1,
        participant_ids: participantIds
      });

      setConversations([...conversations, response.data]);
      setSelectedConversation(response.data);
      setShowNewConversation(false);
      setNewConvName('');
      setSelectedParticipants([]);
    } catch (err) {
      setError('Не удалось создать диалог');
      console.error('Error creating conversation:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!content.trim() || !selectedConversation?.id) return;

    setLoading(true);
    setError('');
    try {
      await api.post('/messages', {
        content: content.trim(),
        conversation_id: selectedConversation.id,
        sender_id: currentUser.id
      });
      setContent('');
      await fetchMessages(selectedConversation.id);
    } catch (err) {
      setError('Не удалось отправить сообщение');
      console.error('Error sending message:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteMessage = async (id) => {
    if (!window.confirm('Удалить сообщение?')) return;

    setLoading(true);
    try {
      await api.delete(`/messages/${id}`);
      await fetchMessages(selectedConversation.id);
    } catch (err) {
      setError('Не удалось удалить сообщение');
      console.error('Error deleting message:', err);
    } finally {
      setLoading(false);
    }
  };

  const startEdit = (msg) => {
    setEditingId(msg.id);
    setEditContent(msg.content);
  };

  const handleEditSubmit = async (id) => {
    if (!editContent.trim()) return;

    setLoading(true);
    try {
      await api.put(`/messages/${id}`, { content: editContent.trim() });
      setEditingId(null);
      setEditContent('');
      await fetchMessages(selectedConversation.id);
    } catch (err) {
      setError('Не удалось отредактировать сообщение');
      console.error('Error editing message:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleToggleParticipant = (userId) => {
    setSelectedParticipants(prev =>
      prev.includes(userId) 
        ? prev.filter(id => id !== userId)
        : [...prev, userId]
    );
  };

  const getConversationName = (conv) => {
    if (conv.name) return conv.name;
    
    // Find the other participant's username for 1-on-1 chats
    const otherParticipant = allUsers.find(u => 
      conv.participants.includes(u.id) && u.id !== currentUser?.id
    );
    return otherParticipant?.username || `Диалог #${conv.id}`;
  };

  return (
    <div className="messages-container">
      <div className="messages-sidebar">
        <h2>Диалоги</h2>
        
        {error && <p className="error">⚠️ {error}</p>}
        
        <button 
          className="btn btn-new-chat" 
          onClick={() => setShowNewConversation(!showNewConversation)}
        >
          {showNewConversation ? '✕ Отмена' : '+ Новый диалог'}
        </button>

        {showNewConversation && (
          <form onSubmit={handleCreateConversation} className="new-conversation-form">
            <div className="form-group">
              <label>Название диалога (опционально)</label>
              <input
                type="text"
                placeholder="Групповой чат"
                value={newConvName}
                onChange={(e) => setNewConvName(e.target.value)}
                disabled={loading}
              />
            </div>
            
            <div className="form-group">
              <label>Участники</label>
              <div className="participants-list">
                {allUsers.map(user => (
                  <label key={user.id} className="participant-checkbox">
                    <input
                      type="checkbox"
                      checked={selectedParticipants.includes(user.id)}
                      onChange={() => handleToggleParticipant(user.id)}
                      disabled={loading}
                    />
                    <span>{user.username}</span>
                  </label>
                ))}
              </div>
            </div>
            
            <button type="submit" disabled={loading || selectedParticipants.length === 0} className="btn">
              {loading ? 'Создание...' : 'Создать'}
            </button>
          </form>
        )}

        <div className="conversations-list">
          {conversations.length === 0 ? (
            <p className="empty-state">Нет диалогов</p>
          ) : (
            conversations.map(conv => (
              <div
                key={conv.id}
                className={`conversation-item ${selectedConversation?.id === conv.id ? 'active' : ''}`}
                onClick={() => setSelectedConversation(conv)}
              >
                <p className="conv-name">{getConversationName(conv)}</p>
                <p className="conv-participants">{conv.participants.length} участников</p>
              </div>
            ))
          )}
        </div>
      </div>

      <div className="messages-main">
        {selectedConversation ? (
          <>
            <div className="messages-header">
              <h2>{getConversationName(selectedConversation)}</h2>
            </div>

            <div className="messages-list">
              {loading && messages.length === 0 ? (
                <p className="loading">Загрузка сообщений...</p>
              ) : messages.length === 0 ? (
                <p className="empty-state">Нет сообщений. Начните переписку!</p>
              ) : (
                messages.map(msg => {
                  const isOwnMessage = msg.sender_id === currentUser?.id;
                  const sender = allUsers.find(u => u.id === msg.sender_id);
                  
                  return (
                    <div
                      key={msg.id}
                      className={`message ${isOwnMessage ? 'own' : 'other'}`}
                    >
                      {editingId === msg.id ? (
                        <div className="edit-form">
                          <textarea
                            value={editContent}
                            onChange={(e) => setEditContent(e.target.value)}
                            disabled={loading}
                          />
                          <div className="edit-actions">
                            <button 
                              onClick={() => handleEditSubmit(msg.id)}
                              disabled={loading}
                              className="btn-small"
                            >
                              Сохранить
                            </button>
                            <button 
                              onClick={() => setEditingId(null)}
                              disabled={loading}
                              className="btn-small btn-cancel"
                            >
                              Отмена
                            </button>
                          </div>
                        </div>
                      ) : (
                        <>
                          <div className="message-header">
                            <strong>{sender?.username || 'Пользователь'}</strong>
                            <span className="message-time">
                              {new Date(msg.created_at).toLocaleTimeString('ru-RU', {
                                hour: '2-digit',
                                minute: '2-digit'
                              })}
                            </span>
                          </div>
                          <p className="message-content">{msg.content}</p>
                          
                          {isOwnMessage && (
                            <div className="message-actions">
                              <button
                                onClick={() => startEdit(msg)}
                                disabled={loading}
                                className="btn-action"
                              >
                                ✏️
                              </button>
                              <button
                                onClick={() => handleDeleteMessage(msg.id)}
                                disabled={loading}
                                className="btn-action btn-danger"
                              >
                                🗑️
                              </button>
                            </div>
                          )}
                        </>
                      )}
                    </div>
                  );
                })
              )}
              <div ref={messagesEndRef} />
            </div>

            <form onSubmit={handleSendMessage} className="message-input-form">
              <textarea
                ref={textareaRef}
                placeholder="Напишите сообщение..."
                value={content}
                onChange={(e) => setContent(e.target.value)}
                disabled={loading}
                onKeyPress={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSendMessage(e);
                  }
                }}
              />
              <button type="submit" disabled={loading || !content.trim()} className="btn">
                {loading ? 'Отправка...' : 'Отправить'}
              </button>
            </form>
          </>
        ) : (
          <div className="messages-empty">
            <p>Выберите диалог или создайте новый</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default Messages;
