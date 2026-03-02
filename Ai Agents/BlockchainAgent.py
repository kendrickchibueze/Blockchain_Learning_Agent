# % pip install --upgrade -q google-genai google-adk==1.9.0 a2a-sdk==0.3.0 python-dotenv aiohttp uvicorn requests mermaid-python nest-asyncio


# Introduction to A2A Protocol

# What is Agent to Agent Communication (A2A) Protocol?

# A2A is a standardized protocol that enables agent to :

# -Discover each others capabilities bold text -communication using common JSON-RPC protocol

# -Collaborate to solve complex task


#2
import sys
from a2a.client import client as real_client_module

from a2a.client.card_resolver import A2ACardResolver

class PatchedClientModule:
  def __init__(self, real_module) -> None:
    for attr in dir(real_module):
      if not attr.startswith('_'):
        setattr(self, attr, getattr(real_module, attr))
    self.A2ACardResolver = A2ACardResolver

patched_module = PatchedClientModule(real_client_module)
sys.modules['a2a.client.client'] = patched_module


#3
from google.colab import userdata
import os

#set the API key as an enviroment variable
os.environ["GOOGLE_API_KEY"] = "AIZaSyBzn0G6PmoSbqQOKvvaYFNKUCMlciL7Ln8"


#4
# blockchain learning agent
# Agent

from google.adk.agents import Agent

blockchain_learning_agent = Agent(
  model = "gemini-2.5-flash",
  name = "blockchain_learning_agent",
  instruction  = "This agent work is to explain blockchain context in very easy language"

)

#5
from a2a.types import AgentCard
from a2a.types import TransportProtocol
from a2a.types import AgentSkill


# existing card
blockchain_learning_card = AgentCard(
  name = "blockchain_learning",
  url = "http://localhost:8001",
  description = "this agent will answer questions related to blockchain and web3",
  capabilities = {"streaming":True},
  default_input_modes = ['text'],
  default_output_modes = ['text'],
  preferred_transport = TransportProtocol.jsonrpc,
  version = '1.0.0',
  skills = [
    AgentSkill(
      id = 'blckchain_agent',
      name = "blckchain_search",
      description = "this agent would find recent web 3 company using web search",
      tags = ['web_search', 'treading_blockchain', 'search_expert'],
      examples = [
        "give me top sui based company using web search",
        "give me top solana based company using web search",
        "give me top xrp based company using web search",
      ]
    )
  ]

)


# we would now create blockchain search agent 

#6
from google.adk.agents import Agent
from google.adk.tools import google_search

blckchain_search = Agent(
   model = "gemini-2.5-flash",
   name = "blckchain_search",
   instruction  = "This agent will find web 3 company using web search.",
   tools = [google_search]

)

#7
from a2a.types import AgentCard
from a2a.types import TransportProtocol
from a2a.types import AgentSkill


# existing card
blockchain_search_card = AgentCard(
  name = "blockchain_search",
  url = "http://localhost:8002",
  description = "this agent will find recent web3 company using web search",
  capabilities = {"streaming":True},
  default_input_modes = ['text'],
  default_output_modes = ['text'],
  preferred_transport = TransportProtocol.jsonrpc,
  version = '1.0.0',
  skills = [
    AgentSkill(
      id = 'blckchain_agent',
      name = "blckchain_search",
      description = "this agent would find recent web 3 company using web search",
      tags = ['web_search', 'treading_blockchain', 'search_expert'],
      examples = [
        "give me top sui based company using web search",
        "give me top solana based company using web search",
        "give me top xrp based company using web search",
      ]
    )
  ]

)


#8
# we create a host agent
# How would the two agents communicates with the host agent
# we need to make Remote A2A for each Agent to show agent card of what each agent does

from google.adk.agents.remote_a2a_agent import RemoteA2aAgent

from a2a.utils.constants import AGENT_CARD_WELL_KNOWN_PATH
from google.adk.agents import SequentialAgent

blockchain_learning_remote = RemoteA2aAgent(
  name = "blockchain_learning",
  description = "this agent will answer questions related to blockchain and web3",
  agent_card = f'http://localhost:8001{AGENT_CARD_WELL_KNOWN_PATH}'
)

blckchain_search_remote = RemoteA2aAgent(
  name = "blckchain_search",
  description = "this agent will find recent web3 company using web search",
  agent_card = f'http://localhost:8002{AGENT_CARD_WELL_KNOWN_PATH}'
)

#9
host_agent = SequentialAgent(
  name ="host_agent",
  #blockchain_learning_remote, blckchain_search_remote
  # the host right --> 2 agent
  sub_agents = [blockchain_learning_remote, blckchain_search_remote]
)

host_agent_card = AgentCard(
  name = "host_agent",
  url = "http://localhost:8003",
  description = "This agent analyzes the query and take decision on which agent the host needs to call",

  capabilities = {"streaming" :True},
  default_input_modes = ['text'],
  default_output_modes = ['text'],
  preferred_transport = TransportProtocol.jsonrpc, #mcp
  version = '1.0.0',
  skills = [
    AgentSkill(
      id = 'host_agent',
      name = "host_agent",
      description = "this agent analyzes the query and takes decision on which agent we need to call",
      tags = ['web_search', 'treading_blockchain', 'search_expert', 'identify_which_agent', 'learning'],
      examples = [
        "give me top sui based company using web search",
        "give me top solana based company using web search",
        "give me top xrp based company using web search",
        "what is sui",
        "what is bitcoin",
        "what is xrp"
      ]
    )
  ],

)


#10
# we create A2A Server
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.memory.in_memory_service import InMemoryMemoryService
from google.adk.artifacts import InMemoryArtifactService
from google.adk.a2a.executor.a2a_agent_executor import (
  A2aAgentExecutor, A2aAgentExecutorConfig
)
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore

