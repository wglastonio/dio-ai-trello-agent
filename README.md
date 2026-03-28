# 🤖 DIOAgent — Trello Task Manager Agent

An AI-powered task management agent built with [Google ADK (Agent Development Kit)](https://google.github.io/adk-docs/) and the [Trello API](https://developer.atlassian.com/cloud/trello/rest/). The agent uses **Gemini 2.5 Flash** as its LLM backbone to interact with users via natural language, automatically organizing daily tasks into Trello cards.

## 📁 Project Structure

```
DIOAgent/
├── .envdioagent/            # Python virtual environment
├── agents/
│   ├── requirements.txt     # Python dependencies
│   └── trello-agent/
│       └── agenttaskmanager/
│           ├── .adk/        # ADK configuration
│           ├── .env         # Environment variables (API keys & tokens)
│           ├── __init__.py   # Package initializer
│           └── agent.py      # Agent definition and Trello tool functions
└── README.md
```

## ⚙️ How It Works

The agent starts a conversation by asking the user about their daily tasks. It then breaks each task into sub-tasks, creates Trello cards for them on a board called **DIO_Board**, and allows the user to manage those cards through natural language commands.

The agent is defined using Google ADK's `LlmAgent` class with Gemini 2.5 Flash and is equipped with four tool functions that it can invoke autonomously during conversation.

## 🛠️ Functions

### `get_temporal_context()`
Returns the current date and time (adjusted +1 day for Trello's date handling). Used by the agent to inform the user of the current date and to set due dates on cards.

### `add_task_to_trello(task_name, task_description, due_date)`
Creates a new card on the **"To Do"** list of the **DIO_Board** Trello board.

| Parameter | Type | Description |
|---|---|---|
| `task_name` | `str` | Name of the task (card title) |
| `task_description` | `str` | Description of the task (card body) |
| `due_date` | `str` | Due date for the task |

### `list_tasks_for_day(status)`
Lists all cards on the **DIO_Board**, optionally filtered by list/status.

| Parameter | Type | Description |
|---|---|---|
| `status` | `str` | Filter: `"all"`, `"to do"`, `"in progress"`, or `"done"` |

Returns a list of dictionaries containing each card's `name`, `description`, `due_date`, `status`, and `id`.

### `update_task_status(task_name, new_status)`
Moves a card from its current list to another list on the board, effectively changing its status.

| Parameter | Type | Description |
|---|---|---|
| `task_name` | `str` | Name of the task to update |
| `new_status` | `str` | Target status: `"To Do"`, `"In Progress"`, or `"Done"` |

## 🔗 External API Integrations

### Google Gemini API
- **Purpose:** Powers the conversational LLM agent (model `gemini-2.5-flash`).
- **Library:** `google-adk` (Google Agent Development Kit)
- **Auth:** `GOOGLE_API_KEY` environment variable.

### Trello API
- **Purpose:** CRUD operations on Trello boards, lists, and cards.
- **Library:** `py-trello`
- **Auth:** `TRELLO_API_KEY`, `TRELLO_API_SECRET`, and `TRELLO_TOKEN` environment variables.
- **Board:** The agent operates on a board named **DIO_Board** with lists named **To Do**, **In Progress**, and **Done**.

## 🚀 Setup

### 1. Prerequisites
- Python 3.10+
- A Trello account with an API key, secret, and token ([generate here](https://trello.com/power-ups/admin))
- A Google Gemini API key
- A Trello board named **DIO_Board** with lists: **To Do**, **In Progress**, **Done**

### 2. Install Dependencies

```bash
cd agents
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create or edit `agents/trello-agent/agenttaskmanager/.env`:

```env
GOOGLE_GENAI_USE_VERTEXAI=0
GOOGLE_API_KEY=<your-google-api-key>
TRELLO_API_KEY=<your-trello-api-key>
TRELLO_API_SECRET=<your-trello-api-secret>
TRELLO_TOKEN=<your-trello-token>
```

### 4. Run the Agent

```bash
cd agents/trello-agent
adk web
```

The ADK web UI will start and you can interact with the agent through your browser.


## 🗒️ Notes
Readme file created by Github Copilot after reading the project and adjusted by Wglastonio.