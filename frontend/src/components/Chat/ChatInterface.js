import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import DocumentUpload from '../Common/DocumentUpload';

function ChatInterface({ user }) {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [queryCount, setQueryCount] = useState(0);
  const [showUpload, setShowUpload] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    if (queryCount >= 30) {
      alert('You have reached the 30 query limit. Please start a new session.');
      return;
    }

    const userMessage = inputMessage;
    setInputMessage('');
    setMessages(prev => [...prev, { type: 'user', content: userMessage }]);
    setIsLoading(true);

    try {
      const token = localStorage.getItem('token');
      const response = await axios.post('/api/search/query', {
        query: userMessage,
        session_id: currentSessionId
      }, {
        headers: { Authorization: 'Bearer ' + token }
      });

      setMessages(prev => [...prev, {
        type: 'assistant',
        content: response.data.answer,
        sources: response.data.sources
      }]);

      setCurrentSessionId(response.data.session_id);
      setQueryCount(prev => prev + 1);
    } catch (error) {
      setMessages(prev => [...prev, {
        type: 'assistant',
        content: 'Sorry, I encountered an error processing your request.',
        sources: []
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const startNewSession = () => {
    setMessages([]);
    setCurrentSessionId(null);
    setQueryCount(0);
  };

  const handleUploadSuccess = () => {
    setShowUpload(false);
    setMessages(prev => [...prev, {
      type: 'assistant',
      content: 'Document uploaded successfully! You can now ask questions about the uploaded content.',
      sources: []
    }]);
  };

  return (
    <div style={{ display: 'flex', height: '100vh' }}>
      {/* Sidebar */}
      <div style={{ width: '250px', backgroundColor: '#f8f9fa', padding: '20px', borderRight: '1px solid #dee2e6' }}>
        <h3>Chat Sessions</h3>
        <button
          onClick={startNewSession}
          style={{
            width: '100%',
            padding: '10px',
            marginBottom: '10px',
            backgroundColor: '#007bff',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer'
          }}
        >
          New Session
        </button>
        <button
          onClick={() => setShowUpload(!showUpload)}
          style={{
            width: '100%',
            padding: '10px',
            marginBottom: '20px',
            backgroundColor: '#28a745',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer'
          }}
        >
          {showUpload ? 'Hide Upload' : 'Upload Documents'}
        </button>
        <div style={{ fontSize: '14px', color: '#6c757d' }}>
          Queries used: {queryCount}/30
        </div>
      </div>

      {/* Main Chat Area */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        {/* Header */}
        <div style={{ padding: '20px', borderBottom: '1px solid #dee2e6', backgroundColor: '#fff' }}>
          <h2>RAG Insurance Assistant</h2>
          <p>Welcome, {user.username}! Ask questions about insurance documents.</p>
        </div>

        {/* Upload Section */}
        {showUpload && (
          <div style={{ padding: '20px', borderBottom: '1px solid #dee2e6' }}>
            <DocumentUpload onUploadSuccess={handleUploadSuccess} />
          </div>
        )}

        {/* Messages */}
        <div style={{ flex: 1, padding: '20px', overflowY: 'auto', backgroundColor: '#f8f9fa' }}>
          {messages.length === 0 && !showUpload && (
            <div style={{ textAlign: 'center', color: '#6c757d', marginTop: '50px' }}>
              <p>Start by uploading insurance documents, then ask questions about them.</p>
              <button
                onClick={() => setShowUpload(true)}
                style={{
                  padding: '10px 20px',
                  backgroundColor: '#28a745',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: 'pointer'
                }}
              >
                Upload Documents
              </button>
            </div>
          )}
          
          {messages.map((message, index) => (
            <div key={index} style={{ marginBottom: '20px' }}>
              <div style={{
                maxWidth: '70%',
                marginLeft: message.type === 'user' ? 'auto' : '0',
                marginRight: message.type === 'assistant' ? 'auto' : '0',
                padding: '12px 16px',
                borderRadius: '12px',
                backgroundColor: message.type === 'user' ? '#007bff' : '#fff',
                color: message.type === 'user' ? 'white' : '#333',
                border: message.type === 'assistant' ? '1px solid #dee2e6' : 'none'
              }}>
                <div>{message.content}</div>
                {message.sources && message.sources.length > 0 && (
                  <div style={{ marginTop: '10px', fontSize: '12px', color: '#666' }}>
                    <strong>Sources:</strong>
                    {message.sources.map((source, i) => (
                      <div key={i}>• {source.filename}</div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
          
          {isLoading && (
            <div style={{ textAlign: 'center', color: '#6c757d' }}>
              Assistant is typing...
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div style={{ padding: '20px', borderTop: '1px solid #dee2e6', backgroundColor: '#fff' }}>
          <div style={{ display: 'flex', gap: '10px' }}>
            <input
              type="text"
              value={inputMessage} 
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
              placeholder="Ask a question about insurance documents..."
              disabled={isLoading || queryCount >= 30}
              style={{
                flex: 1,
                padding: '12px',
                fontSize: '16px',
                border: '1px solid #dee2e6',
                borderRadius: '6px'
              }}
            />
            <button
              onClick={sendMessage}
              disabled={isLoading || !inputMessage.trim() || queryCount >= 30}
              style={{
                padding: '12px 24px',
                fontSize: '16px',
                backgroundColor: '#007bff',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                cursor: isLoading ? 'not-allowed' : 'pointer'
              }}
            >
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ChatInterface;