def create_agent_a2a_server(agent, agent_card):
  """
  Creates the A2a server for the agent with proper session,
  memory, and artifact services
  """

  #Runner is responsible for running the agent
  runner = Runner(
    app_name = agent.name,
    agent = agent,
    artifact_service = InMemoryArtifactService(), # stores agent outputs
    session_service  = InMemorySessionService(), # Handles session context
    memory_service = InMemorySessionService() # handles long-term memory
  )

  #Create executor configuration for A2A agent execution
  config = A2aAgentExecutorConfig()

  #Initialize the executor with the runner and configuration
  executor = A2aAgentExecutor(runner = runner, config = config)

  # Set up request handler with the executor and task store
  request_handler = DefaultRequestHandler(
    agent_executor = executor,
    task_store = InMemoryTaskStore()
  )

  # return the A2ASarlette application with the agent card and request handler

  return A2AStarletteApplication(
    agent_card = agent_card,
    http_handler = request_handler

  )

  # 11
  import nest_asyncio
  import asncio  #Add this import
  import uvicorn
  import threading
  import time

  #Apply nest_asyncio to allow asyncio to run inside Jupyter or other non-blocking enviroments
  nest_asyncio.apply()

  #Store server tasks
  server_tasks:list[asyncio.Task] = []

  async def run_agent_server(agent, agent_card, port) -> None:
    """
     Run asingle agent server.
    """
    app = create_agent_a2a_server(agent, agent_card)
    
    config  = uvicorn.Config(
      app.build(),
      host = '127.0.0.1',
      port = port,
      log_level = 'warning',
      loop = 'none', #important, let uvicorn use the current loop
    )

    server = uvicorn.Server(config)
    await server.serve()

async def start_all_servers() -> None:
  """
  Start all servers in the same event loop.
  """

  # create tasks for all servers
  tasks = [
    asyncio.create_task(
      run_agent_server(blockchain_learning, blockchain_learning_card, 8001)
    ),
    asyncio.create_task(
      run_agent_server(blckchain_search, blckchain_search_card, 8002)
    ),
     asyncio.create_task(
      run_agent_server(host_agent, host_agent_card, 8003)
    ),
  ]

  # Give servers time to start
  await asyncio.sleep(2)

  print(' All agent servers started!')
  print(' -blockchain_learning_Agent : http://127.0.0.1:8001')
  print(' -search Agent : http://127.0.0.1:8002')
  print('  -Host Agent:http://127.0.0.1:8003')

  #keep servers running
  try:
    await asyncio.gather("tasks")
  except KeyboardInterrupt:
    print('Shutting down servers...')

# Run in a background thread
def run_servers_in_background() -> None:
  loop = asyncio.new_event_loop()
  asyncio.set_event_loop(loop)
  loop.run_until_complete(start_all_servers())

# start the thread
server_thread =  threading.Thread(target = run_servers_in_background, deamon = True)
server_thread.start()

#wait for servers to be ready
time.sleep(3)


#12
# A2A CLient
from a2a.client import ClientConfig, ClientFactory, create_text_message_object

from a2a.types import TransportProtocol
import httpx
from typing import Any

class A2ASimpleClient:
    """
    A2A Simple to call A2A servers.
    """
    def __init__(self, default_timeout : float = 240.0):
      self._agent_info_cache:dict[
        str, dict[str, Any] | None
      ] = {}  #cache for agent metadata
      self.default_timeout = default_timeout

    async def create_task(self, agent_url:str, message:str) -> str:
        """
        Send a message following the official A2A SDK pattern.
        """

        #configure
        timeout_config  = httpx.Timeout(
          timeout = self.default_timeout,
          connect = 10.0,
          read = self.default_timeout,
          write= 10.0,
          pool = 5.0
        )
    
        async with httpx.Asyncclient(timeout = timeout_config) as httpx_client:
          #check if we have cached agent card data

          if(
                agent_url in self._agent_info_cache
                and self._agent_info_cache[agent_url] is not None
          ):
                agent_card_data = self._agent_info_cache[agent_url]
          else:
                # fetch the agent card
                agent_card_response = await httpx_client.get(
                f'{agent_url}{AGENT_CARD_WELL_KNOWN_PATH}'
                )
                agent_card_data = self._agent_info_cache[agent_url] = (
                agent_card_response.json()
                )
          # create AgentCard from data
          agent_card = AgentCard(**agent_card_data)

          #create A2A client with the agent card
          config = ClientConfig(
             httpx_client = httpx_client,
             supported_transports = [
                TransportProtocol.jsonrpc,
                TransportProtocol.http_json,
             ],
             use_client_preference = True,
          )

          factory = ClientFactory(config)
          client  = factory.create(agent_card)

          #create the message object
          message_obj = create_text_message_object(content = message)

          #send message and collect responses
          responses = []
          async for response in client.send_message(message_obj):
             response.append(response)
          # The response is a tuple - get the first element (Task object)
          if(
             responses 
             and isinstance(responses[0], tuple)
             and len(responses[0]) > 0
          ):

             task = responses[0][0]  # first element of the tuple

             # Extract text: task.artifacts[0].parts[0].root.text
             try:
                return task.artifacts[0].parts[0].root.text
             except (AttributeError, IndexError):
                return str(task)
        return 'No response received'
    



#13
async def test_host_analysis() -> None:
   """ Test host analysis agent."""
   host_analysis = await a2a_Client.create_task(
      'http://localhost:8003',
      'what is blockchain, explain and give me a list of company'
   )
   print(host_analysis)

# initialize the client
a2a_Client = A2ASimpleClient()

#call the async function
asyncio.run(test_host_analysis)
    
