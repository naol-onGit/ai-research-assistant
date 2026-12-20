# AI Research Assistant

Ask questions about your own research papers. Answers come from your PDFs when possible.
If the papers do not contain the answer, the app says so clearly and answers from general
knowledge instead. Verify those answers before using them.

## What you need

- Windows with **Python 3.14** installed (python.org, tick "Add Python to PATH")
- An internet connection (questions are answered by an AI service)
- A free OpenRouter account and API key (openrouter.ai)

## Set up (once)

1. Download or clone this project.
2. Copy `.env.example` and name the copy `.env`.
3. Open `.env` and replace `paste-your-key-here` with your OpenRouter key. Keep the file private.
4. Double-click `start.bat`. The first run installs everything and downloads a small
   language model, which can take several minutes.

## Use it

1. Type your name in the sidebar.
2. Add one or more PDF papers.
3. Ask a question. Check the sources shown under each answer.

## Privacy

Your papers stay on your computer. When you ask a question, the question and a few matching
passages from your papers are sent to OpenRouter and the model provider behind it. Do not use
the app for documents you are not allowed to share.

## Limits

Free AI models have daily limits and are sometimes busy. If an answer fails, wait a minute
and try again.
