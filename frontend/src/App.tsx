import { useState, FormEvent } from 'react'

type MessageType = 'user' | 'assistant' | 'chat';

interface Message {
  text: string;
  type: MessageType;
}

interface ApiResponse {
  response: string;
}

function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);

  const handleSendMessage = async (e: FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;

    setMessages([...messages, { text: input, type: 'user' }]);
    const userInput = input;
    setInput('');
    setLoading(true);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userInput }),
      });

      const data = await response.json() as ApiResponse;
      setMessages((prev: Message[]) => [...prev, { 
        text: data.response || 'No response received', 
        type: 'assistant' 
      }]);
    } catch (error) {
      setMessages((prev: Message[]) => [...prev, { 
        text: 'Could not connect to server', 
        type: 'chat' 
      }]);
    } finally {
      setLoading(false);
    }
  };

  const messageClass = (message: Message) => {
    if (message.type === 'assistant') {
        return 'bg-gray-200 p-3 rounded-lg max-w-[80%]';
    } else if (message.type === 'user') {
      return 'ml-auto bg-blue-600 text-white p-3 rounded-lg max-w-[80%]';
    } else {
        return 'text-center text-red-600 p-3 max-w-full';
    }
  }

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      <header className="p-4 bg-blue-600 text-white text-center">
        <h1 className="text-xl font-bold">EliseAI Chat</h1>
      </header>
      
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message, index) => {
            return (
              <div 
                key={index} 
                className={messageClass(message)}
              >
                {message.text}
              </div>
            );
        })}
        {loading && <div className="bg-gray-200 p-3 rounded-lg max-w-[80%]">Loading...</div>}
      </div>
      
      <form className="p-4 bg-white border-t" onSubmit={handleSendMessage}>
        <div className="flex">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your message..."
            disabled={loading}
            className="flex-1 p-2 border rounded-l"
          />
          <button 
            type="submit" 
            disabled={loading || !input.trim()}
            className="bg-blue-600 text-white p-2 rounded-r"
          >
            Send
          </button>
        </div>
      </form>
    </div>
  )
}

export default App 