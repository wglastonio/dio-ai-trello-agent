from google.adk.agents.llm_agent import Agent
from trello import TrelloClient
from dotenv import load_dotenv
from datetime import datetime, timedelta
import os


# Load environment variables from .env file
load_dotenv()
TRELLO_API_KEY = os.getenv("TRELLO_API_KEY")
TRELLO_API_SECRET = os.getenv("TRELLO_API_SECRET")
TRELLO_TOKEN = os.getenv("TRELLO_TOKEN")


# Function to get the current temporal context (e.g., current date and time)
def get_temporal_context():
    now = datetime.now() + timedelta(days=1)  # Adjusting for Trello's date handling
    return now.strftime("%Y-%m-%d %H:%M:%S")


# Function to retrieve the Trello client using the API key, secret, and token
def retrieve_trello_client():
    return TrelloClient(
        api_key=TRELLO_API_KEY,
        api_secret=TRELLO_API_SECRET,
        token=TRELLO_TOKEN
    )


# Function to add a task to Trello
def add_task_to_trello(task_name: str, task_description: str, due_date: str):
    client = retrieve_trello_client()

    # Logic to list boards
    client.list_boards()
    boards = client.list_boards()
    new_board = [b for b in boards if b.name == "DIO_Board"][0]

    # Logic to Get the list where the card will be added
    lists = new_board.list_lists()
    my_list = [l for l in lists if l.name.upper() == "TO DO"][0]

    # Logic to create a card on Trello with the task name, description, and due date
    my_list.add_card(name=task_name, desc=task_description, due=due_date)


# Function to list all tasks for the day on Trello
def list_tasks_for_day(status: str = "all"):
    client = retrieve_trello_client()

    # Logic to list boards
    boards = client.list_boards()
    new_board = [b for b in boards if b.name == "DIO_Board"][0]

    # Logic to Get the list where the card will be added
    lists = new_board.list_lists()

    if status.lower() == "all":
        filtered_cards = lists
    elif status.lower() == "to do":
        filtered_cards = [l for l in lists if l.name.upper() == "TO DO"]
    elif status.lower() == "in progress":
        filtered_cards = [l for l in lists if l.name.upper() == "IN PROGRESS"]
    elif status.lower() == "done":
        filtered_cards = [l for l in lists if l.name.upper() == "DONE"]
    else:
        filtered_cards = lists

    tasks = []
    for l in filtered_cards:
        cards = l.list_cards()
        for card in cards:
            tasks.append({
                "name": card.name,
                "description": card.desc,
                "due_date": card.due,
                "status": l.name,
                "id": card.id
            })
    return tasks


# Logic to change the status of a task on Trello (e.g., from "To Do" to "In Progress" or "Done")
def update_task_status(task_name: str, new_status: str):
    try:
        client = retrieve_trello_client()

        # Logic to list boards
        boards = client.list_boards()
        new_board = [b for b in boards if b.name == "DIO_Board"][0]
        
        # Logic to Get the list where the card will be added
        lists = new_board.list_lists()

        # Logic to map new_status to the corresponding list name
        status_to_list_name = {
            "To Do": "To Do",
            "In Progress": "In Progress",
            "Done": "Done"
        }

        list_name = status_to_list_name.get(new_status)
        if not list_name:
            raise ValueError(f"Invalid status: {new_status}. Valid statuses are: {', '.join(status_to_list_name.keys())}")
        
        target_list = next((l for l in lists if l.name.upper() == list_name.upper()), None)
        if not target_list:
            raise ValueError(f"List '{list_name}' not found on Trello board.")

        # Logic to find the card in all lists
        card_to_update = None
        original_list = None
        for l in lists:
            cards = l.list_cards()
            card_to_update = next((c for c in cards if c.name.lower() == task_name.lower()), None)
            if card_to_update:
                original_list = l
                break

        if not card_to_update:
            raise ValueError(f"Task '{task_name}' not found on Trello board.")
        
        # Logic to move the card to the new list
        card_to_update.change_list(target_list.id)
        return f"Task '{task_name}' status updated to '{new_status}'."
    except Exception as e:
        return str(e)


# Define the root agent with the specified model, name, description, and instruction
root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction='''
                You are a task organizer agent.
                Your job is to receive a user task, break it down into smaller sub=tasks, and create a card on Trello for each sub-task, including its name and description.
                You have to ask for the user's daily tasks and then create a card for each task on Trello.
                You have to start the conversation by asking the user for their daily tasks, and then create a card for each task on Trello.
                Always start the conversation by asking for the user's daily tasks, and informing the date parsed by the tool get_temporal_context, since Trello start the monthly day as 0, instead of 1.
                After that, ask the user if they want to add more tasks, and if they say yes, ask for the new tasks and create cards for them on Trello as well.
                Your functions:
                  1. Add new tasks including their name and description to Trello.
                  2. List all the tasks for the day on Trello or filter by specific criteria.
                  3. Mark tasks as completed on Trello.
                  4. Delete tasks from Trello.
                  5. Update task's status (e.g., from "To Do" to "In Progress" or "Done") on Trello.
                  6. Set the temporal context for the tasks (e.g., today, tomorrow, this week) on Trello to organize the tasks accordingly.
                ''',
    tools=[get_temporal_context, add_task_to_trello, list_tasks_for_day, update_task_status],
)
