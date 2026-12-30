# Multimodal chatbot

[Open the interactive demo](https://manish8204-projects.radiantbrink128.chatgpt.site/#chat)

Use the browser demo for local image statistics and short-term message history. The full OpenAI integration needs a server-side key.

Local React, FastAPI and SQLite example. Conversations use server-generated IDs stored by this browser. The last 40 messages reload on refresh. Up to ten preceding messages including their images are included in a model request. Use only test data. The local development server does not include user authentication. Do not expose it publicly.

From `backend` in a Python 3.12 virtual environment

```sh
python -m pip install -r requirements.txt
python smoke.py
python run.py
```

From `frontend` with Node 22 or 24

```sh
npm ci
npm run build
npm start
```

Open http://localhost:3000. The backend listens on port 8000. For an alternate API URL set VITE_API_URL in a frontend .env file. Only the backend may receive OPENAI_API_KEY and OPENAI_MODEL. Without credentials the app measures image dimensions, average colour and brightness and recalls prior messages in a labelled offline mode. With credentials, messages and uploaded images are sent to the configured OpenAI model and may incur API charges. The model must support images. New chat changes the session. Existing data stays in the local chat.db until you remove it.
