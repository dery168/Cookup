const startBtn = document.getElementById('start-btn');
const sendBtn = document.getElementById('send-btn');
const ingredientsInput = document.getElementById('ingredients');
const chatInput = document.getElementById('chat-input');
const messagesEl = document.getElementById('messages');
const statusEl = document.getElementById('status');
const chatPanel = document.getElementById('chat-panel');

let conversationId = null;

function setStatus(text) {
  statusEl.textContent = text;
}

function appendMessage(role, text) {
  const item = document.createElement('div');
  item.className = `message ${role}`;
  item.textContent = text;
  messagesEl.appendChild(item);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

async function startRecipeChat() {
  const ingredients = ingredientsInput.value.trim();
  if (!ingredients) {
    setStatus('Please enter at least one ingredient.');
    return;
  }

  startBtn.disabled = true;
  setStatus('Getting recipe suggestions...');

  try {
    const response = await fetch('/api/recipe/start', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ingredients })
    });

    const data = await response.json();

    if (!response.ok) {
      setStatus(data.error || 'Failed to start chat.');
      return;
    }

    conversationId = data.conversation_id;
    messagesEl.innerHTML = '';
    appendMessage('user', `Ingredients: ${data.ingredients.join(', ')}`);
    appendMessage('assistant', data.assistant_message);
    chatPanel.classList.remove('hidden');
    setStatus('Recipe suggestions ready. Continue chatting below.');
  } catch (error) {
    setStatus('Network error while contacting backend.');
  } finally {
    startBtn.disabled = false;
  }
}

async function sendMessage() {
  const message = chatInput.value.trim();
  if (!conversationId) {
    setStatus('Start with ingredients first.');
    return;
  }

  if (!message) {
    setStatus('Enter a message.');
    return;
  }

  sendBtn.disabled = true;
  setStatus('Sending message...');
  appendMessage('user', message);
  chatInput.value = '';

  try {
    const response = await fetch('/api/chat/message', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        conversation_id: conversationId,
        message,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      appendMessage('assistant', `Error: ${data.error || 'Request failed.'}`);
      setStatus('Could not continue chat.');
      return;
    }

    appendMessage('assistant', data.assistant_message);
    setStatus('');
  } catch (error) {
    appendMessage('assistant', 'Error: network issue while sending message.');
    setStatus('Network error while contacting backend.');
  } finally {
    sendBtn.disabled = false;
  }
}

startBtn.addEventListener('click', startRecipeChat);
sendBtn.addEventListener('click', sendMessage);
chatInput.addEventListener('keydown', (event) => {
  if (event.key === 'Enter') {
    event.preventDefault();
    sendMessage();
  }
});
