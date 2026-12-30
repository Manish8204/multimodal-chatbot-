import React, { useState, useRef } from 'react';
import { useChatStore } from '../store/chatStore';
import { sendMessage } from '../api/chatApi';
import './MessageInput.css';

const MessageInput: React.FC = () => {
  const [input, setInput] = useState('');
  const [image, setImage] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const { sessionId, loading, addMessage, setLoading, setError } = useChatStore();

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      if (file.size > 2_000_000 || !['image/jpeg','image/png','image/webp'].includes(file.type)) {
        setImage(null);
        setError('Select a JPEG, PNG or WebP under 2 MB.');
        return;
      }
      const reader = new FileReader();
      reader.onloadend = () => {
        setImage(reader.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSend = async () => {
    if (loading || !sessionId || !input.trim()) return;

    const messageText = input;
    const messageImage = image;

    setLoading(true);
    setError(null);

    try {
      const response = await sendMessage({
        message: messageText,
          session_id: sessionId,
          image_url: messageImage || undefined
        });

      addMessage({
        role: 'user',
        content: messageText,
        imageUrl: messageImage || undefined,
        timestamp: new Date()
      });

      setInput('');
      setImage(null);

      addMessage({
        role: 'assistant',
        content: response.content,
        timestamp: new Date(response.created_at)
      });
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || err.message || 'Failed to get response. Check if backend is running.';
      setError(typeof errorMsg==='string'?errorMsg:'Check your message and image.');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="input-container">
      {image && (
        <div className="image-preview">
          <img src={image} alt="preview" />
          <button
            className="remove-image"
            onClick={() => setImage(null)}
            type="button"
          >
            ✕
          </button>
        </div>
      )}
      <div className="input-group">
        <button
          onClick={() => fileRef.current?.click()}
          className="image-button"
          type="button"
          title="Upload image"
        >
          📷
        </button>
        <input
          type="file"
          ref={fileRef}
          onChange={handleImageSelect}
          disabled={loading} accept="image/png,image/jpeg,image/webp"
          hidden
        />
        <textarea
          disabled={loading}
          maxLength={8000}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Type a message... (Shift+Enter for new line)"
          className="input-field"
          rows={3}
        />
        <button
          onClick={handleSend}
          disabled={loading || !sessionId || !input.trim()}
          className="send-button"
          type="button"
          title="Send message"
        >
          ⤴
        </button>
      </div>
    </div>
  );
};

export default MessageInput;
